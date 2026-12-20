"""World Tree organ: builds manifest.json — roots (cast/style/docs),
trunk (spine + 4 acts + encore + bookends), branches including encore, leaves
(skit + 3 anchors + standalone video per song)."""
import json
from . import CREDIT
from .catalog import (ROOT, GEN_ROOT, ACTS, SONGS, SKIT_BEFORE,
                      skit_runtime, audio_path, lyrics_path, slug)
from .timing import all_timings

REFERENCES = ["tri-reference.webp", "mr-g-reference.webp",
              "julian-sol-reference.webp", "vizion-wealth-reference.webp",
              "breakout-boyz-reference.jpg", "rudolph-style-reference.webp"]

def build_manifest() -> dict:
    t = all_timings()
    songs = []
    for n, title, cover, cast, mode in SONGS:
        act = next(a for a in ACTS if n in a["tracks"])
        songs.append({
            "n": n, "title": title, "slug": slug(title), "cover": cover,
            "act": act["n"], "headline_cast": cast, "composition": mode,
            "audio": str(audio_path(n).relative_to(ROOT)),
            "lyrics": None if n == 24 and not lyrics_path(n).exists() else str(lyrics_path(n).relative_to(ROOT)),
            "duration_s": t["songs"][n]["duration_s"],
            "duration": t["songs"][n]["duration"],
            "leaves": {
                "skit_before": SKIT_BEFORE[n],
                "skit_runtime_s": skit_runtime(SKIT_BEFORE[n]),
                "anchors": ["opening", "chorus_peak", "closing"],
                "standalone_video": f"concert/numbers/{n:02d}-{slug(title)}.mp4",
                "packet": f"generator/packets/{n:02d}-{slug(title)}.json",
            },
        })
    skit_total = sum(skit_runtime(f"S{i}") for i in range(24))
    manifest = {
        "title": "Christmas 26 — Animated Concert",
        "spine": "dreams don't come true… visions do",
        "credit": CREDIT,
        "roots": {
            "cast_config": "generator/config/cast.yaml",
            "references": [f"posters/{r}" for r in REFERENCES],
            "design_docs": ["CONCERT-DESIGN.md", "animation-concepts.md",
                            "LIVING-GENERATOR.md", "generator/ARCHITECTURE.md"],
            "notebook": "Christmas 26 — Animated Concert (NotebookLM, living mirror)",
        },
        "trunk": {
            "bookends": {"opening": "cinematic realistic cast entrances -> transform into Vizionville (~2:00)",
                         "finale": "bows in realistic hall + credits wrap (~2:30)"},
            "acts": [{"n": a["n"], "title": a["title"], "tracks": a["tracks"],
                      "function": a["function"],
                      "music_seconds": t["acts"][a["n"]]["seconds"],
                      "music": t["acts"][a["n"]]["duration"]} for a in ACTS],
        },
        "branches": songs,
        "totals": {"songs": len(songs), "music_seconds": t["total_seconds"],
                   "music": t["total"], "skits": 24, "skit_seconds": skit_total,
                   "film_estimate": "music + skits + bookends and encore"},
    }
    out = GEN_ROOT / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    return manifest
