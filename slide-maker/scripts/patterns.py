#!/usr/bin/env python3
"""Pattern layouts for slide-maker (research-backed, 2026 additions).

Registered by ``layouts.py``.  Each layout receives ``(deck, slide, spec, idx,
total, hero)`` like every other layout and draws only editable shapes, text,
pictures and charts.  All geometry respects ``CW``/``CONTENT_BOTTOM`` and mirrors
correctly in RTL decks through ``deck.x_start``/``slots``.
"""
from __future__ import annotations

import math

import art
from deckkit import (CONTENT_BOTTOM, CW, H, ML, W, estimate_lines, has_fa, has_latin, hx, loc_num,
                     pad2, text_width)


# --------------------------------------------------------------------------- helpers
def _visual_spec(s: dict) -> dict | None:
    img = s.get("image")
    if img:
        if isinstance(img, str) and img in art.STYLES:
            return {"art": img, "seed": s.get("seed", 1)}
        return img
    if s.get("art"):
        return {"art": s["art"], "seed": s.get("seed", 1)}
    return None


def _shadow(d, alpha: int = 22) -> dict:
    return {"color": "#000000" if d.dark else hx(d.c["hero_bg"]),
            "alpha": alpha if d.dark else 9, "blur": 26, "dist": 8}


def _num(v, d, decimals: int = 0, sign: bool = False) -> str:
    """Format a number for shape-drawn charts (Persian digits on fa decks)."""
    try:
        f = float(v)
    except Exception:
        f = 0.0
    s = f"{abs(f):,.{max(0, int(decimals))}f}"
    if d.fa_digits:
        s = loc_num(s, True).replace(",", "٬").replace(".", "٫")
    if f < 0:
        return "−" + s
    if sign and f > 0:
        return "+" + s
    return s


def _axis(v) -> dict:
    if isinstance(v, dict):
        return v
    return {"label": str(v)} if v else {}


def _frac(v, default: float | None = None) -> float | None:
    """Accept 0..1 fractions or 0..100 percentages."""
    if v is None:
        return default
    try:
        x = float(v)
    except Exception:
        return default
    if x > 1.0:
        x /= 100.0
    return max(0.0, min(1.0, x))


def _item_visual(d, item: dict, w: float, h: float, seed: int = 1, alt: str | None = None):
    """Resolve an item-level image / art spec and return a ``Visual``."""
    spec = item.get("image")
    if spec is None and item.get("art"):
        spec = item.get("art")
    if spec is None:
        spec = {"art": d.theme.get("art", "mesh"), "seed": item.get("seed", seed)}
    elif isinstance(spec, str):
        if spec in art.STYLES:
            spec = {"art": spec, "seed": item.get("seed", seed)}
    elif isinstance(spec, dict):
        spec = dict(spec)
        spec.setdefault("seed", item.get("seed", seed))
        if spec.get("query") and not spec.get("orientation"):
            spec["orientation"] = "landscape" if w >= h * 1.15 else ("portrait" if h >= w * 1.15 else "square")
    if alt is None:
        alt = item.get("alt") or item.get("title") or item.get("caption") or item.get("label")
    return d.resolve_visual(spec, w, h, alt=alt)


def _grid(d, items, top: float, bottom: float, cols: int, rows: int, gap: float,
          default_span=None):
    """Pack items into a reading-order grid; returns ``[(item, x, y, w, h)]``.

    ``default_span(i, item, n)`` may return ``(colspan, rowspan)``; items can also
    override with ``cols``/``rows`` (or ``span`` for square spans).  The grid is
    mirrored in RTL via physical column x positions from ``d.slots``.
    """
    cols, rows = max(1, int(cols)), max(1, int(rows))
    cellw = (CW - gap * (cols - 1)) / cols
    cellh = (bottom - top - gap * (rows - 1)) / rows
    pos = d.slots([cellw] * cols, gap)
    col_x = [p[0] for p in pos]
    occupied: set[tuple[int, int]] = set()
    out = []

    def fits(r, c, cs, rs):
        if r + rs > rows or c + cs > cols:
            return False
        return all((r + dr, c + dc) not in occupied for dr in range(rs) for dc in range(cs))

    for i, it in enumerate(items):
        it = it if isinstance(it, dict) else {"title": str(it)}
        span = it.get("span")
        cs = int(it.get("cols") or (span if isinstance(span, (list, tuple)) and len(span) == 2 else span) or 1)
        rs = int(it.get("rows") or (span[1] if isinstance(span, (list, tuple)) and len(span) == 2 else 1))
        if default_span:
            dcs, drs = default_span(i, it, len(items)) or (1, 1)
            if not it.get("cols") and not it.get("span") and not it.get("rows"):
                cs, rs = int(dcs), int(drs)
        cs, rs = max(1, min(cols, cs)), max(1, min(rows, rs))
        placed = None
        for try_cs, try_rs in ((cs, rs), (1, rs), (cs, 1), (1, 1)):
            for r in range(rows - try_rs + 1):
                for c in range(cols - try_cs + 1):
                    if fits(r, c, try_cs, try_rs):
                        placed = (r, c, try_cs, try_rs)
                        break
                if placed:
                    break
            if placed:
                break
        if not placed:
            continue
        r, c, cs, rs = placed
        for dr in range(rs):
            for dc in range(cs):
                occupied.add((r + dr, c + dc))
        xs = [col_x[k] for k in range(c, c + cs)]
        x = min(xs)
        w = max(xs) + cellw - x
        y = top + r * (cellh + gap)
        h = rs * cellh + (rs - 1) * gap
        out.append((it, x, y, w, h))
    return out


def _panel(d, slide, x, y, w, h, s: dict, idx: int = 0, total: int = 0, *, title_key: str = "insight"):
    """Small side insight panel shared by matrix / funnel / pyramid."""
    c = d.c
    ins = s.get(title_key) or {}
    if not isinstance(ins, dict):
        ins = {"text": str(ins)}
    value = ins.get("value")
    label = ins.get("label")
    text = ins.get("text") or ins.get("note")
    items = ins.get("items") or []
    grp = d.group(slide.shapes)
    gs = grp.shapes
    d.add_shape(gs, "round", x, y, w, h, fill=c["primary"], radius=0.22, shadow=_shadow(d))
    pad = 0.3
    cy = y + pad
    if ins.get("kicker"):
        d.add_text(gs, x + pad, cy, w - 2 * pad, 0.28, [{"text": str(ins["kicker"]), "size": 10, "weight": "semibold", "color": c["secondary"], "align": "start", "line": 1.0}], fit=False)
        cy += 0.3
    if value not in (None, ""):
        d.add_text(gs, x + pad, cy, w - 2 * pad, 0.86, [{"text": str(value), "size": 40 if len(str(value)) <= 8 else 30, "weight": "bold", "color": c["primary_ink"], "align": "start", "line": 1.05}], fit=True, min_scale=0.55, name="InsightValue")
        cy += 0.9
    if label:
        d.add_text(gs, x + pad, cy, w - 2 * pad, 0.5, [{"text": str(label), "size": 14.5, "weight": "semibold", "color": c["secondary"], "align": "start", "line": 1.2}], fit=True, min_scale=0.75)
        cy += 0.48 if estimate_lines(str(label), 14.5, w - 2 * pad, "semibold") <= 1 else 0.7
    items = items[:4]
    item_h = len(items) * 0.4
    if text:
        t_bottom = y + h - pad - (item_h + 0.04 if items else 0.0)
        d.add_text(gs, x + pad, cy, w - 2 * pad, max(0.34, t_bottom - cy), [{"text": str(text), "size": 12.2, "weight": "regular", "color": c["primary_ink"], "alpha": 88, "align": "start", "line": 1.52}], fit=True, min_scale=0.68)
    if items:
        cy = y + h - pad - item_h
        for j, row in enumerate(items):
            txt = row if isinstance(row, str) else (row.get("text") or row.get("title") or "")
            d.add_shape(gs, "circle", x + pad, cy + 0.09, 0.08, 0.08, fill=c["secondary"])
            d.add_text(gs, x + pad + 0.2, cy, w - 2 * pad - 0.2, 0.36, [{"text": str(txt), "size": 11.3, "weight": "medium", "color": c["primary_ink"], "align": "start", "line": 1.3}], fit=True, min_scale=0.7)
            cy += 0.4
    d.a(grp, "float", 100, 440)
    return grp


# --------------------------------------------------------------------------- quote
def lay_quote(d, slide, s, idx, total, hero):
    c = d.c
    d.chrome(slide, s, idx, total, hero=False)
    # portrait media at reading start (~36% width), quote at reading end
    mw = float(s.get("media_width", 4.25))
    gap = 0.62
    tw = CW - mw - gap
    pos = d.slots([mw, tw], gap)
    (mx, _), (tx, _) = pos
    top, bottom = 0.82, CONTENT_BOTTOM
    mh = bottom - top
    vis_spec = _visual_spec(s) or {"art": d.theme.get("art", "mesh"), "seed": s.get("seed", 4)}
    vis = d.resolve_visual(vis_spec, mw, mh, alt=s.get("image_alt") or s.get("name") or s.get("quote"))
    pic = d.add_picture(slide.shapes, vis.path, mx, top, mw, mh, radius=0.28, shadow=_shadow(d),
                        focus=(0.5, float(s.get("focus_y", 0.42))), alt=vis.alt)
    d.a(pic, "fade", 40, 560)
    # large quote mark tile on the portrait
    qm = 1.0
    qx = mx + 0.3 if not d.rtl else mx + mw - 0.3 - qm
    qy = top + mh - qm - 0.3
    d.add_shape(slide.shapes, "round", qx, qy, qm, qm, fill=c["secondary"], radius=0.22, shadow=_shadow(d))
    d.add_text(slide.shapes, qx, qy - 0.12, qm, qm, [{"text": "”", "size": 72, "weight": "bold", "color": c["secondary_ink"], "align": "center", "line": 1.0, "runs": [{"text": "”", "size": 72, "weight": "bold", "color": c["secondary_ink"], "script": "latin"}]}], anchor="middle", fit=False)

    y = 0.98
    if s.get("eyebrow"):
        eb = d.add_text(slide.shapes, tx, y, tw, 0.32, [{"text": str(s["eyebrow"]), "size": 10.5, "weight": "semibold", "color": c["primary"], "align": "start", "line": 1.0}], fit=False)
        d.a(eb, "fade", 30, 280)
        y += 0.4
    quote = s.get("quote") or s.get("text") or s.get("title") or ""
    qlen = len(str(quote))
    qsize = float(s.get("quote_size") or (31 if qlen <= 150 else 27 if qlen <= 230 else 23.5))
    # available space leaves room for attribution block
    attr_h = 1.5
    qh = max(1.2, bottom - y - attr_h)
    qparas = [{"text": str(quote), "size": qsize, "weight": "semibold", "color": c["ink"], "line": 1.48}]
    qb = d.add_text(slide.shapes, tx, y, tw, qh, qparas, fit=True, min_scale=0.58, name="Quote")
    d.a(qb, "float", 60, 520)
    # attribution pinned to the bottom of the text column
    ay = bottom - attr_h + 0.1
    d.add_shape(slide.shapes, "rect", tx if not d.rtl else tx + tw - 0.6, ay, 0.6, 0.07, fill=c["secondary"], name="quote-rule")
    name = s.get("name") or s.get("author") or ""
    role = s.get("role") or s.get("title_role") or ""
    if name:
        nb = d.add_text(slide.shapes, tx, ay + 0.22, tw, 0.42, [{"text": str(name), "size": 17, "weight": "semibold", "color": c["ink"], "align": "start", "line": 1.15}], fit=True, min_scale=0.72)
        d.a(nb, "fade", 60, 360)
    if role:
        rb = d.add_text(slide.shapes, tx, ay + 0.66, tw, 0.36, [{"text": str(role), "size": 12, "weight": "medium", "color": c["muted"], "align": "start", "line": 1.25}], fit=True, min_scale=0.75)
        d.a(rb, "fade", 60, 320)
    if s.get("source"):
        sb = d.add_text(slide.shapes, tx, ay + 1.04, tw, 0.3, [{"text": str(s["source"]), "size": 10.5, "weight": "regular", "color": c["muted"], "align": "start", "line": 1.2}], fit=True, min_scale=0.8)
        d.a(sb, "fade", 60, 300)


# --------------------------------------------------------------------------- bento
def lay_bento(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    if not items:
        return
    gap = float(s.get("gap", 0.22))

    def default_span(i, it, n):
        if i == 0 and n >= 3 and (it.get("hero", True)):
            return (2, 2)
        return (1, 1)

    boxes = _grid(d, items, top, bottom, 4, 2, gap, default_span)
    for i, (it, x, y, w, h) in enumerate(boxes):
        hl = bool(it.get("highlight")) or i == 0
        has_media = any(k in it for k in ("image", "art")) and bool(it.get("image") or it.get("art"))
        bg = c["primary"] if hl else c["surface"]
        ink = c["primary_ink"] if hl else c["ink"]
        mut = (c["primary_ink"] if hl else c["muted"])
        acc = c["secondary"] if hl else c["primary"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x, y, w, h, fill=bg, radius=0.22, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
        if has_media:
            vis = _item_visual(d, it, w, h, seed=10 + i, alt=it.get("alt") or it.get("title"))
            d.add_picture(gs, vis.path, x, y, w, h, radius=0.22, alt=vis.alt)
            d.add_shape(gs, "round", x, y, w, h, fill=c["hero_bg"], alpha=0, radius=0.22)
            d.add_shape(gs, "rect", x, y, w, h, grad=(90, [(0, c["hero_bg"], 12), (42, c["hero_bg"], 40), (100, c["hero_bg"], 92)]), name="bento-scrim")
            ink, mut, acc = c["hero_ink"], c["hero_muted"], c["secondary"]
        tight = w < 3.2
        inner_w = w - 2 * (0.2 if (tight and h < 2.6) else 0.24 if tight else 0.3)
        pad = (0.2 if h < 2.6 else 0.24) if tight else 0.3
        tight_h = h < 2.6
        cy = y + pad
        icon = it.get("icon")
        tag = it.get("tag") or it.get("kicker")
        if tight:
            chip = 0.34 if tight_h else 0.44
            if icon:
                ix = x + pad if not d.rtl else x + w - pad - chip
                chip_bg = c["secondary"] if (hl and not has_media) else (c["hero_ink"] if has_media else c["primary_tint"])
                d.add_shape(gs, "round", ix, cy, chip, chip, fill=chip_bg, radius=0.11, alpha=100 if (hl and not has_media) else 18 if has_media else 100)
                d.icon(gs, str(icon), ix + chip * 0.26, cy + chip * 0.26, chip * 0.48, c["secondary_ink"] if (hl and not has_media) else (c["hero_ink"] if has_media else c["primary"]))
                cy += chip + (0.06 if tight_h else 0.12)
            elif tag:
                d.add_text(gs, x + pad, cy, inner_w, 0.22, [{"text": str(tag), "size": 9.5, "weight": "semibold", "color": acc, "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
                cy += 0.28
            else:
                bx = x + pad if not d.rtl else x + w - pad - 0.34
                d.add_shape(gs, "rect", bx, cy + 0.03, 0.34, 0.05, fill=acc)
                cy += 0.18
        else:
            if icon:
                chip = 0.56
                ix = x + pad if not d.rtl else x + w - pad - chip
                chip_bg = c["secondary"] if (hl and not has_media) else (c["hero_ink"] if has_media else c["primary_tint"])
                d.add_shape(gs, "round", ix, cy, chip, chip, fill=chip_bg, radius=0.15, alpha=100 if (hl and not has_media) else 18 if has_media else 100)
                d.icon(gs, str(icon), ix + chip * 0.26, cy + chip * 0.26, chip * 0.48, c["secondary_ink"] if (hl and not has_media) else (c["hero_ink"] if has_media else c["primary"]))
                cy += chip + 0.22
            elif tag:
                d.add_text(gs, x + pad, cy, inner_w, 0.28, [{"text": str(tag), "size": 10, "weight": "semibold", "color": acc, "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
                cy += 0.34
            else:
                bx = x + pad if not d.rtl else x + w - pad - 0.42
                d.add_shape(gs, "rect", bx, cy + 0.04, 0.42, 0.06, fill=acc)
                cy += 0.28
        value = it.get("value")
        title = it.get("title") or it.get("label") or ""
        text = it.get("text") or it.get("desc") or ""
        if value not in (None, ""):
            if tight:
                vsize = 26 if tight_h else 30
                vh = 0.44 if tight_h else 0.54
            else:
                vsize = 34
                vh = 0.66
            unit = str(it.get("unit") or "")
            runs = [{"text": str(value), "size": vsize, "weight": "bold", "color": ink, "line": 1.0}]
            if unit:
                runs.append({"text": (" " if unit not in ("?", "%", "?", "+") else "") + unit, "size": vsize * 0.5, "weight": "bold", "color": acc, "line": 1.0})
            d.add_text(gs, x + pad, cy, inner_w, vh, [{"runs": runs, "size": vsize, "weight": "bold", "color": ink, "align": "start", "line": 1.02}], anchor="middle", fit=True, min_scale=0.55, name="BentoValue")
            cy += vh + 0.01
        if title:
            if tight:
                ts = 15.5 if tight_h else 17.5
                th = 0.34 if tight_h else 0.4
            else:
                ts = 21 if w >= 3.0 else 17.5
                th = 0.74 if w >= 3.0 else 0.6
            d.add_text(gs, x + pad, cy, inner_w, th, [{"text": str(title), "size": ts, "weight": "semibold", "color": ink, "align": "start", "line": 1.12 if tight else 1.2}], anchor="middle" if tight else "top", fit=True, min_scale=0.64, name="BentoTitle")
            cy += th + 0.01
        if text and y + h - pad - cy > 0.2:
            if tight:
                tsz = 10.6 if tight_h else 11.4
                tlh = 1.35 if tight_h else 1.42
            else:
                tsz = 12.3 if w < 3.2 else 13.2
                tlh = 1.48
            d.add_text(gs, x + pad, cy, inner_w, max(0.2, y + h - pad - cy), [{"text": str(text), "size": tsz, "weight": "regular", "color": mut, "alpha": 90, "align": "start", "line": tlh}], fit=True, min_scale=0.62, name="BentoBody")
        d.a(grp, "float", 85, 440)


# --------------------------------------------------------------------------- matrix
def lay_matrix(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    has_insight = bool(s.get("insight"))
    pw = CW * 0.655 if has_insight else CW
    gap = 0.28
    pos = d.slots([pw] + ([CW - pw - gap] if has_insight else []), gap)
    x, w = pos[0]
    y, h = top, bottom - top
    grp = d.group(slide.shapes)
    gs = grp.shapes
    d.add_shape(gs, "round", x, y, w, h, fill=c["surface"], radius=0.22, line=c["line"], line_w=0.75, shadow=_shadow(d))
    pad = 0.26
    gutter = 0.62
    agap = 0.08
    top_gap = 0.28
    if not d.rtl:
        ylab_x, ylab_w, ylab_align = x + pad, gutter, "end"
        px = x + pad + gutter + agap
    else:
        ylab_x, ylab_w, ylab_align = x + w - pad - gutter, gutter, "start"
        px = x + pad
    pw2 = w - 2 * pad - gutter - agap
    py = y + pad + top_gap
    ph2 = y + h - pad - 0.54 - py
    midx, midy = px + pw2 / 2, py + ph2 / 2
    d.add_shape(gs, "rect", midx - 0.008, py, 0.016, ph2, fill=c["line"])
    d.add_shape(gs, "rect", px, midy - 0.008, pw2, 0.016, fill=c["line"])
    # axis direction arrows (direction-aware)
    d.add_shape(gs, "triangle", midx - 0.07, py - 0.13, 0.14, 0.12, fill=c["muted"])
    d.icon(gs, "arrow-left" if d.rtl else "arrow-right", (px - 0.1) if d.rtl else (px + pw2 - 0.08), midy - 0.09, 0.18, c["muted"])
    xa, ya = _axis(s.get("x_axis")), _axis(s.get("y_axis"))
    x_low = xa.get("low") or xa.get("min") or xa.get("label") or ""
    x_high = xa.get("high") or xa.get("max") or ""
    y_low = ya.get("low") or ya.get("min") or ya.get("label") or ""
    y_high = ya.get("high") or ya.get("max") or ""
    ycap = py + ph2 + 0.02
    if not d.rtl:
        low_x, low_al, high_x, high_al = px, "start", px + pw2 * 0.54, "end"
    else:
        low_x, low_al, high_x, high_al = px + pw2 * 0.54, "end", px, "start"
    if x_low:
        d.add_text(gs, low_x, ycap, pw2 * 0.46, 0.24, [{"text": str(x_low), "size": 10.2, "weight": "medium", "color": c["muted"], "align": low_al, "line": 1.0}], fit=True, min_scale=0.75)
    if x_high:
        d.add_text(gs, high_x, ycap, pw2 * 0.46, 0.24, [{"text": str(x_high), "size": 10.2, "weight": "medium", "color": c["muted"], "align": high_al, "line": 1.0}], fit=True, min_scale=0.75)
    if xa.get("label"):
        d.add_text(gs, px, py + ph2 + 0.26, pw2, 0.24, [{"text": str(xa["label"]), "size": 10, "weight": "semibold", "color": c["muted"], "align": "center", "line": 1.0}], fit=True, min_scale=0.75)
    if y_high:
        d.add_text(gs, ylab_x, py - 0.03, ylab_w, 0.24, [{"text": str(y_high), "size": 10.2, "weight": "medium", "color": c["muted"], "align": ylab_align, "line": 1.0}], fit=True, min_scale=0.72)
    if y_low:
        d.add_text(gs, ylab_x, py + ph2 - 0.19, ylab_w, 0.24, [{"text": str(y_low), "size": 10.2, "weight": "medium", "color": c["muted"], "align": ylab_align, "line": 1.0}], fit=True, min_scale=0.72)
    if ya.get("label"):
        lx_ = (px + pw2 - 2.2) if d.rtl else px
        d.add_text(gs, lx_, y + pad - 0.02, 2.2, 0.22, [{"text": str(ya["label"]), "size": 9.8, "weight": "semibold", "color": c["primary"], "align": "end" if d.rtl else "start", "line": 1.0}], fit=True, min_scale=0.75)
    items = s.get("items") or s.get("quadrants") or []
    qgap = 0.16
    qw, qh = (pw2 - qgap) / 2, (ph2 - qgap) / 2
    # quadrant reading coordinates: [0]=top-start, [1]=top-end, [2]=bottom-start, [3]=bottom-end
    cell_pos = d.slots([qw, qw], qgap, x=px)
    qpos = []
    for r in range(2):
        for cc in range(2):
            qpos.append((cell_pos[cc][0], py + r * (qh + qgap)))
    numeric = bool(items) and all(isinstance(it, dict) and it.get("x") is not None and it.get("y") is not None for it in items)
    if numeric:
        for i, it in enumerate(items[:8]):
            fx = max(0.06, min(0.94, float(it.get("x", 0.5))))
            fy = max(0.08, min(0.92, float(it.get("y", 0.5))))
            cx_ = px + (1 - fx) * pw2 if d.rtl else px + fx * pw2
            cy_ = py + (1 - fy) * ph2
            bw, bh = min(2.15, max(1.1, 0.3 * pw2)), 0.72
            bx = max(px + 0.04, min(px + pw2 - bw - 0.04, cx_ - bw / 2))
            by = max(py + 0.04, min(py + ph2 - bh - 0.04, cy_ - bh / 2))
            hl = bool(it.get("highlight"))
            d.add_shape(gs, "round", bx, by, bw, bh, fill=c["primary"] if hl else c["bg_alt"], radius=0.16, line=None if hl else c["line"], line_w=0.75)
            d.add_shape(gs, "circle", bx + (bw - 0.18) / 2, by - 0.09, 0.18, 0.18, fill=c["secondary"])
            d.add_text(gs, bx + 0.12, by + 0.2, bw - 0.24, 0.46, [{"text": str(it.get("title") or it.get("label") or ""), "size": 11.5, "weight": "semibold", "color": c["primary_ink"] if hl else c["ink"], "align": "center", "line": 1.2}], fit=True, min_scale=0.68)
    else:
        for i, (qx_, qy_) in enumerate(qpos):
            if i >= len(items):
                break
            it = items[i]
            if not isinstance(it, dict):
                it = {"title": str(it)}
            hl = bool(it.get("highlight"))
            d.add_shape(gs, "round", qx_, qy_, qw, qh, fill=c["primary_tint"] if not hl else c["primary"], radius=0.16, line=None if hl else c["line"], line_w=0.6)
            ink = c["primary_ink"] if hl else c["ink"]
            mut = c["primary_ink"] if hl else c["muted"]
            acc = c["secondary"] if hl else c["primary"]
            if it.get("tag"):
                d.add_text(gs, qx_ + 0.16, qy_ + 0.1, qw - 0.32, 0.22, [{"text": str(it["tag"]), "size": 9.5, "weight": "semibold", "color": acc, "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
            d.add_text(gs, qx_ + 0.16, qy_ + (0.32 if it.get("tag") else 0.15), qw - 0.32, 0.46, [{"text": str(it.get("title") or it.get("label") or ""), "size": 16 if qw > 3 else 14, "weight": "semibold", "color": ink, "align": "start", "line": 1.15}], fit=True, min_scale=0.65, name="QuadrantTitle")
            txt = it.get("text") or it.get("desc") or ""
            if txt:
                ty_ = qy_ + (0.82 if it.get("tag") else 0.65)
                d.add_text(gs, qx_ + 0.16, ty_, qw - 0.32, max(0.3, qy_ + qh - 0.07 - ty_), [{"text": str(txt), "size": 11.2, "weight": "regular", "color": mut, "alpha": 90, "align": "start", "line": 1.4}], fit=True, min_scale=0.72)
    d.a(grp, "float", 70, 460)
    if has_insight:
        _panel(d, slide, pos[1][0], top, pos[1][1], bottom - top, s)


# --------------------------------------------------------------------------- funnel
def lay_funnel(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    has_insight = bool(s.get("insight"))
    fw = CW * 0.66 if has_insight else CW * 0.86
    gap = 0.28
    fx = d.x_start(fw) if not has_insight else d.slots([fw, CW - fw - gap], gap)[0][0]
    if has_insight and d.rtl:
        fx = d.slots([fw, CW - fw - gap], gap)[0][0]
    items = s.get("items") or []
    n = len(items)
    if not n:
        return
    vals = []
    for it in items:
        try:
            vals.append(float(it.get("value", 0)))
        except Exception:
            vals.append(0.0)
    vmax = max(vals) or 1.0
    note_on = bool(s.get("show_notes", False))
    rowgap = 0.2 if n <= 4 else 0.14
    rh = min(0.94, (bottom - top - rowgap * (n - 1)) / n)
    y0 = top + max(0.0, (bottom - top - (rh * n + rowgap * (n - 1))) / 2)
    cx = fx + fw / 2
    for i, it in enumerate(items):
        y = y0 + i * (rh + rowgap)
        frac = max(0.36, vals[i] / vmax)
        bw = fw * frac
        bx = cx - bw / 2
        hl = bool(it.get("highlight", i == 0))
        fill = c["primary"] if hl else c["primary_tint"]
        ink = c["primary_ink"] if hl else c["ink"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", bx, y, bw, rh, fill=fill, radius=0.16, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
        label = str(it.get("label") or it.get("title") or "")
        val = it.get("value")
        if val is None:
            vtxt = ""
        else:
            try:
                fv = float(val)
                dec = 0 if abs(fv - round(fv)) < 1e-9 else (1 if abs(fv) < 100 else 0)
                vtxt = _num(fv, d, dec)
            except Exception:
                vtxt = str(val)
        if it.get("unit"):
            vtxt = (vtxt + " " + str(it["unit"])).strip()
        # label inside bar at reading start, value at reading end
        lw = bw * 0.58
        vw = bw * 0.34
        lx = bx + 0.22 if not d.rtl else bx + bw - 0.22 - lw
        vx = bx + bw - 0.22 - vw if not d.rtl else bx + 0.22
        d.add_text(gs, lx, y, lw, rh, [{"text": label, "size": 15.5 if n <= 4 else 14, "weight": "semibold", "color": ink, "align": "start", "line": 1.15}], anchor="middle", fit=True, min_scale=0.62, name="FunnelLabel")
        if vtxt:
            d.add_text(gs, vx, y, vw, rh, [{"text": vtxt, "size": 16, "weight": "bold", "color": c["secondary"] if hl else c["primary"], "align": "end", "line": 1.0}], anchor="middle", fit=True, min_scale=0.62, name="FunnelValue")
        if i < n - 1:
            nxt = vals[i + 1] if i + 1 < len(vals) else 0
            if vals[i] and nxt or s.get("show_conversion"):
                pct = 0 if not vals[i] else max(0.0, min(999.0, nxt / vals[i] * 100))
                chip_txt = _num(pct, d, 0) + ("٪" if d.fa_digits else "%")
                cw_ = 0.86
                cxx = cx - cw_ / 2
                cyy = y + rh + (rowgap - 0.26) / 2
                d.add_shape(slide.shapes, "pill", cxx, cyy, cw_, 0.26, fill=c["bg_alt"] if not d.dark else c["surface"], line=c["line"], line_w=0.5)
                d.add_text(slide.shapes, cxx, cyy, cw_, 0.26, [{"text": chip_txt, "size": 9, "weight": "semibold", "color": c["muted"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
        d.a(grp, "float", 85, 430)
    if has_insight:
        ip = d.slots([fw, CW - fw - gap], gap)[1]
        _panel(d, slide, ip[0], top, ip[1], bottom - top, s)


# --------------------------------------------------------------------------- pyramid
def lay_pyramid(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or s.get("layers") or []
    n = len(items)
    if not n:
        return
    has_side = bool(s.get("insight")) or any(isinstance(it, dict) and (it.get("text") or it.get("desc")) for it in items)
    gap = 0.28
    if has_side:
        pw = CW * 0.47
        sw = CW - pw - gap
        pos = d.slots([pw, sw], gap)
        (px, _), (sx, _) = pos
    else:
        pw = CW * 0.64
        px = d.x_start(CW) + (CW - pw) / 2
        sx = 0
    rowgap = 0.11 if n <= 5 else 0.07
    rh = min(0.98, (bottom - top - rowgap * (n - 1)) / n)
    total_h = rh * n + rowgap * (n - 1)
    y0 = top + max(0.0, (bottom - top - total_h) / 2)
    cx = px + pw / 2
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            it = {"label": str(it)}
        frac = 0.48 + 0.52 * ((i + 0.0) / max(1, n - 1)) if n > 1 else 1.0
        bw = pw * frac
        bx = cx - bw / 2
        y = y0 + i * (rh + rowgap)
        hl = bool(it.get("highlight", i == 0))
        fill = c["primary"] if hl else (c["primary_tint"] if i % 2 else c["bg_alt"])
        ink = c["primary_ink"] if hl else c["ink"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", bx, y, bw, rh, fill=fill, radius=0.15, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
        # level number at reading start, label centered, optional value at reading end
        num = str(it.get("num") or loc_num(pad2(i + 1, d.fa_digits), d.fa_digits))
        d.add_shape(gs, "circle", bx + 0.14 if not d.rtl else bx + bw - 0.14 - 0.34, y + (rh - 0.34) / 2, 0.34, 0.34,
                    fill=c["secondary"] if hl else c["surface"], line=None if hl else c["line"], line_w=0.5)
        d.add_text(gs, bx + 0.14 if not d.rtl else bx + bw - 0.14 - 0.34, y + (rh - 0.34) / 2, 0.34, 0.34,
                   [{"text": num, "size": 9.5, "weight": "bold", "color": c["secondary_ink"] if hl else c["primary"], "align": "center", "line": 1.0}],
                   anchor="middle", fit=False)
        label = str(it.get("label") or it.get("title") or "")
        value = it.get("value")
        vw_ = 0.0
        if value not in (None, ""):
            vw_ = min(1.05, max(0.52, bw * 0.27))
            vx = bx + bw - 0.18 - vw_ if not d.rtl else bx + 0.18
            d.add_text(gs, vx, y, vw_, rh, [{"text": str(value), "size": 13, "weight": "bold", "color": c["secondary"] if hl else c["primary"], "align": "end" if not d.rtl else "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.62)
        lw = bw - 0.9 - vw_
        lx = bx + 0.54 if not d.rtl else bx + 0.36 + vw_
        d.add_text(gs, lx, y, max(0.4, lw), rh, [{"text": label, "size": 14.5 if n <= 5 else 13, "weight": "semibold", "color": ink, "align": "center", "line": 1.15}], anchor="middle", fit=True, min_scale=0.6, name="PyramidLabel")
        d.a(grp, "float", 80, 420)
    if has_side:
        if s.get("insight"):
            _panel(d, slide, sx, top, sw, bottom - top, s, idx, total)
        else:
            rows = [it if isinstance(it, dict) else {"title": str(it)} for it in items]
            rr = (bottom - top) / max(1, len(rows))
            for i, it in enumerate(rows):
                y = top + i * rr
                grp = d.group(slide.shapes)
                gs = grp.shapes
                d.add_shape(gs, "circle", sx + (0 if not d.rtl else sw - 0.38), y + 0.08, 0.38, 0.38,
                            fill=c["primary"] if bool(it.get("highlight", i == 0)) else c["primary_tint"])
                d.add_text(gs, sx + (0 if not d.rtl else sw - 0.38), y + 0.08, 0.38, 0.38,
                           [{"text": pad2(i + 1, d.fa_digits), "size": 10, "weight": "bold", "color": c["primary_ink"] if bool(it.get("highlight", i == 0)) else c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
                tx_ = sx + 0.54 if not d.rtl else sx
                tw_ = sw - 0.54
                d.add_text(gs, tx_, y + 0.03, tw_, 0.34, [{"text": str(it.get("label") or it.get("title") or ""), "size": 14, "weight": "semibold", "color": c["ink"], "align": "start", "line": 1.15}], fit=True, min_scale=0.7)
                txt = str(it.get("text") or it.get("desc") or "")
                if txt:
                    d.add_text(gs, tx_, y + 0.38, tw_, max(0.28, rr - 0.46), [{"text": txt, "size": 11.6, "weight": "regular", "color": c["muted"], "align": "start", "line": 1.42}], fit=True, min_scale=0.66)
                d.a(grp, "float", 85, 420)


# --------------------------------------------------------------------------- roadmap
def lay_roadmap(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    periods = s.get("periods") or s.get("columns") or ["Q1", "Q2", "Q3", "Q4"]
    periods = [str(p.get("label") if isinstance(p, dict) else p) for p in periods]
    nper = max(1, len(periods))
    tasks = s.get("items") or s.get("tasks") or []
    if not tasks:
        return
    label_w = float(s.get("label_width", 3.05))
    g = 0.18
    ppos = d.slots([label_w, CW - label_w - g], g)
    (lx, lw), (px, pw) = ppos
    hu = 0.4
    legend_on = bool(s.get("show_legend", True))
    legend_h = 0.32 if legend_on else 0.0
    rows_top = top + hu
    rows_bottom = bottom - legend_h
    n = len(tasks)
    row_h = max(0.5, min(0.86, (rows_bottom - rows_top) / n))
    rows_h = row_h * n
    seg = pw / nper

    def tx(t: float) -> float:
        t = max(0.0, min(float(nper), float(t)))
        return px + (pw - t * seg) if d.rtl else px + t * seg

    # header period labels + vertical grid
    for k, p in enumerate(periods):
        xa, xb = tx(k), tx(k + 1)
        xmin, wseg = min(xa, xb), abs(xb - xa)
        d.add_text(slide.shapes, xmin + 0.04, top, max(0.2, wseg - 0.08), hu - 0.04,
                   [{"text": p, "size": 11.5, "weight": "semibold", "color": c["primary"], "align": "center", "line": 1.0}],
                   anchor="middle", fit=True, min_scale=0.7)
    for k in range(nper + 1):
        xline = tx(k)
        d.add_shape(slide.shapes, "rect", min(max(lx, xline), lx + CW - lw) - 0.005, rows_top, 0.01, rows_h,
                    fill=c["line"], alpha=70, name="roadmap-grid")
    if s.get("today") is not None:
        try:
            xt = tx(float(s["today"]))
            d.add_shape(slide.shapes, "rect", xt - 0.014, rows_top, 0.028, rows_h, fill=c["accent"], name="today-line")
        except Exception:
            pass
    for i, task in enumerate(tasks):
        if not isinstance(task, dict):
            task = {"label": str(task)}
        y = rows_top + i * row_h
        hl = bool(task.get("highlight"))
        # row zebra
        d.add_shape(slide.shapes, "rect", d.x_start(CW), y + 0.04, CW, row_h - 0.08,
                    fill=c["surface"] if i % 2 == 0 else c["bg_alt"], alpha=55 if not d.dark else 35, name="roadmap-row")
        label = str(task.get("label") or task.get("title") or "")
        sub = task.get("owner") or task.get("note") or ""
        prog = _frac(task.get("progress"))
        if prog is not None:
            ptxt = _num(prog * 100, d, 0) + ("٪" if d.fa_digits else "%")
            sub = (str(sub) + " · " + ptxt) if sub else ptxt
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_text(gs, lx, y, lw - 0.18, 0.34, [{"text": label, "size": 13.2, "weight": "semibold", "color": c["primary"] if hl else c["ink"], "align": "start", "line": 1.1}],
                   anchor="middle" if not sub else "top", fit=True, min_scale=0.66, name="TaskLabel")
        if sub:
            d.add_text(gs, lx, y + row_h / 2 + 0.0, lw - 0.18, 0.26, [{"text": sub, "size": 9.6, "weight": "medium", "color": c["muted"], "align": "start", "line": 1.0}],
                       anchor="middle", fit=True, min_scale=0.72)
        # bar
        try:
            st = float(task.get("start", 0))
        except Exception:
            st = 0.0
        if isinstance(task.get("start"), str) and not str(task.get("start")).replace(".", "", 1).lstrip("-").isdigit():
            try:
                st = float(periods.index(str(task["start"])))
            except Exception:
                st = 0.0
        try:
            en = float(task.get("end", st + 1))
        except Exception:
            en = st + 1.0
        if isinstance(task.get("end"), str) and not str(task.get("end")).replace(".", "", 1).lstrip("-").isdigit():
            try:
                en = float(periods.index(str(task["end"])))
            except Exception:
                en = st + 1.0
        st = max(0.0, min(float(nper), st))
        en = max(st + 0.04, min(float(nper), en))
        xa, xb = tx(st), tx(en)
        bx, bw = min(xa, xb), max(0.08, abs(xb - xa))
        bh = min(0.44, row_h * 0.56)
        by = y + (row_h - bh) / 2
        d.add_shape(gs, "round", px, by, pw, bh, fill=c["bg_alt"] if not d.dark else c["surface"], alpha=60, radius=0.12, name="roadmap-track")
        base_col = c["secondary"] if hl else c["primary"]
        d.add_shape(gs, "round", bx, by, bw, bh, fill=base_col, radius=0.12, name="roadmap-bar")
        if prog is not None and prog > 0:
            fw = max(0.06, bw * prog)
            fx = (bx + bw - fw) if d.rtl else bx
            ov_col = c["primary"] if hl else c["secondary"]
            d.add_shape(gs, "round", fx, by, fw, bh, fill=ov_col, radius=0.12, name="roadmap-progress")
        # milestone diamond at explicit time or at bar end
        mspec = task.get("milestone")
        if mspec:
            try:
                mt = float(mspec) if not isinstance(mspec, bool) else en
            except Exception:
                mt = en
            mx_ = tx(mt)
            dsz = 0.26
            d.add_shape(gs, "diamond", mx_ - dsz / 2, by + (bh - dsz) / 2, dsz, dsz,
                        fill=c["accent"], line=c["surface"], line_w=1.25, name="milestone")
        d.a(grp, "float", 70, 400)
    if legend_on:
        ly = bottom - 0.28
        labels = s.get("legend_labels") or (["برنامه", "پیشرفت", "نقطه عطف"] if d.lang == "fa" else ["Planned", "Progress", "Milestone"])
        chips = [(c["primary"], str(labels[0])), (c["secondary"], str(labels[1])), (c["accent"], str(labels[2]))]
        cx0 = d.x_start(CW)
        for col, txt in chips:
            d.add_shape(slide.shapes, "round", cx0, ly + 0.05, 0.2, 0.13, fill=col, radius=0.04)
            tw_ = max(0.7, text_width(txt, 9.5, "medium") + 0.16)
            d.add_text(slide.shapes, cx0 + 0.28, ly, tw_, 0.24, [{"text": txt, "size": 9.5, "weight": "medium", "color": c["muted"], "align": "start", "line": 1.0}], fit=False)
            cx0 += 0.28 + tw_ + 0.28


# --------------------------------------------------------------------------- waterfall
def lay_waterfall(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    raw = s.get("items")
    if raw is None:
        cats = s.get("categories") or []
        vals = s.get("values") or []
        raw = [{"label": str(c), "value": v} for c, v in zip(cats, vals)]
    items = []
    for it in raw:
        if isinstance(it, dict):
            it = dict(it)
        else:
            it = {"value": it}
        try:
            it["value"] = float(it.get("value", 0))
        except Exception:
            it["value"] = 0.0
        it["label"] = str(it.get("label") or it.get("category") or it.get("title") or "")
        it["total"] = bool(it.get("total") or it.get("is_total"))
        items.append(it)
    n = len(items)
    if not n:
        return
    bars = []
    cum = 0.0
    for it in items:
        v = it["value"]
        if it["total"]:
            low, high = (0.0, v) if v >= 0 else (v, 0.0)
            bars.append({"low": low, "high": high, "prev": cum, "it": it, "v": v})
            cum = v
        else:
            low, high = (cum, cum + v) if v >= 0 else (cum + v, cum)
            bars.append({"low": low, "high": high, "prev": cum, "it": it, "v": v})
            cum += v
    allv = [0.0] + [b["low"] for b in bars] + [b["high"] for b in bars]
    ymin = float(s.get("y_min", min(allv)))
    ymax = float(s.get("y_max", max(allv)))
    if ymax - ymin < 1e-9:
        ymax += 1.0
    pad_v = (ymax - ymin) * 0.12 if "y_min" not in s and "y_max" not in s else 0.0
    ymin -= pad_v
    ymax += pad_v
    legend_on = bool(s.get("show_legend", True))
    legend_h = 0.34 if legend_on else 0.0
    cat_h = 0.42
    axis_w = 0.52
    pos = d.slots([axis_w, CW - axis_w], 0.0)
    (ax, aw), (px, pw) = pos
    py, ph = top, bottom - top - cat_h - legend_h
    rng = ymax - ymin

    def yv(v):
        return py + ph - (v - ymin) / rng * ph

    # gridlines + y labels
    steps = 4
    dec = 0 if rng >= 12 else 1
    for k in range(steps + 1):
        val = ymin + rng * k / steps
        yy = yv(val)
        d.add_shape(slide.shapes, "rect", px, yy - 0.006, pw, 0.012, fill=c["line"], alpha=75 if k else 100, name="waterfall-grid")
        d.add_text(slide.shapes, ax, yy - 0.13, aw - 0.08, 0.26, [{"text": _num(val, d, dec), "size": 9.5, "weight": "medium", "color": c["muted"], "align": "end", "line": 1.0}],
                   anchor="middle", fit=True, min_scale=0.7)
    # bars
    step = pw / n
    bw = min(0.96, step * 0.58)
    if n == 1:
        slots = [(px + (pw - bw) / 2, bw)]
    else:
        gapx = (pw - n * bw) / (n - 1)
        slots = d.slots([bw] * n, gapx, x=px)
    for i, b in enumerate(bars):
        x, w = slots[i]
        it = b["it"]
        ytop, ybot = yv(b["high"]), yv(b["low"])
        bh = max(0.05, ybot - ytop)
        if it["total"]:
            col = c["secondary"]
            ink = c["secondary_ink"]
        elif b["v"] < 0:
            col = c["accent"]
            ink = c["primary_ink"] if not d.dark else c["ink"]
        else:
            col = c["primary"]
            ink = c["primary_ink"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x, ytop, w, bh, fill=col, radius=0.08, shadow=_shadow(d, 14), name="waterfall-bar")
        # connector from previous bar
        if i > 0:
            prev_x, prev_w = slots[i - 1]
            cy_ = yv(b["prev"])
            if prev_x < x:
                cx1, cx2 = prev_x + prev_w, x
            else:
                cx1, cx2 = x + w, prev_x
            if cx2 > cx1 + 0.01:
                d.add_shape(gs, "rect", cx1, cy_ - 0.009, cx2 - cx1, 0.018, fill=c["muted"], alpha=55, name="waterfall-connector")
        # value label above positive / below negative (inside total if tall)
        vtxt = _num(b["v"], d, 0 if abs(b["v"]) >= 10 else 1, sign=(not it["total"]))
        if it.get("label_value"):
            vtxt = str(it["label_value"])
        if bh > 0.56 and w > 0.62:
            d.add_text(gs, x + 0.04, ytop, w - 0.08, bh, [{"text": vtxt, "size": 10.5, "weight": "bold", "color": ink, "align": "center", "line": 1.0}], anchor="middle", fit=True, min_scale=0.65)
        else:
            ly = ytop - 0.3 if b["v"] >= 0 else ybot + 0.03
            d.add_text(gs, x - 0.1, ly, w + 0.2, 0.27, [{"text": vtxt, "size": 11.5, "weight": "bold", "color": c["ink"] if b["v"] >= 0 else c["accent"], "align": "center", "line": 1.0}], anchor="middle", fit=True, min_scale=0.65)
        # category caption
        d.add_text(gs, x - 0.12, py + ph + 0.08, w + 0.24, cat_h - 0.08, [{"text": it["label"], "size": 11.2, "weight": "semibold" if it["total"] else "medium", "color": c["primary"] if it["total"] else c["ink"], "align": "center", "line": 1.15}], anchor="top", fit=True, min_scale=0.6)
        d.a(grp, "float", 75, 410)
    if legend_on:
        ly = bottom - 0.28
        labels = s.get("legend_labels") or (["افزایش", "کاهش", "جمع"] if d.lang == "fa" else ["Increase", "Decrease", "Total"])
        chips = [(c["primary"], str(labels[0])), (c["accent"], str(labels[1])), (c["secondary"], str(labels[2]))]
        cx0 = d.x_start(CW)
        for col, txt in chips:
            d.add_shape(slide.shapes, "round", cx0, ly + 0.05, 0.2, 0.13, fill=col, radius=0.04)
            tw_ = max(0.7, text_width(txt, 9.5, "medium") + 0.16)
            d.add_text(slide.shapes, cx0 + 0.28, ly, tw_, 0.24, [{"text": txt, "size": 9.5, "weight": "medium", "color": c["muted"], "align": "start", "line": 1.0}], fit=False)
            cx0 += 0.28 + tw_ + 0.28


# --------------------------------------------------------------------------- cycle
def lay_cycle(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or s.get("steps") or []
    n = len(items)
    if not n:
        return
    center = s.get("center") or {}
    if not isinstance(center, dict):
        center = {"value": str(center)}
    if n == 4:
        cx, cy = W / 2, top + (bottom - top) / 2
        r = 1.95
        d.add_shape(slide.shapes, "circle", cx - r, cy - r, 2 * r, 2 * r, fill=None, line=c["line"], line_w=1.1, name="cycle-ring")
        # four small direction badges on the ring diagonals
        for ang in (-45, 45, 135, 225):
            if d.rtl:
                ang = -ang
            bx = cx + (r - 0.02) * math.cos(math.radians(ang)) - 0.16
            by = cy + (r - 0.02) * math.sin(math.radians(ang)) - 0.16
            d.add_shape(slide.shapes, "circle", bx, by, 0.32, 0.32, fill=c["bg"], line=c["line"], line_w=0.75, name="cycle-direction")
            d.icon(slide.shapes, "refresh-cw", bx + 0.08, by + 0.08, 0.16, c["primary"])
        # center disc (sized to leave a clear gap above the bottom card)
        cd = 1.9
        cgrp = d.group(slide.shapes)
        cgs = cgrp.shapes
        d.add_shape(cgs, "circle", cx - cd / 2, cy - cd / 2, cd, cd, fill=c["primary"], line=c["surface"], line_w=3.0, shadow=_shadow(d, 30), name="cycle-center")
        cy0 = cy - cd / 2 + 0.2
        if center.get("kicker"):
            d.add_text(cgs, cx - cd / 2 + 0.2, cy0, cd - 0.4, 0.22, [{"text": str(center["kicker"]), "size": 9, "weight": "semibold", "color": c["secondary"], "align": "center", "line": 1.0}], fit=True, min_scale=0.75)
            cy0 += 0.2
        if center.get("value") not in (None, ""):
            val = str(center["value"])
            d.add_text(cgs, cx - cd / 2 + 0.18, cy0, cd - 0.36, 0.58, [{"text": val, "size": 32 if len(val) <= 6 else 25, "weight": "bold", "color": c["primary_ink"], "align": "center", "line": 1.0}], anchor="middle", fit=True, min_scale=0.5, name="CycleValue")
            cy0 += 0.55
        if center.get("label"):
            d.add_text(cgs, cx - cd / 2 + 0.18, cy0, cd - 0.36, 0.42, [{"text": str(center["label"]), "size": 12, "weight": "semibold", "color": c["primary_ink"], "align": "center", "line": 1.18}], anchor="top", fit=True, min_scale=0.62)
        d.a(cgrp, "zoom", 20, 440)
        # card boxes: top, end-side, bottom, start-side (reading order)
        cw_tb, ch_tb = 4.3, 1.24
        cw_side, ch_side = 2.55, 1.76
        cards = [
            (cx - cw_tb / 2, top, cw_tb, ch_tb, False),
            (d.x_end(cw_side), cy - ch_side / 2, cw_side, ch_side, False),
            (cx - cw_tb / 2, bottom - ch_tb, cw_tb, ch_tb, False),
            (d.x_start(cw_side), cy - ch_side / 2, cw_side, ch_side, False),
        ]
        for i, it in enumerate(items):
            if not isinstance(it, dict):
                it = {"title": str(it)}
            x, y, w, h, _ = cards[i]
            hl = bool(it.get("highlight"))
            grp = d.group(slide.shapes)
            gs = grp.shapes
            d.add_shape(gs, "round", x, y, w, h, fill=c["primary"] if hl else c["surface"], radius=0.2, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
            ink = c["primary_ink"] if hl else c["ink"]
            mut = c["primary_ink"] if hl else c["muted"]
            acc = c["secondary"] if hl else c["primary"]
            badge = 0.38
            horizontal = i in (0, 2)
            if horizontal:
                # compact horizontal strip: [badge] Title ............ icon / body
                bx = x + 0.2 if not d.rtl else x + w - 0.2 - badge
                d.add_shape(gs, "circle", bx, y + 0.14, badge, badge, fill=c["secondary"] if hl else c["primary_tint"])
                d.add_text(gs, bx, y + 0.14, badge, badge, [{"text": loc_num(pad2(i + 1, d.fa_digits), d.fa_digits), "size": 10, "weight": "bold", "color": c["secondary_ink"] if hl else c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
                if it.get("icon"):
                    ix = x + w - 0.2 - 0.26 if not d.rtl else x + 0.2
                    d.icon(gs, str(it["icon"]), ix, y + 0.2, 0.24, acc)
                tx_ = x + 0.68 if not d.rtl else x + 0.2
                tw_ = w - 0.88
                d.add_text(gs, tx_, y + 0.14, tw_ - 0.3, 0.38, [{"text": str(it.get("title") or it.get("label") or ""), "size": 15.5, "weight": "semibold", "color": ink, "align": "start", "line": 1.1}], anchor="middle", fit=True, min_scale=0.68, name="CycleTitle")
                txt = it.get("text") or it.get("desc") or ""
                if txt:
                    d.add_text(gs, x + 0.2, y + 0.58, w - 0.4, max(0.26, h - 0.7), [{"text": str(txt), "size": 11, "weight": "regular", "color": mut, "alpha": 90, "align": "start", "line": 1.38}], fit=True, min_scale=0.7)
            else:
                bx = x + 0.22 if not d.rtl else x + w - 0.22 - badge
                d.add_shape(gs, "circle", bx, y + 0.16, badge, badge, fill=c["secondary"] if hl else c["primary_tint"])
                d.add_text(gs, bx, y + 0.16, badge, badge, [{"text": loc_num(pad2(i + 1, d.fa_digits), d.fa_digits), "size": 10, "weight": "bold", "color": c["secondary_ink"] if hl else c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
                if it.get("icon"):
                    ix = x + w - 0.22 - 0.3 if not d.rtl else x + 0.22
                    d.icon(gs, str(it["icon"]), ix, y + 0.21, 0.24, acc)
                tx_ = x + 0.22
                tw_ = w - 0.44
                d.add_text(gs, tx_, y + 0.58, tw_, 0.34, [{"text": str(it.get("title") or it.get("label") or ""), "size": 16, "weight": "semibold", "color": ink, "align": "start", "line": 1.15}], fit=True, min_scale=0.68, name="CycleTitle")
                txt = it.get("text") or it.get("desc") or ""
                if txt:
                    ty_ = y + 0.93
                    d.add_text(gs, tx_, ty_, tw_, max(0.26, y + h - 0.14 - ty_), [{"text": str(txt), "size": 11.2, "weight": "regular", "color": mut, "alpha": 90, "align": "start", "line": 1.4}], fit=True, min_scale=0.7)
            d.a(grp, "float", 85, 430)
        return
    # fallback grid for n != 4
    has_center = bool(center)
    gb = bottom - (0.86 if has_center else 0)
    cols = 3 if n in (3, 5, 6) else (2 if n == 2 else min(4, n))
    rows = math.ceil(n / cols)
    boxes = _grid(d, items, top, gb, cols, rows, 0.24)
    for i, (it, x, y, w, h) in enumerate(boxes):
        if not isinstance(it, dict):
            it = {"title": str(it)}
        hl = bool(it.get("highlight"))
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x, y, w, h, fill=c["primary"] if hl else c["surface"], radius=0.2, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
        ink = c["primary_ink"] if hl else c["ink"]
        mut = c["primary_ink"] if hl else c["muted"]
        pad = 0.26
        badge = 0.44
        bx = x + pad if not d.rtl else x + w - pad - badge
        d.add_shape(gs, "circle", bx, y + pad, badge, badge, fill=c["secondary"] if hl else c["primary_tint"])
        d.add_text(gs, bx, y + pad, badge, badge, [{"text": loc_num(pad2(i + 1, d.fa_digits), d.fa_digits), "size": 11, "weight": "bold", "color": c["secondary_ink"] if hl else c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
        if it.get("icon"):
            ix = x + w - pad - 0.28 if not d.rtl else x + pad
            d.icon(gs, str(it["icon"]), ix, y + pad + 0.07, 0.26, c["secondary"] if hl else c["primary"])
        d.add_text(gs, x + pad, y + pad + 0.58, w - 2 * pad, 0.62, [{"text": str(it.get("title") or it.get("label") or ""), "size": 17, "weight": "semibold", "color": ink, "align": "start", "line": 1.2}], fit=True, min_scale=0.68, name="CycleTitle")
        txt = it.get("text") or it.get("desc") or ""
        if txt:
            ty_ = y + pad + 0.58 + 0.66
            d.add_text(gs, x + pad, ty_, w - 2 * pad, max(0.28, y + h - pad - ty_), [{"text": str(txt), "size": 11.8, "weight": "regular", "color": mut, "alpha": 90, "align": "start", "line": 1.42}], fit=True, min_scale=0.66)
        d.a(grp, "float", 80, 420)
    if has_center:
        grp = d.group(slide.shapes)
        gs = grp.shapes
        byy = bottom - 0.68
        d.add_shape(gs, "round", d.x_start(CW), byy, CW, 0.68, fill=c["primary"], radius=0.18, shadow=_shadow(d))
        runs = []
        if center.get("value") not in (None, ""):
            runs.append({"text": str(center["value"]) + "  ", "size": 21, "weight": "bold", "color": c["primary_ink"]})
        if center.get("label"):
            runs.append({"text": str(center["label"]), "size": 14, "weight": "semibold", "color": c["secondary"]})
        if runs:
            d.add_text(gs, d.x_start(CW) + 0.26, byy, CW - 0.52, 0.68, [{"runs": runs, "size": 14, "weight": "semibold", "color": c["primary_ink"], "align": "start", "line": 1.1}], anchor="middle", fit=True, min_scale=0.7)
        d.a(grp, "float", 90, 380)


# --------------------------------------------------------------------------- gallery
def lay_gallery(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or s.get("photos") or []
    n = len(items)
    if not n:
        return
    if n == 1:
        cols, rows = 1, 1
    elif n == 2:
        cols, rows = 2, 1
    elif n == 3:
        cols, rows = 3, 1
    elif n == 4:
        cols, rows = 2, 2
    elif n == 5:
        cols, rows = 4, 2
    elif n == 6:
        cols, rows = 3, 2
    elif n == 7:
        cols, rows = 4, 2
    elif n == 8:
        cols, rows = 4, 2
    else:
        cols, rows = 4, math.ceil(n / 4)

    def default_span(i, it, cnt):
        if cnt == 5 and i == 0:
            return (2, 2)
        if cnt == 7 and i == 0:
            return (2, 1)
        return (1, 1)

    gap = float(s.get("gap", 0.2))
    boxes = _grid(d, items, top, bottom, cols, rows, gap, default_span)
    for i, (it, x, y, w, h) in enumerate(boxes):
        if not isinstance(it, dict):
            it = {"title": str(it)}
        grp = d.group(slide.shapes)
        gs = grp.shapes
        vis = _item_visual(d, it, w, h, seed=31 + i, alt=it.get("alt") or it.get("title") or it.get("caption") or f"Gallery image {i + 1}")
        d.add_picture(gs, vis.path, x, y, w, h, radius=0.2, alt=vis.alt, shadow=_shadow(d))
        has_txt = bool(it.get("title") or it.get("caption") or it.get("tag"))
        if has_txt:
            d.add_shape(gs, "round", x, y, w, h, fill=c["hero_bg"], alpha=0, radius=0.2)
            sc_h = min(h, max(1.15, h * 0.52))
            d.add_shape(gs, "rect", x, y + h - sc_h, w, sc_h, grad=(90, [(0, c["hero_bg"], 0), (55, c["hero_bg"], 62), (100, c["hero_bg"], 94)]), name="gallery-scrim")
        tag = it.get("tag")
        if tag:
            tw_ = min(w - 0.28, text_width(str(tag), 9.5, "semibold") + 0.42)
            tx_ = x + 0.16 if not d.rtl else x + w - 0.16 - tw_
            d.add_shape(gs, "pill", tx_, y + 0.16, tw_, 0.3, fill=c["secondary"], name="gallery-tag-bg")
            d.add_text(gs, tx_ + 0.06, y + 0.16, tw_ - 0.12, 0.3, [{"text": str(tag), "size": 9.5, "weight": "semibold", "color": c["secondary_ink"], "align": "center", "line": 1.0}], anchor="middle", fit=True, min_scale=0.7)
        if it.get("title") or it.get("caption"):
            pad = 0.2 if h > 2.3 else 0.16
            title = str(it.get("title") or "")
            caption = str(it.get("caption") or it.get("text") or "")
            ts = 19 if (w > 3.2 and h > 2.9) else (16 if h > 2.2 else 13.5)
            th = 0.4 if ts >= 16 else 0.32
            cy_ = y + h - pad - th - (0.28 if caption else 0.0)
            if title:
                d.add_text(gs, x + pad, cy_, w - 2 * pad, th, [{"text": title, "size": ts, "weight": "semibold", "color": c["hero_ink"], "align": "start", "line": 1.12}], anchor="middle" if not caption else "top", fit=True, min_scale=0.64, name="GalleryTitle")
            if caption and h > 1.9:
                d.add_text(gs, x + pad, cy_ + th + 0.01, w - 2 * pad, 0.27, [{"text": caption, "size": 11.2, "weight": "regular", "color": c["hero_muted"], "align": "start", "line": 1.25}], fit=True, min_scale=0.7)
        d.a(grp, "float", 80, 460)


# --------------------------------------------------------------------------- beforeafter
def lay_beforeafter(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    verdict = s.get("verdict")
    if verdict:
        bottom -= 0.86
    gap = 1.02
    pw = (CW - gap) / 2
    pos = d.slots([pw, pw], gap)
    panels = [s.get("before") or s.get("left") or {}, s.get("after") or s.get("right") or {}]
    defaults = (["قبل", "بعد"] if d.lang == "fa" else ["Before", "After"])
    ph = bottom - top
    for i, panel in enumerate(panels):
        if not isinstance(panel, dict):
            panel = {"title": str(panel)}
        x, w = pos[i]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        # background art/image fills the whole panel
        img_spec = panel.get("image") or panel.get("art")
        if not img_spec:
            img_spec = {"art": d.theme.get("art", "mesh") if i == 0 else "waves", "seed": s.get("seed", 4) + i * 5}
        key_ok = isinstance(img_spec, str) and img_spec in art.STYLES
        my_item = {"image": ({"art": img_spec} if key_ok else img_spec), "seed": panel.get("seed", 12 + i)}
        vis = _item_visual(d, my_item, w, ph, seed=12 + i, alt=panel.get("alt") or panel.get("image_alt") or panel.get("title") or defaults[i])
        d.add_picture(gs, vis.path, x, top, w, ph, radius=0.24, alt=vis.alt, shadow=_shadow(d))
        d.add_shape(gs, "rect", x, top, w, ph, grad=(90, [(0, c["hero_bg"], 8), (48, c["hero_bg"], 26), (100, c["hero_bg"], 92)]), name="ba-scrim")
        # badge label top-start
        lab = str(panel.get("label") or defaults[i])
        lw_ = min(w - 0.4, text_width(lab, 11, "semibold") + 0.5)
        lx = x + 0.22 if not d.rtl else x + w - 0.22 - lw_
        d.add_shape(gs, "pill", lx, top + 0.22, lw_, 0.36, fill=c["secondary"] if i == 1 else c["hero_ink"], alpha=100 if i == 1 else 90, name="ba-label-bg")
        d.add_text(gs, lx + 0.06, top + 0.22, lw_ - 0.12, 0.36, [{"text": lab, "size": 11, "weight": "semibold", "color": c["secondary_ink"] if i == 1 else c["hero_bg"], "align": "center", "line": 1.0}], anchor="middle", fit=True, min_scale=0.72)
        # title + caption at the bottom of the panel
        pad = 0.3
        title = str(panel.get("title") or "")
        caption = str(panel.get("caption") or panel.get("text") or "")
        bh = 0.46 + (0.32 if caption else 0.0)
        d.add_text(gs, x + pad, top + ph - pad - bh, w - 2 * pad, 0.46, [{"text": title, "size": 21 if w > 4.6 else 18, "weight": "semibold", "color": c["hero_ink"], "align": "start", "line": 1.15}], anchor="bottom", fit=True, min_scale=0.62, name="BeforeAfterTitle")
        if caption:
            d.add_text(gs, x + pad, top + ph - pad - 0.32, w - 2 * pad, 0.32, [{"text": caption, "size": 11.8, "weight": "regular", "color": c["hero_muted"], "align": "start", "line": 1.3}], fit=True, min_scale=0.7)
        d.a(grp, "float", 85, 470)
    # center arrow badge
    dsz = 0.82
    bx, by = W / 2 - dsz / 2, top + ph / 2 - dsz / 2
    d.add_shape(slide.shapes, "circle", bx, by, dsz, dsz, fill=c["secondary"], line=c["bg"], line_w=3.5, shadow=_shadow(d, 28), name="ba-arrow-bg")
    d.icon(slide.shapes, "arrow-left" if d.rtl else "arrow-right", bx + dsz * 0.24, by + dsz * 0.24, dsz * 0.52, c["secondary_ink"])
    if verdict:
        vy = CONTENT_BOTTOM - 0.66
        grp = d.group(slide.shapes)
        gs = grp.shapes
        if isinstance(verdict, dict):
            vtxt = str(verdict.get("text") or verdict.get("title") or "")
            vicon = verdict.get("icon", "target")
        else:
            vtxt = str(verdict)
            vicon = "target"
        d.add_shape(gs, "round", d.x_start(CW), vy, CW, 0.64, fill=c["surface"], radius=0.18, line=c["line"], line_w=0.75, shadow=_shadow(d, 14))
        ico_x = d.x_start(CW) + 0.24 if not d.rtl else d.x_start(CW) + CW - 0.24 - 0.26
        d.icon(gs, vicon, ico_x, vy + 0.19, 0.26, c["secondary"])
        tx_ = d.x_start(CW) + 0.66 if not d.rtl else d.x_start(CW) + 0.24
        tw_ = CW - 0.9
        d.add_text(gs, tx_, vy, tw_, 0.64, [{"text": vtxt, "size": 12.8, "weight": "semibold", "color": c["ink"], "align": "start", "line": 1.2}], anchor="middle", fit=True, min_scale=0.76)
        d.a(grp, "float", 95, 400)


# --------------------------------------------------------------------------- kpi
def lay_kpi(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    note = s.get("note")
    if note:
        bottom -= 0.42
    items = s.get("items") or []
    n = len(items)
    if not n:
        return
    cols = n if n <= 4 else 4
    rows = math.ceil(n / cols)
    gap = float(s.get("gap", 0.22))
    avail_h = bottom - top
    if rows == 1:
        th = min(4.15, avail_h)
        y0 = top + (avail_h - th) / 2
        boxes = []
        pos = d.slots([(CW - gap * (cols - 1)) / cols] * cols, gap)
        for i, it in enumerate(items):
            x, w = pos[i]
            if not isinstance(it, dict):
                it = {"value": str(it)}
            boxes.append((it, x, y0, w, th))
    else:
        th = (avail_h - gap * (rows - 1)) / rows
        boxes = _grid(d, items, top, bottom, cols, rows, gap)
    for i, (it, x, y, w, h) in enumerate(boxes):
        hl = bool(it.get("highlight", i == 0))
        compact = h < 2.75
        grp = d.group(slide.shapes)
        gs = grp.shapes
        bg = c["primary"] if hl else c["surface"]
        ink = c["primary_ink"] if hl else c["ink"]
        mut = c["primary_ink"] if hl else c["muted"]
        acc = c["secondary"] if hl else c["primary"]
        d.add_shape(gs, "round", x, y, w, h, fill=bg, radius=0.22, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
        pad = 0.22 if compact else 0.28
        iw = w - 2 * pad
        # row 1: label + icon
        d.add_text(gs, x + pad, y + pad, iw - 0.42, 0.3, [{"text": str(it.get("label") or it.get("title") or ""), "size": 11.2 if compact else 12, "weight": "semibold", "color": mut, "alpha": 95, "align": "start", "line": 1.1}], fit=True, min_scale=0.68, name="KpiLabel")
        if it.get("icon"):
            chip = 0.34
            ix = x + w - pad - chip if not d.rtl else x + pad
            d.add_shape(gs, "round", ix, y + pad - 0.02, chip, chip, fill=c["hero_ink"] if hl else c["primary_tint"], alpha=16 if hl else 100, radius=0.1)
            d.icon(gs, str(it["icon"]), ix + chip * 0.24, y + pad - 0.02 + chip * 0.24, chip * 0.52, c["primary_ink"] if hl else c["primary"])
        # row 2: value + delta chip
        vy = y + pad + (0.32 if compact else 0.38)
        delta = it.get("delta")
        chip_w = 0.0
        if delta not in (None, ""):
            dtype = str(it.get("delta_dir") or it.get("trend") or "").lower()
            dstr = str(delta)
            neg = dtype in ("down", "negative", "decrease") or dstr.strip().startswith(("-", "−"))
            flat = dtype in ("flat", "neutral", "same")
            icon = "minus" if flat else ("arrow-down" if neg else "arrow-up-right")
            chip_bg = (c["bg_alt"] if not d.dark else c["surface"]) if flat else (c["accent"] if neg else c["secondary"])
            chip_ink = (c["ink"] if flat else (c["hero_ink"] if neg else c["secondary_ink"]))
            chip_w = min(iw * 0.46, max(0.82, 0.34 + text_width(dstr, 10.2, "semibold") * 1.05))
            chip_h = 0.3
            chx = x + w - pad - chip_w if not d.rtl else x + pad
            chy = vy + (0.18 if compact else 0.22)
            d.add_shape(gs, "pill", chx, chy, chip_w, chip_h, fill=chip_bg, name="kpi-delta-bg")
            ix = chx + 0.12 if not d.rtl else chx + chip_w - 0.12 - 0.16
            d.icon(gs, icon, ix, chy + 0.07, 0.16, chip_ink)
            tx_ = chx + 0.32 if not d.rtl else chx + 0.08
            d.add_text(gs, tx_, chy, chip_w - 0.38, chip_h, [{"text": dstr, "size": 10.2, "weight": "semibold", "color": chip_ink, "align": "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.62, name="KpiDelta")
        val = str(it.get("value", ""))
        unit = str(it.get("unit") or "")
        vsize = 32 if compact else (36 if cols >= 4 else 40)
        runs = [{"text": val, "size": vsize, "weight": "bold", "color": ink, "line": 1.0}]
        if unit:
            runs.append({"text": (" " if unit not in ("٪", "%", "×", "+") else "") + unit, "size": vsize * 0.46, "weight": "bold", "color": acc, "line": 1.0})
        vw_ = iw - (chip_w + 0.1 if chip_w else 0.0)
        vh = 0.56 if compact else 0.68
        # Value sits at the reading-start side; in RTL that is the free space to the
        # right of the delta chip, not the left edge of the tile.
        vx_ = x + pad if not d.rtl else x + pad + (chip_w + 0.1 if chip_w else 0.0)
        d.add_text(gs, vx_, vy, max(0.7, vw_), vh, [{"runs": runs, "size": vsize, "weight": "bold", "color": ink, "align": "start", "line": 1.05}], anchor="middle", fit=True, min_scale=0.5, name="KpiValue")
        cy_ = vy + vh + (0.06 if compact else 0.1)
        has_prog = _frac(it.get("progress")) is not None
        prog = _frac(it.get("progress"), 0.0)
        prog_h = (0.32 if has_prog else 0.0)
        prog_y = y + h - pad - (0.055 if has_prog else 0.0) - (0.0)
        bar_h = 0.1
        # sparkline takes the space in the middle; note sits above progress
        bottom_block = y + h - pad - (prog_h + 0.06 if has_prog else 0.0)
        spark = it.get("sparkline")
        if spark and len(spark) >= 2:
            sh = 0.4 if compact else 0.58
            sy = cy_ + max(0.0, (bottom_block - cy_ - sh) * (0.15 if it.get("note") else 0.5))
            d.add_sparkline(gs, x + pad, sy, iw, sh, spark, c["secondary"] if hl else c["primary"], line_w=2.2, end_dot=True, name="KpiSpark")
            cy_ = sy + sh + 0.04
        txt = str(it.get("note") or it.get("text") or "")
        if txt and bottom_block - cy_ > 0.25:
            d.add_text(gs, x + pad, cy_, iw, max(0.22, bottom_block - cy_), [{"text": txt, "size": 10.5 if compact else 11.2, "weight": "regular", "color": mut, "alpha": 88, "align": "start", "line": 1.35}], fit=True, min_scale=0.62, name="KpiNote")
        if has_prog:
            track_col = c["hero_ink"] if hl else c["ink"]
            d.add_shape(gs, "round", x + pad, prog_y, iw, bar_h, fill=track_col, alpha=16, radius=0.05, name="kpi-track")
            fw = max(0.06, iw * prog)
            fx = (x + pad + iw - fw) if d.rtl else (x + pad)
            d.add_shape(gs, "round", fx, prog_y, fw, bar_h, fill=c["secondary"] if hl else c["primary"], radius=0.05, name="kpi-progress")
            if it.get("progress_label"):
                d.add_text(gs, x + pad, prog_y - 0.27, iw, 0.24, [{"text": str(it["progress_label"]), "size": 9.5, "weight": "medium", "color": mut, "align": "end" if not d.rtl else "start", "line": 1.0}], fit=True, min_scale=0.75)
        d.a(grp, "float", 80, 430)
    if note:
        nb = d.add_text(slide.shapes, d.x_start(CW), CONTENT_BOTTOM - 0.34, CW, 0.3, [{"text": str(note), "size": 10.8, "weight": "regular", "color": c["muted"], "align": "start", "line": 1.2}], fit=True, min_scale=0.8)
        d.a(nb, "fade", 85, 300)


# --------------------------------------------------------------------------- cta
def lay_cta(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    action = s.get("action") or s.get("cta")
    if isinstance(action, str):
        action = {"label": action}
    items = s.get("items") or s.get("steps") or []
    n = len(items)
    bar_h = 0.82
    cards_bottom = bottom - (bar_h + 0.24 if action else 0.0)
    if n:
        if n <= 4:
            gap = 0.24
            cw_ = (CW - gap * (n - 1)) / n
            pos = d.slots([cw_] * n, gap)
            boxes = []
            for i, it in enumerate(items):
                if not isinstance(it, dict):
                    it = {"title": str(it)}
                boxes.append((it, pos[i][0], top, cw_, cards_bottom - top))
        else:
            cols = 3 if n in (5, 6) else 4
            rows = math.ceil(n / cols)
            boxes = _grid(d, items, top, cards_bottom, cols, rows, 0.22)
        for i, (it, x, y, w, h) in enumerate(boxes):
            hl = bool(it.get("highlight"))
            grp = d.group(slide.shapes)
            gs = grp.shapes
            d.add_shape(gs, "round", x, y, w, h, fill=c["primary"] if hl else c["surface"], radius=0.22,
                        line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
            ink = c["primary_ink"] if hl else c["ink"]
            mut = c["primary_ink"] if hl else c["muted"]
            acc = c["secondary"] if hl else c["primary"]
            pad = 0.28 if w >= 2.7 else 0.24
            iw = w - 2 * pad
            # number chip + optional icon
            chip = 0.5
            bx = x + pad if not d.rtl else x + w - pad - chip
            d.add_shape(gs, "round", bx, y + pad, chip, chip, fill=c["secondary"] if hl else c["primary_tint"], radius=0.14)
            d.add_text(gs, bx, y + pad, chip, chip, [{"text": loc_num(pad2(i + 1, d.fa_digits), d.fa_digits), "size": 12, "weight": "bold", "color": c["secondary_ink"] if hl else c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
            if it.get("icon"):
                ix = x + w - pad - 0.3 if not d.rtl else x + pad
                d.icon(gs, str(it["icon"]), ix, y + pad + 0.1, 0.28, acc)
            cy_ = y + pad + chip + 0.24
            title = str(it.get("title") or it.get("label") or "")
            tb_h = min(0.82, max(0.4, estimate_lines(title, 18, iw, "semibold") * 18 * 1.22 / 72))
            d.add_text(gs, x + pad, cy_, iw, tb_h, [{"text": title, "size": 18 if w >= 2.9 else 16.5, "weight": "semibold", "color": ink, "align": "start", "line": 1.2}], fit=True, min_scale=0.66, name="CtaTitle")
            cy_ += tb_h + 0.08
            txt = str(it.get("text") or it.get("desc") or "")
            foot = []
            if it.get("owner"):
                foot.append(str(it["owner"]))
            if it.get("due"):
                foot.append(str(it["due"]))
            foot_h = 0.44 if foot else 0.0
            if txt and y + h - pad - foot_h - cy_ > 0.3:
                d.add_text(gs, x + pad, cy_, iw, max(0.28, y + h - pad - foot_h - cy_), [{"text": txt, "size": 12 if w >= 2.9 else 11.4, "weight": "regular", "color": mut, "alpha": 90, "align": "start", "line": 1.5}], fit=True, min_scale=0.66, name="CtaBody")
            if foot:
                fy = y + h - pad - 0.28
                d.add_shape(gs, "rect", x + pad, fy - 0.1, iw, 0.01, fill=(c["hero_ink"] if hl else c["line"]), alpha=28 if hl else 100)
                fx = x + pad if not d.rtl else x + w - pad - 0.2
                d.icon(gs, "user" if it.get("owner") else "calendar", fx, fy + 0.02, 0.18, acc)
                ftxt = "  ·  ".join(foot)
                ftx = x + pad + 0.26 if not d.rtl else x + pad
                d.add_text(gs, ftx, fy, iw - 0.26, 0.26, [{"text": ftxt, "size": 10.3, "weight": "semibold", "color": acc if not hl else c["secondary"], "align": "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.68)
            d.a(grp, "float", 85, 440)
    if action:
        ay = CONTENT_BOTTOM - bar_h
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", d.x_start(CW), ay, CW, bar_h, fill=c["primary"], radius=0.22, shadow=_shadow(d))
        label = str(action.get("label") or action.get("button") or "")
        note = str(action.get("note") or action.get("text") or action.get("contact") or "")
        pad = 0.24
        if label:
            chip_w = min(CW * 0.4, max(1.6, text_width(label, 12.5, "semibold") + 0.86))
            chip_h = 0.46
            chx = d.x_start(CW) + pad if not d.rtl else d.x_start(CW) + CW - pad - chip_w
            chy = ay + (bar_h - chip_h) / 2
            d.add_shape(gs, "pill", chx, chy, chip_w, chip_h, fill=c["secondary"], name="cta-button-bg")
            tw_btn = chip_w - 0.58
            d.add_text(gs, chx + 0.24 if not d.rtl else chx + 0.34, chy, tw_btn, chip_h, [{"text": label, "size": 12.5, "weight": "semibold", "color": c["secondary_ink"], "align": "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.68)
            ix = chx + chip_w - 0.38 if not d.rtl else chx + 0.14
            d.icon(gs, "arrow-left" if d.rtl else "arrow-right", ix, chy + 0.13, 0.2, c["secondary_ink"])
            if note:
                nx = chx + chip_w + 0.26 if not d.rtl else d.x_start(CW) + pad
                nw = CW - pad * 2 - chip_w - 0.26
                d.add_text(gs, nx, ay, max(0.5, nw), bar_h, [{"text": note, "size": 12.5, "weight": "medium", "color": c["primary_ink"], "alpha": 92, "align": "start", "line": 1.35}], anchor="middle", fit=True, min_scale=0.7)
        elif note:
            d.add_text(gs, d.x_start(CW) + pad, ay, CW - 2 * pad, bar_h, [{"text": note, "size": 13, "weight": "medium", "color": c["primary_ink"], "align": "center", "line": 1.3}], anchor="middle", fit=True, min_scale=0.72)
        d.a(grp, "float", 100, 420)


PATTERN_LAYOUTS = {
    "quote": lay_quote,
    "bento": lay_bento,
    "matrix": lay_matrix,
    "funnel": lay_funnel,
    "pyramid": lay_pyramid,
    "roadmap": lay_roadmap,
    "waterfall": lay_waterfall,
    "cycle": lay_cycle,
    "gallery": lay_gallery,
    "beforeafter": lay_beforeafter,
    "kpi": lay_kpi,
    "cta": lay_cta,
}


