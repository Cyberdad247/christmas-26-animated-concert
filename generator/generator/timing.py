"""Timing organ: durations from the audio files, never the listing.
Beat-map skeleton at 24fps; section boundaries are placeholders to be
locked by forced alignment / human marking before animation."""
import subprocess
from .catalog import SONGS, ACTS, audio_path

FPS = 24

def duration_s(path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())

def mmss(seconds: float) -> str:
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"

def frame_of(seconds: float) -> int:
    return int(round(seconds * FPS))

def timecode(seconds: float) -> str:
    f = frame_of(seconds)
    s, fr = divmod(f, FPS)
    m, sec = divmod(s, 60)
    return f"{m:02d}:{sec:02d}:{fr:02d}"

# Section skeleton as fractions of duration (placeholder until beat-marked).
SECTIONS = [("intro", 0.00), ("verse", 0.10), ("chorus", 0.32),
            ("verse2", 0.48), ("chorus2", 0.64), ("bridge", 0.80),
            ("final_chorus", 0.88), ("outro", 0.97)]

def beat_map(duration: float) -> list:
    rows = []
    for i, (name, frac) in enumerate(SECTIONS):
        start = duration * frac
        end = duration * (SECTIONS[i + 1][1] if i + 1 < len(SECTIONS) else 1.0)
        rows.append({"section": name, "start_s": round(start, 2),
                     "end_s": round(end, 2), "start_tc": timecode(start),
                     "end_tc": timecode(end), "start_frame": frame_of(start),
                     "status": "PLACEHOLDER — lock by beat marking"})
    return rows

def all_timings() -> dict:
    songs = {}
    for n, title, *_ in SONGS:
        d = duration_s(audio_path(n))
        songs[n] = {"title": title, "duration_s": round(d, 2),
                    "duration": mmss(d), "frames_24fps": frame_of(d)}
    acts = {}
    for a in ACTS:
        total = sum(songs[n]["duration_s"] for n in a["tracks"])
        acts[a["n"]] = {"title": a["title"], "seconds": round(total, 2),
                        "duration": mmss(total)}
    total = sum(s["duration_s"] for s in songs.values())
    return {"songs": songs, "acts": acts,
            "total_seconds": round(total, 2), "total": mmss(total)}
