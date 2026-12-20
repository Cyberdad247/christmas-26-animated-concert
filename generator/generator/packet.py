"""Anya Omega organ: compiles one production packet per song
(JSON + MD) — timing, beat-map skeleton, anchor geometry, lip-sync vs
dance marks derived from lyric structure, skit slot, gate checklist.
VidMuse craft rule: song -> scenes; lip sync only on lead/chorus shots,
never wide; dance carries the rest."""
import json, re
from . import CREDIT
from .catalog import (GEN_ROOT, SONGS, SKIT_BEFORE, skit_runtime,
                      audio_path, lyrics_path, slug, act_of)
from .timing import frame_of, timecode, duration_s, mmss, beat_map
from .geometry import anchor_specs
from .router import route

CAST_COUNT = {"london_frost": 3, "vizion_wealth": 1, "resonance": 3, "tri": 3, "mr_g": 1,
              "breakout_boyz": 4, "julian_sol": 1}

def lyric_structure(n: int) -> dict:
    if n == 24 and not lyrics_path(n).exists():
        return {"sections": [], "vocal_cues": [], "lyric_lines": 0, "status": "lyrics pending"}
    text = lyrics_path(n).read_text(errors="replace")
    sections = re.findall(r"^\[(.+?)\]\s*$", text, re.M)
    vocal_cues = [s for s in sections if not re.search(
        r"intro|verse|chorus|bridge|outro|pre|hook|break|drop|instrumental",
        s, re.I)]
    lines = [l for l in text.splitlines()
             if l.strip() and not l.strip().startswith(("[", "("))]
    return {"sections": sections, "vocal_cues": vocal_cues,
            "lyric_lines": len(lines)}

def lip_sync_marks(structure: dict) -> list:
    marks = []
    for s in structure["sections"]:
        low = s.lower()
        if any(k in low for k in ("chorus", "hook")):
            marks.append({"section": s, "mode": "LIP_SYNC",
                          "why": "chorus/hook: lead + group mouths, close/medium only"})
        elif any(k in low for k in ("verse", "pre")):
            marks.append({"section": s, "mode": "LIP_SYNC_LEAD",
                          "why": "lead vocal line; ensemble dances"})
        elif any(k in low for k in ("intro", "outro", "break", "drop", "instrumental")):
            marks.append({"section": s, "mode": "DANCE_CARRIED",
                          "why": "no lead vocal: stage action / skit handoff"})
        else:
            marks.append({"section": s, "mode": "REVIEW",
                          "why": "confirm at beat-marking pass"})
    return marks

def build_packet(n: int) -> dict:
    _, title, cover, cast, mode = next(s for s in SONGS if s[0] == n)
    d = duration_s(audio_path(n))
    structure = lyric_structure(n)
    compiler, seat_state = route("compile")
    qc, qc_state = route("vision_qc")
    anchors = anchor_specs(mode, sum(CAST_COUNT[c] for c in cast))
    packet = {
        "track": n, "title": title, "cover": cover,
        "act": act_of(n)["n"], "act_title": act_of(n)["title"],
        "duration_s": round(d, 2), "duration": mmss(d),
        "headline_cast": cast, "composition": mode,
        "audio": str(audio_path(n).name), "lyrics": str(lyrics_path(n).name),
        "beat_map": beat_map(d),
        "lyric_structure": structure,
        "lip_sync_marks": lip_sync_marks(structure),
        "lip_sync_rule": "mouths 1-2 frames BEFORE phoneme; dance/drum hits ON beat; never lip-sync wide shots",
        "anchors": anchors,
        "anchor_qc": {k: qc.critique_anchor(v) for k, v in anchors.items()},
        "skit": {"id": SKIT_BEFORE[n], "runtime_s": skit_runtime(SKIT_BEFORE[n]),
                 "placement": "before number; chapter-marked skippable intro in standalone video",
                 "outro_skit": "S23" if n == 23 else None},
        "render_spec": {"master": "1920x1080", "fps": 24,
                        "vertical": "1080x1920 reframe on signature moment",
                        "thumbnail": "poster art (tracks 21-23 art pending)"},
        "compiler_note": compiler.compile_note(
            {"n": n, "title": title, "act": act_of(n)["n"],
             "duration": mmss(d), "composition": mode}),
        "seat_states": {"builder": seat_state, "vision_qc": qc_state},
        "gates": ["timing verified from audio", "anchors match locked references",
                  "lip-sync marks reviewed", "family-friendly",
                  f"credit present: {CREDIT}"],
        "credit": CREDIT,
    }
    packet["render_spec"].update(review="960x540", engine="Sculta 0.4.7",
        renderer="generator/motion/stage3d.cpp", mesh_build="generator/motion/meshes.py",
        chapter=n, thumbnail=f"artwork/{n:02d}.jpg")
    if n == 24:
        cues = json.loads((GEN_ROOT / "motion/encore.json").read_text())["sections"]
        packet["lyrics"] = lyrics_path(n).name if lyrics_path(n).exists() else None
        packet["skit"]["placement"] = "Encore after S23"
        packet["beat_map"] = [
            dict(section=label, start_s=start, end_s=end, start_tc=timecode(start),
                 end_tc=timecode(end), start_frame=frame_of(start), status="Editorial cue, alignment pending")
            for (start,label), (end,_) in zip(cues, cues[1:] + [[packet["duration_s"],"end"]])]
    out_dir = GEN_ROOT / "packets"
    out_dir.mkdir(exist_ok=True)
    stem = f"{n:02d}-{slug(title)}"
    (out_dir / f"{stem}.json").write_text(
        json.dumps(packet, indent=2, ensure_ascii=False))
    (out_dir / f"{stem}.md").write_text(packet_md(packet))
    return packet

def packet_md(p: dict) -> str:
    marks = "\n".join(f"| {m['section']} | {m['mode']} | {m['why']} |"
                      for m in p["lip_sync_marks"]) or "| (none parsed) | REVIEW | |"
    beats = "\n".join(f"| {b['section']} | {b['start_tc']} | {b['end_tc']} | {b['status']} |"
                      for b in p["beat_map"])
    return f"""# Packet {p['track']:02d} — {p['title']}

Act {p['act']} {p['act_title']} · {p['duration']} · cast: {', '.join(p['headline_cast'])}
· composition: {p['composition']} · {p['skit']['placement'] if p["track"]==24 else 'skit '+str(p['skit']['id'])}

{p['compiler_note']} Vision QC: {p['seat_states']['vision_qc']} seat, local geometry QC.

## Beat map (24fps, placeholder boundaries)
| Section | Start TC | End TC | Status |
|---|---|---|---|
{beats}

## Lip-sync vs dance marks
| Lyric section | Mode | Why |
|---|---|---|
{marks}

Rule: {p['lip_sync_rule']}.

## Anchors
Opening / chorus peak / closing specs with blocking coordinates are in the
JSON packet. Lock anchor imagery against locked cast references before
animating; generate between locked frames, never instead of them.

## Gates
{chr(10).join('- [ ] ' + g for g in p['gates'])}

**{CREDIT}**
"""
