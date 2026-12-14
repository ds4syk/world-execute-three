"""48 Hz music features (shared analysis) with visual envelopes."""
from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np

from . import config


@dataclass
class Frame:
    loud: float
    kick: float          # raw kick
    kick_env: float      # decaying envelope, better for per-frame pulses
    flux: float
    flux_env: float
    cent: float
    bands: tuple

    def band(self, i: int) -> float:
        return self.bands[i]


class Features:
    """Read-only wrapper around shared/data/audio_features.json.

    The raw 48 Hz kick is a spike; at 24 fps it can be missed.  We therefore
    precompute a short release envelope (used for every visual pulse) and a
    smoothed loudness.  Everything is deterministic and time-based.
    """

    def __init__(self, path=config.FEATURES):
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.rate = int(raw["rate"])
        self.frames = int(raw["frames"])
        self.loud = np.asarray(raw["loud"], dtype=np.float32)
        self.kick = np.asarray(raw["kick"], dtype=np.float32)
        self.flux = np.asarray(raw["flux"], dtype=np.float32)
        self.cent = np.asarray(raw["cent"], dtype=np.float32)
        self.bands = np.asarray(raw["bands"], dtype=np.float32)   # (7, n)
        self.kick_env = self._envelope(self.kick, decay=0.86)
        self.flux_env = self._envelope(self.flux, decay=0.72)
        self.loud_s = self._smooth(self.loud, 0.08)

    @staticmethod
    def _envelope(x: np.ndarray, decay: float) -> np.ndarray:
        out = np.empty_like(x)
        prev = 0.0
        for i, v in enumerate(x):
            prev = max(float(v), prev * decay)
            out[i] = prev
        return out

    @staticmethod
    def _smooth(x: np.ndarray, alpha: float) -> np.ndarray:
        out = np.empty_like(x)
        prev = float(x[0]) if len(x) else 0.0
        for i, v in enumerate(x):
            prev = prev + (float(v) - prev) * (1.0 - alpha)
            out[i] = prev
        return out

    def _idx(self, t: float) -> int:
        i = int(t * self.rate)
        if i < 0:
            return 0
        if i >= self.frames:
            return self.frames - 1
        return i

    def at(self, t: float) -> Frame:
        i = self._idx(t)
        return Frame(
            loud=float(self.loud_s[i]),
            kick=float(self.kick[i]),
            kick_env=float(self.kick_env[i]),
            flux=float(self.flux_env[i]),
            flux_env=float(self.flux_env[i]),
            cent=float(self.cent[i]),
            bands=tuple(float(b[i]) for b in self.bands),
        )

    def env(self, name: str, t: float) -> float:
        arr = getattr(self, name)
        return float(arr[self._idx(t)])
