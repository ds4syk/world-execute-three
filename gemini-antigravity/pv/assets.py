"""Character preparation, palette variants, and cached generated sprites.

``prepare_assets()`` is a one-off step (run by ``build.py prepare``).  It turns
the ZipZipPipe Gemini illustration into a transparent cut-out, a close-up
crop, a duotone / warm / cool / hologram set, an aura, and a point cloud for
the constellation build-in.  Everything is written to ``.cache/`` inside this
project directory; the original art is never modified.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import config
from .audio import Features
from .timing import Timing

CACHE_VERSION = 8

# --- duotone / tint palettes -------------------------------------------------
DUO_STOPS = [
    (0.00, (5, 7, 22)),
    (0.18, (22, 20, 66)),
    (0.38, (44, 62, 168)),
    (0.58, (84, 110, 250)),
    (0.74, (142, 96, 246)),
    (0.88, (255, 112, 214)),
    (1.00, (255, 232, 250)),
]
WARM_STOPS = [
    (0.00, (10, 5, 14)),
    (0.30, (64, 18, 52)),
    (0.56, (168, 52, 100)),
    (0.78, (255, 122, 96)),
    (0.92, (255, 196, 130)),
    (1.00, (255, 242, 214)),
]
COOL_STOPS = [
    (0.00, (3, 8, 20)),
    (0.30, (8, 48, 92)),
    (0.55, (28, 122, 208)),
    (0.78, (110, 222, 255)),
    (0.93, (196, 244, 255)),
    (1.00, (240, 255, 255)),
]

THEMES = {
    "deep":   ((4, 7, 18), (8, 13, 32), (12, 20, 52), (92, 225, 255)),
    "violet": ((7, 6, 22), (20, 10, 44), (28, 14, 66), (139, 92, 246)),
    "rose":   ((10, 5, 18), (30, 10, 40), (46, 14, 54), (255, 106, 213)),
    "ember":  ((12, 5, 7), (36, 9, 13), (52, 12, 18), (255, 86, 100)),
    "mono":   ((5, 7, 12), (10, 14, 24), (14, 19, 36), (170, 190, 220)),
    "dawn":   ((10, 8, 20), (26, 18, 42), (36, 24, 58), (255, 184, 107)),
    "teal":   ((4, 10, 18), (8, 22, 36), (10, 34, 52), (92, 225, 255)),
}


# --- one-off asset preparation ----------------------------------------------
def _background_mask(rgb: Image.Image, thr_min: int = 238, thr_sat: int = 26) -> np.ndarray:
    arr = np.asarray(rgb).astype(np.int16)
    mn = arr.min(axis=2)
    mx = arr.max(axis=2)
    near = ((mn > thr_min) & ((mx - mn) < thr_sat)).astype(np.uint8) * 255
    # .copy() is required: floodfill silently fails on images sharing a
    # read-only array buffer (Image.fromarray).
    m = Image.fromarray(near, mode="L").copy()
    seeds = [(0, 0), (m.width - 1, 0), (0, m.height - 1), (m.width - 1, m.height - 1),
             (m.width // 2, 0), (m.width // 2, m.height - 1)]
    for xy in seeds:
        if m.getpixel(xy) == 255:
            ImageDraw.floodfill(m, xy, 128, thresh=0)
    bg = np.asarray(m) == 128
    # Enclosed background pockets (between hair strands, under arms) are not
    # reachable from the border.  The illustration's background is almost
    # pure #ffffff while the white clothing carries lavender shading, so a
    # tight "pure white" key cleans up those pockets without eating the suit.
    pure = (mn >= 250) & ((mx - mn) <= 8)
    return bg | pure


def _cutout(rgb: Image.Image) -> Image.Image:
    bg = _background_mask(rgb)
    a = np.where(bg, 0, 255).astype(np.uint8)
    alpha = Image.fromarray(a, mode="L").filter(ImageFilter.MinFilter(3))
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.75))
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)
    return rgba


def _gradient_map(rgba: Image.Image, stops) -> Image.Image:
    arr = np.asarray(rgba).astype(np.float32)
    lum = (arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114) / 255.0
    xs = [s[0] for s in stops]
    out = np.empty_like(arr[..., :3])
    for c in range(3):
        ys = [s[1][c] for s in stops]
        out[..., c] = np.interp(lum, xs, ys)
    out = np.clip(out, 0, 255).astype(np.uint8)
    res = Image.fromarray(out, "RGB").convert("RGBA")
    res.putalpha(rgba.getchannel("A"))
    return res


def _tinted(rgba: Image.Image, stops, amount: float, alpha_scale: float = 1.0) -> Image.Image:
    duo = _gradient_map(rgba, stops)
    arr = np.asarray(rgba).astype(np.float32)
    d = np.asarray(duo).astype(np.float32)
    mix = d[..., :3] * amount + arr[..., :3] * (1.0 - amount)
    res = Image.fromarray(np.clip(mix, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    a = arr[..., 3] * alpha_scale
    res.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L"))
    return res


def _aura(rgba: Image.Image, pad: int = 48) -> Image.Image:
    alpha = rgba.getchannel("A")
    big = Image.new("L", (alpha.width + pad * 2, alpha.height + pad * 2), 0)
    big.paste(alpha, (pad, pad))
    a_cy = big.filter(ImageFilter.GaussianBlur(16))
    a_pk = big.filter(ImageFilter.GaussianBlur(30))
    cy = np.asarray(a_cy).astype(np.float32) / 255.0
    pk = np.asarray(a_pk).astype(np.float32) / 255.0
    # a soft halo slightly larger for the pink bloom
    cy_pad = np.zeros_like(pk)
    cy_pad[10:, 10:] = cy[: cy.shape[0] - 10, : cy.shape[1] - 10]
    w_cy, w_pk = 0.62, 0.50
    pa = np.clip(cy_pad * w_cy + pk * w_pk, 0, 1) * 0.95
    pr = (cy_pad * w_cy * 92 + pk * w_pk * 255)
    pg = (cy_pad * w_cy * 225 + pk * w_pk * 106)
    pb = (cy_pad * w_cy * 255 + pk * w_pk * 213)
    denom = np.maximum(cy_pad * w_cy + pk * w_pk, 1e-4)
    rgb = np.stack([pr / denom, pg / denom, pb / denom], axis=-1)
    arr = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (pa * 255).astype(np.uint8)])
    return Image.fromarray(arr, "RGBA")


def _constellation(rgba: Image.Image, n_points: int = 210) -> dict:
    arr = np.asarray(rgba).astype(np.float32)
    alpha = arr[..., 3] / 255.0
    lum = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    gy, gx = np.gradient(lum)
    grad = np.hypot(gx, gy)
    h, w = alpha.shape
    rng = np.random.default_rng(20261114)

    ys, xs = np.nonzero(alpha > 0.45)
    idx = rng.choice(len(xs), size=min(len(xs), 14000), replace=False)
    xs, ys = xs[idx], ys[idx]
    scores = grad[ys, xs] * 0.35 + rng.random(len(xs))
    order = np.argsort(-scores)
    picked: list[tuple[int, int]] = []
    norm_w = w / h
    min_d = 0.038
    for j in order:
        x, y = int(xs[j]), int(ys[j])
        ok = True
        for px, py in picked:
            if ((x - px) / w) ** 2 * 0.65 + ((y - py) / h) ** 2 < min_d * min_d:
                ok = False
                break
        if ok:
            picked.append((x, y))
        if len(picked) >= n_points:
            break
    pts = [(x / w, y / h) for x, y in picked]
    edges = []
    for i, (x, y) in enumerate(pts):
        ds = []
        for j, (u, v) in enumerate(pts):
            if i == j:
                continue
            d = ((x - u) * norm_w) ** 2 + (y - v) ** 2
            ds.append((d, j))
        ds.sort()
        for d, j in ds[:2]:
            if d < 0.075 and i < j:
                edges.append([i, j])
    # de-duplicate
    edges = sorted({tuple(sorted(e)) for e in edges})
    order_y = sorted(range(len(pts)), key=lambda i: pts[i][1] + (rng.random() - 0.5) * 0.08)
    return {"points": [[round(p[0], 5), round(p[1], 5)] for p in pts],
            "edges": [list(e) for e in edges],
            "reveal": order_y}


def prepare_assets(force: bool = False) -> dict:
    """Build the transparent character assets in .cache/. Returns metadata."""
    cache = config.CACHE
    cache.mkdir(parents=True, exist_ok=True)
    meta_path = cache / "meta.json"
    if meta_path.exists() and not force:
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta.get("version") == CACHE_VERSION and (cache / "constellation.json").exists():
                return meta
        except Exception:
            pass

    src = Image.open(config.CHARACTER_SRC).convert("RGB")
    sw, sh = src.size

    # ---- full body: keyed at 900 px wide, enough for 720p overlays --------
    fw = 900
    full_src = src.resize((fw, int(round(sh * fw / sw))), Image.LANCZOS)
    full = _cutout(full_src)
    full.save(cache / "char_full.png")
    _gradient_map(full, DUO_STOPS).save(cache / "char_full_duo.png")
    _tinted(full, WARM_STOPS, 0.62).save(cache / "char_full_warm.png")
    _tinted(full, COOL_STOPS, 0.62).save(cache / "char_full_cool.png")
    _tinted(full, DUO_STOPS, 0.45, alpha_scale=0.90).save(cache / "char_full_holo.png")
    sil = Image.new("RGBA", full.size, (7, 11, 26, 255))
    sil.putalpha(full.getchannel("A"))
    sil.save(cache / "char_full_sil.png")
    _aura(full).save(cache / "char_aura.png")

    # ---- close-up: head + shoulders, keyed at the original resolution -----
    # Crop chosen from the 3072x5504 original; includes ears, eyes, hair, star.
    crop = (560, 120, 2500, 2350)
    close_src = src.crop(crop)
    cw = 780
    close_src = close_src.resize((cw, int(round(close_src.height * cw / close_src.width))), Image.LANCZOS)
    close = _cutout(close_src)
    close.save(cache / "char_close.png")
    _gradient_map(close, DUO_STOPS).save(cache / "char_close_duo.png")
    _tinted(close, WARM_STOPS, 0.55).save(cache / "char_close_warm.png")
    _tinted(close, COOL_STOPS, 0.55).save(cache / "char_close_cool.png")

    # ---- constellation point cloud ---------------------------------------
    con = _constellation(full)
    (cache / "constellation.json").write_text(json.dumps(con), encoding="utf-8")

    # Eyes inside the close-up crop (used for the trance eye-glow beat).
    # Derived from the source coordinates: eyes at ~(1372,1044) and (1628,1030).
    ex1 = (1372 - crop[0]) / (crop[2] - crop[0])
    ex2 = (1628 - crop[0]) / (crop[2] - crop[0])
    ey = (1040 - crop[1]) / (crop[3] - crop[1])

    meta = {
        "version": CACHE_VERSION,
        "source": str(config.CHARACTER_SRC),
        "source_size": [sw, sh],
        "full_size": list(full.size),
        "close_size": list(close.size),
        "close_crop": list(crop),
        # full-body eye coordinates (fractions of the whole image) are needed
        # for tears/visors on the standing figure; the close-up uses crop-local.
        "full_eyes": [
            (crop[0] + ex1 * (crop[2] - crop[0])) / sw,
            (crop[1] + ey * (crop[3] - crop[1])) / sh,
            (crop[0] + ex2 * (crop[2] - crop[0])) / sw,
            (crop[1] + ey * (crop[3] - crop[1])) / sh,
        ],
        "close_eyes": [ex1, ey, ex2, ey],
    }
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


# --- runtime asset store -----------------------------------------------------
class AssetStore:
    def __init__(self):
        self.timing = Timing()
        self.features = Features()
        self.meta = prepare_assets(force=False)
        cache = config.CACHE
        self.char = {}
        for name in ["full", "full_duo", "full_warm", "full_cool", "full_holo", "full_sil",
                     "close", "close_duo", "close_warm", "close_cool"]:
            self.char[name] = Image.open(cache / f"char_{name}.png").convert("RGBA")
        # short aliases used by the scenes
        self.char["warm"] = self.char["full_warm"]
        self.char["cool"] = self.char["full_cool"]
        self.char["holo"] = self.char["full_holo"]
        self.aura = Image.open(cache / "char_aura.png").convert("RGBA")
        self.constellation = json.loads((cache / "constellation.json").read_text(encoding="utf-8"))
        self.aura_pad = 48
        self._glow_cache: dict = {}
        self._resize_cache: dict = {}
        self._aura_cache: dict = {}
        self._sprite_cache: dict = {}
        self.sky_bases = {k: self._make_sky(v) for k, v in THEMES.items()}
        self.stars = self._make_stars()
        self.sky_const = self._make_sky_constellations()
        self.aurora_tiles = self._make_aurora()

    # ---- resized character / aura caches -----------------------------------
    def char_resized(self, style: str, height: int, flip: bool = False) -> Image.Image:
        key = (style, int(round(height)), bool(flip))
        img = self._resize_cache.get(key)
        if img is None:
            src = self.char[style]
            h = max(1, int(round(height)))
            w = max(1, int(round(src.width * h / src.height)))
            img = src.resize((w, h), Image.LANCZOS)
            if flip:
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            if len(self._resize_cache) > 96:
                self._resize_cache.clear()
            self._resize_cache[key] = img
        return img

    def aura_resized(self, height: int) -> Image.Image:
        h = int(round(height * (self.aura.height / self.char["full"].height)))
        img = self._aura_cache.get(h)
        if img is None:
            w = int(round(self.aura.width * h / self.aura.height))
            img = self.aura.resize((w, h), Image.LANCZOS)
            if len(self._aura_cache) > 64:
                self._aura_cache.clear()
            self._aura_cache[h] = img
        return img

    # ---- sky base gradients ------------------------------------------------
    @staticmethod
    def _make_sky(theme) -> Image.Image:
        top, bottom, center, accent = theme
        w, h = config.W, config.H
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        v = yy / (h - 1)
        u = xx / (w - 1)
        top_c = np.array(top, dtype=np.float32)
        bot_c = np.array(bottom, dtype=np.float32)
        cen_c = np.array(center, dtype=np.float32)
        base = top_c[None, None, :] * (1 - v[..., None]) + bot_c[None, None, :] * v[..., None]
        d = np.sqrt(((u - 0.5) * 1.15) ** 2 + ((v - 0.42) * 0.9) ** 2)
        glow = np.clip(1.0 - d / 0.72, 0, 1) ** 1.6
        base += (cen_c - base) * (glow[..., None] * 0.55)
        # diagonal aurora wash
        wash = np.clip(1.0 - np.abs((u + v * 0.55) - 0.72) / 0.32, 0, 1) ** 2
        base += (np.array(accent, dtype=np.float32) - base) * (wash[..., None] * 0.035)
        vig = 1.0 - 0.34 * np.clip(d / 0.95, 0, 1) ** 2
        base *= vig[..., None]
        rng = np.random.default_rng(11)
        base += rng.normal(0, 1.3, base.shape).astype(np.float32)
        return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")

    # ---- stars --------------------------------------------------------------
    @staticmethod
    def _make_stars():
        rng = np.random.default_rng(20260101)
        layers = []
        counts = [260, 150, 70]
        for li, n in enumerate(counts):
            stars = []
            for _ in range(n):
                stars.append((
                    float(rng.uniform(-60, config.W + 60)),
                    float(rng.uniform(-60, config.H + 60)),
                    float(rng.uniform(0.35, 0.75) + li * 0.28),
                    float(rng.uniform(0.25, 1.0)),
                    float(rng.uniform(0, math.tau)),
                    float(rng.uniform(0.25, 1.4)),
                    int(rng.integers(0, 4)),
                ))
            layers.append(stars)
        bright = []
        for _ in range(12):
            bright.append((
                float(rng.uniform(60, config.W - 60)),
                float(rng.uniform(30, config.H - 130)),
                float(rng.uniform(26, 80)),
                [config.COL["cyan"], config.COL["pink"], (255, 255, 255), config.COL["purple"]][int(rng.integers(0, 4))],
                float(rng.uniform(0, math.tau)),
            ))
        return {"layers": layers, "bright": bright}

    @staticmethod
    def _make_sky_constellations():
        rng = np.random.default_rng(7788)
        groups = []
        for _ in range(7):
            cx = float(rng.uniform(80, config.W - 80))
            cy = float(rng.uniform(70, 470))
            pts = [(cx + float(rng.uniform(-110, 110)), cy + float(rng.uniform(-70, 70))) for _ in range(int(rng.integers(5, 8)))]
            edges = []
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    d = math.dist(pts[i], pts[j])
                    if d < 120 and rng.random() < 0.6:
                        edges.append((i, j))
            groups.append({"pts": pts, "edges": edges,
                           "phase": float(rng.uniform(0, math.tau))})
        return groups

    # ---- aurora wisp tiles --------------------------------------------------
    @staticmethod
    def _make_aurora():
        tiles = []
        w, h = 1280, 340
        xx = np.arange(w, dtype=np.float32)[None, :]
        yy = np.arange(h, dtype=np.float32)[:, None]
        for k, (c0, c1, phase) in enumerate([
            ((92, 225, 255), (139, 92, 246), 0.4),
            ((255, 106, 213), (255, 184, 107), 1.9),
            ((79, 125, 255), (92, 225, 255), 3.1),
        ]):
            centre = h / 2 + 60 * np.sin(xx / 170.0 + phase) + 24 * np.sin(xx / 53.0 + phase * 2)
            band = np.exp(-((yy - centre) ** 2) / (2 * 46.0 ** 2))
            band = band * (0.55 + 0.45 * np.sin(xx / 90.0 + phase * 3) ** 2)
            edge = np.clip(np.minimum(xx, w - 1 - xx) / 160.0, 0, 1)
            a = np.clip(band * edge, 0, 1) * 0.62
            t = np.clip(xx / (w - 1), 0, 1)
            rgb = np.stack([
                c0[0] + (c1[0] - c0[0]) * t[0],
                c0[1] + (c1[1] - c0[1]) * t[0],
                c0[2] + (c1[2] - c0[2]) * t[0],
            ], axis=-1)
            rgb = np.broadcast_to(rgb[None, :, :], (h, w, 3)).astype(np.uint8)
            alpha = (np.broadcast_to(a, (h, w)) * 255).astype(np.uint8)
            tiles.append(Image.fromarray(np.dstack([rgb, alpha]), "RGBA"))
        return tiles

    # ---- cached radial glow sprites ----------------------------------------
    def glow(self, color, radius: int, alpha: float = 1.0, power: float = 1.9) -> Image.Image:
        alpha = round(max(0.0, min(1.0, alpha)) * 10) / 10
        key = (tuple(color), int(radius), alpha, power)
        tile = self._glow_cache.get(key)
        if tile is not None:
            return tile
        r = int(radius)
        yy, xx = np.mgrid[-r:r, -r:r].astype(np.float32)
        d = np.sqrt(xx * xx + yy * yy) / max(1, r)
        v = np.clip(1.0 - d, 0, 1) ** power
        v *= np.clip((1.0 - d) * 6.0, 0, 1)
        a = (v * 255.0 * alpha).astype(np.uint8)
        rgb = np.broadcast_to(np.array(color, dtype=np.uint8)[None, None, :], (2 * r, 2 * r, 3))
        tile = Image.fromarray(np.dstack([rgb, a]), "RGBA")
        if len(self._glow_cache) > 600:
            self._glow_cache.clear()
        self._glow_cache[key] = tile
        return tile
