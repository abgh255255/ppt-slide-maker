# Persian copy & RTL behaviour

Persian decks are first-class here, not translated LTR templates. Set
`"language": "fa"` (the default) and `"direction": "rtl"` (the default for `fa`);
everything below then happens automatically. Use `"language": "en"` / `"direction": "ltr"`
for Latin decks. Mixed decks: pick the language the audience reads and keep proper
names/URLs in Latin.

## What the builder does automatically in RTL

| Area | Behaviour |
|---|---|
| Paragraphs | Paragraphs that contain Persian (or are in an RTL deck without Latin words) get `rtl="1"` and are right-aligned. A Latin-only paragraph (URL, email, English quote) stays left-aligned even in an RTL deck. |
| Runs | Each run is tagged with its own script: Persian runs get `w:lang=fa-IR` + the Vazirmatn complex-script face (`a:cs`), Latin runs get `en-US` + Poppins. Both `a:latin` and `a:cs` are always written, so PowerPoint never falls back to Calibri/Arial for Persian. |
| Grid order | `Deck.slots(widths, gap)` computes positions left→right, then returns them in **reading order**: item 0 is the rightmost column in RTL and keeps its own width. `x_start(w)` = right edge in RTL, `x_end(w)` = left edge. Nothing in `layouts.py` hard-codes left/right. |
| Chrome | Brand + `!!mark` at the reading-start (right), section label at the other corner, page number at bottom-left, footer at bottom-right; progress bar grows from the right edge leftwards. |
| Rows with icons | Icon chips / number badges / markers sit on the right of their text; chevrons and arrows in `steps` point from right to left. |
| Charts | For `column`, `bar`, `line`, `area` the category order is reversed before plotting so the first item in the spec appears at the right and time flows right→left. Pie/doughnut slices keep spec order clockwise from the top. Charts keep Latin digits (see below). |
| Tables | Columns are reversed so the first logical column is the rightmost; the header reads right→left. |
| Media | Generated art is mirrored horizontally on RTL decks (photos never are) so highlights start on the reading side. Gradient scrims on hero layouts start on the right. |
| Numbers we generate | Page numbers, item numbers (۰۱، ۰۲…), step numbers, ghost section numerals use Persian digits when `language == "fa"`. |

The `direction` key still accepts `"ltr"` with `"language": "fa"` if someone really
wants right-to-left text inside a left-to-right grid — rarely useful, but supported.

## Copy rules (Persian)

- **ZWNJ (نیم‌فاصله, U+200C) is mandatory** in compounds: می‌کند، نمی‌شود، تصمیم‌ها،
  برنامه‌ریزی، به‌کارگیری. Copy Persian text from the user's source exactly; do not
  "clean" ZWNJ away and do not let an editor convert it to a normal space. The bundled
  Vazirmatn shapes ZWNJ correctly.
- **Digits in prose:** Persian digits `۰۱۲۳۴۵۶۷۸۹` (۱۴۰۵، ۳۸٪). Percent: `٪` attaches to
  the number with no space (۳۸٪) or `درصد` after a space. Decimal separator: `٫`
  (ممیز فارسی, U+066B) — ۲٫۴. Thousands: `٬` (U+066C) or a thin space — ۱٬۲۵۰.
- **Digits in charts:** native chart data stays in **Latin digits** (`76`, `[120, 190]`)
  because Excel/chart number formats and data labels rely on them. Never put Persian
  digits in `chart.series[].values` or `chart.number_format`.
- **Stat values** can be either: Persian digits (۷۳٪) are typical in Persian decks; Latin
  is fine for figures that come from English systems (€14B). Be consistent across one
  deck.
- **Punctuation:** Persian comma `،`, semicolon `؛`, question mark `؟` (not `?`), guillemets
  `«…»` for quotes, `—` / `–` for ranges and parenthetical dashes. No Arabic `ي`/`ك`
  — use Persian `ی`/`ک` (U+06CC / U+06A9).
- **Latin inside Persian:** keep product names, emails and URLs in Latin (`Ledgerly`,
  `strategy@armangostar.ir`). PowerPoint's bidi algorithm handles the ordering; do not
  manually reverse characters. If an email/URL ends up adjacent to punctuation and looks
  wrong in the render, isolate it in its own run or its own pill/box.
- **Honorifics & names:** the `team` layout strips honorifics (دکتر، مهندس، آقای، خانم)
  before generating initials and joins two initials with a space (e.g. «س م»).
- **Tone:** Persian business copy is slightly more formal than English. Second-person
  plural (شما) and third person are safe; avoid slang. Headlines can be conversational
  but should be complete sentences ("درآمد خدمات دیجیتال ۳۸٪ رشد کرد", not "رشد درآمد").

## Common Persian copy mistakes to avoid

| Avoid | Prefer |
|---|---|
| `مي شود` (Arabic yeh, space instead of ZWNJ) | `می‌شود` |
| `38%` in Persian prose | `۳۸٪` (or `۳۸ درصد`) |
| `2.4` in Persian prose | `۲٫۴` |
| `؟` written as `?` | `؟` |
| Hollow titles like "مقدمه"، "نتایج"، "عوامل" | message titles: "چه چیزی تغییر کرد و چرا مهم است" |
| Bullet walls (one paragraph per bullet) | ≤ 5 bullets × ≤ 60 chars; explanation goes to `notes` |
| Transliterated English structure ("دموکراتیزه کردن دسترسی") | natural Persian ("در دسترس همه قرار دادن") |
| Numbers with units separated by ZWNJ | unit words get a normal space; symbols (`٪`, `×`, `+`) attach directly |

## Persian typography defaults

| Element | Font / weight | Size |
|---|---|---|
| Slide / cover / statement title | Vazirmatn ExtraBold (800) or Black for cover | 31 / 62 / 42 pt |
| Card titles | Vazirmatn SemiBold | 14.5-20 pt |
| Body, bullets | Vazirmatn Regular | 11.5-13.8 pt, line spacing 1.55-1.65 (Persian needs more leading than Latin) |
| Eyebrow / pill / labels | Vazirmatn SemiBold / Medium | 9.5-12.5 pt |
| Chrome | Vazirmatn Medium | 9-11 pt |

Persian script has taller ascenders/descenders and connected letters; the layouts already
use looser line spacing and slightly wider boxes for `fa` (e.g. cover meta widths,
closing contact pills, team initials). When editing layouts, check with real Persian
text — Latin metrics under-measure joined Persian words, which is why box widths are
computed with `text_width()` from the bundled font instead of guessed.

## Text fitting and where it can still go wrong

`Deck.add_text` estimates line counts with Vazirmatn metrics and shrinks the font in
6 % steps down to `min_scale` (default 0.62). PowerPoint wraps natively with its own
engine, so the estimate is not pixel-exact. Watch in the render for:

- a title that wraps to two lines and pushes the content down (shorten the title);
- long emails/URLs in pills (keep them in their own box, no wrapping);
- stat values with units (`۲٫۴×`) splitting across lines (the unit is a separate run in
  the same paragraph — it should stay together; if not, shorten the label);
- list rows whose text needs more than two lines in `agenda` or `compare` (cut copy).

Fix by editing copy or picking another layout, never by shrinking type below the scale.
