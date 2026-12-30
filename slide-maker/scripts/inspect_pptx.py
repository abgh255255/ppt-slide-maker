#!/usr/bin/env python3
"""Read an existing .pptx: slide text, tables, chart data, pictures and notes.

Use it to
  * review the copy of a finished deck without opening PowerPoint (content QA),
  * read a template / reference deck before mapping its layouts,
  * print a "ghost deck" (titles only) to check whether the narrative holds.

Usage
-----
    python inspect_pptx.py deck.pptx                 # markdown, one block per slide
    python inspect_pptx.py deck.pptx --titles        # ghost deck: slide no, layout, title
    python inspect_pptx.py deck.pptx --json out.json # structured dump
    python inspect_pptx.py deck.pptx --stats         # counts only
    python inspect_pptx.py deck.pptx --placeholders  # leftover placeholder / filler text
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

PLACEHOLDER_RE = re.compile(
    r"lorem ipsum|\bTODO\b|\bTBD\b|\bxxx+\b|\[insert|click to add|placeholder|"
    r"your (title|text) here|نمونه متن|متن جایگزین|عنوان اسلاید",
    re.IGNORECASE,
)


def _clean(text: str) -> str:
    return re.sub(r"[ \t]+", " ", (text or "").replace("\r", "")).strip()


def iter_shapes(shapes):
    """Yield every leaf shape; group shapes are flattened."""
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from iter_shapes(sh.shapes)
        else:
            yield sh


def _shape_text(shape) -> list[str]:
    if not getattr(shape, "has_text_frame", False):
        return []
    out: list[str] = []
    for para in shape.text_frame.paragraphs:
        t = _clean("".join(r.text for r in para.runs) or para.text)
        if t:
            out.append(t)
    return out


def _chart_info(chart) -> dict:
    info: dict = {"type": str(chart.chart_type), "categories": [], "series": []}
    try:
        plot = chart.plots[0]
    except Exception as exc:  # pragma: no cover - unusual chart part
        info["error"] = str(exc)
        return info
    try:
        info["categories"] = [str(c) for c in plot.categories]
    except Exception:
        pass
    for s in plot.series:
        try:
            values = list(s.values)
        except Exception:
            values = []
        info["series"].append({"name": str(s.name or ""), "values": values})
    return info


def _table_info(table) -> list[list[str]]:
    return [[_clean(cell.text) for cell in row.cells] for row in table.rows]


ALT_FILENAME_RE = re.compile(r"^[\w\-]+\.(png|jpe?g|gif|bmp|svg|webp|emf)$", re.IGNORECASE)


def _alt_state(shape) -> tuple[str, str]:
    """Classify a picture as ("text", "ok") | ("", "decorative") | ("", "missing").

    python-pptx stores the image file name as alt text unless the author sets one;
    an explicit empty descr marks a decorative picture. """
    try:
        descr = shape._element.nvPicPr.cNvPr.get("descr")
    except Exception:
        return "", "decorative"
    if descr is None:
        return "", "missing"
    descr = descr.strip()
    if descr == "":
        return "", "decorative"
    if ALT_FILENAME_RE.match(descr):
        return "", "missing"
    return descr, "ok"


def _title_of(slide, shapes_info: list[dict]) -> str:
    try:
        if slide.shapes.title is not None and slide.shapes.title.has_text_frame:
            t = _clean(slide.shapes.title.text_frame.text)
            if t:
                return t
    except Exception:
        pass
    for si in shapes_info:
        if si["name"].lower() == "title" and si.get("text"):
            return " ".join(si["text"])
    for si in shapes_info:
        if si.get("text") and si.get("is_title_placeholder"):
            return " ".join(si["text"])
    return ""


def extract(pptx_path: str | Path) -> dict:
    """Return {file,slide_count,size,slides:[...]} for a .pptx."""
    path = Path(pptx_path)
    prs = Presentation(str(path))
    data: dict = {
        "file": str(path.resolve()),
        "slide_count": len(prs.slides),
        "size_in": [round(prs.slide_width.inches, 3), round(prs.slide_height.inches, 3)],
        "title": (prs.core_properties.title or ""),
        "author": (prs.core_properties.author or ""),
        "slides": [],
    }
    for idx, slide in enumerate(prs.slides, 1):
        shapes_info: list[dict] = []
        for sh in iter_shapes(slide.shapes):
            info: dict = {
                "name": sh.name,
                "type": str(sh.shape_type).split(" ")[0] if sh.shape_type is not None else "UNKNOWN",
                "text": _shape_text(sh),
            }
            if getattr(sh, "has_table", False) and sh.has_table:
                info["type"] = "TABLE"
                info["table"] = _table_info(sh.table)
                info["text"] = []
            if getattr(sh, "has_chart", False) and sh.has_chart:
                info["type"] = "CHART"
                info["chart"] = _chart_info(sh.chart)
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                alt, state = _alt_state(sh)
                info["alt"] = alt
                info["alt_state"] = state
            try:
                info["box_in"] = [round(sh.left.inches, 2), round(sh.top.inches, 2), round(sh.width.inches, 2), round(sh.height.inches, 2)]
            except Exception:
                pass
            shapes_info.append(info)
        notes = ""
        if slide.has_notes_slide:
            try:
                notes = _clean(slide.notes_slide.notes_text_frame.text)
            except Exception:
                notes = ""
        layout_name = ""
        try:
            layout_name = slide.slide_layout.name or ""
        except Exception:
            pass
        data["slides"].append({
            "number": idx,
            "layout": layout_name,
            "hidden": slide._element.get("show") == "0",
            "title": _title_of(slide, shapes_info),
            "shapes": shapes_info,
            "notes": notes,
        })
    return data


def slide_texts(slide_info: dict) -> list[str]:
    """Non-title text lines of a slide (in shape order)."""
    lines: list[str] = []
    for sh in slide_info["shapes"]:
        for t in sh.get("text", []):
            if t and t != slide_info["title"]:
                lines.append(t)
    return lines


def to_markdown(data: dict, include_notes: bool = True) -> str:
    out: list[str] = []
    for s in data["slides"]:
        out.append(f"<!-- Slide number: {s['number']} -->")
        head = s["title"] or "(no title)"
        if s.get("hidden"):
            head += "  [hidden]"
        out.append(f"# {head}")
        body: list[str] = []
        for sh in s["shapes"]:
            if sh["type"] == "TABLE" and "table" in sh:
                rows = sh["table"]
                if rows:
                    width = max(len(r) for r in rows)
                    rows = [r + [""] * (width - len(r)) for r in rows]
                    body.append("| " + " | ".join(rows[0]) + " |")
                    body.append("|" + "---|" * width)
                    for r in rows[1:]:
                        body.append("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |")
                    body.append("")
            elif sh["type"] == "CHART" and "chart" in sh:
                ch = sh["chart"]
                body.append(f"**Chart ({ch['type']}):**")
                body.append("categories: " + " | ".join(ch.get("categories", [])))
                for ser in ch.get("series", []):
                    body.append(f"- {ser['name'] or 'series'}: " + ", ".join(f"{v:g}" if isinstance(v, (int, float)) else str(v) for v in ser["values"]))
                body.append("")
            elif sh.get("alt") and sh["name"].lower() not in ("bg",):
                body.append(f"[image: {sh['alt']}]")
            else:
                for t in sh.get("text", []):
                    if t and t != s["title"]:
                        body.append(t)
        if body:
            out.extend(body)
            if body[-1] != "":
                out.append("")
        if include_notes and s.get("notes"):
            out.append("**Notes:** " + s["notes"].replace("\n", "  \n"))
            out.append("")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def to_titles(data: dict) -> str:
    """Ghost-deck view: does the title sequence alone tell the argument?"""
    lines: list[str] = []
    for s in data["slides"]:
        lay = s["layout"] or ""
        tag = f"[{lay}] " if lay and lay.lower() not in ("blank", "layout") else ""
        flag = "  [hidden]" if s.get("hidden") else ""
        lines.append(f"{s['number']:>2}. {tag}{s['title'] or '(no title)'}{flag}")
    return "\n".join(lines)


def stats(data: dict) -> dict:
    st = {"slides": data["slide_count"], "size_in": data["size_in"], "with_notes": 0, "tables": 0, "charts": 0,
          "pictures": 0, "pictures_without_alt": 0, "words": 0, "layouts": {}}
    for s in data["slides"]:
        if s.get("notes"):
            st["with_notes"] += 1
        for sh in s["shapes"]:
            if sh["type"] == "TABLE":
                st["tables"] += 1
            elif sh["type"] == "CHART":
                st["charts"] += 1
            elif sh["type"] == "PICTURE":
                st["pictures"] += 1
                if sh.get("alt_state") == "missing":
                    st["pictures_without_alt"] += 1
            for t in sh.get("text", []):
                st["words"] += len(t.split())
        key = s["layout"] or "(none)"
        st["layouts"][key] = st["layouts"].get(key, 0) + 1
    return st


def find_placeholders(data: dict) -> list[dict]:
    hits: list[dict] = []
    for s in data["slides"]:
        for sh in s["shapes"]:
            extra = []
            if "table" in sh:
                extra = [c for row in sh["table"] for c in row]
            for t in list(sh.get("text", [])) + extra:
                m = PLACEHOLDER_RE.search(t or "")
                if m:
                    hits.append({"slide": s["number"], "shape": sh["name"], "match": m.group(0), "text": t[:120]})
    return hits


def main() -> int:
    ap = argparse.ArgumentParser(description="Read a .pptx: text, tables, charts, notes, ghost-deck titles.")
    ap.add_argument("pptx")
    ap.add_argument("--json", metavar="FILE", nargs="?", const="-", help="write the structured dump as JSON ('-' = stdout)")
    ap.add_argument("--titles", action="store_true", help="ghost deck: list slide number, layout and title only")
    ap.add_argument("--stats", action="store_true", help="print counts (slides, notes, tables, charts, pictures, words)")
    ap.add_argument("--placeholders", action="store_true", help="list leftover placeholder / filler text")
    ap.add_argument("--no-notes", action="store_true", help="omit speaker notes from the markdown output")
    ap.add_argument("--out", help="write the markdown (or titles) output to this file")
    args = ap.parse_args()
    path = Path(args.pptx)
    if not path.exists():
        print(f"ERROR: {path} not found", file=sys.stderr)
        return 2
    data = extract(path)

    if args.json:
        payload = json.dumps(data, ensure_ascii=False, indent=2)
        if args.json == "-":
            print(payload)
        else:
            Path(args.json).write_text(payload, encoding="utf8")
            print(f"JSON: {Path(args.json).resolve()}")
        if not (args.titles or args.stats or args.placeholders):
            return 0

    if args.stats:
        st = stats(data)
        print(f"file: {data['file']}")
        print(f"size: {st['size_in'][0]} x {st['size_in'][1]} in | slides: {st['slides']} | with notes: {st['with_notes']}")
        print(f"tables: {st['tables']} | charts: {st['charts']} | pictures: {st['pictures']} (no alt text: {st['pictures_without_alt']}) | words: {st['words']}")
        print("layouts: " + ", ".join(f"{k}={v}" for k, v in sorted(st["layouts"].items(), key=lambda kv: -kv[1])))
        if not (args.titles or args.placeholders):
            return 0

    if args.placeholders:
        hits = find_placeholders(data)
        if hits:
            print(f"Possible placeholder / filler text: {len(hits)}")
            for h in hits:
                print(f"  slide {h['slide']:>2} [{h['shape']}] '{h['match']}': {h['text']}")
        else:
            print("No placeholder / filler text found.")
        if not args.titles:
            return 0

    text = to_titles(data) if args.titles else to_markdown(data, include_notes=not args.no_notes)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf8")
        print(f"Wrote {Path(args.out).resolve()} ({len(text.splitlines())} lines)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
