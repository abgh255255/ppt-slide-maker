#!/usr/bin/env python3
"""WCAG contrast audit of the bundled themes (assets/themes.json).

Every theme is checked on the text/background pairs the layouts actually use:
body copy, muted/secondary text, hero text on the dark hero colours, labels on
primary, chips on secondary and accents on paper/surface.

Thresholds (WCAG 2.1):
  * 4.5:1  normal text (AA)          -> pass
  * 3.0:1  large / bold display text -> "large-only" (use only at >=18.66px bold or 24px)
  * <3.0:1 even large text is hard to read -> fail

Usage
-----
    python theme_audit.py                    # audit all themes
    python theme_audit.py --theme sage-paper
    python theme_audit.py --json report.json
    python theme_audit.py --theme sage-paper --fix    # print darker/lighter suggestions

Exit code: 0 = no pair below 3.0, 1 = at least one pair below 3.0, 2 = bad input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEMES_PATH = HERE.parent / "assets" / "themes.json"

# (foreground key, background key, role, minimum ratio)
PAIRS = [
    ("ink", "bg", "body on page", 4.5),
    ("ink", "bg_alt", "body on alt page", 4.5),
    ("ink", "surface", "body on card", 4.5),
    ("ink", "primary_tint", "body on tint", 4.5),
    ("muted", "bg", "secondary text on page", 4.5),
    ("muted", "surface", "secondary text on card", 4.5),
    ("primary", "bg", "primary label on page", 4.5),
    ("primary", "surface", "primary label on card", 4.5),
    # accent is a chart/graphic colour, so the WCAG graphical-object ratio (3:1) applies
    ("accent", "bg", "graphic accent on page", 3.0),
    ("accent", "surface", "graphic accent on card", 3.0),
    ("primary_ink", "primary", "text on primary fill", 4.5),
    ("secondary_ink", "secondary", "text on secondary fill", 4.5),
    ("hero_ink", "hero_bg", "hero title", 4.5),
    ("hero_ink", "hero_bg2", "hero title (gradient end)", 4.5),
    ("hero_muted", "hero_bg", "hero secondary text", 4.5),
    ("hero_muted", "hero_bg2", "hero secondary text (gradient end)", 4.5),
]


def _rgb(hex_color: str) -> tuple[float, float, float]:
    v = str(hex_color).strip().lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)
    if len(v) != 6:
        raise ValueError(f"bad colour {hex_color!r}")
    return tuple(int(v[i:i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    r, g, b = (_lin(c) for c in _rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg: str, bg: str) -> float:
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def blend(fg: str, bg: str, alpha: float) -> str:
    """Composite fg over bg at alpha 0..1 (used for muted text with alpha)."""
    fr, fg_, fb = _rgb(fg)
    br, bg_, bb = _rgb(bg)
    r = round((fr * alpha + br * (1 - alpha)) * 255)
    g = round((fg_ * alpha + bg_ * (1 - alpha)) * 255)
    b = round((fb * alpha + bb * (1 - alpha)) * 255)
    return f"#{r:02X}{g:02X}{b:02X}"


def _grade(ratio: float, minimum: float = 4.5) -> str:
    if minimum < 4.5:  # graphical object (chart series / swatch)
        if ratio >= 4.5:
            return "AA"
        return "graphic-ok" if ratio >= minimum else "FAIL"
    if ratio >= 7.0:
        return "AAA"
    if ratio >= minimum:
        return "AA"
    if ratio >= 3.0:
        return "large-only"
    return "FAIL"


def audit_theme(theme_key: str, theme: dict) -> dict:
    colors = theme.get("colors", {})
    rows = []
    for fg_key, bg_key, role, minimum in PAIRS:
        fg, bg = colors.get(fg_key), colors.get(bg_key)
        if not fg or not bg:
            continue
        ratio = contrast(fg, bg)
        rows.append({
            "fg": fg_key, "bg": bg_key, "role": role,
            "fg_color": fg, "bg_color": bg,
            "ratio": round(ratio, 2),
            "level": _grade(ratio, minimum),
            "minimum": minimum,
        })
    return {
        "theme": theme_key,
        "name": theme.get("name_en", theme_key),
        "dark_slides": bool(theme.get("dark_slides")),
        "pairs": rows,
        "fails": [r for r in rows if r["level"] == "FAIL"],
        "large_only": [r for r in rows if r["level"] == "large-only"],
        "passes": all(r["ratio"] >= r["minimum"] for r in rows),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="WCAG contrast audit for bundled themes.")
    ap.add_argument("--themes", default=str(THEMES_PATH), help="path to themes.json")
    ap.add_argument("--theme", action="append", help="audit only this theme key (repeatable)")
    ap.add_argument("--json", metavar="FILE", help="write the full report as JSON")
    ap.add_argument("--quiet", action="store_true", help="print only problems and the summary")
    ap.add_argument("--strict", action="store_true", help="fail (exit 1) if any pair is below the AA minimum")
    args = ap.parse_args()
    path = Path(args.themes)
    if not path.exists():
        print(f"ERROR: {path} not found", file=sys.stderr)
        return 2
    themes = json.loads(path.read_text(encoding="utf8"))
    keys = args.theme or list(themes)
    for k in keys:
        if k not in themes:
            print(f"ERROR: unknown theme {k!r}. Known: {', '.join(themes)}", file=sys.stderr)
            return 2
    sys.stdout.reconfigure(encoding="utf-8")
    reports = []
    bad = False
    for k in keys:
        rep = audit_theme(k, themes[k])
        reports.append(rep)
        hard = bool(rep["fails"])
        bad = bad or hard or (args.strict and not rep["passes"])
        mark = "FAIL" if hard else ("check" if not rep["passes"] else "ok")
        print(f"{k:16s} {base_name(rep):22s} {mark}")
        flags = {"AAA": " ", "AA": " ", "graphic-ok": " ", "large-only": "!", "FAIL": "X"}
        if not args.quiet:
            shown = rep["pairs"]
        elif hard or (args.strict and not rep["passes"]):
            shown = [r for r in rep["pairs"] if r["ratio"] < r["minimum"] or r["level"] == "large-only"]
        else:
            shown = []
        for r in shown:
            print(f"  {flags[r['level']]} {r['ratio']:5.2f}  {r['role']:34s} {r['fg']}({r['fg_color']}) on {r['bg']}({r['bg_color']})  [{r['level']}]")
    print(f"audited {len(reports)} theme(s); " + ("RESULT: FAIL" if bad else "RESULT: PASS"))
    if args.json:
        Path(args.json).write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf8")
        print(f"JSON: {Path(args.json).resolve()}")
    return 1 if bad else 0


def base_name(rep: dict) -> str:
    return str(rep.get("name") or "")[:22]


if __name__ == "__main__":
    raise SystemExit(main())
