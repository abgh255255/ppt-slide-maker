# slide-maker

**English** · [فارسی](README.fa.md)

An agent skill that turns raw content into modern, designed, **editable** PowerPoint decks (`.pptx`) — with smart layouts, generated or sourced visuals, Persian (RTL) and English (LTR) typography, entrance animations and **Morph** transitions.

Not a template dump: every slide is real PowerPoint objects (text boxes, shapes, grouped cards, native charts, native tables), so the user can keep editing after delivery. Built for and verified with desktop PowerPoint.

![Preview — 16-slide Persian business deck](docs/preview-strategy-fa.jpg)

## What it does

- **Content → slides.** The agent analyses the material, plans a story spine, picks a layout for each idea and writes a compact JSON spec; the builder renders it.
- **Three style directions first.** Unless a style is already fixed, it renders **three slides per candidate theme** from the user's real content (cover, `cards`, full-bleed `manifesto`) with a moodboard, palette swatches and rationale, and builds only after the user picks. For an original art direction it can propose three concept boards the same way.
- **37 layouts** — 15 core layouts (cover, agenda, section, statement, cards, features, steps, timeline, stats, split, compare, chart, table, team, closing), 12 researched pattern layouts (`quote`, `bento`, `matrix`, `funnel`, `pyramid`, `roadmap`, `waterfall`, `cycle`, `gallery`, `beforeafter`, `kpi`, `cta`), 9 editorial layouts (`manifesto`, `magazine_split`, `section_fullbleed`, `metric_wall`, `process_strip`, `annotated_image`, `bento_mixed`, `checklist_cta`, `quote_portrait`) and the `custom` 12-column JSON grid composed from typed blocks — including a real connector `arrow` for flowcharts and state machines.
- **100-pattern research catalog.** [`slide-maker/references/slide-patterns.md`](slide-maker/references/slide-patterns.md) documents 100 modern slide models across 10 categories — composition, text placement, elements, sources and the exact slide-maker layout/feature that implements each one.
- **Chart upgrades.** Native `stacked_column`, `stacked_bar`, `stacked100_column`, `stacked100_bar` and `scatter` charts; `highlight_point` / `highlight_series` mute everything except the hero data; native custom `callout` labels; `gridlines`, axis bounds, value-axis toggle, legend position and label typography controls. `kpi` tiles use editable freeform sparklines.
- **16 themes, token v2** — WCAG-audited palettes in light and dark, flat editorial and depth families; one-word re-theming. Flat themes (`terracotta`, `swiss-red`, `ink-chartreuse`, `nordic-fjord`, `olive-clay`, `mono-news`, `night-plum`, `paper-vermilion`) drop shadows, use near-square radii and print-like art; `highlight` is a tinted surface + colour bar + accent chip and `solid` is the single opt-in fill for one focal element per slide. `header_style` switches the header composition (`standard`, `split`, `overlay`, `centered`, `none`).
- **Display typography.** Estedad Display (Persian) and Fraunces Display (Latin) are bundled for editorial headlines (`"face": "display"`), alongside Vazirmatn and Poppins for body text.
- **Motion built in.** Staggered entrance animations per layout; slide 1 fades, every following slide arrives with a **Morph** transition that glides a persistent logo mark and grows a progress bar.
- **Visuals per slide.** The user's own images, CC-licensed photos (Unsplash / Openverse / Wikimedia), optional duotone treatment, deterministic procedural artwork (10 styles: `mesh`, `girih`, `rings`, `waves`, `blocks`, `grid` + flat `poster`, `halftone`, `lines`, `paper`), and 156 Lucide icons.
- **Markdown in, pacing out.** `md_to_deck.py` turns a Markdown outline (frontmatter, `---` slide breaks, rich bullets, ordered steps, pull quotes, `<!-- notes -->`) into `deck.json` with layout inference. `pacing.py` estimates speaking time per slide from speaker notes, flags missing or overloaded slides and checks a time budget.
- **Persian / RTL is first-class**, not a mirrored afterthought: RTL grids, right-aligned Persian paragraphs, Persian digits, ZWNJ-safe typography, reversed chart categories and table columns, bundled Vazirmatn font.
- **QA in real PowerPoint.** A render script opens the file through COM, exports a PDF, checks transitions and animation counts, rasterises slides, builds a contact sheet and computes a **5-axis design score** (hierarchy, composition, colour, typography, originality; overall ≥ 4.0/5 is a delivery gate).
- **Static QA without PowerPoint.** `validate_pptx.py` checks the OOXML package (zip, XML, relationships, content types, slide list, chart XML), flags shapes past the slide edge, estimates text overflow with the bundled Vazirmatn/Poppins metrics, catches overlapping text boxes, tiny type, missing picture alt text and leftover placeholder words. Exit codes 0/1 so it can gate a loop; `render_qa.py` runs it automatically.
- **Read and edit existing decks.** `inspect_pptx.py` extracts text, tables, chart data and notes as Markdown, prints a ghost deck (`--titles`), stats and placeholders. `edit_deck.py` edits in place: text, notes, fill, position, alt text, clone, move, hide/unhide and delete slides (with `.bak` backup and relationship-safe cloning that keeps Morph timing).
- **Templates, accessibility, contrast.** `build_deck.py --base template.pptx` (or `.potx`) inherits the template's master, layouts and theme; content images accept `image_alt` while generated art, backgrounds and icons are marked decorative automatically; `theme_audit.py` checks every theme pair against WCAG contrast.

## Repository layout

```
ppt-slide-maker/
├── slide-maker/              # the skill — copy this folder into your agent's skills directory
│   ├── SKILL.md              # trigger description + agent workflow
│   ├── scripts/              # builder, layouts (core/pattern/editorial/custom), motion, visuals, QA, design score, style proposals, Markdown import, pacing
│   ├── references/           # spec schema, design system, 100-pattern catalog, motion, visuals, Persian/RTL, workflow, QA checklist
│   ├── assets/               # themes.json (16 themes), Vazirmatn + Poppins + Estedad Display + Fraunces Display fonts (OFL), 156 Lucide icons (ISC)
│   ├── examples/             # deck specs: strategy-fa (16), pitch-en (14), patterns-fa/en (16 each), formative-fa (3 directions × 10 slides), proposals brief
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
| Style proposals — 3 directions × 3 slides | Persian | 9 (cover + cards + manifesto per direction) | 3 themes | entrance only | [`demos/style-proposals.pptx`](demos/style-proposals.pptx) |
| Formative assessment — editorial workshop | Persian, RTL | 10 — editorial layouts, `split` header | `terracotta` (flat) | Morph + entrance | [`demos/formative-assessment-terracotta.pptx`](demos/formative-assessment-terracotta.pptx) |
| Formative assessment — Swiss red | Persian, RTL | 10 — editorial layouts, `split` header | `swiss-red` (flat) | Morph + entrance | [`demos/formative-assessment-swiss-red.pptx`](demos/formative-assessment-swiss-red.pptx) |
| Formative assessment — ink night | Persian, RTL | 10 — editorial layouts, `split` header | `ink-chartreuse` (flat, dark) | Morph + entrance | [`demos/formative-assessment-ink-chartreuse.pptx`](demos/formative-assessment-ink-chartreuse.pptx) |

Spec sources: [`slide-maker/examples/strategy-fa/deck.json`](slide-maker/examples/strategy-fa/deck.json), [`slide-maker/examples/pitch-en/deck.json`](slide-maker/examples/pitch-en/deck.json), [`slide-maker/examples/patterns-fa/deck.json`](slide-maker/examples/patterns-fa/deck.json), [`slide-maker/examples/patterns-en/deck.json`](slide-maker/examples/patterns-en/deck.json) and the three formative-assessment directions in [`slide-maker/examples/formative-fa/`](slide-maker/examples/formative-fa/). All decks were rendered in desktop PowerPoint and reviewed slide by slide; the pattern demos pass `validate_pptx.py --strict` with 0 errors and 0 warnings, and the three formative decks pass static validation with 0 errors / 0 warnings and design scores of 4.64, 4.86 and 4.82 (overall ≥ 4.0).

| English pitch deck | Style proposals |
|---|---|
| ![English pitch deck preview](docs/preview-pitch-en.jpg) | ![Style proposals sheet](docs/preview-styles.jpg) |

| Pattern pack — Persian, RTL | Pattern pack — English, LTR |
|---|---|
| ![Persian pattern pack preview](docs/preview-patterns-fa.jpg) | ![English pattern pack preview](docs/preview-patterns-en.jpg) |

| Formative assessment — terracotta | Formative assessment — Swiss red | Formative assessment — ink night |
|---|---|---|
| ![Terracotta deck preview](docs/preview-formative-terracotta.jpg) | ![Swiss red deck preview](docs/preview-formative-swiss-red.jpg) | ![Ink chartreuse deck preview](docs/preview-formative-ink-chartreuse.jpg) |

## Requirements

- **Python 3.10+** (tested on 3.14) with `python-pptx`, `Pillow`, `lxml`, `requests`, `numpy`.
- **`resvg-py`** for rasterising SVG icons (falls back gracefully if missing).
- **Optional, for QA rendering and rendered style previews:** `pymupdf` and desktop PowerPoint on Windows (the export uses a small PowerShell COM script). Without PowerPoint the deck still builds; `propose_styles.py` falls back to palette cards.

```bash
pip install python-pptx Pillow lxml requests numpy resvg-py pymupdf
```

## Install

The skill is the `slide-maker/` folder. Put it where your agent looks for skills — `~/.agents/skills/` is shared by OpenCode and Antigravity; OpenCode also reads `~/.config/opencode/skills/`, Antigravity reads `~/.gemini/config/skills/`, and project-level `.opencode/skills/` or `.agents/skills/` works too:

```bash
# option A — unzip the packaged skill
unzip dist/slide-maker.skill -d ~/.agents/skills/

# option B — copy the folder from a clone
git clone https://github.com/abgh255255/ppt-slide-maker.git
cp -r ppt-slide-maker/slide-maker ~/.agents/skills/

# optional agent-specific locations
cp -r slide-maker ~/.config/opencode/skills/     # OpenCode
cp -r slide-maker ~/.gemini/config/skills/       # Antigravity
```

Then install the bundled fonts once on that machine (safe to re-run):

```bash
cd ~/.agents/skills/slide-maker
python scripts/setup_fonts.py
```

On Windows, `setup_fonts.py` copies Vazirmatn, Poppins, Estedad Display and Fraunces Display into the per-user fonts folder. Without them, PowerPoint substitutes fonts and text may wrap differently.

## Quick start

```bash
cd slide-maker

# 1. style gate: three slides per candidate direction with the user's real content
python scripts/propose_styles.py --brief examples/proposals/brief.json --out-dir out/proposals

# 2. build the chosen deck (static checks run right after the build)
python scripts/build_deck.py examples/strategy-fa/deck.json -o out/strategy-fa.pptx --theme saffron-teal --validate

# 2b. optional: tour the 12 pattern layouts + chart options in both directions
python scripts/build_deck.py examples/patterns-en/deck.json -o out/patterns-en.pptx --validate
python scripts/build_deck.py examples/patterns-fa/deck.json -o out/patterns-fa.pptx --validate

# 2c. editorial directions: the 10-slide formative-assessment deck in three flat themes
python scripts/build_deck.py examples/formative-fa/terracotta.json -o out/formative-terracotta.pptx --validate
python scripts/build_deck.py examples/formative-fa/swiss-red.json -o out/formative-swiss.pptx --validate
python scripts/build_deck.py examples/formative-fa/ink-chartreuse.json -o out/formative-ink.pptx --validate

# 2d. optional: Markdown outline → deck.json, then build
python scripts/md_to_deck.py talk.md -o out/talk/deck.json --theme terracotta
python scripts/build_deck.py out/talk/deck.json -o out/talk.pptx --validate

# 3. render with real PowerPoint, static validation, design score and contact sheet
python scripts/render_qa.py out/strategy-fa.pptx --dpi 110 --cols 4 --thumb-width 560

# 4. read a deck back, audit without PowerPoint, and check rehearsal pacing
python scripts/inspect_pptx.py out/strategy-fa.pptx --titles
python scripts/validate_pptx.py out/strategy-fa.pptx --json out/strategy-fa.validation.json
python scripts/pacing.py examples/formative-fa/terracotta.json --target-min 10

# 5. browse layouts and themes
python scripts/list_layouts.py
python scripts/build_deck.py --list-themes
```

`render_qa.py` writes `out/strategy-fa_qa/` with the PDF, per-slide PNGs, `contact_sheet.png`, `inspect.json`, `inspect_summary.txt`, `static_validation.json` and `design_score.json`. For the demo spec the build report says `slides=16`, `morph_transitions=15`, `animated_slides=16`; the PowerPoint inspection shows `Fade (3849)` on slide 1 and `Morph (3954)` on slides 2–16. The design score must reach **overall ≥ 4.0/5** (hierarchy, composition, colour, typography, originality) to pass the delivery gate.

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

1. **Analyse** the user's content: goal, audience, language/direction, story spine, figures table, slide plan, visual needs per slide. If the input is a Markdown outline or talk notes, convert it first with `md_to_deck.py` and refine the slides.
2. **Propose 3 styles** (gate): run `propose_styles.py` with the deck's title/subtitle and kind → `style_proposals.png` + `style_proposals.pptx` + `proposals.json`. Each direction shows **three slides** from the real content (cover, cards, manifesto), a moodboard, palette swatches and a rationale. The user picks a direction, or mixes ("palette of 1, dark hero of 2"). For an original direction, propose 3 art concepts the same way.
3. **Write `deck.json`** following `references/spec-schema.md` and the copy budgets (layout menu from `list_layouts.py`, 37 layouts); build with `build_deck.py --validate`.
4. **Render & QA**: fix `validate_pptx.py` findings, read the ghost deck (`inspect_pptx.py --titles`), run `render_qa.py` (static validation + design score ≥ 4.0), read the contact sheet and dense slides at full size, fix overflow/overlap/order issues, re-render, check pacing with `pacing.py` for talks, then deliver the `.pptx`, the contact sheet, and a short summary with image credits and editing notes.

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

### Pattern layouts (12)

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
grouped staggered animations and Morph-friendly chrome. `bento`, `pyramid`, `cycle`, `cta` and `compare` were redesigned for density and readability.

### Editorial layouts (9, in `scripts/editorial.py`)

Full-bleed, magazine-style compositions with `tone: dark | primary | accent | paper` (a contrast safeguard falls back to ink when a colour would be unreadable).

| Layout | Use for | Key fields |
|---|---|---|
| `manifesto` | full-bleed typographic statement mid-deck | `text` (2–4 lines), optional `number`, `eyebrow`, `author`, `role`, `tone` |
| `magazine_split` | asymmetric editorial spread: text column + large art/photo panel | `title`, `lede`, `bullets[]` or `items`, `media_side`, `media_width`, `stat`, visual, `tone` |
| `section_fullbleed` | chapter divider over full-bleed imagery with a giant index number | `number`, `eyebrow`/`kicker`, `title`, `subtitle`, visual, `tone` |
| `metric_wall` | 3–6 big authored numerals on hairline structure (no charts) | `items[{value, unit, label, note, highlight}]`, `columns`, `tone` |
| `process_strip` | 3–5 phases on a continuous rule with dots; highlighted phase gets a fitted tinted card | `items[{icon, title, text, highlight, solid}]`, `tone` |
| `annotated_image` | large visual with 3–4 numbered annotations on the opposite column | visual, `title`, `lede`, `items[{title, text, highlight}]`, `tone` |
| `bento_mixed` | 4–6 unequal tiles tiling the grid with no holes | `items[{icon, title, text, image/art, span, highlight, solid, tone}]`, `columns`, `rows`, `tone` |
| `checklist_cta` | full-bleed action slide: headline, 3–4 checklist rows, commitment bar with action pill | `title`, `lede`, `items[{title, text, highlight}]`, `action{label, note}`, `tone` |
| `quote_portrait` | full-bleed portrait/art with a large overlaid quote, name and role | `quote`, `name`, `role`, visual, `quote_size` |

### `custom` layout — 12-column JSON grid

`custom` composes a slide from typed blocks placed on a grid whose columns are numbered in reading order (col 1 = reading edge, so the same spec works for RTL and LTR). Blocks: `text`, `eyebrow`, `list`, `stat`, `card`, `quote`, `image`, `shape`, `icon`, `bar`, `number`, `rule`, `arrow`. The `arrow` block draws a real connector arrow between two grid cells (`from`/`to` as `[col,row]` cells or `{"col":[c1,c2],"row":[r1,r2]}` spans, optional `arrow: "both" | "none"`) for flowcharts and state-machine diagrams; grid `hero`/dark tone is supported. Full reference: [`slide-maker/references/spec-schema.md`](slide-maker/references/spec-schema.md).

### Header style & slide options

`meta.header_style` (or per-slide `header_style`) chooses the header composition: `standard` (eyebrow above title), `split` (eyebrow in a side column beside the title), `overlay` (header over full-bleed art), `centered`, `none`.

Every slide also accepts `section`, `notes`, `eyebrow`, `lede`, `image` / `art` / `seed`, `theme` (per-slide override), `tone`, `highlight`, `solid`, `header_style`, `morph_ms`, `motion`, `morph`. Full field list: [`slide-maker/references/spec-schema.md`](slide-maker/references/spec-schema.md).

## Themes

| Key | Name | Slides | Art | Best for |
|---|---|---|---|---|
| `terracotta` | Terracotta Workshop | light, flat | poster | workshops, education, editorial reports |
| `swiss-red` | Swiss Red | light, flat | halftone | sharp corporate, product, Swiss/typographic decks |
| `ink-chartreuse` | Ink & Chartreuse | dark, flat | poster | modern tech keynotes, night sessions |
| `nordic-fjord` | Nordic Fjord | light, flat | halftone | research, policy, calm institutional decks |
| `olive-clay` | Olive & Clay | light, flat | lines | culture, sustainability, field work |
| `mono-news` | Mono News | light, flat | halftone | journalism, data stories, print-style briefs |
| `night-plum` | Night Plum | dark, flat | poster | creative events, evening talks |
| `paper-vermilion` | Paper & Vermilion | light, flat | paper | academic, humanities, book-like reports |
| `coral-editorial` | Coral Editorial | light + dark hero | mesh | marketing, branding, startups, creative |
| `sage-paper` | Sage & Paper | light + dark hero | waves | academic, research, education |
| `blue-swiss` | Swiss Blue | light + dark hero | waves | finance, consulting, corporate |
| `saffron-teal` | Turquoise & Saffron | light + dark hero | girih | business, company profile, annual report |
| `mono-amber` | Mono & Amber | light + dark hero | mesh | portfolios, design, architecture |
| `midnight-gold` | Midnight & Gold | dark | rings | luxury, events, premium launches |
| `emerald-night` | Emerald Night | dark | mesh | investing, finance, sustainability |
| `violet-future` | Violet Future | light + dark hero | grid | tech, AI, startups, digital |

Each theme defines a full token-v2 set (`bg`, `surface`, `surface_alt`, `ink`, `primary`, `primary_tint`, `highlight_bg`, `secondary`, `accent`, `hero_*`, `on_dark`, `dark_bg`, `art_colors`, `art_duotone`, `flat`, `radius`, family/mood/use metadata) in [`slide-maker/assets/themes.json`](slide-maker/assets/themes.json). All 16 pass `theme_audit.py` (WCAG contrast). Flat themes set `"flat": true` — no drop shadows, near-square radii, flat print art, highlight as tinted surface and `solid` as the opt-in focal fill. Hero slides always use the theme's dark hero palette. Design rules, type scale and grid: [`slide-maker/references/design-system.md`](slide-maker/references/design-system.md).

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
- **Procedural artwork** — 10 deterministic styles seeded per slide and coloured from the theme's art palette: gradient styles `mesh`, `girih`, `rings`, `waves`, `blocks`, `grid` and flat print styles `poster`, `halftone`, `lines`, `paper`. Flat themes substitute their print art for gradient requests.
- **Duotone images** — content photos accept an optional duotone treatment (`duotone` tokens `art_duotone`) for cohesive editorial decks.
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
| `scripts/setup_fonts.py` | install bundled Vazirmatn, Poppins, Estedad Display and Fraunces Display for the current user | — |
| `scripts/propose_styles.py` | build 3 style directions (3 slides per theme + moodboard + rationale) + comparison sheet | `--brief`, `--title`, `--subtitle`, `--kind`, `--themes a,b,c`, `--count`, `--out-dir`, `--no-render`, `--list-kinds` |
| `scripts/build_deck.py` | build `.pptx` + `.report.json` from a spec | `spec`, `-o out.pptx`, `--theme`, `--language`, `--no-motion`, `--no-morph`, `--base template.pptx`, `--validate`, `--list-themes` |
| `scripts/render_qa.py` | PowerPoint → PDF → PNGs + contact sheet + inspect JSON + static validation + design score | `pptx`, `--out-dir`, `--dpi`, `--cols`, `--thumb-width`, `--no-static-check`, `--no-design-score` |
| `scripts/validate_pptx.py` | static OOXML + geometry/overflow/a11y checks, no PowerPoint | `pptx`, `--json report.json`, `--strict`, `--quiet`, `--max-list N` |
| `scripts/inspect_pptx.py` | read a deck: Markdown, ghost deck, stats, placeholders, JSON | `pptx`, `--titles`, `--stats`, `--placeholders`, `--json [file]`, `--no-notes`, `--out file` |
| `scripts/edit_deck.py` | edit an existing deck without rebuilding | `list`, `show --slide N`, `set-text`, `set-notes`, `set-fill`, `set-position`, `set-alt`, `clone`, `delete`, `move`, `hide`, `unhide`; `-o out.pptx`, `--no-backup` |
| `scripts/theme_audit.py` | WCAG contrast audit of bundled themes | `--theme key`, `--json file`, `--quiet`, `--strict` |
| `scripts/design_score.py` | 5-axis design rubric (hierarchy, composition, colour, typography, originality); overall ≥ 4.0 gate | `pptx`, `--pngs dir`, `--json file`, `--min-score 4.0`, `--quiet` |

| `scripts/list_layouts.py` | list all 37 layouts grouped core/pattern/editorial/custom | `--group core`, `--keys` |
| `scripts/md_to_deck.py` | Markdown outline → `deck.json` (frontmatter, `---` breaks, rich bullets, steps, quotes, notes, layout inference) | `md`, `-o deck.json`, `--theme`, `--language`, `--header-style` |
| `scripts/pacing.py` | rehearsal pacing from speaker notes: words, seconds, cumulative clock, flags, time budget | `deck.json`, `--wpm 135`, `--target-min N`, `--out pacing.json` |

`export_pptx.ps1` is called by `render_qa.py` and `propose_styles.py`; you do not run it directly.

## Limitations

- **QA rendering needs desktop PowerPoint on Windows.** On other systems the `.pptx` builds fine; check it in PowerPoint, LibreOffice or Keynote manually. Animated transitions are best judged in PowerPoint 2019/365.
- **Morph support:** PowerPoint 2019/365 (and newer). Older versions play the embedded Fade fallback; Google Slides/Keynote may drop Morph.
- **Fonts are installed locally, not embedded** in the `.pptx`. On another machine install Vazirmatn/Poppins/Estedad Display/Fraunces Display or expect reflow.
- **Photo search is best-effort** and quota-limited (Openverse anonymous); procedural art is the always-available fallback.
- **37 fixed layouts at 16:9** (15 core + 12 pattern + 9 editorial + the `custom` JSON grid). Free-form canvas work, 4:3, or custom illustration is outside the builder — edit in PowerPoint afterwards (or compose the slide with `custom` blocks).
- **The design score is a rule-based heuristic** (hierarchy, composition, colour, typography, originality) computed from the spec and rendered PNGs — a delivery gate, not a substitute for human visual review.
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
- **Estedad Display** (SIL OFL 1.1) — Persian display typeface for editorial headlines.
- **Fraunces** (SIL OFL 1.1) — Latin display typeface (Fraunces Display).
- **Lucide** icons (ISC) — 156 SVGs in `slide-maker/assets/icons/`; licence text in `slide-maker/assets/fonts/LICENSE-Lucide.txt`.
- Built with [python-pptx](https://python-pptx.readthedocs.io/), [Pillow](https://python-pillow.org/), [lxml](https://lxml.de/), [resvg-py](https://pypi.org/project/resvg-py/), [PyMuPDF](https://pymupdf.readthedocs.io/) and desktop PowerPoint COM.
- Demo photos (if any) carry their own licence in the deck's speaker notes and report JSON.
