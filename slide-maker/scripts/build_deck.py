#!/usr/bin/env python3
"""Build an editable, animated PowerPoint deck from a JSON deck spec.

Usage:
    python build_deck.py deck_spec.json -o output/deck.pptx [--theme saffron-teal]
                          [--no-motion] [--no-morph]

The JSON schema is documented in references/spec-schema.md. Layout names:
cover, agenda, section, statement, cards, features, steps, timeline, stats,
split, compare, chart, table, team, closing.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from deckkit import THEMES, Deck  # noqa: E402


def build_from_spec(spec: dict, out_path: str | Path, base_dir: str | Path | None = None,
                    motion: bool = True, base: str | Path | None = None) -> dict:
    deck = Deck(spec, base_dir=base_dir, motion_on=motion, base=base)
    return deck.build(out_path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build an animated, editable PPTX from JSON.")
    ap.add_argument("spec", nargs="?", help="path to deck spec JSON (UTF-8)")
    ap.add_argument("-o", "--out", help="output .pptx path (default: next to spec, <name>.pptx)")
    ap.add_argument("--theme", help="override theme key (see assets/themes.json)")
    ap.add_argument("--language", help="override language code (fa, en, ...)")
    ap.add_argument("--no-motion", action="store_true", help="disable entrance animations")
    ap.add_argument("--no-morph", action="store_true", help="use fade instead of Morph transitions")
    ap.add_argument("--base", metavar="TEMPLATE", help=".pptx/.potx template: inherit its master, layouts and theme "
                                                       "(its existing slides are dropped; canvas is forced to 16:9)")
    ap.add_argument("--validate", action="store_true", help="run the static OOXML + geometry checks (validate_pptx) after building")
    ap.add_argument("--list-themes", action="store_true", help="print available theme keys and exit")
    args = ap.parse_args()
    if args.list_themes:
        for k, t in THEMES.items():
            print(f"{k:16s} {t['name_en']:18s} {t.get('name_fa', '')}")
        return 0
    if not args.spec:
        ap.error("the following arguments are required: spec")
    spec_path = Path(args.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    meta = spec.setdefault("meta", {})
    if args.theme:
        meta["theme"] = args.theme
    if args.language:
        meta["language"] = args.language
    if args.no_morph:
        meta["morph"] = False
    out = Path(args.out) if args.out else spec_path.with_suffix(".pptx")
    report = build_from_spec(spec, out, base_dir=spec_path.parent, motion=not args.no_motion, base=args.base)
    print(f"Built {report['pptx']}")
    print(f"  slides={len(report['slides'])} theme={report['theme']} ({report['theme_name']}) lang={report['language']}/{report['direction']}")
    print(f"  morph_transitions={report['morph_transitions']} animated_slides={report['animated_slides']}")
    if report.get("base"):
        print(f"  base template={report['base']}")
    if report["credits"]:
        print("  image credits:")
        for c in report["credits"]:
            print("   -", c)
    rc = 0
    if args.validate:
        import validate_pptx
        rep, counts = validate_pptx.validate(out)
        print(f"  validate: errors={len(rep.errors)} warnings={len(rep.warnings)} notes={len(rep.infos)}")
        for level, items in (("ERROR", rep.errors), ("WARN", rep.warnings)):
            for it in items[:20]:
                loc = f"slide {it['slide']}" if it.get("slide") else (it.get("shape") or "")
                print(f"    {level:<5} [{it['area']}] {loc + ' ' if loc else ''}{it['message']}")
            if len(items) > 20:
                print(f"    ... {len(items) - 20} more {level} findings (run validate_pptx.py for the full list)")
        if rep.errors:
            rc = 1
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
