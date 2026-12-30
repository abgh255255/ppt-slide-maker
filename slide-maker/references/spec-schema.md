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
| `meta.theme` | `"saffron-teal"` | One of the 8 keys in `assets/themes.json`; unknown keys fall back to the default. |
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
| `chart.type` | `column` (default), `bar`, `line`, `pie`, `doughnut`, `area`. |
| `chart.categories` | Strings; keep ≤ 7. In RTL decks category charts are reversed so the first item reads from the right. |
| `chart.series` | `[{"name": "…", "values": [12, 18, …]}]` — Latin numbers; one series for column/pie/doughnut, up to 2-3 for line/bar. |
| `chart.colors` | Optional hex list; defaults to theme primary/secondary/accent. With one column series and `vary_colors` (default `true`) each column takes the next colour (use it to highlight the last column). |
| `chart.show_labels` | Data labels (default on when ≤ 8 categories). |
| `chart.show_legend` | Legend at the bottom (default on for multi-series, pie, doughnut). |
| `chart.show_categories` | Pie/doughnut: also print category names on labels. |
| `chart.number_format` | e.g. `"#,##0"`, `"0.0"`, `"€#,##0K"`. |
| `chart.hole` | Doughnut hole size 10-90 (default 62). |
| `chart.line_width`, `chart.gap_width` | Optional tuning. |
| `insight` | Bold sentence in the side column (≤ 120 chars). |
| `bullets` | ≤ 4 short bullets under the insight (≤ 50 chars each). |
| `side_width` | Default `3.85` in; the insight column is omitted if both `insight` and `bullets` are empty (chart takes full width). |

Avoid `dLblPos`-style tricks: the builder deliberately omits label positions for
doughnut charts because PowerPoint rejects files that contain them.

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
