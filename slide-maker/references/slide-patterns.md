# 100 modern slide patterns — research catalog

This catalog records the 100 slide models surveyed while expanding slide-maker's
layout and chart vocabulary. Each entry names the composition, how text is placed,
the on-slide elements (including charts and images), the source(s) inspected, and the
closest slide-maker layout or feature. The first 15 layouts already existed; the 12
layouts and chart extensions added in the 2026 pattern pack are marked **new**.

## Category index

| # | Category | Models | Primary slide-maker mapping |
|---|---|---|---|
| 1 | Covers & hero openers | 1–10 | `cover`, `section` |
| 2 | Agendas, contents & dividers | 11–18 | `agenda`, `section` |
| 3 | Quotes & testimonials | 19–26 | `quote` (new), `statement`, `split` |
| 4 | Statistics & KPI dashboards | 27–38 | `stats`, `kpi` (new), `chart` |
| 5 | Data stories & chart slides | 39–50 | `chart` + chart extensions, `waterfall` (new) |
| 6 | Process, roadmap, cycle & hierarchy | 51–68 | `steps`, `timeline`, `roadmap`, `cycle`, `funnel`, `pyramid` (new) |
| 7 | Comparison, matrix & tables | 69–80 | `compare`, `beforeafter` (new), `matrix` (new), `table` |
| 8 | Bento, gallery & image-led slides | 81–92 | `bento`, `gallery` (new), `split`, `features` |
| 9 | Team, people & organization | 93–96 | `team`, `cards` |
| 10 | Closing, CTA & next steps | 97–100 | `closing`, `cta` (new) |

## How to read the mapping column

- Layout names in backticks refer to `scripts/layouts.py` / `scripts/patterns.py`.
- **new** = added in this pattern pack; see `references/spec-schema.md` for fields.
- "chart ext." means native chart options in `Deck.add_chart` (`stacked_*`, `scatter`,
  `highlight_point`/`highlight_series`, `callout`, `gridlines`, axis bounds).
- "shape chart" means editable shapes only (no embedded image): `waterfall` and
  `roadmap` draw bars/progress directly from shapes and text.

## 1. Covers & hero openers (1–10)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 1 | Full-bleed photo hero | Title in the darkest third, eyebrow pill above, subtitle below; one-line meta at the edge | Full-bleed photo/art, directional scrim, logo square, page chrome | [Vasa Inspiration](https://inspiration.vasa.works/) | `cover` |
| 2 | Split text + portrait cover | Reading-start half is type; reading-end half is a tall rounded image card | Portrait photo or portrait art, short meta row | [SlidesMania / Expertslides](https://www.expertslides.com/) | `cover` with a side image; `quote` for portrait-led | 
| 3 | Editorial oversized title | Huge two-line title flush to the margin, small kicker, generous negative space | Typographic hierarchy, thin accent rule, optional monochrome art | [No-Lang](https://no-lang.com/) | `statement`, `cover` |
| 4 | Centered minimal launch | Symmetric centered title, subtitle and eyebrow; brand mark at bottom | Dark flat or subtle gradient field, tiny accent bar | [UiCookies](https://uicookies.com/) | `closing` / `cover` (hero palette) |
| 5 | Color block + ghost numeral | Solid primary panel on one side, oversized chapter numeral in the other | Flat color block, ghost digit, small label | [BetterPPT](https://betterppt.com/) | `section` |
| 6 | Gradient mesh cover | Big title on reading-start, mesh light on the opposite side | Theme art (`mesh`, `rings`, `waves`), pill eyebrow, meta cells | [Design Sli-de](https://design-sli.de/) | `cover` (`art`, `eyebrow`, `meta`) |
| 7 | Cinematic widescreen | Title low-start, kicker top, credits-style meta strip along the bottom | Full-bleed image, bottom/top scrims, small caps labels | [Envato Elements](https://elements.envato.com/) | `cover` + `meta` |
| 8 | Magazine masthead | Brand masthead at the top, issue/date line, headline below; issue number at the corner | Serif-like display weight, rule lines, cover photo | [PPTX Gallery](https://pptx.gallery/) | `cover` + `brand`, or `quote` |
| 9 | Geometric pattern hero | Title over a repeating cultural/geometric pattern with a quiet scrim | Theme art (`girih`, `grid`, `blocks`), accent pill | [Wall of Decks](https://wallofdecks.com/) | `cover` (`art: "girih"`) |
| 10 | Teaser-stat cover | One giant proof number under the title, source line beneath | Single hero metric, accent underline, small legal line | [DataStoryCoach](https://datastorycoach.ai/) | `cover` with a short `subtitle` + `meta`; `kpi` for a full metric page |

## 2. Agendas, contents & dividers (11–18)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 11 | Numbered agenda + side image | 5–6 numbered rows with titles and one-line descriptions; image card at the reading end | Progress-like row numbers, separators, rounded visual | [SlidesBazaar](https://www.slidebazaar.com/) | `agenda` |
| 12 | Two-column chapter grid | 6–8 short items arranged in two columns with numbers; no image | Grid of titles, thin rules, optional icon per item | [SlideModel / SlideBazaar](https://www.slidebazaar.com/) | `agenda` (`no_image: true`), `features` |
| 13 | Progress agenda | Stages along a horizontal bar/stepper with the current section highlighted | Stepper, filled segment, compact labels | [SlideShift](https://slidshift.com/) | `steps`; active item via `highlight` |
| 14 | Timeline agenda | Chapters on a horizontal axis with time or phase labels | Axis line, milestone dots, alternating labels | [MadeGoodDesigns](https://madegooddesigns.com/) | `timeline` |
| 15 | Magazine contents page | Big "Contents" label, dense numbered list, small cover thumbnail | Typographic columns, thumbnail image | [Helion360](https://helion360.com/) | `agenda` (text-dense) |
| 16 | Big-numeral section divider | Full-bleed dark panel with an oversized chapter number and one-line title | Ghost numeral, kicker, short description | [PowerPoint15](https://powerpoint15.com/) | `section` |
| 17 | Quote-led section opener | A single sentence framing the section, attribution or section label below | Dark hero field, large quotation mark, accent rule | [BetterPPT](https://betterppt.com/) | `section` or `statement` |
| 18 | Full-bleed image break | Kicker + section title over a scrim on a full-bleed photo; no body copy | Photo/art background, scrim, section progress chrome | [GetDeck](https://getdeck.co/) | `section` with `image`/`art` |

## 3. Quotes & testimonials (19–26)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 19 | Portrait pull-quote | Tall portrait card at reading start; big quote at reading end with attribution pinned bottom | Rounded portrait photo/art, quote-mark tile, accent rule | [UiCookies](https://uicookies.com/) | `quote` (**new**) |
| 20 | Full-bleed quote overlay | One large quote centered low over a darkened photo, author small underneath | Full-bleed photo, gradient scrim, logo mark | [Vasa Inspiration](https://inspiration.vasa.works/) | `statement` with background; `quote` for portrait-led layout |
| 21 | Editorial quotation mark | Giant opening quote glyph, 3–5 line quote, name/role aligned to the gutter | Oversized glyph as graphic, thin rule, small caps source | [Garr Reynolds](https://www.garrreynolds.com/) | `statement` |
| 22 | Testimonial with proof metric | Short quote on one side; a verified metric chip below or beside it | Quote, metric value, company/logo line | [Fonda](https://fonda.co/) | `quote` + `split`; `kpi` for multi-metric proof |
| 23 | Wall of three quotes | Three equal quote cards, each with initials/avatar, name and role | Card grid, avatar circles, rating or star row | [SlideBazaar](https://www.slidebazaar.com/) | `cards` with quote copy; `team` for photos |
| 24 | Before/after customer story | Old state → new state as two short quote blocks with a result metric in between | Two text panels, arrow badge, result callout | [Wall of Decks](https://wallofdecks.com/) | `beforeafter` (**new**) or `compare` |
| 25 | Podcast/video quote card | Quote beside a media thumbnail or play badge; source line under the quote | Rounded media still, play/icon chip, caption | [Playyy](https://playyy.ai/) | `quote` (replace portrait with a still) or `split` |
| 26 | Quote + stat combo | Quote in the top 60%, three compact proof points along the bottom | Quote block, stat strip, separators | [DataStoryCoach](https://datastorycoach.ai/) | `quote` + `stats`; split into two slides if dense |

## 4. Statistics & KPI dashboards (27–38)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 27 | Three-up big-number cards | Three equal cards: short label on top, giant number and unit below, note under | Inverted hero card, thin accent rule or icon chip | [DataFume](https://datafume.com/) | `stats` |
| 28 | Four-up KPI strip | Four compact tiles in a single row; label above value, delta chip at the edge | Equal tiles, delta badges, thin dividers | [ArcDeck](https://arcdeck.ai/) | `kpi` (**new**) |
| 29 | Hero metric with sparkline | One large number at reading-start; tiny trend line beneath or beside it | Editable freeform sparkline, end dot, delta text | [Big Excel Energy](https://bigexcelenergy.com/) | `kpi` (`sparkline`) |
| 30 | Dashboard KPI tiles | 2×2 or 4×1 tiles: label, value, delta chip, micro-chart and progress bar | Sparkline, delta arrow, goal progress track | [Dima Tools](https://dima.tools/) | `kpi` (**new**) |
| 31 | Single stat + context | One sentence and one huge number fill the slide; source and caveat at the bottom | Minimal layout, accent rule, footnote | [DataStoryCoach](https://datastorycoach.ai/) | `stats` with one item, or `statement` with runs |
| 32 | Stat callout on image | Big number and label inside a floating card overlapping a photo | Rounded stat card, image, shadow, icon | [Helion360](https://helion360.com/) | `split` + `stat`, or `kpi` |
| 33 | Before/after metric pair | Old value crossed or muted on one side, new value highlighted on the other | Two value blocks, arrow badge, short labels | [Competeteer](https://competeteer.com/) | `beforeafter` (**new**) with number-only captions; `kpi` |
| 34 | Unit-economics grid | 6–8 small metric cells (CAC, LTV, payback…) with value and unit | 2-row grid, tight labels, muted notes | [Fundraising Advisor](https://fundraisingadvisor.vc/) | `kpi` (5–8 items → 4×2 grid) or `features` |
| 35 | Scorecard table hybrid | Metric names in rows, target/actual/status columns; best row tinted | Native table, highlighted row, conditional color | [Best Software Reviewed](https://bestsoftwarereviewed.com/) | `table` (`highlight_row`) |
| 36 | Progress-to-goal bars | Goal label, current value and a filled bar showing percent of target | Progress track and fill, percentage label | [Next Figures](https://nextfigures.com/) | `kpi` (`progress`, `progress_label`) |
| 37 | Survey result bars | Ordered horizontal bars with % labels and question text above | Native bar chart or shapes, sorted values | [DataFume](https://datafume.com/) | `chart.type: "bar"`; shapes in `kpi` for a tile quote |
| 38 | KPI with trend annotation | Value card plus a small line chart with one annotated turning point | Line chart, callout label, delta chip | [DataStoryCoach](https://datastorycoach.ai/) | `kpi` + `chart` (`callout`), or `chart` with insight |

## 5. Data stories & chart slides (39–50)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 39 | Highlighted column chart | Title states the takeaway; chart on the larger panel, insight text on the side | Native column chart, one accent bar, rest muted, direct callout | [DataStoryCoach](https://datastorycoach.ai/) | `chart` with `highlight_point` + `callout` |
| 40 | Sorted horizontal bar rank | Ranked categories down the axis; value labels at bar ends; takeaway above | Native bar chart, descending values, minimal axis | [DataFume](https://datafume.com/) | `chart.type: "bar"` (sort source values in JSON) |
| 41 | Stacked column composition | Few categories across time; three or fewer series stacked; legend below | Native stacked column, in-segment labels, 100% overlap | [Ablebits / DataFume](https://datafume.com/) | `chart.type: "stacked_column"` |
| 42 | 100% stacked mix | Same as stacked column but every column normalizes to 100%; emphasize mix shift | Native 100% stacked column/bar, percent axis | [Storytelling with Data / DataFume](https://datafume.com/) | `chart.type: "stacked100_column"` or `"stacked100_bar"` |
| 43 | Multi-line trend, one highlighted | 2–4 lines over time; hero line in accent, comparison lines muted | Native line chart, markers, legend, optional end labels | [Wall of Decks](https://wallofdecks.com/) | `chart.type: "line"` + `highlight_series` |
| 44 | Annotated line callout | Line chart with one point labelled with a short event or delta | Native line, custom data label, gridlines toggled | [DataStoryCoach](https://datastorycoach.ai/) | `chart.type: "line"` + `callout` |
| 45 | Area share over time | 1–2 soft filled areas under a trend; title states the shift | Native area chart, transparency, minimal axis | [UiCookies](https://uicookies.com/) | `chart.type: "area"` (`area_transparency`) |
| 46 | Scatter prioritization | Two numeric axes, one dot per initiative; quadrant thinking in the takeaway text | Native XY scatter, axis bounds, markers only | [DataFume](https://datafume.com/) | `chart.type: "scatter"` (`x_min/x_max/y_min/y_max`) |
| 47 | Quadrant scatter with zones | Scatter over four labelled zones; highlighted top-start zone | Scatter chart, labels/callout via surrounding shapes, axis captions | [ArcDeck](https://arcdeck.ai/) | `chart.type: "scatter"`; `matrix` (**new**) for explicit quadrants with items |
| 48 | Donut with centre KPI | Big number in the hole, short label below, legend on the side | Native doughnut, no label position, side metric copy | [Helion360](https://helion360.com/) | `chart.type: "doughnut"` (`hole`) + `kpi` panel or `split` |
| 49 | Simple share pie | 3–5 slices only, percentage labels, one-sentence takeaway above | Native pie, legend/key, accent slice | [DataFume](https://datafume.com/) | `chart.type: "pie"` (`show_categories`) |
| 50 | Waterfall bridge | Opening and closing totals as columns, deltas floating between them with connectors | Editable rectangle bars, connectors, value and category labels | [Big Excel Energy](https://bigexcelenergy.com/) | `waterfall` (**new**, shape chart) |

## 6. Process, roadmap, cycle & hierarchy (51–68)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 51 | Horizontal numbered steps | 3–5 equal cards in reading order; number badge, icon, title and short body | Circular badges, connector chevrons, equal cards | [SlideBazaar](https://www.slidebazaar.com/) | `steps` |
| 52 | Vertical step checklist | Stacked rows with a number/check icon at reading start and text beside it | Vertical rhythm, tick icons, optional owner column | [No-Lang](https://no-lang.com/) | `features` grid or `cta` cards (true vertical stack is a manual composition) |
| 53 | Chevron process flow | Five or fewer chevrons touching/overlapping in sequence, short labels inside | Chevron/arrow shapes, alternating tint | [PowerPoint15](https://powerpoint15.com/) | `steps` (cards + connector chevrons) |
| 54 | Gantt roadmap with progress | Task names in a start column, time periods across the top, bars with progress fill | Shape-drawn bars, grid columns, today line, legend | [Dima Tools](https://dima.tools/) | `roadmap` (**new**) |
| 55 | Milestone roadmap | Bars plus diamond/flag markers at key delivery dates; owner or date in the label | Milestones, period grid, progress overlay | [MadeGoodDesigns](https://madegooddesigns.com/) | `roadmap` (`milestone`, `progress`, `today`) |
| 56 | Quarterly swimlane plan | Four quarter columns; each workstream gets a row and coloured bars | Column headings, zebra rows, period grid | [SlideModel / SlideBazaar](https://www.slidebazaar.com/) | `roadmap` (areas per row, `periods` as columns) |
| 57 | Now / Next / Later roadmap | Three broad columns or cards labelled Now, Next, Later with 2–3 bullets each | Three panels, time labels, check bullets | [BetterPPT](https://betterppt.com/) | `compare`? use `cards` (3 columns) or `roadmap` with wide bars |
| 58 | Delivery plan with progress | Tasks on the vertical axis, timeline on top, percent complete visible per task | Progress fill, percentage labels, milestone flags | [Dima Tools](https://dima.tools/) | `roadmap` (`progress`, `owner`) |
| 59 | Four-step cycle around a stat | Four nodes at top/end/bottom/start around a central disc; numbered cards | Ring guide, direction badges, central KPI disc | [ArcDeck](https://arcdeck.ai/) | `cycle` (**new**) |
| 60 | Flywheel / multi-step loop | 5–6 steps around a circle or in a looping grid; arrows imply repetition | Numbered cards, loop icon, optional centre idea | [UiCookies](https://uicookies.com/) | `cycle` (**new**, non-4 falls back to a clean card grid) |
| 61 | Conversion funnel | Centred tapering bars from broad to narrow; label and value inside each stage | Proportional bars, conversion-percent chips | [Playyy](https://playyy.ai/) | `funnel` (**new**) |
| 62 | Funnel with side takeaway | Funnel on the larger panel, dark insight panel with overall conversion rate | Funnel shapes + dark metric panel | [Fonda](https://fonda.co/) | `funnel` (`insight`) |
| 63 | Hierarchy pyramid | Stacked layers widening from top to bottom; layer number, label and value on each band | Centred bands, alternating tints, side descriptions | [SlideBazaar](https://www.slidebazaar.com/) | `pyramid` (**new**) |
| 64 | Capability stack | Five horizontal layers (data → platform → capabilities → strategy → vision) with descriptions | Layered bands, numbered side legend | [Dima Tools](https://dima.tools/) | `pyramid` (**new**) |
| 65 | Maturity ladder | Five ascending steps/levels with level names and short definitions | Stepped bands, value labels | [Next Figures](https://nextfigures.com/) | `pyramid` (inverted reading by ordering items) or `roadmap` |
| 66 | Alternating timeline | 4–5 milestones on a horizontal axis, cards alternating above and below | Axis, pill date labels, connector dots | [MadeGoodDesigns](https://madegooddesigns.com/) | `timeline` |
| 67 | Milestone pills timeline | Compact dated pills along a line with one-line captions beneath | Pill labels, dots, short captions | [No-Lang](https://no-lang.com/) | `timeline` |
| 68 | Three-horizon model | Horizon 1/2/3 columns with bets, metrics and time horizon per column | Three columns, horizon number, small bullet list | [Fundraising Advisor](https://fundraisingadvisor.vc/) | `cards` (3 columns) or `roadmap` view |

## 7. Comparison, matrix & tables (69–80)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 69 | Side-by-side comparison panels | Two panels with icon + title, tick lists, VS badge between; optional verdict | Inverted recommended panel, VS circle, verdict bar | [SlideBazaar](https://www.slidebazaar.com/) | `compare` |
| 70 | Before/after image panels | Two large image cards (Before / After), label badges, short titles and captions, centre arrow | Rounded image panels, gradient scrim, arrow badge, verdict bar | [UiCookies](https://uicookies.com/) | `beforeafter` (**new**) |
| 71 | Comparison with verdict | Two options above, a full-width conclusion bar pinned to the bottom | Panels, verdict bar, icon | [BetterPPT](https://betterppt.com/) | `compare` (`verdict`) or `beforeafter` (`verdict`) |
| 72 | 2×2 matrix quadrants | Two axes with low/high captions, four labelled quadrants, insight panel on the side | Axis arrows/dividers, highlighted quadrant, side takeaway | [Californiabusinessinstitute](https://californiabusinessinstitute.com/) | `matrix` (**new**) |
| 73 | 2×2 numeric placement | Items positioned by numeric x/y inside the matrix instead of one per quadrant | Axis grid, positioned chips with dots | [ArcDeck](https://arcdeck.ai/) | `matrix` (`items[].x`, `items[].y`) or `chart.type: "scatter"` |
| 74 | Feature comparison table | Capability rows, plans/options as columns, check/dash cells, one column tinted | Native table, icon/check glyphs, highlighted row/column | [Best Software Reviewed](https://bestsoftwarereviewed.com/) | `table` (`columns`, `rows`, `highlight_row`) |
| 75 | Pricing tiers | 2–3 plan cards with price, feature ticks and a recommended middle tier | Card row, inverted recommendation, price typography | [SlideBazaar](https://www.slidebazaar.com/) | `cards` (3 columns, middle `highlight`) or `compare` |
| 76 | Scorecard table | Metric, owner, target, actual and status columns; best/at-risk row tinted | Compact native table, highlighted row, note line | [Best Software Reviewed](https://bestsoftwarereviewed.com/) | `table` (`highlight_row`, `note`) |
| 77 | Pros / cons panels | Two equal panels: pros with check icons, cons with alert icons; short verdict | Two cards, semantic icon ticks, muted body | [ExpertSlides](https://www.expertslides.com/) | `compare` |
| 78 | Risk heat map | 3×3 or 2×2 severity grid with risks placed by likelihood/impact | Grid, colour-coded chips, axis captions | [Californiabusinessinstitute](https://californiabusinessinstitute.com/) | `matrix` (2×2; highlight severe quadrant) |
| 79 | RACI / ownership table | Rows are workstreams, columns are roles, cells show R/A/C/I | Native table, tight cell copy, header emphasis | [Dima Tools](https://dima.tools/) | `table` |
| 80 | Do / don't checklist table | Two-column table with positive and negative behaviours side by side | Native table or `compare` panels, check/cross icons | [No-Lang](https://no-lang.com/) | `compare` or `table` |

## 8. Bento, gallery & image-led slides (81–92)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 81 | Hero bento tile | One 2×2 hero tile with a key metric, four 1×1 supporting tiles around it | Mixed-size card grid, icon chips, accent/inverted hero tile | [Bento Grids / ArcDeck](https://arcdeck.ai/) | `bento` (**new**) |
| 82 | Equal bento grid | 4 or 8 equal tiles with icon, short title and one-line description | Uniform grid, soft surfaces, generous padding | [UiCookies](https://uicookies.com/) | `bento` (set `hero: false` / all `cols: 1, rows: 1`) or `features` |
| 83 | Metric bento | Tiles mix one large number, one trend note, one progress/goal and one icon insight | Values + units + text inside tiles | [Next Figures](https://nextfigures.com/) | `bento` (`value`, `unit`, `icon`, `tag`) |
| 84 | Photo bento | One large photo tile with overlaid headline, supporting text/stat tiles beside it | Rounded image tiles, dark scrim, light overlay text | [PPTX Gallery](https://pptx.gallery/) | `bento` (any tile accepts `image`/`art`) |
| 85 | Five-tile photo mosaic | One large 2×2 image, four smaller images in the remaining cells, captions overlaid | Rounded photo tiles, bottom gradient, small numbered tags | [Envato Elements](https://elements.envato.com/) | `gallery` (**new**) |
| 86 | Three-up editorial gallery | Three tall images in one row with title/caption overlays | Three rounded cards, gradient scrim, tag pills | [Wall of Decks](https://wallofdecks.com/) | `gallery` (3 items) |
| 87 | Four-up album grid | 2×2 image cards, each with a short caption and optional tag | 2×2 grid, equal heights, overlay captions | [UiCookies](https://uicookies.com/) | `gallery` (4 items) |
| 88 | Six-up storyboard | 3×2 image grid telling a sequence; numbered tags and one-line captions | 3×2 grid, pills, dark scrims | [MadeGoodDesigns](https://madegooddesigns.com/) | `gallery` (6 items) |
| 89 | Full-bleed captioned photo | One photo fills the content area; a small caption and tag sit in the dark corner | Full-bleed image, local gradient scrim, caption block | [Vasa Inspiration](https://inspiration.vasa.works/) | `gallery` with one item, or `cover`/`section` |
| 90 | Split image + text | One large rounded media card beside a text column with bullets and optional stat | Media card, body copy, floating stat card | [SlideBazaar](https://www.slidebazaar.com/) | `split` |
| 91 | Image with floating stat | Photo fills the panel; a compact white stat card overlaps a corner | Rounded photo, stat card, accent rule | [Helion360](https://helion360.com/) | `split` (`stat`) |
| 92 | Culture / event photo wall | 7–8 small photos with captions or tags; one tile can span two columns | Mosaic with custom spans, caption overlays | [PPTX Gallery](https://pptx.gallery/) | `gallery` (7–8 items; custom `cols`/`rows`) |

## 9. Team, people & organization (93–96)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 93 | Three profile cards | Circular photo at top, name, role and one-line bio inside each card | Rounded cards, circular photo crop, role accent | [ExpertSlides](https://www.expertslides.com/) | `team` |
| 94 | Four-up leadership grid | 4 compact photo/avatar tiles with name and role; optional note | 4-column cards, circular avatars, initials fallback | [UiCookies](https://uicookies.com/) | `team` (4 items) |
| 95 | Leader spotlight | One large portrait on one side, short bio and quote on the other | Portrait card, quote block, role line | [No-Lang](https://no-lang.com/) | `quote` (**new**) or `split` |
| 96 | Advisor / board cards | 3–6 compact cards with photo/initials, role, domain and optional link line | Compact people grid, muted meta line | [Fundraising Advisor](https://fundraisingadvisor.vc/) | `team` (3–4) or `cards` (6 with icon/initials) |

## 10. Closing, CTA & next steps (97–100)

| # | Pattern | Composition & text placement | Elements, chart & image use | Research source | slide-maker mapping |
|---|---|---|---|---|---|
| 97 | Thank-you hero with contacts | Centered thanks, short subtitle, contact pills at the bottom | Hero background art/photo, accent bar, icon pills | [SlideBazaar](https://www.slidebazaar.com/) | `closing` |
| 98 | Next-steps cards + action bar | Title and lede, 3 numbered owner/date cards, solid action bar with button and note | Step cards, owner/due footer, CTA button pill | [BetterPPT](https://betterppt.com/) | `cta` (**new**, `action`) |
| 99 | Decision / approval ask | One explicit decision headline, rationale bullets, clear ask and deadline | Numbered action cards, highlighted action bar | [Fundraising Advisor](https://fundraisingadvisor.vc/) | `cta` (**new**) |
| 100 | Q&A / contact closer | Large "Questions?" or localized equivalent, one line of contact/next action | Hero palette, simple accent bar, contact pills | [No-Lang](https://no-lang.com/) | `closing` (`title`, `subtitle`, `contacts`) |

## Cross-cutting findings

### RTL and Persian
- Persian decks read start → end from right to left: agenda rows, card grids, funnels
  (top → bottom with labels mirrored), Gantt time axes, charts and table columns must
  all start at the right. slide-maker implements this centrally through `x_start`,
  `x_end`, `slots`, table column reversal and category reversal in `add_chart`.
- Numerals in Persian prose use Persian digits (`۰–۹`) with the Persian decimal
  separator (`٫`) and thousands separator (`٬`); chart data arrays stay Latin in JSON
  and `add_chart`/shape-chart helpers localize generated labels where appropriate.
  See [W3C Arabic & Persian Layout Requirements](https://www.w3.org/TR/alreq/) and the
  Persian PPTX checklist in
  [persian-writing](https://github.com/ali2000hos/persian-writing/blob/main/references/pptx.md).
- Keep Latin brand names and acronyms in Latin script, let ZWNJ (`\u200c`) survive in
  compounds, and avoid letter-spacing/tracking on Persian text.

### Data visualization
- One message per chart: state the takeaway in the title, mute everything except the
  hero bar/line/point, and attach a direct callout rather than a distant legend.
  Slide-maker supports this natively via `highlight_point`, `highlight_series` and
  `callout` in `Deck.add_chart`; `waterfall` and the sparklines in `kpi` are drawn as
  editable shapes so they stay fully editable without add-ins.
- Choose chart by job: column/bar for comparison, stacked/100% stacked for composition,
  line/area for trend, scatter for two-variable prioritization, pie/doughnut only for
  2–5 parts of a whole, waterfall for bridges, and shape-drawn KPI tiles for at-a-glance
  dashboards. See [DataStoryCoach](https://datastorycoach.ai/),
  [DataFume](https://datafume.com/), [Dima Tools](https://dima.tools/) and
  [ArcDeck](https://arcdeck.ai/).
- Editability rule: native charts and tables for data-heavy slides; shape-built charts
  (waterfall, sparklines, progress bars) only when the visual metaphor does not exist in
  PowerPoint's native chart types. Never flatten a chart to a bitmap.

### Imagery and density
- Photos work best as (a) full-bleed heroes with directional scrims, (b) portrait cards
  beside a quote, (c) edge-to-edge mosaics with caption scrims, or (d) split panels with
  one floating stat card. Always supply alt text for content photos; procedural theme
  art without alt text is treated as decorative by the builder.
- Text density follows the layout recipe rather than one global rule: hero/quote pages
  stay under ~35 words, bento/gallery captions under ~12 words per tile, compare/table
  cells under ~8 words, and chart insight panels under ~120 characters plus up to four
  short bullets. Detailed budgets are in `references/design-system.md` and
  `references/spec-schema.md`.

### Sources consulted
Primary visual-inspiration galleries: [Vasa Inspiration](https://inspiration.vasa.works/),
[Wall of Decks](https://wallofdecks.com/), [PPTX Gallery](https://pptx.gallery/),
[UiCookies](https://uicookies.com/), [Envato Elements](https://elements.envato.com/).
Template/pattern libraries: [SlideBazaar](https://www.slidebazaar.com/),
[PowerPoint15](https://powerpoint15.com/), [Expertslides](https://www.expertslides.com/),
[SlideModel](https://slidemodel.com/), [SlidesMania](https://slidesmania.com/).
Editorial/design guidance: [Garr Reynolds](https://www.garrreynolds.com/),
[No-Lang](https://no-lang.com/), [BetterPPT](https://betterppt.com/),
[Design Sli-de](https://design-sli.de/), [MadeGoodDesigns](https://madegooddesigns.com/),
[Helion360](https://helion360.com/), [GetDeck](https://getdeck.co/),
[Playyy](https://playyy.ai/), [Fonda](https://fonda.co/), [SlideShift](https://slidshift.com/).
Data & business storytelling: [DataStoryCoach](https://datastorycoach.ai/),
[DataFume](https://datafume.com/), [Dima Tools](https://dima.tools/),
[Big Excel Energy](https://bigexcelenergy.com/), [ArcDeck](https://arcdeck.ai/),
[Next Figures](https://nextfigures.com/), [Competeteer](https://competeteer.com/),
[Fundraising Advisor](https://fundraisingadvisor.vc/),
[Best Software Reviewed](https://bestsoftwarereviewed.com/),
[Californiabusinessinstitute](https://californiabusinessinstitute.com/),
[Wall of Decks](https://wallofdecks.com/).
RTL/Persian: [W3C ALREQ](https://www.w3.org/TR/alreq/),
[Persian writing PPTX notes](https://github.com/ali2000hos/persian-writing/blob/main/references/pptx.md).



