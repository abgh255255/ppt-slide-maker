#!/usr/bin/env python3
"""Rehearsal pacing report: estimate speaking time per slide from speaker notes.

Inspired by the presenter-timer / per-slide timing workflows in Slidev,
open-slide and guizang-ppt-skill. Reads a ``deck.json`` and estimates how long
each slide's ``notes`` take to say at a comfortable pace, so you can see which
slides are overloaded before presenting (and trim copy/notes instead of rushing).

Usage::

    python scripts/pacing.py out/deck/deck.json
    python scripts/pacing.py out/deck/deck.json --wpm 140 --target-min 15
    python scripts/pacing.py out/deck/deck.json --out out/deck/pacing.json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

WORD_RE = re.compile(r"[A-Za-z0-9\u0600-\u06FF]+(?:['’\-][A-Za-z0-9\u0600-\u06FF]+)*")


def words(text: str) -> int:
    return len(WORD_RE.findall(text or ""))


def clock(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def analyse(deck: dict, wpm: float = 135.0) -> dict:
    rows = []
    total_w = 0
    total_s = 0.0
    for i, s in enumerate(deck.get("slides", []), 1):
        notes = str(s.get("notes") or "")
        w = words(notes)
        sec = w / wpm * 60.0
        title = str(s.get("title") or s.get("text") or s.get("quote") or "")
        title = " ".join(title.split())
        rows.append({
            "slide": i,
            "layout": s.get("layout", ""),
            "title": title[:60],
            "words": w,
            "seconds": round(sec, 1),
            "has_notes": bool(notes.strip()),
        })
        total_w += w
        total_s += sec
    avg = total_s / len(rows) if rows else 0.0
    for r in rows:
        r["share"] = round(r["seconds"] / total_s, 3) if total_s else 0.0
        r["flag"] = ("no notes" if not r["has_notes"]
                     else "long" if avg and r["seconds"] > avg * 1.6 and r["seconds"] > 45
                     else "")
    return {
        "slides": rows,
        "words": total_w,
        "seconds": round(total_s, 1),
        "clock": clock(total_s),
        "wpm": wpm,
        "avg_seconds": round(avg, 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Estimate speaking time from deck speaker notes")
    ap.add_argument("deck", help="path to deck.json")
    ap.add_argument("--wpm", type=float, default=135.0, help="speaking rate in words/min (default 135)")
    ap.add_argument("--target-min", type=float, default=0, help="optional time budget in minutes")
    ap.add_argument("--out", help="write the report as JSON")
    args = ap.parse_args()
    spec = json.loads(Path(args.deck).read_text(encoding="utf-8-sig"))
    res = analyse(spec, args.wpm)
    rows = res["slides"]
    print(f"Pacing: {len(rows)} slides, {res['words']} words, "
          f"~{res['clock']} at {res['wpm']:.0f} wpm (avg {res['avg_seconds']:.0f}s/slide)")
    header = f"{'#':>2}  {'layout':<15} {'words':>5} {'time':>6}  {'flag':<8} title"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(f"{r['slide']:>2}  {r['layout']:<15} {r['words']:>5} {clock(r['seconds']):>6}  "
              f"{r['flag']:<8} {r['title']}")
    if args.target_min:
        budget = args.target_min * 60.0
        diff = res["seconds"] - budget
        verdict = "OK" if diff <= 0 else f"OVER by {clock(diff)}"
        print(f"Target {args.target_min:g} min -> {verdict}")
        res["target_minutes"] = args.target_min
        res["over_seconds"] = round(max(0.0, diff), 1)
    if args.out:
        outp = Path(args.out)
        outp.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        print(f"Wrote {outp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
