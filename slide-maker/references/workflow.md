# Workflow in detail

This is the long form of the six steps in `SKILL.md`: how to read the user's content,
pick layouts, run the style gate, build, QA and deliver.

## 0. Toolchain check

```bash
python scripts/setup_fonts.py            # once per machine / after font updates
python scripts/build_deck.py --list-themes
python scripts/list_layouts.py
python scripts/propose_styles.py --list-kinds
python scripts/theme_audit.py --quiet    # WCAG contrast of the bundled theme pairs
```

`setup_fonts.py` copies the bundled Vazirmatn (6 faces) and Poppins (4 faces) to the
per-user Windows fonts folder and registers them, so PowerPoint and Pillow both see
them. Re-running is safe. If it cannot write (non-Windows, locked), fonts must be
installed manually from `assets/fonts/` or the deck will fall back to system fonts and
may wrap differently.

Core Python deps: `python-pptx`, `Pillow`, `lxml`, `requests`, `numpy`, `resvg-py`.
QA render (optional but required for delivery): `pymupdf` + desktop PowerPoint on
Windows (the COM script is `scripts/export_pptx.ps1`).

## 1. Analyse the content

Inputs can be a pasted text, a Word/Markdown/PDF file, a URL, a folder of notes, or a
deck to restyle. Read everything first, then fill this short brief (write it down in
your reply or a scratch file):

```
Deck: <working title>
Language: fa (RTL) | en (LTR)   Audience: <who>   Occasion: <meeting / pitch / defence / training>
Kind: business | startup | pitch | academic | creative | tech | finance | luxury | personal
Goal: after this deck the audience should <think / feel / do>.
Length target: <N slides, ~M minutes>
Story spine (one line per slide): 1 cover · 2 agenda · 3 …
Figures table: value | unit | label | source | slide
Assets: <user images, logo, brand colours, fonts supplied?>
```

### Mapping content to slides

| Content you have | Layout | Notes |
|---|---|---|
| Opening title, presenter, date, confidentiality | `cover` | meta 3-4 items |
| "What we'll cover" | `agenda` | 3-6 items; 5-6 without image uses 2 columns |
| A new part of the story | `section` | 1 per 3-5 content slides; sets the section label for the following slides (it persists) |
| 2-4 parallel ideas / pillars / problems | `cards` | one card can be `highlight` |
| 4 / 6 / 8 short capabilities | `features` | icons + 1-line text |
| A 3-5 step process or method | `steps` | chevrons show direction |
| 4-5 dated milestones | `timeline` | labels in pills |
| 3-4 headline numbers (KPIs, traction, results) | `stats` | one number per card; footnote for source/date |
| A belief, quote or one-sentence thesis | `statement` | use before/after heavy slides |
| Text + a strong image or a float stat | `split` | title lives inside the column; no top header |
| Two options, before/after, old vs new | `compare` | right panel is the recommended one; `verdict` |
| Numbers over categories/time | `chart` | native chart; add `insight` + ≤ 4 bullets |
| Many numbers or criteria per row | `table` | ≤ 5 cols × ≤ 7 rows; `highlight_row` |
| Founders / speakers / team | `team` | 3-4 people; photos if supplied |
| Thank you, contacts, next step | `closing` | 2-3 contact pills |
| Customer quote / testimonial / leader spotlight | `quote` | portrait card + quote + attribution; `source` for date/context |
| Many mixed highlights at a glance | `bento` | 4-8 tiles, first tile 2×2 hero; one value per tile |
| Priorities on two axes (impact vs effort, risk vs return) | `matrix` | 4 quadrants in reading order or numeric `x`/`y` chips; optional `insight` |
| Conversion or drop-off stages | `funnel` | 3-5 stages, values, auto conversion chips; optional `insight` |
| Hierarchy, layers, capability stack | `pyramid` | 3-6 layers apex → base; optional description column or `insight` |
| Delivery plan with dates, progress and milestones | `roadmap` | `periods`, tasks with `start`/`end`/`progress`/`milestone`; optional `today` |
| Bridge from one total to another (revenue, budget) | `waterfall` | total + delta bars, ending total; negative values supported |
| Repeating four-step loop / operating rhythm | `cycle` | `center{value,label}` + 4 cards; other counts → grid |
| Photo/evidence mosaic or event recap | `gallery` | 1-8 tiles with captions/tags; use same visual family |
| Old → new transformation with proof | `beforeafter` | two panels + verdict line |
| Dashboard of 2-8 metrics with trends and goals | `kpi` | deltas, sparklines, progress bars; 4 tiles full row |
| Decision ask / next steps with owners and dates | `cta` | action cards + `action{label,note}` |

If the source is a long document, cut it to one idea per slide and put the detail into
`notes` (speaker notes) instead of on the slide. Keep the author's numbers exactly.

### Copy compression

For every slide write: a **message title** (a full sentence with the takeaway), a
**lede** only if the title needs context, and short **item bodies**. Budgets per layout
are in `spec-schema.md`. If a card's body needs more than ~110 Persian characters,
either cut it or split the content into a `split` slide with bullets (which takes more
text). If a title needs more than ~55 Persian characters it will wrap to two lines and
push content down — shorten it.

### Choosing images

| Slide | Default visual |
|---|---|
| cover / section / closing | theme art (no spec needed) — or a user photo/logo |
| agenda | theme art card, or `no_image` for 5-6 items |
| split, quote | the user's image (portrait for `quote`); else a photo if concrete; else art |
| gallery, beforeafter | the user's photos/art; if none, generated art with different seeds/styles per tile |
| bento | icons/values by default; optionally 1-2 photo tiles |
| team | user photos per person; otherwise initials (default) |
| everything else (incl. kpi, matrix, funnel, pyramid, roadmap, waterfall, cycle, cta) | icons only |

Add a photo query only when you can describe a concrete scene in 2-4 English words
("modern office finance", "solar farm sunset", "pottery workshop hands"). Abstract
topics (growth, trust, strategy) look generic as stock photos — use procedural art.

## 2. Style gate (proposals) and layout menu

### Style proposals

```bash
python scripts/propose_styles.py --brief brief.json --out-dir out/proposals
```

Brief fields: `title`, `subtitle`, `kind` (drives the 3 theme picks), `language`,
`brand: {name}`, `meta: [{label, value}]`, `_base_dir`. `pick_themes` spreads the three
candidates across visual families (warm editorial, Swiss flat, dark night, organic…).
The script builds **three slides per candidate theme** from the brief's real content —
a cover, a `cards` sample and a full-bleed `manifesto` sample — using the real theme
layouts, art style and display fonts, renders them through PowerPoint, and composes
`style_proposals.png`: one column per direction with a moodboard (generated art panel +
colour cards + type specimen), the three slide thumbnails, theme name, best-for line,
palette hex swatches and rationale. `proposals.json` contains keys, names, palettes,
moodboard paths and Persian mood/use notes.

For an original art direction (no preset theme fits), propose 3 **art concepts** built
the same way — moodboard + 2 sample slides + colour cards + rationale — and build the
chosen concept with the `custom` layout or a new audited theme entry.

How to present the gate:

- Show `style_proposals.png` (attach it / open it) and name the three options in one
  short line each: palette, mood, what it signals. Mention the `style_proposals.pptx`
  is clickable if they want to see each in full screen. The gate previews the
  *system*, not just the palette — never let a generic proposal through.
- If the user rejects a direction as generic, fix layouts/tokens (not copy) and
  re-run the gate.
- Ask them to reply with a number (or "۱ با هیروی ۲" style mixes). If they say "you
  choose", pick the best fit for kind/audience and continue without waiting.
- If the user already named a theme, gave a brand palette, or said "just build it",
  skip the gate.
- With `--no-render` (or no PowerPoint) the script writes palette cards instead of
  renders — usable, but flat; prefer rendering.

### Layout menu

In the same stop, show the layout catalogue so the user chooses the slide shapes:

```bash
python scripts/list_layouts.py            # 37 layouts: key + one-line use, grouped core/pattern/editorial/custom
python scripts/list_layouts.py --keys     # compact key list
```

How to present it:

- Translate the grouped list into the user's language and cut it to the layouts that
  fit this content (usually 8-14 of the 37), with a one-line use each.
- Add your recommendation: "for each part I suggest …". The user can accept, swap one
  layout, or name a specific layout for a specific slide.
- If the user already named layouts or said "just build it", skip the menu.
- When the picked layout cannot hold the content (copy budgets in
  `spec-schema.md`), say what will change (shorter copy, fewer items, or a partner
  layout) before you build.

## 3. Author `deck.json`

**Markdown shortcut.** If the user hands you an outline, talk notes or Markdown, start
with `md_to_deck.py` (inspired by Slidev / slides / frontend-slides):

```bash
python scripts/md_to_deck.py talk.md -o out/talk/deck.json --theme terracotta
```

It reads optional deck frontmatter (`title, author, language, theme, header_style`),
splits slides on `---`, accepts per-slide frontmatter (`layout, eyebrow, section, tone,
highlight`), `<!-- comments -->` as speaker notes, `#` headings, `-`/`1.` lists (split
`**Title** — text` into `{title, text}`), and `>` pull quotes. Without an explicit
`layout` it infers cover / statement / steps / cards / features / split. Inspect the
output `deck.json`, then upgrade slides to richer layouts (compare, manifesto, bento,
custom …) as the content deserves — the Markdown file is a starting point, not a
constraint.

Start from the closest example and adapt: `examples/strategy-fa/deck.json` (Persian
business report, 16 slides, uses the 15 core layouts),
`examples/pitch-en/deck.json` (English investor pitch, 14 slides, violet-future),
`examples/patterns-fa/deck.json` and `examples/patterns-en/deck.json` (16 slides each,
RTL Persian and LTR English; cover + all 12 pattern layouts + 3 chart stories with
highlight, callout, stacked and scatter charts). Browse
`references/slide-patterns.md` when the idea is not an obvious fit for a core layout.
The golden 10-slide Persian RTL set lives in
`examples/formative-fa/{terracotta,swiss-red,ink-chartreuse}.json` — three art
directions over one content deck (editorial, Swiss, ink night) with speaker notes and
sources; built demos and contact sheets are in the repo under
`demos/formative-assessment-*.pptx` and `docs/preview-formative-*.jpg`. Use them as the
reference for tone, flat themes, editorial layouts and `header_style`.

Order of writing: meta + brand → slides one by one top to bottom, each with `layout`,
`section` (on the first slide of a part, or per slide), `eyebrow`, `title`, content,
`notes`. Then validate the mental checklist: no two identical layouts in a row; hero
slides before major parts; dense slides separated by breathing slides; icons exist in
`assets/icons/`; figures match the source.

Quick sanity checks before building:

```bash
python -c "import json,sys; d=json.load(open('deck.json',encoding='utf8')); from collections import Counter; print(Counter(s['layout'] for s in d['slides']))"
python -c "import sys,json; sys.path.insert(0,'scripts'); import icons; d=json.load(open('deck.json',encoding='utf8')); print(sorted({i.get('icon') for s in d['slides'] for i in (s.get('items') or []) if isinstance(i,dict) and i.get('icon')} - set(icons.list_icons())))"
```

(The second prints names missing from the icon set; fix them before building.)

## 4. Build

```bash
python scripts/build_deck.py deck.json -o out/deck.pptx --validate
# optional: --base corporate-template.pptx   (inherit master/layouts/theme; .potx accepted)
```

Console output: output path, slide count, theme, language/direction, morph count,
animated slide count, credits, base template. A `deck.report.json` is written next to
the pptx. A build error names the slide index and layout; the most common causes are a
missing `layout`, an unknown layout name, or a visual `path` that does not exist (falls
back to art, no error) — real errors are JSON syntax errors and malformed item lists.

With `--base`, the template's existing slides are dropped, its master, layouts and
theme parts stay, and the canvas is forced to 16:9. Use it when the user hands over a
company template (`.pptx`/`.potx`); check one rendered slide to confirm the master's
logo/footer sits where you expect with slide-maker's margins.

## 5. Render & QA

```bash
python scripts/validate_pptx.py out/deck.pptx              # fast, no PowerPoint; --strict, --json
python scripts/inspect_pptx.py out/deck.pptx --titles      # ghost deck: read the titles in order
python scripts/render_qa.py out/deck.pptx --dpi 110 --cols 4 --thumb-width 560
```

Artifacts in `out/deck_qa/`: `deck.pdf`, `slide-01.png`…, `contact_sheet.png`,
`inspect.json`, `inspect_summary.txt`, `static_validation.json`, `design_score.json`.
`inspect_summary.txt` prints per slide: shape count, entrance-effect count, transition
name and EntryEffect id, the static validation summary (errors / warnings / notes) and
the design score summary. `render_qa.py` runs validation and the 5-axis design rubric
automatically; the deck must reach **overall ≥ 4.0** (hierarchy, composition, colour,
typography, originality; any axis below 4 is flagged "improve").

Rehearsal pacing (optional but recommended for talks):

```bash
python scripts/pacing.py out/deck.json --target-min 15
```

Prints words, estimated seconds and cumulative clock per slide from `notes`
(default 135 wpm, `--wpm` to change), flags missing notes and slides > 1.6× the average,
and checks a time budget (`--out pacing.json` for a machine-readable copy).

QA order that catches most issues fast:

1. `validate_pptx.py`: 0 errors; read warnings (overflow, overlapping text boxes, type
   under 8.5 pt, placeholders) and fix them in the spec or with `edit_deck.py` before
   rendering. Notes (8.5-9.5 pt type, pictures without alt text) are optional polish.
2. Ghost deck (`inspect_pptx.py --titles`): reading only the slide titles should give a
   coherent argument; if not, rewrite titles (messages, not labels).
3. `inspect_summary.txt`: `morph slides = N-1`, `animated slides = N`, slide 1 Fade.
4. `contact_sheet.png`: scan for overlap, overflow, empty space, rhythm (variety of
   layouts), consistent chrome, plain-looking slides.
5. Full-size PNGs for dense slides: table, compare, chart, cards, timeline, team,
   matrix, roadmap, waterfall, kpi, funnel, cycle, plus cover and closing. In RTL
   decks inspect the mirrored axes/bars/cards explicitly (see the RTL section of
   `qa-checklist.md`). Check each against `qa-checklist.md`.
6. Design score: `OVERALL ≥ 4.0 PASS`; if an axis is below 4, redesign that aspect
   (hierarchy → cut copy/one focal point; composition → change layout/balance; colour →
   check ratios/highlight restraint; typography → fewer sizes, display face for
   headlines; originality → break the repeated card grid, use editorial layouts).
7. Fix and re-render. Two or three passes is normal. Keep the fixes minimal: usually
   shortening copy in the spec, occasionally a layout code fix (widths, spacing, RTL
   order) that benefits all future decks.

If a deck already exists and only the copy changed, skip the rebuild: edit with
`edit_deck.py` (next section), then `validate_pptx.py` + `render_qa.py` again.

## 6. Deliver

Deliver in the user's language, concise:

- The `.pptx` path (and optionally the PDF + `contact_sheet.png` + `design_score.json`).
- 3-6 lines: slide count, theme, what's inside (sections), motion (Morph + entrance),
  estimated talk time if pacing was run, image credits if any.
- One line on editing: install bundled fonts (`setup_fonts.py` or `assets/fonts/`),
  keep the `!!` names if editing Morph objects, duplicate slides instead of adding
  blank ones.
- Limitations honestly: Morph needs PowerPoint 2019/365; QA render needs desktop
  PowerPoint; photo search can fall back to generated art.

## 7. Editing an existing deck (`edit_deck.py`)

When the user asks for changes to a delivered or third-party `.pptx` (new title, fix a
typo, swap an image's alt text, reorder/hide a slide, change notes), do not rebuild from
a spec you may not have. Edit the file in place:

```bash
python scripts/inspect_pptx.py deck.pptx --titles          # see the structure first
python scripts/edit_deck.py deck.pptx list                 # slide numbers, titles
python scripts/edit_deck.py deck.pptx show --slide 5       # shape indexes & names
python scripts/edit_deck.py deck.pptx set-text --slide 5 --name Title --text "…"
python scripts/edit_deck.py deck.pptx set-text --slide 5 --find "old" --text "new"
python scripts/edit_deck.py deck.pptx set-notes --slide 5 --text "…"
python scripts/edit_deck.py deck.pptx set-alt --slide 5 --shape 8 --alt "…"
python scripts/edit_deck.py deck.pptx clone --slide 5 --after 5
python scripts/edit_deck.py deck.pptx move --slide 30 --to 6
python scripts/edit_deck.py deck.pptx hide --slide 9       # unhide to restore
python scripts/edit_deck.py deck.pptx delete --slide 9
python scripts/validate_pptx.py deck.pptx                  # always after editing
```

- In-place edits write `deck.pptx.bak` first; `-o new.pptx` leaves the original alone.
- `set-text` keeps the first run's font/size/colour/alignment and replaces the whole
  shape text; `\n` starts a new paragraph. Longer text can overflow a fixed box —
  `validate_pptx.py` will tell you (`overflow` warning), shorten or `set-position --h`.
- `clone` copies the slide XML, remaps image/chart relationships to the new slide part,
  copies notes and keeps the entrance/Morph timing, so the duplicate animates too.
- To convert into a reusable template is out of scope: edit visually in PowerPoint and
  save as `.potx`, then pass it to `build_deck.py --base`.

## Worked example (demo deck)

`examples/strategy-fa/deck.json` — «برنامه تحول دیجیتال ۱۴۰۵ — آرمان‌گستر», 16 slides,
fa/rtl, `saffron-teal`:

cover → agenda → section (چرا اکنون؟) → cards (سه نیروی محرک) → split (از سیلوهای داده تا
تصمیم‌های هوشمند) → stats (واقعیت امروز در چهار عدد) → statement (دیجیتالی‌سازی فقط
جایگزینی کاغذ با فایل نیست…) → section (نقشه راه ۱۴۰۵) → steps (از تشخیص تا
نهادینه‌سازی) → timeline (پنج ایستگاه تا پایان ۱۴۰۵) → chart (رشد درآمد خدمات دیجیتال) →
compare (دو مسیر پیش رو) → table (سرمایه‌گذاری و بازگشت انتظاری) → features (شش ستون
اجرای موفق) → team (افراد کلیدی تحول) → closing (بیایید شروع کنیم).

Rebuild and QA:

```bash
python scripts/build_deck.py examples/strategy-fa/deck.json -o examples/strategy-fa/out/strategy-fa.pptx
python scripts/render_qa.py examples/strategy-fa/out/strategy-fa.pptx --dpi 110 --cols 4 --thumb-width 560
```

`examples/pitch-en/deck.json` — «Ledgerly — AI reconciliation», 14 slides, en/ltr,
`violet-future`: cover, agenda, cards, stats, steps, chart (doughnut + insight), chart
(line), split, compare, timeline, table, statement, team, closing.

`examples/patterns-fa/deck.json` — «الگوهای مدرن اسلاید — نمایش فارسی», 16 slides,
fa/rtl, `violet-future`: cover, quote, bento, matrix, funnel, pyramid, roadmap,
waterfall, cycle, gallery, beforeafter, kpi, cta, chart (column + highlight_point +
callout), chart (stacked_column), chart (scatter). `examples/patterns-en/deck.json`
mirrors it in English/LTR with `saffron-teal`, so the same layout code is exercised in
both directions. Build and QA them like any other deck:

```bash
python scripts/build_deck.py examples/patterns-fa/deck.json -o out/patterns-fa.pptx --validate
python scripts/validate_pptx.py out/patterns-fa.pptx --strict
python scripts/render_qa.py out/patterns-fa.pptx --dpi 110 --cols 4 --thumb-width 560
```
