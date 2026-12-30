#!/usr/bin/env python3
"""List every slide layout the builder can draw, for a user-facing menu.

Usage:
    python scripts/list_layouts.py            # grouped table (core + pattern)
    python scripts/list_layouts.py --keys     # comma-separated keys only
    python scripts/list_layouts.py --group core|pattern
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layouts import LAYOUTS  # noqa: E402

# key -> (group, when to use it)
INFO = {
    "cover": ("core", "title slide (hero): eyebrow, title, subtitle, meta, art"),
    "agenda": ("core", "roadmap of the talk: 3-6 items with short descriptions"),
    "section": ("core", "part divider (hero): number, kicker, title, desc"),
    "statement": ("core", "one big belief or sentence, optional author/role"),
    "cards": ("core", "2-4 parallel ideas; one card can be highlight"),
    "features": ("core", "4/6/8 short capabilities in a compact grid"),
    "steps": ("core", "3-5 step process with numbered badges"),
    "timeline": ("core", "4-5 dated milestones on a horizontal axis"),
    "stats": ("core", "3-4 big numbers with labels and notes"),
    "split": ("core", "text column + media card + optional floating stat"),
    "compare": ("core", "A vs B panels with a verdict line"),
    "chart": ("core", "native editable chart + insight column"),
    "table": ("core", "3-5 columns x up to 7 rows, highlight a row"),
    "team": ("core", "3-4 people cards with photos or initials"),
    "closing": ("core", "thank-you / contact slide (hero)"),
    "quote": ("pattern", "portrait + large quote with attribution"),
    "bento": ("pattern", "4-8 mixed-size tiles, first tile 2x2 hero"),
    "matrix": ("pattern", "2x2 prioritisation with axes and optional insight"),
    "funnel": ("pattern", "3-5 conversion stages with rate chips"),
    "pyramid": ("pattern", "3-6 hierarchy or capability layers"),
    "roadmap": ("pattern", "Gantt-style plan with periods, progress, milestones"),
    "waterfall": ("pattern", "bridge from one total to another"),
    "cycle": ("pattern", "4-step loop around a centre stat"),
    "gallery": ("pattern", "1-8 image tiles with captions or tags"),
    "beforeafter": ("pattern", "two image panels before -> after + verdict"),
    "kpi": ("pattern", "2-8 metric tiles with deltas, sparklines, goal bars"),
    "cta": ("pattern", "next steps with owners/dates + action bar"),
    "manifesto": ("editorial", "full-bleed typographic statement (tone: dark/primary/accent/paper)"),
    "magazine_split": ("editorial", "asymmetric text column + large media panel with stat/caption"),
    "section_fullbleed": ("editorial", "chapter divider over full-bleed imagery"),
    "metric_wall": ("editorial", "3-6 big numerals on a wall with labels and notes"),
    "process_strip": ("editorial", "horizontal strip of 3-5 phases with rules and chips"),
    "annotated_image": ("editorial", "large visual with numbered annotation callouts"),
    "bento_mixed": ("editorial", "mixed-size tiles (media + text) tiling the grid with no gaps"),
    "checklist_cta": ("editorial", "checklist of actions with owner/time chips + closing bar"),
    "quote_portrait": ("editorial", "full-bleed portrait/art with a large overlaid quote"),
    "custom": ("custom", "12-column JSON grid composed from typed blocks (text/card/stat/image/list/bar/...)"),
}


def main() -> int:
    ap = argparse.ArgumentParser(description="List slide layouts available in slide-maker.")
    ap.add_argument("--keys", action="store_true", help="print only the layout keys")
    ap.add_argument("--group", choices=["core", "pattern", "editorial", "custom"], help="show one group only")
    args = ap.parse_args()

    keys = [k for k in LAYOUTS if k in INFO]
    order = {"core": 0, "pattern": 1, "editorial": 2, "custom": 3}
    keys.sort(key=lambda k: (order.get(INFO[k][0], 9), list(INFO).index(k)))
    if args.group:
        keys = [k for k in keys if INFO[k][0] == args.group]

    if args.keys:
        print(",".join(keys))
        return 0

    w = max(len(k) for k in keys)
    last = None
    for k in keys:
        grp, use = INFO[k]
        if grp != last:
            print(f"\n[{grp} layouts]")
            last = grp
        print(f"  {k.ljust(w)}  {use}")
    print(f"\n{len(keys)} layouts. Pick per slide; a layout can repeat only if the content differs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
