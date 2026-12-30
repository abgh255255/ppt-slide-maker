#!/usr/bin/env python3
"""Colorize bundled Lucide SVG icons to transparent PNGs (cached).

Uses ``resvg-py`` (pure wheel, no system libraries). Falls back to ``cairosvg`` or
to a tiny built-in PNG fallback if neither is available.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = ROOT / "assets" / "icons"
CACHE_DIR = ROOT / "assets" / "_cache" / "icons"
FALLBACKS = ["sparkles", "circle", "target"]


def _hex(color) -> str:
    if isinstance(color, str):
        return "#" + color.lstrip("#").upper()
    return "#%02X%02X%02X" % tuple(int(v) for v in color)


def _render(svg: str, out: Path, size: int) -> bool:
    try:
        import resvg_py  # type: ignore
        data = resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)
        out.write_bytes(bytes(data))
        return True
    except Exception:
        pass
    try:
        import cairosvg  # type: ignore
        cairosvg.svg2png(bytestring=svg.encode("utf8"), write_to=str(out), output_width=size, output_height=size)
        return True
    except Exception:
        pass
    try:
        # last resort: draw a filled rounded square so the deck still builds
        from PIL import Image, ImageDraw
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([size * 0.18, size * 0.18, size * 0.82, size * 0.82], radius=size * 0.16, outline=_hex("#101B2D"), width=max(2, size // 12))
        img.save(out)
        return True
    except Exception:
        return False


def icon_exists(name: str) -> bool:
    return (ICON_DIR / f"{name}.svg").exists()


def get_icon(name: str, color="#101B2D", size: int = 256) -> Path:
    """Return path to a transparent PNG of Lucide *name* in *color*."""
    name = (name or "").strip().lower().replace("_", "-").replace(" ", "-")
    if not icon_exists(name):
        name = next((f for f in FALLBACKS if icon_exists(f)), "sparkles")
    col = _hex(color)
    key = hashlib.sha1(f"{name}|{col}|{size}".encode()).hexdigest()[:8]
    out = CACHE_DIR / f"{name}_{col.lstrip('#')}_{key}.png"
    if out.exists() and out.stat().st_size > 100:
        return out
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    svg = (ICON_DIR / f"{name}.svg").read_text(encoding="utf8")
    svg = svg.replace("currentColor", col)
    if 'width="24"' in svg:
        svg = svg.replace('width="24"', f'width="{size}"', 1).replace('height="24"', f'height="{size}"', 1)
    _render(svg, out, size)
    return out


def list_icons() -> list[str]:
    return sorted(p.stem for p in ICON_DIR.glob("*.svg"))


if __name__ == "__main__":
    import sys
    n = sys.argv[1] if len(sys.argv) > 1 else "target"
    print(get_icon(n, sys.argv[2] if len(sys.argv) > 2 else "#0E7C7B"))
