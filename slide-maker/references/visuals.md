# Visuals: images, procedural art, icons

Every slide that has a visual slot decides its own visual. The rule of thumb:

1. **The user's own image** if one exists (logo, product shot, team photo, diagram, screenshot).
2. **A sourced photo** only when a literal photo makes the point better than an abstract
   visual (a place, a product, a team, a texture).
3. **Procedural art** for everything conceptual (growth, system, future, security,
   sections, backgrounds, quotes). It always works offline, is deterministic and has no
   licence strings attached.
4. **No visual at all** when the slide is already full (dense tables, 8-feature grids,
   charts with an insight column). `"no_image": true` on `agenda`.

Never mix a stock photo and generated art on the same slide. Never use clip-art or
emoji as icons — use the bundled Lucide set.

## How the spec expresses it

```json
"image": {"path": "assets/team.jpg"}
"image": "photo.jpg"
"image": {"query": "modern office finance technology", "cache_key": "pitch-office", "art": "grid", "seed": 22}
"art": "girih", "seed": 3
"image": "rings"
```

Resolution order in `Deck.resolve_visual()`:

| Order | Condition | Result |
|---|---|---|
| 1 | `path` exists (relative to the spec file) | user's image, no network, no credit |
| 2 | `query` set and a provider returns a valid photo | cached photo + credit line recorded |
| 3 | anything else / provider failure / offline / quota | procedural art (`art` key, else the theme's default `art`) with `seed` |

A plain string is treated as a path if it exists, otherwise as a search `query`.
For `cover`, `section`, `closing` the visual is full-bleed behind the hero scrims; for
`split`, `agenda`, `statement`, `team` it goes into a rounded media card and is
cover-cropped with Pillow to the exact slot aspect ratio (so faces/details are never
stretched). Pattern layouts use the same resolver per tile: `quote` takes one portrait
(`media_width`, `focus_y`), `beforeafter` resolves `before`/`after` separately,
`bento` resolves `items[].image`/`art` per tile, and `gallery` resolves each
`items[].image`/`art`/`seed` into its mosaic slot — every tile is cover-cropped to its
own aspect ratio and gets a bottom gradient scrim for overlaid captions.

Extra keys: `orientation` (`landscape` default, `square`, `portrait`), `min_width`
(default 900), `flip` (mirror), `colors` (ramp override for generated art, list of hex),
`alt` (accessibility description, also accepted as slide-level `image_alt` or team-item
`image_alt`), `art_credit` (string to echo in the report).

### Alt text (accessibility)

- Content visuals — a user `path` image or a sourced photo — should be described. Set
  `"image": {"path": "…", "alt": "…"}` or `"image_alt": "…"` on the slide; inside
  pattern layouts use `alt` on each tile (`gallery.items[].alt`,
  `bento.items[].alt`, `before`/`after.alt`, `quote.image_alt`). Without one, the
  picture keeps python-pptx's default (the file name), and `validate_pptx.py` lists it
  under `accessibility` notes and counts it in `pictures without alt text`.
- Generated procedural art without an explicit `alt` is marked decorative (`descr=""`),
  as are full-bleed backgrounds, scrims and icons — screen readers skip them.
- `edit_deck.py set-alt --slide N --shape K --alt "…"` fixes an existing file; pass an
  empty string to mark a picture decorative.

## Photo search providers (`scripts/images.py`)

Tried in this order, first valid result wins:

| Provider | Auth | Notes |
|---|---|---|
| **Unsplash** | `UNSPLASH_ACCESS_KEY` env var (optional) | Best quality; skipped when the variable is unset. |
| **Openverse** | none | Aggregates CC-licensed media. Anonymous quota: **10 searches/day**; the script stops at 9 and records the day in `assets/_cache/.openverse_day.json`. Only `cc0`, `pdm`, `by`, `by-sa` (commercial + modification allowed) are accepted, ranked CC0/PDM first. |
| **Wikimedia Commons** | none | Rate-limited politely; licence taken from image metadata. |

- Results are downloaded to `assets/_cache/photos/<cache_key>.jpg` with a sidecar JSON.
  **Cached photos skip the network and the quota**, so re-builds never re-search.
  Use a stable, descriptive `cache_key` (e.g. `"pitch-office"`).
- Validation: file decodes with Pillow, minimum 700×500 (600 px shorter side),
  aspect ratio compatible with the requested orientation; otherwise the next result is
  tried. Download timeout 35 s.
- If every provider fails (offline, 429, no results) `fetch_photo` returns `None` and
  the builder silently uses procedural art. **Builds never fail because of images.**

### Credits and licensing

`Photo.credit_line()` produces:
`«Title» — Creator — LICENSE VERSION — source_url` (e.g. `«Open office» — Jane Doe — CC0 — https://…`).

Credits are collected in `deck.report.json → credits[]` and appended to the **last
slide's speaker notes** under "Image credits:". CC0/PDM need no attribution; CC-BY /
CC-BY-SA legally do — keep the notes (or add a small credits line on the closing slide)
when you publish. Images supplied by the user (`path`) carry no credit and no licence
check — that is the user's responsibility.

Attribution is stored next to each cached photo; to see what is already on disk read
`assets/_cache/photos/*.json`. To deliberately re-search, delete the cache entry.

## Procedural art (`scripts/art.py`)

Six deterministic styles, drawn with Pillow + NumPy at 1600 px wide (or up to 1400 px
tall for portrait slots), seeded by `seed`, coloured by the theme's `art_colors` ramp
(or a custom `colors` list):

| Style | Look | Use for |
|---|---|---|
| `mesh` | soft multi-colour gradient blobs / glow | calm backgrounds, closing, luxury, abstract mood |
| `girih` | Persian girih star-and-polygon geometry with fine lines and glows | Iranian-modern identity, business, heritage |
| `rings` | concentric/eccentric rings with light edges | focus, radar, growth, premium dark decks |
| `waves` | layered flowing bands | calm, education, research, motion |
| `blocks` | architectural rectangles / offsets | structure, strategy, corporate |
| `grid` | perspective dot/line grid with glow | tech, AI, data, future |

CLI-free usage inside a spec: `"art": "girih", "seed": 4` on any visual-capable layout,
or `"image": {"art": "rings", "seed": 7, "colors": ["#0B1224", "#E3B25A", "#7C6CF5"]}`.
Generated files live in `assets/_cache/art/` and are reused when the same
(style, colours, size, seed) is requested again.

In RTL decks generated art is mirrored by default (`flip`) so the light source sits at
the reading-start side; photos are never flipped. Override with `"flip": true|false`.

## Icons (`scripts/icons.py`)

- 156 Lucide outline icons as SVG in `assets/icons/` (ISC licence, see
  `assets/fonts/LICENSE-Lucide.txt`). Newer Lucide names differ from older ones — the
  set here includes `target`-style basics plus `chart-column`, `chart-line`,
  `chart-pie`, `circle-check`, `circle-x`, `circle-dollar-sign`, `file-spreadsheet`,
  `git-compare-arrows`, `plug`, `badge-dollar-sign`, `hand-coins`, `landmark`, `goal`,
  `table`, `square-check-big`, `messages-square`, `clipboard-check`, `scan-face`, …
- `icons.get_icon(name, color_hex, size)` rasterises the SVG with `resvg-py` into a
  transparent PNG in the requested colour at 256 px (cached in `assets/_cache/icons/`).
  If `resvg-py` is missing, it falls back to other installed rasterisers; if the name
  is unknown it uses `sparkles` (the `FALLBACKS` list).
- Check a name before using it:
  `python -c "import sys; sys.path.insert(0,'scripts'); import icons; print(icons.list_icons())"`.
- Icons are always tinted by the layout with a theme token (`primary`, `secondary`,
  `primary_ink` on inverse cards). Do not pass colours in the spec — only names.
- To add an icon: drop `<name>.svg` from lucide.dev (stroke-based, `currentColor`
  strokes) into `assets/icons/` and use `"icon": "<name>"`.

## Choosing visuals per slide type

| Slide | Visual | Why |
|---|---|---|
| `cover`, `section`, `closing` | full-bleed art (theme default) or one strong photo | sets the mood behind a dark scrim; text stays readable |
| `agenda` | art card on the side, or `no_image` for 5-6 items | visual anchor without competing with the list |
| `split` | a photo if the topic is concrete (office, lab, product, city); art if it is abstract (transformation, growth) | media card carries the emotional half |
| `statement` | usually none (typography is the visual); optional quiet art | the quote is the hero |
| `quote` | one portrait media card (supplied portrait, concrete photo, or theme art) | the face or portrait card anchors the human voice; omit or use art for a brand quote |
| `gallery` | 1–8 image/art tiles with the same visual family | the mosaic is the content; captions need a darkened bottom edge (handled automatically) |
| `beforeafter` | two visuals that visibly contrast old vs new | before/after only lands if the two panels look meaningfully different; use distinct `seed`s or `art` styles if using generated art |
| `bento` | icons/values by default; optionally 1–2 photo tiles | one photo hero tile can carry a feature story, but keep it to ≤ 2 tiles so numbers stay legible |
| `kpi`, `matrix`, `funnel`, `pyramid`, `roadmap`, `waterfall`, `cycle`, `cta` | icons only (plus editable sparklines in `kpi`) | already dense with structure and labels; pictures would compete with data |
| `cards`, `features`, `steps`, `timeline`, `stats`, `compare`, `team`, `chart`, `table` | icons only | already dense; pictures would add noise |
| `team` items | `photo` per person if the user supplied headshots; otherwise initials | initials look intentional; mismatched stock faces look fake |

## Offline / no-network behaviour

| Situation | What happens |
|---|---|
| No internet, `art` or fallback needed | procedural art + bundled icons + bundled fonts: full build works |
| `resvg-py` not installed | icons use another rasteriser if available, else `sparkles` fallback |
| Openverse quota exhausted | Wikimedia is tried next; then art |
| `UNSPLASH_ACCESS_KEY` unset | Unsplash skipped silently |

The only step that truly needs extra software is the QA render (`render_qa.py`: desktop
PowerPoint on Windows) — the `.pptx` itself builds anywhere Python runs.
