"""Optional output detail lift for soft guitar sounds."""
import numpy as np


class QuietDetail:
    """Feed-forward peak tracking with a smooth, fixed boost curve in decibels."""

    def __init__(self, sample_rate=48000):
        self.sample_rate = sample_rate
        self.envelope = 0.0
        self._weights = {}

    def reset(self):
        self.envelope = 0.0

    def apply(self, mono, boost_db):
        """Process mono float samples at monitor reference level, before Master.

        Zero is sample-exact bypass. Below -43 dBFS, use the selected fixed lift.
        Taper the lift to unity at -4 dBFS to protect hard strums. A falling
        peak envelope releases over 90 ms, so gain stays steady within a pluck.
        """
        boost_db = min(max(float(boost_db), 0.0), 18.0)
        if not boost_db or not len(mono):
            self.reset()
            return mono

        # The exponentially falling peak is max(abs(x[n]), previous * release).
        # Work in short chunks to keep the scaling factors small even if called
        # with a long offline signal. Live callback blocks typically fit in one.
        if len(mono) > 1024:
            return np.concatenate([self.apply(mono[k:k+1024], boost_db)
                                   for k in range(0, len(mono), 1024)])
        n = len(mono)
        weights = self._weights.get(n)
        if weights is None:
            weights = np.exp(-np.arange(1, n+1, dtype=np.float32) / (0.090*self.sample_rate))
            if len(self._weights) >= 8:
                self._weights.clear()
            self._weights[n] = weights

        peaks = np.abs(mono) / weights
        peaks[0] = max(float(peaks[0]), self.envelope)
        np.maximum.accumulate(peaks, out=peaks)
        peaks *= weights
        self.envelope = float(peaks[-1])

        level_db = 20.0 * np.log10(np.maximum(peaks, 1e-9))
        position = np.clip((level_db + 43.0) / 39.0, 0.0, 1.0)
        blend = position * position * (3.0 - 2.0*position)
        gain = np.exp((np.log(10.0)/20.0) * boost_db * (1.0-blend))
        return mono * gain.astype(np.float32, copy=False)
