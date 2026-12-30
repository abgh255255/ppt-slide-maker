#!/usr/bin/env python3
"""Surgical edits on an existing .pptx - fix copy or layout without a rebuild.

Every command works in place (an automatic ``<name>.bak`` is written first) or
writes to another file with ``-o out.pptx``. Shape indices come from ``show``.

Commands
--------
    list                             slide number, layout, title, hidden flag
    show --slide N                   shapes of one slide: index, name, box, text (find shape indexes)
    set-text --slide N (--shape K | --find OLD) --text NEW
    set-notes --slide N --text TEXT  (or --file notes.txt)
    set-fill --slide N --shape K --color RRGGBB
    set-position --slide N --shape K [--x IN] [--y IN] [--w IN] [--h IN]
    set-alt --slide N --shape K --alt TEXT     (empty string = decorative)
    clone --slide N [--after M]      duplicate a slide (optional position)
    delete --slide N                 remove a slide
    move --slide N --to M            move a slide to position M (1-based)
    hide --slide N / unhide --slide N  set or clear the hidden flag

Examples
--------
    python edit_deck.py deck.pptx show --slide 3
    python edit_deck.py deck.pptx set-text --slide 3 --find "old phrase" --text "new phrase"
    python edit_deck.py deck.pptx clone --slide 2 --after 2 -o deck_v2.pptx
    python edit_deck.py deck.pptx move --slide 9 --to 3
"""
from __future__ import annotations

import argparse
import copy
import re
import shutil
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


# --------------------------------------------------------------------------- helpers
def _iter_shapes(shapes):
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _iter_shapes(sh.shapes)
        else:
            yield sh


def _shape_text(sh) -> str:
    if not getattr(sh, "has_text_frame", False):
        return ""
    return (sh.text_frame.text or "").strip()


def _title(slide) -> str:
    for sh in _iter_shapes(slide.shapes):
        if sh.name.lower() == "title" and _shape_text(sh):
            return _shape_text(sh).replace("\n", " ")
    for sh in _iter_shapes(slide.shapes):
        t = _shape_text(sh)
        if t:
            return t.replace("\n", " ")
    return ""


def _pick(prs, args):
    slide_no = args.slide
    shape_no = getattr(args, "shape", None)
    name = getattr(args, "name", None)
    find = getattr(args, "find", None)
    slide = prs.slides[slide_no - 1]
    shapes = list(_iter_shapes(slide.shapes))
    if shape_no is not None:
        if not 1 <= shape_no <= len(shapes):
            raise SystemExit(f"ERROR: slide {slide_no} has {len(shapes)} shapes, no #{shape_no}")
        return slide, shapes[shape_no - 1]
    if name:
        for sh in shapes:
            if sh.name == name:
                return slide, sh
        raise SystemExit(f"ERROR: no shape named {name!r} on slide {slide_no}")
    if find:
        hits = [sh for sh in shapes if find in _shape_text(sh)]
        if not hits:
            hits = [sh for sh in shapes if find in sh.name]
        if not hits:
            raise SystemExit(f"ERROR: no shape containing {find!r} on slide {slide_no}")
        if len(hits) > 1:
            print(f"note: {len(hits)} shapes contain {find!r}; using the first ({hits[0].name})", file=sys.stderr)
        return slide, hits[0]
    raise SystemExit("ERROR: give --shape K (index from `show`), --name NAME or --find TEXT")


def _rgb(value: str) -> RGBColor:
    v = value.strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", v):
        raise SystemExit(f"ERROR: colour must be RRGGBB, got {value!r}")
    return RGBColor.from_string(v.upper())


# --------------------------------------------------------------------------- commands
def cmd_list(prs, args) -> None:
    for i, slide in enumerate(prs.slides, 1):
        hidden = " [hidden]" if slide._element.get("show") == "0" else ""
        print(f"{i:>2}. [{slide.slide_layout.name}] {_title(slide)[:90]}{hidden}")


def cmd_show(prs, args) -> None:
    slide = prs.slides[args.slide - 1]
    print(f"slide {args.slide} [{slide.slide_layout.name}]")
    for i, sh in enumerate(_iter_shapes(slide.shapes), 1):
        try:
            box = f"{sh.left.inches:.2f},{sh.top.inches:.2f} {sh.width.inches:.2f}x{sh.height.inches:.2f}"
        except Exception:
            box = "?"
        kind = str(sh.shape_type).split(" ")[0] if sh.shape_type is not None else "?"
        text = _shape_text(sh).replace("\n", " / ")
        if len(text) > 110:
            text = text[:110] + "…"
        extra = ""
        if getattr(sh, "has_table", False) and sh.has_table:
            extra = f" [table {len(sh.table.rows)}x{len(sh.table.columns)}]"
        elif getattr(sh, "has_chart", False) and sh.has_chart:
            extra = " [chart]"
        print(f"  {i:>2}. {sh.name:<22} {kind:<12} {box:<20} {text}{extra}")


def cmd_set_text(prs, args) -> None:
    _, sh = _pick(prs, args)
    if not getattr(sh, "has_text_frame", False) or not sh.has_text_frame:
        raise SystemExit(f"ERROR: shape {sh.name!r} has no text frame")
    tf = sh.text_frame
    old = tf.text
    new_lines = str(args.text).split("\n")
    # remember the formatting of the first paragraph and its first styled run
    first_para = tf.paragraphs[0] if tf.paragraphs else None
    pPr = copy.deepcopy(first_para._p.pPr) if first_para is not None and first_para._p.pPr is not None else None
    rPr = None
    for p in tf.paragraphs:
        for r in p.runs:
            if r._r.rPr is not None:
                rPr = copy.deepcopy(r._r.rPr)
                break
        if rPr is not None:
            break
    tf.clear()  # keeps the first paragraph (and its pPr); later paragraphs get a copy of that pPr
    for k, line in enumerate(new_lines):
        p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
        if pPr is not None and k > 0:
            p._p.insert(0, copy.deepcopy(pPr))
        run = p.add_run()
        run.text = line
        if rPr is not None:
            run._r.insert(0, copy.deepcopy(rPr))
    if args.find and not args.literal:
        pass  # whole shape text is replaced; the find option only locates the shape
    print(f"slide {args.slide} [{sh.name}]: {old[:50]!r} -> {str(args.text)[:50]!r}")


def cmd_set_notes(prs, args) -> None:
    slide = prs.slides[args.slide - 1]
    text = args.text
    if args.file:
        text = Path(args.file).read_text(encoding="utf8")
    if text is None:
        raise SystemExit("ERROR: give --text or --file")
    slide.notes_slide.notes_text_frame.text = text
    print(f"slide {args.slide}: notes set ({len(text)} chars)")


def cmd_set_fill(prs, args) -> None:
    _, sh = _pick(prs, args)
    try:
        sh.fill.solid()
        sh.fill.fore_color.rgb = _rgb(args.color)
    except Exception as exc:
        raise SystemExit(f"ERROR: cannot set fill on {sh.name!r}: {exc}")
    print(f"slide {args.slide} [{sh.name}]: fill -> #{args.color.lstrip('#')}")


def cmd_set_position(prs, args) -> None:
    from pptx.util import Inches
    _, sh = _pick(prs, args)
    for key, val in (("left", args.x), ("top", args.y), ("width", args.w), ("height", args.h)):
        if val is not None:
            setattr(sh, key, Inches(float(val)))
    try:
        box = f"{sh.left.inches:.2f},{sh.top.inches:.2f} {sh.width.inches:.2f}x{sh.height.inches:.2f}"
    except Exception:
        box = "?"
    print(f"slide {args.slide} [{sh.name}]: box -> {box}")


def cmd_set_alt(prs, args) -> None:
    _, sh = _pick(prs, args)
    if sh.shape_type != MSO_SHAPE_TYPE.PICTURE:
        raise SystemExit(f"ERROR: {sh.name!r} is not a picture")
    sh._element.nvPicPr.cNvPr.set("descr", args.alt)
    print(f"slide {args.slide} [{sh.name}]: alt = {args.alt!r}")


def _duplicate_slide(prs, src, with_notes: bool = True):
    dest = prs.slides.add_slide(src.slide_layout)
    src_el, dest_el = src._element, dest._element
    for child in list(dest_el):
        dest_el.remove(child)
    for child in src_el:
        dest_el.append(copy.deepcopy(child))
    for k, v in src_el.attrib.items():
        dest_el.set(k, v)
    # remap relationship ids inside the copied XML to the new slide part
    rid_map: dict[str, str] = {}
    for el in dest_el.iter():
        for attr, val in list(el.attrib.items()):
            if not attr.startswith("{%s}" % R_NS):
                continue
            if val not in rid_map:
                rel = src.part.rels.get(val)
                if rel is None:
                    continue
                if rel.is_external:
                    rid_map[val] = dest.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
                else:
                    rid_map[val] = dest.part.relate_to(rel.target_part, rel.reltype)
            el.set(attr, rid_map[val])
    if with_notes and src.has_notes_slide:
        try:
            dest.notes_slide.notes_text_frame.text = src.notes_slide.notes_text_frame.text
        except Exception:
            pass
    return dest


def cmd_clone(prs, args) -> None:
    src = prs.slides[args.slide - 1]
    _duplicate_slide(prs, src, with_notes=not args.no_notes)
    sld_ids = prs.slides._sldIdLst
    new_id = list(sld_ids)[-1]
    if args.after is not None:
        if not 1 <= args.after <= len(sld_ids) - 1:
            raise SystemExit(f"ERROR: --after must be between 1 and {len(sld_ids) - 1}")
        sld_ids.remove(new_id)
        sld_ids.insert(args.after, new_id)
    pos = list(sld_ids).index(new_id) + 1
    print(f"cloned slide {args.slide} -> new slide {pos} (total {len(sld_ids)})")


def _drop_slide(prs, slide_no: int) -> None:
    sld_ids = prs.slides._sldIdLst
    el = list(sld_ids)[slide_no - 1]
    rId = el.get(qn("r:id"))
    sld_ids.remove(el)
    prs.part.drop_rel(rId)


def cmd_delete(prs, args) -> None:
    if len(prs.slides) <= 1:
        raise SystemExit("ERROR: refusing to delete the last slide")
    _drop_slide(prs, args.slide)
    print(f"deleted slide {args.slide} (total {len(prs.slides)})")


def cmd_move(prs, args) -> None:
    sld_ids = prs.slides._sldIdLst
    n = len(sld_ids)
    if not 1 <= args.to <= n:
        raise SystemExit(f"ERROR: --to must be between 1 and {n}")
    el = list(sld_ids)[args.slide - 1]
    sld_ids.remove(el)
    sld_ids.insert(args.to - 1, el)
    print(f"moved slide {args.slide} -> position {args.to}")


def cmd_hide(prs, args) -> None:
    slide = prs.slides[args.slide - 1]
    if args.command == "hide":
        slide._element.set("show", "0")
    else:
        if "show" in slide._element.attrib:
            del slide._element.attrib["show"]
    print(f"slide {args.slide}: {'hidden' if args.command == 'hide' else 'visible'}")


# --------------------------------------------------------------------------- CLI
def build_parser() -> argparse.ArgumentParser:
    # -o/--out and --no-backup are accepted both before and after the command name
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("-o", "--out", default=argparse.SUPPRESS, help="write to this file instead of editing in place")
    common.add_argument("--no-backup", action="store_true", default=argparse.SUPPRESS,
                        help="do not write <name>.bak when editing in place")

    ap = argparse.ArgumentParser(description="Edit an existing .pptx: text, notes, fill, position, clone, delete, move.")
    ap.add_argument("pptx")
    ap.add_argument("-o", "--out", default=None, help="write to this file instead of editing in place")
    ap.add_argument("--no-backup", action="store_true", default=False,
                    help="do not write <name>.bak when editing in place")
    sub = ap.add_subparsers(dest="command", required=True)

    def add(name: str, help_text: str):
        return sub.add_parser(name, help=help_text, parents=[common])

    add("list", "list slides (number, layout, title)")
    p = add("show", "list shapes of a slide")
    p.add_argument("--slide", type=int, required=True)

    def picker(p):
        p.add_argument("--slide", type=int, required=True)
        p.add_argument("--shape", type=int, help="shape index (1-based, from `show`)")
        p.add_argument("--name", help="exact shape name")

    p = add("set-text", "replace the text of one shape, keeping its formatting")
    picker(p)
    p.add_argument("--find", help="locate the shape by a substring of its text")
    p.add_argument("--text", required=True, help='new text ("\\n" starts a new paragraph)')
    p.add_argument("--literal", action="store_true", help="kept for compatibility (whole shape text is replaced)")

    p = add("set-notes", "replace the speaker notes of a slide")
    p.add_argument("--slide", type=int, required=True)
    p.add_argument("--text")
    p.add_argument("--file", help="read the notes from a UTF-8 text file")

    p = add("set-fill", "set a solid fill colour on a shape")
    picker(p)
    p.add_argument("--color", required=True, help="RRGGBB")

    p = add("set-position", "move / resize a shape (inches)")
    picker(p)
    for flag in ("x", "y", "w", "h"):
        p.add_argument(f"--{flag}", type=float)

    p = add("set-alt", "set the alt text of a picture (pass '' for decorative)")
    picker(p)
    p.add_argument("--alt", required=True)

    p = add("clone", "duplicate a slide")
    p.add_argument("--slide", type=int, required=True)
    p.add_argument("--after", type=int, help="insert after this slide number (default: at the end)")
    p.add_argument("--no-notes", action="store_true", help="do not copy the speaker notes")

    p = add("delete", "delete a slide")
    p.add_argument("--slide", type=int, required=True)

    p = add("move", "move a slide to another position")
    p.add_argument("--slide", type=int, required=True)
    p.add_argument("--to", type=int, required=True)

    p = add("hide", "hide a slide (skipped during a show)")
    p.add_argument("--slide", type=int, required=True)
    p = add("unhide", "make a hidden slide visible again")
    p.add_argument("--slide", type=int, required=True)
    return ap


READ_ONLY = {"list", "show"}
HANDLERS = {
    "list": cmd_list, "show": cmd_show, "set-text": cmd_set_text, "set-notes": cmd_set_notes,
    "set-fill": cmd_set_fill, "set-position": cmd_set_position, "set-alt": cmd_set_alt,
    "clone": cmd_clone, "delete": cmd_delete, "move": cmd_move, "hide": cmd_hide, "unhide": cmd_hide,
}


def main() -> int:
    ap = build_parser()
    args = ap.parse_args()
    src_path = Path(args.pptx)
    if not src_path.exists():
        print(f"ERROR: {src_path} not found", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    prs = Presentation(str(src_path))
    n = len(prs.slides)
    if hasattr(args, "slide") and not 1 <= args.slide <= n:
        print(f"ERROR: slide {args.slide} out of range (deck has {n} slides)", file=sys.stderr)
        return 2

    HANDLERS[args.command](prs, args)
    if args.command in READ_ONLY:
        return 0

    out = Path(args.out) if args.out else src_path
    if out.resolve() == src_path.resolve() and not args.no_backup:
        bak = src_path.with_suffix(src_path.suffix + ".bak")
        shutil.copy2(src_path, bak)
        print(f"backup: {bak}")
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    print(f"saved: {out.resolve()} ({len(prs.slides)} slides)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
