---
name: slide-maker
description: Build modern, beautiful, fully editable PowerPoint (.pptx) decks from any content - reports, proposals, pitch decks, research talks, team updates, trainings - with 27 smart layouts (including bento, 2x2 matrix, roadmap, funnel, pyramid, cycle, waterfall, KPI dashboard, quote, gallery, before/after, CTA), native charts with highlights and callouts, generated or sourced visuals, Persian (RTL) and English (LTR) typography, entrance animations, and Morph transitions. Use this skill whenever the user asks for a presentation, slide deck, PowerPoint, pptx, slides, pitch deck, or says "اسلاید"، "پاورپوینت"، "ارائه"، "پرزنتیشن"، "فایل ارائه بساز" - even if they only describe content they want presented and do not mention the word presentation. Also use it when an existing deck needs restyling, RTL fixing, layout cleanup, or animations, or when a document/report must be turned into slides.
---

# slide-maker

Turn raw content into a designed, animated, **editable** `.pptx`. Everything the
audience sees is a real PowerPoint object: text boxes, shapes, native charts, native
tables, grouped cards, pictures. Nothing is a flattened image of a slide.

The toolkit lives next to this file:

```
scripts/    build_deck.py · propose_styles.py · render_qa.py · export_pptx.ps1
            deckkit.py · layouts.py · patterns.py · motion.py · art.py · icons.py · images.py · setup_fonts.py
            inspect_pptx.py · validate_pptx.py · edit_deck.py · theme_audit.py
assets/     themes.json (8 presets, WCAG-audited) · fonts/ (Vazirmatn + Poppins) · icons/ (156 Lucide SVGs)
references/ spec-schema.md · design-system.md · slide-patterns.md · motion.md · visuals.md ·
            persian-rtl.md · workflow.md · qa-checklist.md
examples/   strategy-fa/deck.json (16 slides) · pitch-en/deck.json (14 slides) ·
            patterns-fa/deck.json (16 slides, RTL) · patterns-en/deck.json (16 slides, LTR) · proposals/brief.json
```

New in the toolkit (no extra dependencies):

- `validate_pptx.py` — static QA with no PowerPoint: zip/XML/relationships/content-types,
  chart XML, dangling slide references, shapes past the slide edge, text overflow
  estimated with the real Vazirmatn/Poppins metrics, overlapping text boxes, tiny type,
  missing picture alt text, leftover placeholder words. Exit code 0/1 → usable in a loop.
- `inspect_pptx.py` — read any `.pptx` back: slide text, tables, chart data, notes as
  Markdown; `--titles` prints a ghost deck (does the title sequence alone tell the
  story?); `--stats`, `--placeholders`, `--json`.
- `edit_deck.py` — surgical post-build edits on an existing file (`list`, `show`,
  `set-text`, `set-notes`, `set-fill`, `set-position`, `set-alt`, `clone`, `delete`,
  `move`, `hide`/`unhide`) with automatic `.bak` backup.
- `theme_audit.py` — WCAG contrast audit of every theme pair the layouts use.
- `build_deck.py --base template.pptx` — inherit a template's master/layouts/theme;
  `.potx` is accepted too. `--validate` runs the static checks right after building.
- **Pattern pack (12 new layouts, 27 total).** `quote`, `bento`, `matrix` (2×2),
  `funnel`, `pyramid`, `roadmap` (Gantt from shapes), `waterfall` (shape bridge chart),
  `cycle`, `gallery` (mosaic), `beforeafter`, `kpi` (delta chip + sparkline + goal bar),
  `cta` (next steps + action bar). All are editable shapes/text in both RTL and LTR and
  carry alt text, groups, staggered animation and theme tokens. Research provenance:
  `references/slide-patterns.md` (100 models, 10 categories, sources + mapping).
- **Chart upgrades.** `Deck.add_chart` now supports `stacked_column`, `stacked_bar`,
  `stacked100_column`, `stacked100_bar`, `scatter`, plus `highlight_point` /
  `highlight_series` (mute the rest), native custom `callout` labels, `gridlines`,
  axis bounds (`x_min`/`x_max`/`y_min`/`y_max`), `show_value_axis`, `label_size`,
  `label_color`, `axis_number_format`, `legend_position` and area/marker tuning.
  `Deck.add_sparkline` draws an editable freeform trend line for KPI tiles.

Run scripts from the skill directory (`python scripts/<name>.py`). Everything is
Python 3.10+; core deps: `python-pptx`, `Pillow`, `lxml`, `requests`, `resvg-py`
(fallbacks degrade gracefully). `pymupdf` and PowerPoint (Windows COM) are only needed
for the QA render step.

## Non-negotiables

1. **Style gate first.** Unless the user explicitly fixed the visual style (named a
   theme, gave a brand kit, or said "just build it"), show 3 style directions with
   previews and let them choose before building the full deck. Costs one minute here,
   saves rebuilding the whole deck.
2. **Never invent facts.** Statistics, names, dates, prices and quotes come from the
   user's content or are clearly labelled placeholders. Numbers in the deck must match
   the numbers in the source.
3. **Always validate, render and look.** After building, run the static checks
   (`build_deck.py --validate`, or `render_qa.py` which runs them automatically), export
   with real PowerPoint, read the PNGs or the contact sheet yourself, and fix every
   overflow, overlap, clipped text or wrong-direction element. Never deliver a deck you
   have not seen rendered.
4. **Everything stays editable.** Text stays text (no screenshots of text), charts are
   native chart objects, tables are native tables, cards are shape groups. Photos and
   icons are the only embedded raster content.
5. **One shared design system.** Every slide reuses the same theme tokens, margins,
   chrome (`!!mark` logo square, section label, page number, progress bar) and type
   scale. Variety comes from layouts, not from changing fonts or margins per slide.

## Workflow

### Step 0 - Check the toolchain (once per machine)

```bash
python scripts/setup_fonts.py          # installs bundled Vazirmatn + Poppins for the current user
python scripts/build_deck.py --list-themes
python scripts/propose_styles.py --list-kinds
```

`setup_fonts.py` is safe to re-run. If fonts are not installed, PowerPoint substitutes
them and text metrics shift (wrapping, clipping). On a machine where you cannot render
(PowerPoint missing), still build, then tell the user to open the deck in PowerPoint
and offer the contact sheet from another machine.

### Step 1 - Analyse the content

Read the user's material (text, files, links, images in the workspace). Extract and
decide:

- **Goal & audience** - what the audience should think, feel or do after the deck.
  Drives density (pitch = sparse + big numbers, report = denser + tables, training =
  step-by-step) and tone.
- **Language & direction** - Persian → `fa`, RTL; English → `en`, LTR; mixed → main
  language wins, Latin names stay Latin. Copy Persian text exactly, keep ZWNJ (`‌`).
- **Story spine** - one idea per slide, in a deliberate order: hook → context →
  tension/problem → idea → proof/stats/chart → plan/steps → comparison/risks → ask →
  close. 10-16 slides for a 15-minute talk; 5-8 for a short update; up to ~20 for a
  report with appendix.
- **Slide plan** - assign a layout to each idea (table below), and decide the visual
  need for each slide: real photo (`.jpg/.png` in workspace), photo search query,
  procedural art, or no image. Prefer the user's own images.
- **Figures** - collect every number with its unit, source and label into a list; chart
  categories/series into exact arrays.

Write the analysis down briefly (title, language, audience, kind, theme candidates,
slide-by-slide list of layout + message). If the user asked for a plan first, stop
here and show it. Detailed guidance: `references/workflow.md`.

### Step 2 - Propose 3 style directions (gate)

Write a tiny brief JSON and run the proposal script:

```json
{ "title": "…", "subtitle": "…", "kind": "business|startup|pitch|academic|creative|tech|finance|luxury|personal",
  "language": "fa", "brand": {"name": "…"}, "meta": [{"label": "…", "value": "…"}] }
```

```bash
python scripts/propose_styles.py --brief brief.json --out-dir proposals/
# or: --title "…" --subtitle "…" --kind business --language fa
# or: --themes saffron-teal,blue-swiss,midnight-gold   (user asked for specific ones)
```

It builds `style_proposals.pptx` (the user's real title rendered in each theme) and
`style_proposals.png`, a labeled comparison sheet with theme names, best-use line,
palette hex swatches and art style. Show the sheet (and the pptx), summarise the three
options in one short line each, and ask the user to pick (or mix: "palette of 1, dark
hero of 2"). `proposals.json` lists keys, names, palettes, and Persian mood/use notes.

If the user already fixed the style, skip the gate and go to Step 3 with their choice.
If they say "you pick", choose the option that best fits kind + audience and say why.

### Step 3 - Write the deck spec

Author `deck.json` (UTF-8). Full schema with every field per layout:
`references/spec-schema.md`; design rules: `references/design-system.md`.
Start from an example (`examples/strategy-fa/deck.json` for a Persian business
report, `examples/pitch-en/deck.json` for an English pitch,
`examples/patterns-fa/deck.json` / `examples/patterns-en/deck.json` for all 12 pattern
layouts and the new chart options) and adapt.

```json
{
  "meta": {"title": "…", "author": "…", "language": "fa", "direction": "rtl",
           "theme": "saffron-teal", "motion": true, "morph": true},
  "brand": {"name": "آرمان‌گستر", "footer": "محرمانه • گزارش ۱۴۰۵"},
  "slides": [
    {"layout": "cover", "section": "گزارش راهبردی ۱۴۰۵", "eyebrow": "…", "title": "…",
     "subtitle": "…", "meta": [{"label": "تاریخ", "value": "دی ۱۴۰۵"}], "notes": "…"},
    {"layout": "cards", "eyebrow": "…", "title": "…",
     "items": [{"icon": "users", "title": "…", "text": "…", "highlight": true}]}
  ]
}
```

Rules that keep quality high:

- **Titles are messages, not labels.** "سه نیرویی که بازی را عوض کرده‌اند" beats
  "محرک‌ها". Keep titles ≤ ~55 Persian characters (≤ 60 Latin) so they fit one line
  at 31 pt; put the explanation in `lede`.
- **Respect card budgets** so text never has to shrink below ~80%: `cards` 3-4 cards ×
  (title ≤ 40 chars, body ≤ 110 chars); `features` 4/6/8 items × (title ≤ 28, text ≤ 70);
  `steps` 3-5 × (title ≤ 28, text ≤ 85); `stats` 3-4 × (value ≤ 5 chars, label ≤ 24,
  note ≤ 40); `timeline` 4-5 × (label ≤ 10, title ≤ 24, text ≤ 55); `compare` 2 panels ×
  ≤ 5 items × ≤ 48 chars; `team` 3-4 × (name ≤ 22, role ≤ 24, note ≤ 45); agenda ≤ 6
  items (2 columns kick in automatically above 4 when there is no visual).
- **Vary the rhythm.** Never repeat the same layout twice in a row. Alternate dense
  slides (table, compare, chart+insight) with breathing slides (statement, section,
  stats). Use `section` slides before major parts; `hero` layouts (cover, section,
  closing) consume the theme's dark hero palette automatically.
- **Icons** come from the bundled Lucide set - pick names from `assets/icons/*.svg`
  (e.g. `target`, `users`, `trending-up`, `shield-check`, `workflow`, `rocket`,
  `database`, `gauge`, `handshake`, `sparkles`). Unknown names silently fall back to
  `sparkles`, so check: `python -c "import sys; sys.path.insert(0,'scripts'); import icons; print(icons.icon_exists('target'))"`.
- **Charts** are native: `column`, `bar`, `line`, `pie`, `doughnut`, `area`,
  `stacked_column`, `stacked_bar`, `stacked100_column`, `stacked100_bar`, `scatter`.
  In RTL decks category charts are reversed automatically so the first item reads
  right-to-left; write values in Latin digits. Keep series ≤ 2 (≤ 3 lines, ≤ 3 stacked)
  and categories ≤ 7, or the chart turns to noise. For a data story: mute the baseline
  with `highlight_point` / `highlight_series`, attach a direct `callout`, and hide the
  value axis when labels are on. Scatter takes `points`/`x`/`y` and axis bounds but has
  no data labels (OOXML limitation).
- **Pattern copy budgets**: `quote` ≤ 190 chars; `bento` ≤ 8 tiles × (title ≤ 26,
  text ≤ 90), one highlighted hero tile; `matrix` 4 quadrants × (title ≤ 24, text ≤ 70);
  `funnel` 3-5 stages; `pyramid` 3-6 layers; `roadmap` ≤ 6 tasks; `waterfall` ≤ 6 bars;
  `cycle` 4 cards (any other count becomes a clean grid); `gallery` 1-8 images with
  captions ≤ 60 chars; `beforeafter` two panels + one-line verdict; `kpi` 4 tiles
  (5-8 switch to a compact 4×2 grid); `cta` 1-4 action cards + one action bar. Exact
  fields and defaults: `references/spec-schema.md`; when to use each:
  `references/slide-patterns.md`.
- **Tables**: 3-5 columns, ≤ 7 body rows, short cell text. `highlight_row` is 0-based
  over data rows (0 = first data row); use it for totals or the recommended option.
- **Persian copy**: ZWNJ in compounds (می‌کند، تصمیم‌ها), Persian digits in prose
  (۱۴۰۵), `٪` for percent, `٫` for decimals (۲٫۴), `–` or `—` for ranges. Persian text
  in JSON is fine as long as the file is UTF-8.
- **Speaker notes** (`notes`) for key slides: one or two sentences of what to say.

### Step 4 - Build

```bash
python scripts/build_deck.py deck.json -o out/deck.pptx --validate
# useful flags: --theme <key>  --language fa|en  --no-motion  --no-morph
#               --base template.pptx   (inherit master/layouts/theme; .potx accepted)
#               --validate             (run validate_pptx after building; exit 1 on errors)
```

Output: `deck.pptx` + `deck.report.json` (slides, layouts, morph count, animation
count, image credits, base template). Console prints slides / theme / language /
morph+animation counts and any image credits. Every slide after the first automatically
gets a **Morph** transition; each layout contributes a staggered entrance sequence
(see `references/motion.md`).

Optional: pass `--theme` to override the spec; use `"motion": false` or `"morph": false`
per deck (`meta`) or per slide to opt out. `--base` keeps the user's template's master
decorations (logo, footer shapes), layouts and theme parts. The canvas is forced to 16:9
(13.333 × 7.5 in) so the fixed layouts stay valid; the template's existing slides are
dropped and slide-maker's theme tokens still colour the content, so the template's
master shapes should sit in the margins/background. Verify a base build in PowerPoint
before delivery. Run `python scripts/theme_audit.py` after editing `themes.json`.

### Step 5 - Render & QA (mandatory)

```bash
python scripts/validate_pptx.py out/deck.pptx        # fast, no PowerPoint; add --strict to fail on warnings
python scripts/render_qa.py out/deck.pptx --dpi 110 --cols 4 --thumb-width 560
```

`validate_pptx.py` is the first gate: it reads the package (every XML part, relationship,
content type, slide list, chart series/hole size/doughnut labels) and measures text
against box geometry. `errors` are broken files (always fix); `warnings` are likely
visual problems (overflow, overlapping text boxes, text under 8.5 pt, placeholder words);
`notes` are advisories (type 8.5–9.5 pt, pictures without alt text, overlapping text
boxes that are usually design layering). `render_qa.py` runs the same checks and writes
`static_validation.json` next to the render artifacts (skip with `--no-static-check`).
`python scripts/inspect_pptx.py out/deck.pptx --titles` prints the ghost deck — read it
before rendering to check that the titles alone carry the argument.

`render_qa.py` opens the file in **real PowerPoint** via COM, exports PDF, writes
`inspect.json` (per-slide transition effect + entrance-effect count recognised by
PowerPoint), rasterizes pages to PNG and builds `contact_sheet.png` in `out/deck_qa/`.
Confirm:

- `morph slides = N-1` (EntryEffect 3954), slide 1 = Fade (3849), every slide has
  `effects > 0` when motion is on.
- Read the contact sheet, then open individual PNGs at full size for any dense slide.
- Check against the QA checklist (`references/qa-checklist.md`): overflow, overlap,
  clipped titles, wrapped pills, empty cards' balance, RTL alignment, digit shapes,
  wrapped underscores/emails, contrast on dark cards, chart ordering and labels, table
  column fit, page numbers, progress bar growth, consistent section labels.
- On Windows, if COM fails with "PowerPoint could not open the file", the XML has
  something PowerPoint rejects (see `references/qa-checklist.md` → Troubleshooting).

### Step 6 - Fix and re-render

Fix the spec (shorter copy, fewer items, different layout) or the layout code, rebuild
and re-render. Two to three passes is normal for a dense deck. When clean, deliver:

- `deck.pptx` (editable, animated, Morph transitions)
- `contact_sheet.png` (preview of all slides) and optionally the PDF
- a 3-6 line summary in the user's language: what is inside, theme, animations, any
  image credits, what to mind when editing (install fonts; keep `!!` object names if
  they edit in the Selection Pane or Morph stops matching).

## Layout cheat-sheet

| Layout | Use for | Key fields |
|---|---|---|
| `cover` | title slide (hero) | `eyebrow`, `title`, `subtitle`, `meta[]`, `image`/`art` |
| `agenda` | roadmap of the talk | `items[{title,desc}]`, `no_image`, `image`/`art` |
| `section` | part divider (hero) | `number`, `kicker`, `title`, `desc` |
| `statement` | big quote / belief | `text` (or `runs`), `author`, `role`, `eyebrow` |
| `cards` | 2-4 ideas / pillars | `items[{icon|tag,title,text,highlight,foot}]`, `columns` |
| `features` | 4/6/8 capabilities grid | `items[{icon,title,text}]`, `columns` |
| `steps` | 3-5 step process | `items[{title,text,icon}]` |
| `timeline` | 4-5 milestones | `items[{label,title,text}]` |
| `stats` | 3-4 KPI hero numbers | `items[{value,unit,label,note,icon}]`, `note` |
| `split` | text + media card + floating stat | `title`, `body`, `bullets[]`, `stat{value,unit,label}`, `image`/`art`, `media_side` |
| `compare` | A vs B with verdict | `left{icon,title,items[]}`, `right{…}`, `verdict` |
| `chart` | native chart + insight column | `chart{type,categories,series,…}`, `insight`, `bullets[]` |
| `table` | structured figures | `columns[]`, `rows[][]`, `col_widths[]`, `highlight_row`, `note` |
| `team` | 3-4 people | `items[{name,role,note,photo}]` (initials generated) |
| `closing` | thank you / next step (hero) | `eyebrow`, `title`, `subtitle`, `contacts[{icon,value}]` |

### Pattern layouts (all content-style; not hero)

| Layout | Use for | Key fields |
|---|---|---|
| `quote` | customer quote, testimonial, leader spotlight | `quote`, `name`, `role`, `source`, `image`/`art`, `image_alt` |
| `bento` | 4-8 mixed-size highlights (first tile 2×2 hero) | `items[{icon, tag, value, unit, title, text, highlight, image, cols, rows}]`, `hero: false` |
| `matrix` | 2×2 prioritization with axes + side takeaway | `x_axis`, `y_axis`, `items[{tag, title, text, highlight, x, y}]`, `insight` |
| `funnel` | conversion stages with conversion rates | `items[{label, value, unit, highlight}]`, `insight`, `show_conversion` |
| `pyramid` | hierarchy / capability stack, 3-6 layers | `items[{label, value, text, num}]`, `insight` |
| `roadmap` | Gantt plan with periods, progress, milestones, today line | `periods[]`, `today`, `items[{label, owner, start, end, progress, milestone, highlight}]` |
| `waterfall` | revenue/cost bridge from total to total | `items[{label, value, total, label_value}]`, `y_min`, `y_max`, `show_legend` |
| `cycle` | 4-step loop around centre stat (other counts → grid) | `center{kicker, value, label}`, `items[{icon, title, text, highlight}]` |
| `gallery` | 1-8 photo/art mosaic with captions/tags | `items[{title, caption, tag, image or art, seed, alt, cols, rows}]`, `gap` |
| `beforeafter` | image-led before/after transformation + verdict | `before{label, title, caption, image/art, alt}`, `after{…}`, `verdict` |
| `kpi` | 1-8 dashboard metric tiles with deltas, sparklines, goal bars | `items[{label, value, unit, delta, delta_dir, sparkline, progress, progress_label, note, icon, highlight}]` |
| `cta` | next steps with owners/dates and a primary action bar | `items[{title, text, owner, due, icon}]`, `action{label, note}` |

Every slide also accepts: `section` (persists to following slides), `notes`,
`motion`, `morph`, `morph_ms`, `bg_alt`, `hero`.

## Themes

| Key | Name | Slides | Art | Best for |
|---|---|---|---|---|
| `saffron-teal` | Turquoise & Saffron | light, dark hero | girih | business, company profile, annual report (default) |
| `midnight-gold` | Midnight & Gold | dark | rings | luxury, events, premium launches, pitches |
| `sage-paper` | Sage & Paper | light | waves | academic, research, education |
| `coral-editorial` | Coral Editorial | light | mesh | marketing, branding, startups, creative |
| `violet-future` | Violet Future | light | grid | tech, AI, startups, digital |
| `blue-swiss` | Swiss Blue | light | waves | finance, consulting, corporate, technical |
| `mono-amber` | Mono & Amber | light | mesh | portfolios, design, architecture, minimal |
| `emerald-night` | Emerald Night | dark | mesh | investing, finance, sustainability, premium |

Hero slides (cover, section, closing) always use the theme's `hero_*` palette, so every
theme opens and closes dark and confident. Full tokens, type scale, spacing and grid
rules: `references/design-system.md`.

## Motion

Built in, no manual work: slide 1 gets a Fade, slides 2..N get **Morph** (900 ms,
`byObject`) matching the persistent `!!mark` square and `!!progress` bar, which glide
and grow as the deck advances. Each layout registers a staggered entrance sequence
(eyebrow → title → lede → cards one after another with Float Up, bars Wipe, badges
Zoom). To customise (reorder, click triggers, durations, extra Morph objects), read
`references/motion.md`; the API is `d.a(target, effect, gap_ms, dur_ms)` inside
`scripts/layouts.py` and `motion.add_transition(...)` / `motion.add_sequence(...)` in
`scripts/motion.py`. Animations never gate content: if a viewer's PowerPoint skips
timing, all content is still visible (entrance effects start from "after previous").

## Visuals

Each slide decides its own visual through `image` / `art` / `seed`:

- `"image": {"path": "assets/photo.jpg"}` or `"image": "photo.jpg"` - the user's own
  file (relative to the spec). Always preferred.
- `"image": {"query": "team meeting office", "cache_key": "team", "art": "mesh"}` - the
  builder tries a commercially usable photo (Unsplash if `UNSPLASH_ACCESS_KEY` is set,
  then Openverse CC0/CC-BY, then Wikimedia), caches it and records the credit line in
  the report + last slide's notes. **If the search fails or is rate-limited (Openverse
  anonymous: 10 searches/day), it silently falls back to procedural art** - builds never
  fail offline.
- `"art": "girih|mesh|rings|waves|blocks|grid"` + `"seed": n` - deterministic generated
  artwork in the theme's art palette. No network, no license issues.
- Accessibility: add `"image_alt": "…"` (or `"alt"` inside the image dict) on content
  photos; generated art, backgrounds, scrims and icons are marked decorative
  automatically. `validate_pptx.py` lists content pictures that still lack alt text.
- Icons: `"icon": "<lucide-name>"`, tinted PNGs generated on demand.

Details, credits format and how to add local fonts/icons: `references/visuals.md`.
Persian/RTL specifics (digits, ZWNJ, bullet markers, font mapping, bidi rules):
`references/persian-rtl.md`.

## Editing after delivery

The `.pptx` is a normal editable file, and small change requests do **not** need a full
rebuild — edit the file directly with `edit_deck.py` (the source spec may be gone, the
user may have edited in PowerPoint already). Always run `validate_pptx.py` (or re-render)
after editing, because `set-text` can push a fixed box into overflow.

```bash
python scripts/edit_deck.py deck.pptx list                               # slides + titles
python scripts/edit_deck.py deck.pptx show --slide 5                     # shape indexes/names/boxes
python scripts/edit_deck.py deck.pptx set-text --slide 5 --name Title --text "New title"
python scripts/edit_deck.py deck.pptx set-text --slide 5 --find "old phrase" --text "new phrase"
python scripts/edit_deck.py deck.pptx set-notes --slide 5 --text "…"
python scripts/edit_deck.py deck.pptx set-fill --slide 3 --shape 2 --color 55705A
python scripts/edit_deck.py deck.pptx set-position --slide 3 --shape 2 --w 4.2 --h 1.5
python scripts/edit_deck.py deck.pptx set-alt --slide 7 --shape 12 --alt "icon of a scale"
python scripts/edit_deck.py deck.pptx clone --slide 5 --after 5          # duplicate (keeps morph/timing)
python scripts/edit_deck.py deck.pptx move --slide 31 --to 6
python scripts/edit_deck.py deck.pptx hide --slide 9                     # / unhide
python scripts/edit_deck.py deck.pptx delete --slide 9
```

- `set-text` replaces the whole shape text, keeping the first run's font, size, colour
  and paragraph alignment (`\n` starts a new paragraph); keep new copy within the old
  length budget and re-run `validate_pptx.py`.
- `-o out.pptx` writes a copy; in-place edits leave a `.bak` next to the file. `clone`
  remaps image/chart relationships and copies notes + timing, so Morph keeps working.
- To read a deck someone else made (or audit your own): `inspect_pptx.py deck.pptx`
  prints Markdown, `--titles` a ghost deck, `--stats` counts, `--placeholders` leftover
  filler text, `--json file` a structured dump.
- The logo square and progress bar are named `!!mark` and `!!progress`; keep the `!!`
  names (Selection Pane → rename) if they want Morph to keep matching them after
  adding slides. Prefer `edit_deck.py clone` (or PowerPoint's Duplicate Slide) over a
  blank layout to keep chrome consistent.
- Text, colors, shapes, charts and tables are native PowerPoint objects. Native charts
  open "Edit Data" with the values already filled in.
- Bundled fonts (Vazirmatn, Poppins) are installed by `scripts/setup_fonts.py`; on
  another machine install them from `assets/fonts/` or pick substitutes (text may
  reflow slightly).
- Credit lines for sourced photos are in the last slide's notes and in the report JSON.

## Limitations (be honest with the user)

- Rendering/QA (`render_qa.py`) needs desktop PowerPoint on Windows. Without it the
  build still works; validate in PowerPoint/LibreOffice/Keynote manually.
- Morph transitions need PowerPoint 2019/365 or newer (older versions play the Fade
  fallback that is embedded). Opening in Google Slides/Keynote may drop Morph.
- No real-time web research built in; photo search is best-effort and quota-limited
  (Openverse 10/day anonymous). Procedural art is the always-available fallback.
- Fonts are installed locally, not embedded in the file; a machine without Vazirmatn /
  Poppins will substitute them.
- Slide layouts are fixed compositions (27 of them: 15 core + 12 pattern layouts). Deep
  custom illustration/3D or free-form canvas work is outside this skill; use native
  PowerPoint editing afterwards. Pattern layouts degrade gracefully (unknown optional
  fields are ignored) but deep nesting of more than 8 cards belongs in `table`/`split`.
- Copy length budgets are real: if the user insists on long text, switch to layouts
  that can take it (split, table, statement, chart bullets) instead of shrinking type
  below ~11 pt.
- Template support (`--base`) inherits the master, layouts and theme parts and forces a
  16:9 canvas; slide-maker's theme tokens (not the template's colour theme) still colour
  the text and shapes, and the template's own slides are dropped. It is not a full
  "adopt any existing deck's design system" converter.
- Overflow detection in `validate_pptx.py` estimates wrapping from bundled font metrics;
  it is a strong pre-screen, not a substitute for reading the PowerPoint render.
- Scatter charts are native and editable but intentionally carry **no data labels**
  (OOXML's `scatterChart` has no plot-level `dLbls`); use axis formatting, a side
  insight, or the `matrix` layout for labelled quadrants.
- `edit_deck.py` edits text, notes, fill, position, alt text and slide order; it does
  not add new charts/tables or restructure groups.

## References

| File | Read when |
|---|---|
| `references/spec-schema.md` | writing `deck.json` - every layout, field, default and budget |
| `references/slide-patterns.md` | 100 researched modern slide patterns, their composition, sources and layout mapping; use when picking a layout for an idea |
| `references/design-system.md` | choosing layouts/themes; tokens, grid, type scale, layout catalog |
| `references/motion.md` | changing animations, Morph matching, click triggers, validation |
| `references/visuals.md` | deciding images/art/icons, photo credits, offline behaviour |
| `references/persian-rtl.md` | Persian copy rules, RTL layout, digits, fonts |
| `references/workflow.md` | Step 1 analysis, style proposals, QA loop, delivery message |
| `references/qa-checklist.md` | after rendering; troubleshooting PowerPoint errors |
