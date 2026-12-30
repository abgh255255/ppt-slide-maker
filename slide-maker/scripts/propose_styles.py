#!/usr/bin/env python3
"""Propose 3 visual directions for a deck BEFORE the full build.

Given a short brief (title, subtitle, kind, language), this script:
  1. picks 3 theme presets that fit the brief's domain,
  2. builds ``style_proposals.pptx`` (one cover slide per theme, same content),
  3. renders it with real PowerPoint and composes ``style_proposals.png``: a
     labeled comparison sheet with the theme name, mood and palette swatches,
  4. writes ``proposals.json`` describing every option.

Usage
-----
    python propose_styles.py --brief brief.json --out-dir proposals/
    python propose_styles.py --title "برنامه تحول دیجیتال" --subtitle "نقشه راه ۱۴۰۵" --kind business --language fa
    python propose_styles.py --brief brief.json --themes saffron-teal,blue-swiss,midnight-gold
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from deckkit import THEMES, Deck, hx  # noqa: E402
import render_qa  # noqa: E402

KIND_THEMES = {
    "business": ["saffron-teal", "blue-swiss", "midnight-gold"],
    "corporate": ["saffron-teal", "blue-swiss", "midnight-gold"],
    "startup": ["saffron-teal", "violet-future", "midnight-gold"],
    "pitch": ["midnight-gold", "violet-future", "saffron-teal"],
    "academic": ["sage-paper", "blue-swiss", "mono-amber"],
    "research": ["sage-paper", "blue-swiss", "mono-amber"],
    "education": ["sage-paper", "coral-editorial", "blue-swiss"],
    "creative": ["coral-editorial", "violet-future", "sage-paper"],
    "design": ["coral-editorial", "mono-amber", "midnight-gold"],
    "marketing": ["coral-editorial", "saffron-teal", "midnight-gold"],
    "tech": ["violet-future", "emerald-night", "saffron-teal"],
    "ai": ["violet-future", "emerald-night", "blue-swiss"],
    "finance": ["midnight-gold", "blue-swiss", "saffron-teal"],
    "luxury": ["midnight-gold", "emerald-night", "mono-amber"],
    "personal": ["coral-editorial", "sage-paper", "violet-future"],
    "default": ["saffron-teal", "midnight-gold", "coral-editorial"],
}

KIND_FA = {
    "business": "کسب‌وکار", "corporate": "سازمانی", "startup": "استارتاپ", "pitch": "ارائه سرمایه",
    "academic": "دانشگاهی", "research": "پژوهشی", "education": "آموزشی", "creative": "خلاقانه",
    "design": "طراحی", "marketing": "بازاریابی", "tech": "فناوری", "ai": "هوش مصنوعی",
    "finance": "مالی", "luxury": "لوکس", "personal": "شخصی", "default": "عمومی",
}

SWATCH_KEYS = [("hero_bg", "پس‌زمینه"), ("primary", "اصلی"), ("secondary", "تأکیدی"), ("accent", "لهجه"), ("surface", "سطح")]


def pick_themes(kind: str, count: int) -> list[str]:
    keys = list(KIND_THEMES.get((kind or "default").lower(), KIND_THEMES["default"]))
    for extra in ("saffron-teal", "midnight-gold", "coral-editorial", "sage-paper", "violet-future", "blue-swiss"):
        if extra not in keys:
            keys.append(extra)
    return keys[:max(1, min(count, len(THEMES)))]


def _first_line(text: str) -> str:
    return str(text or "").split("\n")[0].strip()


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
    slides = []
    for i, key in enumerate(themes):
        t = THEMES[key]
        slides.append({
            "layout": "cover",
            "theme": key,
            "eyebrow": f"گزینه {['۱', '۲', '۳', '۴', '۵'][i]} • {t.get('name_fa') or t['name_en']}" if fa
                       else f"Option {i + 1} • {t['name_en']}",
            "title": title,
            "subtitle": subtitle,
            "meta": meta,
            "eyebrow_small": True,
        })
    spec = {
        "meta": {"title": "Style proposals — " + _first_line(title), "theme": themes[0], "language": lang,
                 "direction": "rtl" if fa else "ltr", "morph": False, "motion": True},
        "brand": {"name": brand_name},
        "slides": slides,
    }
    report = Deck(spec, base_dir=brief.get("_base_dir"), motion_on=True).build(out_pptx)
    return {"spec": spec, "report": report}


# --------------------------------------------------------------------------- fallback card (no PowerPoint)
def _pil_font(size: int, bold: bool = False):
    from PIL import ImageFont
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), ("arialbd.ttf" if bold else "arial.ttf"), "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _swatch_cards(themes: list[str], out_png: Path, lang: str = "fa", cols: int = 3) -> Path:
    from PIL import Image, ImageDraw
    cw, ch, pad, gap = 640, 430, 28, 22
    rows = (len(themes) + cols - 1) // cols
    img = Image.new("RGB", (pad * 2 + cols * cw + (cols - 1) * gap, pad * 2 + rows * ch + (rows - 1) * gap), "#E9E6DF")
    d = ImageDraw.Draw(img)
    f_big, f_mid, f_small = _pil_font(30, True), _pil_font(18), _pil_font(15)
    for i, key in enumerate(themes):
        t = THEMES[key]
        c = t["colors"]
        x = pad + (i % cols) * (cw + gap)
        y = pad + (i // cols) * (ch + gap)
        palette = [hx(v) for v in c.get("art_colors", [c["primary"], c["secondary"]])]
        # themed preview: gradient-like band built from art colors + ui chips
        band_h = 190
        for bx in range(cw):
            tt = bx / max(1, cw - 1)
            i0 = min(len(palette) - 1, int(tt * len(palette)))
            col = palette[i0]
            d.line([(x + bx, y), (x + bx, y + band_h)], fill="#" + col)
        d.rectangle([x, y + band_h - 4, x + cw, y + band_h + 140], fill="#" + hx(c["bg"]))
        # mock title lines in ink
        ink = "#" + hx(c["ink"])
        d.rounded_rectangle([x + cw - 300, y + band_h + 28, x + cw - 40, y + band_h + 58], radius=8, fill=ink)
        d.rounded_rectangle([x + cw - 380, y + band_h + 74, x + cw - 40, y + band_h + 96], radius=6, fill="#" + hx(c["muted"]))
        # accents: mark + button using theme primary / secondary
        d.rounded_rectangle([x + cw - 96, y + 26, x + cw - 44, y + 78], radius=12, fill="#" + hx(c["secondary"]))
        d.rounded_rectangle([x + 44, y + band_h + 76, x + 204, y + band_h + 118], radius=21, fill="#" + hx(c["primary"]))
        d.rectangle([x, y, x + cw - 1, y + ch - 1], outline="#C9C4B8")
        # caption
        cy = y + band_h + 152
        d.text((x + 20, cy), f"{i + 1}. {key}", fill="#1B1B1A", font=f_big)
        d.text((x + 20, cy + 42), f"{t['name_en']} - {t.get('use_en', '')}"[:64], fill="#55524C", font=f_mid)
        # swatches
        sx = x + 20
        for k, label in SWATCH_KEYS:
            d.rounded_rectangle([sx, cy + 82, sx + 62, cy + 112], radius=8, fill="#" + hx(c[k]), outline="#B9B4A8")
            d.text((sx, cy + 118), "#" + hx(c[k]), fill="#55524C", font=f_small)
            sx += 86
        d.text((x + 20, cy + 148), f"art: {t.get('art', 'mesh')} · dark slides: {bool(t.get('dark_slides'))}", fill="#75716A", font=f_small)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


# --------------------------------------------------------------------------- comparison sheet
def _compose_sheet(pngs: list[Path], themes: list[str], out_png: Path, lang: str = "fa") -> Path:
    from PIL import Image, ImageDraw
    thumbs = [Image.open(p).convert("RGB") for p in pngs]
    tw = 980
    th = int(round(tw * thumbs[0].height / thumbs[0].width))
    pad, gap, cap_h = 34, 28, 150
    cols = 1 if len(thumbs) == 1 else (2 if len(thumbs) == 2 else 3)
    if cols == 3:
        tw = 760
        th = int(round(tw * thumbs[0].height / thumbs[0].width))
    rows = (len(thumbs) + cols - 1) // cols
    sw = pad * 2 + cols * tw + (cols - 1) * gap
    sh = pad * 2 + rows * (th + cap_h) + (rows - 1) * gap
    sheet = Image.new("RGB", (sw, sh), "#EDEAE3")
    d = ImageDraw.Draw(sheet)
    f_big, f_use, f_small = _pil_font(25, True), _pil_font(15), _pil_font(14)
    for i, (img, key) in enumerate(zip(thumbs, themes)):
        t = THEMES[key]
        c = t["colors"]
        x = pad + (i % cols) * (tw + gap)
        y = pad + (i // cols) * (th + cap_h + gap)
        if img.size != (tw, th):
            img = img.resize((tw, th), Image.LANCZOS)
        d.rectangle([x - 3, y - 3, x + tw + 3, y + th + 3], fill="#C4BFB3")
        sheet.paste(img, (x, y))
        # caption band
        by = y + th + 10
        d.text((x + 2, by), f"{i + 1}. {t['name_en']}  ·  {key}", fill="#1B1B1A", font=f_big)
        # NOTE: captions are Latin-script on purpose - Pillow cannot shape Arabic script
        # without libraqm, and garbled labels would be worse than English ones.
        sub = t.get("use_en") or ""
        if sub:
            d.text((x + 2, by + 34), sub, fill="#4E4B45", font=f_use)
        sx = x + 2
        for k, _label in SWATCH_KEYS:
            d.rounded_rectangle([sx, by + 70, sx + 50, by + 96], radius=7, fill="#" + hx(c[k]), outline="#B9B4A8")
            d.text((sx, by + 101), "#" + hx(c[k]), fill="#55524C", font=f_small)
            sx += 88
        d.text((x + 2 + 5 * 88 + 10, by + 76), f"art: {t.get('art', 'mesh')}  ·  dark slides: {bool(t.get('dark_slides'))}", fill="#6B675F", font=f_small)
        mood = (t.get("mood_en") or "").split(" - ")[0]
        if mood:
            d.text((x + 2 + 5 * 88 + 10, by + 96), mood[:44], fill="#6B675F", font=f_small)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    return out_png


def propose(brief: dict, out_dir: str | Path, *, count: int = 3, themes: list[str] | None = None,
            render: bool = True) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    base = Path(brief.get("_brief_path", ".")).resolve().parent if brief.get("_base_dir") is None else None
    if base is not None:
        brief = {**brief, "_base_dir": str(base)}
    keys = themes or pick_themes(brief.get("kind", "default"), count)
    keys = [k for k in keys if k in THEMES]
    pptx = out_dir / "style_proposals.pptx"
    built = build_proposal_deck(brief, keys, pptx)
    result = {
        "pptx": str(pptx.resolve()),
        "themes": keys,
        "options": [
            {"index": i + 1, "theme": k, "name_en": THEMES[k]["name_en"], "name_fa": THEMES[k].get("name_fa"),
             "mood_fa": THEMES[k].get("mood_fa"), "use_fa": THEMES[k].get("use_fa"), "art": THEMES[k].get("art"),
             "dark_slides": bool(THEMES[k].get("dark_slides")),
             "palette": {ck: "#" + hx(THEMES[k]["colors"][ck]) for ck in ("bg", "surface", "ink", "primary", "secondary", "accent", "hero_bg")}}
            for i, k in enumerate(keys)
        ],
        "sheet": None,
        "rendered_with_powerpoint": False,
        "fallback_png": None,
    }
    sheet = None
    if render:
        pdf = out_dir / "style_proposals.pdf"
        try:
            info = render_qa.export_with_powerpoint(pptx, pdf, out_dir / "style_proposals.inspect.json")
            if info is not None:
                pngs = render_qa.rasterize(pdf, out_dir / "pages", dpi=110, prefix="option")
                sheet = _compose_sheet(pngs, keys, out_dir / "style_proposals.png", lang=brief.get("language", "fa"))
                result["rendered_with_powerpoint"] = True
        except Exception as exc:  # graceful: still give the user a palette comparison
            result["render_error"] = str(exc)[:300]
    if sheet is None:
        sheet = _swatch_cards(keys, out_dir / "style_proposals.png", lang=brief.get("language", "fa"), cols=min(3, len(keys)))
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
        print(f"  {o['index']}. {o['theme']:15s} {o['name_en']:18s} art={o['art']} dark={o['dark_slides']}")
    print(f"PPTX : {res['pptx']}")
    print(f"SHEET: {res['sheet']}" + ("  (palette fallback, no PowerPoint)" if res["fallback_png"] else "  (rendered with PowerPoint)"))
    print(f"JSON : {Path(res['pptx']).with_name('proposals.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
