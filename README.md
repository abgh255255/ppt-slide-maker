# slide-maker

**English** · [فارسی](README.fa.md)

An agent skill that turns raw content into modern, designed, **editable** PowerPoint decks (`.pptx`) — with smart layouts, generated or sourced visuals, Persian (RTL) and English (LTR) typography, entrance animations and **Morph** transitions.

Not a template dump: every slide is real PowerPoint objects (text boxes, shapes, grouped cards, native charts, native tables), so the user can keep editing after delivery. Built for and verified with desktop PowerPoint.

![Preview — 16-slide Persian business deck](docs/preview-strategy-fa.jpg)

## What it does

- **Content → slides.** The agent analyses the material, plans a story spine, picks a layout for each idea and writes a compact JSON spec; the builder renders it.
- **Three style directions first.** Unless a style is already fixed, it shows the user's own title in three different themes side by side and builds only after the user picks.
- **27 layouts** — the 15 core layouts (cover, agenda, section, statement, cards, features, steps, timeline, stats, split, compare, chart, table, team, closing) plus 12 researched pattern layouts: `quote`, `bento`, `matrix`, `funnel`, `pyramid`, `roadmap` (Gantt), `waterfall` (bridge chart from shapes), `cycle`, `gallery` (mosaic), `beforeafter`, `kpi` (delta chip + sparkline + goal bar) and `cta` (next steps + action bar).
- **100-pattern research catalog.** [`slide-maker/references/slide-patterns.md`](slide-maker/references/slide-patterns.md) documents 100 modern slide models across 10 categories — composition, text placement, elements, sources and the exact slide-maker layout/feature that implements each one.
- **Chart upgrades.** Native `stacked_column`, `stacked_bar`, `stacked100_column`, `stacked100_bar` and `scatter` charts; `highlight_point` / `highlight_series` mute everything except the hero data; native custom `callout` labels; `gridlines`, axis bounds, value-axis toggle, legend position and label typography controls. `kpi` tiles use editable freeform sparklines.
- **8 themes** with full colour tokens, light and dark; one-word re-theming.
- **Motion built in.** Staggered entrance animations per layout; slide 1 fades, every following slide arrives with a **Morph** transition that glides a persistent logo mark and grows a progress bar.
- **Visuals per slide.** The user's own images, CC-licensed photos (Unsplash / Openverse / Wikimedia), deterministic procedural artwork (6 styles including Persian *girih* geometry), and 156 Lucide icons.
- **Persian / RTL is first-class**, not a mirrored afterthought: RTL grids, right-aligned Persian paragraphs, Persian digits, ZWNJ-safe typography, reversed chart categories and table columns, bundled Vazirmatn font.
- **QA in real PowerPoint.** A render script opens the file through COM, exports a PDF, checks transitions and animation counts, rasterises slides and builds a contact sheet for visual review.
- **Static QA without PowerPoint.** `validate_pptx.py` checks the OOXML package (zip, XML, relationships, content types, slide list, chart XML), flags shapes past the slide edge, estimates text overflow with the bundled Vazirmatn/Poppins metrics, catches overlapping text boxes, tiny type, missing picture alt text and leftover placeholder words. Exit codes 0/1 so it can gate a loop; `render_qa.py` runs it automatically.
- **Read and edit existing decks.** `inspect_pptx.py` extracts text, tables, chart data and notes as Markdown, prints a ghost deck (`--titles`), stats and placeholders. `edit_deck.py` edits in place: text, notes, fill, position, alt text, clone, move, hide/unhide and delete slides (with `.bak` backup and relationship-safe cloning that keeps Morph timing).
- **Templates, accessibility, contrast.** `build_deck.py --base template.pptx` (or `.potx`) inherits the template's master, layouts and theme; content images accept `image_alt` while generated art, backgrounds and icons are marked decorative automatically; `theme_audit.py` checks every theme pair against WCAG contrast.

## Repository layout

```
ppt-slide-maker/
├── slide-maker/              # the skill — copy this folder into your agent's skills directory
│   ├── SKILL.md              # trigger description + agent workflow
│   ├── scripts/              # builder, layouts, motion, visuals, QA, style proposals
│   ├── references/           # spec schema, design system, 100-pattern catalog, motion, visuals, Persian/RTL, workflow, QA checklist
│   ├── assets/               # themes.json, Vazirmatn + Poppins fonts (OFL), 156 Lucide icons (ISC)
│   ├── examples/             # deck specs: strategy-fa (16), pitch-en (14), patterns-fa/en (16 each), proposals brief
│   └── evals/                # evaluation scenarios and expectations
├── demos/                    # built demo decks (.pptx)
├── docs/                     # preview images used in the READMEs
├── dist/slide-maker.skill    # packaged skill (zip)
├── README.md                 # this guide
└── README.fa.md              # راهنمای فارسی
```

## Demo decks

| Deck | Language | Slides | Theme | Motion | File |
|---|---|---|---|---|---|
| Digital transformation roadmap (آرمان‌گستر) | Persian, RTL | 16 — uses all 15 layouts | `saffron-teal` | 15 Morph, 16 animated | [`demos/strategy-fa.pptx`](demos/strategy-fa.pptx) |
| Ledgerly — AI reconciliation (seed pitch) | English, LTR | 14 | `violet-future` | 13 Morph, 14 animated | [`demos/pitch-en.pptx`](demos/pitch-en.pptx) |
| Modern slide patterns (الگوهای مدرن اسلاید) | Persian, RTL | 16 — all 12 pattern layouts + 3 chart stories | `violet-future` | 15 Morph, 16 animated | [`demos/patterns-fa.pptx`](demos/patterns-fa.pptx) |
| Modern slide patterns | English, LTR | 16 — all 12 pattern layouts + 3 chart stories | `saffron-teal` | 15 Morph, 16 animated | [`demos/patterns-en.pptx`](demos/patterns-en.pptx) |
| Style proposals — 3 cover directions | Persian | 3 covers | 3 themes | Fade only | [`demos/style-proposals.pptx`](demos/style-proposals.pptx) |

Spec sources: [`slide-maker/examples/strategy-fa/deck.json`](slide-maker/examples/strategy-fa/deck.json), [`slide-maker/examples/pitch-en/deck.json`](slide-maker/examples/pitch-en/deck.json), [`slide-maker/examples/patterns-fa/deck.json`](slide-maker/examples/patterns-fa/deck.json) and [`slide-maker/examples/patterns-en/deck.json`](slide-maker/examples/patterns-en/deck.json). All four decks were rendered in desktop PowerPoint and reviewed slide by slide; the pattern demos pass `validate_pptx.py --strict` with 0 errors and 0 warnings.

| English pitch deck | Style proposals |
|---|---|
| ![English pitch deck preview](docs/preview-pitch-en.jpg) | ![Style proposals sheet](docs/preview-styles.jpg) |

| Pattern pack — Persian, RTL | Pattern pack — English, LTR |
|---|---|
| ![Persian pattern pack preview](docs/preview-patterns-fa.jpg) | ![English pattern pack preview](docs/preview-patterns-en.jpg) |

## Requirements

- **Python 3.10+** (tested on 3.14) with `python-pptx`, `Pillow`, `lxml`, `requests`, `numpy`.
- **`resvg-py`** for rasterising SVG icons (falls back gracefully if missing).
- **Optional, for QA rendering and rendered style previews:** `pymupdf` and desktop PowerPoint on Windows (the export uses a small PowerShell COM script). Without PowerPoint the deck still builds; `propose_styles.py` falls back to palette cards.

```bash
pip install python-pptx Pillow lxml requests numpy resvg-py pymupdf
```

## Install

The skill is the `slide-maker/` folder. Put it where your agent looks for skills — for example `~/.agents/skills/` (project-level `.opencode/skills/` or your agent's own folder works too):

```bash
# option A — unzip the packaged skill
unzip dist/slide-maker.skill -d ~/.agents/skills/

# option B — copy the folder from a clone
git clone https://github.com/abgh255255/ppt-slide-maker.git
cp -r ppt-slide-maker/slide-maker ~/.agents/skills/
```

Then install the bundled fonts once on that machine (safe to re-run):

```bash
cd ~/.agents/skills/slide-maker
python scripts/setup_fonts.py
```

On Windows, `setup_fonts.py` copies Vazirmatn and Poppins into the per-user fonts folder. Without them, PowerPoint substitutes fonts and text may wrap differently.

## Quick start

```bash
cd slide-maker

# 1. style gate: three cover directions with the user's real title
python scripts/propose_styles.py --brief examples/proposals/brief.json --out-dir out/proposals

# 2. build the chosen deck (static checks run right after the build)
python scripts/build_deck.py examples/strategy-fa/deck.json -o out/strategy-fa.pptx --theme saffron-teal --validate

# 2b. optional: tour the 12 pattern layouts + new chart options in both directions
python scripts/build_deck.py examples/patterns-en/deck.json -o out/patterns-en.pptx --validate
python scripts/build_deck.py examples/patterns-fa/deck.json -o out/patterns-fa.pptx --validate

# 3. render with real PowerPoint, inspect and get a contact sheet
python scripts/render_qa.py out/strategy-fa.pptx --dpi 110 --cols 4 --thumb-width 560

# 4. read a deck back (ghost deck / Markdown / stats) or audit it without PowerPoint
python scripts/inspect_pptx.py out/strategy-fa.pptx --titles
python scripts/validate_pptx.py out/strategy-fa.pptx --json out/strategy-fa.validation.json
```

`render_qa.py` writes `out/strategy-fa_qa/` with the PDF, per-slide PNGs, `contact_sheet.png`, `inspect.json`, `inspect_summary.txt` and `static_validation.json`. For the demo spec the build report says `slides=16`, `morph_transitions=15`, `animated_slides=16`; the PowerPoint inspection shows `Fade (3849)` on slide 1 and `Morph (3954)` on slides 2–16.

## Templates, validation and post-build edits

```bash
# inherit a corporate template's master, layouts and theme (.pptx or .potx; its slides are dropped, canvas 16:9)
python scripts/build_deck.py deck.json -o out/branded.pptx --base template.potx --validate

# audit an existing deck and make surgical edits without rebuilding it (.bak written on in-place edits)
python scripts/edit_deck.py deck.pptx list
python scripts/edit_deck.py deck.pptx show --slide 5
python scripts/edit_deck.py deck.pptx set-text --slide 5 --name Title --text "New title"
python scripts/edit_deck.py deck.pptx set-notes --slide 5 --text "Speaker note…"
python scripts/edit_deck.py deck.pptx set-alt --slide 5 --shape 8 --alt "Team photo in the workshop"
python scripts/edit_deck.py deck.pptx clone --slide 5 --after 5 -o out/deck_v2.pptx
python scripts/edit_deck.py deck.pptx move --slide 30 --to 6
python scripts/edit_deck.py deck.pptx hide --slide 9          # unhide to restore
python scripts/edit_deck.py deck.pptx delete --slide 9
python scripts/validate_pptx.py deck.pptx                     # always after editing

# WCAG contrast of all bundled themes (text 4.5:1, accent graphics 3:1)
python scripts/theme_audit.py --quiet
```

`validate_pptx.py` reports three levels: `errors` (broken package/XML/chart definitions — PowerPoint will refuse the file), `warnings` (estimated overflow, overlapping text boxes, type under 8.5 pt, placeholder words) and `notes` (8.5–9.5 pt advisory text, pictures without alt text). `--strict` fails on warnings too. More detail: [`slide-maker/references/qa-checklist.md`](slide-maker/references/qa-checklist.md).

## How the workflow runs

1. **Analyse** the user's content: goal, audience, language/direction, story spine, figures table, slide plan, visual needs per slide.
2. **Propose 3 styles** (gate): run `propose_styles.py` with the deck's title/subtitle and kind → `style_proposals.png` + `style_proposals.pptx` + `proposals.json`. The user picks a direction, or mixes ("palette of 1, dark hero of 2").
3. **Write `deck.json`** following `references/spec-schema.md` and the copy budgets; build with `build_deck.py --validate`.
4. **Render & QA**: fix `validate_pptx.py` findings, read the ghost deck (`inspect_pptx.py --titles`), run `render_qa.py`, read the contact sheet and dense slides at full size, fix overflow/overlap/order issues, re-render, then deliver the `.pptx`, the contact sheet, and a short summary with image credits and editing notes.

The full instructions an agent follows are in [`slide-maker/SKILL.md`](slide-maker/SKILL.md); the long-form guidance is in [`slide-maker/references/`](slide-maker/references/).

## Layouts

| Layout | Use for | Key fields |
|---|---|---|
| `cover` | title slide (dark hero) | `eyebrow`, `title`, `subtitle`, `meta[]`, visual |
| `agenda` | roadmap of the talk | `items[{title, desc}]`, `no_image` |
| `section` | part divider (dark hero) | `number`, `kicker`, `title`, `desc` |
| `statement` | big quote or belief | `text`, `author`, `role`, `eyebrow` |
| `cards` | 2–4 ideas / pillars | `items[{icon, title, text, highlight, foot}]` |
| `features` | 4 / 6 / 8 capabilities grid | `items[{icon, title, text}]` |
| `steps` | 3–5 step process | `items[{title, text, icon}]` |
| `timeline` | 4–5 milestones | `items[{label, title, text}]` |
| `stats` | 3–4 headline numbers | `items[{value, unit, label, note, icon}]`, `note` |
| `split` | text column + media card + floating stat | `title`, `body`, `bullets[]`, `stat`, visual |
| `compare` | A vs B with verdict | `left`, `right`, `verdict` |
| `chart` | native chart + insight column | `chart{type, categories, series, …}`, `insight`, `bullets[]` |
| `table` | structured figures | `columns[]`, `rows[][]`, `col_widths[]`, `highlight_row`, `note` |
| `team` | 3–4 people | `items[{name, role, note, photo}]` |
| `closing` | thank you / next step (dark hero) | `eyebrow`, `title`, `subtitle`, `contacts[{icon, value}]` |

### Pattern layouts (12 additions)

| Layout | Use for | Key fields |
|---|---|---|
| `quote` | customer quote / testimonial / leader spotlight | `quote`, `name`, `role`, `source`, portrait `image`/`art` |
| `bento` | 4–8 mixed highlights in a tile grid | `items[{icon, tag, value, unit, title, text, highlight, image, cols, rows}]` |
| `matrix` | 2×2 prioritisation with axes + takeaway | `x_axis`, `y_axis`, `items[{tag, title, text, highlight, x, y}]`, `insight` |
| `funnel` | conversion stages with conversion rates | `items[{label, value, unit, highlight}]`, `insight` |
| `pyramid` | hierarchy / capability stack, 3–6 layers | `items[{label, value, text, num}]`, `insight` |
| `roadmap` | Gantt plan with progress, milestones, today line | `periods[]`, `today`, `items[{label, owner, start, end, progress, milestone}]` |
| `waterfall` | bridge from one total to another (shapes) | `items[{label, value, total, label_value}]`, `y_min`, `y_max` |
| `cycle` | 4-step loop around a centre stat | `center`, `items[{icon, title, text, highlight}]` |
| `gallery` | 1–8 photo/art mosaic with captions | `items[{title, caption, tag, image or art, seed, alt}]` |
| `beforeafter` | image-led old → new transformation | `before`, `after`, `verdict` |
| `kpi` | dashboard tiles: delta, sparkline, goal bar | `items[{label, value, unit, delta, delta_dir, sparkline, progress, note, icon}]` |
| `cta` | next steps with owners/dates + action bar | `items[{title, text, owner, due, icon}]`, `action{label, note}` |

All 12 are content-style layouts with RTL/LTR mirroring, theme tokens, alt-text support,
grouped staggered animations and Morph-friendly chrome. Field tables: [`slide-maker/references/spec-schema.md`](slide-maker/references/spec-schema.md); composition notes: [`slide-maker/references/design-system.md`](slide-maker/references/design-system.md); research provenance: [`slide-maker/references/slide-patterns.md`](slide-maker/references/slide-patterns.md).

Every slide also accepts `section`, `notes`, `eyebrow`, `lede`, `image` / `art` / `seed`, `theme` (per-slide override), `morph_ms`, `motion`, `morph`. Full field list: [`slide-maker/references/spec-schema.md`](slide-maker/references/spec-schema.md).

## Themes

| Key | Name | Slides | Art | Best for |
|---|---|---|---|---|
| `saffron-teal` | Turquoise & Saffron | light + dark hero | girih | business, company profile, annual report |
| `midnight-gold` | Midnight & Gold | dark | rings | luxury, events, premium launches |
| `sage-paper` | Sage & Paper | light + dark hero | waves | academic, research, education |
| `coral-editorial` | Coral Editorial | light + dark hero | mesh | marketing, branding, startups, creative |
| `violet-future` | Violet Future | light + dark hero | grid | tech, AI, startups, digital |
| `blue-swiss` | Swiss Blue | light + dark hero | waves | finance, consulting, corporate |
| `mono-amber` | Mono & Amber | light + dark hero | mesh | portfolios, design, architecture |
| `emerald-night` | Emerald Night | dark | mesh | investing, finance, sustainability |

Each theme defines a full token set (`bg`, `surface`, `ink`, `primary`, `secondary`, `accent`, `hero_*`, `art_colors`) in [`slide-maker/assets/themes.json`](slide-maker/assets/themes.json). Hero slides always use the theme's dark hero palette. Design rules, type scale and grid: [`slide-maker/references/design-system.md`](slide-maker/references/design-system.md).

## Motion

- **Transitions:** slide 1 → Fade (700 ms); slides 2…N → **Morph** (900 ms, `byObject`) written as `mc:AlternateContent` with a Fade fallback for older PowerPoint versions.
- **Persistent Morph objects:** `!!mark` (brand square) and `!!progress` (bottom progress bar) exist on every slide; Morph moves/resizes them as the deck advances.
- **Entrance animations:** every layout registers a staggered sequence (Float Up for cards and titles, Wipe for accent bars, Zoom for badges and stat cards, Fade for media) that starts automatically after the previous step.
- **Control:** `"motion": false` / `"morph": false` in `meta` or on a slide; `"morph_ms": 1200`; CLI `--no-motion` / `--no-morph`.
- **Verified in real PowerPoint:** `SlideShowTransition.EntryEffect` = `3954` for Morph and `3849` for Fade, read back via COM by `render_qa.py`.

Details and how to add your own Morph objects: [`slide-maker/references/motion.md`](slide-maker/references/motion.md).

## Visuals

Each slide decides its visual via `image`, `art`, `seed`:

- **User images** — `"image": {"path": "assets/photo.jpg", "alt": "Team reviewing a prototype"}` (relative to the spec); always preferred, no network. Add `alt` / `image_alt` on content photos for accessibility; generated art, backgrounds and icons are decorative automatically.
- **Sourced photos** — `"image": {"query": "modern office finance", "cache_key": "pitch-office", "art": "grid"}` tries Unsplash (if `UNSPLASH_ACCESS_KEY` is set), then Openverse (no key; CC0/PDM/CC-BY/CC-BY-SA only; anonymous limit ≈ 10 searches/day), then Wikimedia Commons. Photos are cached under `assets/_cache/photos/`, and credits are written to `deck.report.json` and the last slide's speaker notes. If search fails or is rate-limited, the builder silently generates procedural art instead — builds never break offline.
- **Procedural artwork** — 6 deterministic styles (`mesh`, `girih`, `rings`, `waves`, `blocks`, `grid`) seeded per slide and coloured from the theme's art palette.
- **Icons** — 156 bundled Lucide SVGs, tinted per theme token.

Details and licences: [`slide-maker/references/visuals.md`](slide-maker/references/visuals.md).

## Persian & RTL

Set `"language": "fa"` (default) and the deck becomes RTL end to end:

- grids and slot order are read right-to-left; the first item in the spec is the rightmost card;
- Persian paragraphs are right-aligned and tagged `rtl="1"`, Latin-only paragraphs stay LTR;
- every run carries both `a:latin` (Poppins) and `a:cs` (Vazirmatn) so PowerPoint never falls back to Calibri;
- generated numbers (page numbers, counters, ghost numerals) use Persian digits; prose uses `٪`, `٫`, `؟`, `«…»` and keeps ZWNJ; chart data stays in Latin digits;
- charts reverse category order for RTL and tables reverse column order;
- cover meta text, closing contact pills, team initials (with honorific stripping) and the floating stat card were tuned against real rendered Persian text.

Copy rules and details: [`slide-maker/references/persian-rtl.md`](slide-maker/references/persian-rtl.md).

## CLI reference

| Script | Purpose | Main flags |
|---|---|---|
| `scripts/setup_fonts.py` | install bundled Vazirmatn + Poppins for the current user | — |
| `scripts/propose_styles.py` | build 3 style directions + comparison sheet | `--brief`, `--title`, `--subtitle`, `--kind`, `--themes a,b,c`, `--out-dir`, `--no-render`, `--list-kinds` |
| `scripts/build_deck.py` | build `.pptx` + `.report.json` from a spec | `spec`, `-o out.pptx`, `--theme`, `--language`, `--no-motion`, `--no-morph`, `--base template.pptx`, `--validate`, `--list-themes` |
| `scripts/render_qa.py` | PowerPoint → PDF → PNGs + contact sheet + inspect JSON (+ static validation) | `pptx`, `--out-dir`, `--dpi`, `--cols`, `--thumb-width`, `--no-static-check` |
| `scripts/validate_pptx.py` | static OOXML + geometry/overflow/a11y checks, no PowerPoint | `pptx`, `--json report.json`, `--strict`, `--quiet`, `--max-list N` |
| `scripts/inspect_pptx.py` | read a deck: Markdown, ghost deck, stats, placeholders, JSON | `pptx`, `--titles`, `--stats`, `--placeholders`, `--json [file]`, `--no-notes`, `--out file` |
| `scripts/edit_deck.py` | edit an existing deck without rebuilding | `list`, `show --slide N`, `set-text`, `set-notes`, `set-fill`, `set-position`, `set-alt`, `clone`, `delete`, `move`, `hide`, `unhide`; `-o out.pptx`, `--no-backup` |
| `scripts/theme_audit.py` | WCAG contrast audit of bundled themes | `--theme key`, `--json file`, `--quiet`, `--strict` |

`export_pptx.ps1` is called by `render_qa.py` and `propose_styles.py`; you do not run it directly.

## Limitations

- **QA rendering needs desktop PowerPoint on Windows.** On other systems the `.pptx` builds fine; check it in PowerPoint, LibreOffice or Keynote manually. Animated transitions are best judged in PowerPoint 2019/365.
- **Morph support:** PowerPoint 2019/365 (and newer). Older versions play the embedded Fade fallback; Google Slides/Keynote may drop Morph.
- **Fonts are installed locally, not embedded** in the `.pptx`. On another machine install Vazirmatn/Poppins or expect reflow.
- **Photo search is best-effort** and quota-limited (Openverse anonymous); procedural art is the always-available fallback.
- **27 fixed layouts at 16:9** (15 core + 12 pattern layouts). Free-form canvas work, 4:3, or custom illustration is outside the builder — edit in PowerPoint afterwards.
- **Scatter charts have no data labels.** `chart.type: "scatter"` is native and editable with axis bounds and marker styling, but OOXML `scatterChart` has no plot-level `dLbls`, so points are unlabelled; use a side insight, axis labels, or the `matrix` layout for labelled quadrants.
- **Copy budgets are real.** Cards and titles that need much more text should move to `split`, `table`, `statement`, `chart` bullets or `cta` cards instead of shrinking type below the scale.
- **Template support is inheritance, not conversion.** `--base` keeps the template's master/layouts/theme parts and drops its slides; slide-maker's own theme tokens still colour text and shapes and the canvas is forced to 16:9.
- **Static overflow checks are estimates** from bundled font metrics — a strong pre-screen, not a substitute for reading the real PowerPoint render.
- **`edit_deck.py` edits text, notes, fill, position, alt text and slide order**; it does not create new charts/tables or restructure groups (use the spec + builder for that).

## Evals

[`slide-maker/evals/evals.json`](slide-maker/evals/evals.json) contains six test scenarios with expectations: a Persian business request that must pass through the style gate, an English startup pitch where the agent chooses the theme itself, an academic report-to-talk conversion, a restyle/animation request, an in-place edit of an existing deck (set title, hide, clone, alt text) without rebuilding, and a Persian RTL strategy review that must use pattern layouts (roadmap, KPI, matrix, quote, CTA) and annotated charts from the 100-pattern catalog.

## Credits & licences

- **Vazirmatn** (SIL OFL 1.1) — Persian/Arabic typeface, 6 faces in `slide-maker/assets/fonts/` — licence text alongside the fonts.
- **Poppins** (SIL OFL 1.1) — Latin typeface, 4 faces.
- **Lucide** icons (ISC) — 156 SVGs in `slide-maker/assets/icons/`; licence text in `slide-maker/assets/fonts/LICENSE-Lucide.txt`.
- Built with [python-pptx](https://python-pptx.readthedocs.io/), [Pillow](https://python-pillow.org/), [lxml](https://lxml.de/), [resvg-py](https://pypi.org/project/resvg-py/), [PyMuPDF](https://pymupdf.readthedocs.io/) and desktop PowerPoint COM.
- Demo photos (if any) carry their own licence in the deck's speaker notes and report JSON.
