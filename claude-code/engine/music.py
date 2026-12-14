"""48 Hz audio feature access (kick, bands, loudness, spectral flux)."""
from __future__ import annotations

import json
from functools import lru_cache

import numpy as np

from . import config as C


@lru_cache(maxsize=1)
def features():
    with open(C.AUDIO_FEATURES, "r", encoding="utf-8") as f:
        d = json.load(f)
    out = {"rate": int(d["rate"]), "frames": int(d["frames"])}
    for k in ("loud", "kick", "flux", "cent"):
        out[k] = np.asarray(d[k], dtype=np.float32)
    out["bands"] = np.asarray(d["bands"], dtype=np.float32)
    return out


def _i(t, rate):
    i = int(max(0.0, t) * rate)
    return min(i, features()["frames"] - 1)


def value(name, t):
    return float(features()[name][_i(t, features()["rate"])])


def bands(t):
    return features()["bands"][:, _i(t, features()["rate"])]


def kick(t):
    """Local kick envelope: peak over the last 0.08 s, attenuated slightly."""
    f = features()
    rate = f["rate"]
    i = _i(t, rate)
    a = max(0, i - 4)
    return float(f["kick"][a:i + 1].max())


def kick_retrigger(t):
    return kick(t)


def low(t):
    b = bands(t)
    return float((b[0] + b[1]) * 0.5)


def mid(t):
    b = bands(t)
    return float((b[2] + b[3]) * 0.5)


def high(t):
    b = bands(t)
    return float((b[4] + b[5] + b[6]) / 3.0)


def loud(t):
    return value("loud", t)


def flux(t):
    return value("flux", t)


def cent(t):
    return value("cent", t)
