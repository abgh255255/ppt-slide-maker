#!/usr/bin/env python3
"""Slide layouts for slide-maker. Every function receives a Deck, a slide and a
slide spec dict, draws editable shapes/text/charts, and registers motion targets
through ``d.a(shape, effect, gap_ms, duration_ms)``.
"""
from __future__ import annotations

import math
from typing import Any

import art
from deckkit import (CONTENT_BOTTOM, CW, H, ML, W, estimate_lines, has_fa, has_latin, hx, loc_num,
                     pad2, rgb, text_width)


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


def _shadow(d, alpha: int = 22) -> dict | None:
    if getattr(d, "flat", False):
        return None
    return {"color": "#000000" if d.dark else hx(d.c["hero_bg"]), "alpha": alpha if d.dark else 9, "blur": 26, "dist": 8}


def _fit_slots(d, widths, gap, x=None, total=None):
    total = CW if total is None else total
    avail = total - gap * (len(widths) - 1)
    s = sum(widths)
    if s > avail and s > 0:
        widths = [w * avail / s for w in widths]
    if x is None:
        x = d.x_start(total)
    return d.slots(widths, gap, x=x, total=total)


def _bc(base: str, weight: str, ink: str = "ink", en: str | None = None):
    """Readable body color on dark/light surfaces."""
    return base[ink]


def _flat_art_panel(d, slide, s, w: float = 4.4, y: float = 0.86, h: float = 5.82,
                    name: str = "art-panel") -> float | None:
    """Flat editorial print block: generated art in a crisp frame on the far side + accent rule."""
    spec = _visual_spec(s) or {}
    if spec.get("path") or spec.get("query"):
        return None
    x = d.x_end(w)
    vis = d.resolve_visual(_visual_spec(s), w, h)
    d.add_picture(slide.shapes, vis.path, x, y, w, h, name=name, radius=d.flat_radius, alt="")
    edge = x + w - 0.07 if d.rtl else x
    d.add_shape(slide.shapes, "rect", edge, y, 0.07, h, fill=d.c["secondary"], name=name + "-rule")
    return x


def _flat_cover_bg(d, slide, s, hero: bool = True, panel_w: float = 4.4):
    """Solid-background editorial cover/closing base for flat themes.

    Returns the panel x when generated art is shown in a print block (reduces the text
    column width), else None. Photos keep a full-bleed layout with a uniform flat veil.
    """
    c = d.c
    spec = _visual_spec(s) or {}
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(c["hero_bg"])
    if spec.get("path") or spec.get("query"):
        d.background(slide, spec, flip=s.get("flip"))
        veils = [(0, 0, W, H, 58), (0, H - 2.6, W, 2.6, 72)] if hero else [(0, 0, W, H, 62)]
        for i, (x, y, w, h, a) in enumerate(veils):
            d.add_shape(slide.shapes, "rect", x, y, w, h, fill=c["hero_bg"], alpha=a, name=f"veil-{i}")
        return None
    return _flat_art_panel(d, slide, s, panel_w, 0.86, 5.82, name="cover-art")


# --------------------------------------------------------------------------- cover
def lay_cover(d, slide, s, idx, total, hero):
    c = d.c
    panel_x = None
    if d.flat:
        panel_x = _flat_cover_bg(d, slide, s, hero=True, panel_w=float(s.get("art_width", 4.4)))
    else:
        d.background(slide, _visual_spec(s) or None, flip=s.get("flip"))
        if d.rtl:
            d.scrim(slide, 0, 0, W, H, c["hero_bg"], 180, [(0, c["hero_bg"], 95), (42, c["hero_bg"], 85), (72, c["hero_bg"], 38), (100, c["hero_bg"], 9)], name="scrim-h")
        else:
            d.scrim(slide, 0, 0, W, H, c["hero_bg"], 0, [(0, c["hero_bg"], 95), (42, c["hero_bg"], 85), (72, c["hero_bg"], 38), (100, c["hero_bg"], 9)], name="scrim-h")
        d.scrim(slide, 0, H - 2.7, W, 2.7, c["hero_bg"], 90, [(0, c["hero_bg"], 0), (100, c["hero_bg"], 88)], name="scrim-b")
    avail_w = CW - (float(s.get("art_width", 4.4)) + 0.55 if panel_x is not None else 0.0)
    d.chrome(slide, s, idx, total, hero=True)

    # eyebrow pill
    y = 1.42
    eyebrow = s.get("eyebrow")
    if eyebrow:
        tw = text_width(str(eyebrow), 11.5, "semibold")
        ew = tw + 0.62
        ex = d.x_start(ew)
        d.add_shape(slide.shapes, "pill", ex, y, ew, 0.42, fill=c["secondary"], name="eyebrow-chip")
        et = d.add_text(slide.shapes, ex + 0.1, y, ew - 0.2, 0.42, [{"text": str(eyebrow), "size": 11.5, "weight": "semibold",
                       "color": c["secondary_ink"], "align": "center", "line": 1.0}], anchor="middle", fit=False, name="eyebrow")
        d.a(et, "fade", 0, 320)
        y += 0.62

    title = s.get("title", "")
    tlen = len(title) if isinstance(title, str) else sum(len(str(r.get("text", "")) if isinstance(r, dict) else str(r)) for r in title)
    tsize = float(s.get("title_size") or (62 if tlen <= 42 else 54 if tlen <= 80 else 46))
    tw_box = min(float(s.get("title_width", 8.7)), avail_w)
    tparas = ([{"runs": title, "size": tsize, "weight": "extrabold", "color": c["hero_ink"], "line": 1.1, "face": "display"}] if isinstance(title, list)
              else [{"text": str(title), "size": tsize, "weight": "extrabold", "color": c["hero_ink"], "line": 1.1, "face": "display"}])
    tlines = str(title).count("\n") + 1 if isinstance(title, str) else 1
    if isinstance(title, str):
        tlines = max(tlines, estimate_lines(str(title), tsize, max(1.0, tw_box), "extrabold"))
    th = max(1.15, min(3.0, tsize * 1.32 / 72 * tlines + 0.06))
    tb = d.add_text(slide.shapes, d.x_start(tw_box), y, tw_box, th, tparas, fit=True, anchor="top", min_scale=0.5, name="Title")
    d.a(tb, "float", 60, 520)
    y += th + 0.1

    subtitle = s.get("subtitle")
    if subtitle:
        sb = d.add_text(slide.shapes, d.x_start(min(7.6, avail_w)), y, min(7.6, avail_w), 0.85,
                        [{"text": str(subtitle), "size": 17, "weight": "regular", "color": c["hero_muted"], "line": 1.5, "alpha": 96}],
                        fit=True, min_scale=0.7, name="Subtitle")
        d.a(sb, "fade", 70, 380)

    # meta row pinned to bottom
    meta = s.get("meta") or []
    if meta:
        gap = 0.5
        items = []
        for m in meta:
            if isinstance(m, dict):
                label, value = str(m.get("label", "")), str(m.get("value", ""))
            else:
                label, value = "", str(m)
            wv = max(1.0, max(text_width(value, 14, "semibold"), text_width(label, 9.5, "medium")) * 1.12 + 0.24)
            items.append((label, value, wv))
        widths = [it[2] for it in items]
        total_w = min(avail_w, sum(widths) + gap * (len(items) - 1))
        pos = _fit_slots(d, widths, gap, total=total_w)
        my = 6.05
        first = True
        for i, ((label, value, _), (x, w)) in enumerate(zip(items, pos)):
            grp = d.group(slide.shapes)
            gs = grp.shapes
            vt = d.add_text(gs, x, my, w, 0.36, [{"text": value, "size": 14, "weight": "semibold", "color": c["hero_ink"], "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
            d.a(vt, "fade", 50, 300)
            if label:
                lt = d.add_text(gs, x, my + 0.36, w, 0.28, [{"text": label, "size": 9.5, "weight": "medium", "color": c["hero_muted"], "align": "start", "line": 1.0, "alpha": 88}], fit=False)
                d.a(lt, "fade", 0, 280)
            # separator towards reading direction
            if i < len(items) - 1:
                sx = x - gap / 2 if not d.rtl else x + w + gap / 2
                d.add_shape(gs, "rect", sx - 0.006, my + 0.04, 0.012, 0.56, fill=c["hero_ink"], alpha=26)
            first = False


# --------------------------------------------------------------------------- agenda
def lay_agenda(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.18)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    fa = d.fa_digits
    no_vis = bool(s.get("no_image"))
    use_vis = (not no_vis) and (bool(s.get("image")) or bool(s.get("art")) or s.get("visual", True))
    list_w = CW
    if use_vis:
        vw = float(s.get("visual_width", 4.25))
        vx = d.x_end(vw)
        vy = top
        vh = bottom - top
        vis_spec = _visual_spec(s) or {"art": d.theme.get("art", "mesh"), "seed": s.get("seed", 4)}
        vis = d.resolve_visual(vis_spec, vw, vh, alt=s.get("image_alt"))
        d.add_picture(slide.shapes, vis.path, vx, vy, vw, vh, radius=0.24, flip_h=(d.rtl and vis.is_art and not s.get("image")), shadow=_shadow(d), alt=vis.alt)
        d.scrim(slide, vx, vy + vh - 1.6, vw, 1.6, c["hero_bg"], 90, [(0, c["hero_bg"], 0), (100, c["hero_bg"], 78)], name="visual-scrim")
        cap = str(s.get("visual_caption") or s.get("eyebrow") or d.brand.get("name") or "")
        if cap:
            cw2 = min(vw - 0.5, text_width(cap, 11, "semibold") + 0.55)
            px = vx + 0.28 if not d.rtl else vx + vw - 0.28 - cw2
            d.add_shape(slide.shapes, "pill", px, vy + vh - 0.72, cw2, 0.4, fill=c["hero_ink"], alpha=92)
            d.add_text(slide.shapes, px + 0.1, vy + vh - 0.72, cw2 - 0.2, 0.4, [{"text": cap, "size": 11, "weight": "semibold", "color": c["hero_bg"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
        list_w = CW - vw - 0.55
        lx = d.x_start(list_w)
        cols = 1
    else:
        cols = 2 if n > 4 else 1
        gap = 0.55
        col_w = (CW - gap * (cols - 1)) / cols
        lx = None

    if cols == 1:
        rowh = (bottom - top) / n
        compact = rowh < 0.9
        for i, it in enumerate(items):
            grp = d.group(slide.shapes)
            gs = grp.shapes
            x = lx if lx is not None else d.x_start(list_w)
            y = top + i * rowh
            num_s = 16 if compact else (26 if rowh > 0.8 else 20)
            d.add_text(gs, x, y, 0.7 if compact else 0.85, rowh, [{"text": pad2(i + 1, fa), "size": num_s, "weight": "bold", "color": c["primary"], "align": "start", "line": 1.0}], anchor="middle", fit=False)
            tx = x + (0.62 if compact else 0.9)
            tw = list_w - (0.62 if compact else 0.9)
            title = it.get("title", "")
            has_desc = bool(it.get("desc"))
            if has_desc and compact:
                d.add_text(gs, tx, y + 0.06, tw, 0.34, [{"text": str(title), "size": 15.5, "weight": "semibold", "color": c["ink"], "line": 1.1}], fit=True, min_scale=0.8)
                d.add_text(gs, tx, y + 0.39, tw, max(0.2, rowh - 0.45), [{"text": str(it["desc"]), "size": 10.8, "weight": "regular", "color": c["muted"], "line": 1.25}], fit=True, min_scale=0.8)
            elif has_desc:
                d.add_text(gs, tx, y + 0.13, tw, 0.44, [{"text": str(title), "size": 18.5, "weight": "semibold", "color": c["ink"], "line": 1.15}], fit=True, min_scale=0.75)
                d.add_text(gs, tx, y + 0.56, tw, rowh - 0.66, [{"text": str(it["desc"]), "size": 12.2, "weight": "regular", "color": c["muted"], "line": 1.4}], fit=True, min_scale=0.75)
            else:
                d.add_text(gs, tx, y, tw, rowh, [{"text": str(title), "size": 19 if compact else 20, "weight": "semibold", "color": c["ink"], "line": 1.2}], anchor="middle", fit=True, min_scale=0.7)
            if i < n - 1:
                d.add_shape(gs, "rect", x, y + rowh - 0.01, list_w, 0.012, fill=c["line"])
            d.a(grp, "float", 70, 380)
    else:
        gap = 0.6
        col_w = (CW - gap) / 2
        per = math.ceil(n / 2)
        rowh = (bottom - top) / per
        col_pos = d.slots([col_w, col_w], gap)
        for i, it in enumerate(items):
            grp = d.group(slide.shapes)
            gs = grp.shapes
            ci, ri = divmod(i, per)
            x, w = col_pos[ci]
            y = top + ri * rowh
            d.add_text(gs, x, y + 0.06, w, 0.5, [{"text": pad2(i + 1, fa), "size": 20, "weight": "bold", "color": c["primary"], "align": "start", "line": 1.0}], fit=False)
            d.add_text(gs, x, y + 0.56, w, 0.42, [{"text": str(it.get("title", "")), "size": 17.5, "weight": "semibold", "color": c["ink"], "line": 1.15}], fit=True, min_scale=0.75)
            if it.get("desc"):
                d.add_text(gs, x, y + 0.98, w, rowh - 1.05, [{"text": str(it["desc"]), "size": 11.8, "weight": "regular", "color": c["muted"], "line": 1.4}], fit=True, min_scale=0.75)
            if ri < per - 1:
                d.add_shape(gs, "rect", x, y + rowh - 0.06, w, 0.012, fill=c["line"])
            d.a(grp, "float", 70, 380)


# --------------------------------------------------------------------------- section
def lay_section(d, slide, s, idx, total, hero):
    c = d.c
    d.background(slide, _visual_spec(s) or None, flip=s.get("flip"))
    if d.rtl:
        d.scrim(slide, 0, 0, W, H, c["hero_bg"], 180, [(0, c["hero_bg"], 86), (52, c["hero_bg"], 58), (100, c["hero_bg"], 6)], name="scrim-h")
    else:
        d.scrim(slide, 0, 0, W, H, c["hero_bg"], 0, [(0, c["hero_bg"], 86), (52, c["hero_bg"], 58), (100, c["hero_bg"], 6)], name="scrim-h")
    d.scrim(slide, 0, H - 2.2, W, 2.2, c["hero_bg"], 90, [(0, c["hero_bg"], 0), (100, c["hero_bg"], 80)], name="scrim-b")
    d.chrome(slide, s, idx, total, hero=True)

    num = str(s.get("number") or pad2(idx, d.fa_digits))
    nsize = 220 if len(num) <= 2 else 150
    nb = d.add_text(slide.shapes, d.x_end(6.2), 2.55, 6.2, 3.6, [{"text": num, "size": nsize, "weight": "black", "color": c["secondary"], "alpha": 24, "align": "end", "line": 0.92}],
                    anchor="bottom", fit=True, min_scale=0.4, name="SectionNumber")
    d.a(nb, "fade", 0, 800)

    x = d.x_start(7.6)
    bar = d.add_shape(slide.shapes, "rect", x, 2.28, 0.55, 0.07, fill=c["secondary"], name="accent-bar")
    d.a(bar, "wipe_right" if not d.rtl else "wipe_left", 40, 320)
    kicker = s.get("kicker") or s.get("eyebrow")
    y = 2.52
    if kicker:
        kt = d.add_text(slide.shapes, x, y, 7.0, 0.36, [{"text": str(kicker), "size": 12, "weight": "semibold", "color": c["secondary"], "align": "start", "line": 1.0}], fit=False)
        d.a(kt, "fade", 60, 300)
        y += 0.44
    title = s.get("title", "")
    tb = d.add_text(slide.shapes, x, y, 7.7, 1.85, [{"text": str(title), "size": 48, "weight": "extrabold", "color": c["hero_ink"], "line": 1.14, "face": "display"}], fit=True, min_scale=0.55, name="Title")
    d.a(tb, "float", 70, 520)
    desc = s.get("desc") or s.get("lede")
    if desc:
        db = d.add_text(slide.shapes, x, y + 1.95, 6.5, 1.0, [{"text": str(desc), "size": 16, "weight": "regular", "color": c["hero_muted"], "line": 1.55, "alpha": 95}], fit=True, min_scale=0.7)
        d.a(db, "fade", 70, 380)


# --------------------------------------------------------------------------- statement
def lay_statement(d, slide, s, idx, total, hero):
    c = d.c
    d.chrome(slide, s, idx, total, hero=False)
    top = 0.98
    bottom = CONTENT_BOTTOM
    vspec = _visual_spec(s)
    if vspec:
        vw = float(s.get("visual_width", 4.15))
        vx = d.x_end(vw)
        vy, vh = 0.78, bottom - 0.78 + 0.05
        vis = d.resolve_visual(vspec, vw, vh, alt=s.get("image_alt"))
        d.add_picture(slide.shapes, vis.path, vx, vy, vw, vh, radius=0.24, flip_h=(d.rtl and vis.is_art and not s.get("image")), shadow=_shadow(d), alt=vis.alt)
        tw = CW - vw - 0.7
        tx = d.x_start(tw)
    else:
        tw = min(CW, 10.9)
        tx = d.x_start(tw)
        vx = None

    qm = d.add_text(slide.shapes, d.x_start(1.7), top - 0.25, 1.7, 1.6, [{"text": "”", "size": 170, "weight": "black", "color": c["primary"], "alpha": 22, "line": 0.9, "align": "start"}], fit=False, name="QuoteMark")
    d.a(qm, "fade", 0, 500)

    y = top + 0.5
    if s.get("eyebrow"):
        ebw = min(tw, 3.4)
        eb = d.add_text(slide.shapes, d.x_end(ebw), top + 0.06, ebw, 0.34, [{"text": str(s["eyebrow"]), "size": 10.5, "weight": "semibold", "color": c["primary"], "align": "start", "line": 1.0}], fit=False)
        d.a(eb, "fade", 40, 280)

    author = s.get("author")
    role = s.get("role")
    author_y = bottom - (0.75 if (author and role) else 0.5)
    text = s.get("text", "")
    if isinstance(text, list):
        paras = [{"runs": text, "size": s.get("size", 40), "weight": "extrabold", "color": c["ink"], "line": 1.34, "face": "display"}]
    else:
        tlen = len(str(text))
        base = float(s.get("size") or (42 if tlen <= 110 else 34 if tlen <= 190 else 27))
        paras = [{"text": str(text), "size": base, "weight": "extrabold", "color": c["ink"], "line": 1.34, "face": "display"}]
    tb = d.add_text(slide.shapes, tx, y, tw, max(0.8, author_y - y - 0.22), paras, fit=True, anchor="top", min_scale=0.5, name="Statement")
    d.a(tb, "float", 60, 560)

    if author:
        bar = d.add_shape(slide.shapes, "rect", tx, author_y, 0.5, 0.06, fill=c["primary"])
        an = d.add_text(slide.shapes, tx, author_y + 0.14, tw, 0.36, [{"text": str(author), "size": 15, "weight": "semibold", "color": c["ink"], "align": "start", "line": 1.0}], fit=False)
        d.a(bar, "fade", 80, 260)
        d.a(an, "float", 0, 360)
        if role:
            rn = d.add_text(slide.shapes, tx, author_y + 0.48, tw, 0.3, [{"text": str(role), "size": 11.5, "weight": "regular", "color": c["muted"], "align": "start", "line": 1.0}], fit=False)
            d.a(rn, "fade", 0, 300)


# --------------------------------------------------------------------------- cards
def lay_cards(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    cols = int(s.get("columns") or (n if n <= 4 else (3 if n == 6 else 4)))
    cols = max(1, min(cols, 4, n))
    rows = math.ceil(n / cols)
    gap = float(s.get("gap", 0.26 if cols >= 3 else 0.3))
    cw = (CW - gap * (cols - 1)) / cols
    ch = (bottom - top - gap * (rows - 1)) / rows
    pos = d.slots([cw] * cols, gap)
    compact = ch < 3.1
    for i, it in enumerate(items):
        x, w = pos[i % cols]
        y = top + (i // cols) * (ch + gap)
        hl = bool(it.get("highlight"))
        # Design rule: highlight = tinted surface + colour bar + accent chip.
        # Solid fill is opt-in (item.solid / slide.solid_highlight) for ONE key element.
        solid = bool(it.get("solid") or (hl and s.get("solid_highlight")))
        hp = d.hl(solid, it.get("tone")) if hl else None
        grp = d.group(slide.shapes)
        gs = grp.shapes
        bg = hp["bg"] if hl else c["surface"]
        ink = hp["ink"] if hl else c["ink"]
        mut = hp["muted"] if hl else c["muted"]
        accent = hp["accent"] if hl else c["primary"]
        d.add_shape(gs, "round", x, y, w, ch, fill=bg, radius=0.05 if d.flat else 0.2,
                    line=None if solid else c["line"], line_w=0.75, shadow=_shadow(d))
        if hl and not solid:
            bx = x + w - 0.08 if d.rtl else x
            d.add_shape(gs, "rect", bx, y, 0.08, ch, fill=hp["bar"], name="card-bar")
        pad = 0.3 if w >= 2.9 else 0.26
        inner_w = w - 2 * pad
        cy = y + pad
        icon = it.get("icon")
        tag = it.get("tag") or it.get("num")
        if icon:
            chip = 0.64 if not compact else 0.56
            ix = x + pad if not d.rtl else x + w - pad - chip
            chip_bg = hp["chip_bg"] if hl else c.get("primary_tint", c["primary"])
            chip_ink = hp["chip_ink"] if hl else c["primary"]
            d.add_shape(gs, "round", ix, cy, chip, chip, fill=chip_bg, radius=0.16 if not d.flat else 0.03)
            d.icon(gs, str(icon), ix + chip * 0.26, cy + chip * 0.26, chip * 0.48, chip_ink)
            cy += chip + 0.28
        elif tag:
            d.add_text(gs, x + pad, cy - 0.04, inner_w, 0.5, [{"text": str(tag), "size": 24, "weight": "bold", "color": accent, "face": "display", "align": "start", "line": 1.0}], fit=False)
            cy += 0.56
        else:
            bx = x + pad if not d.rtl else x + w - pad - 0.46
            d.add_shape(gs, "rect", bx, cy + 0.04, 0.46, 0.06, fill=accent)
            cy += 0.3
        title = str(it.get("title", ""))
        ts = 20 if w >= 3.3 else (18.5 if w >= 2.9 else 17.5)
        d.add_text(gs, x + pad, cy, inner_w, 0.78, [{"text": title, "size": ts, "weight": "semibold", "color": ink, "line": 1.2, "face": "display"}], fit=True, min_scale=0.78, name="CardTitle")
        cy += 0.84
        text = it.get("text") or it.get("desc")
        if text:
            body_size = 13.2 if w >= 3.1 else 12.2
            d.add_text(gs, x + pad, cy, inner_w, max(0.3, y + ch - pad - cy), [{"text": str(text), "size": body_size, "weight": "regular", "color": mut, "alpha": 92, "line": 1.5}], fit=True, min_scale=0.86, name="CardBody")
        if it.get("foot"):
            d.add_text(gs, x + pad, y + ch - pad - 0.3, inner_w, 0.3, [{"text": str(it["foot"]), "size": 10.5, "weight": "semibold", "color": accent, "align": "start", "line": 1.0}], fit=False)
        d.a(grp, "float", 80, 430)


# --------------------------------------------------------------------------- features
def lay_features(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    cols = int(s.get("columns") or (4 if n in (4, 8) else 3))
    cols = max(1, min(cols, 4, n))
    rows = math.ceil(n / cols)
    gap = 0.24
    cw = (CW - gap * (cols - 1)) / cols
    ch = (bottom - top - gap * (rows - 1)) / rows
    pos = d.slots([cw] * cols, gap)
    single = rows == 1
    for i, it in enumerate(items):
        x, w = pos[i % cols]
        y = top + (i // cols) * (ch + gap)
        hl = bool(it.get("highlight"))
        solid = bool(it.get("solid") or (hl and s.get("solid_highlight")))
        hp = d.hl(solid) if hl else None
        grp = d.group(slide.shapes)
        gs = grp.shapes
        cell_bg = hp["bg"] if hl else (c["surface"] if d.dark else c.get("bg_alt", c["surface"]))
        ink = hp["ink"] if hl else c["ink"]
        mut = hp["muted"] if hl else c["muted"]
        accent = hp["accent"] if hl else c["primary"]
        d.add_shape(gs, "round", x, y, w, ch, fill=cell_bg, radius=0.05 if d.flat else 0.18,
                    line=(None if (d.dark and not hl) or solid else c["line"]), line_w=0.75)
        if hl and not solid:
            bx = x + w - 0.07 if d.rtl else x
            d.add_shape(gs, "rect", bx, y, 0.07, ch, fill=hp["bar"], name="feature-bar")
        pad = 0.28
        icon = str(it.get("icon", "sparkles"))
        chip_bg = hp["chip_bg"] if hl else c.get("primary_tint", c["primary"])
        chip_ink = hp["chip_ink"] if hl else c["primary"]
        if single:
            isz = 0.58
            chip = 0.78
            ix = x + pad if not d.rtl else x + w - pad - chip
            d.add_shape(gs, "round", ix, y + pad, chip, chip, fill=chip_bg, radius=0.14 if not d.flat else 0.03)
            d.icon(gs, icon, ix + (chip - isz) / 2, y + pad + (chip - isz) / 2, isz, chip_ink)
            ty = y + pad + chip + 0.24
            d.add_text(gs, x + pad, ty, w - 2 * pad, 0.5, [{"text": str(it.get("title", "")), "size": 18.5, "weight": "semibold", "color": ink, "face": "display", "line": 1.18}], fit=True, min_scale=0.8)
            if it.get("text"):
                by = ty + 0.56
                d.add_text(gs, x + pad, by, w - 2 * pad, max(0.3, y + ch - pad - by), [{"text": str(it["text"]), "size": 12.8, "weight": "regular", "color": mut, "line": 1.45}], fit=True, min_scale=0.88)
        else:
            # horizontal row cell: icon chip at reading start, title beside it, body beneath
            chip = 0.56
            ix = x + pad if not d.rtl else x + w - pad - chip
            d.add_shape(gs, "round", ix, y + pad, chip, chip, fill=chip_bg, radius=0.12 if not d.flat else 0.03)
            d.icon(gs, icon, ix + chip * 0.24, y + pad + chip * 0.24, chip * 0.52, chip_ink)
            tw = w - 2 * pad - chip - 0.18
            tx = (x + pad) if d.rtl else (x + pad + chip + 0.18)
            d.add_text(gs, tx, y + pad - 0.02, tw, chip + 0.04, [{"text": str(it.get("title", "")), "size": 16.2, "weight": "semibold", "color": ink, "face": "display", "line": 1.16}], anchor="middle", fit=True, min_scale=0.72)
            if it.get("text"):
                by = y + pad + chip + 0.16
                d.add_text(gs, x + pad, by, w - 2 * pad, max(0.3, y + ch - pad - by), [{"text": str(it["text"]), "size": 11.8, "weight": "regular", "color": mut, "line": 1.45}], fit=True, min_scale=0.9)
        d.a(grp, "float", 65, 400)


# --------------------------------------------------------------------------- steps
def lay_steps(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.2)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    gap = 0.5 if n <= 4 else 0.4
    cw = (CW - gap * (n - 1)) / n
    pos = d.slots([cw] * n, gap)
    chev = "chevron-left" if d.rtl else "chevron-right"
    for i, it in enumerate(items):
        x, w = pos[i]
        y, ch = top, bottom - top
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x, y, w, ch, fill=c["surface"], radius=0.2, line=c["line"], line_w=0.75, shadow=_shadow(d))
        pad = 0.3
        circ = 0.74
        cx = x + pad if not d.rtl else x + w - pad - circ
        cy = y + 0.34
        d.add_shape(gs, "circle", cx, cy, circ, circ, fill=c["primary"] if i else c["secondary"])
        d.add_text(gs, cx, cy, circ, circ, [{"text": pad2(it.get("num", i + 1), d.fa_digits), "size": 21, "weight": "bold",
                  "color": c["primary_ink"] if i else c["secondary_ink"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
        if it.get("icon"):
            isz = 0.34
            ix = x + w - pad - isz if not d.rtl else x + pad
            d.icon(gs, str(it["icon"]), ix, cy + 0.2, isz, c["primary"])
        ty = cy + circ + 0.3
        d.add_text(gs, x + pad, ty, w - 2 * pad, 0.62, [{"text": str(it.get("title", "")), "size": 19 if n <= 4 else 17.5, "weight": "semibold", "color": c["ink"], "line": 1.22}], fit=True, min_scale=0.75)
        by = ty + 0.68
        if it.get("text") or it.get("desc"):
            d.add_text(gs, x + pad, by, w - 2 * pad, max(0.3, y + ch - pad - by), [{"text": str(it.get("text") or it.get("desc")), "size": 12.4, "weight": "regular", "color": c["muted"], "line": 1.5}], fit=True, min_scale=0.72)
        if i > 0:
            gx = (x - gap / 2 - 0.14) if d.rtl else (x + w + gap / 2 - 0.14)
            d.icon(gs, chev, gx, cy + 0.22, 0.3, c["primary"])
        d.a(grp, "float", 85, 440)


# --------------------------------------------------------------------------- timeline
def lay_timeline(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.2)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    gap = 0.3
    cw = (CW - gap * (n - 1)) / n
    pos = d.slots([cw] * n, gap)
    axis_y = (top + bottom) / 2
    card_h = min(1.7, (bottom - top) / 2 - 0.5)
    centers = [x + w / 2 for x, w in pos]
    x1, x2 = min(centers), max(centers)
    track = d.add_shape(slide.shapes, "rect", x1, axis_y - 0.012, max(0.2, x2 - x1), 0.024, fill=c["ink"], alpha=16, name="TimelineAxis")
    d.a(track, "fade", 20, 500)
    for i, it in enumerate(items):
        x, w = pos[i]
        cx = centers[i]
        above = (i % 2 == 0)
        cy_card = axis_y - 0.5 - card_h if above else axis_y + 0.5
        grp = d.group(slide.shapes)
        gs = grp.shapes
        # connector
        con_y = (axis_y - 0.5) if above else (axis_y + 0.22)
        d.add_shape(gs, "rect", cx - 0.008, con_y, 0.016, 0.28, fill=c["primary"], alpha=70)
        # node
        d.add_shape(gs, "circle", cx - 0.22, axis_y - 0.22, 0.44, 0.44, fill=c["primary_tint"] if not d.dark else c["surface"], line=c["primary"], line_w=1.25)
        d.add_shape(gs, "circle", cx - 0.095, axis_y - 0.095, 0.19, 0.19, fill=c["primary"])
        # card
        d.add_shape(gs, "round", x, cy_card, w, card_h, fill=c["surface"], radius=0.16, line=c["line"], line_w=0.75)
        pad = 0.2
        label = str(it.get("label") or it.get("date") or pad2(i + 1, d.fa_digits))
        lw = min(w - 2 * pad, text_width(label, 10.5, "semibold") + 0.36)
        lx = x + pad if not d.rtl else x + w - pad - lw
        d.add_shape(gs, "pill", lx, cy_card + 0.16, lw, 0.3, fill=c["primary_tint"] if not d.dark else c["primary_tint"])
        d.add_text(gs, lx, cy_card + 0.16, lw, 0.3, [{"text": label, "size": 10.5, "weight": "semibold", "color": c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
        ty = cy_card + 0.52
        d.add_text(gs, x + pad, ty, w - 2 * pad, 0.4, [{"text": str(it.get("title", "")), "size": 16 if n <= 4 else 14.5, "weight": "semibold", "color": c["ink"], "line": 1.18}], fit=True, min_scale=0.75)
        by = ty + 0.44
        if it.get("text") or it.get("desc"):
            d.add_text(gs, x + pad, by, w - 2 * pad, max(0.25, cy_card + card_h - 0.14 - by), [{"text": str(it.get("text") or it.get("desc")), "size": 11.6 if n <= 4 else 10.8, "weight": "regular", "color": c["muted"], "line": 1.42}], fit=True, min_scale=0.7)
        d.a(grp, "float", 80, 430)


# --------------------------------------------------------------------------- stats
def lay_stats(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.2)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    note = s.get("note")
    if note:
        bottom -= 0.55
    gap = 0.26
    cw = (CW - gap * (n - 1)) / n
    pos = d.slots([cw] * n, gap)
    for i, it in enumerate(items):
        x, w = pos[i]
        y, ch = top, bottom - top
        hl = bool(it.get("highlight"))
        grp = d.group(slide.shapes)
        gs = grp.shapes
        bg = c["primary"] if hl else c["surface"]
        ink = c["primary_ink"] if hl else c["ink"]
        mut = c["primary_ink"] if hl else c["muted"]
        acc = c["secondary"] if hl else c["primary"]
        d.add_shape(gs, "round", x, y, w, ch, fill=bg, radius=0.22, line=None if hl else c["line"], line_w=0.75, shadow=_shadow(d))
        pad = 0.32
        inner_w = w - 2 * pad
        top_pad = 0.34
        chip = 0.54
        if it.get("icon"):
            ix = x + pad if not d.rtl else x + w - pad - chip
            d.add_shape(gs, "round", ix, y + top_pad, chip, chip, fill=(c["secondary"] if hl else c["primary_tint"]), radius=0.15)
            d.icon(gs, str(it["icon"]), ix + chip * 0.26, y + top_pad + chip * 0.26, chip * 0.48, c["secondary_ink"] if hl else c["primary"])
        else:
            bx = x + pad if not d.rtl else x + w - pad - 0.46
            d.add_shape(gs, "rect", bx, y + top_pad + 0.06, 0.46, 0.065, fill=acc)
        vsize = float(s.get("value_size") or (58 if n <= 3 else 48))
        val = str(it.get("value", ""))
        unit = str(it.get("unit", ""))
        note_txt = str(it.get("note") or "")
        vh = vsize * 1.22 / 72
        lh = 0.44
        block_h = vh + 0.14 + lh + (0.46 if note_txt else 0.0)
        region_top = y + top_pad + chip + 0.18
        region_bottom = y + ch - pad
        vy = region_top + max(0.0, (region_bottom - region_top - block_h) / 2)
        runs = [{"text": val, "size": vsize, "weight": "bold", "color": ink, "line": 1.0}]
        if unit:
            runs.append({"text": (" " if unit not in ("٪", "%", "×", "+") else "") + unit, "size": vsize * 0.48, "weight": "bold", "color": acc, "line": 1.0})
        d.add_text(gs, x + pad, vy, inner_w, vh + 0.14, [{"runs": runs, "size": vsize, "weight": "bold", "color": ink, "align": "start", "line": 1.05}], fit=True, min_scale=0.55, name="StatValue")
        ly = vy + vh + 0.14
        d.add_text(gs, x + pad, ly, inner_w, lh - 0.02, [{"text": str(it.get("label", "")), "size": 14.5, "weight": "semibold", "color": ink, "align": "start", "line": 1.2}], fit=True, min_scale=0.75)
        if note_txt:
            d.add_text(gs, x + pad, ly + lh, inner_w, max(0.3, region_bottom - ly - lh), [{"text": note_txt, "size": 11.5, "weight": "regular", "color": mut, "alpha": 86, "line": 1.45}], fit=True, min_scale=0.72)
        d.a(grp, "float", 85, 450)
    if note:
        nb = d.add_text(slide.shapes, d.x_start(CW), CONTENT_BOTTOM - 0.42, CW, 0.34, [{"text": str(note), "size": 11, "weight": "regular", "color": c["muted"], "align": "start", "line": 1.2}], fit=True, min_scale=0.8)
        d.a(nb, "fade", 80, 320)


# --------------------------------------------------------------------------- split
def lay_split(d, slide, s, idx, total, hero):
    c = d.c
    d.chrome(slide, s, idx, total, hero=False)
    media_side = s.get("media_side", "end")
    vw = float(s.get("media_width", 5.3))
    vx = d.x_end(vw) if media_side == "end" else d.x_start(vw)
    vy, vh = 0.78, 6.0
    vis_spec = _visual_spec(s) or {"art": d.theme.get("art", "mesh"), "seed": s.get("seed", 2)}
    vis = d.resolve_visual(vis_spec, vw, vh, alt=s.get("image_alt"))
    pic = d.add_picture(slide.shapes, vis.path, vx, vy, vw, vh, radius=0.26, flip_h=(d.rtl and vis.is_art and not s.get("image")), shadow=_shadow(d), alt=vis.alt)
    d.a(pic, "fade", 40, 620)

    tw = CW - vw - 0.62
    tx = d.x_start(tw) if media_side == "end" else d.x_end(tw)
    y = 0.98
    if s.get("eyebrow"):
        eb = d.add_text(slide.shapes, tx, y, tw, 0.32, [{"text": str(s["eyebrow"]), "size": 10.5, "weight": "semibold", "color": c["primary"], "align": "start", "line": 1.0}], fit=False)
        d.a(eb, "fade", 30, 280)
        y += 0.38
    title = s.get("title", "")
    if isinstance(title, list):
        tparas = [{"runs": title, "size": 38, "weight": "extrabold", "color": c["ink"], "line": 1.2}]
    else:
        tparas = [{"text": str(title), "size": float(s.get("title_size") or 38), "weight": "extrabold", "color": c["ink"], "line": 1.2}]
    tb = d.add_text(slide.shapes, tx, y, tw, 1.85, tparas, fit=True, min_scale=0.55, name="Title")
    d.a(tb, "float", 60, 480)
    y += 1.95
    bar = d.add_shape(slide.shapes, "rect", tx, y, 0.55, 0.06, fill=c["secondary"])
    d.a(bar, "wipe_right" if not d.rtl else "wipe_left", 60, 300)
    y += 0.26

    body = s.get("body")
    bullets = s.get("bullets") or []
    if body:
        paras = body if isinstance(body, list) else [body]
        paras = [p if isinstance(p, dict) else {"text": str(p)} for p in paras]
        for p in paras:
            p.setdefault("size", 13.8)
            p.setdefault("weight", "regular")
            p.setdefault("color", c["muted"])
            p.setdefault("line", 1.65)
            p.setdefault("space_after", 6)
        bh = min(2.0, 0.5 * len(paras) + 0.4)
        bb = d.add_text(slide.shapes, tx, y, tw, bh, paras, fit=True, min_scale=0.72)
        d.a(bb, "fade", 70, 380)
        y += bh + 0.12
    if bullets:
        paras = []
        for b in bullets:
            if isinstance(b, dict):
                p = dict(b)
                p.setdefault("size", 13.2)
                p.setdefault("weight", "medium")
                p.setdefault("color", c["ink"])
            else:
                p = {"text": str(b), "size": 13.2, "weight": "medium", "color": c["ink"]}
            p.setdefault("line", 1.45)
            p.setdefault("space_after", 7)
            p["bullet"] = True
            p.setdefault("bullet_color", c["secondary"])
            paras.append(p)
        bl = d.add_text(slide.shapes, tx, y, tw, max(0.6, CONTENT_BOTTOM - y - 0.05), paras, fit=True, min_scale=0.65, name="Bullets")
        d.a(bl, "float", 60, 420)

    stat = s.get("stat")
    if stat:
        sw, sh = 2.55, 1.28
        sx = (vx + vw - 0.32 - sw) if d.rtl else (vx + 0.32)
        sy = vy + vh - 0.32 - sh
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", sx, sy, sw, sh, fill=c["surface"], radius=0.2, line=c["line"], line_w=0.75, shadow={"color": "#000000", "alpha": 22, "blur": 22, "dist": 7})
        d.add_shape(gs, "rect", sx + 0.24, sy + 0.22, 0.36, 0.055, fill=c["primary"])
        runs = [{"text": str(stat.get("value", "")), "size": 31, "weight": "bold", "color": c["primary"], "line": 1.0}]
        if stat.get("unit"):
            runs.append({"text": " " + str(stat["unit"]), "size": 15, "weight": "bold", "color": c["secondary"], "line": 1.0})
        d.add_text(gs, sx + 0.24, sy + 0.32, sw - 0.44, 0.56, [{"runs": runs, "size": 31, "weight": "bold", "color": c["primary"], "align": "start", "line": 1.0}], fit=True, min_scale=0.6)
        if stat.get("label"):
            d.add_text(gs, sx + 0.24, sy + 0.88, sw - 0.44, 0.3, [{"text": str(stat["label"]), "size": 11.5, "weight": "semibold", "color": c["ink"], "align": "start", "line": 1.1}], fit=True, min_scale=0.8)
        d.a(grp, "zoom", 90, 420)


# --------------------------------------------------------------------------- compare
def lay_compare(d, slide, s, idx, total, hero):
    """Editorial magazine-spread comparison: asymmetric panels, no VS badge.

    Highlight = tinted surface + colour bar; ``panel.solid`` / ``s.solid_highlight``
    opts into a solid fill for the one key side.
    """
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.2)
    bottom = CONTENT_BOTTOM
    verdict = s.get("verdict")
    if verdict:
        bottom -= 0.78
    gap = 0.56
    avail = CW - gap
    widths = [avail * 0.53, avail * 0.47]
    pos = d.slots(widths, gap)
    panels = [s.get("left") or {}, s.get("right") or {}]
    for i, panel in enumerate(panels):
        if not isinstance(panel, dict):
            panel = {"title": str(panel)}
        x, w = pos[i]
        y, ph = top, bottom - top
        hl = bool(panel.get("highlight"))
        solid = bool(panel.get("solid") or (hl and s.get("solid_highlight")))
        hp = d.hl(solid, panel.get("tone")) if hl else None
        grp = d.group(slide.shapes)
        gs = grp.shapes
        bg = hp["bg"] if hl else c["surface"]
        ink = hp["ink"] if hl else c["ink"]
        mut = hp["muted"] if hl else c["muted"]
        acc = hp["accent"] if hl else c["primary"]
        d.add_shape(gs, "round", x, y, w, ph, fill=bg, radius=0.05 if d.flat else 0.2,
                    line=None if solid else c["line"], line_w=0.75, shadow=_shadow(d))
        if hl and not solid:
            bx = x + w - 0.09 if d.rtl else x
            d.add_shape(gs, "rect", bx, y, 0.09, ph, fill=hp["bar"], name="compare-bar")
        pad = 0.36
        ey = y + pad
        tag = panel.get("tag") or panel.get("eyebrow")
        if tag:
            d.add_text(gs, x + pad, ey, w - 2 * pad, 0.28, [{"text": str(tag), "size": 10.5, "weight": "semibold", "color": acc, "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
            ey += 0.34
        icon = panel.get("icon")
        title = str(panel.get("title", ""))
        tsize = float(panel.get("title_size") or (26 if len(title) <= 26 else 22))
        tw_ = w - 2 * pad
        tx_ = x + pad
        if icon:
            isz = 0.42
            ix = x + pad if not d.rtl else x + w - pad - isz
            d.icon(gs, str(icon), ix, ey + 0.04, isz, acc)
            tw_ = w - 2 * pad - isz - 0.16
            if not d.rtl:
                tx_ = x + pad + isz + 0.16
        d.add_text(gs, tx_, ey, tw_, 0.86, [{"text": title, "size": tsize, "weight": "extrabold", "color": ink, "align": "start", "line": 1.15, "face": "display"}], fit=True, min_scale=0.62, name="CompareTitle")
        iy = ey + 0.86 + 0.14
        d.add_shape(gs, "rect", x + pad, iy, w - 2 * pad, 0.012, fill=c["secondary"] if solid else c["line"], name="compare-rule")
        iy += 0.22
        items = panel.get("items") or []
        n = max(1, len(items))
        avail_h = y + ph - 0.26 - iy
        lh = min(0.84, avail_h / n)
        for j, item in enumerate(items):
            ly = iy + j * lh
            isz = 0.26
            ix2 = x + pad if not d.rtl else x + w - pad - isz
            d.icon(gs, "circle-check", ix2, ly + 0.05, isz, acc)
            tx2 = (x + pad + 0.42) if not d.rtl else x + pad
            tw2 = w - 2 * pad - 0.46
            txt = item if isinstance(item, str) else (item.get("text") or item.get("title") or "")
            weight = "semibold" if isinstance(item, dict) and item.get("title") else "regular"
            d.add_text(gs, tx2, ly, tw2, lh - 0.08, [{"text": str(txt), "size": 13.4, "weight": weight, "color": c["ink"] if not hl else ink, "line": 1.4}], fit=True, min_scale=0.82)
            if j < n - 1:
                d.add_shape(gs, "rect", x + pad, ly + lh - 0.06, w - 2 * pad, 0.01, fill=ink, alpha=10)
        d.a(grp, "float", 90, 450)
    # small directional marker between the panels, top-aligned (replaces the VS badge)
    mid = 0.34
    mx = W / 2 - mid / 2
    my = top + 0.46
    d.add_shape(slide.shapes, "circle", mx, my, mid, mid, fill=c["bg"], line=c["line"], line_w=0.75, name="compare-marker")
    d.icon(slide.shapes, "arrow-left" if d.rtl else "arrow-right", mx + 0.07, my + 0.07, 0.2, c["primary"])
    if verdict:
        vy = CONTENT_BOTTOM - 0.6
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", d.x_start(CW), vy, CW, 0.58, fill=c.get("highlight_bg", c["bg_alt"]), radius=0.05 if d.flat else 0.16, line=None, line_w=0.75)
        bar_x = d.x_start(CW) + CW - 0.09 if d.rtl else d.x_start(CW)
        d.add_shape(gs, "rect", bar_x, vy, 0.09, 0.58, fill=c["primary"], name="verdict-bar")
        d.add_text(gs, d.x_start(CW) + 0.3, vy, CW - 0.6, 0.58, [{"text": str(verdict), "size": 13, "weight": "semibold", "color": c["ink"], "align": "center", "line": 1.2}], anchor="middle", fit=True, min_scale=0.85)
        d.a(grp, "float", 90, 380)


# --------------------------------------------------------------------------- chart
def lay_chart(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    insight = s.get("insight")
    bullets = s.get("bullets") or []
    cspec = s.get("chart") or {}
    has_side = bool(insight or bullets)
    if has_side:
        sw = float(s.get("side_width", 3.85))
        gap = 0.42
        cw = CW - sw - gap
        sx = d.x_start(sw)
        cx = d.x_end(cw)
        if d.dark:
            ibg, iink, imut, iacc = c["primary"], c["primary_ink"], c["primary_ink"], c["primary_ink"]
        else:
            ibg, iink, imut, iacc = c["hero_bg"], c["hero_ink"], c["hero_muted"], c["secondary"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", sx, top, sw, bottom - top, fill=ibg, radius=0.22, line=None if d.dark else None, shadow=_shadow(d))
        pad = 0.32
        iy = top + 0.34
        d.add_shape(gs, "rect", sx + pad if not d.rtl else sx + sw - pad - 0.42, iy, 0.42, 0.065, fill=c["secondary"] if not d.dark else c["primary_ink"])
        iy += 0.26
        if insight:
            d.add_text(gs, sx + pad, iy, sw - 2 * pad, 1.7, [{"text": str(insight), "size": 19, "weight": "semibold", "color": iink, "line": 1.5}], fit=True, min_scale=0.68)
            iy += 1.78
        if bullets:
            paras = []
            for b in bullets:
                p = b if isinstance(b, dict) else {"text": str(b)}
                p = dict(p)
                p.setdefault("size", 11.8)
                p.setdefault("weight", "regular")
                p.setdefault("color", imut)
                p.setdefault("line", 1.5)
                p.setdefault("space_after", 6)
                p["bullet"] = True
                p["bullet_color"] = iacc
                paras.append(p)
            d.add_text(gs, sx + pad, iy, sw - 2 * pad, max(0.4, bottom - 0.28 - iy), paras, fit=True, min_scale=0.68)
        d.a(grp, "float", 85, 450)
    else:
        cx, cw = d.x_start(CW), CW
    panel = d.add_shape(slide.shapes, "round", cx, top, cw, bottom - top, fill=c["surface"], radius=0.22, line=c["line"], line_w=0.75, name="ChartPanel")
    d.a(panel, "fade", 70, 380)
    gf = d.add_chart(slide.shapes, cx + 0.14, top + 0.2, cw - 0.28, bottom - top - 0.3, cspec, name="Chart")
    d.a(gf, "fade", 50, 520)


# --------------------------------------------------------------------------- table
def lay_table(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.2)
    bottom = CONTENT_BOTTOM
    note = s.get("note")
    if note:
        bottom -= 0.52
    gf = d.add_table(slide.shapes, d.x_start(CW), top, CW, bottom - top, s, name="Table")
    d.a(gf, "fade", 70, 480)
    if note:
        nb = d.add_text(slide.shapes, d.x_start(CW), CONTENT_BOTTOM - 0.4, CW, 0.32, [{"text": str(note), "size": 11, "weight": "regular", "color": c["muted"], "align": "start", "line": 1.2}], fit=True, min_scale=0.8)
        d.a(nb, "fade", 80, 300)


# --------------------------------------------------------------------------- team
_HONORIFICS = {"دکتر", "مهندس", "استاد", "سید", "خانم", "آقای", "جناب", "سرکار", "mr", "mrs", "ms", "dr", "prof"}


def _initials(name: str) -> str:
    words = [w for w in str(name).replace("\u200c", " ").split() if w and w.lower().strip(".") not in _HONORIFICS]
    if not words:
        return "•"
    if len(words) == 1:
        w = words[0]
        return w[:1] if has_fa(w) else w[:2].upper()
    a, b = words[0][0], words[-1][0]
    if has_fa(a + b):
        return f"{a} {b}"
    return (a + b).upper()


def lay_team(d, slide, s, idx, total, hero):
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.2)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or []
    n = max(1, len(items))
    gap = 0.28
    cw = (CW - gap * (n - 1)) / n
    pos = d.slots([cw] * n, gap)
    for i, it in enumerate(items):
        x, w = pos[i]
        y, ch = top, bottom - top
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x, y, w, ch, fill=c["surface"], radius=0.22, line=c["line"], line_w=0.75, shadow=_shadow(d))
        av = 1.42
        ax = x + (w - av) / 2
        note_txt = str(it.get("note") or "")
        block_h = av + 0.3 + 0.42 + 0.36 + ((0.12 + estimate_lines(note_txt, 11.3, w - 0.52) * 11.3 * 1.45 / 72) if note_txt else 0.0)
        ay = y + max(0.36, (ch - block_h) / 2)
        photo = it.get("photo") or it.get("image")
        if photo:
            vis = d.resolve_visual(photo if isinstance(photo, dict) else {"query": str(photo), "orientation": "square"}, av, av,
                                   alt=it.get("image_alt"))
            d.add_picture(gs, vis.path, ax, ay, av, av, geom="circle", focus=(0.5, 0.4), flip_h=False, alt=vis.alt)
        else:
            d.add_shape(gs, "circle", ax, ay, av, av, fill=c["primary_tint"] if not d.dark else c["primary_tint"], line=c["primary"], line_w=1.25)
            d.add_text(gs, ax, ay, av, av, [{"text": str(it.get("initials") or _initials(it.get("name", ""))), "size": 30, "weight": "bold", "color": c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
        ny = ay + av + 0.3
        d.add_text(gs, x + 0.2, ny, w - 0.4, 0.42, [{"text": str(it.get("name", "")), "size": 18, "weight": "semibold", "color": c["ink"], "align": "center", "line": 1.15}], fit=True, min_scale=0.75)
        d.add_text(gs, x + 0.2, ny + 0.42, w - 0.4, 0.34, [{"text": str(it.get("role", "")), "size": 12.3, "weight": "semibold", "color": c["primary"], "align": "center", "line": 1.1}], fit=True, min_scale=0.78)
        if it.get("note"):
            d.add_text(gs, x + 0.26, ny + 0.78, w - 0.52, max(0.3, y + ch - 0.22 - (ny + 0.78)), [{"text": str(it["note"]), "size": 11.3, "weight": "regular", "color": c["muted"], "align": "center", "line": 1.45}], fit=True, min_scale=0.72)
        d.a(grp, "float", 85, 440)


# --------------------------------------------------------------------------- closing
def lay_closing(d, slide, s, idx, total, hero):
    c = d.c
    panel_x = None
    if d.flat:
        panel_x = _flat_cover_bg(d, slide, s, hero=False, panel_w=float(s.get("art_width", 3.8)))
    else:
        d.background(slide, _visual_spec(s) or None, flip=s.get("flip"))
        if d.rtl:
            d.scrim(slide, 0, 0, W, H, c["hero_bg"], 180, [(0, c["hero_bg"], 92), (50, c["hero_bg"], 78), (100, c["hero_bg"], 30)], name="scrim-h")
        else:
            d.scrim(slide, 0, 0, W, H, c["hero_bg"], 0, [(0, c["hero_bg"], 92), (50, c["hero_bg"], 78), (100, c["hero_bg"], 30)], name="scrim-h")
        d.scrim(slide, 0, 0, W, H, c["hero_bg"], 90, [(0, c["hero_bg"], 35), (55, c["hero_bg"], 0), (100, c["hero_bg"], 82)], name="scrim-v")
    if panel_x is None:
        px, aw = 0.0, W
    else:
        # keep the centered composition inside the margins of the free area
        pw = float(s.get("art_width", 3.8))
        px = (pw + ML + 0.45) if d.rtl else ML
        aw = W - px - ML - (0.45 if not d.rtl else 0.0)
    d.chrome(slide, s, idx, total, hero=True)

    # centered composition inside the free area
    if s.get("eyebrow"):
        eb = d.add_text(slide.shapes, px, 1.62, aw, 0.36, [{"text": str(s["eyebrow"]), "size": 12.5, "weight": "semibold", "color": c["secondary"], "align": "center", "line": 1.0}], fit=False)
        d.a(eb, "fade", 0, 300)
    bar = d.add_shape(slide.shapes, "rect", px + aw / 2 - 0.34, 2.2, 0.68, 0.07, fill=c["secondary"])
    d.a(bar, "wipe_right" if not d.rtl else "wipe_left", 50, 320)
    title = s.get("title") or ("متشکریم" if d.lang == "fa" else "Thank you")
    tm = min(1.6, max(0.5, (aw - 6.2) / 2))
    tsize = float(s.get("title_size") or 62)
    ttw = aw - 2 * tm
    tlines = max(1, estimate_lines(str(title), tsize, ttw, "extrabold"))
    th = tlines * tsize * 1.12 / 72 + 0.06
    tb = d.add_text(slide.shapes, px + tm, 2.36, ttw, th, [{"text": str(title), "size": tsize, "weight": "extrabold", "color": c["hero_ink"], "align": "center", "line": 1.1, "face": "display"}], fit=True, min_scale=0.55, name="Title")
    d.a(tb, "float", 60, 540)
    subtitle = s.get("subtitle")
    if subtitle:
        sm = min(2.2, max(0.6, (aw - 5.4) / 2))
        sy = 2.36 + th + 0.14
        sb = d.add_text(slide.shapes, px + sm, sy, aw - 2 * sm, 0.8, [{"text": str(subtitle), "size": 16.5, "weight": "regular", "color": c["hero_muted"], "align": "center", "line": 1.5}], fit=True, min_scale=0.72)
        d.a(sb, "fade", 70, 380)
    contacts = s.get("contacts") or s.get("meta") or []
    if contacts:
        gap = 0.24
        entries = []
        for ct in contacts:
            if isinstance(ct, dict):
                icon, value = ct.get("icon", "sparkles"), str(ct.get("value") or ct.get("label") or "")
            else:
                icon, value = "sparkles", str(ct)
            entries.append((icon, value))
        avail = aw - 0.4
        # shrink the label size step by step so every pill stays on one line
        cfs = 12.0 if aw >= 10 else 11.0
        nd = len(entries)
        cands = [cfs] + [c for c in (10.6, 10.1, 9.6, 9.2) if c < cfs]
        widths = []
        for cand in cands:
            cfs = cand
            widths = [text_width(v, cfs, "medium") + 1.15 for _, v in entries]
            if sum(widths) + gap * (nd - 1) <= avail:
                break
        raw = sum(widths) + gap * (nd - 1)
        if raw > avail:
            f = (avail - gap * (nd - 1)) / max(0.1, sum(widths))
            widths = [w * f for w in widths]
        rows = [(icon, value) for icon, value in entries]
        total_w = sum(widths) + gap * (nd - 1)
        x0 = px + (aw - total_w) / 2
        pos = _fit_slots(d, widths, gap, x=x0, total=total_w)
        cy = 5.32
        for (icon, value), (x, w) in zip(rows, pos):
            grp = d.group(slide.shapes)
            gs = grp.shapes
            d.add_shape(gs, "pill", x, cy, w, 0.62, fill=c["hero_ink"], alpha=10, line=c["hero_ink"], line_alpha=24, line_w=0.75)
            ix = x + 0.28 if not d.rtl else x + w - 0.28 - 0.24
            d.icon(gs, icon, ix, cy + 0.19, 0.24, c["secondary"])
            tx = (x + 0.62) if not d.rtl else x + 0.24
            tw = w - 0.92
            d.add_text(gs, tx, cy, tw, 0.62, [{"text": value, "size": cfs, "weight": "medium", "color": c["hero_ink"], "align": "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.62)
            d.a(grp, "fade", 80, 340)


LAYOUTS = {
    "cover": lay_cover,
    "agenda": lay_agenda,
    "section": lay_section,
    "statement": lay_statement,
    "cards": lay_cards,
    "features": lay_features,
    "steps": lay_steps,
    "timeline": lay_timeline,
    "stats": lay_stats,
    "split": lay_split,
    "compare": lay_compare,
    "chart": lay_chart,
    "table": lay_table,
    "team": lay_team,
    "closing": lay_closing,
}

# Research-backed pattern layouts live in their own module to keep this file
# readable; they register into the same registry. Editorial / composition-engine
# layouts live in ``editorial.py``.
from patterns import PATTERN_LAYOUTS  # noqa: E402
from editorial import EDITORIAL_LAYOUTS  # noqa: E402
from layouts_custom import CUSTOM_LAYOUTS  # noqa: E402

LAYOUTS.update(PATTERN_LAYOUTS)
LAYOUTS.update(EDITORIAL_LAYOUTS)
LAYOUTS.update(CUSTOM_LAYOUTS)
