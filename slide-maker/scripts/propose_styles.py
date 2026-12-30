#!/usr/bin/env python3
"""Propose 3 visual directions for a deck BEFORE the full build (style gate 2.0).

Given a short brief (title, subtitle, kind, language), this script:
  1. picks 3 visually distinct themes that fit the brief's domain (spread across
     editorial, warm, cool, organic and dark families),
  2. builds ``style_proposals.pptx`` with **3 slides per option**: a cover, an
     interior ``cards`` sample and a full-bleed ``manifesto`` sample — all with the
     real layouts and the real theme tokens;
  3. generates one moodboard per option (art panel + colour cards + type specimen),
  4. renders the deck with real PowerPoint and composes ``style_proposals.png``:
     three comparison columns (moodboard, 3 slide thumbnails, palette, rationale),
  5. writes ``proposals.json`` describing every option (including Persian rationale).

Usage
-----
    python propose_styles.py --brief brief.json --out-dir proposals/
    python propose_styles.py --title "برنامه تحول دیجیتال" --subtitle "نقشه راه ۱۴۰۵" --kind business --language fa
    python propose_styles.py --brief brief.json --themes terracotta,swiss-red,ink-chartreuse
"""
from __future__ import annotations

import argparse
import json
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from deckkit import THEMES, Deck, hx  # noqa: E402
import render_qa  # noqa: E402

# Each kind maps to themes from *different* visual families so the three proposals
# never look like variations of one palette. New 2026 themes come first.
KIND_THEMES = {
    "business": ["terracotta", "swiss-red", "nordic-fjord"],
    "corporate": ["nordic-fjord", "swiss-red", "mono-news"],
    "startup": ["ink-chartreuse", "nordic-fjord", "terracotta"],
    "pitch": ["ink-chartreuse", "night-plum", "swiss-red"],
    "academic": ["nordic-fjord", "terracotta", "mono-news"],
    "research": ["nordic-fjord", "olive-clay", "mono-news"],
    "education": ["terracotta", "nordic-fjord", "olive-clay"],
    "creative": ["terracotta", "night-plum", "ink-chartreuse"],
    "design": ["swiss-red", "terracotta", "night-plum"],
    "marketing": ["terracotta", "night-plum", "swiss-red"],
    "tech": ["ink-chartreuse", "night-plum", "nordic-fjord"],
    "ai": ["night-plum", "ink-chartreuse", "nordic-fjord"],
    "finance": ["nordic-fjord", "mono-news", "night-plum"],
    "luxury": ["night-plum", "terracotta", "mono-news"],
    "personal": ["olive-clay", "terracotta", "swiss-red"],
    "default": ["terracotta", "swiss-red", "ink-chartreuse"],
}

# Preferred fallback order: new themes first, then the legacy set.
THEME_ORDER = [
    "terracotta", "swiss-red", "ink-chartreuse", "nordic-fjord", "olive-clay", "mono-news", "night-plum",
    "coral-editorial", "paper-vermilion", "sage-paper", "blue-swiss", "saffron-teal", "mono-amber",
    "midnight-gold", "emerald-night", "violet-future",
]

KIND_FA = {
    "business": "کسب‌وکار", "corporate": "سازمانی", "startup": "استارتاپ", "pitch": "ارائه سرمایه",
    "academic": "دانشگاهی", "research": "پژوهشی", "education": "آموزشی", "creative": "خلاقانه",
    "design": "طراحی", "marketing": "بازاریابی", "tech": "فناوری", "ai": "هوش مصنوعی",
    "finance": "مالی", "luxury": "لوکس", "personal": "شخصی", "default": "عمومی",
}

SWATCH_KEYS = [
    ("bg", "bg"), ("surface", "surface"), ("primary", "primary"),
    ("secondary", "accent"), ("accent", "support"), ("hero_bg", "dark"),
]


def pick_themes(kind: str, count: int, exclude: list[str] | None = None) -> list[str]:
    """Pick ``count`` themes for a deck kind, maximising family diversity.

    Order: the kind's curated picks → new themes from unseen families → remaining
    new themes → legacy themes. Optional ``exclude`` keys are demoted to the end.
    """
    kind = (kind or "default").lower()
    base = [k for k in KIND_THEMES.get(kind, KIND_THEMES["default"]) if k in THEMES]
    seen_fams = {THEMES[k].get("family", "") for k in base}
    rest_new = [k for k in THEME_ORDER if k in THEMES and k not in base]
    rest_new.sort(key=lambda k: (THEMES[k].get("family", "") in seen_fams, THEME_ORDER.index(k)))
    rest = rest_new + [k for k in THEMES if k not in base and k not in rest_new]
    keys = base + rest
    if exclude:
        keys = [k for k in keys if k not in exclude] + [k for k in keys if k in exclude]
    out: list[str] = []
    for k in keys:
        if k not in out:
            out.append(k)
    return out[:max(1, min(count, len(THEMES)))]


def _first_line(text: str) -> str:
    return str(text or "").split("\n")[0].strip()


def _fa_index(i: int) -> str:
    return str(i + 1).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


def _sample_copy(fa: bool, theme_key: str, index: int) -> dict:
    """Generic but realistic sample slides so a proposal shows real layout craft."""
    t = THEMES[theme_key]
    if fa:
        return {
            "cover": {
                "eyebrow": f"گزینه {_fa_index(index)} • {t.get('name_fa') or t['name_en']}",
            },
            "cards": {
                "layout": "cards", "header": "split",
                "eyebrow": "نمونهٔ اسلاید داخلی • کارت‌ها",
                "title": "سه اصل برای ارائهٔ شما",
                "lede": "همین محتوا، سه جهت بصری کاملاً متفاوت؛ رنگ، تایپوگرافی و ترکیب‌بندی را بسنجید.",
                "items": [
                    {"icon": "target", "title": "پیام روشن",
                     "text": "هر اسلاید یک ایدهٔ اصلی دارد و بقیهٔ جزئیات پشتیبان همان ایده‌اند."},
                    {"icon": "layers", "title": "ساختار قابل‌اسکن", "highlight": True,
                     "text": "سلسله‌مراتب، چشم مخاطب را از عنوان به جزئیات هدایت می‌کند."},
                    {"icon": "sparkles", "title": "لحن به‌یادماندنی", "highlight": True, "solid": True,
                     "text": "رنگ و تایپوگرافی در خدمت محتوا هستند، نه جایگزین آن."},
                ],
            },
            "manifesto": {
                "layout": "manifesto", "tone": "dark",
                "eyebrow": "نمونهٔ اسلاید داخلی • بیانیه",
                "text": "هر اسلاید باید یک ایده را نفس بکشد؛ نه ده ایده را در خود جا دهد.",
                "number": "۰۲",
            },
        }
    return {
        "cover": {
            "eyebrow": f"Option {index + 1} • {t['name_en']}",
        },
        "cards": {
            "layout": "cards", "header": "split",
            "eyebrow": "Interior sample • cards",
            "title": "Three principles for your deck",
            "lede": "Same content, three distinct visual directions — judge colour, typography and composition.",
            "items": [
                {"icon": "target", "title": "One clear message",
                 "text": "Every slide carries a single main idea; everything else supports it."},
                {"icon": "layers", "title": "Scannable structure", "highlight": True,
                 "text": "Hierarchy guides the eye from the headline to the supporting detail."},
                {"icon": "sparkles", "title": "A memorable tone", "highlight": True, "solid": True,
                 "text": "Colour and type serve the content instead of competing with it."},
            ],
        },
        "manifesto": {
            "layout": "manifesto", "tone": "dark",
            "eyebrow": "Interior sample • manifesto",
            "text": "A slide should breathe one idea — not squeeze in ten.",
            "number": "02",
        },
    }


def build_proposal_deck(brief: dict, themes: list[str], out_pptx: Path) -> dict:
    lang = (brief.get("language") or "fa").lower()
    fa = lang == "fa"
    kind = (brief.get("kind") or "default").lower()
    title = brief.get("title") or ("عنوان ارائه شما" if fa else "Your presentation title")
    subtitle = brief.get("subtitle") or (
        "یک ارائهٔ حرفه‌ای، خوانا و به‌یادماندنی؛ همین محتوا در سه سبک متفاوت."
        if fa else "A polished, readable, memorable deck — the same content in three visual directions."
    )
    brand = brief.get("brand") or ({"name": "پیش‌نمایش سبک"} if fa else {"name": "Style preview"})
    brand_name = brand.get("name") if isinstance(brand, dict) else str(brand)
    meta = brief.get("meta") or (
        [{"label": "سبک پیشنهادی", "value": "۳ گزینه"}, {"label": "نوع ارائه", "value": KIND_FA.get(kind, "عمومی")}]
        if fa else [{"label": "Options", "value": "3 directions"}, {"label": "Deck kind", "value": kind}]
    )
    slides: list[dict] = []
    for i, key in enumerate(themes):
        sample = _sample_copy(fa, key, i)
        cover = {
            "layout": "cover",
            "theme": key,
            "title": title,
            "subtitle": subtitle,
            "meta": meta,
            **sample["cover"],
        }
        cards = dict(sample["cards"], theme=key)
        manifesto = dict(sample["manifesto"], theme=key)
        slides.extend([cover, cards, manifesto])
    spec = {
        "meta": {"title": "Style proposals — " + _first_line(title), "theme": themes[0], "language": lang,
                 "direction": "rtl" if fa else "ltr", "morph": False, "motion": True},
        "brand": {"name": brand_name},
        "slides": slides,
    }
    report = Deck(spec, base_dir=brief.get("_base_dir"), motion_on=True).build(out_pptx)
    return {"spec": spec, "report": report}


# --------------------------------------------------------------------------- fonts in Pillow
def _pil_font(size: int, bold: bool = False, family: str = "sans"):
    from PIL import ImageFont
    font_dir = HERE.parent / "assets" / "fonts"
    if family == "serif":
        cand = [font_dir / ("FrauncesDisplay-Bold.ttf" if bold else "FrauncesDisplay-Regular.ttf")]
    else:
        cand = [font_dir / ("Poppins-Bold.ttf" if bold else "Poppins-Regular.ttf")]
    cand += [Path("segoeuib.ttf" if bold else "segoeui.ttf"), Path("arialbd.ttf" if bold else "arial.ttf"), Path("DejaVuSans.ttf")]
    for c in cand:
        try:
            return ImageFont.truetype(str(c), size)
        except Exception:
            continue
    return ImageFont.load_default()


def _wrap(draw, text: str, font, max_w: int) -> list[str]:
    words = str(text or "").split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:4]


# --------------------------------------------------------------------------- moodboard per theme
def _moodboard(theme_key: str, out_png: Path) -> Path:
    """Option moodboard: art panel + colour cards (with hex) + type specimen."""
    from PIL import Image, ImageDraw
    import art

    t = THEMES[theme_key]
    c = t["colors"]
    W, H = 1600, 460
    img = Image.new("RGB", (W, H), "#" + hx(c["surface"]))
    d = ImageDraw.Draw(img)
    # left: real art sample of the theme
    try:
        cols = [hx(v) for v in c.get("art_colors", [c["hero_bg"], c["primary"], c["secondary"], c["ink"], c["bg"]])]
        ap = art.generate(t.get("art", "paper"), cols, w=920, h=920, seed=7)
        art_img = Image.open(ap).convert("RGB").resize((460, 460), Image.LANCZOS)
        img.paste(art_img, (0, 0))
    except Exception:
        d.rectangle([0, 0, 460, H], fill="#" + hx(c["primary"]))
    # right: name, mood (Latin), colour cards, type specimen
    x0 = 500
    ink = "#" + hx(c["ink"])
    muted = "#" + hx(c["muted"])
    f_name = _pil_font(34, True)
    f_small = _pil_font(17)
    f_hex = _pil_font(15)
    f_aa = _pil_font(84, True, "serif")
    f_aa_fa = _pil_font(64, True)
    d.text((x0, 26), f"{t['name_en']}  ·  {theme_key}", fill=ink, font=f_name)
    d.text((x0, 72), f"{t.get('art', 'paper')} art  ·  {'dark slides' if t.get('dark_slides') else 'light slides'}  ·  family: {t.get('family', '-')}",
           fill=muted, font=f_small)
    y = 110
    sx = x0
    for key, label in SWATCH_KEYS:
        col = "#" + hx(c[key])
        d.rounded_rectangle([sx, y, sx + 160, y + 92], radius=10, fill=col, outline="#C9C4B8")
        d.text((sx + 4, y + 98), label, fill=muted, font=f_hex)
        d.text((sx + 4, y + 116), "#" + hx(c[key]), fill=muted, font=f_hex)
        sx += 174
    # type specimen + palette ratio bar
    ty = 262
    d.text((x0, ty), "Aa", fill=ink, font=f_aa)
    d.text((x0 + 150, ty + 14), "Aa", fill="#" + hx(c["primary"]), font=f_aa_fa)
    d.text((x0 + 150, ty + 86), "Display / body pairing", fill=muted, font=f_hex)
    bx = x0 + 420
    d.rounded_rectangle([bx, ty + 8, W - 50, ty + 46], radius=8, fill="#" + hx(c["bg"]), outline="#C9C4B8")
    n_seg = 5
    widths = [0.30, 0.20, 0.16, 0.14, 0.20]
    cols_bar = [c["bg"], c["primary"], c["secondary"], c["accent"], c["hero_bg"]]
    cur = bx
    for wfrac, col in zip(widths, cols_bar):
        wseg = (W - 50 - bx) * wfrac
        d.rounded_rectangle([cur, ty + 8, cur + wseg, ty + 46], radius=6, fill="#" + hx(col))
        cur += wseg
    mood_lines = _wrap(d, t.get("mood_en") or "", _pil_font(20), W - 50 - bx)
    for k, line in enumerate(mood_lines[:3]):
        d.text((bx, ty + 62 + k * 28), line, fill=muted, font=_pil_font(20))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


# --------------------------------------------------------------------------- fallback card (no PowerPoint)
def _swatch_cards(themes: list[str], out_png: Path, lang: str = "fa", cols: int = 3, moodboards: dict | None = None) -> Path:
    from PIL import Image, ImageDraw
    cw, ch, pad, gap = 680, 520, 28, 22
    rows = (len(themes) + cols - 1) // cols
    img = Image.new("RGB", (pad * 2 + cols * cw + (cols - 1) * gap, pad * 2 + rows * ch + (rows - 1) * gap), "#E9E6DF")
    d = ImageDraw.Draw(img)
    f_big, f_mid, f_small = _pil_font(30, True), _pil_font(18), _pil_font(15)
    for i, key in enumerate(themes):
        t = THEMES[key]
        c = t["colors"]
        x = pad + (i % cols) * (cw + gap)
        y = pad + (i // cols) * (ch + gap)
        d.rectangle([x, y, x + cw, y + ch], fill="#" + hx(c["bg"]))
        if moodboards and key in moodboards and Path(moodboards[key]).exists():
            mb = Image.open(moodboards[key]).convert("RGB").resize((cw, int(cw * 460 / 1600)), Image.LANCZOS)
            img.paste(mb, (x, y))
        else:
            palette = [hx(v) for v in c.get("art_colors", [c["primary"], c["secondary"]])]
            band_h = 180
            for bx in range(cw):
                tt = bx / max(1, cw - 1)
                col = palette[min(len(palette) - 1, int(tt * len(palette)))]
                d.line([(x + bx, y), (x + bx, y + band_h)], fill="#" + col)
        yy = y + 220
        d.text((x + 20, yy), f"{i + 1}. {key}", fill="#" + hx(c["ink"]), font=f_big)
        d.text((x + 20, yy + 42), f"{t['name_en']} - {t.get('use_en', '')}"[:70], fill="#" + hx(c["muted"]), font=f_mid)
        for k, line in enumerate(_wrap(d, t.get("mood_en") or "", f_small, cw - 40)[:2]):
            d.text((x + 20, yy + 76 + k * 22), line, fill="#" + hx(c["muted"]), font=f_small)
        sx = x + 20
        for k, _label in SWATCH_KEYS:
            d.rounded_rectangle([sx, yy + 140, sx + 62, yy + 170], radius=8, fill="#" + hx(c[k]), outline="#B9B4A8")
            d.text((sx, yy + 176), "#" + hx(c[k]), fill="#" + hx(c["muted"]), font=_pil_font(13))
            sx += 102
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


# --------------------------------------------------------------------------- comparison sheet
def _compose_sheet(pngs: list[Path], themes: list[str], out_png: Path, lang: str = "fa",
                   per_theme: int = 3, moodboards: dict | None = None) -> Path:
    """One column per option: moodboard, cover + 2 interior slides, palette, rationale."""
    from PIL import Image, ImageDraw
    thumbs = [Image.open(p).convert("RGB") for p in pngs]
    if not thumbs:
        raise ValueError("no rendered pages")
    per = max(1, per_theme)
    n_opts = min(len(themes), (len(thumbs) + per - 1) // per)
    pad, gap = 34, 26
    colw = 720
    aspect = thumbs[0].height / thumbs[0].width
    cover_w = colw
    cover_h = int(round(cover_w * aspect))
    inner_gap = 16
    inner_w = (colw - inner_gap) // 2
    inner_h = int(round(inner_w * aspect))
    mb_h = int(round(colw * 460 / 1600))
    cap_h = 250
    colh = mb_h + 14 + cover_h + 12 + (inner_h + 14 if per > 2 else 0) + (inner_h + 14 if per > 3 else 0) + cap_h
    sw = pad * 2 + n_opts * colw + (n_opts - 1) * gap
    sh = pad * 2 + colh
    sheet = Image.new("RGB", (sw, sh), "#EDEAE3")
    d = ImageDraw.Draw(sheet)
    f_name = _pil_font(27, True)
    f_sub = _pil_font(15)
    f_body = _pil_font(16)
    f_small = _pil_font(13.5)

    for i, key in enumerate(themes[:n_opts]):
        t = THEMES[key]
        c = t["colors"]
        x = pad + i * colw
        y = pad
        ink, muted = "#" + hx(c["ink"]), "#" + hx(c["muted"])
        # column background card in paper tone so captions stay readable
        d.rounded_rectangle([x - 12, y - 12, x + colw + 12, y + colh + 8], radius=10, fill="#F7F5F0", outline="#CFCABF")
        # 1. moodboard strip
        if moodboards and key in moodboards and Path(moodboards[key]).exists():
            mb = Image.open(moodboards[key]).convert("RGB").resize((colw, mb_h), Image.LANCZOS)
            sheet.paste(mb, (x, y))
        else:
            palette = [hx(v) for v in c.get("art_colors", [c["primary"], c["secondary"]])]
            for bx in range(0, colw, 4):
                col = palette[min(len(palette) - 1, int((bx / colw) * len(palette)))]
                d.rectangle([x + bx, y, x + bx + 4, y + mb_h], fill="#" + col)
        y += mb_h + 14
        # 2. three real slide thumbnails for this option
        base = i * per
        imgs = thumbs[base:base + per]
        for k, im in enumerate(imgs):
            if k == 0:
                tw, th, px, py = cover_w, cover_h, x, y
            elif k == 1:
                tw, th, px, py = inner_w, inner_h, x, y + cover_h + 12
            else:
                tw, th = inner_w, inner_h
                px, py = x + inner_w + inner_gap, y + cover_h + 12
            if im.size != (tw, th):
                im = im.resize((tw, th), Image.LANCZOS)
            d.rectangle([px - 2, py - 2, px + tw + 2, py + th + 2], fill="#C4BFB3")
            sheet.paste(im, (px, py))
        y += cover_h + 12 + inner_h + 16
        # 3. caption + palette + rationale (Latin script on purpose: Pillow has no Arabic shaping here)
        d.text((x, y), f"{i + 1}. {t['name_en']}  ·  {key}", fill="#1B1B1A", font=f_name)
        y += 38
        use = t.get("use_en") or ""
        for line in _wrap(d, "Best for: " + use, f_sub, colw - 10)[:1]:
            d.text((x, y), line, fill="#4E4B45", font=f_sub)
        y += 24
        mood = t.get("mood_en") or ""
        for line in _wrap(d, mood, f_body, colw - 10)[:2]:
            d.text((x, y), line, fill="#2E2C28", font=f_body)
            y += 22
        y += 8
        sx = x
        for k, label in SWATCH_KEYS:
            d.rounded_rectangle([sx, y, sx + 58, y + 26], radius=6, fill="#" + hx(c[k]), outline="#B9B4A8")
            d.text((sx + 64, y + 4), "#" + hx(c[k]), fill="#55524C", font=f_small)
            sx += 118
        y += 36
        meta_txt = f"art: {t.get('art', 'paper')}  ·  {'dark' if t.get('dark_slides') else 'light'} slides  ·  family: {t.get('family', '-')}"
        d.text((x, y), meta_txt, fill="#6B675F", font=f_small)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    return out_png


def _rationale(theme_key: str, kind: str, fa: bool) -> tuple[str, str]:
    t = THEMES[theme_key]
    if fa:
        r = f"{t.get('mood_fa')}. مناسب برای {t.get('use_fa', KIND_FA.get(kind, 'همین ارائه'))}."
        return r, t.get("mood_en", "")
    return t.get("mood_en", ""), t.get("mood_fa", "")


def propose(brief: dict, out_dir: str | Path, *, count: int = 3, themes: list[str] | None = None,
            render: bool = True) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    base = Path(brief.get("_brief_path", ".")).resolve().parent if brief.get("_base_dir") is None else None
    if base is not None:
        brief = {**brief, "_base_dir": str(base)}
    kind = (brief.get("kind") or "default").lower()
    lang = (brief.get("language") or "fa").lower()
    fa = lang == "fa"
    keys = themes or pick_themes(kind, count)
    keys = [k for k in keys if k in THEMES]
    per_theme = 3
    pptx = out_dir / "style_proposals.pptx"
    built = build_proposal_deck(brief, keys, pptx)

    moodboards: dict[str, str] = {}
    for k in keys:
        try:
            mb = _moodboard(k, out_dir / f"moodboard_{k}.png")
            moodboards[k] = str(mb.resolve())
        except Exception:
            pass

    result = {
        "pptx": str(pptx.resolve()),
        "themes": keys,
        "slides_per_theme": per_theme,
        "moodboards": moodboards,
        "options": [],
        "sheet": None,
        "rendered_with_powerpoint": False,
        "fallback_png": None,
    }
    for i, k in enumerate(keys):
        t = THEMES[k]
        r_fa, r_en = _rationale(k, kind, fa)
        result["options"].append({
            "index": i + 1, "theme": k, "name_en": t["name_en"], "name_fa": t.get("name_fa"),
            "family": t.get("family"), "mood_fa": t.get("mood_fa"), "mood_en": t.get("mood_en"),
            "use_fa": t.get("use_fa"), "use_en": t.get("use_en"), "rationale_fa": r_fa, "rationale_en": r_en,
            "art": t.get("art"), "flat": bool(t.get("flat")), "dark_slides": bool(t.get("dark_slides")),
            "moodboard": moodboards.get(k),
            "palette": {ck: "#" + hx(t["colors"][ck]) for ck in ("bg", "surface", "ink", "primary", "secondary", "accent", "hero_bg", "highlight_bg")},
        })

    sheet = None
    if render:
        pdf = out_dir / "style_proposals.pdf"
        try:
            info = render_qa.export_with_powerpoint(pptx, pdf, out_dir / "style_proposals.inspect.json")
            if info is not None:
                pngs = render_qa.rasterize(pdf, out_dir / "pages", dpi=110, prefix="option")
                if pngs:
                    sheet = _compose_sheet(pngs, keys, out_dir / "style_proposals.png", lang=lang,
                                           per_theme=per_theme, moodboards=moodboards)
                    result["rendered_with_powerpoint"] = True
        except Exception as exc:  # graceful: still give the user a palette comparison
            result["render_error"] = str(exc)[:300]
    if sheet is None:
        sheet = _swatch_cards(keys, out_dir / "style_proposals.png", lang=lang, cols=min(3, len(keys)), moodboards=moodboards)
        result["fallback_png"] = True
    result["sheet"] = str(sheet.resolve())
    (out_dir / "proposals.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description="Build 3 visual style proposals (pptx + comparison sheet) from a short brief.")
    ap.add_argument("--brief", help="brief JSON: {title, subtitle, kind, language, brand, meta}")
    ap.add_argument("--title")
    ap.add_argument("--subtitle")
    # NOTE: defaults are None on purpose - a truthy CLI default would overwrite the
    # kind/language that came from --brief.
    ap.add_argument("--kind", default=None, help="education|business|startup|pitch|academic|creative|tech|finance|luxury|personal|default")
    ap.add_argument("--language", default=None, help="fa|en (default: from brief, else fa)")
    ap.add_argument("--themes", help="comma separated theme keys (overrides --kind mapping)")
    ap.add_argument("--count", type=int, default=3)
    ap.add_argument("--out-dir", default="style_proposals")
    ap.add_argument("--no-render", action="store_true", help="skip PowerPoint rendering (palette cards only)")
    ap.add_argument("--list-kinds", action="store_true")
    args = ap.parse_args()
    if args.list_kinds:
        for k, v in KIND_THEMES.items():
            print(f"{k:10s} -> {', '.join(v)}")
        return 0
    brief: dict = {}
    if args.brief:
        p = Path(args.brief)
        brief = json.loads(p.read_text(encoding="utf8"))
        brief["_base_dir"] = str(p.resolve().parent)
    if args.title:
        brief["title"] = args.title
    if args.subtitle:
        brief["subtitle"] = args.subtitle
    if args.kind:
        brief["kind"] = args.kind
    elif not brief.get("kind"):
        brief["kind"] = "default"
    if args.language:
        brief["language"] = args.language
    elif not brief.get("language"):
        brief["language"] = "fa"
    themes = [t.strip() for t in args.themes.split(",") if t.strip()] if args.themes else None
    res = propose(brief, args.out_dir, count=args.count, themes=themes, render=not args.no_render)
    print("Style proposals:")
    for o in res["options"]:
        print(f"  {o['index']}. {o['theme']:15s} {o['name_en']:18s} family={o.get('family')} art={o['art']} dark={o['dark_slides']}")
    print(f"PPTX : {res['pptx']}")
    print(f"SHEET: {res['sheet']}" + ("  (palette fallback, no PowerPoint)" if res["fallback_png"] else "  (rendered with PowerPoint)"))
    print(f"JSON : {Path(res['pptx']).with_name('proposals.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
