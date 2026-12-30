#!/usr/bin/env python3
"""Custom 12-column grid layout — compose a slide from JSON ``blocks``.

A ``custom`` slide declares a grid and places typed blocks on spans of it. Columns
are numbered in *reading order*: column 1 starts at the reading edge (right for RTL
decks, left for LTR), so one spec works for both directions without mirroring.

Example::

    {
      "layout": "custom",
      "eyebrow": "بخش دوم",
      "title": "سه پرسش کلیدی",
      "grid": {"cols": 12, "rows": 6, "gap": 0.2},
      "blocks": [
        {"type": "text",  "col": [1, 7], "row": [1, 3], "text": "…", "size": 34, "weight": "extrabold", "face": "display"},
        {"type": "card",  "col": [8, 12], "row": [1, 2], "title": "…", "text": "…", "highlight": true, "icon": "target"},
        {"type": "image", "col": [8, 12], "row": [3, 6], "art": "poster", "seed": 4, "radius": 0.08},
        {"type": "stat",  "col": [1, 4], "row": [4, 6], "value": "۸۵٪", "label": "…"},
        {"type": "shape", "col": [5, 7], "row": [4, 4], "shape": "round", "fill": "primary", "alpha": 14}
      ]
    }

Spans are inclusive: ``"col": [1, 6]`` covers columns 1..6. ``row`` is top-down
(reading rows are always vertical). Missing ``row`` defaults to all rows.
"""
from __future__ import annotations

from lxml import etree
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

import art
from deckkit import CONTENT_BOTTOM, CW, H, ML, W, estimate_lines, hx, loc_num, pad2, rgb, text_width

RADIUS = 0.14
KINDS = ("text", "eyebrow", "stat", "card", "quote", "image", "shape", "icon", "bar", "number", "list", "rule", "arrow")


def _tok(d, v, default: str | None = None):
    """Resolve a colour: token name in the theme, a #hex literal, or default."""
    if v is None or v == "":
        v = default
    if v is None:
        return None
    s = str(v)
    if s.startswith("#"):
        return hx(s)
    if len(s) == 6 and all(ch in "0123456789abcdefABCDEF" for ch in s):
        return "#" + s
    return d.c.get(s, s)


def _radius(d, v: float = RADIUS) -> float:
    if getattr(d, "flat", False):
        return min(v, getattr(d, "flat_radius", 0.02))
    return v


def _visual_spec(s: dict, block: dict | None = None) -> dict | None:
    b = block or {}
    img = b.get("image")
    if img:
        if isinstance(img, str) and img in art.STYLES:
            return {"art": img, "seed": b.get("seed", s.get("seed", 1))}
        if isinstance(img, str):
            return {"path": img}
        return img
    if b.get("art"):
        return {"art": b["art"], "seed": b.get("seed", s.get("seed", 1))}
    if b.get("path"):
        return {"path": b["path"]}
    if b.get("query"):
        return {"query": b["query"]}
    img = s.get("image")
    if img:
        if isinstance(img, str) and img in art.STYLES:
            return {"art": img, "seed": s.get("seed", 1)}
        return img if isinstance(img, dict) else {"path": img}
    if s.get("art"):
        return {"art": s["art"], "seed": s.get("seed", 1)}
    return None


def _anchor(valign: str | None) -> str:
    v = str(valign or "top").lower()
    return {"top": "top", "middle": "middle", "center": "middle", "bottom": "bottom"}.get(v, "top")


class Grid:
    def __init__(self, d, s: dict, top: float, bottom: float):
        g = s.get("grid") if isinstance(s.get("grid"), dict) else {}
        self.d = d
        self.cols = max(1, min(24, int(s.get("columns") or g.get("cols") or 12)))
        self.rows = max(1, int(s.get("rows") or g.get("rows") or 6))
        self.gap = float(s.get("gap", g.get("gap", 0.2)))
        self.top, self.bottom = top, bottom
        self.cw = (CW - self.gap * (self.cols - 1)) / self.cols
        self.ch = (bottom - top - self.gap * (self.rows - 1)) / self.rows
        self.dark = bool(s.get("tone") == "dark" or s.get("hero"))

    def span(self, col, row):
        if not col:
            col = [1, self.cols]
        if not row:
            row = [1, self.rows]
        c1, c2 = int(col[0]), int(col[1]) if len(col) > 1 else int(col[0])
        r1, r2 = int(row[0]), int(row[1]) if len(row) > 1 else int(row[0])
        if c2 < c1:
            c1, c2 = c2, c1
        if r2 < r1:
            r1, r2 = r2, r1
        c1, c2 = max(1, c1), min(self.cols, c2)
        r1, r2 = max(1, r1), min(self.rows, r2)
        w = (c2 - c1 + 1) * self.cw + (c2 - c1) * self.gap
        h = (r2 - r1 + 1) * self.ch + (r2 - r1) * self.gap
        y = self.top + (r1 - 1) * (self.ch + self.gap)
        off = (c1 - 1) * (self.cw + self.gap)
        if self.d.rtl:
            x = W - ML - off - w
        else:
            x = ML + off
        return x, y, w, h


def _paras_from_block(b: dict, default_size: float, default_color, d) -> list[dict]:
    """Build paragraph dicts for text-ish blocks, resolving colour tokens."""
    out = []
    raw = b.get("paras")
    if raw is None:
        raw = b.get("text")
    if raw is None:
        return out
    if isinstance(raw, str):
        raw = [{"text": raw}]
    if isinstance(raw, dict):
        raw = [raw]
    for p in raw:
        if isinstance(p, str):
            p = {"text": p}
        q = dict(p)
        q.setdefault("size", b.get("size", default_size))
        q.setdefault("weight", b.get("weight", "regular"))
        q.setdefault("color", _tok(d, b.get("color"), _tok(d, "ink")))
        if b.get("face") and "face" not in q:
            q["face"] = b["face"]
        if b.get("line") and "line" not in q:
            q["line"] = b["line"]
        if b.get("alpha") is not None and "alpha" not in q:
            q["alpha"] = b["alpha"]
        if b.get("align") and "align" not in q:
            q["align"] = b["align"]
        out.append(q)
    return out


def _defs(d, g, key: str):
    """Default colour inside a block: hero tokens on dark custom slides, theme tokens otherwise."""
    c = d.c
    if getattr(g, "dark", False):
        return {
            "ink": c.get("hero_ink", c["ink"]),
            "muted": c.get("hero_muted", c.get("hero_ink", c["muted"])),
            "surface": c.get("surface_alt", c.get("surface", c["bg"])),
            "accent": c.get("secondary", c["primary"]),
        }[key]
    return {"ink": c["ink"], "muted": c["muted"], "surface": c.get("surface", c.get("bg")),
            "accent": c["primary"]}[key]


# --------------------------------------------------------------------------- blocks

def _b_text(d, slide, s, b, g, x, y, w, h):
    if "color" not in b:
        b = dict(b, color=_defs(d, g, "ink"))
    paras = _paras_from_block(b, 20, _tok(d, _defs(d, g, "ink")), d)
    if not paras:
        return
    t = d.add_text(slide.shapes, x, y, w, h, paras, anchor=_anchor(b.get("valign")),
                   fit=bool(b.get("fit", True)), min_scale=float(b.get("min_scale", 0.5)),
                   name=b.get("name") or "CustomText")
    eff = b.get("effect")
    if eff is not False and eff != "none":
        d.a(t, eff or "float", int(b.get("delay", 60)), int(b.get("dur", 480)))


def _b_list(d, slide, s, b, g, x, y, w, h):
    paras = _paras_from_block(dict(b, color=b.get("color", _defs(d, g, "ink"))), 16, _tok(d, _defs(d, g, "ink")), d)
    items = b.get("items")
    if items:
        marker = b.get("marker", "•")
        paras = []
        for it in items:
            if isinstance(it, str):
                it = {"text": it}
            q = {"text": it.get("text", ""), "size": it.get("size", b.get("size", 16)),
                 "weight": it.get("weight", b.get("weight", "medium")),
                 "color": _tok(d, it.get("color"), _tok(d, b.get("color"), _defs(d, g, "ink"))),
                 "line": b.get("line", 1.5), "space_after": int(b.get("space_after", 10)),
                 "bullet": True, "bullet_char": it.get("marker", marker)}
            if b.get("face"):
                q["face"] = b["face"]
            paras.append(q)
    if not paras:
        return
    t = d.add_text(slide.shapes, x, y, w, h, paras, anchor=_anchor(b.get("valign")),
                   fit=True, min_scale=0.55, name=b.get("name") or "CustomList")
    if b.get("effect") is not False:
        d.a(t, b.get("effect") or "float", int(b.get("delay", 70)), int(b.get("dur", 460)))


def _b_eyebrow(d, slide, s, b, g, x, y, w, h):
    txt = str(b.get("text") or "")
    if not txt:
        return
    col = _tok(d, b.get("color"), d.c.get("primary"))
    size = float(b.get("size", 12.5))
    grp = d.group(slide.shapes)
    gs = grp.shapes
    bar_w = 0.36
    bar_x = x if not d.rtl else x + w - bar_w
    bar = d.add_shape(gs, "rect", bar_x, y + h / 2 - 0.03, bar_w, 0.06, fill=col, name="eyebrow-rule")
    tx = x + (bar_w + 0.16 if not d.rtl else 0)
    tw = max(0.6, w - bar_w - 0.16)
    if b.get("chip"):
        chip_bg = _tok(d, b.get("chip"), d.c.get("primary"))
        chip_ink = _tok(d, b.get("chip_ink"), d.c.get("primary_ink"))
        cw = min(w, text_width(txt, size, "semibold") + 0.5)
        cx = x if not d.rtl else x + w - cw
        d.add_shape(gs, "pill", cx, y + h / 2 - 0.19, cw, 0.38, fill=chip_bg, name="eyebrow-chip")
        d.add_text(gs, cx + 0.1, y + h / 2 - 0.19, cw - 0.2, 0.38,
                   [{"text": txt, "size": size, "weight": "semibold", "color": chip_ink, "align": "center", "line": 1.0}],
                   anchor="middle", fit=True, min_scale=0.7, name="eyebrow-text")
    else:
        tx = x + (bar_w + 0.16 if not d.rtl else 0)
        d.add_text(gs, tx, y, tw, h,
                   [{"text": txt, "size": size, "weight": "semibold", "color": col, "align": "start", "line": 1.0}],
                   anchor="middle", fit=True, min_scale=0.7, name="eyebrow-text")
    if b.get("effect") is not False:
        d.a(grp, b.get("effect") or "fade", int(b.get("delay", 20)), int(b.get("dur", 300)))


def _b_stat(d, slide, s, b, g, x, y, w, h):
    c = d.c
    hl = d.hl(solid=bool(b.get("solid")), tone=b.get("tone")) if b.get("highlight") or b.get("solid") else None
    fill = _tok(d, b.get("fill"), hl["bg"] if hl else None)
    ink = _tok(d, b.get("color"), hl["ink"] if hl else c["ink"])
    mut = _tok(d, b.get("muted"), hl["muted"] if hl else c["muted"])
    acc = _tok(d, b.get("accent"), hl["accent"] if hl else c.get("primary"))
    pad = float(b.get("pad", 0.26 if fill else 0.06))
    grp = d.group(slide.shapes) if (fill or hl) else slide
    gs = grp.shapes if grp is not slide else slide.shapes
    if fill:
        d.add_shape(gs, "round", x, y, w, h, fill=fill, radius=_radius(d, 0.12),
                    line=(hl["line"] if hl and hl.get("line") else None), line_w=0.75, name="stat-tile")
    if hl and not hl.get("solid"):
        bw = 0.09
        bx = x if not d.rtl else x + w - bw
        d.add_shape(gs, "rect", bx, y, bw, h, fill=_tok(d, b.get("bar", hl["bar"])), name="stat-bar")
    inner = w - 2 * pad
    ix = x + pad
    value = str(b.get("value") or "")
    unit = str(b.get("unit") or "")
    label = str(b.get("label") or "")
    note = str(b.get("note") or "")
    vs = float(b.get("size", 54 if h >= 1.4 else 38))
    runs = [{"text": value, "size": vs, "weight": "bold", "color": ink, "face": "display"}]
    if unit:
        runs.append({"text": " " + unit, "size": max(16, vs * 0.36), "weight": "semibold", "color": acc, "face": "display"})
    # layout: value at top (or bottom if valign bottom), label + note below/above
    vh = min(h - 2 * pad, vs * 1.35 / 72 + 0.06)
    ly = y + pad
    if label:
        lh = 0.3 + (estimate_lines(label, 13.5, inner, "semibold") - 1) * 0.24
        d.add_text(gs, ix, ly, inner, lh, [{"text": label, "size": b.get("label_size", 13.5), "weight": "semibold",
                                             "color": mut, "align": "start", "line": 1.28}], fit=True, min_scale=0.7, name="stat-label")
        ly += lh + 0.04
    d.add_text(gs, ix, ly, inner, vh, [{"runs": runs, "size": vs, "weight": "bold", "color": ink, "align": "start", "line": 1.0, "face": "display"}],
               anchor="top", fit=True, min_scale=0.55, name="stat-value")
    if note:
        ny = ly + vh
        nh = max(0.24, y + h - pad - ny)
        if nh >= 0.26:
            d.add_text(gs, ix, ny, inner, nh, [{"text": note, "size": b.get("note_size", 11.5), "weight": "regular",
                                                 "color": mut, "alpha": b.get("note_alpha", 88), "align": "start", "line": 1.32}],
                       fit=True, min_scale=0.65, name="stat-note")
    if grp is not slide:
        if b.get("effect") is not False:
            d.a(grp, b.get("effect") or "float", int(b.get("delay", 60)), int(b.get("dur", 460)))


def _b_card(d, slide, s, b, g, x, y, w, h):
    c = d.c
    is_hl = bool(b.get("highlight")) or bool(b.get("solid"))
    hl = d.hl(solid=bool(b.get("solid")), tone=b.get("tone"))
    fill = _tok(d, b.get("fill"), hl["bg"] if is_hl else _defs(d, g, "surface"))
    if fill is None:
        fill = c.get("highlight_bg")
    ink = _tok(d, b.get("color"), hl["ink"] if is_hl else _defs(d, g, "ink"))
    mut = _tok(d, b.get("muted"), hl["muted"] if is_hl else _defs(d, g, "muted"))
    acc = _tok(d, b.get("accent"), hl["accent"] if is_hl else (c.get("secondary") if g.dark else c["primary"]))
    pad = float(b.get("pad", 0.26))
    grp = d.group(slide.shapes)
    gs = grp.shapes
    d.add_shape(gs, "round", x, y, w, h, fill=fill, radius=_radius(d, float(b.get("radius", RADIUS))),
                line=(hl["line"] if is_hl and hl.get("line") else (None if getattr(d, "flat", False) else c.get("line"))),
                line_w=0.75, name="card")
    if is_hl and not hl.get("solid"):
        bw = 0.09
        d.add_shape(gs, "rect", x if not d.rtl else x + w - bw, y, bw, h, fill=_tok(d, b.get("bar", hl["bar"])), name="card-bar")
    inner = w - 2 * pad
    ix = x + pad
    cy = y + pad
    # header row: number / icon
    badge = None
    num = b.get("num")
    icon = b.get("icon")
    if icon:
        isz = float(b.get("icon_size", 0.34))
        ix0 = ix if not d.rtl else ix + inner - isz
        d.icon(gs, str(icon), ix0, cy, isz, acc)
        badge = isz
    if num not in (None, ""):
        chip = str(num)
        cw = max(0.42, text_width(chip, 12.5, "bold") + 0.28)
        cx = ix if not d.rtl else ix + inner - cw
        d.add_shape(gs, "pill", cx, cy - 0.02, cw, 0.34, fill=acc if not (is_hl and hl.get("solid")) else hl["chip_bg"], name="card-num")
        d.add_text(gs, cx, cy - 0.02, cw, 0.34, [{"text": chip, "size": 12.5, "weight": "bold",
                                                   "color": hl["chip_ink"] if is_hl else c["primary_ink"], "align": "center", "line": 1.0}],
                   anchor="middle", fit=False, name="card-num-text")
        badge = 0.34
    if badge:
        cy += badge + 0.12
    title = str(b.get("title") or "")
    if title:
        ts = float(b.get("title_size", 16.5 if h < 2.3 else 19))
        th = min(h * 0.5, 0.42 + (estimate_lines(title, ts, inner, "semibold", "display") - 1) * ts * 1.24 / 72)
        d.add_text(gs, ix, cy, inner, th, [{"text": title, "size": ts, "weight": "semibold", "color": ink,
                                             "align": "start", "line": 1.22, "face": b.get("title_face", "display")}],
                   fit=True, min_scale=0.7, name="card-title")
        cy += th + 0.05
    txt = str(b.get("text") or "")
    if txt and y + h - pad - cy > 0.2:
        d.add_text(gs, ix, cy, inner, y + h - pad - cy, [{"text": txt, "size": float(b.get("text_size", 12.5)),
                   "weight": "regular", "color": mut, "alpha": b.get("text_alpha", 92), "align": "start", "line": 1.42}],
                   fit=True, min_scale=0.7, name="card-text")
    if b.get("effect") is not False:
        d.a(grp, b.get("effect") or "float", int(b.get("delay", 60)), int(b.get("dur", 460)))


def _b_quote(d, slide, s, b, g, x, y, w, h):
    c = d.c
    q = str(b.get("text") or "")
    if not q:
        return
    qsize = float(b.get("size", 40 if len(q) <= 80 else 32 if len(q) <= 150 else 26))
    # never let the quote overflow a short block: cap size by available height
    avail_h = max(0.3, h - 0.2 - (0.62 if (b.get("author") or b.get("name")) else 0.0))
    for _ in range(3):
        need = estimate_lines(q, qsize, w, "extrabold", "display") * qsize * 1.36 / 72
        if need <= avail_h or qsize <= 10.0:
            break
        qsize = max(10.0, qsize * avail_h / need * 0.96)
    col = _tok(d, b.get("color"), _defs(d, g, "ink"))
    acc = _tok(d, b.get("accent"), _defs(d, g, "accent"))
    author = b.get("author") or b.get("name")
    role = b.get("role") or b.get("source")
    ah = 0.62 if author else 0.0
    bar = d.add_shape(slide.shapes, "rect", x if not d.rtl else x + w - 0.5, y + 0.04, 0.5, 0.07, fill=acc, name="quote-rule")
    d.a(bar, "wipe_left" if d.rtl else "wipe_right", 20, 320)
    qb = d.add_text(slide.shapes, x, y + 0.2, w, max(0.4, h - ah - 0.2),
                    [{"text": q, "size": qsize, "weight": "extrabold", "color": col, "align": "start",
                      "line": 1.36, "face": b.get("face", "display")}], anchor="top", fit=True, min_scale=0.5, name="quote-text")
    d.a(qb, "float", 60, 560)
    if author:
        ay = y + h - ah
        d.add_text(slide.shapes, x, ay, w, 0.32, [{"text": str(author), "size": 14.5, "weight": "semibold",
                   "color": col, "align": "start", "line": 1.1}], fit=True, min_scale=0.75, name="quote-author")
        if role:
            d.add_text(slide.shapes, x, ay + 0.32, w, 0.28, [{"text": str(role), "size": 11.5, "weight": "regular",
                       "color": _tok(d, _defs(d, g, "muted")), "alpha": 88, "align": "start", "line": 1.1}], fit=True, min_scale=0.75, name="quote-role")


def _b_image(d, slide, s, b, g, x, y, w, h):
    c = d.c
    spec = _visual_spec(s, b)
    if not spec:
        return
    vis = d.resolve_visual(spec, w, h, alt=b.get("alt") or "")
    grp = d.group(slide.shapes)
    gs = grp.shapes
    rad = _radius(d, float(b.get("radius", 0.08)))
    d.add_picture(gs, vis.path, x, y, w, h, name=b.get("name") or "custom-image",
                  focus=(float(b.get("focus_x", 0.5)), float(b.get("focus_y", 0.45))),
                  radius=rad, geom=("circle" if b.get("geom") == "circle" else "rect"),
                  flip_h=(bool(b.get("flip")) or (d.rtl and vis.is_art and bool(b.get("flip_rtl", False)))),
                  alt=b.get("alt") or "")
    caption = str(b.get("caption") or "")
    stat = b.get("stat") if isinstance(b.get("stat"), dict) else None
    if caption or stat:
        sc_h = min(1.5, max(0.8, h * 0.46))
        d.add_shape(gs, "rect", x, y + h - sc_h, w, sc_h,
                    grad=(90, [(0, c["hero_bg"], 0), (55, c["hero_bg"], 66), (100, c["hero_bg"], 94)]), name="image-scrim")
        ty = y + h - (0.66 if not stat else 0.9)
        if stat:
            sv = str(stat.get("value") or "")
            d.add_text(gs, x + 0.24, y + h - 0.88, w - 0.48, 0.46,
                       [{"text": sv, "size": 34, "weight": "bold", "color": c.get("hero_ink"), "face": "display", "align": "start", "line": 1.0}],
                       fit=True, min_scale=0.6, name="image-stat")
        if caption:
            d.add_text(gs, x + 0.24, ty if not stat else y + h - 0.42, w - 0.48, 0.3,
                       [{"text": caption, "size": 11.5, "weight": "medium", "color": c.get("hero_ink"), "alpha": 92, "align": "start", "line": 1.2}],
                       fit=True, min_scale=0.7, name="image-caption")
    if b.get("effect") is not False:
        d.a(grp, b.get("effect") or "fade", int(b.get("delay", 40)), int(b.get("dur", 460)))


def _b_shape(d, slide, s, b, g, x, y, w, h):
    kind = str(b.get("shape") or "rect").lower()
    fill = _tok(d, b.get("fill"), None)
    if fill is None and kind != "line":
        fill = d.c.get("primary")
    line = _tok(d, b.get("line"), None)
    if kind == "line":
        thick = float(b.get("thickness", 0.05))
        yy = y + (h - thick) / 2
        d.add_shape(slide.shapes, "rect", x, yy, w, thick, fill=fill or _tok(d, "line"), name=b.get("name") or "custom-line")
        return
    if kind in ("round", "pill", "circle", "oval"):
        k = "pill" if kind == "pill" else ("circle" if kind == "circle" else "round")
        if k == "circle":
            side = min(w, h)
            cx = x + (w - side) / 2
            cy = y + (h - side) / 2
            d.add_shape(slide.shapes, "circle", cx, cy, side, side, fill=fill, alpha=b.get("alpha", 100),
                        line=line, line_w=float(b.get("line_w", 1.0)), name=b.get("name") or "custom-shape")
        else:
            d.add_shape(slide.shapes, k, x, y, w, h, fill=fill, alpha=b.get("alpha", 100),
                        radius=_radius(d, float(b.get("radius", RADIUS))), line=line,
                        line_w=float(b.get("line_w", 1.0)), dash=b.get("dash"), name=b.get("name") or "custom-shape")
    else:
        d.add_shape(slide.shapes, "rect", x, y, w, h, fill=fill, alpha=b.get("alpha", 100),
                    line=line, line_w=float(b.get("line_w", 1.0)), dash=b.get("dash"), name=b.get("name") or "custom-shape")
    txt = b.get("text")
    if txt:
        tcol = _tok(d, b.get("text_color"), d.c.get("primary_ink"))
        pad = float(b.get("pad", 0.14))
        d.add_text(slide.shapes, x + pad, y, w - 2 * pad, h,
                   [{"text": str(txt), "size": float(b.get("text_size", 13)), "weight": b.get("weight", "semibold"),
                     "color": tcol, "align": b.get("align", "center"), "line": 1.28}],
                   anchor=_anchor(b.get("valign") or "middle"), fit=True, min_scale=0.6, name="custom-shape-text")


def _b_icon(d, slide, s, b, g, x, y, w, h):
    name = b.get("icon")
    if not name:
        return
    size = float(b.get("size", min(w, h, 0.6)))
    ix = x + (w - size) / 2 if b.get("align") != "start" else (x if not d.rtl else x + w - size)
    iy = y + (h - size) / 2
    d.icon(slide.shapes, str(name), ix, iy, size, _tok(d, b.get("color"), d.c.get("primary")))


def _b_bar(d, slide, s, b, g, x, y, w, h):
    c = d.c
    pct = float(b.get("pct", 0))
    pct = max(0.0, min(100.0, pct if pct <= 100 else pct))
    track = _tok(d, b.get("track"), _defs(d, g, "surface") if g.dark else (c.get("line") or c.get("surface_alt")))
    fill = _tok(d, b.get("fill"), c.get("primary"))
    label = str(b.get("label") or "")
    show_val = b.get("show_value", bool(label))
    thick = float(b.get("thickness", 0.14))
    ly = y
    if label or show_val:
        th_l = 0.3
        lx, vx = (x, x + w * 0.78) if not d.rtl else (x + w * 0.24, x)
        if label:
            d.add_text(slide.shapes, lx, ly, w * 0.76, th_l, [{"text": label, "size": 12, "weight": "semibold", "color": _tok(d, _defs(d, g, "ink")), "align": "start", "line": 1.0}],
                       anchor="middle", fit=True, min_scale=0.7, name="bar-label")
        if show_val:
            v = b.get("value_text") or (loc_num(f"{int(round(pct))}", d.fa_digits) + "٪" if d.rtl and b.get("percent", True) else f"{int(round(pct))}%")
            d.add_text(slide.shapes, vx, ly, w * 0.24, th_l, [{"text": str(v), "size": 12, "weight": "bold", "color": fill, "align": "end", "line": 1.0}],
                       anchor="middle", fit=True, min_scale=0.7, name="bar-value")
        ly += th_l + 0.04
    by = ly + max(0.0, (y + h - ly - thick) / 2)
    d.add_shape(slide.shapes, "pill", x, by, w, thick, fill=track, alpha=70, name="bar-track")
    fw = max(thick, w * pct / 100.0)
    fx = x if not d.rtl else x + w - fw
    d.add_shape(slide.shapes, "pill", fx, by, fw, thick, fill=fill, name="bar-fill")


def _b_number(d, slide, s, b, g, x, y, w, h):
    txt = str(b.get("value") or b.get("text") or "")
    if not txt:
        return
    size = float(b.get("size", 120))
    d.add_text(slide.shapes, x, y, w, h, [{"text": txt, "size": size, "weight": b.get("weight", "black"),
               "color": _tok(d, b.get("color"), _defs(d, g, "ink")), "alpha": b.get("alpha", 10),
               "align": b.get("align", "start"), "line": 0.86, "face": b.get("face", "display")}],
               anchor=_anchor(b.get("valign") or "bottom"), fit=bool(b.get("fit", False)), name="custom-number")


def _b_rule(d, slide, s, b, g, x, y, w, h):
    thick = float(b.get("thickness", 0.06))
    yy = y + (h - thick) / 2
    d.add_shape(slide.shapes, "rect", x, yy, w, thick, fill=_tok(d, b.get("fill"), _defs(d, g, "accent")), name="custom-rule")


def _cell_box(g, cell):
    """Box (x, y, w, h) in inches of a grid cell given as ``[col, row]`` or ``{col, row}``."""
    if isinstance(cell, dict):
        return g.span(cell.get("col"), cell.get("row"))
    return g.span([cell[0]], [cell[1]])


def _edge_point(box, toward, gap: float = 0.07):
    """Point where the ray from ``box`` centre toward ``toward`` leaves the box (+gap)."""
    bx, by, bw, bh = box
    cx, cy = bx + bw / 2.0, by + bh / 2.0
    dx, dy = toward[0] - cx, toward[1] - cy
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return cx, cy
    t = float("inf")
    if abs(dx) > 1e-9:
        t = min(t, (bw / 2.0) / abs(dx))
    if abs(dy) > 1e-9:
        t = min(t, (bh / 2.0) / abs(dy))
    dist = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / dist, dy / dist
    return cx + dx * t + ux * gap, cy + dy * t + uy * gap


def _b_arrow(d, slide, s, b, g, x, y, w, h):
    """Connector arrow between two grid cells (flowcharts, state machines, diagrams).

    ``from`` / ``to`` are ``[col, row]`` single cells or ``{"col": [c1, c2],
    "row": [r1, r2]}`` spans in reading order (pass the same span as the connected
    card so the arrow starts/ends at its edge). Without ``from``/``to`` the arrow runs
    horizontally across the block's own span (reading-start -> reading-end).
    Endpoints stop at the cell edges (plus a small gap) so the arrowhead stays visible
    even when cards cover their cells; placing the arrow block before or after the
    cards works either way.
    """
    if b.get("from") and b.get("to"):
        b1, b2 = _cell_box(g, b["from"]), _cell_box(g, b["to"])
        c1 = (b1[0] + b1[2] / 2.0, b1[1] + b1[3] / 2.0)
        c2 = (b2[0] + b2[2] / 2.0, b2[1] + b2[3] / 2.0)
        x1, y1 = _edge_point(b1, c2)
        x2, y2 = _edge_point(b2, c1)
    else:
        y1 = y2 = y + h / 2.0
        x1, x2 = (x + w, x) if d.rtl else (x, x + w)  # reading-start -> reading-end
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    col = _tok(d, b.get("color") or b.get("fill"), _defs(d, g, "accent"))
    conn.line.color.rgb = rgb(col)
    conn.line.width = Pt(float(b.get("line_w", b.get("thickness", 1.75))))
    ln = conn._element.spPr.find(qn("a:ln"))
    if ln is not None and str(b.get("arrow", "end")) != "none":
        ends = ["tailEnd"] if str(b.get("arrow", "end")) != "both" else ["headEnd", "tailEnd"]
        for tag in ends:
            he = etree.SubElement(ln, qn("a:" + tag))
            he.set("type", "triangle")
            he.set("w", "med")
            he.set("len", "med")
    if b.get("name"):
        conn.name = b["name"]
    eff = b.get("effect", "fade")
    if eff is not False and eff != "none":
        d.a(conn, eff, int(b.get("delay", 120)), int(b.get("dur", 420)))


BLOCK = {
    "text": _b_text, "list": _b_list, "eyebrow": _b_eyebrow, "stat": _b_stat, "card": _b_card,
    "quote": _b_quote, "image": _b_image, "shape": _b_shape, "icon": _b_icon, "bar": _b_bar,
    "number": _b_number, "rule": _b_rule, "arrow": _b_arrow,
}


# --------------------------------------------------------------------------- layout

def lay_custom(d, slide, s, idx, total, hero):
    """12-column JSON-composed slide (see module docstring)."""
    c = d.c
    # optional full-bleed background image/art
    if s.get("background") or s.get("bg_image") or (s.get("fullbleed") and _visual_spec(s) and not any(
            isinstance(b, dict) and b.get("type") == "image" and _visual_spec(s, b) for b in (s.get("blocks") or []))):
        d.background(slide, _visual_spec(s), flip=s.get("flip"))
        hero = bool(s.get("hero", True))
    elif s.get("tone"):
        from editorial import _tone  # local import avoids a circular import at module load
        tone = _tone(d, s)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = __import__("deckkit").rgb(tone["bg"])
        hero = True
    elif s.get("bg"):
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = __import__("deckkit").rgb(_tok(d, s["bg"]))
    d.chrome(slide, s, idx, total, hero=hero)

    hstyle = str(s.get("header") or s.get("header_style") or d.header_style or "standard").lower()
    has_title = bool(s.get("title") or s.get("lede"))
    top = float(s.get("top", 0.55))
    if has_title and hstyle != "none":
        top = d.header(slide, s, idx, total)
        top += float(s.get("grid_top", 0.18))
    elif hstyle != "none" and not has_title:
        top = float(s.get("top", 0.95))
    bottom = float(s.get("bottom", CONTENT_BOTTOM))
    g = Grid(d, dict(s, hero=bool(hero or s.get("hero"))), top, bottom)

    blocks = s.get("blocks") or s.get("items") or []
    for b in blocks:
        if not isinstance(b, dict):
            continue
        kind = str(b.get("type") or "text").lower()
        fn = BLOCK.get(kind)
        if fn is None:
            continue
        if b.get("span") and "col" not in b:
            x, y, w, h = g.span(*b["span"])
        else:
            x, y, w, h = g.span(b.get("col"), b.get("row"))
        pad_out = float(b.get("inset", 0) or 0)
        if pad_out:
            x, y, w, h = x + pad_out, y + pad_out, max(0.1, w - 2 * pad_out), max(0.1, h - 2 * pad_out)
        if w <= 0.05 or h <= 0.05:
            continue
        fn(d, slide, s, b, g, x, y, w, h)


CUSTOM_LAYOUTS = {"custom": lay_custom}
