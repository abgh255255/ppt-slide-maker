#!/usr/bin/env python3
"""Automated design score — a 5-axis visual rubric for a built PPTX (+ rendered pages).

Axes (each 0–5, overall = mean; delivery threshold is 4.0):
  hierarchy    – title/body size contrast, title on every slide, readable density
  composition  – layout variety, whitespace, visual balance, margin discipline
  colour       – neutral/accent ratio, saturated-accent share, text contrast
  typography   – minimum font size, family count, line length, text volume
  originality  – editorial layout mix, full-bleed statements, imagery, asymmetry, motion

It combines structural facts read from the PPTX (python-pptx) with pixel statistics
from the PowerPoint-rendered PNGs when they are available.

Usage
-----
    python design_score.py deck.pptx                 # structural only
    python design_score.py deck.pptx --out qa/       # also reads qa/slide-*.png
    python design_score.py deck.pptx --json score.json --min-score 4.0
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

AXES = ("hierarchy", "composition", "colour", "typography", "originality")

# Layouts that read as "beyond generic cards/bullets"
EDITORIAL_LAYOUTS = {
    "manifesto", "magazine_split", "metric_wall", "process_strip", "annotated_image",
    "bento_mixed", "checklist_cta", "quote_portrait", "section_fullbleed", "compare",
    "pyramid", "cycle", "bento", "split", "timeline", "funnel", "matrix", "waterfall",
    "beforeafter", "gallery", "kpi", "stats", "steps", "team", "table", "chart", "custom",
}
FULLBLEED_STATEMENTS = {"manifesto", "section_fullbleed", "quote_portrait", "checklist_cta",
                        "section", "closing", "quote", "statement", "cta"}
HERO_LAYOUTS = {"cover", "section", "closing", "manifesto", "checklist_cta", "section_fullbleed", "quote_portrait"}


def _rgb(color) -> tuple[int, int, int] | None:
    try:
        if color is None:
            return None
        if color.type is not None and str(color.type) == "MSO_THEME_COLOR.NOT_THEME_COLOR":
            pass
    except Exception:
        pass
    try:
        v = str(color.rgb)
        if len(v) == 6:
            return int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
    except Exception:
        return None
    return None


def _lum(rgb) -> float:
    def ch(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b) -> float:
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _hex_to_rgb(h: str):
    h = str(h).lstrip("#")
    if len(h) != 6:
        return None
    try:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None


def _hsv_sat(r, g, b) -> float:
    mx, mn = max(r, g, b), min(r, g, b)
    return 0.0 if mx == 0 else (mx - mn) / mx


def _family_group(name: str) -> str:
    """Collapse weight-named faces (Vazirmatn Medium/SemiBold, Estedad Display Black) to one family."""
    n = name.strip()
    table = (("Estedad Display", "Estedad Display"), ("EstedadDisplay", "Estedad Display"),
             ("Estedad", "Estedad"), ("Fraunces Display", "Fraunces Display"), ("Fraunces", "Fraunces Display"),
             ("Vazirmatn", "Vazirmatn"), ("Calibri", "Calibri"), ("Arial", "Arial"))
    for key, grp in table:
        if key.lower() in n.lower():
            return grp
    return n


def _walk(shapes):
    for sh in shapes:
        yield sh
        try:
            if sh.shape_type == 6:  # group
                yield from _walk(sh.shapes)
        except Exception:
            pass


def read_structure(pptx: Path) -> dict:
    """Extract per-slide facts from the PPTX + its build report."""
    from pptx import Presentation
    prs = Presentation(str(pptx))
    report = {}
    rp = pptx.with_suffix(".report.json")
    if rp.exists():
        try:
            report = json.loads(rp.read_text(encoding="utf8"))
        except Exception:
            report = {}
    rep_slides = report.get("slides", [])
    slides = []
    for i, slide in enumerate(prs.slides):
        title_sizes, body_sizes, text_sizes = [], [], []
        families, colors, text_runs = [], [], []
        pics = 0
        shapes_n = 0
        chars = 0
        bg = None
        try:
            fill = slide.background.fill
            bg = _rgb(fill.fore_color)
        except Exception:
            bg = None
        if bg is None and rep_slides and i < len(rep_slides):
            pass
        for sh in _walk(slide.shapes):
            try:
                shapes_n += 1
            except Exception:
                pass
            name = (getattr(sh, "name", "") or "").lower()
            try:
                if sh.shape_type == 13:  # PICTURE
                    pics += 1
            except Exception:
                pass
            if not getattr(sh, "has_text_frame", False):
                continue
            for para in sh.text_frame.paragraphs:
                ptxt = "".join(r.text for r in para.runs)
                if not ptxt.strip():
                    continue
                chars += len(ptxt)
                for r in para.runs:
                    t = r.text
                    if not t.strip():
                        continue
                    sz = None
                    try:
                        if r.font.size is not None:
                            sz = float(r.font.size.pt)
                    except Exception:
                        sz = None
                    fam = None
                    try:
                        fam = r.font.name
                    except Exception:
                        fam = None
                    col = _rgb(r.font.color) if r.font.color is not None else None
                    if sz:
                        text_sizes.append(sz)
                        if name.startswith("title") or name.startswith("headline") or name.startswith("hero"):
                            title_sizes.append(sz)
                        else:
                            body_sizes.append(sz)
                    if fam:
                        families.append(_family_group(fam))
                    if col:
                        colors.append(col)
                    text_runs.append((sz or 0, col, t))
        layout = None
        if rep_slides and i < len(rep_slides) and rep_slides[i].get("index") == i + 1:
            layout = rep_slides[i].get("layout")
            hero = bool(rep_slides[i].get("hero"))
            has_timing = bool(rep_slides[i].get("has_timing"))
            effects = int(rep_slides[i].get("entrance_effects") or rep_slides[i].get("effects") or rep_slides[i].get("effect_count") or 0)
        else:
            hero, has_timing, effects = False, False, 0
        title_size = max(title_sizes) if title_sizes else None
        # fallback: largest text on the slide is treated as the title
        if title_size is None and text_sizes:
            title_size = max(text_sizes)
        body = [s for s in body_sizes if s >= 9.5]
        # if title fallback used all sizes, drop the max from body set
        body_med = sorted(body)[len(body) // 2] if body else None
        if body_med is None and text_sizes:
            srt = sorted(text_sizes)
            body_med = srt[len(srt) // 3] if len(srt) > 2 else srt[0]
        slides.append({
            "index": i + 1,
            "layout": layout,
            "hero": hero,
            "has_timing": has_timing,
            "effects": effects,
            "title_size": round(title_size, 1) if title_size else None,
            "body_size": round(body_med, 1) if body_med else None,
            "min_size": round(min(text_sizes), 1) if text_sizes else None,
            "max_size": round(max(text_sizes), 1) if text_sizes else None,
            "families": sorted(set(families)),
            "colors": colors[:80],
            "bg": bg,
            "pictures": pics,
            "shapes": shapes_n,
            "chars": chars,
            "text_count": len(text_runs),
            "sizes_count": len(set(round(s, 1) for s in text_sizes)),
        })
    return {"slides": slides, "report": report}


def read_pixels(pngs: list[Path]) -> list[dict]:
    """Pixel statistics per rendered slide (downscaled, PIL + numpy)."""
    try:
        import numpy as np
        from PIL import Image
    except Exception:
        return []
    stats = []
    for p in pngs:
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            continue
        im = im.resize((320, 180), Image.BILINEAR)
        a = np.asarray(im, dtype=np.float32)
        h, w, _ = a.shape
        # modal background colour = quantised most common colour
        q = (a // 16).astype(np.int32)
        keys = q[:, :, 0] * 256 + q[:, :, 1] * 16 + q[:, :, 2]
        vals, counts = np.unique(keys, return_counts=True)
        bgk = int(vals[counts.argmax()])
        bgq = np.array([(bgk // 256), (bgk // 16) % 16, bgk % 16], dtype=np.float32) * 16 + 8
        dist = np.sqrt(((a - bgq[None, None, :]) ** 2).sum(axis=2))
        ink = dist > 26.0
        ink_share = float(ink.mean())
        whitespace = 1.0 - ink_share
        # saturated accent share
        mx = a.max(axis=2)
        mn = a.min(axis=2)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
        val = mx / 255.0
        accent_share = float(((sat > 0.42) & (val > 0.22) & (mx - mn > 38)).mean())
        # detail / crowding: gradient magnitude
        gx = np.abs(np.diff(a.mean(axis=2), axis=1))
        gy = np.abs(np.diff(a.mean(axis=2), axis=0))
        edge = float((gx > 26).mean() * 0.5 + (gy > 26).mean() * 0.5)
        # horizontal balance of ink (0.5 = centred)
        col = ink.sum(axis=0).astype(np.float32)
        tot = float(col.sum()) or 1.0
        xs = np.arange(w, dtype=np.float32) + 0.5
        cx = float((col * xs).sum() / tot / w)
        row = ink.sum(axis=1).astype(np.float32)
        totr = float(row.sum()) or 1.0
        ys = np.arange(h, dtype=np.float32) + 0.5
        cy = float((row * ys).sum() / totr / h)
        # edge density in content bbox: text-heavy vs airy
        stats.append({
            "whitespace": round(whitespace, 3),
            "ink_share": round(ink_share, 3),
            "accent_share": round(accent_share, 4),
            "edge_density": round(edge, 3),
            "ink_cx": round(cx, 3),
            "ink_cy": round(cy, 3),
            "mean_luma": round(float((0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]).mean() / 255.0), 3),
            "bg": [int(bgq[0]), int(bgq[1]), int(bgq[2])],
        })
    return stats


def _clamp(v: float, lo: float = 0.0, hi: float = 5.0) -> float:
    return max(lo, min(hi, v))


def _lerp_score(v: float, a: float, b: float, lo: float = 2.0, hi: float = 5.0) -> float:
    """Linear map v in [a,b] → [lo,hi] clamped."""
    if b == a:
        return hi
    t = max(0.0, min(1.0, (v - a) / (b - a)))
    return lo + (hi - lo) * t


def score(structure: dict, pixels: list[dict] | None = None) -> dict:
    slides = structure["slides"]
    n = max(1, len(slides))
    pixels = pixels or []
    px_ok = len(pixels) == len(slides) and len(pixels) > 0
    notes: dict[str, list[str]] = {a: [] for a in AXES}

    # ---------------- hierarchy -------------------------------------------------
    ratios = []
    for s in slides:
        if s["title_size"] and s["body_size"]:
            ratios.append(s["title_size"] / max(8.0, s["body_size"]))
    med_ratio = sorted(ratios)[len(ratios) // 2] if ratios else 0
    titles = sum(1 for s in slides if s["title_size"] and (s["title_size"] >= 22 or s.get("hero")))
    title_share = titles / n
    h_score = _lerp_score(med_ratio, 1.0, 1.9, 1.5, 5.0)
    h_score = min(h_score, 2.2 + 2.8 * title_share)
    # spacing rhythm: sizes per slide (2–4 distinct sizes is calm, >6 is noisy)
    avg_sizes = sum(s["sizes_count"] for s in slides) / n
    if avg_sizes > 7:
        h_score -= min(1.2, (avg_sizes - 7) * 0.25)
        notes["hierarchy"].append(f"avg {avg_sizes:.1f} distinct font sizes per slide feels noisy (aim 3–5)")
    if px_ok:
        mean_ink = sum(p["ink_share"] for p in pixels) / len(pixels)
        if mean_ink > 0.55:
            h_score -= 0.4
            notes["hierarchy"].append(f"high average ink coverage {mean_ink:.2f}: slides feel crowded")
    if title_share < 1:
        notes["hierarchy"].append(f"only {titles}/{n} slides carry a large title")
    notes["hierarchy"].insert(0, f"median title/body size ratio {med_ratio:.2f}, titles on {titles}/{n} slides, avg {avg_sizes:.1f} sizes/slide")

    # ---------------- composition ----------------------------------------------
    layouts = [s["layout"] for s in slides if s.get("layout")]
    uniq_layouts = len(set(layouts))
    variety = uniq_layouts / max(1, min(8, len(layouts))) if layouts else 0.55
    c_score = 2.0 + 2.4 * min(1.0, variety)
    if px_ok:
        ws = [p["whitespace"] for p in pixels]
        mean_ws = sum(ws) / len(ws)
        # ideal whitespace balance 0.45–0.85; too much is empty, too little is dense
        if mean_ws < 0.35:
            c_score -= 0.9
            notes["composition"].append(f"low whitespace {mean_ws:.2f} (target 0.5–0.85)")
        elif mean_ws > 0.93:
            c_score -= 0.5
            notes["composition"].append(f"slides look empty (whitespace {mean_ws:.2f})")
        else:
            c_score += 0.35
        # balance: content should not be glued to one edge on most slides
        offs = [abs(p["ink_cx"] - 0.5) for p in pixels]
        mean_off = sum(offs) / len(offs)
        if mean_off > 0.22:
            c_score -= 0.4
            notes["composition"].append(f"ink centroid drifts far from centre (avg {mean_off:.2f})")
        elif mean_off >= 0.04:
            c_score += 0.3
        # detail/edge crowding
        mean_edge = sum(p["edge_density"] for p in pixels) / len(pixels)
        if mean_edge > 0.30:
            c_score -= 0.4
            notes["composition"].append(f"very busy detail density {mean_edge:.2f}")
        notes["composition"].insert(0, f"{uniq_layouts} distinct layouts, whitespace {mean_ws:.2f}, edge density {mean_edge:.2f}, avg centroid offset {mean_off:.2f}")
    else:
        notes["composition"].insert(0, f"{uniq_layouts} distinct layouts (no rendered pages supplied — pixel checks skipped)")

    # ---------------- colour ----------------------------------------------------
    cols = []
    for s in slides:
        cols.extend(s["colors"])
    sat_shares = [p["accent_share"] for p in pixels] if px_ok else []
    col_score = 3.4
    if px_ok:
        mean_acc = sum(sat_shares) / len(sat_shares)
        if 0.02 <= mean_acc <= 0.30:
            col_score = _lerp_score(mean_acc, 0.015, 0.11, 3.3, 5.0) if mean_acc <= 0.11 else 5.0 - max(0.0, (mean_acc - 0.22)) * 9.0
            col_score = _clamp(col_score, 2.8, 5.0)
        elif mean_acc < 0.02:
            col_score = 2.8
            notes["colour"].append(f"almost no chromatic accent ({mean_acc * 100:.1f}% of pixels) — deck reads monochrome")
        else:
            col_score = 2.6
            notes["colour"].append(f"accent share {mean_acc * 100:.0f}% is loud — reduce saturated fills")
        notes["colour"].insert(0, f"saturated accent share {mean_acc * 100:.1f}% of pixels (target 2–28%)")
    else:
        notes["colour"].insert(0, "accent-share check skipped (no rendered pages)")
    # contrast of text colours against each slide's background (where known)
    ok_c, tot_c = 0, 0
    for i, s in enumerate(slides):
        # the real background is the rendered modal colour when available (covers full-bleed shapes)
        bg = (tuple(pixels[i]["bg"]) if px_ok and i < len(pixels) and pixels[i].get("bg")
              else (s["bg"] or ((0, 0, 0) if s.get("hero") else None)))
        if not s["colors"]:
            continue
        for col in s["colors"][:24]:
            tot_c += 1
            if bg and contrast(col, bg) >= 3.0:
                ok_c += 1
    if tot_c:
        ratio_ok = ok_c / tot_c
        col_score = _clamp(col_score - (1.0 - ratio_ok) * 1.2)
        notes["colour"].append(f"{ok_c}/{tot_c} sampled text colours reach ≥3:1 contrast against the slide background")

    # ---------------- typography ------------------------------------------------
    mins = [s["min_size"] for s in slides if s["min_size"]]
    body_mins = [s["body_size"] for s in slides if s["body_size"]]
    fam_set = set()
    for s in slides:
        fam_set.update(s["families"])
    tiny = sum(1 for v in mins if v < 9.0)
    low_body = sum(1 for v in body_mins if v < 11.0)
    t_score = 5.0
    if tiny:
        t_score -= min(1.5, tiny * 0.4)
        notes["typography"].append(f"{tiny} slide(s) carry text below 9pt")
    if low_body:
        t_score -= min(1.2, low_body * 0.22)
        notes["typography"].append(f"{low_body} slide(s) have body text below 11pt")
    if len(fam_set) > 3:
        t_score -= min(1.0, (len(fam_set) - 3) * 0.35)
        notes["typography"].append(f"{len(fam_set)} font families in use (target ≤3: body + display + optional serif)")
    chars = [s["chars"] for s in slides]
    avg_chars = sum(chars) / n
    max_chars = max(chars) if chars else 0
    if avg_chars > 420:
        t_score -= min(0.9, (avg_chars - 420) / 400)
        notes["typography"].append(f"dense text: avg {avg_chars:.0f} chars/slide (aim < 380)")
    if max_chars > 900:
        t_score -= 0.4
        notes["typography"].append(f"one slide carries {max_chars} characters — consider splitting")
    t_score = _clamp(t_score, 1.5, 5.0)
    notes["typography"].insert(0, f"min size {min(mins) if mins else '-'}pt, body median {sorted(body_mins)[len(body_mins) // 2] if body_mins else '-'}pt, families: {', '.join(sorted(fam_set)) or '-'}, avg {avg_chars:.0f} chars/slide")

    # ---------------- originality -----------------------------------------------
    lay_set = set(layouts)
    editorial_mix = len(lay_set & EDITORIAL_LAYOUTS) / max(1, min(7, len(lay_set) or 1))
    fullbleed = sum(1 for s in slides if (s.get("layout") in FULLBLEED_STATEMENTS))
    has_editorial_statement = any(s.get("layout") in {"manifesto", "section_fullbleed", "quote_portrait", "checklist_cta"} for s in slides)
    imgs = sum(s["pictures"] for s in slides) / n
    anim = sum(1 for s in slides if s.get("has_timing")) / n
    effects = sum(s["effects"] for s in slides) / n
    o_score = 1.8
    o_score += 1.3 * min(1.0, editorial_mix)
    if has_editorial_statement:
        o_score += 0.55
    elif fullbleed >= 2:
        o_score += 0.3
    o_score += 0.75 * min(1.0, imgs / 0.9)
    o_score += 0.35 * min(1.0, anim / 0.9)
    o_score += 0.25 * min(1.0, (effects / n) / 1.6)
    if imgs < 0.35:
        o_score -= 0.35
        notes["originality"].append(f"little imagery ({imgs:.1f} picture shapes per slide) — decks can feel like pure text")
    if not has_editorial_statement and "manifesto" not in lay_set:
        notes["originality"].append("no full-bleed editorial statement mid-deck (manifesto / section_fullbleed / quote_portrait)")
    if len(lay_set) <= 3:
        o_score -= 0.5
        notes["originality"].append("only ≤3 layout types used — composition variety is low")
    o_score = _clamp(o_score, 1.0, 5.0)
    notes["originality"].insert(0, f"{len(lay_set & EDITORIAL_LAYOUTS)} editorial layouts, {fullbleed} full-bleed slides, {imgs:.2f} pictures/slide, animated {anim * 100:.0f}%, avg {effects:.1f} effects/slide")

    axes = {
        "hierarchy": round(_clamp(h_score, 1.0, 5.0), 2),
        "composition": round(_clamp(c_score, 1.0, 5.0), 2),
        "colour": round(_clamp(col_score, 1.0, 5.0), 2),
        "typography": round(t_score, 2),
        "originality": round(o_score, 2),
    }
    overall = round(sum(axes.values()) / len(axes), 2)
    weak = [a for a in AXES if axes[a] < 4.0]
    return {
        "axes": axes,
        "overall": overall,
        "threshold": 4.0,
        "pass": overall >= 4.0,
        "weak_axes": weak,
        "notes": notes,
        "slide_count": len(slides),
        "pixel_stats_used": px_ok,
        "per_slide": [{k: s[k] for k in ("index", "layout", "title_size", "body_size", "min_size", "pictures", "chars")}
                      | ({"pixels": pixels[i]} if px_ok and i < len(pixels) else {})
                      for i, s in enumerate(slides)],
    }


def score_deck(pptx: str | Path, pngs: list[Path] | None = None) -> dict:
    pptx = Path(pptx)
    structure = read_structure(pptx)
    if pngs is None:
        pngs = sorted(pptx.parent.glob("slide-*.png"))
    pixels = read_pixels(pngs) if pngs else []
    return score(structure, pixels)


def format_report(res: dict) -> str:
    lines = ["Design score (5-axis rubric, threshold 4.0):"]
    for a in AXES:
        bar = "█" * int(round(res["axes"][a] * 2))
        flag = "" if res["axes"][a] >= 4.0 else "  ← improve"
        lines.append(f"  {a:<12} {res['axes'][a]:4.2f}  {bar}{flag}")
    lines.append(f"  {'OVERALL':<12} {res['overall']:4.2f}  {'PASS' if res['pass'] else 'BELOW THRESHOLD'}")
    for a in AXES:
        for nt in res["notes"][a]:
            lines.append(f"    [{a}] {nt}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Score a PPTX against the 5-axis design rubric.")
    ap.add_argument("pptx")
    ap.add_argument("--pngs", help="directory with rendered slide PNGs (default: alongside the pptx)")
    ap.add_argument("--json", help="write JSON report to this path")
    ap.add_argument("--min-score", type=float, default=4.0, help="fail (exit 1) below this overall score")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    pptx = Path(args.pptx)
    if not pptx.exists():
        print(f"ERROR: {pptx} not found", file=sys.stderr)
        return 2
    pngs = None
    if args.pngs:
        pngs = sorted(Path(args.pngs).glob("slide-*.png"))
    res = score_deck(pptx, pngs)
    res["threshold"] = args.min_score
    res["pass"] = res["overall"] >= args.min_score
    if args.json:
        Path(args.json).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf8")
    if not args.quiet:
        print(format_report(res))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
