#!/usr/bin/env python3
"""Core toolkit for the slide-maker skill: theme, editable text/shapes/pictures,
charts, chrome and slide assembly. Layout functions live in ``layouts.py``.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

import art
import icons
import images
import motion

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
FONT_DIR = ASSETS / "fonts"
THEMES: dict[str, dict] = json.loads((ASSETS / "themes.json").read_text(encoding="utf8"))

def normalize_tokens(colors: dict, theme: dict | None = None) -> dict:
    """Return a copy of a theme's color map with the semantic token set filled in.

    Token roles (v2): page / surface / surface_alt / ink / muted / line / primary /
    primary_tint / highlight_bg / secondary / accent / hero_bg (= dark_bg) / hero_ink
    (= on_dark) / photo_tint / art_duotone. Layouts read these through fallbacks so older
    custom themes keep working.
    """
    theme = theme or {}
    c = dict(colors or {})
    c.setdefault("surface_alt", c.get("bg_alt") or c.get("surface"))
    c.setdefault("bg_alt", c["surface_alt"])
    c.setdefault("on_dark", c.get("hero_ink"))
    c.setdefault("dark_bg", c.get("hero_bg"))
    c.setdefault("highlight_bg", c.get("primary_tint") or c.get("surface"))
    c.setdefault("photo_tint", c.get("primary"))
    c.setdefault("art_duotone", [c.get("dark_bg"), c.get("secondary")])
    return c


W, H = 13.333, 7.5
ML = 0.72                      # left/right page margin
CW = W - 2 * ML                # content width
CONTENT_BOTTOM = 6.72

FA_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
LATIN_RE = re.compile(r"[A-Za-z]")
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

FA_FONTS = {
    "regular": ("Vazirmatn", False),
    "medium": ("Vazirmatn Medium", False),
    "semibold": ("Vazirmatn SemiBold", False),
    "bold": ("Vazirmatn", True),
    "extrabold": ("Vazirmatn ExtraBold", False),
    "black": ("Vazirmatn Black", False),
}
LATIN_FONTS = {
    "regular": ("Poppins", False),
    "medium": ("Poppins Medium", False),
    "semibold": ("Poppins SemiBold", False),
    "bold": ("Poppins", True),
    "extrabold": ("Poppins", True),
    "black": ("Poppins", True),
}
FONT_FILES = {
    ("fa", "regular"): "Vazirmatn-Regular.ttf",
    ("fa", "medium"): "Vazirmatn-Medium.ttf",
    ("fa", "semibold"): "Vazirmatn-SemiBold.ttf",
    ("fa", "bold"): "Vazirmatn-Bold.ttf",
    ("fa", "extrabold"): "Vazirmatn-ExtraBold.ttf",
    ("fa", "black"): "Vazirmatn-Black.ttf",
    ("latin", "regular"): "Poppins-Regular.ttf",
    ("latin", "medium"): "Poppins-Medium.ttf",
    ("latin", "semibold"): "Poppins-SemiBold.ttf",
    ("latin", "bold"): "Poppins-Bold.ttf",
    ("latin", "extrabold"): "Poppins-Bold.ttf",
    ("latin", "black"): "Poppins-Bold.ttf",
}
# Display / serif faces (typography 2.0). ``face`` is chosen per text box or paragraph:
#   body (default) | display (headlines, statements, big numbers) | serif (Latin serif accents)
FA_DISPLAY_FONTS = {
    "regular": ("Estedad Display", True),
    "medium": ("Estedad Display", True),
    "semibold": ("Estedad Display", True),
    "bold": ("Estedad Display", True),
    "extrabold": ("Estedad Display Black", False),
    "black": ("Estedad Display Black", False),
}
LATIN_DISPLAY_FONTS = {
    "regular": ("Fraunces Display", False),
    "medium": ("Fraunces Display", False),
    "semibold": ("Fraunces Display", False),
    "bold": ("Fraunces Display", True),
    "extrabold": ("Fraunces Display", True),
    "black": ("Fraunces Display", True),
}
FONT_FILES_BY_FACE = {
    "body": FONT_FILES,
    "display": {
        ("fa", "regular"): "EstedadDisplay-Bold.ttf",
        ("fa", "medium"): "EstedadDisplay-Bold.ttf",
        ("fa", "semibold"): "EstedadDisplay-Bold.ttf",
        ("fa", "bold"): "EstedadDisplay-Bold.ttf",
        ("fa", "extrabold"): "EstedadDisplayBlack-Regular.ttf",
        ("fa", "black"): "EstedadDisplayBlack-Regular.ttf",
        ("latin", "regular"): "FrauncesDisplay-Regular.ttf",
        ("latin", "medium"): "FrauncesDisplay-Regular.ttf",
        ("latin", "semibold"): "FrauncesDisplay-Regular.ttf",
        ("latin", "bold"): "FrauncesDisplay-Bold.ttf",
        ("latin", "extrabold"): "FrauncesDisplay-Bold.ttf",
        ("latin", "black"): "FrauncesDisplay-Bold.ttf",
    },
    "serif": {
        ("fa", "regular"): "Vazirmatn-Regular.ttf",
        ("fa", "medium"): "Vazirmatn-Medium.ttf",
        ("fa", "semibold"): "Vazirmatn-SemiBold.ttf",
        ("fa", "bold"): "Vazirmatn-Bold.ttf",
        ("fa", "extrabold"): "Vazirmatn-ExtraBold.ttf",
        ("fa", "black"): "Vazirmatn-Black.ttf",
        ("latin", "regular"): "FrauncesDisplay-Regular.ttf",
        ("latin", "medium"): "FrauncesDisplay-Regular.ttf",
        ("latin", "semibold"): "FrauncesDisplay-Regular.ttf",
        ("latin", "bold"): "FrauncesDisplay-Bold.ttf",
        ("latin", "extrabold"): "FrauncesDisplay-Bold.ttf",
        ("latin", "black"): "FrauncesDisplay-Bold.ttf",
    },
}
WEIGHT_ALIASES = {"normal": "regular", "semi": "semibold", "heavy": "extrabold", "light": "regular"}

SHAPES = {
    "rect": MSO_SHAPE.RECTANGLE,
    "round": MSO_SHAPE.ROUNDED_RECTANGLE,
    "pill": MSO_SHAPE.ROUNDED_RECTANGLE,
    "circle": MSO_SHAPE.OVAL,
    "oval": MSO_SHAPE.OVAL,
    "triangle": MSO_SHAPE.ISOSCELES_TRIANGLE,
    "diamond": MSO_SHAPE.DIAMOND,
    "chevron": MSO_SHAPE.CHEVRON,
}


# --------------------------------------------------------------------------- colors
def hx(color) -> str:
    """Normalize '#rrggbb' / 'rrggbb' to 'RRGGBB'."""
    if isinstance(color, (tuple, list)):
        color = color[0]
    return str(color).lstrip("#").upper()[:6]


def rgb(color) -> RGBColor:
    return RGBColor.from_string(hx(color))


def blend_hex(a, b, t: float = 0.5) -> str:
    """Mix two hex colours (``t`` = weight of ``b``) and return ``RRGGBB``."""
    a, b = hx(a), hx(b)
    t = max(0.0, min(1.0, float(t)))
    out = []
    for i in (0, 2, 4):
        av, bv = int(a[i:i + 2], 16), int(b[i:i + 2], 16)
        out.append(f"{int(round(av * (1 - t) + bv * t)):02X}")
    return "".join(out)


def has_fa(text: str) -> bool:
    return bool(FA_RE.search(text or ""))


def has_latin(text: str) -> bool:
    return bool(LATIN_RE.search(text or ""))


def norm_weight(w: str | None) -> str:
    w = (w or "regular").lower()
    return WEIGHT_ALIASES.get(w, w)


def loc_num(value, fa: bool = True) -> str:
    s = str(value)
    return s.translate(FA_DIGITS) if fa else s


def pad2(value, fa: bool = True) -> str:
    return loc_num(f"{int(value):02d}", fa)


def text_width(text: str, size: float, weight: str = "regular", script: str | None = None, face: str = "body") -> float:
    """Approximate rendered width in inches of a single-line string."""
    script = script or ("fa" if has_fa(text) else "latin")
    f = _pil_font(script, norm_weight(weight), max(8, int(round(size))), face)
    lines = str(text).split("\n") or [""]
    return max(f.getlength(line) for line in lines) / 72.0


def estimate_lines(text: str, size: float, width_in: float, weight: str = "regular", face: str = "body") -> int:
    """Rough line count for height budgeting (uses bundled font metrics)."""
    script = "fa" if has_fa(text) else "latin"
    f = _pil_font(script, norm_weight(weight), max(8, int(round(size))), face)
    limit = width_in * 72
    lines, cur = 1, 0.0
    for si, seg in enumerate(text.split("\n")):
        if si > 0:
            lines += 1
            cur = 0.0
        for wi, word in enumerate(seg.split(" ")):
            tok = (" " if wi > 0 else "") + word
            wl = f.getlength(tok)
            if cur > 0 and cur + wl > limit:
                lines += 1
                cur = f.getlength(word)
            else:
                cur += wl
    return lines


@lru_cache(maxsize=512)
def _pil_font(script: str, weight: str, size: int, face: str = "body"):
    files = FONT_FILES_BY_FACE.get(face, FONT_FILES)
    fallback = files[("fa" if script == "fa" else "latin", "regular")]
    path = FONT_DIR / files.get((script, weight), fallback)
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        try:
            return ImageFont.truetype(str(FONT_DIR / fallback), size)
        except Exception:
            return ImageFont.load_default()


# --------------------------------------------------------------------------- visuals
@dataclass
class Visual:
    path: Path
    is_art: bool = False
    credit: str = ""
    # None = no alt text was supplied (validate_pptx flags it); "" = decorative
    alt: str | None = None

    def flipped(self) -> "Visual":
        return self


def _alpha_el(parent, alpha: float | None):
    if alpha is None:
        return
    el = etree.SubElement(parent, qn("a:alpha"))
    el.set("val", str(int(max(0, min(100, alpha)) * 1000)))


def _set_grad(shape, angle: float, stops: Sequence[Sequence]):
    """stops: [(pos 0-100, color, alpha 0-100), ...]"""
    spPr = shape._element.spPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill", "a:grpFill"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    parts = [f'<a:gradFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" rotWithShape="1"><a:gsLst>']
    for pos, color, alpha in stops:
        a = "" if alpha is None or alpha >= 100 else f'<a:alpha val="{int(max(0, alpha) * 1000)}"/>'
        parts.append(f'<a:gs pos="{int(pos * 1000)}"><a:srgbClr val="{hx(color)}">{a}</a:srgbClr></a:gs>')
    parts.append(f'</a:gsLst><a:lin ang="{int(angle * 60000)}" scaled="0"/></a:gradFill>')
    grad = etree.fromstring("".join(parts))
    ln = spPr.find(qn("a:ln"))
    if ln is not None:
        ln.addprevious(grad)
    else:
        spPr.append(grad)


def _apply_shadow(shape, color="#000000", alpha=16, blur=20, dist=6, direction=90):
    spPr = shape._element.spPr
    for el in spPr.findall(qn("a:effectLst")):
        spPr.remove(el)
    effect = etree.fromstring(
        f'<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<a:outerShdw blurRad="{int(blur * 12700)}" dist="{int(dist * 12700)}" dir="{int(direction * 60000)}" algn="t" rotWithShape="0">'
        f'<a:srgbClr val="{hx(color)}"><a:alpha val="{int(alpha * 1000)}"/></a:srgbClr></a:outerShdw></a:effectLst>'
    )
    ln = spPr.find(qn("a:ln"))
    if ln is not None:
        ln.addnext(effect)
    else:
        spPr.append(effect)


def _strip_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


# --------------------------------------------------------------------------- base template
def _load_base_presentation(base: str | Path):
    """Open a .pptx or .potx template so the built deck inherits its master,
    layouts, theme fonts/colours and master decorations (logo, footer shapes)."""
    p = Path(base)
    if not p.exists():
        raise FileNotFoundError(f"base template not found: {p}")
    if p.suffix.lower() == ".potx":
        import tempfile
        import zipfile
        # python-pptx refuses the .potx content type; rewrite it to .pptx in a temp copy
        tmp = Path(tempfile.mkdtemp(prefix="slide-maker-")) / (p.stem + ".pptx")
        with zipfile.ZipFile(p) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "[Content_Types].xml":
                    data = data.replace(b"presentationml.template.main+xml", b"presentationml.presentation.main+xml")
                zout.writestr(item, data)
        return Presentation(str(tmp))
    return Presentation(str(p))


def _pick_blank_layout(prs):
    layouts = list(prs.slide_layouts)
    for lay in layouts:
        if (lay.name or "").strip().lower() in ("blank", "empty", "خالی"):
            return lay
    return min(layouts, key=lambda l: len(l.placeholders))


# --------------------------------------------------------------------------- Deck
class Deck:
    def __init__(self, spec: dict, base_dir: str | Path | None = None, motion_on: bool = True,
                 base: str | Path | None = None):
        self.spec = spec
        meta = spec.get("meta", spec) or {}
        self.base_dir = Path(base_dir or ".")
        self.lang = meta.get("language") or spec.get("language") or "fa"
        direction = meta.get("direction") or spec.get("direction") or ("rtl" if self.lang == "fa" else "ltr")
        self.rtl = str(direction).lower() == "rtl"
        self.fa_digits = (self.lang == "fa") or bool(meta.get("fa_digits", False))
        self.theme_key = meta.get("theme") or meta.get("style") or spec.get("theme") or "saffron-teal"
        if self.theme_key not in THEMES:
            self.theme_key = "saffron-teal"
        self.theme = THEMES[self.theme_key]
        self.c = normalize_tokens(self.theme["colors"], self.theme)
        self.dark = bool(self.theme.get("dark_slides"))
        # flat editorial mode: no drop shadows, near-square corners, no gradient art
        self.flat = bool(meta.get("flat", self.theme.get("flat", False)))
        self.flat_radius = float(self.theme.get("radius", 0.05))
        self.art_default = meta.get("art_style") or self.theme.get("art", "mesh")
        self.header_style = meta.get("header_style") or "standard"
        self.brand = spec.get("brand") or {}
        self.slides = spec.get("slides") or []
        self.motion_on = bool(motion_on and meta.get("motion", True) is not False and spec.get("motion", True) is not False)
        self.morph_on = bool(meta.get("morph", True) is not False and spec.get("morph", True) is not False)
        self.anim: list[tuple[Any, str, int, int]] = []
        self.credits: list[str] = []
        self.report: list[dict] = []
        self.cur_section = ""
        self.cur_spec: dict = {}
        self.visual_seed = 0

        self.base = str(Path(base).resolve()) if base else None
        self.prs = _load_base_presentation(base) if base else Presentation()
        if base:
            # a template is a starting point, not extra content: drop its slides but keep master/layouts/theme
            sld_ids = self.prs.slides._sldIdLst
            if sld_ids is not None:
                for sld_id in list(sld_ids):
                    rId = sld_id.get(qn("r:id"))
                    sld_ids.remove(sld_id)
                    try:
                        self.prs.part.drop_rel(rId)
                    except Exception:
                        pass
        # layouts are authored for 16:9 13.333 x 7.5 in; force the canvas so geometry stays valid on any base
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.blank_layout = _pick_blank_layout(self.prs)
        m = self.spec.get("meta", self.spec) or {}
        self.prs.core_properties.title = str(m.get("title") or spec.get("title") or "Presentation")
        self.prs.core_properties.author = str(m.get("author") or self.brand.get("name") or "slide-maker")
        self.prs.core_properties.language = "fa-IR" if self.lang == "fa" else "en-US"

    def apply_theme(self, key: str):
        """Switch the active theme (used by style proposals to show several looks in one deck)."""
        if key not in THEMES:
            return
        self.theme_key = key
        self.theme = THEMES[key]
        self.c = normalize_tokens(self.theme["colors"], self.theme)
        self.dark = bool(self.theme.get("dark_slides"))
        self.flat = bool(self.spec.get("meta", {}).get("flat", self.theme.get("flat", False)))
        self.flat_radius = float(self.theme.get("radius", 0.05))

    def hl(self, solid: bool = False, tone: str | None = None) -> dict:
        """Highlight palette.

        Default highlight = tinted surface + accent bar + filled accent chip. Full-fill is
        reserved for ONE key element per slide (pass ``solid=True`` or ``"solid": true``).
        ``tone`` selects the solid fill: primary (default), accent (secondary) or dark (hero_bg).
        """
        c = self.c
        if solid:
            if tone == "accent":
                bg, ink = c["secondary"], c["secondary_ink"]
                chip_bg, chip_ink = c.get("hero_bg", c["ink"]), c.get("hero_ink", c["surface"])
                bar, accent = c.get("surface_alt", c["surface"]), ink
            elif tone == "dark":
                bg, ink = c.get("dark_bg", c["hero_bg"]), c.get("on_dark", c["hero_ink"])
                chip_bg, chip_ink = c["secondary"], c["secondary_ink"]
                bar, accent = c["secondary"], c["secondary"]
            else:
                bg, ink = c["primary"], c["primary_ink"]
                chip_bg, chip_ink = c["secondary"], c["secondary_ink"]
                bar, accent = c["secondary"], c["secondary"]
            return {"bg": bg, "ink": ink, "muted": ink, "accent": accent, "chip_bg": chip_bg,
                    "chip_ink": chip_ink, "bar": bar, "line": None, "solid": True}
        bg = c.get("highlight_bg") or c.get("primary_tint") or c["surface"]
        return {"bg": bg, "ink": c["ink"], "muted": c["muted"], "accent": c["primary"],
                "chip_bg": c["primary"], "chip_ink": c["primary_ink"], "bar": c["primary"],
                "line": c.get("line"), "solid": False}

    # -------------------------------------------------------------- geometry helpers
    def x_start(self, w: float) -> float:
        return W - ML - w if self.rtl else ML

    def x_end(self, w: float) -> float:
        return ML if self.rtl else W - ML - w

    def slots(self, widths: Sequence[float], gap: float, x: float | None = None, total: float | None = None) -> list[tuple[float, float]]:
        """Place boxes left→right then return them in reading order (RTL reverses)."""
        widths = [float(v) for v in widths]
        if total is None:
            total = sum(widths) + gap * (len(widths) - 1)
        if x is None:
            x = self.x_start(total)
        out, cx = [], x
        # In RTL the first reading item sits at the right edge, so lay the widths
        # out left→right in reverse order, then return them in reading order.
        for wv in (list(reversed(widths)) if self.rtl else widths):
            out.append((cx, wv))
            cx += wv + gap
        if self.rtl:
            out.reverse()
        return out

    def equal_slots(self, n: int, gap: float, x: float | None = None, total: float | None = None) -> list[tuple[float, float]]:
        total = CW if total is None else total
        wv = (total - gap * (n - 1)) / n
        return self.slots([wv] * n, gap, x=x, total=total)

    # -------------------------------------------------------------- motion helpers
    def a(self, target, effect: str = "float", gap: int = 70, dur: int = 420):
        targets = target if isinstance(target, (list, tuple)) else [target]
        for t in targets:
            if t is None:
                continue
            self.anim.append((t, effect, int(gap), int(dur)))

    # -------------------------------------------------------------- primitives
    def add_shape(self, shapes, kind: str, x: float, y: float, w: float, h: float, *, fill=None, alpha: float = 100,
                  grad=None, line=None, line_w: float = 1.0, line_alpha: float = 100, radius: float | None = None,
                  name: str | None = None, shadow: dict | None = None, dash: str | None = None):
        shp = shapes.add_shape(SHAPES.get(kind, MSO_SHAPE.RECTANGLE), Inches(x), Inches(y), Inches(w), Inches(h))
        _strip_style(shp)
        if name:
            shp.name = name
        if kind == "round":
            rad = 0.14 if radius is None else radius
            if self.flat:
                rad = min(rad, self.flat_radius)
            try:
                shp.adjustments[0] = max(0.0, min(0.5, rad / max(0.02, min(w, h))))
            except Exception:
                pass
        elif kind == "pill":
            try:
                shp.adjustments[0] = 0.5
            except Exception:
                pass
        if grad is not None:
            angle, stops = grad
            _set_grad(shp, angle, stops)
        elif fill is None:
            shp.fill.background()
        else:
            shp.fill.solid()
            shp.fill.fore_color.rgb = rgb(fill)
            if alpha < 100:
                sf = shp._element.spPr.find(qn("a:solidFill"))
                if sf is not None:
                    _alpha_el(sf.find(qn("a:srgbClr")), alpha)
        if line is None:
            shp.line.fill.background()
        else:
            shp.line.color.rgb = rgb(line)
            shp.line.width = Pt(line_w)
            if dash:
                ln = shp._element.spPr.find(qn("a:ln"))
                if ln is not None:
                    prst = etree.SubElement(ln, qn("a:prstDash"))
                    prst.set("val", dash)
            if line_alpha < 100:
                ln = shp._element.spPr.find(qn("a:ln"))
                if ln is not None:
                    clr = ln.find(qn("a:solidFill"))
                    if clr is not None:
                        _alpha_el(clr.find(qn("a:srgbClr")), line_alpha)
        if shadow and not self.flat:
            _apply_shadow(shp, **shadow)
        return shp

    def add_text(self, shapes, x: float, y: float, w: float, h: float, paras, *, anchor: str = "top", fit: bool = True,
                 margin: float = 0.0, line: float = 1.28, align: str = "start", name: str | None = None,
                 wrap: bool = True, min_scale: float = 0.62, size: float = 14, weight: str = "regular",
                 color: str | None = None, alpha: float | None = None, script: str | None = None):
        """Add an editable text box. ``paras`` is a str, dict or list of dicts/strs."""
        if isinstance(paras, (str, Mapping)):
            paras = [paras]
        base_color = color or self.c.get("ink")
        norm: list[dict] = []
        for raw in paras:
            p = {"text": raw} if isinstance(raw, str) else dict(raw)
            p.setdefault("size", size)
            p.setdefault("weight", weight)
            p.setdefault("color", base_color)
            p.setdefault("alpha", alpha)
            p.setdefault("line", line)
            p.setdefault("align", align)
            p.setdefault("space_before", 0)
            p.setdefault("space_after", 0)
            p.setdefault("bullet", False)
            p["size"] = float(p["size"])
            norm.append(p)

        default_script = script or ("fa" if self.rtl else "latin")

        def run_spec(p: dict) -> list[dict]:
            runs = p.get("runs")
            if not runs:
                runs = [{"text": p.get("text", "")}]
            out = []
            if p.get("bullet"):
                out.append({"text": "•  ", "color": p.get("bullet_color", self.c["secondary"]), "weight": "bold", "size": p["size"] * 1.05,
                            "script": "latin" if not self.rtl else "fa"})
            for r in runs:
                rr = {"text": r} if isinstance(r, str) else dict(r)
                rr.setdefault("size", p["size"])
                rr.setdefault("weight", p["weight"])
                rr.setdefault("color", p["color"])
                rr.setdefault("alpha", p.get("alpha"))
                rr.setdefault("face", p.get("face", "body"))
                if not rr.get("script"):
                    t = rr["text"]
                    rr["script"] = "fa" if has_fa(t) else ("latin" if has_latin(t) or any(ch.isdigit() for ch in t) else default_script)
                out.append(rr)
            return out

        scale = 1.0
        if fit and wrap:
            avail_h = max(0.05, h * 72)
            avail_w = max(0.2, (w - 2 * margin) * 72)
            for _ in range(16):
                total_h = 0.0
                for p in norm:
                    runs = run_spec(p)
                    lines = 1
                    cur = 0.0
                    for rr in runs:
                        f = _pil_font(rr["script"] if rr["script"] in ("fa", "latin") else "fa", norm_weight(rr["weight"]), max(8, int(round(rr["size"] * scale))), rr.get("face", "body"))
                        for si, seg in enumerate(str(rr["text"]).split("\n")):
                            if si > 0:
                                lines += 1
                                cur = 0.0
                            for wi, word in enumerate(seg.split(" ")):
                                tok = (" " if wi > 0 else "") + word
                                wl = f.getlength(tok) * 1.02
                                if cur > 0 and cur + wl > avail_w:
                                    lines += 1
                                    cur = f.getlength(word)
                                else:
                                    cur += wl
                    total_h += lines * p["size"] * scale * float(p["line"]) + p["space_before"] + p["space_after"]
                if total_h <= avail_h + 1.0:
                    break
                scale *= 0.94
                if scale < min_scale:
                    break
        elif fit and not wrap:
            avail_w = max(0.2, (w - 2 * margin) * 72)
            for _ in range(14):
                width = 0.0
                for p in norm:
                    for rr in run_spec(p):
                        f = _pil_font(rr["script"] if rr["script"] in ("fa", "latin") else "fa", norm_weight(rr["weight"]), max(8, int(round(rr["size"] * scale))), rr.get("face", "body"))
                        width += f.getlength(str(rr["text"]).replace("\n", " ")) * 1.02
                if width <= avail_w:
                    break
                scale *= 0.94
                if scale < min_scale:
                    break

        tb = shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            tb.name = name
        tf = tb.text_frame
        tf.word_wrap = bool(wrap)
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "center": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
        tf.margin_left = tf.margin_right = Inches(margin)
        tf.margin_top = tf.margin_bottom = Inches(0)

        for pi, p in enumerate(norm):
            para = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
            runs = run_spec(p)
            full_text = "".join(str(r["text"]) for r in runs)
            p_rtl = has_fa(full_text) or (self.rtl and not has_latin(full_text))
            al = p.get("align", "start")
            if al == "start":
                para.alignment = PP_ALIGN.RIGHT if self.rtl else PP_ALIGN.LEFT
            elif al == "end":
                para.alignment = PP_ALIGN.LEFT if self.rtl else PP_ALIGN.RIGHT
            else:
                para.alignment = PP_ALIGN.CENTER
            pPr = para._p.get_or_add_pPr()
            if p_rtl:
                pPr.set("rtl", "1")
            para.line_spacing = float(p["line"])
            para.space_before = Pt(p.get("space_before", 0))
            para.space_after = Pt(p.get("space_after", 0))
            for rr in runs:
                text = str(rr["text"])
                if text == "":
                    continue
                run = para.add_run()
                run.text = text
                f = run.font
                script_name = rr["script"] if rr["script"] in ("fa", "latin") else "fa"
                wt = norm_weight(rr["weight"])
                face = rr.get("face", "body")
                if face == "display":
                    fam, is_bold = (FA_DISPLAY_FONTS if script_name == "fa" else LATIN_DISPLAY_FONTS).get(
                        wt, ("Estedad Display" if script_name == "fa" else "Fraunces Display", script_name == "fa"))
                elif face == "serif":
                    if script_name == "latin":
                        fam, is_bold = LATIN_DISPLAY_FONTS.get(wt, ("Fraunces Display", False))
                    else:
                        fam, is_bold = FA_FONTS.get(wt, ("Vazirmatn", False))
                else:
                    fam, is_bold = (FA_FONTS if script_name == "fa" else LATIN_FONTS).get(
                        wt, ("Vazirmatn", False) if script_name == "fa" else ("Poppins", False))
                f.size = Pt(round(rr["size"] * scale, 1))
                f.name = fam
                f.bold = is_bold
                f.color.rgb = rgb(rr["color"])
                rPr = run._r.get_or_add_rPr()
                rPr.set("lang", "fa-IR" if script_name == "fa" else "en-US")
                if rr.get("alpha") is not None and float(rr["alpha"]) < 100:
                    sf = rPr.find(qn("a:solidFill"))
                    if sf is not None:
                        _alpha_el(sf.find(qn("a:srgbClr")), float(rr["alpha"]))
                cs = etree.SubElement(rPr, qn("a:cs"))
                cs_fam = (FA_DISPLAY_FONTS if face == "display" else FA_FONTS).get(wt, (FA_DISPLAY_FONTS["bold"][0] if face == "display" else "Vazirmatn", script_name == "fa"))[0]
                cs.set("typeface", cs_fam)
                if rr.get("spacing"):
                    rPr.set("spc", str(int(rr["spacing"] * 100)))
        return tb

    # -------------------------------------------------------------- pictures
    def add_picture(self, shapes, path, x: float, y: float, w: float, h: float, *, name: str | None = None,
                    focus: tuple[float, float] = (0.5, 0.5), radius: float = 0.0, geom: str = "rect",
                    flip_h: bool = False, flip_v: bool = False, shadow: dict | None = None,
                    alt: str | None = None):
        """Place a picture. ``alt`` sets the accessibility description; pass the
        empty string for purely decorative art (screen readers skip it)."""
        path = Path(path)
        pic = shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            pic.name = name
        if alt is not None:
            pic._element.nvPicPr.cNvPr.set("descr", str(alt))
        try:
            with Image.open(path) as im:
                iw, ih = im.size
            ia, ba = iw / ih, w / h
            fx, fy = focus
            if ia > ba:
                total = 1 - ba / ia
                pic.crop_left = total * fx
                pic.crop_right = total * (1 - fx)
            elif ia < ba:
                total = 1 - ia / ba
                pic.crop_top = total * fy
                pic.crop_bottom = total * (1 - fy)
        except Exception:
            pass
        if self.flat and geom != "circle" and radius > self.flat_radius:
            radius = self.flat_radius
        spPr = pic._element.spPr
        prstGeom = spPr.find(qn("a:prstGeom"))
        if prstGeom is not None and (geom == "circle" or radius > 0):
            prstGeom.set("prst", "ellipse" if geom == "circle" else "roundRect")
            av = prstGeom.find(qn("a:avLst"))
            if av is not None:
                for gd in list(av):
                    av.remove(gd)
                if geom != "circle":
                    gd = etree.SubElement(av, qn("a:gd"))
                    gd.set("name", "adj")
                    gd.set("fmla", f"val {int(min(0.5, radius / max(0.02, min(w, h))) * 100000)}")
        xfrm = spPr.find(qn("a:xfrm"))
        if xfrm is not None:
            if flip_h:
                xfrm.set("flipH", "1")
            if flip_v:
                xfrm.set("flipV", "1")
        if shadow and not self.flat:
            _apply_shadow(pic, **shadow)
        return pic

    def icon(self, shapes, name: str, x: float, y: float, size: float, color: str):
        path = icons.get_icon(name, color, 256)
        pic = shapes.add_picture(str(path), Inches(x), Inches(y), Inches(size), Inches(size))
        pic._element.nvPicPr.cNvPr.set("descr", "")
        return pic

    # -------------------------------------------------------------- visuals
    def resolve_visual(self, image_spec, w: float, h: float, *, prefer_photo: bool = True, role: str = "visual",
                       alt: str | None = None) -> Visual:
        spec = image_spec
        if isinstance(spec, str):
            p = Path(spec)
            spec = {"path": spec} if p.exists() else {"query": spec}
        spec = dict(spec or {})
        alt_text = spec["alt"] if "alt" in spec else alt
        if spec.get("path"):
            p = Path(spec["path"])
            if not p.is_absolute():
                p = (self.base_dir / p).resolve()
            if p.exists():
                if spec.get("duotone"):
                    duo = spec["duotone"]
                    dk, lt = (duo if isinstance(duo, (list, tuple)) and len(duo) == 2
                              else (self.c.get("dark_bg", self.c["hero_bg"]), self.c.get("secondary")))
                    try:
                        p = images.duotone(p, hx(dk), hx(lt))
                        return Visual(p, False, "", alt_text)
                    except Exception:
                        pass
                return Visual(p, False, "", alt_text)
        if spec.get("query") and prefer_photo:
            cache_key = spec.get("cache_key")
            try:
                photo = images.fetch_photo(str(spec["query"]), orientation=spec.get("orientation", "landscape"),
                                           cache_key=cache_key, min_width=int(spec.get("min_width", 900)))
            except Exception:
                photo = None
            if photo is not None:
                credit = photo.credit_line()
                if credit and credit not in self.credits:
                    self.credits.append(credit)
                ppath = Path(photo.path)
                if spec.get("duotone") or self.theme.get("duotone_photos"):
                    duo = spec.get("duotone")
                    if isinstance(duo, (list, tuple)) and len(duo) == 2:
                        dk, lt = duo
                    else:
                        dk, lt = self.c.get("dark_bg", self.c["hero_bg"]), self.c.get("secondary")
                    try:
                        ppath = images.duotone(ppath, hx(dk), hx(lt))
                    except Exception:
                        pass
                return Visual(ppath, False, credit, alt_text)
        style = spec.get("art") or self.art_default
        if self.flat and style in getattr(art, "GRADIENT", set()):
            # flat editorial decks never draw gradient/blob artwork
            style = "paper" if self.art_default in getattr(art, "GRADIENT", set()) else self.art_default
        colors = spec.get("colors") or self.c["art_colors"]
        seed = int(spec.get("seed", 1 + self.visual_seed))
        self.visual_seed += 1
        if w >= h:
            pw = 1600
            ph = int(max(640, min(1600, round(1600 * h / w))))
        else:
            ph = 1400
            pw = int(max(640, min(1400, round(1400 * w / h))))
        path = art.generate(style, colors, w=pw, h=ph, seed=seed)
        # generated art is decoration unless the author described it
        return Visual(path, True, "", "" if alt_text is None else alt_text)

    def background(self, slide, image_spec=None, *, flip: bool | None = None, name: str = "bg") -> Visual:
        vis = self.resolve_visual(image_spec, W, H)
        if flip is None:
            flip = self.rtl and vis.is_art
        # full-bleed backgrounds are decorative (the content sits on top of them)
        self.add_picture(slide.shapes, vis.path, 0, 0, W, H, name=name, flip_h=flip, alt="")
        return vis

    def scrim(self, slide, x: float, y: float, w: float, h: float, color: str, angle: float = 0,
              stops: Sequence[Sequence] | None = None, name: str = "scrim"):
        stops = stops or [(0, color, 92), (55, color, 55), (100, color, 8)]
        return self.add_shape(slide.shapes, "rect", x, y, w, h, grad=(angle, stops), name=name)

    def group(self, shapes):
        return shapes.add_group_shape()

    # -------------------------------------------------------------- chrome
    def chrome(self, slide, spec: dict, idx: int, total: int, hero: bool = False,
               ink: str | None = None, muted: str | None = None, mark: str | None = None,
               progress: str | None = None):
        c = self.c
        ink = ink or (c["hero_ink"] if hero else c["ink"])
        muted = muted or (c["hero_muted"] if hero else c["muted"])
        brand = self.brand.get("name") or ""
        # persistent morphing mark
        ms = 0.46 if hero else 0.24
        my = 0.44 if hero else 0.50
        mx = self.x_start(ms)
        self.add_shape(slide.shapes, "round", mx, my, ms, ms, fill=mark or (c["secondary"] if hero else c["primary"]),
                       radius=0.07 if not hero else 0.12, name="!!mark")
        if brand:
            bx = mx + ms + 0.14 if not self.rtl else mx - 0.14 - 4.0
            self.add_text(slide.shapes, bx, my + 0.01, 4.0, ms - 0.02, [{"text": brand, "size": 11 if hero else 10, "weight": "semibold",
                         "color": ink, "alpha": 92 if not hero else 88, "align": "start", "line": 1.0}], anchor="middle", fit=False)
        section = spec.get("section") or self.cur_section
        if section:
            sw = 5.2
            self.add_text(slide.shapes, self.x_end(sw), my + 0.01, sw, ms - 0.02,
                          [{"text": section, "size": 9.5, "weight": "medium", "color": muted, "align": "end", "line": 1.0}],
                          anchor="middle", fit=False)
        # footer page number
        page = f"{loc_num(pad2(idx + 1, self.fa_digits), self.fa_digits)} / {loc_num(pad2(total, self.fa_digits), self.fa_digits)}"
        fw = 2.4
        fy = 6.9 if not hero else 6.86
        self.add_text(slide.shapes, self.x_end(fw), fy, fw, 0.28, [{"text": page, "size": 9, "weight": "medium", "color": muted,
                      "align": "end", "line": 1.0, "alpha": 95 if hero else 90}], fit=False)
        ft = self.brand.get("footer") or ""
        if ft and not hero:
            self.add_text(slide.shapes, self.x_start(6.0), fy, 6.0, 0.28, [{"text": ft, "size": 9, "weight": "regular", "color": muted,
                          "align": "start", "line": 1.0, "alpha": 80}], fit=False)
        # progress track + morphing progress bar
        ty, th = 7.235, 0.04
        tx = self.x_start(CW)
        self.add_shape(slide.shapes, "rect", tx, ty, CW, th, fill=ink, alpha=12 if hero else 8, name="progress-track")
        pw = max(0.18, CW * (idx + 1) / max(1, total))
        px = self.x_start(pw)
        self.add_shape(slide.shapes, "rect", px, ty, pw, th, fill=progress or (mark if mark else (c["secondary"] if hero else c["primary"])), name="!!progress")
        if hero and spec.get("art_credit"):
            pass

    def header(self, slide, spec: dict, idx: int, total: int) -> float:
        """Draw chrome + eyebrow/title/lede. Returns the y where content can start.

        ``header_style`` variants (per slide via ``header`` / ``header_style`` or deck-wide
        via ``meta.header_style``): standard | split | centered | overlay | none.
        Titles use the display face (Estedad Display for Persian, Fraunces for Latin).
        """
        c = self.c
        style = str(spec.get("header") or spec.get("header_style") or self.header_style or "standard").lower()
        eyebrow = spec.get("eyebrow")
        title = spec.get("title", "")
        lede = spec.get("lede")
        has_title = title not in ("", None)
        t_effect = spec.get("title_effect") or "float"
        plain_title = _plain_title(title) if has_title else ""

        def title_paras(size, color, align="start", line=1.12):
            base = {"size": size, "weight": "extrabold", "color": color, "line": line,
                    "face": "display", "align": align}
            if isinstance(title, list):
                return [{"runs": title, **base}]
            return [{"text": str(title), **base}]

        def title_h(size, width, line=1.12):
            # estimate with body face metrics: display-face advances under-measure shaped Persian
            n = estimate_lines(plain_title, size, max(1.0, width), "extrabold") if plain_title else 1
            return max(0.46, n * size * line / 72 + 0.12)

        def lede_h(size, width):
            if not lede:
                return 0.0
            n = estimate_lines(str(lede), size, max(1.0, width), "regular")
            return max(0.3, n * size * 1.45 / 72 + 0.08)

        if style == "none" or (not has_title and not eyebrow and not lede):
            self.chrome(slide, spec, idx, total, hero=False)
            return 0.96

        if style == "overlay":
            size = float(spec.get("title_size") or 31)
            th = title_h(size, CW - 0.5)
            lh = lede_h(13.2, min(CW - 0.5, 9.4))
            band_y, band_h = 0.86, 0.34 + (0.3 if eyebrow else 0) + th + (lh + 0.04 if lede else 0) + 0.2
            self.add_shape(slide.shapes, "rect", 0, band_y, W, band_h, fill=c.get("dark_bg", c["hero_bg"]), name="header-band")
            bar_x = 0.0 if not self.rtl else W - 0.16
            self.add_shape(slide.shapes, "rect", bar_x, band_y, 0.16, band_h, fill=c["secondary"], name="header-rule")
            self.chrome(slide, spec, idx, total, hero=True)
            y = band_y + 0.2
            if eyebrow:
                eb = self.add_text(slide.shapes, self.x_start(CW), y, CW, 0.28,
                                   [{"text": str(eyebrow), "size": 10.5, "weight": "semibold", "color": c["secondary"],
                                     "align": "start", "line": 1.0}], fit=False)
                self.a(eb, "fade", 30, 260)
                y += 0.3
            if has_title:
                tb = self.add_text(slide.shapes, self.x_start(CW), y, CW, th, title_paras(size, c["hero_ink"]),
                                   fit=True, min_scale=0.6, name="Title")
                self.a(tb, t_effect, 50, 460)
                y += th
            if lede:
                lb = self.add_text(slide.shapes, self.x_start(min(CW, 9.4)), y + 0.02, min(CW, 9.4), lh,
                                   [{"text": str(lede), "size": 13.2, "weight": "regular", "color": c["hero_muted"],
                                     "line": 1.45, "alpha": 94}], fit=True, min_scale=0.75, name="Lede")
                self.a(lb, "fade", 50, 300)
            return band_y + band_h + 0.16

        self.chrome(slide, spec, idx, total, hero=False)

        if style == "split":
            tw = min(CW * 0.58, 7.25)
            gap = 0.6
            cw2 = CW - tw - gap
            size = float(spec.get("title_size") or 33)
            th = title_h(size, tw)
            y = 1.02
            tb = self.add_text(slide.shapes, self.x_start(tw), y, tw, th, title_paras(size, c["ink"]),
                               fit=True, min_scale=0.62, name="Title")
            self.a(tb, t_effect, 50, 460)
            # side column at the reading end: accent rule + eyebrow + lede
            sx = self.x_end(cw2)
            sy = 1.08
            self.add_shape(slide.shapes, "rect", sx if not self.rtl else sx + cw2 - 0.52, sy, 0.52, 0.06, fill=c["secondary"], name="header-rule")
            sy += 0.18
            if eyebrow:
                eb = self.add_text(slide.shapes, sx, sy, cw2, 0.3,
                                   [{"text": str(eyebrow), "size": 10.5, "weight": "semibold", "color": c["primary"],
                                     "align": "start", "line": 1.05}], fit=True, min_scale=0.8, name="Eyebrow")
                self.a(eb, "fade", 30, 260)
                sy += 0.34
            if lede:
                lh = lede_h(13.2, cw2)
                lb = self.add_text(slide.shapes, sx, sy, cw2, lh,
                                   [{"text": str(lede), "size": 13.2, "weight": "regular", "color": c["muted"],
                                     "line": 1.45}], fit=True, min_scale=0.72, name="Lede")
                self.a(lb, "fade", 50, 320)
                sy += lh
            return max(y + th, sy) + 0.16

        if style == "centered":
            size = float(spec.get("title_size") or 31)
            tw = min(CW, 10.6)
            th = title_h(size, tw)
            lh = lede_h(13.4, min(CW, 8.6))
            y = 0.98
            if eyebrow:
                eb = self.add_text(slide.shapes, (W - tw) / 2, y, tw, 0.3,
                                   [{"text": str(eyebrow), "size": 10.5, "weight": "semibold", "color": c["primary"],
                                     "align": "center", "line": 1.0}], fit=False)
                self.a(eb, "fade", 30, 260)
                y += 0.32
            if has_title:
                tb = self.add_text(slide.shapes, (W - tw) / 2, y, tw, th, title_paras(size, c["ink"], "center"),
                                   fit=True, min_scale=0.62, name="Title")
                self.a(tb, t_effect, 50, 460)
                y += th + 0.02
            if lede:
                lw = min(CW, 8.6)
                lb = self.add_text(slide.shapes, (W - lw) / 2, y, lw, lh,
                                   [{"text": str(lede), "size": 13.4, "weight": "regular", "color": c["muted"],
                                     "align": "center", "line": 1.45}], fit=True, min_scale=0.75, name="Lede")
                self.a(lb, "fade", 50, 320)
                y += lh
            return y + 0.18

        # standard
        y = 0.96
        if eyebrow:
            eb = self.add_text(slide.shapes, self.x_start(10.0), y, 10.0, 0.3,
                               [{"text": str(eyebrow), "size": 10.5, "weight": "semibold", "color": c["primary"],
                                 "align": "start", "line": 1.0}], fit=True, min_scale=0.8, name="Eyebrow")
            self.a(eb, "fade", 20, 240)
            y += 0.3
        if has_title:
            size = float(spec.get("title_size") or 31)
            th = title_h(size, CW)
            tb = self.add_text(slide.shapes, self.x_start(CW), y, CW, th, title_paras(size, c["ink"]),
                               fit=True, min_scale=0.62, name="Title")
            self.a(tb, t_effect, 60, 450)
            y += th + 0.02
        if lede:
            lh = lede_h(13.4, min(CW, 9.6))
            lb = self.add_text(slide.shapes, self.x_start(min(CW, 9.6)), y, min(CW, 9.6), lh,
                               [{"text": str(lede), "size": 13.4, "weight": "regular", "color": c["muted"],
                                 "line": 1.45}], fit=True, min_scale=0.75, name="Lede")
            self.a(lb, "fade", 50, 300)
            y += lh
        return y + 0.12

    # -------------------------------------------------------------- charts
    def add_chart(self, shapes, x: float, y: float, w: float, h: float, cspec: dict, name: str = "Chart"):
        """Add a native, editable chart.

        Supported ``type`` values: column, bar, line, area, pie, doughnut,
        stacked_column, stacked_bar, stacked100_column, stacked100_bar, scatter.
        Optional styling: highlight_point / highlight_series / highlight_color,
        callout(s), gridlines, y_min/y_max, x_min/x_max, legend_position.
        """
        c = self.c
        ctype = str(cspec.get("type", "column")).lower()
        is_scatter = ctype == "scatter"
        is_pie = ctype in ("pie", "doughnut")
        stacked = ctype in ("stacked_column", "stacked_bar", "stacked100_column", "stacked100_bar")
        reversed_cats = self.rtl and not is_scatter and ctype in (
            "column", "bar", "line", "area", "stacked_column", "stacked_bar",
            "stacked100_column", "stacked100_bar")
        cats = [str(v) for v in cspec.get("categories", [])]
        series = [dict(s) for s in cspec.get("series", [])]
        if reversed_cats:
            cats = list(reversed(cats))
            series = [{**s, "values": list(reversed(s.get("values", [])))} for s in series]

        if is_scatter:
            data = XyChartData()
            for s in series:
                se = data.add_series(str(s.get("name", "")))
                pts = s.get("points")
                if pts is None:
                    pts = list(zip(s.get("x", []), s.get("y", [])))
                for pt in pts:
                    se.add_data_point(float(pt[0]), float(pt[1]))
        else:
            data = CategoryChartData()
            data.categories = cats
            for s in series:
                data.add_series(str(s.get("name", "")), [float(v) for v in s.get("values", [])])

        chart_type = {
            "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
            "bar": XL_CHART_TYPE.BAR_CLUSTERED,
            "line": XL_CHART_TYPE.LINE_MARKERS,
            "pie": XL_CHART_TYPE.PIE,
            "doughnut": XL_CHART_TYPE.DOUGHNUT,
            "area": XL_CHART_TYPE.AREA,
            "stacked_column": XL_CHART_TYPE.COLUMN_STACKED,
            "stacked_bar": XL_CHART_TYPE.BAR_STACKED,
            "stacked100_column": XL_CHART_TYPE.COLUMN_STACKED_100,
            "stacked100_bar": XL_CHART_TYPE.BAR_STACKED_100,
            "scatter": XL_CHART_TYPE.XY_SCATTER,
        }.get(ctype, XL_CHART_TYPE.COLUMN_CLUSTERED)
        gf = shapes.add_chart(chart_type, Inches(x), Inches(y), Inches(w), Inches(h), data)
        gf.name = name
        chart = gf.chart
        palette = [hx(v) for v in (cspec.get("colors") or [
            c["primary"], c["secondary"], c["accent"], c["muted"], c["primary_tint"]])]
        mute = blend_hex(c["muted"], c["surface"], 0.55)
        chart.font.size = Pt(11)
        chart.font.name = "Poppins"
        chart.font.color.rgb = rgb(c["muted"])
        chart.has_title = False
        plot = chart.plots[0]

        def _idx_set(raw):
            if raw is None:
                return None
            vals = raw if isinstance(raw, (list, tuple, set)) else [raw]
            out = set()
            for v in vals:
                try:
                    out.add(int(v))
                except Exception:
                    pass
            return out

        hl_series = _idx_set(cspec.get("highlight_series"))
        hl_points = _idx_set(cspec.get("highlight_point", cspec.get("highlight_points")))
        hl_color = hx(cspec.get("highlight_color") or c["secondary"])
        n_cats = len(cats)

        def phys_point(p) -> int:
            p = int(p)
            if reversed_cats and n_cats:
                p = n_cats - 1 - p
            return max(0, min(max(0, n_cats - 1), p))

        if is_pie:
            plot.has_data_labels = True
            dl = plot.data_labels
            dl.show_percentage = True
            dl.show_value = False
            dl.show_category_name = bool(cspec.get("show_categories", False))
            dl.number_format = "0%"
            dl.number_format_is_linked = False
            dl.font.size = Pt(11)
            dl.font.bold = True
            dl.font.color.rgb = rgb(cspec.get("label_color") or c["ink"])
            if ctype == "pie":
                dl.position = XL_LABEL_POSITION.BEST_FIT
            else:
                # NOTE: a dLblPos on a doughnut chart makes PowerPoint refuse the file
                # (doughnut labels only support default placement), and python-pptx
                # 1.0.x exposes no holeSize property - patch the element directly.
                try:
                    hs = plot._element.find(qn("c:holeSize"))
                    if hs is not None:
                        hs.set("val", str(int(cspec.get("hole", 62))))
                except Exception:
                    pass
            for i, point in enumerate(plot.series[0].points):
                point.format.fill.solid()
                point.format.fill.fore_color.rgb = rgb(palette[i % len(palette)])
                point.format.line.color.rgb = rgb(c["surface"])
                point.format.line.width = Pt(1.5)
        elif is_scatter:
            for si, ser in enumerate(plot.series):
                color = palette[si % len(palette)]
                if hl_series is not None and si not in hl_series:
                    color = mute
                try:
                    if cspec.get("line"):
                        ser.format.line.color.rgb = rgb(color)
                        ser.format.line.width = Pt(cspec.get("line_width", 1.75))
                    else:
                        ser.format.line.fill.background()
                    ser.smooth = False
                    ser.marker.style = 8  # circle
                    ser.marker.size = int(cspec.get("marker_size", 8))
                    ser.marker.format.fill.solid()
                    ser.marker.format.fill.fore_color.rgb = rgb(color)
                    ser.marker.format.line.color.rgb = rgb(c["surface"])
                    ser.marker.format.line.width = Pt(1.25)
                except Exception:
                    pass
            # NOTE: scatterChart in OOXML has no plot-level <c:dLbls>; python-pptx
            # raises on ``plot.has_data_labels`` for XY scatter, so scatter points
            # are intentionally left unlabelled (use axis formatting + callouts in
            # surrounding text instead).
            for ax, min_k, max_k, grid in (
                    (chart.value_axis, "y_min", "y_max", True),
                    (chart.category_axis, "x_min", "x_max", False)):
                try:
                    ax.has_major_gridlines = grid
                    if grid:
                        gl = ax.major_gridlines.format.line
                        gl.color.rgb = rgb(c["line"])
                        gl.width = Pt(0.75)
                    ax.format.line.color.rgb = rgb(c["line"])
                    ax.tick_labels.font.size = Pt(10)
                    ax.tick_labels.font.color.rgb = rgb(c["muted"])
                    ax.has_minor_gridlines = False
                    ax.tick_labels.number_format = cspec.get("number_format", "#,##0")
                    ax.tick_labels.number_format_is_linked = False
                    if min_k in cspec:
                        ax.minimum_scale = float(cspec[min_k])
                    if max_k in cspec:
                        ax.maximum_scale = float(cspec[max_k])
                except Exception:
                    pass
        else:
            single_series = len(series) == 1
            for si, ser in enumerate(plot.series):
                base_color = palette[si % len(palette)]
                if hl_series is not None and si not in hl_series:
                    base_color = mute
                if ctype in ("column", "bar"):
                    if single_series and hl_points is not None:
                        phys_hl = {phys_point(p) for p in hl_points}
                        for pi, point in enumerate(ser.points):
                            point.format.fill.solid()
                            point.format.fill.fore_color.rgb = rgb(hl_color if pi in phys_hl else mute)
                    elif single_series and cspec.get("vary_colors", True):
                        for pi, point in enumerate(ser.points):
                            point.format.fill.solid()
                            point.format.fill.fore_color.rgb = rgb(palette[pi % len(palette)])
                    else:
                        ser.format.fill.solid()
                        ser.format.fill.fore_color.rgb = rgb(base_color)
                elif ctype == "line":
                    ser.format.line.color.rgb = rgb(base_color)
                    ser.format.line.width = Pt(cspec.get("line_width", 2.75))
                    ser.smooth = False
                    try:
                        ser.marker.style = 8  # circle
                        ser.marker.size = 7
                        ser.marker.format.fill.solid()
                        ser.marker.format.fill.fore_color.rgb = rgb(base_color)
                        ser.marker.format.line.color.rgb = rgb(c["surface"])
                    except Exception:
                        pass
                elif ctype == "area":
                    ser.format.fill.solid()
                    ser.format.fill.fore_color.rgb = rgb(base_color)
                    try:
                        ser.format.fill.transparency = float(cspec.get("area_transparency", 0.45))
                    except Exception:
                        pass
            if stacked:
                try:
                    plot.overlap = 100
                except Exception:
                    pass
            show_labels = bool(cspec.get("show_labels", len(cats) <= 8 and not stacked))
            plot.has_data_labels = show_labels
            if show_labels:
                dl = plot.data_labels
                dl.font.size = Pt(float(cspec.get("label_size", 9.5 if stacked else 10.5)))
                dl.font.bold = True
                dl.font.color.rgb = rgb(cspec.get("label_color") or c["ink"])
                dl.number_format = cspec.get("number_format", "#,##0")
                dl.number_format_is_linked = False
                try:
                    if ctype in ("column", "bar"):
                        dl.position = XL_LABEL_POSITION.CENTER if stacked else XL_LABEL_POSITION.OUTSIDE_END
                    elif ctype == "line":
                        dl.position = XL_LABEL_POSITION.ABOVE
                except Exception:
                    pass
            # direct data-point annotation: chart.callout = {point, text, series?, size?, color?}
            callouts = cspec.get("callout") or cspec.get("callouts") or []
            if isinstance(callouts, dict):
                callouts = [callouts]
            for co in callouts:
                if not isinstance(co, dict):
                    continue
                try:
                    p_phys = phys_point(co.get("point", co.get("at", 0)))
                    pt = plot.series[int(co.get("series", 0))].points[p_phys]
                    txt = str(co.get("text", ""))
                    pt.data_label.has_text_frame = True
                    pt.data_label.text_frame.text = txt
                    for para in pt.data_label.text_frame.paragraphs:
                        if has_fa(para.text):
                            para._p.get_or_add_pPr().set("rtl", "1")
                    try:
                        if ctype in ("column", "bar"):
                            pt.data_label.position = XL_LABEL_POSITION.CENTER if stacked else XL_LABEL_POSITION.OUTSIDE_END
                        elif ctype == "line":
                            pt.data_label.position = XL_LABEL_POSITION.ABOVE
                    except Exception:
                        pass
                    pt.data_label.font.size = Pt(float(co.get("size", 10.5)))
                    pt.data_label.font.bold = True
                    pt.data_label.font.color.rgb = rgb(hx(co.get("color") or c["ink"]))
                except Exception:
                    pass
            va = chart.value_axis
            gridlines = bool(cspec.get("gridlines", True))
            va.has_major_gridlines = gridlines
            if gridlines:
                try:
                    gl = va.major_gridlines.format.line
                    gl.color.rgb = rgb(c["line"])
                    gl.width = Pt(0.75)
                except Exception:
                    pass
            va.format.line.fill.background()
            va.tick_labels.font.size = Pt(10)
            va.tick_labels.font.color.rgb = rgb(c["muted"])
            va.has_minor_gridlines = False
            if "y_min" in cspec:
                try:
                    va.minimum_scale = float(cspec["y_min"])
                except Exception:
                    pass
            if "y_max" in cspec:
                try:
                    va.maximum_scale = float(cspec["y_max"])
                except Exception:
                    pass
            if cspec.get("show_value_axis") is not None:
                va.visible = bool(cspec["show_value_axis"])
            elif show_labels:
                va.visible = False
            else:
                va.visible = True
            if va.visible:
                va.tick_labels.number_format = cspec.get("axis_number_format", "0%" if "100" in ctype else "0")
                va.tick_labels.number_format_is_linked = False
            ca = chart.category_axis
            ca.format.line.color.rgb = rgb(c["line"])
            ca.tick_labels.font.size = Pt(10.5)
            ca.tick_labels.font.color.rgb = rgb(c["ink"])
            ca.has_major_gridlines = False
            try:
                ca.tick_label_position = 3  # low
            except Exception:
                pass
            if cspec.get("gap_width"):
                try:
                    plot.gap_width = int(cspec["gap_width"])
                except Exception:
                    pass
            if stacked and cspec.get("gap_width") is None:
                try:
                    plot.gap_width = 55
                except Exception:
                    pass
        show_legend = cspec.get("show_legend", len(series) > 1 or is_pie)
        chart.has_legend = bool(show_legend)
        if show_legend:
            lp = str(cspec.get("legend_position", "bottom")).lower()
            chart.legend.position = {
                "bottom": XL_LEGEND_POSITION.BOTTOM,
                "top": XL_LEGEND_POSITION.TOP,
                "right": XL_LEGEND_POSITION.RIGHT,
                "left": XL_LEGEND_POSITION.LEFT,
                "corner": XL_LEGEND_POSITION.CORNER,
            }.get(lp, XL_LEGEND_POSITION.BOTTOM)
            chart.legend.include_in_layout = False
            chart.legend.font.size = Pt(10.5)
            chart.legend.font.color.rgb = rgb(c["muted"])
        self._patch_chart_fonts(chart, cspec)
        return gf

    def add_sparkline(self, shapes, x: float, y: float, w: float, h: float, values, color,
                      *, line_w: float = 2.4, end_dot: bool = True, name: str = "Sparkline"):
        """Draw a tiny editable sparkline (open freeform polyline + end dot).

        Returns the created shapes (for callers that want to animate them).  In RTL
        decks values are laid out from reading-start to reading-end like charts.
        """
        vals = []
        for v in values or []:
            try:
                vals.append(float(v))
            except Exception:
                pass
        if len(vals) < 2:
            return []
        if self.rtl:
            vals = list(reversed(vals))
        mn, mx = min(vals), max(vals)
        span = (mx - mn) or 1.0
        pad_x, pad_y = 0.04, 0.08
        pts = []
        for i, v in enumerate(vals):
            px = x + pad_x + (w - 2 * pad_x) * i / (len(vals) - 1)
            py = y + h - pad_y - ((v - mn) / span) * max(0.05, h - 2 * pad_y)
            pts.append((px, py))
        out = []
        try:
            fb = shapes.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]), scale=1.0)
            fb.add_line_segments([(Inches(px), Inches(py)) for px, py in pts[1:]], close=False)
            shp = fb.convert_to_shape()
            shp.name = name
            shp.fill.background()
            shp.line.color.rgb = rgb(color)
            shp.line.width = Pt(line_w)
            try:
                ln = shp._element.spPr.find(qn("a:ln"))
                if ln is not None:
                    ln.set("cap", "rnd")
                    if ln.find(qn("a:round")) is None:
                        ln.append(etree.fromstring('<a:round xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
            except Exception:
                pass
            out.append(shp)
        except Exception:
            # fallback: simple straight segments as thin rotated-free rectangles
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                shp = self.add_shape(shapes, "rect", min(x1, x2), min(y1, y2),
                                     max(0.02, abs(x2 - x1)), max(0.02, abs(y2 - y1)),
                                     fill=color, alpha=35, name=name)
                out.append(shp)
        if end_dot:
            ex, ey = pts[-1]
            dot = self.add_shape(shapes, "circle", ex - 0.055, ey - 0.055, 0.11, 0.11,
                                 fill=color, line=self.c["surface"], line_w=1.25, name=name + "Dot")
            out.append(dot)
        return out

    def _patch_chart_fonts(self, chart, cspec: dict):
        fa = FA_FONTS["regular"][0]
        latin = LATIN_FONTS["regular"][0]
        try:
            root = chart._chartSpace
            for old in root.findall(qn("c:spPr")):
                root.remove(old)
            spPr = etree.fromstring(
                '<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
                'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>'
            )
            chart_el = root.find(qn("c:chart"))
            chart_el.addnext(spPr)
            for rpr in root.iter(qn("a:defRPr")):
                for tag in ("a:latin", "a:cs"):
                    el = rpr.find(qn(tag))
                    if el is None:
                        el = etree.SubElement(rpr, qn(tag))
                    el.set("typeface", latin if tag == "a:latin" else fa)
            for rpr in root.iter(qn("a:rPr")):
                for tag in ("a:latin", "a:cs"):
                    el = rpr.find(qn(tag))
                    if el is None:
                        el = etree.SubElement(rpr, qn(tag))
                    el.set("typeface", latin if tag == "a:latin" else fa)
        except Exception:
            pass

    # -------------------------------------------------------------- tables
    def add_table(self, shapes, x: float, y: float, w: float, h: float, spec: dict, name: str = "Table"):
        from pptx.util import Inches as I
        rows = [list(map(str, spec.get("columns", [])))] + [list(map(str, r)) for r in spec.get("rows", [])]
        nrows, ncols = len(rows), len(rows[0]) if rows else 0
        if self.rtl:
            rows = [list(reversed(r)) for r in rows]
        gf = shapes.add_table(nrows, ncols, I(x), I(y), I(w), I(h))
        gf.name = name
        table = gf.table
        tbl = table._tbl
        tblPr = tbl.tblPr
        tblPr.set("firstRow", "0")
        tblPr.set("bandRow", "0")
        # remove theme table style id so explicit fills win
        for el in list(tblPr):
            if el.tag == qn("a:tableStyleId"):
                tblPr.remove(el)
        c = self.c
        widths = spec.get("col_widths")
        if widths and len(widths) == ncols:
            if self.rtl:
                widths = list(reversed(widths))
            for i, wv in enumerate(widths):
                table.columns[i].width = I(float(wv))
        header_h = float(spec.get("header_height", 0.56))
        table.rows[0].height = I(header_h)
        rest = max(0.3, (h - header_h) / max(1, nrows - 1))
        for r in range(1, nrows):
            table.rows[r].height = I(rest)
        hl = spec.get("highlight_row")
        for r in range(nrows):
            for col in range(ncols):
                cell = table.cell(r, col)
                cell.margin_left = I(0.16)
                cell.margin_right = I(0.16)
                cell.margin_top = I(0.04)
                cell.margin_bottom = I(0.04)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                if r == 0:
                    fill, color, weight, size = c["hero_bg"], c["hero_ink"], "semibold", float(spec.get("header_size", 12.5))
                elif hl is not None and r == hl + 1:
                    fill, color, weight, size = c["primary_tint"], c["ink"], "semibold", float(spec.get("body_size", 12))
                else:
                    fill = c["surface"] if r % 2 == 1 else c["bg_alt"]
                    color, weight, size = c["ink"], ("semibold" if col == 0 else "regular"), float(spec.get("body_size", 12))
                cell.fill.solid()
                cell.fill.fore_color.rgb = rgb(fill)
                text = rows[r][col]
                tf = cell.text_frame
                tf.word_wrap = True
                para = tf.paragraphs[0]
                orig_col = ncols - 1 - col if self.rtl else col
                if orig_col == 0 and r > 0:
                    weight = "semibold"
                full = text
                p_rtl = has_fa(full) or (self.rtl and not has_latin(full))
                para.alignment = PP_ALIGN.RIGHT if p_rtl else PP_ALIGN.LEFT
                if p_rtl:
                    para._p.get_or_add_pPr().set("rtl", "1")
                run = para.add_run()
                run.text = full
                f = run.font
                script_name = "fa" if has_fa(full) else ("latin" if has_latin(full) or any(ch.isdigit() for ch in full) else ("fa" if self.rtl else "latin"))
                wt = norm_weight(weight)
                fam, is_bold = (FA_FONTS if script_name == "fa" else LATIN_FONTS).get(wt, ("Vazirmatn", False) if script_name == "fa" else ("Poppins", False))
                f.name = fam
                f.size = Pt(size)
                f.bold = is_bold
                f.color.rgb = rgb(color)
                rPr = run._r.get_or_add_rPr()
                cs = etree.SubElement(rPr, qn("a:cs"))
                cs.set("typeface", FA_FONTS[wt][0])
                # cell borders: only a thin bottom rule
                tcPr = cell._tc.get_or_add_tcPr()
                for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                    for el in tcPr.findall(qn(tag)):
                        tcPr.remove(el)
                for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                    ln = etree.SubElement(tcPr, qn(tag))
                    ln.set("w", "9525")
                    if tag == "a:lnB":
                        sf = etree.SubElement(ln, qn("a:solidFill"))
                        clr = etree.SubElement(sf, qn("a:srgbClr"))
                        clr.set("val", hx(c["line"]) if r > 0 else hx(c["hero_bg"]))
                    else:
                        etree.SubElement(ln, qn("a:noFill"))
                # move fill after borders (schema: lnL..lnB, fill)
                fill_el = None
                for tag in ("a:solidFill", "a:noFill", "a:gradFill"):
                    el = tcPr.find(qn(tag))
                    if el is not None:
                        fill_el = el
                        tcPr.remove(el)
                        break
                if fill_el is not None:
                    tcPr.append(fill_el)
        return gf

    # -------------------------------------------------------------- build loop
    def build(self, out_path: str | Path) -> dict:
        from layouts import LAYOUTS
        out_path = Path(out_path)
        total = len(self.slides)
        for i, spec in enumerate(self.slides):
            self.anim = []
            self.cur_spec = spec
            # per-slide theme override (used by style proposals to show several looks in one deck)
            if spec.get("theme") and spec["theme"] in THEMES and spec["theme"] != self.theme_key:
                self.apply_theme(spec["theme"])
            if spec.get("section"):
                self.cur_section = str(spec["section"])
            layout = spec.get("layout", "cards")
            fn = LAYOUTS.get(layout)
            if fn is None:
                raise ValueError(f"Unknown layout '{layout}' on slide {i + 1}")
            slide = self.prs.slides.add_slide(self.blank_layout)
            hero = bool(spec.get("hero", layout in HERO_LAYOUTS))
            bg = self.c["hero_bg"] if hero else (self.c.get("bg_alt") if spec.get("bg_alt") else self.c["bg"])
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = rgb(bg)
            fn(self, slide, spec, i, total, hero)
            # notes
            notes = spec.get("notes")
            if notes:
                slide.notes_slide.notes_text_frame.text = str(notes)
            # motion
            slide_motion = self.motion_on and spec.get("motion", True) is not False
            if slide_motion and self.anim:
                motion.add_sequence(slide, self.anim)
            if i == 0:
                motion.add_transition(slide, kind="fade", duration_ms=700)
            elif self.morph_on and spec.get("morph", True) is not False:
                motion.add_transition(slide, morph=True, duration_ms=int(spec.get("morph_ms", 900)))
            else:
                motion.add_transition(slide, kind="fade", duration_ms=500)
            info = motion.count_motion(slide)
            info.update({"index": i + 1, "layout": layout, "hero": hero, "title": _plain_title(spec.get("title", ""))})
            self.report.append(info)
        # credits into last slide notes
        if self.credits:
            last = self.prs.slides[-1]
            existing = last.notes_slide.notes_text_frame.text if last.has_notes_slide else ""
            credit_txt = "Image credits:\n" + "\n".join("• " + c for c in self.credits)
            last.notes_slide.notes_text_frame.text = (existing + "\n\n" + credit_txt).strip()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.prs.save(str(out_path))
        report = {
            "pptx": str(out_path.resolve()),
            "title": self.prs.core_properties.title,
            "language": self.lang,
            "direction": "rtl" if self.rtl else "ltr",
            "theme": self.theme_key,
            "theme_name": self.theme.get("name_en"),
            "slides": self.report,
            "morph_transitions": sum(1 for s in self.report if s["is_morph"]),
            "animated_slides": sum(1 for s in self.report if s["has_timing"]),
            "credits": self.credits,
            "base": self.base,
        }
        (out_path.with_suffix(".report.json")).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
        return report


HERO_LAYOUTS = {"cover", "section", "closing"}


def _plain_title(t) -> str:
    if isinstance(t, str):
        return t.replace("\n", " ")[:90]
    if isinstance(t, list):
        out = []
        for r in t:
            if isinstance(r, str):
                out.append(r)
            elif isinstance(r, Mapping):
                if r.get("text"):
                    out.append(str(r["text"]))
                for rr in r.get("runs", []) or []:
                    out.append(str(rr.get("text", "")) if isinstance(rr, Mapping) else str(rr))
        return "".join(out).replace("\n", " ")[:90]
    return ""
