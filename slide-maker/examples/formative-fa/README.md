# Formative assessment — golden 10-slide Persian RTL set

One content deck (formative assessment / سنجش تکوینی), three flat editorial art
directions. Each file is a complete `deck.json` with speaker notes and sources
(Black & Wiliam 1998; Sadler 1989; Hattie & Timperley 2007 — in the notes only).

| Direction | Theme | Header | Slide layouts (1 → 10) | Design score |
|---|---|---|---|---|
| الف — editorial workshop | `terracotta` | `standard` | cover, compare, manifesto, cards, cycle, features, pyramid, bento_mixed, checklist_cta, closing | 4.64 (hierarchy 4.65, composition 5.00, colour 4.08, typography 4.78, originality 4.67) |
| ب — Swiss red | `swiss-red` | `split` | cover, compare, manifesto, cards, process_strip, features, pyramid, bento, checklist_cta, closing | 4.86 (4.67 / 5.00 / 4.95 / 5.00 / 4.67) |
| ج — ink night | `ink-chartreuse` | `standard` | cover, compare, manifesto, cards, process_strip, features, pyramid, bento_mixed, checklist_cta, closing | 4.82 (4.70 / 5.00 / 4.95 / 4.78 / 4.67) |

All three pass static validation with `errors=0 warnings=0`, use the flat editorial
rules (no drop shadows, near-square radii, print art `poster` / `halftone`, highlight as
tinted surface, opt-in `solid` focal element) and were rendered in desktop PowerPoint.

Built demos live in the repository at `demos/formative-assessment-<theme>.pptx`;
contact sheets at `docs/preview-formative-<theme>.jpg`.

```bash
python scripts/build_deck.py examples/formative-fa/terracotta.json -o out/formative-terracotta.pptx --validate
python scripts/build_deck.py examples/formative-fa/swiss-red.json -o out/formative-swiss.pptx --validate
python scripts/build_deck.py examples/formative-fa/ink-chartreuse.json -o out/formative-ink.pptx --validate
python scripts/render_qa.py out/formative-terracotta.pptx --dpi 110 --cols 4 --thumb-width 560
```
