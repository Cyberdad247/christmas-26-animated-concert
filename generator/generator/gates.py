"""Quality gates: a stage does not pass until its checks are green.
Checks files, references, verified durations, packets, credit line."""
import json
from . import CREDIT
from .catalog import ROOT, GEN_ROOT, ACTS, SONGS, NO_LYRICS, audio_path, lyrics_path, slug
from .timing import all_timings
from .tree import REFERENCES

def run_gates() -> dict:
    checks = []
    def check(name, ok, detail=""):
        checks.append({"check": name, "pass": bool(ok), "detail": detail})

    t = all_timings()
    check(f"{len(SONGS)} audio files present + ffprobe durations",
          len(t["songs"]) == len(SONGS) and all(s["duration_s"] > 60 for s in t["songs"].values()),
          f"total {t['total']} ({t['total_seconds']}s)")
    check("act totals computed", len(t["acts"]) == len(ACTS),
          "; ".join(f"{a['title']} {a['duration']}" for a in t["acts"].values()))
    lyric_songs = [n for n, *_ in SONGS if n not in NO_LYRICS]
    check(f"{len(lyric_songs)} lyrics files present",
          all(lyrics_path(n).exists() for n in lyric_songs))
    missing_refs = [r for r in REFERENCES if not (ROOT / "posters" / r).exists()]
    check("locked cast references exist", not missing_refs,
          f"missing: {missing_refs}" if missing_refs else f"{len(REFERENCES)} references")
    manifest = GEN_ROOT / "manifest.json"
    check("manifest.json built", manifest.exists())
    if manifest.exists():
        m = json.loads(manifest.read_text())
        check("manifest matches catalog", m["totals"]["songs"] == len(SONGS),
              f"skits {m['totals']['skits']}, skit_seconds {m['totals']['skit_seconds']}")
        check("manifest credit line", m["credit"] == CREDIT)
    packets = sorted((GEN_ROOT / "packets").glob("*.json"))
    check(f"{len(SONGS)} packets generated", len(packets) == len(SONGS), f"found {len(packets)}")
    bad = []
    for n, title, *_ in SONGS:
        p = GEN_ROOT / "packets" / f"{n:02d}-{slug(title)}.json"
        if not p.exists():
            bad.append(f"{n:02d} missing"); continue
        d = json.loads(p.read_text())
        if d["credit"] != CREDIT or len(d["anchors"]) != 3 or not d["beat_map"]:
            bad.append(f"{n:02d} incomplete")
    check("every packet: credit + 3 anchors + beat map", not bad, "; ".join(bad))
    check("config files present",
          (GEN_ROOT / "config" / "models.yaml").exists() and
          (GEN_ROOT / "config" / "cast.yaml").exists())
    passed = sum(c["pass"] for c in checks)
    return {"passed": passed, "total": len(checks),
            "all_pass": passed == len(checks), "checks": checks}
