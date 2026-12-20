"""Song catalog: the concert branches of the World Tree. Source of truth for
track order, acts, skit attachment, headline cast. Titles keep exact
capitalization from the Suno playlist / CONCERT-DESIGN.md."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # ~/workspace/christmas-26
GEN_ROOT = Path(__file__).resolve().parents[1]      # .../christmas-26/generator

ACTS = [
    {"n": 1, "title": "Arrival", "tracks": list(range(1, 7)),
     "function": "The town assembles; Gold Tree lit."},
    {"n": 2, "title": "Hearts", "tracks": list(range(7, 13)),
     "function": "Indoors: warmth, outsider leads, queens' love songs, heartbreak-and-healing."},
    {"n": 3, "title": "The Long Night", "tracks": list(range(13, 18)),
     "function": "Midnight ball, the still center (15), the rebuild."},
    {"n": 4, "title": "Dawn", "tracks": list(range(18, 24)),
     "function": "Generosity at sunrise, wonder, faith, homecoming. Every chair filled."},
]

# n, title, cover, headline cast keys, composition mode
SONGS = [
    (1, "jingle bell rock", False, ["resonance", "breakout_boyz"], "symmetry"),
    (2, "silver", False, ["julian_sol"], "asymmetry"),
    (3, "coming to town", False, ["resonance"], "symmetry"),
    (4, "mr.grinch", False, ["mr_g"], "asymmetry"),
    (5, "Santa Claus", False, ["resonance", "tri"], "symmetry"),
    (6, "jingle bells", False, ["breakout_boyz", "resonance"], "symmetry"),
    (7, "gilded winter", False, ["julian_sol"], "asymmetry"),
    (8, "Rudolph red nose", False, ["resonance"], "asymmetry"),
    (9, "Only You Under My Tree", False, ["tri"], "symmetry"),
    (10, "Gettin' Nuttin' For Christmas (Remix)", True, ["mr_g"], "asymmetry"),
    (11, "Only You Under My Tree (Remix)", True, ["tri"], "symmetry"),
    (12, "Last December", False, ["breakout_boyz", "tri"], "symmetry"),
    (13, "last Christmas", False, ["tri", "mr_g"], "symmetry"),
    (14, "North Pole Bounce (Remix)", True, ["mr_g", "breakout_boyz"], "asymmetry"),
    (15, "alone December", False, ["julian_sol"], "asymmetry"),
    (16, "Dancing around the tree", False, ["julian_sol", "breakout_boyz"], "symmetry"),
    (17, "most wonderful time", False, ["julian_sol", "resonance"], "symmetry"),
    (18, "Joy to the World", False, ["mr_g", "tri", "julian_sol"], "symmetry"),
    (19, "what's this", False, ["julian_sol"], "asymmetry"),
    (20, "best for him", False, ["vizion_wealth"], "symmetry"),
    (21, "best 4 him prt.2 (Remix)", True, ["vizion_wealth", "resonance"], "symmetry"),
    (22, "let it falll", False, ["julian_sol"], "asymmetry"),
    (23, "please get here", False, ["resonance", "vizion_wealth"], "symmetry"),
    (24, "This Christmas", True, ["london_frost"], "symmetry"),
]

ACTS.append({"n": 5, "title": "Encore", "tracks": [24], "function": "London Frost joins after the four original acts."})

# Skit attached BEFORE each track (CONCERT-DESIGN §6.4/§6.6); S23 is outro.
SKIT_BEFORE = {n: f"S{n-1}" for n in range(1, 24)}
SKIT_BEFORE[24] = None
NO_LYRICS = {24}  # London Frost encore has no lyric sheet yet
SKIT_RUNTIME = {"S0": 90, "S6": 120, "S12": 120, "S17": 150, "S23": 120}
def skit_runtime(skit: str) -> int:
    if skit is None: return 0
    return SKIT_RUNTIME.get(skit, 50 if skit in
        {"S3", "S9", "S11", "S14", "S19", "S22"} else 40)

def act_of(n: int) -> dict:
    return next(a for a in ACTS if n in a["tracks"])

def audio_path(n: int) -> Path:
    hits = sorted((ROOT / "audio").glob(f"{n:02d} - *.mp3"))
    return hits[0] if hits else ROOT / "audio" / f"{n:02d} - MISSING.mp3"

def lyrics_path(n: int) -> Path:
    hits = sorted((ROOT / "lyrics").glob(f"{n:02d}-*.txt"))
    return hits[0] if hits else ROOT / "lyrics" / f"{n:02d}-MISSING.txt"

def slug(title: str) -> str:
    keep = [c.lower() if c.isalnum() else "-" for c in title]
    return "-".join(p for p in "".join(keep).split("-") if p)
