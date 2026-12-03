"""Independent, opt-in copy of the guitar signal to Elgato's virtual SFX input."""
from collections import deque

import numpy as np
import sounddevice as sd


RATE = 48000
BLOCK = 256
TARGET_NAMES = {"Wave Link SFX (Elgato Wave:3)", "SFX (Elgato Wave:3)"}


class _SendBuffer:
    """One producer, one consumer. Queue overflow discards the oldest audio."""

    def __init__(self):
        # Guitar Desk supplies 64 or 256 samples per callback. Limit each
        # queued item to 256 frames, bounding backlog at 128 ms or less.
        self.queue = deque(maxlen=24)
        self.remainder = None
        self.primed = False

    def write(self, output_frames):
        for start in range(0, len(output_frames), BLOCK):
            self.queue.append(output_frames[start:start + BLOCK].copy())

    def render(self, out):
        out.fill(0)
        if not self.primed:
            # Keep at least two render periods in reserve across device clocks.
            if len(self.queue) < 2 or len(self.queue) * len(self.queue[0]) < 2 * BLOCK:
                return
            self.primed = True
        offset = 0
        while offset < len(out):
            chunk = self.remainder
            if chunk is None:
                try:
                    chunk = self.queue.popleft()
                except IndexError:
                    self.primed = False
                    return
            take = min(len(out) - offset, len(chunk))
            out[offset:offset + take] = chunk[:take]
            self.remainder = chunk[take:] if take < len(chunk) else None
            offset += take


class WaveSend:
    """UI thread owns start/stop. The monitor callback may call push at any time."""

    def __init__(self):
        self._stream = None
        self._buffer = None
        self._error = ""
        self.gain = 1.0

    @staticmethod
    def target():
        devices = sd.query_devices()
        for index, device in enumerate(devices):
            if (device["name"] in TARGET_NAMES and device["max_output_channels"] >= 2
                    and sd.query_hostapis(device["hostapi"])["name"] == "Windows WASAPI"):
                return index
        raise RuntimeError("Wave Link SFX (Elgato Wave:3) is unavailable. Connect the Wave:3 and check Wave Link.")

    @property
    def accepting(self):
        return self._buffer is not None

    @property
    def active(self):
        return self._stream is not None and self._stream.active

    @property
    def error(self):
        if self._error:
            return self._error
        if self._stream is not None and not self.active:
            return "The Elgato SFX device stopped. Check Wave Link, then enable the send again."
        return ""

    def start(self, input_id, monitor_id):
        self.stop()
        target = self.target()
        source = sd.query_devices(input_id)["name"].casefold()
        if input_id == target or monitor_id == target:
            raise ValueError("Select your guitar input and a separate headphone output before sharing.")
        if any(name in source for name in ("wave link", "loopback", "stereo mix", "what u hear", "elgato wave:3")):
            raise ValueError("Choose the physical guitar input before sharing. A mix or Wave:3 return can feed back.")
        buffer = _SendBuffer()

        def callback(out, frames, timing, status):
            try:
                buffer.render(out)
                self.apply_send_gain(out)
            except Exception as exc:
                out.fill(0)
                self._error = str(exc)
                raise sd.CallbackAbort

        stream = sd.OutputStream(device=target, channels=2, samplerate=RATE,
                                 blocksize=BLOCK, latency="low", dtype="float32",
                                 extra_settings=sd.WasapiSettings(auto_convert=True),
                                 callback=callback)
        try:
            stream.start()
        except Exception:
            stream.close()
            raise
        self._stream = stream
        self._buffer = buffer

    def apply_send_gain(self, out):
        gain = self.gain
        if gain == 1.0:
            return
        out *= gain
        # Apply the same peak protection to both channels to preserve stereo position.
        peaks = np.max(np.abs(out), axis=1)
        hot = peaks > 0.88
        if np.any(hot):
            level = peaks[hot]
            ceiling = 0.88 + 0.10 * np.tanh((level - 0.88) / 0.10)
            out[hot] *= (ceiling / level)[:, None]

    def push(self, output_frames):
        buffer = self._buffer
        if buffer is not None:
            buffer.write(output_frames)

    def stop(self):
        self._buffer = None
        stream, self._stream = self._stream, None
        self._error = ""
        if stream is not None:
            stream.close()
