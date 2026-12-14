"""Small deterministic math helpers used by every module."""
from __future__ import annotations

import math
from typing import Iterable, Sequence

TAU = math.tau


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def lerp(a: float, b: float, k: float) -> float:
    return a + (b - a) * k


def smoothstep(a: float, b: float, x: float) -> float:
    if a == b:
        return 0.0 if x < a else 1.0
    k = clamp((x - a) / (b - a))
    return k * k * (3.0 - 2.0 * k)


def ease_out(x: float) -> float:
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in(x: float) -> float:
    x = clamp(x)
    return x ** 3


def ease_in_out(x: float) -> float:
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_back(x: float, k: float = 1.70158) -> float:
    x = clamp(x)
    x -= 1.0
    return x * x * ((k + 1.0) * x + k) + 1.0


def mix(a: Sequence[float], b: Sequence[float], k: float) -> tuple:
    k = clamp(k)
    return tuple(int(round(a[i] + (b[i] - a[i]) * k)) for i in range(len(a)))


def with_alpha(c: Sequence[int], a: float | int) -> tuple:
    return (int(c[0]), int(c[1]), int(c[2]), int(clamp(a, 0, 255)))


def hash01(i: int | float, seed: float = 0.0) -> float:
    """Deterministic pseudo-random number in [0, 1)."""
    v = math.sin(i * 12.9898 + seed * 78.233 + 0.12345) * 43758.5453123
    return v - math.floor(v)


def fmt_clock(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def gradient_color(stops: Iterable[tuple[float, tuple]], k: float) -> tuple:
    """Piecewise-linear gradient lookup. stops = [(pos, color), ...]."""
    stops = list(stops)
    k = clamp(k)
    if k <= stops[0][0]:
        return stops[0][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if k <= p1:
            f = (k - p0) / max(1e-9, p1 - p0)
            return mix(c0, c1, f)
    return stops[-1][1]


def distance(x0: float, y0: float, x1: float, y1: float) -> float:
    return math.hypot(x1 - x0, y1 - y0)


def bezier(p0, p1, p2, k):
    """Quadratic Bezier point."""
    u = 1.0 - k
    return (
        u * u * p0[0] + 2 * u * k * p1[0] + k * k * p2[0],
        u * u * p0[1] + 2 * u * k * p1[1] + k * k * p2[1],
    )
