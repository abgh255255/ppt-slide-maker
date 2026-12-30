#!/usr/bin/env python3
"""Static QA for a .pptx file - no PowerPoint or LibreOffice needed.

Two layers of checks:

1. Package (OOXML) checks
   zip integrity, every XML part parses, every internal relationship target exists,
   every part has a content type, slide list matches the slide parts, chart parts
   carry cached series data and contain nothing PowerPoint rejects (e.g. a data-label
   position on a doughnut chart).

2. Slide geometry / content checks (python-pptx)
   shapes outside the slide or with zero size, text boxes whose text needs more height
   than the box offers (measured with the bundled Vazirmatn/Poppins metrics), words wider
   than their box, text smaller than 9 pt, missing picture alt text and leftover
   placeholder strings.

Exit codes: 0 = clean (warnings allowed), 1 = errors (or warnings with --strict), 2 = bad input.

Usage
-----
    python validate_pptx.py deck.pptx
    python validate_pptx.py deck.pptx --json report.json --strict
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
}

CHART_TYPES = ("barChart", "bar3DChart", "lineChart", "line3DChart", "pieChart", "pie3DChart", "doughnutChart",
               "areaChart", "area3DChart", "scatterChart", "bubbleChart", "radarChart", "surfaceChart",
               "surface3DChart", "stockChart", "ofPieChart", "waterfallChart", "boxWhiskerChart",
               "funnelChart", "treemapChart", "sunburstChart", "histogramChart")
PLACEHOLDER_RE = re.compile(
    r"lorem ipsum|\bTODO\b|\bTBD\b|\bxxx+\b|\[insert|click to add|placeholder|"
    r"your (title|text) here|نمونه متن|متن جایگزین|عنوان اسلاید",
    re.IGNORECASE,
)
FA_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]")
ALT_FILENAME_RE = re.compile(r"^[\w\-]+\.(png|jpe?g|gif|bmp|svg|webp|emf)$", re.IGNORECASE)
EMU_IN = 914400
TOL_IN = 0.02
MIN_FONT_PT = 8.5          # below this: warning
SOFT_FONT_PT = 9.5         # below this (but >= MIN_FONT_PT): note
# oversized decorative glyphs drawn into fixed boxes on purpose (never "overflow")
DECOR_NAMES = ("quotemark", "sectionnumber", "!!mark", "index", "numeral")


class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, level: str, area: str, message: str, slide: int | None = None, shape: str | None = None) -> None:
        self.items.append({"level": level, "area": area, "message": message, "slide": slide, "shape": shape})

    def error(self, area: str, message: str, **kw) -> None:
        self.add("error", area, message, **kw)

    def warn(self, area: str, message: str, **kw) -> None:
        self.add("warn", area, message, **kw)

    def info(self, area: str, message: str, **kw) -> None:
        self.add("info", area, message, **kw)

    @property
    def errors(self) -> list[dict]:
        return [i for i in self.items if i["level"] == "error"]

    @property
    def warnings(self) -> list[dict]:
        return [i for i in self.items if i["level"] == "warn"]

    @property
    def infos(self) -> list[dict]:
        return [i for i in self.items if i["level"] == "info"]


# --------------------------------------------------------------------------- package checks
def _parse(zf: zipfile.ZipFile, name: str, rep: Report) -> etree._Element | None:
    try:
        return etree.fromstring(zf.read(name))
    except Exception as exc:
        rep.error("xml", f"{name}: not well-formed XML ({exc})")
        return None


def check_package(zf: zipfile.ZipFile, names: set[str], rep: Report) -> None:
    # 1. zip integrity
    try:
        bad = zf.testzip()
        if bad:
            rep.error("zip", f"corrupt member in archive: {bad}")
    except Exception as exc:
        rep.error("zip", f"cannot read archive: {exc}")
        return
    if "[Content_Types].xml" not in names:
        rep.error("package", "[Content_Types].xml is missing")
    if "ppt/presentation.xml" not in names:
        rep.error("package", "ppt/presentation.xml is missing")
        return

    # 2. every xml / rels part parses
    for n in sorted(names):
        if n.endswith((".xml", ".rels")):
            _parse(zf, n, rep)

    # 3. content types
    ct = _parse(zf, "[Content_Types].xml", rep) if "[Content_Types].xml" in names else None
    defaults, overrides = set(), set()
    if ct is not None:
        for el in ct:
            tag = etree.QName(el).localname
            if tag == "Default":
                defaults.add((el.get("Extension") or "").lower())
            elif tag == "Override":
                overrides.add((el.get("PartName") or "").lstrip("/"))
    for n in sorted(names):
        if n.endswith("/") or n == "[Content_Types].xml" or "/_rels/" in n or n.endswith(".rels"):
            continue
        ext = n.rsplit(".", 1)[-1].lower() if "." in n else ""
        if n not in overrides and ext not in defaults:
            rep.error("content-types", f"part has no content type: {n}")

    # 4. relationships: every internal target exists
    for n in sorted(x for x in names if x.endswith(".rels")):
        rels = _parse(zf, n, rep)
        if rels is None:
            continue
        base = posixpath.dirname(posixpath.dirname(n)) if "/_rels/" in n else ""
        for rel in rels:
            if etree.QName(rel).localname != "Relationship":
                continue
            if (rel.get("TargetMode") or "").lower() == "external":
                continue
            target = rel.get("Target") or ""
            if target.startswith("/"):
                resolved = target.lstrip("/")
            else:
                resolved = posixpath.normpath(posixpath.join(base, target))
            if resolved not in names:
                rep.error("relationships", f"{n}: target does not exist: {target}")

    # 5. slide list vs slide parts
    pres = _parse(zf, "ppt/presentation.xml", rep)
    slide_parts = sorted(x for x in names if re.match(r"ppt/slides/slide\d+\.xml$", x))
    if pres is not None:
        ids = pres.findall("p:sldIdLst/p:sldId", NS)
        if len(ids) != len(slide_parts):
            rep.error("package", f"presentation lists {len(ids)} slides but {len(slide_parts)} slide parts exist")
        rels_name = "ppt/_rels/presentation.xml.rels"
        rel_ids = {}
        if rels_name in names:
            rr = _parse(zf, rels_name, rep)
            if rr is not None:
                rel_ids = {r.get("Id"): r.get("Target") for r in rr if etree.QName(r).localname == "Relationship"}
        for sid in ids:
            rid = sid.get("{%s}id" % NS["r"])
            if rid not in rel_ids:
                rep.error("package", f"slide id references missing relationship {rid}")
            else:
                target = "ppt/" + rel_ids[rid].lstrip("/").replace("../", "")
                if posixpath.normpath(target) not in names:
                    rep.error("relationships", f"slide relationship {rid} points to a missing part: {rel_ids[rid]}")
    # a slide with no layout relationship renders as a blank grey slide
    for sp in slide_parts:
        rels_name = f"ppt/slides/_rels/{posixpath.basename(sp)}.rels"
        r = zf.read(rels_name).decode("utf8", "ignore") if rels_name in names else ""
        if "slideLayout" not in r:
            rep.warn("package", f"{sp}: no slideLayout relationship")

    # 6. charts
    for n in sorted(x for x in names if re.match(r"ppt/charts/chart\d+\.xml$", x)):
        ch = _parse(zf, n, rep)
        if ch is None:
            continue
        if ch.find("c:chart/c:plotArea", NS) is None:
            rep.error("charts", f"{n}: missing c:plotArea")
            continue
        plot_area = ch.find("c:chart/c:plotArea", NS)
        groups = [el for el in plot_area if etree.QName(el).localname in CHART_TYPES]
        if not groups:
            rep.error("charts", f"{n}: no chart type element inside plotArea")
        for g in groups:
            gtype = etree.QName(g).localname
            sers = g.findall("c:ser", NS)
            if not sers:
                rep.warn("charts", f"{n}: {gtype} has no series")
            for i, ser in enumerate(sers):
                val = ser.find("c:val", NS)
                if val is None:
                    val = ser.find("c:yVal", NS)
                if gtype not in ("scatterChart", "bubbleChart") and val is None:
                    rep.error("charts", f"{n}: series {i} in {gtype} has no c:val")
                elif val is not None and val.find(".//c:numCache", NS) is None and val.find(".//c:numLit", NS) is None:
                    rep.warn("charts", f"{n}: series {i} has no cached values (c:numCache)")
                if gtype == "doughnutChart" and ser.find(".//c:dLblPos", NS) is not None:
                    rep.error("charts", f"{n}: data-label position (c:dLblPos) inside a doughnut series - PowerPoint refuses this file")
            if gtype == "doughnutChart":
                hole = g.find("c:holeSize", NS)
                if hole is not None:
                    try:
                        hv = int(hole.get("val", "50"))
                        if not 10 <= hv <= 90:
                            rep.error("charts", f"{n}: doughnut holeSize {hv} is outside 10-90")
                    except ValueError:
                        rep.error("charts", f"{n}: doughnut holeSize is not an integer")


# --------------------------------------------------------------------------- geometry helpers
def _iter_shapes(shapes):
    for sh in shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield sh
            yield from _iter_shapes(sh.shapes)
        else:
            yield sh


def _font_for(text: str, size: float):
    import deckkit as dk
    script = "fa" if FA_RE.search(text) else "latin"
    return dk._pil_font(script, "regular", max(8, int(round(size))))


def _text_needs_pt(tf, avail_w_pt: float) -> tuple[float, float]:
    """Return (required height pt, widest single word pt) for a text frame.

    Measures each run at its own font size (mixed-size lines such as "73%"
    with a small unit are common) using the bundled font metrics.
    """
    total = 0.0
    widest = 0.0
    limit = max(4.0, avail_w_pt)
    for para in tf.paragraphs:
        runs = [(r.text, r.font.size.pt if r.font.size is not None else 18.0) for r in para.runs if r.text]
        if not runs:
            txt = (para.text or "").strip()
            if not txt:
                continue
            runs = [(txt, 18.0)]
        size_max = max(s for _, s in runs)
        ls = para.line_spacing
        if ls is None:
            factor = 1.2
        elif isinstance(ls, float):
            factor = ls
        else:  # Length
            factor = (ls.pt / size_max) if size_max else 1.2
        sb = para.space_before.pt if para.space_before is not None else 0.0
        sa = para.space_after.pt if para.space_after is not None else 0.0
        total += sb + sa
        line_sizes: list[float] = []
        cur_w = 0.0

        def flush() -> None:
            nonlocal total
            if line_sizes:
                total += max(line_sizes) * factor

        for text, size in runs:
            font = _font_for(text, size)
            for si, seg in enumerate(text.split("\n")):
                if si > 0:  # explicit line break inside the run
                    if not line_sizes:
                        line_sizes.append(size)
                    flush()
                    line_sizes, cur_w = [], 0.0
                for wi, word in enumerate(seg.split(" ")):
                    if word == "":
                        continue
                    wl = font.getlength(word) * 1.02
                    widest = max(widest, wl)
                    tok = (" " + word) if (wi > 0 and line_sizes) else word
                    tl = font.getlength(tok) * 1.02
                    if cur_w > 0 and cur_w + tl > limit:
                        flush()
                        line_sizes, cur_w = [size], wl
                    else:
                        line_sizes.append(size)
                        cur_w += tl
        flush()
    return total, widest


def _alt_state(shape) -> tuple[str, str]:
    """Classify a picture's alt text: ("text", "ok") | ("", "decorative") | ("", "missing").

    python-pptx stores the image file name as alt text unless the author sets one; a
    file name is not alt text. An explicit empty descr (decorative picture) is fine.
    """
    try:
        c = shape._element.nvPicPr.cNvPr
        descr = c.get("descr")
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


def check_slides(pptx_path: Path, rep: Report) -> dict:
    prs = Presentation(str(pptx_path))
    W, H = prs.slide_width.inches, prs.slide_height.inches
    counts = {"slides": len(prs.slides), "pictures": 0, "pictures_no_alt": 0, "charts": 0, "tables": 0}
    for idx, slide in enumerate(prs.slides, 1):
        text_boxes: list[tuple[str, float, float, float, float, str]] = []
        for sh in _iter_shapes(slide.shapes):
            name = sh.name
            try:
                l, t, w, h = sh.left.inches, sh.top.inches, sh.width.inches, sh.height.inches
            except Exception:
                l = t = w = h = None
            if None not in (l, t, w, h):
                is_connector = str(getattr(getattr(sh, "_element", None), "tag", "")).endswith("}cxnSp")
                if (w <= 0.001 or h <= 0.001) and not is_connector:
                    rep.warn("geometry", f"shape has zero width or height ({w:.2f} x {h:.2f} in)", slide=idx, shape=name)
                if l < -TOL_IN or t < -TOL_IN or l + w > W + TOL_IN or t + h > H + TOL_IN:
                    rep.warn("geometry", f"shape extends past the slide edge: box=({l:.2f}, {t:.2f}, {w:.2f}, {h:.2f}) slide={W:.2f}x{H:.2f}", slide=idx, shape=name)
            if getattr(sh, "has_table", False) and sh.has_table:
                counts["tables"] += 1
            if getattr(sh, "has_chart", False) and sh.has_chart:
                counts["charts"] += 1
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                counts["pictures"] += 1
                alt, state = _alt_state(sh)
                if state == "missing":
                    counts["pictures_no_alt"] += 1
                    if name.lower() not in ("bg", "background") and not name.startswith("!!"):
                        rep.info("accessibility", "picture has no alt text (only its file name)", slide=idx, shape=name)
            if sh.shape_type == MSO_SHAPE_TYPE.LINE:
                continue
            # text checks
            if getattr(sh, "has_text_frame", False) and sh.has_text_frame and None not in (l, t, w, h):
                tf = sh.text_frame
                text = tf.text or ""
                if PLACEHOLDER_RE.search(text):
                    rep.warn("content", f"possible placeholder text: {text.strip()[:60]!r}", slide=idx, shape=name)
                if not text.strip():
                    continue
                if name.lower() not in DECOR_NAMES and not name.startswith("!!"):
                    text_boxes.append((name, l, t, w, h, text.strip()))
                sizes = [r.font.size.pt for p in tf.paragraphs for r in p.runs if r.font.size is not None]
                if sizes and min(sizes) < MIN_FONT_PT:
                    rep.warn("typography", f"text smaller than {MIN_FONT_PT:g} pt ({min(sizes):g} pt): {text.strip()[:40]!r}", slide=idx, shape=name)
                elif sizes and min(sizes) < SOFT_FONT_PT:
                    rep.info("typography", f"small text ({min(sizes):g} pt): {text.strip()[:40]!r}", slide=idx, shape=name)
                if tf.word_wrap is False:
                    continue
                if name.lower() in DECOR_NAMES:
                    continue
                ml = tf.margin_left.inches if tf.margin_left is not None else 0.1
                mr = tf.margin_right.inches if tf.margin_right is not None else 0.1
                mt = tf.margin_top.inches if tf.margin_top is not None else 0.05
                mb = tf.margin_bottom.inches if tf.margin_bottom is not None else 0.05
                avail_w = (w - ml - mr) * 72
                avail_h = (h - mt - mb) * 72
                if avail_w <= 4:
                    continue
                need, widest = _text_needs_pt(tf, avail_w)
                if need > avail_h * 1.04 + 2.0 and need - avail_h > 4.0:
                    rep.warn("overflow", f"text may overflow: needs ~{need:.0f} pt, box offers {avail_h:.0f} pt ({text.strip()[:40]!r})", slide=idx, shape=name)
                elif widest > avail_w * 1.05 and " " not in text.strip():
                    rep.warn("overflow", f"a single word is wider than its box ({widest:.0f} pt > {avail_w:.0f} pt): {text.strip()[:40]!r}", slide=idx, shape=name)
        # overlapping text boxes (rarely intended; decorative shapes are excluded)
        for i in range(len(text_boxes)):
            n1, l1, t1, w1, h1, tx1 = text_boxes[i]
            for j in range(i + 1, len(text_boxes)):
                n2, l2, t2, w2, h2, tx2 = text_boxes[j]
                ox = min(l1 + w1, l2 + w2) - max(l1, l2)
                oy = min(t1 + h1, t2 + h2) - max(t1, t2)
                if ox > 0.2 and oy > 0.2:
                    smaller = max(0.01, min(w1 * h1, w2 * h2))
                    if (ox * oy) / smaller > 0.30:
                        rep.info("overlap", f"text boxes overlap by {ox:.2f} x {oy:.2f} in: "
                                 f"{tx1[:24]!r} / {tx2[:24]!r}", slide=idx, shape=f"{n1} + {n2}")
        # notes
        if slide.has_notes_slide:
            nt = slide.notes_slide.notes_text_frame.text or ""
            if PLACEHOLDER_RE.search(nt):
                rep.warn("content", "possible placeholder text in speaker notes", slide=idx)
    return counts


# --------------------------------------------------------------------------- CLI
def validate(pptx_path: str | Path) -> tuple[Report, dict]:
    path = Path(pptx_path)
    rep = Report()
    counts: dict = {}
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        check_package(zf, names, rep)
    try:
        counts = check_slides(path, rep)
    except Exception as exc:
        rep.error("package", f"python-pptx could not read the deck: {exc}")
    return rep, counts


def main() -> int:
    ap = argparse.ArgumentParser(description="Static OOXML + geometry validation for a .pptx (no PowerPoint needed).")
    ap.add_argument("pptx")
    ap.add_argument("--json", metavar="FILE", help="write the findings as JSON")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures (exit 1)")
    ap.add_argument("--quiet", action="store_true", help="print only the summary line and errors")
    ap.add_argument("--max-list", type=int, default=60, help="maximum findings to print per level (default 60)")
    args = ap.parse_args()
    path = Path(args.pptx)
    if not path.exists():
        print(f"ERROR: {path} not found", file=sys.stderr)
        return 2
    try:
        rep, counts = validate(path)
    except zipfile.BadZipFile:
        print(f"ERROR: {path} is not a zip/pptx file", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"validate_pptx: {path}")
    if counts:
        print(f"  slides={counts.get('slides')} charts={counts.get('charts')} tables={counts.get('tables')} "
              f"pictures={counts.get('pictures')} (without alt text: {counts.get('pictures_no_alt')})")
    print(f"  errors={len(rep.errors)} warnings={len(rep.warnings)} notes={len(rep.infos)}")
    for level, items in (("ERROR", rep.errors), ("WARN", rep.warnings), ("note", [] if args.quiet else rep.infos)):
        for it in items[: args.max_list]:
            loc = []
            if it.get("slide"):
                loc.append(f"slide {it['slide']}")
            if it.get("shape"):
                loc.append(repr(it["shape"]))
            where = f" ({', '.join(loc)})" if loc else ""
            print(f"  {level:<5} [{it['area']}]{where} {it['message']}")
        if len(items) > args.max_list:
            print(f"  ... {len(items) - args.max_list} more {level} findings (see --json)")
    failed = bool(rep.errors) or (args.strict and bool(rep.warnings))
    print("  RESULT: " + ("FAIL" if failed else "PASS"))
    if args.json:
        Path(args.json).write_text(json.dumps({"file": str(path.resolve()), "counts": counts, "findings": rep.items},
                                              ensure_ascii=False, indent=2), encoding="utf8")
        print(f"  JSON: {Path(args.json).resolve()}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
