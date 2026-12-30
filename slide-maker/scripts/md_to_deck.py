#!/usr/bin/env python3
"""Convert a Markdown outline into a slide-maker ``deck.json``.

Inspired by the markdown-first slide tools (Slidev, maaslalani/slides,
frontend-slides): write the talk as plain Markdown, get a valid deck spec that
``build_deck.py`` can build, and refine individual slides in JSON afterwards.

Format
------
Optional deck frontmatter at the top of the file (between ``---`` lines)::

    ---
    title: My deck
    author: Team
    language: fa
    theme: terracotta
    header_style: standard
    ---

Slides are separated by a line that contains only ``---``. A slide may start
with its own frontmatter block (``layout``, ``eyebrow``, ``section``, ``tone``,
``highlight``, ``icon`` …); those keys are copied straight into the slide spec.

Inside a slide::

    # Slide title            (``##`` works too)
    Short intro paragraph    -> subtitle / lede
    - **Title** — one line   -> list item (title + text split on —, –, - or :)
    - plain bullet
    1. first step            -> ordered list (steps)
    > A pull quote           -> statement / manifesto text
    <!-- speaker note -->    -> ``notes`` (HTML comments, Slidev style)

If no ``layout`` is given the layout is inferred: first slide with only a title
becomes ``cover``; a pull quote becomes ``statement``; ordered lists become
``steps``; 2-4 unordered items become ``cards``; 5-8 become ``features``;
paragraph-only slides become ``statement`` (short) or ``split`` (long).

Usage::

    python scripts/md_to_deck.py talk.md -o out/talk/deck.json
    python scripts/md_to_deck.py talk.md -o deck.json --theme swiss-red --language fa
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

FA_RE = re.compile(r"[\u0600-\u06FF]")
META_KEYS = ("title", "author", "language", "direction", "theme", "header_style",
             "motion", "morph", "flat", "brand")


def _clean(s: str) -> str:
    """Strip inline markdown (bold, italic, code, links) into plain text."""
    s = s.strip()
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"(\*\*|__)(.*?)\1", r"\2", s)
    s = re.sub(r"(?<!\w)(\*|_)(.*?)\1(?!\w)", r"\2", s)
    s = s.replace("`", "")
    return re.sub(r"\s+", " ", s).strip()


def _scalar(v: str):
    v = v.strip()
    if not v:
        return ""
    if (v[0], v[-1]) in (('"', '"'), ("'", "'")):
        return v[1:-1]
    low = v.lower()
    if low in ("true", "false"):
        return low == "true"
    if v.startswith("[") and v.endswith("]"):
        return [_scalar(x) for x in v[1:-1].split(",") if x.strip()]
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    if re.fullmatch(r"-?\d+\.\d+", v):
        return float(v)
    return v


def parse_frontmatter(lines: list[str]) -> tuple[dict, list[str]]:
    """Parse a leading ``---`` block of simple ``key: value`` lines."""
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i >= len(lines) or lines[i].strip() != "---":
        return {}, lines
    out: dict = {}
    j = i + 1
    while j < len(lines) and lines[j].strip() != "---":
        ln = lines[j]
        if ":" in ln and not ln.lstrip().startswith("#"):
            k, v = ln.split(":", 1)
            out[k.strip().replace("-", "_")] = _scalar(v)
        j += 1
    if j >= len(lines):  # no closing fence -> not frontmatter
        return {}, lines
    return out, lines[j + 1:]


def split_slides(text: str) -> list[str]:
    """Split on lines that contain only ``---`` while respecting frontmatter."""
    raw = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    chunks: list[list[str]] = []
    cur: list[str] = []
    in_fm = False
    for idx, ln in enumerate(raw):
        s = ln.strip()
        if idx == 0 and s == "---":
            in_fm = True
            cur.append(ln)
            continue
        if in_fm:
            cur.append(ln)
            if s == "---":
                in_fm = False
            continue
        if s == "---":
            chunks.append(cur)
            cur = []
            continue
        cur.append(ln)
    chunks.append(cur)
    return ["\n".join(c).strip("\n") for c in chunks if "\n".join(c).strip()]


def parse_slide(chunk: str) -> dict:
    lines = chunk.split("\n")
    fm, lines = parse_frontmatter(lines)
    title = ""
    subtitle = ""
    paras: list[str] = []
    ul: list[str] = []
    ol: list[str] = []
    quote: list[str] = []
    notes: list[str] = []
    para_buf: list[str] = []
    list_mode: str | None = None
    note_buf: list[str] | None = None

    def flush_para():
        nonlocal para_buf
        if para_buf:
            paras.append(_clean(" ".join(para_buf)))
            para_buf = []

    for ln in lines:
        s = ln.strip()
        if note_buf is not None:
            if "-->" in s:
                before = s.split("-->", 1)[0].strip()
                if before:
                    note_buf.append(before)
                notes.append(" ".join(note_buf).strip())
                note_buf = None
            else:
                note_buf.append(s)
            continue
        if s.startswith("<!--"):
            flush_para()
            inner = s[4:]
            if "-->" in inner:
                txt = inner.split("-->", 1)[0].strip()
                if txt:
                    notes.append(txt)
            else:
                note_buf = [inner.strip()] if inner.strip() else []
            continue
        if not s:
            flush_para()
            list_mode = None
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            flush_para()
            t = _clean(m.group(2))
            if not title:
                title = t
            elif not subtitle:
                subtitle = t
            else:
                paras.append(t)
            list_mode = None
            continue
        if s.startswith(">"):
            flush_para()
            quote.append(_clean(s.lstrip(">").strip()))
            list_mode = None
            continue
        if re.match(r"^[-*+•]\s+", s):
            flush_para()
            ul.append(_clean(re.sub(r"^[-*+•]\s+", "", s)))
            list_mode = "ul"
            continue
        m = re.match(r"^\d+[.)]\s+(.*)$", s)
        if m:
            flush_para()
            ol.append(_clean(m.group(1)))
            list_mode = "ol"
            continue
        # continuation of the current list item or paragraph
        if list_mode == "ul" and ul:
            ul[-1] = _clean(ul[-1] + " " + s)
        elif list_mode == "ol" and ol:
            ol[-1] = _clean(ol[-1] + " " + s)
        else:
            para_buf.append(s)
    flush_para()
    if note_buf is not None:
        notes.append(" ".join(note_buf).strip())
    return {"fm": fm, "title": title, "subtitle": subtitle, "paras": paras,
            "ul": ul, "ol": ol, "quote": " ".join(quote).strip(),
            "notes": "\n".join(n for n in notes if n)}


def _item(text: str, ordered: bool = False) -> dict:
    """Turn one Markdown list line into ``{title, text}`` (split on —, –, - or :)."""
    t = text.strip()
    if ordered:
        m = re.split(r"\s+[—–-]\s+|\s*[:：]\s+", t, maxsplit=1)
        return {"title": m[0].strip(), "text": m[1].strip()} if len(m) == 2 else {"title": t}
    for sep in (r"\s+[—–-]\s+", r"[:：]\s+"):
        m = re.split(sep, t, maxsplit=1)
        if len(m) == 2 and m[0].strip() and m[1].strip() and len(m[0]) <= 48:
            return {"title": m[0].strip(), "text": m[1].strip()}
    return {"title": t}


def build_spec(chunks: list[str], deck_fm: dict) -> dict:
    parsed = [parse_slide(c) for c in chunks]
    slides: list[dict] = []
    first_title = ""
    for i, p in enumerate(parsed):
        if i == 0 and p["title"] and not first_title:
            first_title = p["title"]
        fm = p["fm"]
        layout = str(fm.get("layout") or "").strip().lower()
        items = [_item(x) for x in p["ul"]]
        steps = [_item(x, ordered=True) for x in p["ol"]]
        slide: dict = {}

        # explicit layout: pass frontmatter through, fill the obvious text fields
        if layout:
            slide.update({k: v for k, v in fm.items() if k != "layout"})
            slide["layout"] = layout
            if p["title"] and "title" not in slide:
                slide["title"] = p["title"]
            if p["subtitle"] and "subtitle" not in slide and "lede" not in slide:
                slide["subtitle"] = p["subtitle"]
            if p["paras"] and "lede" not in slide and layout in (
                    "split", "magazine_split", "checklist_cta", "compare", "cards", "features"):
                slide["lede"] = " ".join(p["paras"]) if len(p["paras"]) == 1 else p["paras"][0]
            if p["quote"]:
                if layout in ("statement", "quote", "quote_portrait"):
                    slide.setdefault("text" if layout != "quote_portrait" else "quote", p["quote"])
                elif layout == "manifesto":
                    slide.setdefault("text", p["quote"])
            if "items" not in slide:
                if steps and layout in ("steps", "process_strip", "checklist_cta"):
                    slide["items"] = steps
                elif items and layout in ("cards", "features", "process_strip", "checklist_cta",
                                          "bento", "bento_mixed", "pyramid", "funnel", "cycle", "cta"):
                    slide["items"] = items
            if p["notes"]:
                slide["notes"] = p["notes"]
            slides.append(slide)
            continue

        # ---- inferred layouts
        if i == 0 and not p["ul"] and not p["ol"] and not p["quote"]:
            slide = {"layout": "cover", "title": p["title"]}
            sub = p["subtitle"] or (p["paras"][0] if p["paras"] else "")
            if sub:
                slide["subtitle"] = sub
            rest = p["paras"][1:] if p["subtitle"] else p["paras"][1:]
            if rest:
                slide["meta"] = rest
            elif fm.get("meta"):
                slide["meta"] = fm["meta"]
            for k in ("eyebrow", "section", "art", "seed"):
                if k in fm:
                    slide[k] = fm[k]
        elif p["quote"] and not p["ul"] and not p["ol"]:
            slide = {"layout": "statement", "text": p["quote"]}
            if p["title"]:
                slide["title"] = p["title"]
            if p["subtitle"]:
                slide["author"] = p["subtitle"]
        elif steps:
            slide = {"layout": "steps", "title": p["title"], "items": steps}
            if p["subtitle"]:
                slide["lede"] = p["subtitle"]
            elif p["paras"]:
                slide["lede"] = " ".join(p["paras"])
        elif items:
            n = len(items)
            if n <= 4:
                slide = {"layout": "cards", "title": p["title"], "items": items}
            else:
                slide = {"layout": "features", "title": p["title"], "items": items[:8]}
            if p["subtitle"]:
                slide["lede"] = p["subtitle"]
            elif p["paras"]:
                slide["lede"] = " ".join(p["paras"])
        else:
            text = " ".join(p["paras"])
            if len(text) <= 200:
                slide = {"layout": "statement", "text": text or p["subtitle"] or p["title"]}
                if text and p["title"]:
                    slide["author"] = p["title"]
            else:
                slide = {"layout": "split", "title": p["title"], "lede": text}
        if p["subtitle"] and "lede" in slide and "subtitle" not in slide:
            slide["subtitle"] = p["subtitle"]
        if p["notes"]:
            slide["notes"] = p["notes"]
        # per-slide presentation keys from frontmatter
        for k in ("eyebrow", "section", "tone", "header_style", "bg_alt", "hero", "motion"):
            if k in fm and k not in slide:
                slide[k] = fm[k]
        if "highlight" in fm:
            h = fm["highlight"]
            idxs = h if isinstance(h, list) else [h]
            for raw_i in idxs:
                try:
                    it = slide["items"][int(raw_i) - 1]
                    it["highlight"] = True
                except Exception:
                    pass
        slides.append(slide)

    meta = {k: v for k, v in deck_fm.items() if k not in ("layout", "items", "blocks")}
    # fall back to deck-level frontmatter (parsed from slide 1's block by the caller)
    return {"meta": meta, "slides": slides}


def convert(md_text: str, *, theme: str | None = None, language: str | None = None,
            header_style: str | None = None) -> dict:
    text = md_text.replace("\r\n", "\n").replace("\r", "\n")
    deck_fm, body = parse_frontmatter(text.split("\n"))
    deck_fm = dict(deck_fm)
    chunks = split_slides("\n".join(body))
    spec = build_spec(chunks, deck_fm)
    meta = dict(spec["meta"])
    # treat known deck-level keys from the first slide frontmatter as deck meta
    first_fm = parse_slide(chunks[0])["fm"] if chunks else {}
    for k in META_KEYS:
        if k not in meta and k in first_fm:
            meta[k] = first_fm[k]
    title = meta.get("title") or (spec["slides"][0].get("title") if spec["slides"] else "")
    all_text = json.dumps(spec["slides"], ensure_ascii=False)
    lang = language or meta.get("language") or ("fa" if FA_RE.search(all_text + str(title)) else "en")
    meta = {
        "title": str(title or "Untitled deck"),
        "author": str(meta.get("author") or ""),
        "language": lang,
        "direction": "rtl" if lang == "fa" else "ltr",
        "theme": theme or meta.get("theme") or "saffron-teal",
        "header_style": header_style or meta.get("header_style") or "standard",
        "motion": bool(meta.get("motion", True)),
        "morph": bool(meta.get("morph", True)),
    }
    if deck_fm.get("brand"):
        spec["brand"] = {"name": str(deck_fm["brand"])}
    # the deck title belongs in meta, not as a stray slide field
    for s in spec["slides"]:
        s.pop("theme", None)
        s.pop("language", None)
        s.pop("direction", None)
        s.pop("author", None) if s.get("layout") == "cover" and not s.get("author") else None
    out = {"meta": meta}
    if "brand" in spec:
        out["brand"] = spec["brand"]
    out["slides"] = spec["slides"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Convert a Markdown outline into deck.json")
    ap.add_argument("md", help="input Markdown file (UTF-8)")
    ap.add_argument("-o", "--out", help="output deck.json (default: next to the .md)")
    ap.add_argument("--theme", help="theme key override")
    ap.add_argument("--language", help="language code override (fa, en, ...)")
    ap.add_argument("--header-style", help="standard|split|overlay|centered|none")
    args = ap.parse_args()
    src = Path(args.md)
    text = src.read_text(encoding="utf-8-sig")
    spec = convert(text, theme=args.theme, language=args.language, header_style=args.header_style)
    out = Path(args.out) if args.out else src.with_suffix(".deck.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    layouts: dict[str, int] = {}
    for s in spec["slides"]:
        layouts[s["layout"]] = layouts.get(s["layout"], 0) + 1
    print(f"Wrote {out} ({len(spec['slides'])} slides, theme={spec['meta']['theme']}, "
          f"lang={spec['meta']['language']})")
    print("  layouts: " + ", ".join(f"{k} x{v}" for k, v in layouts.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
