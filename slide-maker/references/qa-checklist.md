# QA checklist & troubleshooting

The QA loop is `build → render_qa.py → look at pixels → fix → repeat`. Looking matters:
automated checks catch broken XML, only your eyes catch a wrapped title.

## Automated signals (first, always)

`validate_pptx.py` (also run by `build_deck.py --validate` and by `render_qa.py`) writes
the static findings, `render_qa.py` writes `out/deck_qa/inspect_summary.txt` (from real
PowerPoint COM) and `deck.report.json` (from the builder). Check:

| Check | Expected |
|---|---|
| `slides=` in build output | matches the spec length |
| `validate: errors=` / `static validation: errors=` | `0` — broken package/XML, fix before anything else |
| `warnings=` | read every one (`overflow`, `overlap`, `typography`, `content`); fix, do not ship unexplained |
| `notes=` | advisories: small type 8.5-9.5 pt, pictures without alt text, layered text boxes (check only dense slides) |
| `morph_transitions` / `morph slides` | `N-1` (slide 1 Fade, 2..N Morph 3954) when `morph` is on |
| `animated_slides` / `animated slides` | `N` when `motion` is on; 0 when `--no-motion` |
| per slide `effects=` | `> 0` for animated slides; hero slides 4-9, dense slides up to ~10 |
| `entry_effect` | `3849` on slide 1, `3954` on slides 2..N |
| `credits[]` | every sourced photo listed; empty for procedural art / user images |
| `inspect.json` opens | if PowerPoint refused the file, see Troubleshooting |

If PowerPoint export fails, the build itself is fine — fix the file first, never skip
the visual QA and deliver blind.

### Static validation (`validate_pptx.py`) — what the areas mean

| Area | Level | Meaning / fix |
|---|---|---|
| `zip`, `xml`, `package`, `content-types`, `relationships` | error | broken OOXML package: missing part content type, dangling relationship, wrong slide count, bad zip. Rebuild or repair the part; PowerPoint will refuse these files. |
| `charts` | error / warn | missing plot area, series without `c:val`, uncached values, `c:dLblPos` inside a doughnut series or a hole outside 10-90 (PowerPoint refuses these). Use `deckkit.add_chart` or remove the offending XML. |
| `geometry` | warn | zero-size shape or a shape past the slide edge (tolerance 0.02 in). Usually a layout math bug or an explicit `set-position`. |
| `overflow` | warn | estimated text height (bundled font metrics, per-run sizes, 2% slack) exceeds the box by >4 pt, or an unbreakable word is wider than the box. Shorten copy, raise `h`, or change layout. |
| `overlap` | note | two text-bearing boxes overlap >30% of the smaller one. Often intentional layering (a body box behind a source line); look at that slide full size — if text actually collides it is a `warn`-level layout bug in the render. |
| `typography` | warn < 8.5 pt, note < 9.5 pt | fixed-point sizes only; tiny footers/page numbers at 8.5-9 pt are accepted, body text below 11 pt on a dense slide should be cut or moved to a roomier layout. |
| `content` | warn | placeholder / filler words (`lorem`, `TODO`, `xxx`, `[insert`, `click to add`, «متن جایگزین» …) in slide text, tables or notes. |
| `accessibility` | note | picture still carries only its file name as description. Add `alt`/`image_alt` in the spec, or `edit_deck.py set-alt`; mark decorative pictures with `""`. |

`--strict` turns warnings into exit 1 (use in a loop); `--json report.json` saves every
finding with slide number and shape name. `inspect_pptx.py deck.pptx --placeholders`
does a second, independent placeholder sweep and `--titles` prints the ghost deck.

### Theme contrast (`theme_audit.py`)

Run after editing `assets/themes.json` (or when adding a theme). It checks the text /
background pairs the layouts use against WCAG: 4.5:1 for text, 3:1 for the accent as a
graphic (charts/swatches). `ok` = all pairs pass; `check` = a pair is 3-4.5:1 and only
safe for large/bold text; `FAIL` = a pair is below 3:1. All 8 bundled themes currently
pass; if a new theme fails, darken the foreground token until it passes.

## Visual checklist (read the contact sheet, then dense slides full size)

### Global
- [ ] Contact sheet reads as one system: same margins, chrome positions, title weight,
      accent colour across all slides.
- [ ] Rhythm: no long run of same-density slides; hero slides (dark cover/section/closing)
      break the deck into parts; dense slides separated by statement/section/stats.
- [ ] Page numbers count correctly, use Persian digits on `fa`, sit at the bottom-end
      corner. Progress bar grows on each slide. Section label changes only where the
      story changes.
- [ ] All text uses Vazirmatn (Persian) / Poppins (Latin) — no visible fallback font
      (Calibri/Arial look) anywhere. Missing fonts = run `setup_fonts.py`.
- [ ] No element touches or crosses the slide edge; nothing under the footer line.
- [ ] Text stays readable on every surface: body on cards, labels on primary/secondary
      fills, muted text on dark cards. Check contrast with `theme_audit.py` when a
      theme/token changes (body pairs ≥ 4.5:1).
- [ ] Content photos carry `image_alt`; generated art, backgrounds and icons stay
      decorative (no redundant alt text). `validate_pptx.py` should show 0 pictures
      without alt text other than deliberate decorative art.
- [ ] Leftover placeholder words: `validate_pptx.py` content warnings = 0 and
      `inspect_pptx.py --placeholders` reports none.
- [ ] Ghost deck: `inspect_pptx.py --titles` reads as a coherent one-line-per-slide
      argument; no two consecutive slides say the same thing.

### Text & overflow
- [ ] Every title is one line (or an intentional `\n`). A title that wrapped
      unintentionally (2 lines where 1 was designed) → shorten it.
- [ ] No clipped or truncated text in cards, pills, stat labels, contact pills, table
      cells, chart labels.
- [ ] No text shrunk to unreadable size („tiny body") — if the fitter had to go below
      ~80 %, cut the copy.
- [ ] Email / URL / handle pills stay on one line (closing, team notes).
- [ ] Eyebrow does not collide with the title; lede not overlapped by content.
- [ ] `compare`: all items have room for 1-2 lines, tick icons align with first line;
      verdict bar fits one line.
- [ ] `agenda`: numbers, titles and descriptions align; description aligns under the
      title (RTL: right edges aligned); 2-column mode column order is right→left.
- [ ] `timeline`: label pills don't overlap, cards above/below cards never touch the
      axis; first and last card stay inside margins.

### RTL / Persian
- [ ] Paragraphs right-aligned, bullets on the right, icons on the right of their text.
- [ ] Grid order: first item (list order in the spec) is on the **right** in RTL for
      cards, stats, steps, timeline, agenda, team, table columns, chart categories.
- [ ] Mixed Latin inside Persian (emails, €4M, Ledgerly) renders in logical order, not
      reversed or split oddly.
- [ ] Persian digits in prose & generated numbers; Latin digits only in chart data.
- [ ] ZWNJ rendered as a tight join (می‌شود), not a gap or a box/tofu glyph.

### Layout-specific
- [ ] `cover`: title block clear of the scrim's bright side; meta values fit without
      wrapping into their labels; pill eyebrow fits its text.
- [ ] `stats`: value+unit on one line, no orphan unit; cards have equal height; the
      icon chip, value, label and note are evenly spaced (no big gap at the bottom).
- [ ] `cards`: highlighted card's text contrasts (check muted text on primary fill);
      card footers align; no card taller than the others' text.
- [ ] `features`: grid balanced (4/6/8 items), cells equal, text no longer than 2 lines.
- [ ] `steps`: chevrons between cards, not over them; number badges not clipped; text
      fits within card padding.
- [ ] `chart`: title/legend not clipped; data labels readable (no overlap in doughnut);
      RTL category order reads right→left; chart panel and insight column heights match;
      colours contrast with the panel background; number format matches the story
      (76% not 0.76).
- [ ] `table`: header row text fits (no 2-line headers unless designed), highlighted row
      is the intended one, columns widths respect `col_widths`, first column semibold,
      notes under the table don't collide with the footer.
- [ ] `split`: media card is not stretched (photo undistorted, art fills card), floating
      stat card sits within the media and its text is readable, bullets don't collide
      with the stat card.
- [ ] `statement`: giant quote mark doesn't collide with the eyebrow or text; author
      block pinned at the bottom with accent bar; text vertically balanced.
- [ ] `team`: avatars aligned, initials correct and not wrapping (e.g. «س م»), roles and
      notes fit within the card, cards equal height.
- [ ] `closing`: pills on one line, enough width for the longest contact, dark hero
      scrim keeps text readable over the visual.

## Troubleshooting

### `EXPORT_FAILED: PowerPoint could not open the file`

PowerPoint refuses XML that violates its schema. Isolate the slide first: build a
one-slide deck for each index and export each — the failing layout points at the
culprit. Known causes and fixes seen in this toolkit:

| Cause | Fix |
|---|---|
| `dLblPos` (data-label position) set on a **doughnut** chart | never set `plot.data_labels.position` for doughnut; `deckkit.add_chart` only sets `BEST_FIT` for `pie`. Doughnut labels use default placement. |
| Unknown/empty `c:holeSize` or invalid value | `hole` must be 10-90; patched via XML in `add_chart`. |
| `p:transition` or `p:timing` in the wrong order, or two transitions | `motion.py` inserts in schema order (`cSld, clrMapOvr, transition, timing, extLst`) and strips existing ones. Check with a zip/XML dump of the slide. |
| `<p159:morph>` without `mc:Fallback` fade | `motion.add_transition` always writes the AlternateContent wrapper with a Fade fallback. |
| Duplicate `p:cTn/@id` or `spTgt` pointing at a non-existent shape id | ids come from a per-slide counter; don't hand-edit timing XML without checking. |
| Font/shape with invalid attribute | bisect by slide/XML; rebuild incrementally. |
| Edited file via `edit_deck.py`: broken paragraph XML (`a:pPr` twice, `a:rPr` after `a:t`) or duplicate slide body ids | use the tool, not hand-patched XML; if you hand-edit, keep schema order (`pPr, r, br, fld, endParaRPr`). `set-text` keeps the first `pPr` and copies it only to new paragraphs. `clone` remaps image/chart relationships. |
| Deck built with `--base` shows unexpected master graphics or missing template colours | the template's master/layouts/theme parts are kept, its slides dropped; slide-maker's theme tokens still colour text/shapes and the canvas is forced to 16:9. Check one rendered slide; a mismatched template is better rebuilt as a spec theme. |

`validate_pptx.py` catches most package-level causes (`relationships`, `content-types`,
`charts`, `zip`) before PowerPoint sees the file; run it first when export fails.

Diagnostic snippet (run one slide at a time):

```python
import json, copy, sys, pathlib
sys.path.insert(0, r"scripts")
from build_deck import build_from_spec
import render_qa
spec = json.load(open("deck.json", encoding="utf8"))
tmp = pathlib.Path("diag"); tmp.mkdir(exist_ok=True)
for i, slide in enumerate(spec["slides"]):
    s = copy.deepcopy(spec); s["slides"] = [copy.deepcopy(slide)]
    p = tmp / f"s{i}.pptx"; build_from_spec(s, p, base_dir=".", motion=True)
    try:
        render_qa.export_with_powerpoint(p, tmp / f"s{i}.pdf", None); print(i, slide["layout"], "OK")
    except Exception as e:
        print(i, slide["layout"], "FAIL")
```

### Shapes not where they should be / RTL grid reversed wrongly

`Deck.slots(widths, gap)` is the single source of truth for columns. It lays boxes
left→right in reversed order for RTL and returns the result in reading order, so
output index 0 is the rightmost with `widths[0]`. When debugging, dump the generated
shape names/positions from the pptx XML (text boxes are inside groups — recurse into
`shape_type == 6`), do not trust the screenshot alone for order.

```python
from pptx import Presentation
prs = Presentation("out/deck.pptx")
def walk(shapes, depth=0):
    for sh in shapes:
        print("  " * depth, sh.shape_id, sh.name, sh.left, sh.top, sh.width, sh.height, sh.shape_type)
        if sh.shape_type == 6:
            walk(sh.shapes, depth + 1)
walk(prs.slides[4].shapes)
```

### Text metrics seem off

- In PowerPoint, box widths are fixed; wrapping is PowerPoint's. `estimate_lines` and
  `text_width` use Pillow + the bundled TTF metrics, which approximate but do not
  replicate PowerPoint's shaping. Use `text_width(text, size, weight)` to size boxes
  for single-line pills (add margin + padding). For RTL pills, multiply by ~1.1 when
  the text mixes Persian and Latin digits.
- If Pillow cannot load a bundled font, it returns a default bitmap font and widths
  become nonsense — make sure `assets/fonts/*.ttf` exist.

### Console output garbled / UnicodeEncodeError on Windows

Run with `python -X utf8 script.py` and/or set `$env:PYTHONIOENCODING='utf-8'`.
PowerShell's own console may still show Persian in reversed order — that is only
display, not file content. Always write JSON/PPTX as UTF-8.

### `render_qa.py` exits because PowerPoint is missing / not registered

- It calls `powershell -ExecutionPolicy Bypass -File scripts/export_pptx.ps1` with the
  pptx path, pdf path and inspect path. PowerPoint Desktop must be installed and
  licensed; COM automation fails on the Store/online version.
- If a stale `POWERPNT.EXE` process is stuck after a crash, kill it
  (`taskkill /f /im POWERPNT.EXE`) and retry.
- On a machine without PowerPoint: open the `.pptx` in PowerPoint/LibreOffice manually,
  export to PDF, and inspect visually; `deck.report.json` already gives motion counts.

### Style proposals sheet shows palette cards instead of renders

`propose_styles.py` falls back to `_swatch_cards` when PowerPoint export fails
(`proposals.json → render_error`). On a machine with PowerPoint, fix the export error
above; otherwise the palette cards are still usable to choose a direction, and the real
look is confirmed on the first build.
