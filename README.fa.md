# slide-maker

[English](README.md) · **فارسی**

یک اسکیل (Skill) برای عامل‌های هوش مصنوعی که محتوای خام را به ارائه‌های پاورپوینت (`.pptx`) مدرن، طراحی‌شده و **قابل‌ویرایش** تبدیل می‌کند — با چیدمان‌های هوشمند، تصاویر تولیدی یا دارای مجوز، تایپوگرافی فارسی (راست‌به‌چپ) و انگلیسی، انیمیشن‌های ورود و انتقال‌های **Morph**.

این ابزار قالب آماده پخش نمی‌کند: هر اسلاید از اشیای واقعی پاورپوینت ساخته شده است — کادر متن، شکل، کارت‌های گروه‌بندی‌شده، نمودار بومی، جدول بومی — پس کاربر می‌تواند بعد از تحویل هم آن را ویرایش کند. ساخته و آزمایش‌شده با پاورپوینت دسکتاپ.

![پیش‌نمایش — ارائهٔ فارسی ۱۶ اسلایدی](docs/preview-strategy-fa.jpg)

## چه کاری انجام می‌دهد؟

- **محتوا به اسلاید.** عامل محتوا را تحلیل می‌کند، خط داستان را می‌چیند، برای هر ایده چیدمان مناسب انتخاب می‌کند و یک فایل مشخصات JSON فشرده می‌نویسد؛ سازنده آن را به اسلاید تبدیل می‌کند.
- **اول سه سبک پیشنهادی.** اگر سبک از قبل مشخص نباشد، عنوان واقعی کاربر را در سه تم متفاوت کنار هم نشان می‌دهد و فقط بعد از انتخاب کاربر شروع به ساخت می‌کند.
- **۲۷ چیدمان:** ۱۵ چیدمان پایه (`cover`، `agenda`، `section`، `statement`، `cards`، `features`، `steps`، `timeline`، `stats`، `split`، `compare`، `chart`، `table`، `team`، `closing`) به‌علاوهٔ ۱۲ چیدمان الگوییِ پژوهش‌محور: `quote`، `bento`، `matrix`، `funnel`، `pyramid`، `roadmap` (گانت)، `waterfall` (نمودار پل با شکل‌ها)، `cycle`، `gallery` (موزاییک)، `beforeafter`، `kpi` (دلتا + اسپارک‌لاین + نوار هدف) و `cta` (گام‌های بعدی + نوار اقدام).
- **کاتالوگ ۱۰۰ الگوی اسلاید.** فایل [`slide-maker/references/slide-patterns.md`](slide-maker/references/slide-patterns.md) صد مدل اسلاید مدرن را در ۱۰ دسته مستند می‌کند — ترکیب‌بندی، جای متن، اجزا، منبع و دقیقاً همان چیدمان یا قابلیت slide-maker که آن را پیاده می‌کند.
- **ارتقای نمودارها.** نمودارهای بومی `stacked_column`، `stacked_bar`، `stacked100_column`، `stacked100_bar` و `scatter`؛ گزینه‌های `highlight_point` / `highlight_series` که همه‌چیز جز دادهٔ اصلی را خاموش می‌کنند؛ برچسب‌های سفارشی بومی با `callout`؛ کنترل `gridlines`، محدودهٔ محورها، نمایش/پنهان محور مقدار، جای راهنما و تایپوگرافی برچسب‌ها. کارت‌های `kpi` اسپارک‌لاین‌های قابل‌ویرایش با freeform دارند.
- **۸ تم** با مجموعهٔ کامل رنگ‌های معنایی، روشن و تیره؛ تغییر تم با یک کلمه.
- **انیمیشن آماده.** هر چیدمان ورود مرحله‌ای مخصوص خود دارد؛ اسلاید اول با Fade می‌آید و اسلایدهای بعدی با **Morph** وارد می‌شوند؛ نشان مربعی برند روی اسلایدها سُر می‌خورد و نوار پیشرفت پایین صفحه بلندتر می‌شود.
- **تصویر برای هر اسلاید.** تصاویر خود کاربر، عکس‌های با مجوز آزاد (Unsplash / Openverse / Wikimedia)، آثار گرافیکی تولیدی و قطعی (۶ سبک، از جمله هندسهٔ گره‌چینی ایرانی) و ۱۵۶ آیکون Lucide.
- **فارسی و راست‌به‌چپ درجه‌یک است**، نه نسخهٔ آینه‌شدهٔ قالب‌های غربی: شبکه‌بندی RTL، پاراگراف‌های راست‌چین، ارقام فارسی، تایپوگرافی با نیم‌فاصلهٔ درست، ترتیب معکوس دسته‌های نمودار و ستون‌های جدول، و فونت وزیرمتن همراه بسته.
- **بازبینی با پاورپوینت واقعی.** اسکریپت رندر فایل را از طریق COM در پاورپوینت باز می‌کند، PDF می‌گیرد، انتقال‌ها و تعداد انیمیشن‌ها را بررسی می‌کند، اسلایدها را تصویر می‌کند و یک برگهٔ تماس (contact sheet) برای بازبینی چشمی می‌سازد.
- **بازبینی ایستا بدون پاورپوینت.** `validate_pptx.py` بستهٔ OOXML (zip، XML، ارتباط‌ها، انواع محتوا، فهرست اسلایدها، XML نمودارها) را بررسی می‌کند و شکل‌های بیرون‌زده از اسلاید، سرریز تقریبی متن با معیار فونت‌های وزیرمتن/Poppins، هم‌پوشانی کادرهای متن، فونت زیر ۸٫۵، نبود متن جایگزین تصویر و متن‌های نمونه را گزارش می‌دهد. کد خروجی ۰/۱ برای استفاده در حلقهٔ اصلاح؛ `render_qa.py` خودش آن را اجرا می‌کند.
- **خواندن و ویرایش ارائه‌های موجود.** `inspect_pptx.py` متن، جدول‌ها، داده‌های نمودار و یادداشت‌ها را به Markdown می‌ریزد و «ارائهٔ شبح» (`--titles`)، آمار و متن‌های نمونه را نشان می‌دهد. `edit_deck.py` بدون ساخت دوباره ویرایش می‌کند: متن، یادداشت، رنگ، جای شکل، متن جایگزین، تکثیر، جابه‌جایی، پنهان/نمایان و حذف اسلاید (با پشتیبان `.bak` و تکثیر امن که انیمیشن Morph را نگه می‌دارد).
- **قالب، دسترس‌پذیری، کنتراست.** `build_deck.py --base template.pptx` (یا `.potx`) مستر، چیدمان‌ها و تم قالب را به ارث می‌برد؛ تصاویر محتوایی `image_alt` می‌پذیرند و هنر تولیدی، پس‌زمینه و آیکون‌ها خودکار تزئینی علامت می‌خورند؛ `theme_audit.py` کنتراست جفت‌رنگ‌های تم‌ها را بر پایهٔ WCAG می‌سنجد.

## ساختار مخزن

```
ppt-slide-maker/
├── slide-maker/              # خود اسکیل — این پوشه را در پوشهٔ اسکیل‌های عامل خود کپی کنید
│   ├── SKILL.md              # توضیح فعال‌سازی و روند کار برای عامل
│   ├── scripts/              # سازنده، چیدمان‌ها، انیمیشن، تصاویر، بازبینی، پیشنهاد سبک
│   ├── references/           # طرح‌وارهٔ مشخصات، سیستم طراحی، کاتالوگ ۱۰۰ الگو، انیمیشن، تصاویر، فارسی/RTL، روند کار، چک‌لیست QA
│   ├── assets/               # themes.json، فونت‌های وزیرمتن و Poppins (OFL)، ۱۵۶ آیکون Lucide (ISC)
│   ├── examples/             # نمونهٔ مشخصات: strategy-fa (۱۶)، pitch-en (۱۴)، patterns-fa/en (هرکدام ۱۶)، brief پیشنهاد سبک
│   └── evals/                # سناریوهای ارزیابی و انتظارات
├── demos/                    # ارائه‌های نمونهٔ ساخته‌شده (.pptx)
├── docs/                     # تصاویر پیش‌نمایش برای همین راهنماها
├── dist/slide-maker.skill    # بستهٔ آمادهٔ نصب اسکیل (zip)
├── README.md                 # راهنمای انگلیسی
└── README.fa.md              # همین راهنما
```

## ارائه‌های نمونه

| ارائه | زبان | اسلاید | تم | انیمیشن | فایل |
|---|---|---|---|---|---|
| نقشه راه تحول دیجیتال (آرمان‌گستر) | فارسی، راست‌به‌چپ | ۱۶ — همهٔ ۱۵ چیدمان | `saffron-teal` | ۱۵ Morph، ۱۶ اسلاید انیمیشن‌دار | [`demos/strategy-fa.pptx`](demos/strategy-fa.pptx) |
| پیچ سرمایهٔ Ledgerly (هوش مصنوعی مالی) | انگلیسی، چپ‌به‌راست | ۱۴ | `violet-future` | ۱۳ Morph، ۱۴ اسلاید انیمیشن‌دار | [`demos/pitch-en.pptx`](demos/pitch-en.pptx) |
| الگوهای مدرن اسلاید (نمایش فارسی) | فارسی، راست‌به‌چپ | ۱۶ — هر ۱۲ چیدمان الگویی + ۳ نمودار | `violet-future` | ۱۵ Morph، ۱۶ اسلاید انیمیشن‌دار | [`demos/patterns-fa.pptx`](demos/patterns-fa.pptx) |
| الگوهای مدرن اسلاید (انگلیسی) | انگلیسی، چپ‌به‌راست | ۱۶ — هر ۱۲ چیدمان الگویی + ۳ نمودار | `saffron-teal` | ۱۵ Morph، ۱۶ اسلاید انیمیشن‌دار | [`demos/patterns-en.pptx`](demos/patterns-en.pptx) |
| پیشنهاد سبک — ۳ جهت برای جلد | فارسی | ۳ جلد | ۳ تم | فقط Fade | [`demos/style-proposals.pptx`](demos/style-proposals.pptx) |

مشخصات منبع: [`slide-maker/examples/strategy-fa/deck.json`](slide-maker/examples/strategy-fa/deck.json)، [`slide-maker/examples/pitch-en/deck.json`](slide-maker/examples/pitch-en/deck.json)، [`slide-maker/examples/patterns-fa/deck.json`](slide-maker/examples/patterns-fa/deck.json) و [`slide-maker/examples/patterns-en/deck.json`](slide-maker/examples/patterns-en/deck.json). هر چهار ارائه در پاورپوینت دسکتاپ رندر و اسلاید به اسلاید بازبینی شده‌اند؛ دو ارائهٔ الگو در `validate_pptx.py --strict` با ۰ خطا و ۰ هشدار قبول شده‌اند.

| پیچ انگلیسی | پیشنهاد سبک |
|---|---|
| ![پیش‌نمایش پیچ انگلیسی](docs/preview-pitch-en.jpg) | ![برگهٔ پیشنهاد سبک](docs/preview-styles.jpg) |

| بستهٔ الگو — فارسی، راست‌به‌چپ | بستهٔ الگو — انگلیسی، چپ‌به‌راست |
|---|---|
| ![پیش‌نمایش بستهٔ الگوی فارسی](docs/preview-patterns-fa.jpg) | ![پیش‌نمایش بستهٔ الگوی انگلیسی](docs/preview-patterns-en.jpg) |

## پیش‌نیازها

- **پایتون ۳٫۱۰ به بالا** (آزمایش‌شده روی ۳٫۱۴) با بسته‌های `python-pptx`، `Pillow`، `lxml`، `requests` و `numpy`.
- **`resvg-py`** برای تبدیل آیکون‌های SVG به تصویر (اگر نبود، برنامه بدون خطا از جایگزین استفاده می‌کند).
- **اختیاری، برای رندر بازبینی و پیش‌نمایش رندرشدهٔ سبک‌ها:** `pymupdf` و پاورپوینت دسکتاپ روی ویندوز (خروجی‌گیری با یک اسکریپت کوتاه PowerShell COM انجام می‌شود). بدون پاورپوینت هم ساخت فایل انجام می‌شود؛ `propose_styles.py` در این حالت کارت‌های رنگی جایگزین می‌سازد.

```bash
pip install python-pptx Pillow lxml requests numpy resvg-py pymupdf
```

## نصب

اسکیل همان پوشهٔ `slide-maker/` است. آن را جایی قرار دهید که عامل شما اسکیل‌ها را از آن می‌خواند — مثلاً `~/.agents/skills/` (پوشهٔ پروژه مثل `.opencode/skills/` یا پوشهٔ اختصاصی عامل شما هم کار می‌کند):

```bash
# روش الف — باز کردن بستهٔ آمادهٔ اسکیل
unzip dist/slide-maker.skill -d ~/.agents/skills/

# روش ب — کپی پوشه از مخزن
git clone https://github.com/abgh255255/ppt-slide-maker.git
cp -r ppt-slide-maker/slide-maker ~/.agents/skills/
```

سپس فونت‌های همراه بسته را یک‌بار روی آن سیستم نصب کنید (اجرای دوباره هم بی‌خطر است):

```bash
cd ~/.agents/skills/slide-maker
python scripts/setup_fonts.py
```

در ویندوز، `setup_fonts.py` فونت‌های وزیرمتن و Poppins را در پوشهٔ فونت‌های کاربر جاری نصب می‌کند. بدون آن‌ها پاورپوینت فونت جایگزین می‌گذارد و ممکن است متن‌ها جور دیگری بشکنند.

## شروع سریع

```bash
cd slide-maker

# ۱. انتخاب سبک: سه جهت برای جلد با عنوان واقعی کاربر
python scripts/propose_styles.py --brief examples/proposals/brief.json --out-dir out/proposals

# ۲. ساخت ارائهٔ انتخاب‌شده (بررسی‌های ایستا بلافاصله بعد از ساخت اجرا می‌شوند)
python scripts/build_deck.py examples/strategy-fa/deck.json -o out/strategy-fa.pptx --theme saffron-teal --validate

# ۲ب. اختیاری: گشتی در ۱۲ چیدمان الگویی و گزینه‌های تازهٔ نمودار در هر دو جهت
python scripts/build_deck.py examples/patterns-en/deck.json -o out/patterns-en.pptx --validate
python scripts/build_deck.py examples/patterns-fa/deck.json -o out/patterns-fa.pptx --validate

# ۳. رندر با پاورپوینت واقعی، بررسی و گرفتن برگهٔ تماس
python scripts/render_qa.py out/strategy-fa.pptx --dpi 110 --cols 4 --thumb-width 560

# ۴. خواندن دوبارهٔ ارائه (ارائهٔ شبح / Markdown / آمار) یا بازبینی بدون پاورپوینت
python scripts/inspect_pptx.py out/strategy-fa.pptx --titles
python scripts/validate_pptx.py out/strategy-fa.pptx --json out/strategy-fa.validation.json
```

اسکریپت `render_qa.py` پوشهٔ `out/strategy-fa_qa/` را با این‌ها می‌سازد: فایل PDF، تصویر تک‌تک اسلایدها، `contact_sheet.png`، `inspect.json`، `inspect_summary.txt` و `static_validation.json`. برای ارائهٔ نمونه، گزارش ساخت این اعداد را نشان می‌دهد: `slides=16`، `morph_transitions=15`، `animated_slides=16`؛ و بازبینی پاورپوینت روی اسلاید اول `Fade (3849)` و روی اسلایدهای ۲ تا ۱۶ `Morph (3954)` را ثبت می‌کند.

## قالب، اعتبارسنجی و ویرایش پس از ساخت

```bash
# به ارث بردن مستر، چیدمان‌ها و تم قالب سازمانی (.pptx یا .potx؛ اسلایدهای قالب حذف و بوم ۱۶:۹ می‌شود)
python scripts/build_deck.py deck.json -o out/branded.pptx --base template.potx --validate

# بازبینی ارائهٔ موجود و ویرایش موضعی بدون ساخت دوباره (در ویرایش درجا فایل .bak نوشته می‌شود)
python scripts/edit_deck.py deck.pptx list
python scripts/edit_deck.py deck.pptx show --slide 5
python scripts/edit_deck.py deck.pptx set-text --slide 5 --name Title --text "عنوان تازه"
python scripts/edit_deck.py deck.pptx set-notes --slide 5 --text "یادداشت ارائه‌دهنده…"
python scripts/edit_deck.py deck.pptx set-alt --slide 5 --shape 8 --alt "عکس تیم در کارگاه"
python scripts/edit_deck.py deck.pptx clone --slide 5 --after 5 -o out/deck_v2.pptx
python scripts/edit_deck.py deck.pptx move --slide 30 --to 6
python scripts/edit_deck.py deck.pptx hide --slide 9          # برای بازگرداندن: unhide
python scripts/edit_deck.py deck.pptx delete --slide 9
python scripts/validate_pptx.py deck.pptx                     # همیشه بعد از ویرایش

# بررسی کنتراست WCAG همهٔ تم‌های همراه (متن ۴٫۵:۱، لهجهٔ گرافیکی ۳:۱)
python scripts/theme_audit.py --quiet
```

`validate_pptx.py` سه سطح گزارش می‌دهد: `errors` (بسته/XML/تعریف نمودار خراب — پاورپوینت فایل را باز نمی‌کند)، `warnings` (سرریز تقریبی، هم‌پوشانی کادرهای متن، فونت زیر ۸٫۵ و متن نمونه) و `notes` (متن ۸٫۵ تا ۹٫۵، تصویر بدون متن جایگزین). با `--strict` هشدارها هم باعث خطا می‌شوند. جزئیات بیشتر: [`slide-maker/references/qa-checklist.md`](slide-maker/references/qa-checklist.md).

## روند کار

۱. **تحلیل محتوا:** هدف، مخاطب، زبان و جهت، خط داستان، جدول اعداد و ارقام، نقشهٔ اسلایدها و نیاز تصویری هر اسلاید.

۲. **پیشنهاد ۳ سبک (دروازهٔ انتخاب):** اجرای `propose_styles.py` با عنوان، زیرعنوان و نوع ارائه → خروجی `style_proposals.png`، `style_proposals.pptx` و `proposals.json`. کاربر یک جهت را انتخاب می‌کند یا ترکیب می‌خواهد («پالت گزینهٔ ۱، هیروی تیرهٔ گزینهٔ ۲»).

۳. **نوشتن `deck.json`:** مطابق `references/spec-schema.md` و بودجه‌های متن؛ سپس ساخت با `build_deck.py --validate`.

۴. **رندر و بازبینی:** رفع یافته‌های `validate_pptx.py`، خواندن ارائهٔ شبح (`inspect_pptx.py --titles`)، اجرای `render_qa.py`، خواندن برگهٔ تماس و اسلایدهای متراکم در اندازهٔ کامل، رفع سرریز و هم‌پوشانی و مشکلات ترتیب، رندر دوباره و سپس تحویل `.pptx`، برگهٔ تماس و خلاصه‌ای کوتاه همراه با اعتبار تصاویر و نکات ویرایش.

دستورهای کامل عامل در [`slide-maker/SKILL.md`](slide-maker/SKILL.md) و راهنمای تفصیلی در [`slide-maker/references/`](slide-maker/references/) است.

## چیدمان‌ها

| چیدمان | برای چه | فیلدهای کلیدی |
|---|---|---|
| `cover` | اسلاید عنوان (هیروی تیره) | `eyebrow`، `title`، `subtitle`، `meta[]`، تصویر |
| `agenda` | نقشهٔ ارائه | `items[{title, desc}]`، `no_image` |
| `section` | جداکنندهٔ بخش (هیروی تیره) | `number`، `kicker`، `title`، `desc` |
| `statement` | نقل‌قول بزرگ یا یک باور | `text`، `author`، `role`، `eyebrow` |
| `cards` | ۲ تا ۴ ایده یا ستون | `items[{icon, title, text, highlight, foot}]` |
| `features` | شبکهٔ ۴ / ۶ / ۸ قابلیت | `items[{icon, title, text}]` |
| `steps` | فرایند ۳ تا ۵ مرحله‌ای | `items[{title, text, icon}]` |
| `timeline` | ۴ تا ۵ نقطهٔ عطف | `items[{label, title, text}]` |
| `stats` | ۳ تا ۴ عدد کلیدی | `items[{value, unit, label, note, icon}]`، `note` |
| `split` | ستون متن + کارت تصویر + کارت آماری شناور | `title`، `body`، `bullets[]`، `stat`، تصویر |
| `compare` | مقایسهٔ دو گزینه با جملهٔ نتیجه | `left`، `right`، `verdict` |
| `chart` | نمودار بومی + ستون بینش | `chart{type, categories, series, …}`، `insight`، `bullets[]` |
| `table` | داده‌های ساخت‌یافته | `columns[]`، `rows[][]`، `col_widths[]`، `highlight_row`، `note` |
| `team` | ۳ تا ۴ نفر | `items[{name, role, note, photo}]` |
| `closing` | تشکر و قدم بعدی (هیروی تیره) | `eyebrow`، `title`، `subtitle`، `contacts[{icon, value}]` |

### چیدمان‌های الگویی (۱۲ افزوده)

| چیدمان | برای چه | فیلدهای کلیدی |
|---|---|---|
| `quote` | نقل‌قول مشتری / بازخورد / معرفی رهبر | `quote`، `name`، `role`، `source`، تصویر پرتره |
| `bento` | ۴ تا ۸ نکتهٔ برجسته در شبکهٔ کاشی | `items[{icon, tag, value, unit, title, text, highlight, image, cols, rows}]` |
| `matrix` | اولویت‌بندی ۲×۲ با محورها + نتیجه‌گیری | `x_axis`، `y_axis`، `items[{tag, title, text, highlight, x, y}]`، `insight` |
| `funnel` | مراحل تبدیل با نرخ‌های تبدیل | `items[{label, value, unit, highlight}]`، `insight` |
| `pyramid` | سلسله‌مراتب / پشتهٔ قابلیت، ۳ تا ۶ لایه | `items[{label, value, text, num}]`، `insight` |
| `roadmap` | برنامهٔ گانت با پیشرفت، نقاط عطف و خط امروز | `periods[]`، `today`، `items[{label, owner, start, end, progress, milestone}]` |
| `waterfall` | پل از یک عدد کل به عدد کل دیگر (با شکل‌ها) | `items[{label, value, total, label_value}]`، `y_min`، `y_max` |
| `cycle` | چرخهٔ ۴ مرحله‌ای حول یک عدد مرکزی | `center`، `items[{icon, title, text, highlight}]` |
| `gallery` | موزاییک ۱ تا ۸ تصویر/هنر با عنوان و توضیح | `items[{title, caption, tag, image or art, seed, alt}]` |
| `beforeafter` | تحول «قبل ← بعد» تصویرمحور | `before`، `after`، `verdict` |
| `kpi` | کاشی‌های داشبورد: دلتا، اسپارک‌لاین، نوار هدف | `items[{label, value, unit, delta, delta_dir, sparkline, progress, note, icon}]` |
| `cta` | گام‌های بعدی با مالک و تاریخ + نوار اقدام | `items[{title, text, owner, due, icon}]`، `action{label, note}` |

هر ۱۲ چیدمان، محتوایی‌اند (هیرو نیستند) و قرینه‌سازی RTL/LTR، رنگ‌های تم، متن جایگزین، گروه‌بندی انیمیشن مرحله‌ای و اجزای سازگار با Morph دارند. جدول فیلدها: [`slide-maker/references/spec-schema.md`](slide-maker/references/spec-schema.md)؛ یادداشت‌های ترکیب‌بندی: [`slide-maker/references/design-system.md`](slide-maker/references/design-system.md)؛ منبع پژوهش: [`slide-maker/references/slide-patterns.md`](slide-maker/references/slide-patterns.md).

هر اسلاید این فیلدها را هم می‌پذیرد: `section`، `notes`، `eyebrow`، `lede`، `image` / `art` / `seed`، `theme` (تم متفاوت فقط برای همان اسلاید)، `morph_ms`، `motion` و `morph`. فهرست کامل: [`slide-maker/references/spec-schema.md`](slide-maker/references/spec-schema.md).

## تم‌ها

| کلید | نام | اسلایدها | هنر | مناسب برای |
|---|---|---|---|---|
| `saffron-teal` | فیروزه‌ای و زعفرانی | روشن + هیروی تیره | گره‌چینی | کسب‌وکار، معرفی شرکت، گزارش سالانه |
| `midnight-gold` | شب و طلایی | تیره | حلقه‌ها | لوکس، رویداد، رونمایی پریمیوم |
| `sage-paper` | مریم‌گلی و کاغذ | روشن + هیروی تیره | موج‌ها | دانشگاهی، پژوهش، آموزش |
| `coral-editorial` | کورال تحریریه‌ای | روشن + هیروی تیره | گرادیان نرم | بازاریابی، برندینگ، استارتاپ، خلاقانه |
| `violet-future` | آیندهٔ بنفش | روشن + هیروی تیره | شبکهٔ پرسپکتیو | فناوری، هوش مصنوعی، استارتاپ، دیجیتال |
| `blue-swiss` | آبی سوئیسی | روشن + هیروی تیره | موج‌ها | مالی، مشاوره، سازمانی |
| `mono-amber` | تک‌رنگ و کهربایی | روشن + هیروی تیره | گرادیان نرم | نمونه‌کار، طراحی، معماری |
| `emerald-night` | شب زمردی | تیره | گرادیان نرم | سرمایه‌گذاری، مالی، پایداری |

هر تم مجموعهٔ کاملی از رنگ‌های معنایی دارد (`bg`، `surface`، `ink`، `primary`، `secondary`، `accent`، `hero_*`، `art_colors`) در [`slide-maker/assets/themes.json`](slide-maker/assets/themes.json). اسلایدهای هیرو همیشه از پالت تیرهٔ همان تم استفاده می‌کنند. قواعد طراحی، مقیاس تایپوگرافی و شبکه: [`slide-maker/references/design-system.md`](slide-maker/references/design-system.md).

## انیمیشن

- **انتقال‌ها:** اسلاید اول ← Fade (۷۰۰ میلی‌ثانیه)؛ اسلایدهای ۲ به بعد ← **Morph** (۹۰۰ میلی‌ثانیه، `byObject`) که به‌صورت `mc:AlternateContent` با نسخهٔ جایگزین Fade برای پاورپوینت‌های قدیمی‌تر نوشته می‌شود.
- **اشیای ماندگار Morph:** `!!mark` (مربع برند) و `!!progress` (نوار پیشرفت پایین) روی همهٔ اسلایدها وجود دارند؛ Morph آن‌ها را همراه با پیشروی ارائه جابه‌جا و تغییر اندازه می‌دهد.
- **انیمیشن‌های ورود:** هر چیدمان یک دنبالهٔ مرحله‌ای ثبت می‌کند (Float Up برای کارت‌ها و عنوان‌ها، Wipe برای خط تأکید، Zoom برای نشان‌ها و کارت آماری، Fade برای تصاویر) که به‌طور خودکار بعد از مرحلهٔ قبلی شروع می‌شود.
- **کنترل:** `"motion": false` یا `"morph": false` در `meta` یا روی یک اسلاید؛ `"morph_ms": 1200`؛ یا سوییچ‌های `--no-motion` و `--no-morph`.
- **تأیید در پاورپوینت واقعی:** مقدار `SlideShowTransition.EntryEffect` برای Morph برابر `3954` و برای Fade برابر `3849` است که `render_qa.py` از طریق COM می‌خواند.

جزئیات و روش افزودن شیء Morph دلخواه: [`slide-maker/references/motion.md`](slide-maker/references/motion.md).

## تصاویر

هر اسلاید تصویر خود را با `image`، `art` و `seed` تعیین می‌کند:

- **تصاویر خود کاربر** — `"image": {"path": "assets/photo.jpg", "alt": "تیم در حال بررسی نمونهٔ اولیه"}` (نسبت به فایل مشخصات)؛ همیشه در اولویت، بدون شبکه. برای دسترس‌پذیری، `alt` / `image_alt` را روی عکس‌های محتوایی بگذارید؛ هنر تولیدی، پس‌زمینه‌ها و آیکون‌ها خودکار تزئینی علامت می‌خورند.
- **عکس‌های دارای مجوز** — `"image": {"query": "modern office finance", "cache_key": "pitch-office", "art": "grid"}` اول Unsplash (اگر `UNSPLASH_ACCESS_KEY` تنظیم شده باشد)، بعد Openverse (بدون کلید؛ فقط CC0/PDM/CC-BY/CC-BY-SA؛ سهمیهٔ ناشناس حدود ۱۰ جستجو در روز) و بعد Wikimedia Commons را امتحان می‌کند. عکس‌ها در `assets/_cache/photos/` ذخیره می‌شوند و اعتبار آن‌ها در `deck.report.json` و یادداشت‌های آخرین اسلاید نوشته می‌شود. اگر جستجو شکست بخورد یا سهمیه تمام شود، سازنده بی‌صدا هنر تولیدی می‌سازد — ساخت هرگز به‌خاطر تصویر از کار نمی‌افتد.
- **هنر گرافیکی تولیدی** — ۶ سبک قطعی (`mesh`، `girih`، `rings`، `waves`، `blocks`، `grid`) با بذر مشخص برای هر اسلاید و رنگ‌های پالت هنری تم.
- **آیکون‌ها** — ۱۵۶ آیکون SVG از Lucide که با رنگ‌های تم رنگ‌آمیزی می‌شوند.

جزئیات و مجوزها: [`slide-maker/references/visuals.md`](slide-maker/references/visuals.md).

## فارسی و راست‌به‌چپ

با `"language": "fa"` (پیش‌فرض) ارائه سرتاسر راست‌به‌چپ می‌شود:

- شبکه و ترتیب ستون‌ها از راست خوانده می‌شود؛ اولین آیتم مشخصات، راست‌ترین کارت است.
- پاراگراف‌های فارسی راست‌چین و با `rtl="1"` برچسب‌گذاری می‌شوند؛ پاراگراف‌های فقط لاتین چپ‌چین می‌مانند.
- هر قطعهٔ متن هر دو فونت `a:latin` (Poppins) و `a:cs` (وزیرمتن) را همراه دارد تا پاورپوینت هرگز به Calibri برنگردد.
- اعداد تولیدی (شمارهٔ صفحه، شمارنده‌ها، شمارهٔ محو بخش‌ها) با ارقام فارسی نوشته می‌شوند؛ در متن از `٪`، `٫`، `؟`، `«…»` و نیم‌فاصله استفاده می‌شود و داده‌های نمودار با ارقام لاتین می‌مانند.
- در حالت راست‌به‌چپ، ترتیب دسته‌های نمودار و ستون‌های جدول معکوس می‌شود.
- متن متادیتای جلد، قرص‌های تماس اسلاید پایانی، حروف اول تیم (با حذف عناوین مثل دکتر و مهندس) و کارت آماری شناور با متن واقعی فارسی رندرشده تنظیم شده‌اند.

قواعد نگارش و جزئیات: [`slide-maker/references/persian-rtl.md`](slide-maker/references/persian-rtl.md).

## مرجع خط فرمان

| اسکریپت | کار | سوییچ‌های اصلی |
|---|---|---|
| `scripts/setup_fonts.py` | نصب وزیرمتن و Poppins همراه بسته برای کاربر جاری | — |
| `scripts/propose_styles.py` | ساخت ۳ جهت سبک + برگهٔ مقایسه | `--brief`، `--title`، `--subtitle`، `--kind`، `--themes a,b,c`، `--out-dir`، `--no-render`، `--list-kinds` |
| `scripts/build_deck.py` | ساخت `.pptx` و `.report.json` از روی مشخصات | `spec`، `-o out.pptx`، `--theme`، `--language`، `--no-motion`، `--no-morph`، `--base template.pptx`، `--validate`، `--list-themes` |
| `scripts/render_qa.py` | پاورپوینت ← PDF ← تصاویر + برگهٔ تماس + JSON بازبینی (+ بررسی ایستا) | `pptx`، `--out-dir`، `--dpi`، `--cols`، `--thumb-width`، `--no-static-check` |
| `scripts/validate_pptx.py` | بررسی ایستای OOXML + هندسه/سرریز/دسترس‌پذیری، بدون پاورپوینت | `pptx`، `--json report.json`، `--strict`، `--quiet`، `--max-list N` |
| `scripts/inspect_pptx.py` | خواندن ارائه: Markdown، ارائهٔ شبح، آمار، متن‌های نمونه، JSON | `pptx`، `--titles`، `--stats`، `--placeholders`، `--json [file]`، `--no-notes`، `--out file` |
| `scripts/edit_deck.py` | ویرایش ارائهٔ موجود بدون ساخت دوباره | `list`، `show --slide N`، `set-text`، `set-notes`، `set-fill`، `set-position`، `set-alt`، `clone`، `delete`، `move`، `hide`، `unhide`؛ `-o out.pptx`، `--no-backup` |
| `scripts/theme_audit.py` | بررسی کنتراست WCAG تم‌های همراه | `--theme key`، `--json file`، `--quiet`، `--strict` |

اسکریپت `export_pptx.ps1` را `render_qa.py` و `propose_styles.py` صدا می‌زنند و نیازی به اجرای مستقیم آن نیست.

## محدودیت‌ها

- **رندر بازبینی به پاورپوینت دسکتاپ روی ویندوز نیاز دارد.** روی سیستم‌های دیگر ساخت `.pptx` درست انجام می‌شود؛ فایل را دستی در پاورپوینت، LibreOffice یا Keynote بررسی کنید. قضاوت دربارهٔ انتقال‌های انیمیشنی در پاورپوینت ۲۰۱۹ به بالا بهتر است.
- **پشتیبانی Morph:** پاورپوینت ۲۰۱۹/۳۶۵ به بالا. نسخه‌های قدیمی‌تر Fade جایگزین را پخش می‌کنند؛ Google Slides یا Keynote ممکن است Morph را حذف کنند.
- **فونت‌ها در فایل جاسازی نمی‌شوند** و به‌صورت محلی نصب می‌شوند. روی سیستم دیگر باید وزیرمتن و Poppins نصب شود یا ممکن است متن‌ها کمی جابه‌جا شوند.
- **جستجوی عکس تلاش‌به‌مقدور است** و سهمیه دارد (Openverse ناشناس)؛ هنر تولیدی همیشه جایگزین در دسترس است.
- **۲۷ چیدمان ثابت در ابعاد ۱۶:۹** (۱۵ پایه + ۱۲ الگویی). طراحی آزاد روی بوم، نسبت ۴:۳ یا تصویرسازی اختصاصی در سازنده نیست — بعد از تحویل در پاورپوینت ویرایش کنید.
- **نمودار پراکندگی برچسب داده ندارد.** `chart.type: "scatter"` بومی و قابل‌ویرایش است و محدودهٔ محور و استایل نشانگر را می‌پذیرد، اما در OOXML نمودار `scatterChart` سطح `dLbls` ندارد؛ نقاط بی‌برچسب می‌مانند. از ستون بینش، برچسب محورها یا چیدمان `matrix` برای ربع‌های برچسب‌دار استفاده کنید.
- **محدودیت طول متن واقعی است.** کارت‌ها و عنوان‌هایی که متن خیلی بیشتری لازم دارند باید به `split`، `table`، `statement`، بولت‌های `chart` یا کارت‌های `cta` منتقل شوند، نه اینکه فونت زیر مقیاس طراحی کوچک شود.
- **پشتیبانی از قالب فقط «به ارث بردن» است، نه تبدیل.** `--base` مستر/چیدمان‌ها/تم قالب را نگه می‌دارد و اسلایدهایش را حذف می‌کند؛ رنگ‌ها و فونت‌های تم‌های خود slide-maker همچنان متن و شکل‌ها را رنگ می‌کنند و بوم به ۱۶:۹ اجبار می‌شود.
- **بررسی سرریز ایستا تقریبی است** (بر پایهٔ معیار فونت‌های همراه) — پیش‌غربال خوبی است، نه جایگزین دیدن رندر واقعی پاورپوینت.
- **`edit_deck.py` متن، یادداشت، رنگ، جای شکل، متن جایگزین و ترتیب اسلایدها را ویرایش می‌کند**؛ نمودار/جدول تازه نمی‌سازد و گروه‌بندی‌ها را بازنمی‌چیند (برای آن از مشخصات و سازنده استفاده کنید).

## ارزیابی‌ها

فایل [`slide-maker/evals/evals.json`](slide-maker/evals/evals.json) شش سناریوی آزمون با انتظارات دارد: درخواست کسب‌وکار فارسی که باید از دروازهٔ انتخاب سبک بگذرد، پیچ استارتاپ انگلیسی که عامل خودش تم را انتخاب می‌کند، تبدیل گزارش پژوهشی به ارائهٔ کنفرانسی، درخواست بازطراحی بصری همراه با انتقال نرم، ویرایش درجای یک ارائهٔ موجود (تغییر عنوان، پنهان‌کردن، تکثیر و متن جایگزین) بدون ساخت دوباره، و مرور استراتژی فارسی راست‌به‌چپ که باید از چیدمان‌های الگویی (`roadmap`، `kpi`، `matrix`، `quote`، `cta`) و نمودارهای حاشیه‌نویسی‌شدهٔ کاتالوگ ۱۰۰ الگویی استفاده کند.

## اعتبارها و مجوزها

- **وزیرمتن (Vazirmatn)** (SIL OFL 1.1) — فونت فارسی/عربی، ۶ وزن در `slide-maker/assets/fonts/` — متن مجوز کنار فونت‌هاست.
- **Poppins** (SIL OFL 1.1) — فونت لاتین، ۴ وزن.
- **آیکون‌های Lucide** (ISC) — ۱۵۶ فایل SVG در `slide-maker/assets/icons/`؛ متن مجوز در `slide-maker/assets/fonts/LICENSE-Lucide.txt`.
- ساخته‌شده با [python-pptx](https://python-pptx.readthedocs.io/)، [Pillow](https://python-pillow.org/)، [lxml](https://lxml.de/)، [resvg-py](https://pypi.org/project/resvg-py/)، [PyMuPDF](https://pymupdf.readthedocs.io/) و COM پاورپوینت دسکتاپ.
- عکس‌های نمونه (در صورت وجود) مجوز خود را در یادداشت‌های آخرین اسلاید و گزارش JSON همراه دارند.
