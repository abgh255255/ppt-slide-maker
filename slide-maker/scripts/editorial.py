#!/usr/bin/env python3
"""Editorial layouts (composition engine additions, 2026).

Registered by ``layouts.py`` alongside the core layouts and pattern layouts. These
layouts intentionally change the visual rhythm of a deck: full-bleed statements,
asymmetric magazine splits, big-number walls, step strips, clean checklists.

Every function receives ``(deck, slide, spec, idx, total, hero)`` and draws ONLY
editable native shapes/text/pictures. Geometry respects ``CW`` / ``CONTENT_BOTTOM``
and mirrors correctly in RTL decks through ``deck.x_start`` / ``deck.slots``.
"""
from __future__ import annotations

import math

import art
from deckkit import (CONTENT_BOTTOM, CW, H, ML, W, blend_hex, estimate_lines, hx, loc_num, pad2,
                     rgb, text_width)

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


def _radius(d, default: float = 0.14) -> float:
    return 0.02 if getattr(d, "flat", False) else default


def _set_bg(slide, color: str):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(color)


def _rel_lum(color: str) -> float:
    h = hx(color).lstrip("#")
    vals = []
    for i in (0, 2, 4):
        v = int(h[i:i + 2], 16) / 255.0
        vals.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def _ratio(a: str, b: str) -> float:
    la, lb = _rel_lum(a), _rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _tone(d, s: dict) -> dict:
    """Full-bleed tone palette: primary | dark | accent | paper.

    Accent/mark fall back to the tone's ink when the theme accent would be unreadable
    on the tone background (e.g. a near-white accent on a lime primary).
    """
    c = d.c
    tone = str(s.get("tone") or "dark").lower()
    if tone == "primary":
        t = {"bg": c["primary"], "ink": c["primary_ink"], "muted": c["primary_ink"],
             "accent": c["secondary"], "mark": c["secondary"], "progress": c["secondary"], "tone": tone}
    elif tone == "accent":
        t = {"bg": c["secondary"], "ink": c["secondary_ink"], "muted": c["secondary_ink"],
             "accent": c["secondary_ink"], "mark": c["secondary_ink"], "progress": c["secondary_ink"], "tone": tone}
    elif tone == "paper":
        t = {"bg": c["hero_ink"], "ink": c["hero_bg"], "muted": c["hero_bg"],
             "accent": c["secondary"], "mark": c["secondary"], "progress": c["secondary"], "tone": tone}
    else:
        t = {"bg": c.get("dark_bg", c["hero_bg"]), "ink": c.get("on_dark", c["hero_ink"]),
             "muted": c["hero_muted"], "accent": c["secondary"], "mark": c["secondary"],
             "progress": c["secondary"], "tone": "dark"}
    if _ratio(t["bg"], t["accent"]) < 3.0:
        t["accent"] = t["ink"]
        t["mark"] = t["ink"]
        t["progress"] = t["ink"]
    if _ratio(t["bg"], t["muted"]) < 4.5:
        t["muted"] = t["ink"]
    return t


def _chip(d, slide, x, y, text, *, bg, ink, size=10.5, h=0.36, align="center", icon=None):
    tw = text_width(str(text), size, "semibold") + (0.56 if icon else 0.44)
    w = tw
    cx = x if align == "start" else (x - w if align == "end" else x - w / 2)
    d.add_shape(slide.shapes, "pill", cx, y, w, h, fill=bg, name="chip")
    tx = cx + 0.16
    if icon:
        d.icon(slide.shapes, icon, cx + 0.14, y + (h - 0.18) / 2, 0.18, ink)
        tx = cx + 0.4
    d.add_text(slide.shapes, tx, y, w - (tx - cx) - 0.1, h,
               [{"text": str(text), "size": size, "weight": "semibold", "color": ink, "align": "start", "line": 1.0}],
               anchor="middle", fit=True, min_scale=0.7)
    return w


def _media(d, slide, s, spec, x, y, w, h, *, radius=0.12, alt=None, focus=(0.5, 0.45), anim=True):
    vis = d.resolve_visual(spec or {"art": d.art_default, "seed": s.get("seed", 2)}, w, h, alt=alt)
    pic = d.add_picture(slide.shapes, vis.path, x, y, w, h, radius=0 if d.flat else radius,
                        focus=focus, alt=vis.alt, flip_h=(d.rtl and vis.is_art and not s.get("image")))
    if anim:
        d.a(pic, "fade", 50, 520)
    return pic, vis


# --------------------------------------------------------------------------- manifesto
def lay_manifesto(d, slide, s, idx, total, hero):
    """Full-bleed typographic statement. tone: dark | primary | accent | paper."""
    c = d.c
    t = _tone(d, s)
    bg, ink, mut, accent = t["bg"], t["ink"], t["muted"], t["accent"]
    _set_bg(slide, bg)
    # giant index numeral as watermark at the reading end
    num = str(s.get("number") or loc_num(pad2(idx + (1 if s.get("number_from_next") else 0), d.fa_digits), d.fa_digits))
    d.add_text(slide.shapes, d.x_end(4.6), 1.35, 4.6, 2.9,
               [{"text": num, "size": 230, "weight": "black", "color": ink, "alpha": 9, "align": "end",
                 "line": 0.86, "face": "display"}], anchor="bottom", fit=False, name="ManifestoIndex")
    # large quote mark
    d.add_text(slide.shapes, d.x_end(2.0), 0.78, 2.0, 2.2,
               [{"text": "”", "size": 140, "weight": "bold", "color": accent, "alpha": 65, "align": "end",
                 "line": 0.9, "face": "display"}], anchor="top", fit=False, name="ManifestoQuote")
    d.chrome(slide, s, idx, total, hero=True, ink=ink, muted=mut, mark=accent, progress=accent)

    top = 1.42
    eyebrow = s.get("eyebrow") or s.get("kicker")
    if eyebrow:
        bw = text_width(str(eyebrow), 11.5, "semibold") + 0.46
        bx = d.x_start(bw)
        bar = d.add_shape(slide.shapes, "rect", bx if not d.rtl else bx + bw - 0.36, top + 0.08, 0.36, 0.06, fill=accent, name="manifesto-rule")
        d.a(bar, "wipe_left" if d.rtl else "wipe_right", 30, 320)
        eb = d.add_text(slide.shapes, d.x_start(CW), top + 0.24, CW, 0.3,
                        [{"text": str(eyebrow), "size": 11.5, "weight": "semibold", "color": accent, "align": "start", "line": 1.0}],
                        fit=True, min_scale=0.8)
        d.a(eb, "fade", 40, 280)

    text = str(s.get("text") or s.get("quote") or s.get("title") or "")
    n = len(text)
    size = float(s.get("size") or (64 if n <= 70 else 56 if n <= 110 else 48 if n <= 155 else 40 if n <= 220 else 34))
    author = s.get("author") or s.get("name")
    role = s.get("role") or s.get("source")
    attr_h = 0.95 if author else 0.0
    ty = top + (0.72 if eyebrow else 0.3)
    th = CONTENT_BOTTOM - ty - attr_h - 0.15
    tb = d.add_text(slide.shapes, d.x_start(CW * 0.9), ty, CW * 0.9, th,
                    [{"text": text, "size": size, "weight": "extrabold", "color": ink, "line": 1.3, "face": "display"}],
                    fit=True, min_scale=0.55, name="ManifestoText")
    d.a(tb, "float", 70, 620)
    if author:
        ay = CONTENT_BOTTOM - 0.62
        bar = d.add_shape(slide.shapes, "rect", d.x_start(0.5), ay, 0.5, 0.06, fill=accent)
        d.a(bar, "wipe_left" if d.rtl else "wipe_right", 80, 300)
        an = d.add_text(slide.shapes, d.x_start(CW), ay + 0.15, CW * 0.7, 0.34,
                        [{"text": str(author), "size": 15, "weight": "semibold", "color": ink, "align": "start", "line": 1.0}],
                        fit=True, min_scale=0.75)
        d.a(an, "fade", 40, 340)
        if role:
            rn = d.add_text(slide.shapes, d.x_start(CW), ay + 0.48, CW * 0.7, 0.28,
                            [{"text": str(role), "size": 11.5, "weight": "regular", "color": mut, "alpha": 88, "align": "start", "line": 1.0}],
                            fit=True, min_scale=0.75)
            d.a(rn, "fade", 40, 300)


# --------------------------------------------------------------------------- magazine split
def lay_magazine_split(d, slide, s, idx, total, hero):
    """Asymmetric editorial split: text column + large media panel (or reversed)."""
    c = d.c
    d.chrome(slide, s, idx, total, hero=False)
    media_first = str(s.get("media_side") or "end").lower() == "start"
    gap = 0.58
    mw = float(s.get("media_width") or 6.05)
    tw = CW - mw - gap
    if media_first:
        (mx, _), (tx, _) = d.slots([mw, tw], gap)
    else:
        (tx, _), (mx, _) = d.slots([tw, mw], gap)
    my, mh = 0.88, CONTENT_BOTTOM - 0.88 + 0.12
    spec = _visual_spec(s)
    pic, vis = _media(d, slide, s, spec, mx, my, mw, mh, radius=0.08,
                      alt=s.get("image_alt") or s.get("visual_alt") or "", focus=(0.5, float(s.get("focus_y", 0.45))))
    # bottom scrim for overlays / caption
    caption = s.get("caption") or s.get("visual_caption")
    stat = s.get("stat") if isinstance(s.get("stat"), dict) else None
    if caption or stat:
        d.add_shape(slide.shapes, "rect", mx, my + mh - 3.0, mw, 3.0,
                    grad=(90, [(0, c["hero_bg"], 0), (40, c["hero_bg"], 52), (72, c["hero_bg"], 84), (100, c["hero_bg"], 95)]), name="media-scrim")
    if stat:
        sv = str(stat.get("value") or "")
        su = str(stat.get("unit") or "")
        sl = str(stat.get("label") or "")
        runs = [{"text": sv, "size": 62 if len(sv) <= 4 else 48, "weight": "bold", "color": c["hero_ink"], "face": "display", "script": "latin" if not any('\u0600' <= ch <= '\u06FF' for ch in sv) else "fa"}]
        if su:
            runs.append({"text": " " + su, "size": 19, "weight": "semibold", "color": c["secondary"], "face": "display"})
        d.add_text(slide.shapes, mx + 0.34, my + mh - 1.72, mw - 0.68, 0.86,
                   [{"runs": runs, "size": 62, "weight": "bold", "color": c["hero_ink"], "align": "start", "line": 1.0}],
                   anchor="bottom", fit=True, min_scale=0.5, name="MediaStat")
        if sl:
            d.add_text(slide.shapes, mx + 0.34, my + mh - 0.78, mw - 0.68, 0.4,
                       [{"text": sl, "size": 12.5, "weight": "semibold", "color": c["hero_ink"], "align": "start", "line": 1.2}],
                       anchor="bottom", fit=True, min_scale=0.75)
    if caption:
        cap = str(caption)
        cw2 = min(mw - 0.5, text_width(cap, 11, "semibold") + 0.5)
        cx = mx + 0.3 if not d.rtl else mx + mw - 0.3 - cw2
        d.add_shape(slide.shapes, "pill", cx, my + 0.28, cw2, 0.38, fill=c["hero_ink"], alpha=92, name="media-caption-bg")
        d.add_text(slide.shapes, cx + 0.14, my + 0.28, cw2 - 0.24, 0.38,
                   [{"text": cap, "size": 11, "weight": "semibold", "color": c["hero_bg"], "align": "start", "line": 1.0}],
                   anchor="middle", fit=True, min_scale=0.75)

    # text column
    y = 1.0
    if s.get("eyebrow"):
        rx = tx if not d.rtl else tx + tw - 0.44
        d.add_shape(slide.shapes, "rect", rx, y + 0.08, 0.44, 0.06, fill=c["secondary"], name="eyebrow-rule")
        y += 0.2
        eb = d.add_text(slide.shapes, tx, y, tw, 0.3, [{"text": str(s["eyebrow"]), "size": 10.8, "weight": "semibold",
                      "color": c["primary"], "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
        d.a(eb, "fade", 30, 260)
        y += 0.42
    title = s.get("title", "")
    if title:
        tsize = float(s.get("title_size") or (38 if len(str(title)) <= 44 else 34 if len(str(title)) <= 80 else 28))
        nl = estimate_lines(str(title), tsize, tw, "extrabold", "display")
        th = min(2.2, nl * tsize * 1.16 / 72 + 0.12)
        tb = d.add_text(slide.shapes, tx, y, tw, th, [{"text": str(title), "size": tsize, "weight": "extrabold",
                      "color": c["ink"], "line": 1.16, "face": "display"}], fit=True, min_scale=0.6, name="Title")
        d.a(tb, "float", 50, 500)
        y += th + 0.16
    if s.get("lede"):
        ls = 13.6
        lh = min(1.3, estimate_lines(str(s["lede"]), ls, tw, "regular") * ls * 1.45 / 72 + 0.08)
        lb = d.add_text(slide.shapes, tx, y, tw, lh, [{"text": str(s["lede"]), "size": ls, "weight": "regular",
                      "color": c["muted"], "line": 1.45}], fit=True, min_scale=0.75, name="Lede")
        d.a(lb, "fade", 40, 320)
        y += lh + 0.24

    items = s.get("items") or []
    if items:
        n = len(items)
        avail = CONTENT_BOTTOM - y
        rowh = min(1.05, avail / n)
        for i, it in enumerate(items):
            if not isinstance(it, dict):
                it = {"text": str(it)}
            grp = d.group(slide.shapes)
            gs = grp.shapes
            ry = y + i * rowh
            hl = bool(it.get("highlight"))
            num = loc_num(pad2(i + 1, d.fa_digits), d.fa_digits)
            nx = (tx + tw - 0.5) if d.rtl else tx
            d.add_text(gs, nx, ry + 0.04, 0.5, 0.4,
                       [{"text": num, "size": 17, "weight": "bold", "color": c["primary"] if hl else c["muted"],
                         "face": "display", "align": "start", "line": 1.0}], fit=False)
            tx2 = tx if d.rtl else tx + 0.58
            inner = tw - 0.58
            has_title = bool(it.get("title"))
            if has_title:
                d.add_text(gs, tx2, ry, inner, 0.34, [{"text": str(it.get("title")), "size": 15.5, "weight": "semibold",
                           "color": c["ink"], "line": 1.15, "face": "display"}], fit=True, min_scale=0.75)
            txt = str(it.get("text") or it.get("desc") or ("" if has_title else it.get("label", "")))
            if txt:
                ty2 = ry + (0.36 if has_title else 0.02)
                th2 = max(0.26, rowh - (0.38 if has_title else 0.08))
                d.add_text(gs, tx2, ty2, inner, th2, [{"text": txt, "size": 11.4, "weight": "regular",
                           "color": c["muted"], "line": 1.38}], fit=True, min_scale=0.8, name="SplitItemBody")
            if i < n - 1:
                d.add_shape(gs, "rect", tx, ry + rowh - 0.06, tw, 0.01, fill=c["line"])
            d.a(grp, "float", 70, 380)
    # if no items but body text
    if not items and s.get("text"):
        tb = d.add_text(slide.shapes, tx, y, tw, max(0.5, CONTENT_BOTTOM - y), [{"text": str(s["text"]), "size": 14, "weight": "regular", "color": c["muted"], "line": 1.55}], fit=True, min_scale=0.7)
        d.a(tb, "float", 50, 380)


# --------------------------------------------------------------------------- section full bleed
def lay_section_fullbleed(d, slide, s, idx, total, hero):
    """Full-bleed image/art section divider with a giant index number."""
    c = d.c
    spec = _visual_spec(s) or {"art": s.get("art") or d.art_default, "seed": s.get("seed", idx + 3)}
    vis = d.resolve_visual(spec, W, H, alt=s.get("image_alt") or "")
    d.add_picture(slide.shapes, vis.path, 0, 0, W, H, name="bg", alt=vis.alt, flip_h=(d.rtl and vis.is_art and not s.get("image")))
    # readability scrim from reading-start side
    ang = 180 if d.rtl else 0
    d.scrim(slide, 0, 0, W, H, c["hero_bg"], ang, [(0, c["hero_bg"], 94), (46, c["hero_bg"], 80), (100, c["hero_bg"], 18)], name="scrim-h")
    d.scrim(slide, 0, H - 2.4, W, 2.4, c["hero_bg"], 90, [(0, c["hero_bg"], 0), (100, c["hero_bg"], 80)], name="scrim-b")
    d.chrome(slide, s, idx, total, hero=True)
    num = str(s.get("number") or loc_num(pad2(idx, d.fa_digits), d.fa_digits))
    d.add_text(slide.shapes, d.x_end(4.2), 2.1, 4.2, 2.4, [{"text": num, "size": 170, "weight": "black", "color": c["secondary"], "alpha": 30,
               "align": "end", "line": 0.9, "face": "display"}], anchor="bottom", fit=False, name="SectionNumber")
    x = d.x_start(7.6)
    bar = d.add_shape(slide.shapes, "rect", x if not d.rtl else x + 7.1, 2.2, 0.5, 0.07, fill=c["secondary"], name="accent-bar")
    d.a(bar, "wipe_left" if d.rtl else "wipe_right", 40, 320)
    y = 2.44
    kicker = s.get("eyebrow") or s.get("kicker")
    if kicker:
        d.add_text(slide.shapes, x, y, 7.0, 0.34, [{"text": str(kicker), "size": 12, "weight": "semibold", "color": c["secondary"], "align": "start", "line": 1.0}], fit=False)
        y += 0.44
    tb = d.add_text(slide.shapes, x, y, 7.8, 1.85, [{"text": str(s.get("title", "")), "size": 50, "weight": "extrabold", "color": c["hero_ink"],
               "line": 1.12, "face": "display"}], fit=True, min_scale=0.5, name="Title")
    d.a(tb, "float", 70, 560)
    desc = s.get("desc") or s.get("lede")
    if desc:
        d.add_text(slide.shapes, x, y + 1.95, 6.5, 0.95, [{"text": str(desc), "size": 15.5, "weight": "regular", "color": c["hero_muted"], "line": 1.55}], fit=True, min_scale=0.72)


# --------------------------------------------------------------------------- metric wall
def lay_metric_wall(d, slide, s, idx, total, hero):
    """Big numbers with hairline structure. No charts — only real, authored values."""
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or s.get("metrics") or []
    n = max(1, len(items))
    cols = int(s.get("columns") or min(4, n))
    cols = max(1, min(4, cols))
    rows = math.ceil(n / cols)
    gap = 0.3
    cw = (CW - gap * (cols - 1)) / cols
    ch = (bottom - top - gap * (rows - 1)) / rows
    pos = d.slots([cw] * cols, gap)
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            it = {"value": str(it)}
        x, w = pos[i % cols]
        y = top + (i // cols) * (ch + gap)
        hl = bool(it.get("highlight"))
        solid = bool(it.get("solid") or s.get("solid_highlight"))
        hp = d.hl(solid) if hl else None
        bg = hp["bg"] if hl else (c["surface"] if rows == 1 else "none")
        ink = hp["ink"] if hl else c["ink"]
        mut = hp["muted"] if hl else c["muted"]
        acc = hp["accent"] if hl else c["primary"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        pad = 0.26
        if bg != "none":
            d.add_shape(gs, "rect", x, y, w, ch, fill=bg, line=None if hl and not solid else c["line"], line_w=0.75, radius=0.0)
            if hl and not solid:
                d.add_shape(gs, "rect", x + w - 0.07 if d.rtl else x, y, 0.07, ch, fill=hp["bar"])
        if i % cols != 0:
            # hairline at reading start of cell
            lx = x + w + gap / 2 if not d.rtl else x - gap / 2
            d.add_shape(gs, "rect", lx - 0.005, y + 0.2, 0.012, ch - 0.4, fill=c["line"])
        val = str(it.get("value") or "")
        unit = str(it.get("unit") or "")
        vlen = len(val)
        vw = w - (pad * 2 if bg != "none" else 0.0)
        vx = x + pad if bg != "none" else x
        vsize = float(it.get("value_size") or (66 if vlen <= 4 else 54 if vlen <= 7 else 42))
        if rows > 1:
            vsize *= 0.86
        runs = [{"text": val, "size": vsize, "weight": "extrabold", "color": acc if hl and not solid else ink, "line": 1.0, "face": "display"}]
        if unit:
            runs.append({"text": " " + unit, "size": vsize * 0.42, "weight": "semibold", "color": acc, "line": 1.0, "face": "display"})
        vy = y + (0.24 if bg != "none" else 0.06)
        vb = d.add_text(gs, vx, vy, vw, min(1.4, ch * 0.44), [{"runs": runs, "size": vsize, "weight": "extrabold", "color": ink, "align": "start", "line": 1.0}],
                        anchor="bottom", fit=True, min_scale=0.45, name="MetricValue")
        ly = vy + min(1.4, ch * 0.44) + 0.14
        if it.get("label"):
            d.add_text(gs, vx, ly, vw, 0.4, [{"text": str(it["label"]), "size": 15.5, "weight": "semibold", "color": ink, "line": 1.2}], fit=True, min_scale=0.72)
            ly += 0.46
        if it.get("note"):
            d.add_text(gs, vx, ly, vw, max(0.24, y + ch - 0.22 - ly), [{"text": str(it["note"]), "size": 11.6, "weight": "regular", "color": mut, "line": 1.4}], fit=True, min_scale=0.72, name="MetricNote")
        d.a(grp, "float", 80, 460)
        d.a(vb, "wipe", 40, 420)


# --------------------------------------------------------------------------- process strip
def lay_process_strip(d, slide, s, idx, total, hero):
    """Horizontal numbered steps with a continuous rule; 3–5 steps."""
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = s.get("items") or s.get("steps") or []
    n = max(1, len(items))
    gap = 0.34
    cw = (CW - gap * (n - 1)) / n
    pos = d.slots([cw] * n, gap)
    rule_y = top + 1.18
    d.add_shape(slide.shapes, "rect", d.x_start(CW), rule_y, CW, 0.018, fill=c["line"], name="step-rule")
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            it = {"title": str(it)}
        x, w = pos[i]
        hl = bool(it.get("highlight"))
        solid = bool(it.get("solid") or s.get("solid_highlight"))
        hp = d.hl(solid) if hl else None
        ink = hp["ink"] if hl else c["ink"]
        mut = hp["muted"] if hl else c["muted"]
        acc = hp["accent"] if hl else c["primary"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        pad = 0.2
        if hl:
            has_txt = bool(it.get("text") or it.get("desc"))
            bl = estimate_lines(str(it.get("text") or it.get("desc") or ""), 11.8, max(0.6, w - 2 * pad), "regular") if has_txt else 0
            card_h = 1.18 + 0.3 + (0.4 if it.get("icon") else 0) + 0.62 + ((bl * 11.8 * 1.45 / 72 + 0.34) if has_txt else 0.06)
            card_h = min(bottom - top, max(2.2, card_h))
            d.add_shape(gs, "rect", x, top, w, card_h, fill=hp["bg"], line=None if solid else c["line"], line_w=0.75, radius=0.0)
            d.add_shape(gs, "rect", x, top, w, 0.08, fill=hp["bar"] if not solid else c["secondary"])
        num = loc_num(pad2(i + 1, d.fa_digits), d.fa_digits)
        d.add_text(gs, x + (pad if hl else 0), top + 0.22, w - (2 * pad if hl else 0), 0.86,
                   [{"text": num, "size": 50, "weight": "extrabold", "color": acc if hl and not solid else (c["ink"] if not hl else ink),
                     "face": "display", "align": "start", "line": 1.0}], fit=True, min_scale=0.6, name="StepNumber")
        # dot on rule
        dot_x = (x + w - (pad if hl else 0) - 0.16) if d.rtl else (x + (pad if hl else 0))
        d.add_shape(gs, "circle", dot_x - 0.01, rule_y - 0.07, 0.16, 0.16, fill=c["secondary"] if not hl else (hp["bar"] if solid else c["primary"]), line=c["bg"], line_w=1.5)
        ty = rule_y + 0.3
        if it.get("icon"):
            d.icon(gs, str(it["icon"]), x + (pad if hl else 0), ty, 0.28, acc)
            ty += 0.4
        title = str(it.get("title") or it.get("label") or "")
        d.add_text(gs, x + (pad if hl else 0), ty, w - (2 * pad if hl else 0), 0.62,
                   [{"text": title, "size": 17.5, "weight": "semibold", "color": ink, "align": "start", "line": 1.2, "face": "display"}],
                   fit=True, min_scale=0.68, name="StepTitle")
        if it.get("text") or it.get("desc"):
            by = ty + 0.66
            d.add_text(gs, x + (pad if hl else 0), by, w - (2 * pad if hl else 0), max(0.3, bottom - 0.14 - by),
                       [{"text": str(it.get("text") or it.get("desc")), "size": 11.8, "weight": "regular", "color": mut, "line": 1.45}],
                       fit=True, min_scale=0.68, name="StepBody")
        d.a(grp, "float", 80, 440)


# --------------------------------------------------------------------------- annotated image
def lay_annotated_image(d, slide, s, idx, total, hero):
    """Media panel on the reading-end side with numbered annotations on the other."""
    c = d.c
    d.chrome(slide, s, idx, total, hero=False)
    gap = 0.62
    mw = float(s.get("media_width") or 6.35)
    tw = CW - mw - gap
    (tx, _), (mx, _) = d.slots([tw, mw], gap)
    my, mh = 0.88, CONTENT_BOTTOM - 0.88 + 0.12
    spec = _visual_spec(s) or {"art": s.get("art") or d.art_default, "seed": s.get("seed", 6)}
    pic, vis = _media(d, slide, s, spec, mx, my, mw, mh, radius=0.08, alt=s.get("image_alt") or "")
    # caption chip
    tag = s.get("caption") or s.get("visual_caption") or ""
    if tag:
        d.add_shape(slide.shapes, "pill", mx + 0.28 if not d.rtl else mx + mw - 0.28 - (text_width(str(tag), 11, "semibold") + 0.44), my + 0.28,
                    text_width(str(tag), 11, "semibold") + 0.44, 0.36, fill=c["hero_ink"], alpha=92)
        cx = mx + 0.28 if not d.rtl else mx + mw - 0.28 - (text_width(str(tag), 11, "semibold") + 0.44)
        d.add_text(slide.shapes, cx + 0.14, my + 0.28, text_width(str(tag), 11, "semibold") + 0.2, 0.36,
                   [{"text": str(tag), "size": 11, "weight": "semibold", "color": c["hero_bg"], "align": "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.75)
    y = 1.0
    if s.get("eyebrow"):
        d.add_text(slide.shapes, tx, y, tw, 0.3, [{"text": str(s["eyebrow"]), "size": 10.8, "weight": "semibold", "color": c["primary"], "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
        y += 0.36
    title = s.get("title", "")
    if title:
        tsize = float(s.get("title_size") or (38 if len(str(title)) <= 42 else 33 if len(str(title)) <= 80 else 28))
        nl = estimate_lines(str(title), tsize, tw, "extrabold", "display")
        th = min(2.2, nl * tsize * 1.16 / 72 + 0.12)
        tb = d.add_text(slide.shapes, tx, y, tw, th, [{"text": str(title), "size": tsize, "weight": "extrabold", "color": c["ink"],
                      "line": 1.16, "face": "display"}], fit=True, min_scale=0.6, name="Title")
        d.a(tb, "float", 50, 480)
        y += th + 0.2
    if s.get("lede"):
        lh = min(1.2, estimate_lines(str(s["lede"]), 13.6, tw, "regular") * 13.6 * 1.45 / 72 + 0.08)
        d.add_text(slide.shapes, tx, y, tw, lh, [{"text": str(s["lede"]), "size": 13.6, "weight": "regular", "color": c["muted"], "line": 1.45}], fit=True, min_scale=0.75)
        y += lh + 0.24
    items = s.get("items") or []
    if items:
        n = len(items)
        avail = CONTENT_BOTTOM - y
        rowh = min(1.12, avail / n)
        for i, it in enumerate(items):
            if not isinstance(it, dict):
                it = {"text": str(it)}
            grp = d.group(slide.shapes)
            gs = grp.shapes
            ry = y + i * rowh
            hl = bool(it.get("highlight"))
            circ = 0.42
            cx = (tx + tw - circ) if d.rtl else tx
            d.add_shape(gs, "circle", cx, ry + 0.02, circ, circ, fill=c["primary"] if hl else c["primary_tint"])
            d.add_text(gs, cx, ry + 0.02, circ, circ, [{"text": loc_num(pad2(i + 1, d.fa_digits), d.fa_digits), "size": 11.5, "weight": "bold",
                       "color": c["primary_ink"] if hl else c["primary"], "align": "center", "line": 1.0}], anchor="middle", fit=False)
            tx2 = tx if d.rtl else tx + 0.58
            inner = tw - 0.58
            if it.get("title"):
                d.add_text(gs, tx2, ry, inner, 0.36, [{"text": str(it["title"]), "size": 15.5, "weight": "semibold", "color": c["ink"], "line": 1.15}], fit=True, min_scale=0.75)
            txt = str(it.get("text") or it.get("desc") or ("" if it.get("title") else it.get("label", "")))
            if txt:
                ty2 = ry + (0.38 if it.get("title") else 0.0)
                d.add_text(gs, tx2, ty2, inner, max(0.24, rowh - (0.42 if it.get("title") else 0.06)),
                           [{"text": txt, "size": 11.6, "weight": "regular", "color": c["muted"], "line": 1.4}], fit=True, min_scale=0.72)
            if i < n - 1:
                d.add_shape(gs, "rect", tx, ry + rowh - 0.05, tw, 0.01, fill=c["line"])
            d.a(grp, "float", 75, 380)


# --------------------------------------------------------------------------- bento mixed
def lay_bento_mixed(d, slide, s, idx, total, hero):
    """Unequal editorial tiles with explicit spans: item.span = [cols, rows]."""
    c = d.c
    top = max(d.header(slide, s, idx, total), 2.15)
    bottom = CONTENT_BOTTOM
    items = [it if isinstance(it, dict) else {"title": str(it)} for it in (s.get("items") or [])]
    if not items:
        return
    n_it = len(items)
    # default bento presets that always tile the grid without holes (cols, rows, spans)
    PRESETS = {
        2: (2, 1, [[1, 1], [1, 1]]),
        3: (3, 1, [[1, 1], [1, 1], [1, 1]]),
        4: (3, 2, [[2, 1], [1, 2], [1, 1], [1, 1]]),
        5: (4, 2, [[2, 2], [1, 1], [1, 1], [1, 1], [1, 1]]),
        6: (4, 2, [[2, 1], [1, 2], [1, 1], [1, 1], [1, 1], [1, 1]]),
    }
    pre = PRESETS.get(n_it)
    cols = int(s.get("columns") or (pre[0] if pre else 4))
    rows = int(s.get("rows") or (pre[1] if pre else 2))
    gap = float(s.get("gap", 0.22))
    cw = (CW - gap * (cols - 1)) / cols
    ch = (bottom - top - gap * (rows - 1)) / rows
    occ = [[False] * cols for _ in range(rows)]
    placed = []
    for i, it in enumerate(items):
        sp = it.get("span") or (pre[2][i] if pre and i < len(pre[2]) and cols == pre[0] and rows == pre[1]
                                else ([2, 2] if i == 0 and len(items) >= 3 and rows >= 2 and cols >= 2 else [1, 1]))
        try:
            sc, sr = max(1, min(cols, int(sp[0]))), max(1, min(rows, int(sp[1])))
        except Exception:
            sc, sr = 1, 1
        spot = None
        for rr in range(rows - sr + 1):
            for cc in range(cols - sc + 1):
                if all(not occ[rr + dr][cc + dc] for dr in range(sr) for dc in range(sc)):
                    spot = (rr, cc)
                    break
            if spot:
                break
        if spot is None:
            continue
        rr, cc = spot
        for dr in range(sr):
            for dc in range(sc):
                occ[rr + dr][cc + dc] = True
        placed.append((it, rr, cc, sc, sr))
    col_x = [p[0] for p in d.slots([cw] * cols, gap)]  # physical x of each grid column
    for i, (it, rr, cc, sc, sr) in enumerate(placed):
        xs = [col_x[k] for k in range(cc, cc + sc)]
        x = min(xs)
        w = (max(xs) + cw) - x
        y = top + rr * (ch + gap)
        h = ch * sr + gap * (sr - 1)
        big = sr >= 2 or sc >= 2
        hl = bool(it.get("highlight"))
        solid = bool(it.get("solid") or (hl and big))
        hp = d.hl(solid) if hl else None
        has_media = bool(it.get("image") or it.get("art")) and bool(it.get("image") or it.get("art"))
        bg = hp["bg"] if hl else c["surface"]
        ink = hp["ink"] if hl else c["ink"]
        mut = hp["muted"] if hl else c["muted"]
        acc = hp["accent"] if hl else c["primary"]
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x, y, w, h, fill=bg, radius=0.04, line=None if (hl and solid) else c["line"], line_w=0.75)
        if hl and not solid:
            d.add_shape(gs, "rect", x + w - 0.08 if d.rtl else x, y, 0.08, h, fill=hp["bar"])
        if has_media:
            vis = d.resolve_visual(_visual_spec(it) or {"art": d.art_default, "seed": 11 + i}, w, h, alt=it.get("alt") or it.get("title"))
            d.add_picture(gs, vis.path, x, y, w, h, radius=0.02, alt=vis.alt)
            d.add_shape(gs, "rect", x, y, w, h, grad=(90, [(0, c["hero_bg"], 16), (45, c["hero_bg"], 46), (100, c["hero_bg"], 94)]))
            ink, mut, acc = c["hero_ink"], c["hero_muted"], c["secondary"]
        pad = 0.3 if big else 0.22
        cy = y + pad
        inner = w - 2 * pad
        if big and not has_media:
            # vertically centre the content block inside tall tiles
            _ts = 30 if (hl and solid) else 28
            _title = str(it.get("title") or "")
            _th = (0.62 + (estimate_lines(_title, _ts, inner, "semibold", "display") - 1) * _ts * 1.2 / 72) if _title else 0.0
            _txt = str(it.get("text") or it.get("desc") or "")
            _bh = (estimate_lines(_txt, 13.6, inner, "regular") * 13.6 * 1.45 / 72) if _txt else 0.0
            _head = ((0.48 + 0.16) if it.get("icon") else 0.3) + (0.68 if it.get("value") not in (None, "") else 0.0)
            _est = _head + _th + (0.02 if _title else 0.0) + _bh
            cy = y + max(pad, (h - _est) / 2)
        num = loc_num(pad2(i + 1, d.fa_digits), d.fa_digits)
        if big and not has_media:
            # quiet accent rule in the big tile (keeps the tile clean, no ghost glyphs)
            d.add_shape(gs, "rect", x + pad, y + h - pad - 0.06, 0.62, 0.06, fill=acc, name="tile-rule")
        icon = it.get("icon")
        if icon and not has_media:
            chip = 0.48 if big else 0.38
            ix = x + pad if not d.rtl else x + w - pad - chip
            chip_bg = hp["chip_bg"] if hl else c["primary_tint"]
            chip_ink = hp["chip_ink"] if hl else c["primary"]
            d.add_shape(gs, "round", ix, cy, chip, chip, fill=chip_bg, radius=0.1)
            d.icon(gs, str(icon), ix + chip * 0.25, cy + chip * 0.25, chip * 0.5, chip_ink)
            cy += chip + 0.16
        elif not has_media:
            d.add_text(gs, x + pad, cy, inner, 0.3, [{"text": num, "size": 12, "weight": "bold", "color": acc, "face": "display", "align": "start", "line": 1.0}], fit=False)
            cy += 0.3
        if it.get("value") not in (None, ""):
            vs = 40 if big else 26
            d.add_text(gs, x + pad, cy, inner, 0.66, [{"text": str(it["value"]), "size": vs, "weight": "extrabold", "color": ink, "face": "display", "align": "start", "line": 1.0}], fit=True, min_scale=0.5)
            cy += 0.68
        title = it.get("title") or ""
        if title:
            ts = (30 if big else 15.2) if has_media or solid else (28 if big else 15.8)
            th = (0.62 + (estimate_lines(str(title), ts, inner, "semibold", "display") - 1) * ts * 1.2 / 72) if big else 0.74
            d.add_text(gs, x + pad, cy, inner, th, [{"text": str(title), "size": ts, "weight": "semibold", "color": ink,
                       "align": "start", "line": 1.2, "face": "display"}], fit=True, min_scale=0.62, name="TileTitle")
            cy += th + 0.02
        txt = str(it.get("text") or it.get("desc") or "")
        if txt and y + h - pad - cy > 0.22:
            d.add_text(gs, x + pad, cy, inner, max(0.22, y + h - pad - cy - (0.18 if big else 0)), [{"text": txt, "size": 13.6 if big else 11.6,
                       "weight": "regular", "color": mut, "alpha": 92, "align": "start", "line": 1.45}], fit=True, min_scale=0.78, name="TileBody")
        d.a(grp, "float", 85, 430)


# --------------------------------------------------------------------------- checklist CTA
def lay_checklist_cta(d, slide, s, idx, total, hero):
    """Full-bleed action slide: headline + checklist rows + commitment bar."""
    c = d.c
    t = _tone(d, s)
    bg, ink, mut, accent = t["bg"], t["ink"], t["muted"], t["accent"]
    _set_bg(slide, bg)
    # oversized icon watermark at reading end
    wm_icon = str(s.get("icon") or "list-checks")
    wm_size = 2.5
    wm_x = (ML + 0.2) if d.rtl else (W - ML - wm_size - 0.2)
    d.icon(slide.shapes, wm_icon, wm_x, 3.9, wm_size, blend_hex(bg, ink, 0.075))
    d.chrome(slide, s, idx, total, hero=True, ink=ink, muted=mut, mark=accent, progress=accent)
    x0 = d.x_start(CW)
    y = 1.18
    if s.get("eyebrow"):
        d.add_shape(slide.shapes, "rect", x0, y + 0.08, 0.42, 0.06, fill=accent)
        d.add_text(slide.shapes, x0, y + 0.22, 8.4, 0.3, [{"text": str(s["eyebrow"]), "size": 11.5, "weight": "semibold", "color": accent, "align": "start", "line": 1.0}], fit=True, min_scale=0.8)
        y += 0.6
    title = str(s.get("title") or "")
    tsize = float(s.get("title_size") or (44 if len(title) <= 44 else 38))
    nl = estimate_lines(title, tsize, CW, "extrabold")
    th = min(1.9, nl * tsize * 1.16 / 72 + 0.12)
    tb = d.add_text(slide.shapes, x0, y, CW, th, [{"text": title, "size": tsize, "weight": "extrabold", "color": ink, "line": 1.16, "face": "display"}], fit=True, min_scale=0.58, name="Title")
    d.a(tb, "float", 50, 520)
    y += th + 0.12
    if s.get("lede"):
        lh = min(0.9, estimate_lines(str(s["lede"]), 13.4, CW * 0.72, "regular") * 13.4 * 1.45 / 72 + 0.08)
        d.add_text(slide.shapes, x0, y, CW * 0.76, lh, [{"text": str(s["lede"]), "size": 13.4, "weight": "regular", "color": mut, "alpha": 90, "line": 1.45}], fit=True, min_scale=0.75)
        y += lh + 0.14
    items = s.get("items") or s.get("steps") or []
    action = s.get("action") or s.get("cta")
    if isinstance(action, str):
        action = {"label": action}
    act_h = 0.76 if action else 0.0
    avail = CONTENT_BOTTOM - y - (act_h + 0.2 if action else 0)
    n = max(1, len(items))
    inner = CW - 0.62
    # size each row from its real text so descriptions never collide with the next title
    req = []
    for it in items:
        itd = it if isinstance(it, dict) else {"title": str(it)}
        tl = estimate_lines(str(itd.get("title") or ""), 16, inner, "semibold")
        txt = str(itd.get("text") or itd.get("desc") or "")
        dl = estimate_lines(txt, 11.8, inner, "regular") if txt else 0
        h = tl * 16 * 1.2 / 72 + (dl * 11.8 * 1.38 / 72 + 0.05 if txt else 0) + 0.14
        req.append(h)
    gap_y = max(0.06, min(0.24, (avail - sum(req)) / max(1, n)))
    if sum(req) + gap_y * (n - 1) > avail:
        gap_y = 0.04
    ry = y
    for i, it in enumerate(items):
        if not isinstance(it, dict):
            it = {"title": str(it)}
        hl = bool(it.get("highlight"))
        circ = 0.42
        tx = x0 if d.rtl else x0 + 0.62
        title = str(it.get("title") or "")
        ttxt = str(it.get("text") or it.get("desc") or "")
        tl = estimate_lines(title, 16, inner, "semibold")
        th_t = tl * 16 * 1.2 / 72
        desc_h = 0.0
        if ttxt:
            desc_h = estimate_lines(ttxt, 11.8, inner, "regular") * 11.8 * 1.38 / 72 + 0.04
        row_h = max(req[i] if i < len(req) else 0.6, th_t + desc_h + 0.12)
        grp = d.group(slide.shapes)
        gs = grp.shapes
        cx = d.x_start(circ)
        d.add_shape(gs, "circle", cx, ry + (th_t - circ) / 2 + 0.02, circ, circ, fill=accent if not hl else ink, line=accent if hl else None, line_w=1.25)
        d.icon(gs, "check", cx + 0.1, ry + (th_t - circ) / 2 + 0.12, 0.22, bg if hl else c["secondary_ink"])
        d.add_text(gs, tx, ry, inner, th_t + 0.04, [{"text": title, "size": 16, "weight": "semibold", "color": ink, "line": 1.15}], fit=True, min_scale=0.72)
        if ttxt:
            d.add_text(gs, tx, ry + th_t + 0.06, inner, max(0.22, desc_h), [{"text": ttxt, "size": 11.8, "weight": "regular", "color": mut, "alpha": 88, "line": 1.35}], fit=True, min_scale=0.7)
        if i < n - 1:
            d.add_shape(gs, "rect", x0, ry + row_h + gap_y / 2, CW, 0.01, fill=ink, alpha=18)
        d.a(grp, "float", 70, 380)
        ry += row_h + gap_y
    if action:
        ay = CONTENT_BOTTOM - act_h
        grp = d.group(slide.shapes)
        gs = grp.shapes
        d.add_shape(gs, "round", x0, ay, CW, act_h, fill=c["secondary"], radius=0.08)
        label = str(action.get("label") or "")
        note = str(action.get("note") or action.get("text") or "")
        lw = min(CW * 0.3, max(1.4, text_width(label, 12.5, "semibold") + 0.5)) if label else 0
        lx = (x0 + CW - 0.26 - lw) if d.rtl else (x0 + 0.26)
        if label:
            d.add_text(gs, lx, ay, lw, act_h, [{"text": label, "size": 12.5, "weight": "bold", "color": c["secondary_ink"], "align": "start", "line": 1.0}], anchor="middle", fit=True, min_scale=0.7)
        nx = x0 + 0.26 if d.rtl else x0 + lw + 0.5
        nw = CW - lw - 0.9
        if note:
            d.add_text(gs, nx, ay, nw, act_h, [{"text": note, "size": 13, "weight": "semibold", "color": c["secondary_ink"], "align": "start", "line": 1.3}], anchor="middle", fit=True, min_scale=0.72)
        d.a(grp, "float", 100, 420)


# --------------------------------------------------------------------------- quote portrait
def lay_quote_portrait(d, slide, s, idx, total, hero):
    """Full-bleed portrait quote: photo/art background + large serif/display quote."""
    c = d.c
    spec = _visual_spec(s) or {"art": s.get("art") or d.art_default, "seed": s.get("seed", 8)}
    vis = d.resolve_visual(spec, W, H, alt=s.get("image_alt") or "")
    d.add_picture(slide.shapes, vis.path, 0, 0, W, H, name="bg", alt=vis.alt, focus=(0.5, float(s.get("focus_y", 0.4))),
                  flip_h=(d.rtl and vis.is_art and not s.get("image")))
    # uniform dark veil keeps busy art/photo from fighting the quote, then a directional scrim
    d.add_shape(slide.shapes, "rect", 0, 0, W, H, fill=c["hero_bg"], alpha=58, name="quote-veil")
    d.scrim(slide, 0, 0, W, H, c["hero_bg"], 180 if d.rtl else 0, [(0, c["hero_bg"], 72), (55, c["hero_bg"], 46), (100, c["hero_bg"], 8)], name="scrim-h")
    d.scrim(slide, 0, H - 2.6, W, 2.6, c["hero_bg"], 90, [(0, c["hero_bg"], 0), (100, c["hero_bg"], 86)], name="scrim-b")
    d.chrome(slide, s, idx, total, hero=True)
    q = str(s.get("quote") or s.get("text") or s.get("title") or "")
    size = float(s.get("quote_size") or (38 if len(q) <= 120 else 32 if len(q) <= 190 else 27))
    tw = CW * 0.82
    qb = d.add_text(slide.shapes, d.x_start(tw), 2.0, tw, 2.9, [{"text": q, "size": size, "weight": "extrabold", "color": c["hero_ink"], "line": 1.42, "face": "display"}], anchor="bottom", fit=True, min_scale=0.55, name="Quote")
    d.a(qb, "float", 60, 560)
    name = str(s.get("name") or s.get("author") or "")
    role = str(s.get("role") or s.get("source") or "")
    if name or role:
        by = 5.45
        d.add_shape(slide.shapes, "rect", d.x_start(0.55), by, 0.55, 0.06, fill=c["secondary"])
        if name:
            d.add_text(slide.shapes, d.x_start(tw), by + 0.16, tw, 0.4, [{"text": name, "size": 17, "weight": "semibold", "color": c["hero_ink"], "align": "start", "line": 1.1}], fit=True, min_scale=0.75)
        if role:
            d.add_text(slide.shapes, d.x_start(tw), by + 0.58, tw, 0.36, [{"text": role, "size": 12, "weight": "regular", "color": c["hero_muted"], "align": "start", "line": 1.3, "alpha": 92}], fit=True, min_scale=0.75)


EDITORIAL_LAYOUTS = {
    "manifesto": lay_manifesto,
    "magazine_split": lay_magazine_split,
    "section_fullbleed": lay_section_fullbleed,
    "metric_wall": lay_metric_wall,
    "process_strip": lay_process_strip,
    "annotated_image": lay_annotated_image,
    "bento_mixed": lay_bento_mixed,
    "checklist_cta": lay_checklist_cta,
    "quote_portrait": lay_quote_portrait,
}
