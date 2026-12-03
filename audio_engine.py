"""Continuous live guitar effects and shared-mode Windows audio monitoring."""
import math

import numpy as np
import pedalboard as fx
import sounddevice as sd

from quiet_monitor import QuietDetail
from wave_send import local_monitor_output


RATE = 48000


class AcousticBody:
    """A short, causal soundboard response with damped modes and early reflections."""

    def __init__(self):
        self.samples = np.arange(round(0.045 * RATE)) / RATE
        self.history = np.zeros(len(self.samples) - 1, dtype=np.float32)
        self.response = None
        self.setting = None

    def configure(self, amount, size):
        setting = (amount, size) if amount > 0 else None
        if setting == self.setting:
            return
        self.setting = setting
        if setting is None:
            self.response = None
            self.history.fill(0)
            return

        # Larger bodies lower the air and plate resonances. The signed gains
        # model peaks and dips without detecting pitches or changing the attack.
        scale = 1.27 - 0.48 * size
        response = np.zeros_like(self.samples)
        for hz, decay_ms, gain in (
            (103, 13.5, 0.52), (199, 11.0, 0.64), (324, 8.1, 0.35),
            (473, 6.4, -0.29), (711, 4.9, 0.31), (1130, 3.1, 0.21),
        ):
            decay = 0.001 * decay_ms / scale
            excitation = -2.0 * math.expm1(-1.0 / (RATE * decay))
            response += (gain * excitation * np.exp(-self.samples / decay)
                         * np.cos(2 * np.pi * hz * scale * self.samples))
        response[-240:] *= np.linspace(1, 0, 240)
        for delay_ms, gain in ((1.4, 0.14), (2.8, -0.12), (4.6, 0.08)):
            response[round(0.001 * delay_ms * RATE / scale)] += gain
        response *= amount
        response[0] += 1.0  # retain the immediate string attack at every mix
        self.response = response.astype(np.float32)

    def process(self, mono):
        if self.response is None:
            return mono
        window = np.concatenate((self.history, mono))
        self.history[:] = window[-len(self.history):]
        return np.convolve(window, self.response, mode="valid")


class OctaveCourse:
    """Overlap double-speed grains, aligning the next grain with the previous tail."""
    hop = 384

    def __init__(self):
        self.window = np.sin(np.arange(self.hop) * (np.pi / (2 * self.hop))) ** 2
        self.window = self.window.astype(np.float32)
        self.reset()

    def reset(self):
        self.history = np.zeros(4 * self.hop + 1024, dtype=np.float32)
        self.tail = np.zeros(self.hop, dtype=np.float32)
        self.ready = self.tail.copy()
        self.pending = self.tail.copy()
        self.offset = 0

    def process(self, x):
        out = np.empty_like(x)
        pos = 0
        while pos < len(x):
            count = min(self.hop - self.offset, len(x) - pos)
            end = self.offset + count
            self.pending[self.offset:end] = x[pos:pos + count]
            out[pos:pos + count] = self.ready[self.offset:end]
            self.offset = end
            pos += count
            if end == self.hop:
                self.history[:-self.hop] = self.history[self.hop:]
                self.history[-self.hop:] = self.pending
                candidates = self.history[::2]
                reference = self.tail[:128]
                region = candidates[:512 + len(reference)]
                dots = np.correlate(region, reference)
                energy = np.concatenate(([0.0], np.cumsum(region * region, dtype=np.float64)))
                scores = dots / np.sqrt(energy[128:] - energy[:-128] + 1e-12)
                start = int(np.argmax(scores))
                grain = candidates[start:start + 2 * self.hop]
                self.ready[:] = self.tail + self.window * (grain[:self.hop] - self.tail)
                self.tail[:] = grain[self.hop:]
                self.offset = 0
        return out


class Tone:
    def __init__(self):
        self.comp = fx.Compressor()
        self.input_comp = fx.Compressor(threshold_db=-31, ratio=5, attack_ms=1, release_ms=70)
        self.smooth_input = False
        self.drive_hp = fx.HighpassFilter(cutoff_frequency_hz=85)
        self.tight_shelf = fx.LowShelfFilter(cutoff_frequency_hz=250)
        self.cab = fx.LowpassFilter(cutoff_frequency_hz=5200)
        self.cab_thump = fx.PeakFilter(cutoff_frequency_hz=115, q=0.95)
        self.cab_presence = fx.PeakFilter(cutoff_frequency_hz=1850, q=0.82)
        self.cab_top = fx.HighShelfFilter(cutoff_frequency_hz=4200)
        self.drive_gain = 1.0
        self.drive_level = 1.0
        self.body = fx.PeakFilter(cutoff_frequency_hz=195, q=1.15)
        self.box_cut = fx.PeakFilter(cutoff_frequency_hz=650, q=0.85)
        self.air = fx.HighShelfFilter(cutoff_frequency_hz=2800)
        self.soundboard = AcousticBody()
        self.octave = OctaveCourse()
        self.octave_mix = 0.0
        self.course_filter = fx.LowpassFilter(cutoff_frequency_hz=6500)
        self.twin = fx.Chorus(rate_hz=0.88, depth=0.12, centre_delay_ms=8, feedback=0, mix=0)
        self.head_low = fx.PeakFilter(cutoff_frequency_hz=520, q=2.0)
        self.head_high = fx.PeakFilter(cutoff_frequency_hz=1820, q=2.6)
        self.skin_bass = fx.LowShelfFilter(cutoff_frequency_hz=320)
        self.damp = 0.0
        self.pick_envelope = self.body_envelope = 0.0
        self.pluck_gain = 1.0
        self.chorus = fx.Chorus(rate_hz=0.65, depth=0.26, centre_delay_ms=12, feedback=0.06, mix=0)
        self.bass = fx.LowShelfFilter(cutoff_frequency_hz=160)
        self.mid = fx.PeakFilter(cutoff_frequency_hz=800)
        self.high = fx.HighShelfFilter(cutoff_frequency_hz=3200)
        self.delay = fx.Delay()
        self.verb = fx.Reverb()
        self.before = fx.Pedalboard()
        self.after = fx.Pedalboard()
        self.active_stages = None
        self.bypass = False
        self.master = self.trim = 1.0

    def apply(self, v):
        self.bypass = bool(v.get("Bypass", False))
        smooth = bool(v.get("Smooth input", False)) and not self.bypass
        if smooth and not self.smooth_input:
            self.input_comp.reset()
        self.smooth_input = smooth
        self.trim = 10 ** (v["Input gain"] / 20)
        self.master = 10 ** (v["Master"] / 20)
        octave_mix = 0 if self.bypass else v.get("Octave string", 0) / 100
        if octave_mix and not self.octave_mix:
            self.octave.reset()
            self.course_filter.reset()
        self.octave_mix = octave_mix
        self.twin.mix = 0.48 * v.get("Twin strings", 0) / 100
        head = v.get("Banjo head", 0) / 100
        self.head_low.gain_db = 7 * head
        self.head_high.gain_db = 9 * head
        self.skin_bass.gain_db = -11 * head
        damp = 0 if self.bypass else v.get("Shorten ring", 0) / 100
        if damp and not self.damp:
            self.pick_envelope = self.body_envelope = 0.0
            self.pluck_gain = 1.0
        self.damp = damp
        self.comp.threshold_db, self.comp.ratio = v["Threshold"], v["Ratio"]
        self.comp.attack_ms, self.comp.release_ms = v["Attack"], v["Release"]
        drive = v["Drive"]
        self.fuzz = v.get("Fuzz", 0) / 100
        self.drive_gain = 10 ** (drive / 20)
        # Match the level of a moderate pluck across drive settings.
        self.drive_level = 0.18 / math.tanh(0.18 * self.drive_gain)
        tightness = v.get("Tightness", 0) / 100
        cabinet = v.get("Cabinet", 0) / 100
        if v.get("Instrument") == "Bass":
            self.drive_hp.cutoff_frequency_hz = 28 + 32 * tightness
        else:
            self.drive_hp.cutoff_frequency_hz = 85 + 105 * tightness
        self.tight_shelf.gain_db = -8 * tightness
        open_cutoff = 7200 - 2700 * min(drive / 24, 1) if drive else 18000
        self.cab.cutoff_frequency_hz = open_cutoff * (3750 / open_cutoff) ** cabinet
        self.cab_thump.gain_db = 3 * cabinet
        self.cab_presence.gain_db = 2.5 * cabinet
        self.cab_top.gain_db = -6 * cabinet
        self.soundboard.configure(0 if self.bypass else v.get("Soundboard", 0) / 100,
                                  v.get("Body size", 50) / 100)
        self.chorus.mix = 0.48 * v.get("Chorus", 0) / 100
        body = min(100, max(0, v.get("Body", 0))) / 100
        self.body.gain_db = 3.3 * body
        self.box_cut.gain_db = -4.0 * body
        self.air.gain_db = 4.1 * body
        self.bass.gain_db, self.mid.gain_db, self.high.gain_db = v["Bass"], v["Middle"], v["Treble"]
        self.delay.mix = v["Delay mix"] / 100
        self.delay.feedback = v["Feedback"] / 100
        self.delay.delay_seconds = v["Delay time"] / 1000
        wet = v["Reverb"] / 100
        self.verb.wet_level = wet
        self.verb.dry_level = 0.5 * (1 - wet)
        self.verb.room_size = v["Room size"] / 100
        self.verb.damping = v["Damping"] / 100

        pre, post = [], []
        if not self.bypass:
            if self.comp.ratio > 1:
                pre.append(self.comp)
            if drive:
                pre.append(self.drive_hp)
                if tightness:
                    pre.append(self.tight_shelf)
            if head:
                post.extend((self.skin_bass, self.head_low, self.head_high))
            if self.twin.mix:
                post.append(self.twin)
            if drive or cabinet:
                post.append(self.cab)
            if cabinet:
                post.extend([self.cab_thump, self.cab_presence, self.cab_top])
            if body:
                post.extend([self.body, self.box_cut, self.air])
            for plugin in (self.bass, self.mid, self.high):
                if plugin.gain_db:
                    post.append(plugin)
            if self.chorus.mix:
                post.append(self.chorus)
            if self.delay.mix:
                post.append(self.delay)
            if wet:
                post.append(self.verb)
        stages = (tuple(pre), tuple(post))
        if stages != self.active_stages:
            # Ensure a re-enabled effect cannot replay old delay buffers.
            old = set(sum(self.active_stages or ((), ()), ()))
            for plugin in (*pre, *post):
                if plugin not in old:
                    plugin.reset()
            self.before, self.after = fx.Pedalboard(pre), fx.Pedalboard(post)
            self.active_stages = stages

    def render_effects(self, mono):
        if self.bypass:
            return mono
        if self.smooth_input:
            mono = self.input_comp(mono, RATE, reset=False)
        y = mono * self.trim
        if self.damp:
            for start in range(0, len(y), 32):
                part = y[start:start + 32]
                dt = len(part) / RATE
                peak = float(np.max(np.abs(part)))
                self.pick_envelope = max(peak, self.pick_envelope * math.exp(-dt / 0.012))
                tau = 0.060 if self.pick_envelope > self.body_envelope else 0.13
                self.body_envelope += (self.pick_envelope - self.body_envelope) * -math.expm1(-dt / tau)
                attack = max(0, 1 - self.body_envelope / max(self.pick_envelope, 1e-9))
                gain = 1 - self.damp * 0.9 * (1 - attack)
                part *= np.linspace(self.pluck_gain, gain, len(part), dtype=np.float32)
                self.pluck_gain = gain
        if self.octave_mix:
            upper = self.octave.process(self.course_filter(y, RATE, reset=False))
            y = y * (1 - 0.78 * self.octave_mix) + upper * self.octave_mix
        if len(self.before):
            y = self.before(y, RATE, reset=False)
        if self.drive_gain > 1.0:
            driven = y * self.drive_gain
            y = np.tanh(driven)
            if self.fuzz:
                hard = np.clip(driven * 2.5, -1, 1)
                y += self.fuzz * (hard - y)
            y *= self.drive_level
        y = self.soundboard.process(y)
        if len(self.after):
            y = self.after(y, RATE, reset=False)
        return y


class AudioEngine:
    def __init__(self, settings):
        self.settings = settings
        self.route = None
        self.extra_output = local_monitor_output()
        self.detail = QuietDetail(RATE)
        self.detail_db = 0.0
        self.stream = None
        self.tone = Tone()
        self.applied = None
        self.error = ""
        self.peak = 0.0
        self.output_peak = 0.0
        self.clipped_samples = 0
        self.latency_ms = 0.0

    @property
    def active(self):
        return self.stream is not None and self.stream.active

    def set_quiet_detail(self, db):
        self.detail_db = min(18.0, max(0.0, float(db)))

    def take_levels(self):
        levels = (self.peak, self.output_peak, self.clipped_samples)
        self.peak = self.output_peak = 0.0
        self.clipped_samples = 0
        return levels

    def start(self, inp, out):
        self.stop()
        self.error = ""
        self.take_levels()
        self.detail.reset()
        self.tone = Tone()
        self.applied = None
        channels = (min(2, sd.query_devices(inp)["max_input_channels"]),
                    min(2, sd.query_devices(out)["max_output_channels"]))
        for block in (64, 256):
            try:
                self.stream = sd.Stream(
                    device=(inp, out), samplerate=RATE, channels=channels,
                    blocksize=block, latency="low", dtype="float32",
                    extra_settings=sd.WasapiSettings(auto_convert=True),
                    callback=self._callback,
                )
                self.stream.start()
                self.route = (inp, out)
                self.latency_ms = sum(self.stream.latency) * 1000
                return
            except sd.PortAudioError:
                self.stop()
                if block == 256:
                    raise

    def stop(self):
        if self.extra_output:
            self.extra_output.stop()
        self.route = None
        if self.stream is not None:
            self.stream.close()
            self.stream = None
        self.latency_ms = 0.0

    def _callback(self, inputs, outputs, frames, timing, status):
        try:
            mono = inputs[:, 0]
            magnitude = np.abs(mono)
            block_peak = float(np.max(magnitude))
            self.peak = max(self.peak, block_peak)
            if block_peak >= 0.9999:
                self.clipped_samples += int(np.count_nonzero(magnitude >= 0.9999))
            settings = self.settings
            if self.applied is not settings:
                self.tone.apply(settings)
                self.applied = settings
            if self.tone.bypass:
                # Direct mode preserves both channels at the selected Master level.
                direct = inputs if inputs.shape[1] == outputs.shape[1] else inputs[:, :1]
                np.multiply(direct, self.tone.master, out=outputs)
            else:
                processed = self.tone.render_effects(mono)
                y = self.detail.apply(processed, self.detail_db) * self.tone.master
                # A soft knee protects the final output above -1.1 dBFS.
                hot = np.abs(y) > 0.88
                if np.any(hot):
                    level = np.abs(y[hot])
                    y[hot] = np.sign(y[hot]) * (0.88 + 0.10 * np.tanh((level - 0.88) / 0.10))
                outputs[:] = y[:, None]
            self.output_peak = max(self.output_peak, float(np.max(np.abs(outputs))))
            if self.extra_output and self.extra_output.accepting:
                self.extra_output.push(outputs)
        except Exception as exc:
            self.error = str(exc)
            outputs.fill(0)
            raise sd.CallbackAbort
