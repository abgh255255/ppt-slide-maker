# Deck spec schema (`deck.json`)

A deck is one UTF-8 JSON file: `meta`, `brand`, `slides[]`. Every slide has a `layout`
and layout-specific fields. Unknown fields are ignored.

```bash
python scripts/build_deck.py deck.json -o out/deck.pptx [--theme KEY] [--language fa|en]
                                        [--no-motion] [--no-morph]
```

## Top level

```json
{
  "meta": {
    "title": "Deck title (document properties)",
    "author": "Author / brand (document properties)",
    "language": "fa",
    "direction": "rtl",
    "theme": "saffron-teal",
    "motion": true,
    "morph": true
  },
  "brand": {"name": "آرمان‌گستر", "footer": "محرمانه • گزارش ۱۴۰۵"},
  "slides": [ ... ]
}
```

| Field | Default | Notes |
|---|---|---|
| `meta.language` | `"fa"` | `fa` switches to Persian digits in generated numbers (page numbers, counters, step numbers); any other code is treated as Latin digits. |
| `meta.direction` | `rtl` if language is `fa`, else `ltr` | `rtl` mirrors grids, alignment, charts and table column order. |
| `meta.theme` | `"saffron-teal"` | One of the 16 keys in `assets/themes.json`; unknown keys fall back to the default. |
| `meta.header_style` | `"standard"` | Deck-wide header composition: `standard`, `split`, `overlay`, `centered`, `none` (per-slide `header_style` overrides). |
| `meta.motion` / `meta.morph` | `true` | Global switches for entrance animations / Morph transitions. |
| `brand.name` | none | Shown next to the `!!mark` square in the header of every slide. |
| `brand.footer` | none | Small footer text at the bottom-start of non-hero slides (e.g. confidentiality note). |

`meta` may be omitted: top-level `title`, `theme`, `language`, `direction`, `motion`,
`morph` are accepted as fallbacks.

## Fields common to every slide

| Field | Meaning |
|---|---|
| `layout` | Required. See layouts below. Unknown layout → build error naming the slide. |
| `section` | Section label in the top corner (reading-start side). **Persists** to following slides until another slide sets it. |
| `notes` | Speaker notes (plain text) for this slide. |
| `eyebrow` | Small coloured kicker above the title (layouts with a header). |
| `title` | String (use `\n` for an intentional line break) or a list of run dicts for mixed emphasis, e.g. `[{"text": "رشد "}, {"text": "۳۸٪", "color": "#E2A23A"}]`. |
| `lede` | Optional one-line deck under the title (header layouts). |
| `motion` | `false` disables entrance animations on this slide. |
| `morph` | `false` → this slide arrives with Fade instead of Morph. |
| `morph_ms` | Morph duration in ms (default `900`). |
| `bg_alt` | Use the alternate background token (`bg_alt`) for this slide. |
| `hero` | Force hero (dark palette) or non-hero styling; by default `cover`, `section`, `closing` are heroes. |
| `header_style` | Per-slide header override: `standard`, `split`, `overlay`, `centered`, `none`. |
| `tone` | Full-bleed surface for editorial layouts: `dark` (hero ink on hero bg), `primary` (on primary), `accent` (on secondary), `paper` (on hero ink). Text colours adapt; `accent`/muted fall back to ink when contrast < 3:1. |
| `highlight` / `solid` / `tone` on items | Default emphasis is a tinted surface + colour bar + accent chip (`"highlight": true`). `"solid": true` fills the item with the theme's primary (or `"tone": "accent"` → secondary) — use on one focal element per slide. |
| `image` / `art` / `seed` / `flip` | Visual specification, see [Visuals](#visuals). |
| `image_alt` | Alt text for the slide's picture (`alt` inside the `image` dict also works; team items accept `image_alt`). Give content photos a real description; generated art, backgrounds, icons are decorative automatically (`descr=""`). |

### Visuals

```json
"image": {"path": "img/team.jpg", "alt": "تیم محصول در جلسهٔ طراحی"}
"image": {"query": "team meeting office", "cache_key": "team", "art": "mesh", "seed": 11}
"image": "girih"                                         // art style name directly
"art": "rings", "seed": 4                                // procedural art only
"image_alt": "نمودار رشد درآمد"                           // alt for the slide visual
```

- `path` wins when the file exists. `query` tries a licensed photo; if that fails
  (offline, quota, no results) the `art` style (or the theme's default art) is generated
  instead. `seed` makes generated art deterministic.
- Art styles: `mesh`, `girih`, `rings`, `waves`, `blocks`, `grid` (gradient-rich) and
  `paper`, `poster`, `halftone`, `lines` (flat, no gradients — the defaults of the
  editorial themes). On `"flat": true` themes gradient styles are replaced by the
  theme's flat art unless `"art_style"` forces one.
- `"duotone": ["#1D1A17", "#D7A23F"]` inside an `image` dict re-tones a photo to a
  two-colour print look (also available as theme `duotone_photos`).
- Accessibility: content images (a user file or a sourced photo) should carry `alt` /
  `image_alt`; `validate_pptx.py` lists pictures that still only have a file name as
  their description. Procedural art without `alt` is saved as decorative.
- `flip` flips the visual horizontally; by default generated art is flipped on RTL decks
  so the light travels from the reading start.
- Photo orientation defaults to `"landscape"`; set `"orientation": "square"` or
  `"portrait"` where supported.
- `image` is accepted as a shorthand on layouts that have a visual slot (`cover`,
  `agenda`, `section`, `statement`, `split`, `closing`, `team` items).

---

## Layouts

Geometry: 16:9, 13.333 × 7.5 in. Margins 0.72 in, header block at top (eyebrow → title
→ lede), content area ends at y = 6.72 in; footer at 6.9; progress bar at 7.235.
The tables below list budgets that keep type at/above its designed size.

### `cover` (hero)

| Field | Notes |
|---|---|
| `eyebrow` | Rendered as a pill above the title. |
| `title` | Big display title (62 pt, auto 54/46 for longer text, auto-fitting). `\n` breaks lines. |
| `subtitle` | 1-2 lines under the title. |
| `meta` | Up to 3-4 items: `[{"label": "تاریخ", "value": "دی ۱۴۰۵"}]` or plain strings. Values 14 pt, labels 9.5 pt. |
| `title_size`, `title_width` | Optional overrides (default size 62/54/46 by length, width 8.7 in). |
| `image`/`art`/`seed`/`flip` | Full-bleed background; gradient scrims keep the text side dark. |

### `agenda`

| Field | Notes |
|---|---|
| `items` | `[{"title": "…", "desc": "…"}]`, max 6. |
| `no_image` | `true` → no side visual; list becomes 2 columns when there are more than 4 items. |
| `image`/`art`/`seed` | Side visual (rounded card). If nothing is given, theme art is generated. |
| `visual_caption` | Optional pill caption on the visual (defaults to eyebrow or brand name). |
| `visual_width` | Visual card width, default `4.25` in. |

Numbered items (`۰۱`, `۰۲`…), row separators, staggered Float Up.

### `section` (hero)

`number` (e.g. `"۰۱"` — huge ghost numeral on the end side; defaults to slide number),
`kicker` (small label above title), `title` (48 pt), `desc`, background visual fields.

### `statement`

Big pull-quote or belief statement.

| Field | Notes |
|---|---|
| `text` | String or runs list. Base size 42 pt auto-reduced by length (≤110 chars → 42, ≤190 → 34, else 27). |
| `size` | Override base size. |
| `eyebrow` | Small label in the opposite top corner from the quote mark. |
| `author`, `role` | Attribution pinned to the bottom with an accent bar. |
| `image`/`art` | Optional side visual (default width 4.15 in, override `visual_width`). |

### `cards`

2-4 cards in one row (more → grid of up to 4 columns).

| Field | Notes |
|---|---|
| `items[].icon` | Lucide icon in a tinted chip. Alternative: `tag`/`num` (big coloured label) or neither (accent rule). |
| `items[].title` | ≤ 40 chars. |
| `items[].text` | Alias `desc`; ≤ 110 chars. |
| `items[].highlight` | One `true` card gets the inverted primary background (recommended: middle card). |
| `items[].foot` | Small accent footnote at the card bottom (≤ 30 chars). |
| `columns`, `gap` | Optional overrides. |

### `features`

4 / 6 / 8 compact capability cells, 4 or 3 columns (auto). `items[{icon, title, text}]`:
title ≤ 28 chars, text ≤ 70 chars. Cells sit on a soft alternate surface, no shadows.
`columns` overrides the grid.

### `steps`

3-5 process cards in one row with circular number badges and connector chevrons
(direction follows reading order). `items[{title, text, icon, num}]` — title ≤ 28,
text ≤ 85 chars; `icon` is optional and sits opposite the number badge.

### `timeline`

4-5 milestones on a horizontal axis, cards alternating above/below the axis.
`items[{label, title, text}]`: `label` (e.g. `"خرداد"`, `"Q2 2027"`) in a pill, title
≤ 24, text ≤ 55 chars. Axis draws first, then cards cascade.

### `stats`

3-4 KPI cards. First card (or any item with `highlight: true`) is inverted.

| Field | Notes |
|---|---|
| `items[].value` | Short number, e.g. `"۷۳"`, `"۲٫۴"`, `"3.1"`, `"€14"`. |
| `items[].unit` | Optional suffix shown smaller in the accent colour (`"٪"`, `"٪"`, `"×"`, `"+"` attach without a space; words like `"هفته"`, `"B"` get a space). |
| `items[].label` | ≤ 24 chars, semibold. |
| `items[].note` | ≤ 40 chars, muted (optional). |
| `items[].icon` | Optional Lucide icon in a chip at the top (otherwise an accent rule). |
| `note` | Footnote line under the cards (source / “unaudited” etc.). |
| `value_size` | Override the 58/48 pt value size. |

Values use `run` sizing inside one paragraph, so the unit never wraps away from the number.

### `split`

Text column + large rounded media card; optional floating stat card over the media.
No header/title block on top — the title lives in the text column.

| Field | Notes |
|---|---|
| `title` | 38 pt display title (string or runs). |
| `body` | String or list of paragraphs (13.8 pt, muted). |
| `bullets` | List of strings or paragraph dicts with bullets (13.2 pt, accent bullet). |
| `stat` | `{"value": "۱۴", "unit": "میلیارد", "label": "…"}` floating card (zoom-in). |
| `media_side` | `"end"` (default: left in LTR, right in RTL) or `"start"`. |
| `media_width` | Default `5.3` in. |
| `image`/`art`/`seed` | If omitted, theme art is generated (borderline soft-glow look). |

Body ≤ 260 chars, ≤ 3 bullets of ≤ 60 chars.

### `compare`

Two panels with icon chips, tick lists and a `VS` badge between them; optional verdict bar.

| Field | Notes |
|---|---|
| `left`, `right` | `{"icon": "clock", "title": "…", "items": ["…", {"text": "…", "title": "…"}]}`. The **right** panel is the highlighted/recommended one. |
| `verdict` | One-line conclusion under both panels (≤ 120 chars). |
| `items` | ≤ 5 items × ≤ 48 chars. |

### `chart`

Native editable chart in a rounded panel, plus an optional dark insight column.

| Field | Notes |
|---|---|
| `chart.type` | `column` (default), `bar`, `line`, `pie`, `doughnut`, `area`, `stacked_column`, `stacked_bar`, `stacked100_column`, `stacked100_bar`, `scatter`. |
| `chart.categories` | Strings; keep ? 7. In RTL decks category charts are reversed so the first item reads from the right. Not used by `scatter`. |
| `chart.series` | `[{"name": "?", "values": [12, 18, ?]}]` ? Latin numbers; one series for column/pie/doughnut, up to 2?3 for line/bar/stacked. For `scatter` use `points: [[x, y], ?]` or `x: [...]` + `y: [...]`. |
| `chart.colors` | Optional hex list; defaults to theme primary/secondary/accent. With one column series and `vary_colors` (default `true`) each column takes the next colour. |
| `chart.highlight_point` | Zero-based **logical** category index (or list of indices) for `column`/`bar`: chosen bar(s) take `highlight_color` (default `secondary`), the rest are muted. Logical indices follow JSON order even when RTL reverses the chart. |
| `chart.highlight_series` | Zero-based series index (or list) to keep in full colour; all other series are muted. Works for column/bar/line/area/scatter and stacked charts. |
| `chart.callout` / `chart.callouts` | Native custom data label: `{"point": 3, "text": "+33%", "series": 0, "size": 10.5, "color": "#132029"}` (list allowed). `point` is the logical category index. Works for column/bar/line; not for scatter (OOXML `scatterChart` has no plot-level data labels). |
| `chart.show_labels` | Data labels (default on when ? 8 categories and not stacked; default off for scatter). |
| `chart.label_size`, `chart.label_color` | Data-label typography overrides. |
| `chart.gridlines` | `false` hides value-axis gridlines (default `true`). |
| `chart.y_min`, `chart.y_max`, `chart.x_min`, `chart.x_max` | Optional axis bounds (scatter uses both axes). |
| `chart.show_value_axis` | Force value axis on/off; by default it hides when data labels are on. |
| `chart.axis_number_format` | Number format for the value axis. |
| `chart.legend_position` | `bottom` (default), `top`, `right`, `left`, `corner`. |
| `chart.show_legend` | Legend visibility (default on for multi-series, pie, doughnut). |
| `chart.show_categories` | Pie/doughnut: also print category names on labels. |
| `chart.number_format` | e.g. `"#,##0"`, `"0.0"`, `"?#,##0K"` (data labels and scatter tick labels). |
| `chart.hole` | Doughnut hole size 10-90 (default 62). |
| `chart.line_width`, `chart.gap_width`, `chart.area_transparency`, `chart.marker_size` | Optional tuning. |
| `chart.line` | Scatter only: connect points with a line (default markers only). |
| `insight` | Bold sentence in the side column (≤ 120 chars). |
| `bullets` | ≤ 4 short bullets under the insight (≤ 50 chars each). |
| `side_width` | Default `3.85` in; the insight column is omitted if both `insight` and `bullets` are empty (chart takes full width). |

Avoid `dLblPos`-style tricks: the builder deliberately omits label positions for
doughnut charts because PowerPoint rejects files that contain them. Stacked charts use
100% overlap and center labels; scatter charts are natively supported for
`x_min`/`x_max`/`y_min`/`y_max` and marker styling but intentionally carry no data labels
because OOXML's `scatterChart` has no plot-level `dLbls`.

Charts remain native, editable PowerPoint chart objects. Shape-drawn charts are used
only where PowerPoint has no native equivalent (`waterfall` is built from editable
rounded rectangles + connectors; `kpi` sparklines are open freeform polylines; the
`roadmap` bars are editable shapes).

### `table`

Native editable table.

| Field | Notes |
|---|---|
| `columns` | Header cells (3-5). |
| `rows` | List of row arrays; 1-7 body rows; short strings. |
| `col_widths` | Optional widths in inches for the **logical** column order (RTL reversal is handled). |
| `highlight_row` | 0-based index over data rows (0 = first data row, e.g. totals or recommendation) → primary tint fill. |
| `header_height`, `header_size`, `body_size` | Defaults 0.56 in, 12.5, 12. |
| `note` | Footnote under the table (≤ 110 chars). |

RTL: columns are reversed so the first column reads on the right; first column is
semibold. Header uses the dark hero colour with hero ink.

### `team`

3-4 profile cards with circular avatar (initials generated from the name, honouring
common titles like دکتر / مهندس), name, role and note. `items[{name, role, note, photo}]`:
`photo` accepts the visual spec (path or `{"query": …}`); without it a tinted circle
with initials is drawn. `initials` overrides the generated ones.

### `closing` (hero)

Centred closing slide on the hero palette.

| Field | Notes |
|---|---|
| `eyebrow`, `title` (default «متشکریم» / "Thank you"), `subtitle` | Title 62 pt default, override `title_size`. |
| `contacts` | Up to 3-4 pills: `[{"icon": "mail", "value": "…"}, {"icon": "phone", "value": "…"}]`. Alias `meta`; plain strings allowed. |
| `image`/`art`/`seed`/`flip` | Background visual with scrims. |

---

## Pattern layouts (2026 additions)

These 12 layouts are registered alongside the original 15 and follow the same common
fields (`section`, `eyebrow`, `title`, `lede`, `notes`, `image_alt`, `motion`, `morph`).
They use the same header block, `CW`/`CONTENT_BOTTOM` geometry, theme tokens, group
animations, RTL mirroring and alt-text rules. Research provenance and the 100-model
catalog are in `references/slide-patterns.md`; complete working examples are
`examples/patterns-fa/deck.json` (RTL, Persian) and `examples/patterns-en/deck.json`
(LTR, English).

### `quote`

Portrait media card at reading start + large pull-quote at reading end, with the
attribution pinned to the bottom.

| Field | Notes |
|---|---|
| `quote` | Quote body (aliases: `text`, `title`). Auto-fits 31/27/23.5 pt by length. |
| `name`, `role`, `source` | Attribution lines under an accent rule (`author` and `title_role` are aliases for name/role). |
| `eyebrow` | Small kicker above the quote. |
| `image` / `art` / `seed` / `image_alt` | Portrait visual (photo or art); defaults to theme art. `media_width` default `4.25` in, `focus_y` default `0.42`. |
| `quote_size` | Optional override for the quote base size. |

### `bento`

4-column ? 2-row bento grid. First tile defaults to a 2?2 hero (unless `hero: false`
or fewer than 3 items); every other tile is 1?1 by default.

| Field | Notes |
|---|---|
| `items[].title` / `label` | Tile heading. |
| `items[].text` / `desc` | Short supporting copy (? 90 chars). |
| `items[].value`, `items[].unit` | Optional big metric + small unit. |
| `items[].icon`, `items[].tag` | Optional Lucide chip or small kicker (icon wins on tall tiles). |
| `items[].highlight` | Inverted primary tile (first tile is highlighted by default). |
| `items[].image` / `art` / `seed` / `alt` | Tile becomes an image tile with a dark bottom scrim and light text. |
| `items[].cols`, `items[].rows`, `items[].span` | Explicit spans (e.g. `{"cols": 2, "rows": 1}` or `"span": [2, 1]`). |
| `gap` | Tile gap, default `0.22` in. |

Maximum 8 tiles (grid capacity); overflow items are skipped with a clean layout.

### `matrix`

2?2 matrix with axis arrows/captions, optional side insight panel. Two item modes:

| Field | Notes |
|---|---|
| `x_axis`, `y_axis` | `{"label": "Effort", "low": "Low", "high": "High"}` or a plain string. Axis captions are mirrored in RTL. |
| `items` (or `quadrants`) | Four objects in reading order: top-start, top-end, bottom-start, bottom-end: `{"tag": "DO NOW", "title": "Quick wins", "text": "...", "highlight": true}`. |
| `items[].x`, `items[].y` | Numeric mode: if every item has `x`/`y` in `0..1`, render positioned chips instead of quadrant text (`x` grows from reading start, `y` grows upward; up to 8 chips). |
| `insight` | Optional side panel: `{"kicker", "value", "label", "text", "items": ["..."]}`. When omitted the matrix uses full width. |

### `funnel`

Centred tapering stage bars (width proportional to `value`, minimum 36%) with label
inside at reading start, value at reading end and auto conversion chips between stages.

| Field | Notes |
|---|---|
| `items[]` | 3?5 stages: `{"label", "value", "unit", "highlight"}`. First stage is highlighted by default. |
| `insight` | Optional side panel (`kicker`, `value`, `label`, `text`, `items`). |
| `show_conversion` | `true` forces conversion chips even when ratios are zero. |

### `pyramid`

Layered hierarchy: top layer narrowest, base widest; numbered level circles, label
centred, optional value at reading end. Each layer is a real rounded shape.

| Field | Notes |
|---|---|
| `items` (or `layers`) | 3?6 layers: `{"label", "value", "text", "highlight", "num"}`. Top item is highlighted by default. |
| `items[].text` | When present, a numbered description column appears at reading end. |
| `insight` | Replaces the description column with a side insight panel. Without either, the pyramid is centred at 64% width. |

### `roadmap`

Editable Gantt-style roadmap built from shapes (no chart object). Period labels sit
above a vertical grid; task labels live in the reading-start column; bars fill
start?end with optional progress overlay, milestone diamond and ?today? line. In RTL
the time axis starts on the right and periods mirror automatically.

| Field | Notes |
|---|---|
| `periods` (or `columns`) | Period labels, default `["Q1","Q2","Q3","Q4"]`. |
| `items` (or `tasks`) | 1?6 tasks: `{"label", "owner", "note", "start", "end", "progress", "milestone", "highlight"}`. |
| `start`, `end` | Period numbers (0-based, fractional allowed, end exclusive) or period labels (e.g. `"Q2"`). |
| `progress` | `0..1` or `0..100`; overlay drawn from reading start. Percent is shown in the task sub-line. |
| `milestone` | `true` puts a diamond at bar end; a number puts it at that time. |
| `today` | Optional time position for an accent ?today? vertical line. |
| `label_width`, `show_legend`, `legend_labels` | Task column width (default `3.05`), legend toggle, and 3 legend labels (defaults localized). |

### `waterfall`

Shape-drawn waterfall/bridge chart (editable bars + connectors, no embedded image).

| Field | Notes |
|---|---|
| `items[]` | `{"label", "value", "total": true, "label_value"}`. Deltas float from the running total; `total` bars start at zero. Negative values supported. |
| `categories`, `values` | Alternative to `items` (array shorthand). |
| `y_min`, `y_max` | Optional value-axis bounds. |
| `show_legend`, `legend_labels` | Increase/decrease/total legend (default on, labels localized). |
| `label_value` | Optional custom text above/in a bar instead of the formatted value. |

### `cycle`

Four-step loop around a centre stat; any other item count falls back to a clean card
grid with the centre stat as a bottom strip. The ring, direction badges, disc and cards
are all editable shapes/icons; animation staggers the centre disc and each card.

| Field | Notes |
|---|---|
| `center` | `{"kicker", "value", "label"}` in the central disc (also used in fallback strip). |
| `items[]` | 4 items in reading order: top, reading-end side, bottom, reading-start side (`{"icon", "title", "text", "highlight"}`). Other counts 2?8 render as grid cards. |
| `items[].highlight` | Inverted card. In the 4-item ring, highlights work on any card. |

### `gallery`

Mosaic photo/art grid with rounded image tiles, optional tag pill and title/caption
overlaid on a bottom gradient scrim. Grid templates depend on item count: 1 full, 2
halves, 3 columns, 4 ? 2?2, 5 ? hero 2?2 + four tiles, 6 ? 3?2, 7 ? first tile spans
2 columns in a 4?2 grid, 8 ? 4?2, more ? 4 columns ? ceil(n/4). Every item supports
`image`/`art`/`seed`/`alt`, plus `cols`/`rows`/`span` overrides.

| Field | Notes |
|---|---|
| `items` (or `photos`) | `{"title", "caption", "tag", "image" or "art", "seed", "alt", "cols", "rows"}`. |
| `gap` | Tile gap, default `0.2` in. |

### `beforeafter`

Two large image panels (Before at reading start, After at reading end) with label
pills, bottom scrim titles/captions, a central circular arrow badge and an optional
verdict bar. Default labels are localized (`???`/`???`, `Before`/`After`).

| Field | Notes |
|---|---|
| `before`, `after` | `{"label", "title", "caption", "image" or "art", "seed", "alt"}` (aliases `left`/`right`). |
| `verdict` | String or `{"text", "icon"}` rendered in a bottom bar; omit for taller panels. |
| `image_alt` | Alt text per panel (`alt` inside the panel also works). |

### `kpi`

Dashboard metric tiles with delta chip, editable sparkline, goal progress bar and
note. Up to 4 items render as one row; 5?8 items form a 4?2 grid (compact mode).

| Field | Notes |
|---|---|
| `items[].label` / `title` | Small tile label. |
| `items[].value`, `items[].unit` | Main metric + smaller accent unit. |
| `items[].delta`, `items[].delta_dir` | Optional change chip; `delta_dir`: `up` (default), `down`, `flat` (alias `trend`). Negative prefixes also infer down. |
| `items[].sparkline` | 2+ numeric values ? editable open-freeform line + end dot (reversed for RTL reading order). |
| `items[].progress`, `items[].progress_label` | Goal bar (`0..1` or `0..100`) and optional tiny caption. |
| `items[].note` / `text` | Small muted explanation under the sparkline. |
| `items[].icon`, `items[].highlight` | Optional icon chip and inverted tile (first tile highlighted by default). |
| `note` | Optional footnote under the whole tile grid. |

### `cta`

Content-style closing / next-steps slide (not a hero). Header block, 1?4 numbered action
cards (or a grid for 5+), each with optional icon, owner/due footer, and a full-width
primary action bar with a secondary button pill + note/contact line.

| Field | Notes |
|---|---|
| `items` (or `steps`) | `{"title", "text", "owner", "due", "icon", "highlight"}`. |
| `action` / `cta` | `{"label", "note"}` (plain string = label only). `note` holds contact, deadline or decision ask. |
| `eyebrow`, `title`, `lede` | Standard header fields. |

### Editorial layouts (9)

Full-bleed, magazine-style compositions. `tone` picks the slide surface (`dark`,
`primary`, `accent` = secondary, `paper` = hero ink); ink/muted/accent adapt and a
low-contrast accent falls back to ink. `header_style` is honoured on layouts that draw
a header.

#### `manifesto` (full-bleed typographic statement)

```json
{"layout": "manifesto", "tone": "dark", "eyebrow": "ایدهٔ محوری", "number": "۰۳",
 "text": "line one\nline two\nline three", "author": "نام", "role": "منبع یا توضیح"}
```

- `text` (or `quote`): 2-4 short lines; the `\n` breaks are preserved. `size` optional.
- `number`: large watermark index; `author`, `role` bottom caption; `eyebrow` top chip;
  `section`/chrome still drawn.

#### `magazine_split`

Asymmetric text column + large media panel (`media_side`: `"start"`/`"end"`,
`media_width` default ~5.6 in). Fields: `eyebrow`, `title`, `lede`, `bullets[]` or
`items[{title,text}]`, `image`/`art`/`seed`, `visual_caption`/`caption`, `stat{value,label}`,
`focus_y`.

#### `section_fullbleed`

Chapter divider over full-bleed art/photo: `number`, `eyebrow`/`kicker`, `title`,
`subtitle`/`desc`/`lede`, `image`/`art`, `seed`, `image_alt`, optional `tone`.

#### `metric_wall`

3-6 big numerals: `items` (or `metrics`) `[{value, unit, label, note, highlight}]`,
`columns` (default 3), `solid_highlight`. No charts — real authored numbers only.

#### `process_strip`

3-5 horizontal phases on a continuous rule: `items` `[{icon, title, text, highlight,
solid}]`, `solid_highlight`. Highlighted step gets a fitted tinted card (solid optional).

#### `annotated_image`

Large visual + numbered annotations: `media_width`, `image`/`art`, `seed`,
`visual_caption`, `eyebrow`, `title`, `lede`, `items[{title, text, highlight}]` (3-4).

#### `bento_mixed`

Unequal editorial tiles tiling the grid with no holes. Default spans: 2 → 2×1; 3 → 3×1;
4 → 3×2 `[2,1],[1,2],[1,1],[1,1]`; 5 → 4×2 `[2,2]` + 4×`[1,1]`; 6 → 4×2 `[2,1],[1,2]` +
4×`[1,1]`. Fields: `items[{icon, title, text, highlight, solid, tone, image/art, seed,
span:[cols,rows], alt}]`, `columns`, `rows`, `gap`. A big highlighted tile is solid by
default (one focal block); content is vertically centred in tall tiles.

#### `checklist_cta`

Full-bleed action slide: `eyebrow`, `title`, `lede`, `items` `[{title, text,
highlight}]`, `action{label, note}`, `tone`, `icon` (watermark). The commitment bar sits
at the bottom; rows size from their real text.

#### `quote_portrait`

Full-bleed portrait/art with a large overlaid quote: `quote` (or `text`), `name`
(or `author`), `role` (or `source`), `image`/`art`, `seed`, `quote_size`, `focus_y`.

### `custom` — 12-column JSON grid

```json
{"layout": "custom", "tone": "dark",
 "eyebrow": "بخش دوم", "title": "سه پرسش کلیدی",
 "grid": {"cols": 12, "rows": 6, "gap": 0.2},
 "blocks": [
   {"type": "text",  "col": [1, 7], "row": [1, 3], "text": "…", "size": 34, "weight": "extrabold", "face": "display"},
   {"type": "card",  "col": [8, 12], "row": [1, 2], "title": "…", "text": "…", "highlight": true, "icon": "target"},
   {"type": "image", "col": [8, 12], "row": [3, 6], "art": "poster", "seed": 4, "radius": 0.08},
   {"type": "stat",  "col": [1, 4], "row": [4, 6], "value": "۸۵٪", "label": "…"},
   {"type": "shape", "col": [5, 7], "row": [4, 4], "shape": "round", "fill": "primary", "alpha": 14}
 ]}
```

- Grid: `cols` 1-24 (default 12), `rows` (default 6), `gap` default 0.2 in; can also be
  `columns`/`rows`/`gap` at slide level or `grid{cols,rows,gap}`.
- **Columns are in reading order** — col 1 starts at the reading edge (right on RTL
  decks), so the same spec works for both directions. `row` is top-down. Spans are
  inclusive: `"col": [1, 6]`, `"row": [2, 4]`; a single number `[3]` or `3` = one cell;
  missing span = full width / all rows (header is drawn above the grid by `d.header`,
  so set `header: false` / `header_style: "none"` to use the full height).
- Slide-level: `eyebrow`, `title`, `lede`, `hero`/`tone: "dark"` (dark grid defaults),
  `bg`/`bg_image` optional; `fullbleed: true` + `inset` for edge-to-edge grids.
- Every block: `type`, `col`, `row`, optional `effect` (default `float`/`fade`,
  `false`/`"none"` off), `delay` ms, `dur` ms, `name`.
- Block types and main options:

| `type` | Options |
|---|---|
| `text` | `text` or `paras[]` (paragraph dicts), `size` (20), `weight`, `face`, `color` (token or hex), `align`, `valign` (`top|middle|bottom`), `line`, `fit`, `min_scale` |
| `eyebrow` | `text`, `size` (12.5), `color`, `chip` (bg colour → pill) |
| `list` | `items[]` (strings or `{text, marker, size, weight, color}`), `size` (16), `weight`, `marker` (default `•`), `line`, `space_after` |
| `stat` | `value`, `unit`, `label`, `note`, `size` (54/38), `highlight`, `solid`, `tone`, `fill`, `pad` |
| `card` | `title`, `text`, `icon`, `num` (badge), `highlight`, `solid`, `tone`, `fill`, `title_size`, `text_size`, `icon_size`, `radius`, `bar` |
| `quote` | `text`, `author`/`name`, `role`/`source`, `size`, `face`, `accent`, `color` |
| `image` | `art`/`seed`, `path`, `query`, `image`, `alt`, `caption`, `stat{value}`, `focus_x`, `focus_y`, `geom` (`rect|circle`), `flip`, `flip_rtl`, `radius` |
| `shape` | `shape` (`rect|round|pill|circle|line`), `fill`, `alpha`, `line`, `line_w`, `thickness`, `radius`, `dash`, `text`, `text_color`, `text_size`, `weight`, `align`, `valign`, `pad` |
| `icon` | `icon` (Lucide name), `size`, `color`, `align` (`start` else centred) |
| `bar` | `pct` (0-100), `label`, `show_value`, `value_text`, `percent`, `thickness`, `fill`, `track` |
| `number` | `value`/`num`, `size`, `color`, `face` |
| `rule` | `fill`/`color`, `thickness`, `alpha` |
| `arrow` | connector arrow between two grid cells: `from`/`to` (`[col,row]` or `{"col":[c1,c2],"row":[r1,r2]}` span; without them a horizontal reading-direction arrow across the block's own span), `arrow` (`end` default, `both`, `none`), `line_w` (1.75), `color`/`fill` token (default accent) |

Colours accept theme tokens (`primary`, `secondary`, `accent`, `surface`, `ink`,
`muted`, `line`, `highlight_bg`, `hero_bg`, `hero_ink`…) or `#hex`.

### Builder helpers used by these layouts

If you are writing a custom layout in `scripts/layouts.py` or `patterns.py`:

- `d.add_chart(shapes, x, y, w, h, cspec, name="Chart")` accepts the full chart spec
  above (including `stacked_*`, `scatter`, `highlight_point`, `highlight_series`,
  `callout(s)`, `gridlines`, axis bounds and legend placement) and reverses categories
  automatically in RTL decks. It returns the chart shape and its series objects.
- `d.add_sparkline(shapes, x, y, w, h, values, color, *, line_w=2.4, end_dot=True,
  name="Sparkline")` draws an editable open-freeform polyline plus end dot (values are
  reversed in RTL decks) and returns the created shapes.
- `d.blend_hex(a, b, t=0.5)` mixes two hex colours; `blend_hex` is used for muted
  non-highlighted chart items and quiet surfaces.
- Shape-drawn charts never use an embedded image: bars are rounded rectangles, progress
  overlays are clipped shapes, sparklines are freeform paths, and labels are real text
  boxes inside groups, so PowerPoint Selection Pane / Morph / `edit_deck.py` still work.

---

## Paragraph dicts (advanced text)

Wherever a field accepts “paragraph dicts” (`body`, `bullets`, `text` runs), the shape is:

```json
{"text": "متن", "size": 13.2, "weight": "medium", "color": "#0F2E3A", "alpha": 92,
 "line": 1.5, "align": "start", "space_before": 0, "space_after": 6,
 "bullet": true, "bullet_color": "#E2A23A", "script": "fa"}
```

- `runs`: `[{"text": "…", "weight": "bold", "color": "…"}]` instead of `text` for mixed
  styling inside one paragraph.
- Weights: `regular`, `medium`, `semibold`, `bold`, `extrabold`, `black`
  (aliases: `normal`, `semi`, `heavy`, `light`).
- `align`: `start` (reading-start, default), `center`, `end`.
- `script`: `fa` (Vazirmatn) or `latin` (Poppins) — auto-detected per run; override only
  for special cases (e.g. Latin digits that should keep Poppins).
- Alignment is automatic: RTL deck + Persian paragraph → right aligned; Latin-only
  paragraph → left aligned even inside an RTL deck.

## Build report (`deck.report.json`)

Written next to the pptx: `pptx`, `title`, `language`, `direction`, `theme`,
`theme_name`, `morph_transitions`, `animated_slides`, `credits[]`, and `slides[]` with
`index`, `layout`, `hero`, `title`, `has_transition`, `is_morph`, `has_timing`,
`entrance_effects` (number of animated steps).
