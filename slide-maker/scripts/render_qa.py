#!/usr/bin/env python3
"""Render a PPTX with real PowerPoint and build QA artifacts.

Pipeline
--------
1. PowerShell + PowerPoint COM exports the deck to PDF and writes an inspection JSON
   (per-slide transition effect, entrance-effect count, shape count, timing).
2. PyMuPDF rasterizes each PDF page to PNG.
3. Pillow builds a labeled contact sheet for fast visual review.

Usage
-----
    python render_qa.py deck.pptx --out-dir qa/ [--dpi 100] [--cols 2] [--keep-pdf]

On systems without PowerPoint the script exits with a clear message instead of failing
the whole workflow; convert the deck elsewhere (LibreOffice/Keynote) for QA then.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PS1 = HERE / "export_pptx.ps1"

MORPH_EFFECT = {3954: "Morph", 3849: "Fade"}
EFFECT_NAMES = {
    0: "none", 3849: "Fade", 3954: "Morph", 3850: "Push", 3851: "Wipe", 3852: "Split",
    3853: "Reveal", 3854: "RandomBars", 3855: "Shape", 3856: "Uncover", 3857: "Cover",
    3858: "Flash", 3859: "Cut", 3860: "Dissolve", 3861: "Checkerboard", 3862: "Blinds",
    3863: "Clock", 3864: "Iris", 3865: "Plus", 3866: "Random", 3867: "Strips", 3868: "Wedge",
    3869: "Wheel", 3870: "Zoom",
}


def export_with_powerpoint(pptx: Path, pdf: Path, inspect_json: Path | None = None) -> dict | None:
    if os.name != "nt":
        return None
    exe = shutil.which("powershell") or shutil.which("pwsh")
    if not exe or not PS1.exists():
        return None
    cmd = [exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PS1), "-Pptx", str(pptx.resolve()), "-Pdf", str(pdf.resolve())]
    if inspect_json is not None:
        cmd += ["-InspectJson", str(inspect_json.resolve())]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or "EXPORT_OK" not in (proc.stdout or ""):
        raise RuntimeError(f"PowerPoint export failed: {proc.stderr.strip() or proc.stdout.strip()}")
    if inspect_json is not None and inspect_json.exists():
        return json.loads(inspect_json.read_text(encoding="utf-8-sig"))
    return None


def rasterize(pdf: Path, out_dir: Path, dpi: int = 100, prefix: str = "slide") -> list[Path]:
    try:
        import pymupdf
    except Exception:  # older PyMuPDF
        import fitz as pymupdf  # type: ignore
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf))
    paths: list[Path] = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=dpi)
        p = out_dir / f"{prefix}-{i + 1:02d}.png"
        pix.save(str(p))
        paths.append(p)
    doc.close()
    return paths


def contact_sheet(images: list[Path], out_path: Path, cols: int = 2, thumb_w: int = 760, pad: int = 26,
                  bg: str = "#E9E6DF", label: bool = True, labels: list[str] | None = None) -> Path:
    from PIL import Image, ImageDraw, ImageFont
    if not images:
        raise ValueError("no images for contact sheet")
    thumbs = [Image.open(p).convert("RGB") for p in images]
    tw = thumb_w
    th = int(round(tw * thumbs[0].height / thumbs[0].width))
    rows = (len(thumbs) + cols - 1) // cols
    label_h = 30 if label else 0
    sheet_w = pad + cols * (tw + pad)
    sheet_h = pad + rows * (th + label_h + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = None
    for cand in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            font = ImageFont.truetype(cand, 17)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()
    for i, img in enumerate(thumbs):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + label_h + pad)
        if img.size != (tw, th):
            img = img.resize((tw, th), Image.LANCZOS)
        # subtle frame
        draw.rectangle([x - 2, y - 2, x + tw + 2, y + th + 2], fill="#C9C4B8")
        sheet.paste(img, (x, y))
        if label:
            text = (labels[i] if labels and i < len(labels) else f"Slide {i + 1}")
            draw.text((x + 4, y + th + 6), text, fill="#3A3A38", font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=90)
    return out_path


def summarize_inspection(info: dict | None) -> str:
    if not info:
        return "PowerPoint inspection unavailable"
    lines = [f"PowerPoint opened the deck: {info['slide_count']} slides, notes={info.get('has_notes')}"]
    morph = 0
    animated = 0
    for s in info["slides"]:
        eff = s.get("entry_effect", 0)
        name = MORPH_EFFECT.get(eff) or EFFECT_NAMES.get(eff) or str(eff)
        if eff == 3954:
            morph += 1
        if s.get("effect_count", 0):
            animated += 1
        lines.append(f"  slide {s['index']:02d}: shapes={s['shapes']:3d} effects={s['effect_count']:2d} transition={name} ({eff}) dur={s.get('duration_ms')}ms")
    lines.append(f"  => morph slides: {morph}, animated slides: {animated}")
    return "\n".join(lines)


def static_validation(pptx: Path, out_dir: Path) -> str:
    """Run validate_pptx (OOXML package + geometry/overflow checks) and save its JSON."""
    try:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import validate_pptx
        rep, counts = validate_pptx.validate(pptx)
    except Exception as exc:  # never let QA rendering fail because of the linter
        return f"Static validation unavailable: {exc}"
    (out_dir / "static_validation.json").write_text(
        json.dumps({"file": str(pptx.resolve()), "counts": counts, "findings": rep.items}, ensure_ascii=False, indent=2),
        encoding="utf8")
    lines = [f"Static validation: errors={len(rep.errors)} warnings={len(rep.warnings)} notes={len(rep.infos)}"]
    for level, items in (("ERROR", rep.errors), ("WARN", rep.warnings)):
        for it in items[:25]:
            where = ", ".join(x for x in (f"slide {it['slide']}" if it.get("slide") else "",
                                         repr(it["shape"]) if it.get("shape") else "") if x)
            lines.append(f"  {level:<5} [{it['area']}]{' (' + where + ')' if where else ''} {it['message']}")
        if len(items) > 25:
            lines.append(f"  ... {len(items) - 25} more {level} findings (see static_validation.json)")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render PPTX with PowerPoint and build QA images.")
    ap.add_argument("pptx")
    ap.add_argument("--out-dir", help="directory for PDF, PNGs, contact sheet, inspect.json (default: <pptx stem>_qa)")
    ap.add_argument("--dpi", type=int, default=100)
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--thumb-width", type=int, default=760)
    ap.add_argument("--keep-pdf", action="store_true", default=True)
    ap.add_argument("--no-sheet", action="store_true")
    ap.add_argument("--no-inspect", action="store_true")
    ap.add_argument("--no-static-check", action="store_true", help="skip validate_pptx (OOXML + geometry checks)")
    ap.add_argument("--no-design-score", action="store_true", help="skip the 5-axis design score")
    args = ap.parse_args()
    pptx = Path(args.pptx)
    if not pptx.exists():
        print(f"ERROR: {pptx} not found", file=sys.stderr)
        return 2
    out_dir = Path(args.out_dir) if args.out_dir else pptx.with_name(pptx.stem + "_qa")
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf = out_dir / (pptx.stem + ".pdf")
    inspect_json = None if args.no_inspect else out_dir / "inspect.json"
    info = export_with_powerpoint(pptx, pdf, inspect_json)
    if info is None:
        print("Could not render with PowerPoint on this machine. Use LibreOffice/Keynote manually.")
        return 3
    pngs = rasterize(pdf, out_dir, dpi=args.dpi)
    sheet = None
    if not args.no_sheet:
        sheet = contact_sheet(pngs, out_dir / "contact_sheet.png", cols=args.cols, thumb_w=args.thumb_width)
    summary = summarize_inspection(info)
    print(summary)
    static_txt = ""
    if not args.no_static_check:
        static_txt = static_validation(pptx, out_dir)
        print(static_txt)
    design_txt = ""
    if not args.no_design_score:
        try:
            if str(HERE) not in sys.path:
                sys.path.insert(0, str(HERE))
            import design_score
            res = design_score.score_deck(pptx, pngs)
            (out_dir / "design_score.json").write_text(
                json.dumps(res, ensure_ascii=False, indent=2), encoding="utf8")
            design_txt = design_score.format_report(res)
            print(design_txt)
            if not res["pass"]:
                print("DESIGN GATE: below 4.0 - fix the weak axes before delivering.")
        except Exception as exc:  # never let QA fail because the rubric crashed
            design_txt = f"Design score unavailable: {exc}"
            print(design_txt)
    print(f"PDF: {pdf}")
    print(f"PNGs: {len(pngs)} in {out_dir}")
    if sheet:
        print(f"Contact sheet: {sheet}")
    # persist a compact summary next to artifacts
    full = "\n\n".join(x for x in (summary, static_txt, design_txt) if x)
    (out_dir / "inspect_summary.txt").write_text(full + "\n", encoding="utf8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
