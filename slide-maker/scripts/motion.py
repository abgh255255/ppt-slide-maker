#!/usr/bin/env python3
"""Motion for PowerPoint decks: Morph transitions + automatic entrance choreography.

python-pptx does not expose transitions or animations, so this module writes canonical
OOXML (DrawingML / PresentationML) directly into slide parts.

Design contract
---------------
* Morph is attached to the ARRIVING slide and interpolates any two shapes that share the
  same top-level name beginning with ``!!`` (e.g. ``!!focus``, ``!!orb``, ``!!title``).
  Use :func:`morph_name` on both shapes. See Microsoft's Morph tips for the naming rule.
* ``p:timing`` uses the same nesting PowerPoint itself writes for "After Previous"
  entrance rows so the Animation Pane stays editable and the deck plays without clicks.
* Element order inside ``<p:sld>`` is strict: cSld, clrMapOvr, transition, timing, extLst.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from lxml import etree
from pptx.oxml.ns import qn

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"

P = f"{{{P_NS}}}"
MC = f"{{{MC_NS}}}"


@dataclass(frozen=True)
class Effect:
    """One entrance effect definition."""

    preset_id: int
    preset_subtype: int
    kind: str                    # fade | float | wipe | zoom | appear
    filter: str | None = None
    direction: str = "up"        # for wipe / float


EFFECTS: dict[str, Effect] = {
    "fade": Effect(10, 0, "fade", "fade"),
    "appear": Effect(1, 0, "appear", None),
    # Float Up: rise + fade. PowerPoint writes this as preset 42 with normalized y motion.
    "float": Effect(42, 0, "float", "fade"),
    # Wipe Up: like text lines or bars growing upward.
    "wipe": Effect(22, 1, "wipe", "wipe(up)"),
    "wipe_right": Effect(22, 2, "wipe", "wipe(right)"),
    "wipe_left": Effect(22, 8, "wipe", "wipe(left)"),
    # Zoom (object): scale from 0 + fade, preset 53 / subtype 16.
    "zoom": Effect(53, 16, "zoom", "fade"),
}


def _frag(xml: str) -> etree._Element:
    return etree.fromstring(xml)


def morph_name(shape, key: str) -> str:
    """Name a top-level shape so Morph matches it 1:1 across adjacent slides."""
    clean = key[2:] if key.startswith("!!") else key
    shape.name = "!!" + clean
    return shape.name


def _remove_existing_transition(sld: etree._Element) -> None:
    for child in list(sld):
        if child.tag == P + "transition":
            sld.remove(child)
        elif child.tag == MC + "AlternateContent":
            if child.find(".//" + P + "transition") is not None:
                sld.remove(child)


def _insert_before_timing(sld: etree._Element, element: etree._Element) -> None:
    timing = sld.find(P + "timing")
    ext = sld.find(P + "extLst")
    if timing is not None:
        timing.addprevious(element)
    elif ext is not None:
        ext.addprevious(element)
    else:
        sld.append(element)


def add_transition(
    slide,
    kind: str = "fade",
    duration_ms: int = 600,
    morph: bool = False,
    option: str = "byObject",
) -> None:
    """Attach a transition to *slide* (which is the slide being transitioned INTO).

    kind: ``fade`` (default) or ``morph``. ``morph=True`` emits AlternateContent with a
    fade fallback for PowerPoint versions without Morph support.
    """
    if morph or kind == "morph":
        option = option if option in ("byObject", "byWord", "byChar") else "byObject"
        xml = (
            f'<mc:AlternateContent xmlns:mc="{MC_NS}">'
            f'<mc:Choice xmlns:p159="{P159_NS}" Requires="p159">'
            f'<p:transition xmlns:p="{P_NS}" xmlns:p14="{P14_NS}" spd="slow" p14:dur="{int(duration_ms)}">'
            f'<p159:morph option="{option}"/>'
            f'</p:transition>'
            f'</mc:Choice>'
            f'<mc:Fallback>'
            f'<p:transition xmlns:p="{P_NS}" spd="slow"><p:fade/></p:transition>'
            f'</mc:Fallback>'
            f'</mc:AlternateContent>'
        )
    else:
        xml = (
            f'<p:transition xmlns:p="{P_NS}" xmlns:p14="{P14_NS}" spd="med" p14:dur="{int(duration_ms)}">'
            f'<p:fade/></p:transition>'
        )
    sld = slide._element
    _remove_existing_transition(sld)
    _insert_before_timing(sld, _frag(xml))


def _set_visible(shape_id: int, cid: int) -> str:
    return (
        f'<p:set><p:cBhvr><p:cTn id="{cid}" dur="1" fill="hold">'
        f'<p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
        f'<p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>'
        f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
        f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>'
    )


def _fade(shape_id: int, cid: int, dur: int) -> str:
    return (
        f'<p:animEffect transition="in" filter="fade"><p:cBhvr>'
        f'<p:cTn id="{cid}" dur="{dur}"/>'
        f'<p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>'
        f'</p:cBhvr></p:animEffect>'
    )


def _effect_body(effect: Effect, shape_id: int, dur: int, next_id: int) -> tuple[str, int]:
    """Return (XML children of the effect cTn, next free cTn id)."""
    parts = [_set_visible(shape_id, next_id)]
    next_id += 1
    if effect.kind == "appear":
        return "".join(parts), next_id
    if effect.kind == "fade":
        parts.append(_fade(shape_id, next_id, dur))
        next_id += 1
    elif effect.kind == "float":
        # Start 8% below the final position and fade in while moving to ppt_y.
        parts.append(_fade(shape_id, next_id, dur))
        next_id += 1
        parts.append(
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{next_id}" dur="{dur}" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>'
            f'<p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+.08"/></p:val></p:tav>'
            f'<p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim>'
        )
        next_id += 1
    elif effect.kind == "wipe":
        parts.append(
            f'<p:animEffect transition="in" filter="{effect.filter}"><p:cBhvr>'
            f'<p:cTn id="{next_id}" dur="{dur}"/>'
            f'<p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>'
            f'</p:cBhvr></p:animEffect>'
        )
        next_id += 1
    elif effect.kind == "zoom":
        for attr in ("ppt_w", "ppt_h"):
            parts.append(
                f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{next_id}" dur="{dur}" fill="hold"/>'
                f'<p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl>'
                f'<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:tavLst><p:tav tm="0"><p:val><p:fltVal val="0"/></p:val></p:tav>'
                f'<p:tav tm="100000"><p:val><p:strVal val="#{attr}"/></p:val></p:tav></p:tavLst></p:anim>'
            )
            next_id += 1
        parts.append(_fade(shape_id, next_id, dur))
        next_id += 1
    return "".join(parts), next_id


def _as_item(item) -> tuple[int, str, int, int]:
    """Normalize (shape|id, effect, gap_ms, duration_ms) or mapping."""
    if isinstance(item, Mapping):
        shape = item["shape"]
        effect = item.get("effect", "fade")
        gap = int(item.get("gap", item.get("gap_ms", 0)))
        dur = int(item.get("duration", item.get("duration_ms", 450)))
    else:
        seq = list(item)
        shape = seq[0]
        effect = seq[1] if len(seq) > 1 else "fade"
        gap = int(seq[2]) if len(seq) > 2 else 0
        dur = int(seq[3]) if len(seq) > 3 else 450
    sid = int(shape) if isinstance(shape, int) else int(shape.shape_id)
    effect = effect if effect in EFFECTS else "fade"
    return sid, effect, gap, max(50, dur)


def add_sequence(slide, items: Iterable, trigger: str = "after-previous", delay_ms: int = 0) -> None:
    """Choreograph automatic entrance effects on *slide*.

    items: iterable of ``(shape_or_id, effect, gap_ms, duration_ms)`` or dicts with keys
    ``shape``, ``effect``, ``gap``, ``duration``. ``gap`` is the pause after the previous
    item finishes (for the first item it is measured from slide entry).

    trigger: ``after-previous`` (default, plays by itself on slide entry),
             ``with-previous`` (all start together), ``on-click`` (presenter clicks).
    """
    normalized = [_as_item(i) for i in items]
    if not normalized:
        return

    nid = 3
    bld: list[int] = []

    def wrapper(shape_id: int, effect_name: str, gap: int, dur: int) -> tuple[str, int]:
        nonlocal nid
        eff = EFFECTS[effect_name]
        wrapper_id = nid
        leaf_id = nid + 1
        nid += 2
        body, nid2 = _effect_body(eff, shape_id, dur, nid)
        nid = nid2
        xml = (
            f'<p:par><p:cTn id="{wrapper_id}" fill="hold">'
            f'<p:stCondLst><p:cond delay="{gap}"/></p:stCondLst><p:childTnLst>'
            f'<p:par><p:cTn id="{leaf_id}" presetID="{eff.preset_id}" presetClass="entr" '
            f'presetSubtype="{eff.preset_subtype}" fill="hold" nodeType="afterEffect">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst>'
            f'</p:cTn></p:par>'
            f'</p:childTnLst></p:cTn></p:par>'
        )
        bld.append(shape_id)
        return xml, wrapper_id

    if trigger == "on-click":
        steps = []
        for shape_id, effect_name, _gap, dur in normalized:
            eff = EFFECTS[effect_name]
            w_id, i_id, leaf_id = nid, nid + 1, nid + 2
            nid += 3
            body, nid = _effect_body(eff, shape_id, dur, nid)
            steps.append(
                f'<p:par><p:cTn id="{w_id}" fill="hold">'
                f'<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
                f'<p:par><p:cTn id="{i_id}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst><p:par><p:cTn id="{leaf_id}" presetID="{eff.preset_id}" presetClass="entr" '
                f'presetSubtype="{eff.preset_subtype}" fill="hold" nodeType="clickEffect">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst>'
                f'</p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
                f'</p:childTnLst></p:cTn></p:par>'
            )
            bld.append(shape_id)
        inner = "".join(steps)
        outer_start = '<p:cond delay="0"/>'
    elif trigger == "with-previous":
        w = nid
        nid += 1
        inner_steps = []
        for shape_id, effect_name, _gap, dur in normalized:
            eff = EFFECTS[effect_name]
            leaf_id = nid
            nid += 1
            body, nid = _effect_body(eff, shape_id, dur, nid)
            inner_steps.append(
                f'<p:par><p:cTn id="{leaf_id}" presetID="{eff.preset_id}" presetClass="entr" '
                f'presetSubtype="{eff.preset_subtype}" fill="hold" nodeType="withEffect">'
                f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst>'
                f'</p:cTn></p:par>'
            )
            bld.append(shape_id)
        inner = (
            f'<p:par><p:cTn id="{w}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst>{"".join(inner_steps)}</p:childTnLst></p:cTn></p:par>'
        )
        outer_start = '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
    else:  # after-previous (default)
        outer_id = nid
        nid += 1
        elapsed = int(delay_ms)
        prev_dur = 0
        steps = []
        for idx, (shape_id, effect_name, gap, dur) in enumerate(normalized):
            if idx == 0:
                elapsed = int(delay_ms) + gap
            else:
                elapsed += prev_dur + gap
            xml, _ = wrapper(shape_id, effect_name, elapsed, dur)
            steps.append(xml)
            prev_dur = dur
        inner = "".join(steps)
        outer_start = '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'

    bld_xml = "".join(f'<p:bldP spid="{sid}" grpId="0"/>' for sid in dict.fromkeys(bld))
    timing_xml = (
        f'<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par>'
        f'<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
        f'<p:seq concurrent="1" nextAc="seek">'
        f'<p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'<p:par><p:cTn id="{nid}" fill="hold"><p:stCondLst>{outer_start}</p:stCondLst>'
        f'<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>'
        f'</p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
        f'<p:bldLst>{bld_xml}</p:bldLst></p:timing>'
    )
    sld = slide._element
    for old in sld.findall(P + "timing"):
        sld.remove(old)
    _insert_before_timing(sld, _frag(timing_xml))


def count_motion(slide) -> dict:
    """Lightweight inspection helper used by verify.py."""
    sld = slide._element
    xml = etree.tostring(sld, encoding="unicode")
    trans = sld.find(P + "transition")
    ac = next((c for c in sld if c.tag == MC + "AlternateContent" and c.find(".//" + P + "transition") is not None), None)
    morph = "p159:morph" in xml or "morph" in xml.lower() and "AlternateContent" in xml
    anims = sld.findall(".//" + P + "animEffect")
    return {
        "has_transition": trans is not None or ac is not None,
        "is_morph": bool(morph),
        "has_timing": sld.find(P + "timing") is not None,
        "entrance_effects": len(anims),
    }
