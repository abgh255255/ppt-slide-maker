#!/usr/bin/env python3
"""Procedural editorial artwork for slides (no API key, deterministic by seed).

Every function returns a high-resolution image path. Use these when a slide needs a
conceptual visual rather than a literal photo: section covers, quote backgrounds,
"future / growth / system" metaphors, Persian geometric motifs, etc.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CACHE_DIR = Path(__file__).resolve().parent.parent / "assets" / "_cache" / "art"


def _rgb(hex_or_rgb) -> tuple[int, int, int]:
    if isinstance(hex_or_rgb, str):
        h = hex_or_rgb.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore
    return tuple(int(v) for v in hex_or_rgb)  # type: ignore


def _hex(rgb) -> str:
    return "#%02X%02X%02X" % _rgb(rgb)


def _lerp(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def _gradient_array(w: int, h: int, c1, c2, angle: str = "diag") -> np.ndarray:
    c1, c2 = np.array(_rgb(c1), dtype=np.float32), np.array(_rgb(c2), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = xx / max(1, w - 1)
    y = yy / max(1, h - 1)
    if angle == "h":
        t = x
    elif angle == "v":
        t = y
    elif angle == "radial":
        t = np.clip(np.sqrt((x - 0.5) ** 2 + (y - 0.45) ** 2) * 1.35, 0, 1)
    else:
        t = np.clip(0.55 * x + 0.45 * y, 0, 1)
    arr = c1[None, None, :] * (1 - t[..., None]) + c2[None, None, :] * t[..., None]
    return arr


def _add_blob(arr: np.ndarray, color, cx: float, cy: float, rx: float, ry: float, strength: float = 0.75):
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d2 = ((xx - cx * w) / (rx * w)) ** 2 + ((yy - cy * h) / (ry * h)) ** 2
    a = (np.exp(-d2 * 2.0) * strength)[..., None]
    c = np.array(_rgb(color), dtype=np.float32)[None, None, :]
    return arr * (1 - a) + c * a


def _finish(arr: np.ndarray, path: Path, noise: float = 2.2, seed: int = 0, quality: int = 92) -> Path:
    rng = np.random.default_rng(seed)
    arr = arr + rng.normal(0, noise, (arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGB").save(path, quality=quality, optimize=True)
    return path


def _path(kind: str, colors: Sequence, w: int, h: int, seed: int) -> Path:
    key = hashlib.sha1(("|".join(sorted(map(_hex, colors))) + f"|{w}x{h}|{seed}").encode()).hexdigest()[:10]
    return CACHE_DIR / f"{kind}_{seed}_{w}x{h}_{key}.jpg"


def _layer(w: int, h: int, scale: int = 2) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _comp(base_rgb: np.ndarray, layer: Image.Image, blur: float = 0.0) -> np.ndarray:
    h, w = base_rgb.shape[:2]
    lay = layer.resize((w, h), Image.LANCZOS)
    if blur > 0:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base = Image.fromarray(np.clip(base_rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return np.array(Image.alpha_composite(base, lay).convert("RGB"), dtype=np.float32)


# --------------------------------------------------------------------------- art styles

def mesh(colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Aurora-style mesh gradient. colors: [bg_dark, mid, highlight, extra, extra2]."""
    cols = list(map(_rgb, colors)) + [_rgb("#0B1220")] * 5
    c0, c1, c2, c3, c4 = cols[:5]
    arr = _gradient_array(w, h, c0, c1, "diag")
    rng = np.random.default_rng(seed + 11)
    specs = [
        (c2, 0.78, 0.22, 0.42, 0.50, 0.85),
        (c3, 0.18, 0.82, 0.40, 0.52, 0.72),
        (c4, 0.55, 0.95, 0.34, 0.36, 0.55),
        (c2, 0.08, 0.12, 0.28, 0.40, 0.35),
    ]
    for c, cx, cy, rx, ry, st in specs:
        arr = _add_blob(arr, c, cx, cy, rx, ry, st)
    # soft diagonal sheen
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sheen = np.exp(-(((xx / w) * 0.8 + (yy / h) * 0.6 - 0.72) ** 2) * 42)[..., None] * 14
    arr = arr + sheen
    # bottom darkening for legibility
    arr *= (1 - 0.22 * (yy / h) ** 2)[..., None]
    return _finish(arr, _path("mesh", colors, w, h, seed), seed=seed, noise=2.4)


def girih(colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Modern Persian geometric motif (8-fold star lattice) on a deep gradient."""
    cols = list(map(_rgb, colors)) + [_rgb("#0E1B2A")] * 5
    c0, c1, accent, accent2, light = cols[:5]
    arr = _gradient_array(w, h, c0, c1, "diag")
    arr = _add_blob(arr, c1, 0.72, 0.28, 0.40, 0.50, 0.55)
    arr = _add_blob(arr, accent, 0.88, 0.08, 0.28, 0.30, 0.28)
    lay, d = _layer(w, h, 2)
    W, H = w * 2, h * 2
    s = int(min(W, H) * 0.185)
    ox, oy = int(W * 0.64), int(H * 0.52)
    for gx in range(-2, 4):
        for gy in range(-1, 4):
            cx, cy = ox + gx * s, oy + gy * s
            alpha = 36 if (gx + gy) % 2 else 26
            col = accent + (alpha,)
            r = s * 0.46
            # two rotated squares = 8-point star
            for ang in (0, math.pi / 4):
                pts = [(cx + r * math.cos(ang + k * math.pi / 2), cy + r * math.sin(ang + k * math.pi / 2)) for k in range(4)]
                d.polygon(pts, outline=col, width=3)
            # inner diamond
            r2 = r * 0.44
            pts = [(cx + r2 * math.cos(k * math.pi / 2), cy + r2 * math.sin(k * math.pi / 2)) for k in range(4)]
            d.polygon(pts, outline=accent2 + (30,), width=2)
            # connecting rays
            d.line([(cx - s * 0.5, cy), (cx + s * 0.5, cy)], fill=light + (16,), width=2)
            d.line([(cx, cy - s * 0.5), (cx, cy + s * 0.5)], fill=light + (16,), width=2)
    arr = _comp(arr, lay, blur=0.4)
    # vignette + text-side darkening
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    arr *= (0.72 + 0.28 * np.clip(1 - np.abs(xx / w - 0.5) * 1.1, 0, 1) * np.clip(1 - np.abs(yy / h - 0.5) * 0.9, 0, 1))[..., None]
    return _finish(arr, _path("girih", colors, w, h, seed), seed=seed, noise=1.8)


def rings(colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Orbital rings / ripple lines: good for growth, focus, technology."""
    cols = list(map(_rgb, colors)) + [_rgb("#0B1220")] * 5
    c0, c1, c2, c3, c4 = cols[:5]
    arr = _gradient_array(w, h, c0, c1, "diag")
    arr = _add_blob(arr, c2, 0.76, 0.42, 0.34, 0.44, 0.50)
    arr = _add_blob(arr, c3, 0.94, 0.86, 0.28, 0.36, 0.35)
    rng = np.random.default_rng(seed + 5)
    lay, d = _layer(w, h, 2)
    W, H = w * 2, h * 2
    cx, cy = int(W * 0.72), int(H * 0.50)
    for i in range(14):
        r = int(min(W, H) * (0.10 + i * 0.046))
        start = int(rng.uniform(190, 230))
        end = int(rng.uniform(20, 75)) + 360
        col = (c4 if i % 4 == 0 else c2 if i % 3 == 0 else c3)
        alpha = 125 if i % 4 == 0 else 72 if i % 3 == 0 else 42
        width = 7 if i % 4 == 0 else 4 if i % 3 == 0 else 2
        d.arc([cx - r, cy - r, cx + r, cy + r], start=start, end=end, fill=col + (alpha,), width=width)
    # solid small core + halo
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=c4 + (220,))
    lay2, d2 = _layer(w, h, 2)
    d2.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=c2 + (38,))
    arr = _comp(arr, lay2, blur=18)
    arr = _comp(arr, lay, blur=0.5)
    arr = _add_blob(arr, c4, 0.72, 0.50, 0.09, 0.16, 0.22)
    return _finish(arr, _path("rings", colors, w, h, seed), seed=seed, noise=1.8)


def waves(colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Layered soft wave bands: calm, human, editorial."""
    cols = list(map(_rgb, colors)) + [_rgb("#0B1220")] * 5
    c0, c1, c2, c3, c4 = cols[:5]
    arr = _gradient_array(w, h, c0, c1, "v")
    arr = _add_blob(arr, c2, 0.30, 0.16, 0.50, 0.48, 0.35)
    arr = _add_blob(arr, c3, 0.86, 0.24, 0.34, 0.36, 0.36)
    rng = np.random.default_rng(seed + 3)
    lay, d = _layer(w, h, 2)
    W, H = w * 2, h * 2
    for i in range(7):
        base = H * (0.46 + i * 0.075) + rng.uniform(-40, 40)
        amp = rng.uniform(40, 110) * (0.7 + i * 0.08)
        freq = rng.uniform(1.0, 1.9)
        phase = rng.uniform(0, 6.28)
        pts = [(0, H)]
        for x in range(0, W + 24, 24):
            yy = base + math.sin((x / W) * math.pi * freq + phase) * amp + math.sin((x / W) * math.pi * 2.7 + i) * amp * 0.28
            pts.append((x, yy))
        pts.append((W, H))
        col = [c2, c3, c4, c2, c0, c1, c4][i]
        d.polygon(pts, fill=col + (90 if i < 4 else 130,))
    arr = _comp(arr, lay, blur=2.2)
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    arr *= (1 - 0.25 * np.clip((yy - 0.45) / 0.55, 0, 1))[..., None]
    return _finish(arr, _path("waves", colors, w, h, seed), seed=seed, noise=1.8)


def blocks(colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Bauhaus / editorial geometric composition on paper: great for light covers."""
    cols = list(map(_rgb, colors)) + [_rgb("#F6F1E7")] * 5
    paper, primary, secondary, ink, accent = cols[:5]
    arr = _gradient_array(w, h, paper, _lerp(paper, secondary, 0.12), "diag")
    rng = np.random.default_rng(seed + 9)
    lay, d = _layer(w, h, 2)
    W, H = w * 2, h * 2
    u = min(W, H)
    # big primary quadrant circle
    cx, cy = int(W * 0.66), int(H * 0.56)
    d.pieslice([cx - u * 0.50, cy - u * 0.50, cx + u * 0.50, cy + u * 0.50], start=180, end=360, fill=primary + (242,))
    # secondary circle lower-left
    d.ellipse([int(W * 0.16), int(H * 0.54), int(W * 0.16) + int(u * 0.42), int(H * 0.54) + int(u * 0.42)], fill=secondary + (236,))
    # ink quarter disc bottom right
    d.pieslice([int(W * 0.74), int(H * 0.68), int(W * 0.74) + int(u * 0.46), int(H * 0.68) + int(u * 0.46)], start=180, end=270, fill=ink + (235,))
    # thin outline ring
    d.ellipse([int(W * 0.43), int(H * 0.10), int(W * 0.43) + int(u * 0.36), int(H * 0.10) + int(u * 0.36)], outline=ink + (190,), width=6)
    # diagonal line
    d.line([(int(W * 0.08), int(H * 0.88)), (int(W * 0.46), int(H * 0.12))], fill=ink + (170,), width=5)
    # accent small circle
    d.ellipse([int(W * 0.84), int(H * 0.16), int(W * 0.84) + int(u * 0.085), int(H * 0.16) + int(u * 0.085)], fill=accent + (245,))
    # dot grid
    for gx in range(7):
        for gy in range(4):
            px, py = int(W * 0.07) + gx * int(u * 0.032), int(H * 0.12) + gy * int(u * 0.032)
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=ink + (95,))
    # small outline square rotated
    cx2, cy2, r = int(W * 0.26), int(H * 0.26), int(u * 0.10)
    d.polygon([(cx2 + r * math.cos(math.pi / 4 + k * math.pi / 2), cy2 + r * math.sin(math.pi / 4 + k * math.pi / 2)) for k in range(4)], outline=ink + (150,), width=4)
    arr = _comp(arr, lay, blur=0.35)
    return _finish(arr, _path("blocks", colors, w, h, seed), seed=seed, noise=2.8)


def grid(colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Retro-futurist horizon grid with a glowing sun: technology / horizon metaphors."""
    cols = list(map(_rgb, colors)) + [_rgb("#0B1220")] * 5
    c0, c1, c2, c3, c4 = cols[:5]
    arr = _gradient_array(w, h, c0, c1, "v")
    arr = _add_blob(arr, c2, 0.74, 0.40, 0.22, 0.35, 0.55)
    arr = _add_blob(arr, c3, 0.84, 0.32, 0.30, 0.45, 0.22)
    lay, d = _layer(w, h, 2)
    W, H = w * 2, h * 2
    horizon = int(H * 0.60)
    # sun disc with horizontal cut stripes
    cx, cy, r = int(W * 0.73), horizon - int(H * 0.10), int(H * 0.24)
    sun, ds = _layer(w, h, 2)
    ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c4 + (240,))
    for i in range(8):
        yy = cy + int(r * 0.10) + i * int(r * 0.15)
        ds.rectangle([cx - r - 4, yy, cx + r + 4, yy + int(6 + i * 2.4)], fill=(0, 0, 0, 0))
    arr = _comp(arr, sun, blur=0.6)
    # glowing halo
    lay2, d2 = _layer(w, h, 2)
    d2.ellipse([cx - r - 60, cy - r - 60, cx + r + 60, cy + r + 60], fill=c4 + (34,))
    arr = _comp(arr, lay2, blur=42)
    # perspective lines
    vx, vy = int(W * 0.50), horizon
    for i in range(-14, 15):
        x_end = int(W * 0.5 + i * W * 0.085)
        d.line([(vx, vy), (x_end, H)], fill=c2 + (62,), width=2)
    for i in range(1, 15):
        yy = int(horizon + (H - horizon) * (i / 14) ** 1.85)
        d.line([(0, yy), (W, yy)], fill=c2 + (54,), width=2)
    d.line([(0, horizon), (W, horizon)], fill=c4 + (120,), width=3)
    arr = _comp(arr, lay, blur=0.25)
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    arr *= (1 - 0.28 * np.clip((yy - 0.55) / 0.45, 0, 1))[..., None]
    return _finish(arr, _path("grid", colors, w, h, seed), seed=seed, noise=1.6)


STYLES = {"mesh": mesh, "girih": girih, "rings": rings, "waves": waves, "blocks": blocks, "grid": grid}


def generate(style: str, colors: Sequence, w: int = 1600, h: int = 900, seed: int = 0) -> Path:
    """Dispatch. Unknown styles fall back to mesh."""
    fn = STYLES.get(style, mesh)
    return fn(colors, w=w, h=h, seed=seed)


if __name__ == "__main__":
    import sys
    style = sys.argv[1] if len(sys.argv) > 1 else "girih"
    sample = ["#101B2D", "#0E7C7B", "#E3A83B", "#C65D3B", "#F6F1E7"]
    print(generate(style, sample, seed=1))
