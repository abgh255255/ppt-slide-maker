# Motion: animations, Morph and transitions

python-pptx has no API for transitions or animations, so `scripts/motion.py` writes the
canonical PresentationML (`p:transition`, `p:timing`) directly into slides. Every deck
built by `Deck.build()` gets motion automatically; this file explains what is applied,
how to change it, and how to verify it in real PowerPoint.

## What every deck gets

| Slide | Transition | Entrance animations |
|---|---|---|
| 1 (cover) | Fade, 700 ms | eyebrow pill → title (Float Up) → subtitle → meta groups |
| 2..N | **Morph**, 900 ms (`byObject`) | layout-specific staggered sequence, auto-starting after the previous step |

Turn it off globally with `"motion": false` (animations) or `"morph": false`
(transitions fall back to a 500 ms Fade) in `meta`. Per slide: `"motion": false`,
`"morph": false`, `"morph_ms": 1200`.

CLI flags `--no-motion` and `--no-morph` on `build_deck.py` override the spec.

## Morph transitions

### How Morph decides what moves

Morph animates between the previous slide and the arriving slide. PowerPoint pairs
objects by **name** at the top level of the slide (not inside groups). The convention is
to prefix names with `!!`:

- `!!mark` — the brand square in the header. On every slide. Its position, size and
  colour (secondary on hero, primary on content) change between slides, so Morph glides
  and resizes it as you advance. This is the signature move.
- `!!progress` — the progress bar. Width grows on every slide from the reading-start
  edge, so Morph stretches it forward.
- Everything else has a normal name (`Title`, `CardTitle`, `Chart`, `vs-badge`, …)
  and simply enters with its entrance animation on the new slide.

The transition is attached to the **arriving** slide (the one you are moving into).

### XML emitted (Morph + Fade fallback)

```xml
<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">
  <mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">
    <p:transition xmlns:p="…/presentationml/2006/main"
                  xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main"
                  spd="slow" p14:dur="900">
      <p159:morph option="byObject"/>
    </p:transition>
  </mc:Choice>
  <mc:Fallback>
    <p:transition spd="slow"><p:fade/></p:transition>
  </mc:Fallback>
</mc:AlternateContent>
```

- `p159` is the PowerPoint 2016+ namespace that introduces `<p159:morph>`; older
  versions ignore the `Choice` and use the plain Fade in `Fallback`.
- `p14:dur` carries the real duration in ms (the `spd="slow"` attribute keeps legacy
  readers happy).
- `option`: `byObject` (default), `byWord`, `byChar` — the last two only affect text
  slides and are rarely useful. `motion.add_transition(slide, morph=True, duration_ms=900, option="byObject")`.

### Adding your own Morph objects

1. In a layout function, draw the shape on every slide where it should exist and give
   it the same `!!` name (top-level, not inside a group):
   `d.add_shape(slide.shapes, "circle", x, y, w, h, fill=…, name="!!orb")`
   Different geometry (position/size/rotation/fill) between slides is the point —
   Morph interpolates it. `motion.morph_name(shape, "orb")` sets `name="!!orb"` for you.
2. Keep the name identical on consecutive slides. If a `!!` object exists on slide A
   but not slide B, Morph simply fades it out/in.
3. Only top-level shapes pair. Shapes inside a group are animated as the group by
   entrance effects, but are not Morph-matched individually.

The built-in `!!mark` and `!!progress` are created in `Deck.chrome()`; `Deck.header()`
calls `chrome()` for content layouts, hero layouts call it directly. **Never call
`chrome()` twice on one slide** or you get duplicate marks and ambiguous pairing.

## Entrance animations

### Presets

| Name | PowerPoint preset | Look |
|---|---|---|
| `fade` | 10 | opacity fade |
| `appear` | 1 | instant |
| `wipe` | 22 (up) | wipe in from bottom |
| `wipe_right` | 22 (from left) | wipe towards the right |
| `wipe_left` | 22 (from right) | wipe towards the left |
| `float` | 42 | Float Up: rises ~8 % of slide height while fading in (the default "premium" entrance) |
| `zoom` | 53 | Zooms from a point while fading in |

Each leaf effect is wrapped as `presetClass="entr"` with a `p:set` that makes the
target visible at start, then the effect (`animEffect` and/or `anim` on `ppt_y`,
`ppt_w`, `ppt_h`). Unknown effect names fall back to `fade`.

### The tree

`tmRoot (id=1) → mainSeq (id=2) → one outer par → wrapper par (delay = computed
elapsed ms) → leaf par (presetID, presetClass="entr", nodeType="afterEffect") → effect
children`. Timing node ids are unique per slide. `p:bldP` entries are written for every
animated shape so PowerPoint lists them in the Animation Pane.

### Semantics of `after-previous` (the default)

`items` are `(shape, effect, gap_ms, duration_ms)` (or dicts with `shape`, `effect`,
`gap`, `duration`). The sequence auto-starts when the slide begins (`mainSeq` starts on
`onBegin` of slide timeline node 2, no click needed):

```
title:   starts at gap₁
item k:  starts at (start of k-1) + duration(k-1) + gap_k
```

So `gap` is the pause **after the previous item finishes** (for the first item, after
slide entry). Layouts use 60-90 ms gaps and 300-600 ms durations: the slide assembles
itself in about 1.5-2.5 s without ever making the audience wait.

### Click triggers and "with previous"

```python
from motion import add_sequence
add_sequence(slide, [(shape_a, "float", 0, 450), (shape_b, "fade", 80, 350)],
             trigger="on-click")        # each item appears on the next click
add_sequence(slide, items, trigger="with-previous", delay_ms=100)  # everything together
```

To use click triggers for a specific slide, the simplest route is to keep the layout's
`d.a(...)` calls (they feed automatic sequences) and instead edit `Deck.build()` or add
a per-slide flag that passes `trigger="on-click"` to `motion.add_sequence`. For one-off
needs, build the slide with `"motion": false` and inject your own `add_sequence(...)`
after `Deck.build()` (open the saved pptx with python-pptx, add timing to the slide,
save again).

### How layouts register motion

Inside `scripts/layouts.py` every layout calls `d.a(target, effect, gap, dur)` as it
draws. `Deck.build()` collects those calls per slide and calls
`motion.add_sequence(slide, self.anim)` before writing the transition. Targets can be
a shape, a group (`grp = d.group(slide.shapes)`), a graphic frame (chart/table), or a
list of them. Examples:

```python
d.a(tb, "float", 60, 440)     # title
d.a(grp, "float", 80, 430)    # each card group, cascading
d.a(bar, "wipe_right", 40, 320)   # accent rule
d.a(stat_group, "zoom", 90, 420)  # floating stat card
```

Order in the Animation Pane = order of `d.a` calls. Keep the reading order (eyebrow →
title → body → items), cap a slide at ~9 steps (cards are grouped so one card = one
step), and never animate more than ~0.9 s of pure delay before content starts.

## Element order and validity rules (why files open cleanly)

`<p:sld>` children must appear in schema order: `cSld`, `clrMapOvr`, `transition`,
`timing`, `extLst`. `motion.py` inserts `transition`/`timing` using
`_insert_before_timing` so the order stays valid even when both are present.
Other rules already respected by the code:

- One `p:transition` per slide; `add_transition` removes any previous one.
- `p:cTn/@id` values are unique within the slide; `p:spTgt/@spid` matches real shape ids.
- Effects target whole shapes/groups (never text ranges), so `p:bldP` is enough.
- Do not set data-label positions on doughnut charts, and do not use `p159:morph`
  without the `mc:Fallback` Fade — PowerPoint refuses files that violate either.

## Validating motion with real PowerPoint

`render_qa.py` calls `export_pptx.ps1`, which opens the deck in PowerPoint and walks
`Slide.TimeLine.MainSequence` and `SlideShowTransition`:

```bash
python scripts/render_qa.py out/deck.pptx --dpi 110
# inspect.json: per slide entry_effect, duration_ms, effects[{type, shape, trigger, duration}]
```

Expected for a deck with motion on:

- slide 1 `entry_effect = 3849` (Fade), slides 2..N `entry_effect = 3954` (Morph);
- `effect_count > 0` on every slide;
- slide `entry_effect = 0` would mean the transition XML was dropped.

`EntryEffect` 3954 is PowerPoint's own enumeration value for Morph; seeing it in the COM
report is proof the 2016+ part was parsed, not the fallback. `deck.report.json` from the
build gives the same counts without PowerPoint (`morph_transitions`, `animated_slides`,
`entrance_effects` per slide).

If `export_pptx.ps1` reports `PowerPoint could not open the file` after you touched
`motion.py`, suspect namespace prefixes, wrong child order, duplicate `cTn` ids, or a
transition placed after `timing` — see `qa-checklist.md` → Troubleshooting.

## Design guidance for motion

- Motion should explain structure: things that belong together (a card) move as one
  group; things that follow each other (steps, timeline) cascade; the accent rule
  wipes like a pen stroke.
- The persistent mark + progress bar already give continuity; entrance effects on
  content should be quick and quiet (Float Up 420-450 ms, fade 300-400 ms).
- Avoid: letter-by-letter text, bouncing, spinning, sounds, animating every icon
  separately, and slide-long delays. Presentations are read at talking speed.
- Tables, charts and images should fade/float once as a block; do not animate individual
  data points from the builder (PowerPoint's "By Series" can still be set manually).
