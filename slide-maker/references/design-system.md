# Design system

What makes these decks look like one designed product instead of a pile of slides:
fixed margins, one type scale, one palette per deck, one chrome (logo mark, section
label, page number, progress bar), generous spacing, and a small set of layout
archetypes used in a deliberate rhythm.

## Canvas & grid

- 16:9, **13.333 × 7.5 in** (EMU-precise). No 4:3 support.
- Side margins **0.72 in**; content width **CW = 11.893 in** (W − 2 × 0.72; the 16:9 canvas is 13.333 in wide).
- Header zone: `eyebrow` at y = 0.98, `title` at 31 pt extrabold (≤ 0.92 in tall, single
  line; it auto-shrinks if longer), `lede` 13.5 pt muted under it. Layouts return the
  y where content may start (2.15-2.2 in typically).
- Content bottom **6.72 in**; footer baseline 6.9 in; progress bar at 7.235 in.
- Column grids come from `Deck.slots(widths, gap, …)`: positions are computed
  left→right and returned in **reading order** (first item at the right edge in RTL).
  Use `deck.x_start(w)` / `deck.x_end(w)` for single boxes, never hard-coded x that
  assumes LTR.
- Gaps: 0.24-0.30 in between cards, 0.42-0.55 in between a side column and a chart/visual.
- Corner radii: cards 0.16-0.22 in, pills fully rounded, media cards 0.24-0.26 in.
  Radii are soft, never mixed randomly on one slide.

## Typography

Four bundled open-source families (SIL OFL, licences in `assets/fonts/`):

| Script | Family | Weights shipped | Used for |
|---|---|---|---|
| Persian / Arabic | **Vazirmatn** | Regular, Medium, SemiBold, Bold, ExtraBold, Black | body, labels, charts and the `a:cs` slot of every run |
| Latin | **Poppins** | Regular, Medium, SemiBold, Bold | Latin body, numbers, charts |
| Persian display | **Estedad Display** | Regular, Bold, Black (`EstedadDisplay-Black` / `Black-Regular`) | editorial display headlines when a paragraph sets `"face": "display"` |
| Latin display | **Fraunces Display** | Regular, Bold | Latin display headlines with `"face": "display"` / `"serif"` |

Every run writes both `a:latin` (Poppins) and `a:cs` (Vazirmatn). Weight names map to
exact family names: 400 → `Vazirmatn`/`Poppins`, 500 → `… Medium`, 600 → `… SemiBold`,
700 → bold flag on the regular family, 800/900 → `Vazirmatn ExtraBold` / `Black`
(Poppins Bold for Latin). Display faces are opt-in per paragraph (`"face": "display"`
picks Estedad Display for Persian and Fraunces Display for Latin runs; `"serif"` picks
Fraunces). `setup_fonts.py` registers all fourteen faces for the current user.
When estimating title boxes, use body-face metrics (omit `face` in `estimate_lines`) —
display faces under-measure shaped Persian in the static validator.

Type scale (pt):

| Role | Size | Weight | Notes |
|---|---|---|---|
| Cover title | 62 / 54 / 46 | extrabold | by character count (≤42 / ≤80 / more) |
| Section title | 48 | extrabold | with giant ghost numeral (220 pt, 24% alpha) |
| Statement / quote | 42 / 34 / 27 | extrabold | by length: ≤110 / ≤190 / more chars |
| Closing title | 62 | extrabold | centred |
| Split title | 38 | extrabold | |
| Slide title | 31 | extrabold | 1 line, always a message |
| Card / feature title | 14.5-20 | semibold | by layout and card width |
| Stat value | 58 (3 cards) / 48 (4 cards) | bold | with a 48 %-size unit in accent colour |
| Lede / subtitle | 13.5-17 | regular | muted/hero-muted |
| Body | 11.5-13.8 | regular | line spacing 1.4-1.65 |
| Eyebrow / pill / caption | 10.5-12.5 | semibold/medium | primary or secondary colour |
| Chrome (brand, section, page) | 9-11 | medium/semibold | muted, ~90 % alpha |

Line spacing: headings 1.1-1.2, body 1.4-1.65, single-line labels 1.0. Never go below
~9 pt for anything the audience should read; 11 pt is the practical floor for body text.

**Text fitting.** `Deck.add_text` estimates wrapped line count with the real bundled
font metrics (Pillow) and steps the size down (×0.94) until the block fits its box
(`min_scale` default 0.62). Wrapping itself is left to PowerPoint. That means: if a
block would need < 80 % of its designed size, the copy is too long — cut copy or pick
another layout rather than letting the fitter shrink everything.

## Colour tokens

Each theme in `assets/themes.json` defines a full token set; layouts only ever use
tokens, so re-theming a deck is a one-word change.

| Token | Role |
|---|---|
| `bg`, `bg_alt`, `surface`, `surface_alt` | page background, alternate bands/cells, cards, nested cards |
| `ink`, `muted`, `line` | primary text, secondary text, hairlines and borders |
| `primary`, `primary_ink`, `primary_tint`, `highlight_bg` | brand colour, text on primary, tint chip, highlight surface |
| `secondary`, `secondary_ink` | highlight / accent action colour (pills, inverse cards, eyebrows, bullets, progress fill on heroes) |
| `accent` | third colour, used sparingly (bars, chart series, icons) |
| `hero_bg`, `hero_bg2`, `hero_ink`, `hero_muted` | dark hero palette for cover/section/closing and the dark insight column in `chart` |
| `on_dark`, `dark_bg` | text on dark slides and dark full-bleed surface (`tone: dark`) |
| `art_colors`, `art_duotone` | 5-colour art ramp and two-colour duotone pair |
| `art` | default procedural style (`poster`, `halftone`, `lines`, `paper`, `girih`, `rings`, `waves`, `mesh`, `grid`, `blocks`) |
| `dark_slides` | `true` for dark themes: cards use `surface` on the dark `bg`; shadow strength is reduced |
| `flat`, `radius` | flat editorial mode switch and base corner radius (0-0.05 in on flat themes) |

Theme rows also carry `family` (`warm`, `cool`, `editorial`, `dark` …), `mood_fa/en`,
`use_fa/en`, `tags_fa/en` and `name_fa/en` used by `propose_styles.py` and the docs.

### Theme presets (16, token v2)

| Key | Name | Slides | Art | Palette (bg · primary · secondary · accent · hero_bg) |
|---|---|---|---|---|
| `terracotta` | Terracotta Workshop | light, flat | poster | `#F3EDE3` · `#B4472D` · `#D7A23F` · `#5E6B4F` · `#171512` |
| `swiss-red` | Swiss Red | light, flat | halftone | `#F4F2EC` · `#111111` · `#D6281E` · `#1D4E89` · `#101010` |
| `ink-chartreuse` | Ink & Chartreuse | dark, flat | poster | `#121211` · `#D7F25B` · `#E8E1CF` · `#E2684A` · `#0C0C0B` |
| `nordic-fjord` | Nordic Fjord | light, flat | halftone | `#EEF3F4` · `#0E5A6B` · `#E18B3A` · `#C24E5A` · `#08242C` |
| `olive-clay` | Olive & Clay | light, flat | lines | `#F1EFE2` · `#4E5D2E` · `#C97B4A` · `#8C2F39` · `#1C2214` |
| `mono-news` | Mono News | light, flat | halftone | `#FAF9F5` · `#111111` · `#C8202A` · `#1D4E89` · `#0D0D0D` |
| `night-plum` | Night Plum | dark, flat | poster | `#14101F` · `#F0785F` · `#E9C46A` · `#8FB8FF` · `#0C0915` |
| `coral-editorial` | Coral Editorial | light | mesh | `#FBF4EC` · `#C4462D` · `#1E6E6A` · `#B57700` · `#231A17` |
| `paper-vermilion` | Paper & Vermilion | light, flat | paper | `#F4EFE4` · `#171512` · `#B53D25` · `#2D6A5A` · `#16140F` |
| `sage-paper` | Sage & Paper | light | waves | `#F4F1E7` · `#55705A` · `#C98A4B` · `#A44A3F` · `#24332B` |
| `blue-swiss` | Swiss Blue | light | waves | `#F5F7FA` · `#1F5BD8` · `#F2B33D` · `#E0574A` · `#0B1B36` |
| `saffron-teal` | Turquoise & Saffron | light | girih | `#F7F2E8` · `#0D7A79` · `#E2A23A` · `#C4553B` · `#0C1A28` |
| `mono-amber` | Mono & Amber | light | mesh | `#F7F6F2` · `#141414` · `#F2A900` · `#E2543C` · `#101010` |
| `midnight-gold` | Midnight & Gold | dark | rings | `#0F1626` · `#E3B25A` · `#6E5EE6` · `#4CC9B0` · `#090F1C` |
| `emerald-night` | Emerald Night | dark | mesh | `#0C1C18` · `#46B58F` · `#E7C27A` · `#E07A5F` · `#07130F` |
| `violet-future` | Violet Future | light | grid | `#F6F4FB` · `#5B3DF5` · `#C6F24E` · `#D24E2E` · `#0E0A24` |

Every theme passes `theme_audit.py` (WCAG contrast of text pairs) — rerun it after
editing `assets/themes.json`.

### Flat editorial mode

The seven flat themes (`terracotta`, `swiss-red`, `ink-chartreuse`, `nordic-fjord`,
`olive-clay`, `mono-news`, `night-plum`, plus `paper-vermilion`) carry `"flat": true`
and `"radius": 0-0.05`. When flat is on (the theme or `meta.flat`):

- no drop shadows (shapes and pictures);
- rounded shapes use the theme radius (near-square corners, hairline border);
- gradient art (`mesh`, `girih`, `rings`, `waves`, `blocks`, `grid`) is replaced by the
  theme's flat art style (`poster`, `halftone`, `lines`, `paper`); `"art_style": "mesh"`
  forces a gradient back on;
- inverted cards and panels are drawn **only** when the spec sets `"highlight": true`;
- `highlight` is a surface treatment: tinted surface + colour bar + accent chip;
  `"solid": true` (optionally `"tone": "primary" | "accent"`) is the single opt-in
  solid fill per slide for the one focal element (hero tile, key card, CTA bar).

Use flat editorial themes when the deck must read as designed by hand (reports,
editorial, education, keynotes). Use the non-flat themes when you want soft shadowed
cards.

Selection heuristic: workshops/education/editorial → `terracotta` or `olive-clay`;
sharp corporate/product/Swiss → `swiss-red` or `mono-news`; modern tech keynote →
`ink-chartreuse` or `night-plum`; business report → `saffron-teal` or `blue-swiss`;
academic/research → `sage-paper`, `nordic-fjord` or `blue-swiss`; marketing/creative →
`coral-editorial`; finance/luxury → `midnight-gold` / `emerald-night`; portfolio/design →
`mono-amber`. `propose_styles.py` encodes this in `KIND_THEMES` and spreads the three
options across visual families (light/dark, warm/cool, flat/rich).

### Header style

`meta.header_style` (or per-slide `header_style`) chooses the header composition:
`standard` (eyebrow above title), `split` (eyebrow in a side column beside the title,
Swiss/editorial look), `overlay` (header over full-bleed art), `centered`, `none`.
Pick one style per deck; `split` on every slide or on a few key slides at most.

## Chrome (every slide)

Drawn by `Deck.chrome()` (hero vs content variant):

1. `!!mark` — rounded square in the header, **secondary** colour and 0.46 in on hero
   slides, **primary** and 0.24 in on content slides. Named with `!!` so Morph glides
   and resizes it between slides. This is the brand's anchor on every page.
2. Brand name next to the mark (from `brand.name`).
3. Section label at the opposite top corner (from `section`, 9.5 pt muted).
4. Page number `07 / 16` at bottom-end (Persian digits on `fa`), footer text at
   bottom-start.
5. `progress-track` hairline across the bottom + `!!progress` bar filling `(idx+1)/total`
   of the content width, anchored to the reading-start edge. Morph grows it from slide
   to slide — a subtle, constant sense of progression.

Hero slides draw chrome in `hero_*` colours and a larger mark; content slides use
`ink`/`muted`/`primary`. Never duplicate chrome manually in a layout.

## Layout catalog (composition notes)

| Layout | Composition | Motion (default) |
|---|---|---|
| `cover` | Full-bleed generated/photo background, dark gradient scrim from the reading side, pill eyebrow, 62 pt title, subtitle, bottom meta row with hairline separators | eyebrow fade → title float → subtitle fade → meta groups |
| `agenda` | Header + numbered list (1 or 2 columns) and a rounded media card with caption pill; or 2-column list only (`no_image`) | rows Float Up in sequence |
| `section` | Hero background, 220 pt ghost part number on the end side, accent bar wipe, kicker, 48 pt title, description | numeral fade → bar wipe → title float → desc fade |
| `statement` | Ghost quotation mark, eyebrow top corner, huge statement text, author + role pinned bottom with accent bar; optional side visual | quote mark fade → statement float → author |
| `cards` | 2-4 cards in a row: tinted icon chip (or big tag/rule), title, body, optional foot; one card may be inverted (`highlight`) | cards Float Up 80 ms apart |
| `features` | 4/6/8 soft cells in 4 or 3 columns: icon, short title, one-liner. Flat, no shadow | cells Float Up 65 ms apart |
| `steps` | 3-5 cards: overlapping number badge + optional icon, title, text, chevron connectors between cards | cards Float Up 85 ms apart |
| `timeline` | Horizontal axis with ring nodes; cards alternate above/below; pill labels; connector ticks | axis fade → cards Float Up in order |
| `stats` | 3-4 tall KPI cards: icon chip/rule, huge value + unit, label, note; first (or flagged) card inverted | cards Float Up 85 ms apart → footnote |
| `split` | Rounded media card (photo or art) with floating white stat card; opposite column: eyebrow, 38 pt title, accent bar, body, bullets | media fade → eyebrow/title → bar wipe → body → bullets → stat zoom |
| `compare` | Two rounded panels: icon chip + title + tick list; right panel inverted; `VS` badge bridging the gap with a canvas-coloured ring; optional verdict bar | left Float → VS zoom → right Float → verdict |
| `chart` | Dark insight column on the reading-start side (accent rule, bold insight, bullets) + chart panel with native chart | insight Float → panel fade → chart fade |
| `table` | Native table with dark header, banded rows, highlighted row, hairline bottom borders, first column semibold | table fade → footnote |
| `team` | 3-4 cards with circular avatar (photo or initials), name, role, note, vertically centred block | cards Float Up 85 ms apart |
| `closing` | Hero background, centred eyebrow + accent bar + 62 pt title + subtitle, glass contact pills with icons | eyebrow → bar → title → subtitle → pills |

### Pattern pack layouts (12 layouts — 37 layouts total with 15 core + 9 editorial + custom)

All twelve are content-style layouts (they never switch to the dark hero palette), built
in `scripts/patterns.py`. They reuse the same header, `x_start`/`x_end`/`slots` grid,
theme tokens, alt-text rules and grouped entrance animations as the core layouts. The
full field tables are in `spec-schema.md`; the 100-pattern research catalog that maps
each layout to real-world usage is in `slide-patterns.md`.

| Layout | Composition | Motion (default) |
|---|---|---|
| `quote` | Rounded portrait media at reading start; large pull-quote at reading end with kicker, accent rule, name/role/source pinned to the bottom | media fade → quote float → attribution |
| `bento` | 4×2 tile grid; first tile defaults to a 2×2 inverted hero, other tiles 1×1 (icon, tag, value/unit, title, text); optional image tiles with bottom scrim; explicit `cols`/`rows` spans | hero tile float → supporting tiles staggered ~60 ms |
| `matrix` | Rounded panel with vertical/horizontal axes, arrows, low/high captions and axis labels; four quadrant cards in reading order (top-start → bottom-end), optional dark/glass insight column; numeric `x`/`y` chips for placement | panel fade → quadrant cards float 70 ms apart |
| `funnel` | Centred tapering stage bars proportional to value, label at reading start and value at reading end, auto conversion chips between stages; optional side insight panel | stage bars wipe/float top → bottom → insight |
| `pyramid` | 3–6 widening layers from apex to base, numbered level circles, centred labels, optional value at reading end and a numbered description column or side insight | layers float apex → base → notes |
| `roadmap` | Gantt drawn from shapes: period header + vertical grid lines, task/owner column at reading start, bars with progress overlay, milestone diamonds, optional today line and legend | grid/axis fade → rows float top → bottom |
| `waterfall` | Shape bridge chart: total bars anchored at zero, delta bars floating from the running total, connectors between steps, value + label per bar, increase/decrease/total legend | bars rise in sequence → connectors fade |
| `cycle` | Four cards at top/end/bottom/start around a ring with direction badges and a centre stat disc (kicker/value/label); any non-4 count becomes a clean card grid with the centre stat in a bottom strip | centre zoom → cards float around the loop |
| `gallery` | Mosaic of 1–8 rounded image/art tiles (4 → 2×2, 5 → 2×2 hero + four tiles, 6 → 3×2, 7 → custom span, 8 → 4×2); bottom gradient scrim carries tag, title and caption | tiles fade/float in order → caption overlays |
| `beforeafter` | Two large rounded image/art panels (Before at reading start, After at reading end) with label pills, bottom scrim titles/captions, central arrow badge and optional verdict bar | before fade → after fade → badge zoom → verdict |
| `kpi` | 4 tall metric tiles in one row (5–8 in a compact 4×2 grid): label, big value + unit, delta chip, editable sparkline, goal progress bar, note; first tile inverted; optional footnote | tiles float 70 ms apart → sparklines/progress reveal |
| `cta` | Header + 1–4 numbered action cards (icon, title, text, owner/due footer) and a full-width primary action bar with a button pill and note/contact line; 5+ actions fall back to a grid | cards float → action bar wipe/float |

On flat themes the cover/closing become a solid `hero_bg` with a print-like generated
art panel (`_flat_art_panel`) and an accent edge rule; `highlight` is a tinted surface
(no default inversion on stats/compare/bento/funnel/pyramid/kpi), and `solid` is opt-in.
`bento`, `pyramid`, `cycle`, `cta` and `compare` were redesigned for density and
readability on both directions.

### Editorial pack layouts (9 additions, in `scripts/editorial.py`)

Full-bleed, magazine-style compositions with `tone: dark | primary | accent | paper`
(a contrast safeguard falls back to ink when a colour would be unreadable).

| Layout | Composition | Motion (default) |
|---|---|---|
| `manifesto` | Full-bleed typographic statement mid-deck: giant display lines, optional number watermark, eyebrow chip and author/role caption; `tone: dark` is the classic ink statement | eyebrow → lines float → caption |
| `magazine_split` | Asymmetric editorial spread: text column (eyebrow, display title, lede, ≤ 4 bullets, optional stat) + large art/photo panel with scrim and caption | text column → media panel |
| `section_fullbleed` | Chapter divider over full-bleed art/photo with a giant index number and kicker/title/subtitle | number → title → subtitle |
| `metric_wall` | 3–6 big authored numerals on hairline structure (no charts); one item can be highlighted/solid | numerals rise in sequence |
| `process_strip` | 3–5 phases on a continuous rule with dots; the highlighted phase gets a fitted tinted card (solid opt-in) | rule wipes → phases float |
| `annotated_image` | Large visual with 3–4 numbered annotations on the opposite column | visual fade → notes float 70 ms apart |
| `bento_mixed` | 4–6 unequal tiles tiling the grid with no holes (`span: [cols, rows]`); a big highlighted tile is the focal block and solid by default | hero tile zoom → tiles stagger |
| `checklist_cta` | Full-bleed action slide: headline, 3–4 checklist rows, commitment bar with action pill + note; often `tone: dark` | rows float → action bar wipe |
| `quote_portrait` | Full-bleed portrait/art with a large overlaid quote, name and role (flat veil on flat themes) | media fade → quote float → attribution |

### `custom` layout — 12-column JSON grid

`custom` composes a slide from typed blocks placed on a grid whose columns are numbered
in reading order (col 1 = reading edge, so the same spec works for RTL and LTR). Blocks:
`text, eyebrow, list, stat, card, quote, image, shape, icon, bar, number, rule, arrow`.
`arrow` draws a real connector arrow between two grid cells (`from`/`to` as `[col,row]`
cells or `{"col":[c1,c2],"row":[r1,r2]}` spans, optional `arrow: "both" | "none"`,
`line_w`, `color`) — use it for flowcharts and state-machine diagrams on slides.
Full block reference: `spec-schema.md` → `custom`.

### Rhythm recipes

- **Business report (12-16):** cover → agenda → 3-4 sections, each followed by 2-3
  evidence slides (cards / stats / chart / table / split) → statement → timeline →
  compare → closing.
- **Investor pitch (12-14):** cover → agenda (or skip) → cards (problem) → stats
  (traction) → steps (solution) → chart (doughnut revenue mix) → chart (line growth) →
  split (market) → compare (why us) → timeline (roadmap) → table (use of funds) →
  statement (vision) → team → closing.
- **Talk / academic (8-14):** cover → agenda → section per part → statement + cards +
  chart + split with figures → table (results) → closing.
- **Short update (5-7):** cover → stats → cards (highlights) → chart or table →
  steps (next) → closing.
- **Modern report / pattern mix (12-16):** cover → bento (at a glance) → chart with
  highlight + callout → beforeafter (transformation) → roadmap (Gantt) → waterfall
  (bridge) → matrix (priorities) → kpi (dashboard) → quote (voice of customer) →
  gallery (evidence) → cta (next steps).
- **Pattern mini-arcs:** use `gate`-free conceptual sequences such as
  `funnel → kpi` (pipeline → results), `pyramid → roadmap` (operating model → plan),
  `cycle → kpi` (rhythm → metrics), `matrix → cta` (prioritize → decide),
  `quote → beforeafter` (testimonial → proof). Keep one highlighted element per slide:
  one hero bento tile, one inverted quadrant, one accent stage, one highlighted KPI.

Never put two of the same layout back-to-back (two `chart` slides that tell one
before/after argument are the one exception). Put a `section` or `statement` between
two dense slides to let the audience breathe. One highlighted element per slide is
enough (one inverted card, one accent column, one verdict bar).

## Do / Don't

**Do**
- Write slide titles as complete messages ("درآمد خدمات دیجیتال در ۹ ماه ۳۸٪ رشد کرد").
- Use one number per stat and one insight sentence per chart.
- Use the theme's tokens everywhere; add a hex colour only for a chart series or a
  deliberate data highlight.
- Keep each slide at one visual weight: cards OR a big number OR a chart, not all three.
- Add `notes` for anything the presenter must say that is not on the slide.

**Don't**
- Don't centre paragraphs of body text; only hero titles, pills and the closing slide
  are centred.
- Don't shrink font sizes below the type scale to make text fit — cut text.
- Don't put shadows on flat cells (`features`) or on small pills; shadows are for
  cards/media/floating elements only (already handled by the layouts).
- Don't mix generated art and stock photos on the same slide. This also applies inside a
  `gallery`/`bento` mosaic: give every tile the same visual family (all art, or all
  supplied photos).
- Don't add emoji as icons; use Lucide icon names.
- Don't put paragraphs into `matrix` quadrants, `funnel` stages, `pyramid` layers or
  `roadmap` tasks; those are scannable labels with at most one short line of support.
- Don't flatten charts to images: use native `chart` options (`highlight_point`,
  `highlight_series`, `callout`, stacked/scatter) and shape-drawn charts
  (`waterfall`, `kpi` sparklines, `roadmap`) only where PowerPoint has no native
  equivalent; they stay editable shapes.
- Don't use more than 2 font families/weights beyond the defined mapping, and never
  introduce a new typeface.

## What "modern / not dated" means here

The look follows 2025-2026 decks (bold extrabold titles, generous whitespace, soft
rounded cards, single-metric hero numbers, one accent colour, a live progress bar,
one idea per slide) and avoids the clichés seen in older sample decks: thin Calibri
body at 16 pt, clip-art, full-sentence bullet walls, blue gradient corporate
templates, 3D word-art, drop shadows on everything, and dense tables without
hierarchy. Persian decks use an Iranian-modern visual language (girih geometry,
turquoise/saffron palette) rather than translated Western templates.
