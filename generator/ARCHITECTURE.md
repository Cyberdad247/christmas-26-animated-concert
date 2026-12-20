# Christmas 26 — Living Generator Architecture

The full generator for the Christmas 26 animated concert: working local
code (`generator/` package, Python 3 stdlib only, offline) plus the
NotebookLM notebook **"Christmas 26 — Animated Concert"** as living
mirror. Local files are the record; the notebook is where packets,
anchor maps, and Studio imagery accumulate so the system that generates
song 24 has learned from songs 1–23.

Design sources: `../CONCERT-DESIGN.md` (concert bible, skits, cinematic
bookends amendment), `../LIVING-GENERATOR.md` (organ definitions),
`../animation-concepts.md`, skill `animated_concert_production`.

**Made by Invisioned Marketing Inc.**

## 1. World Tree structure

| Layer | Contents | Where |
|---|---|---|
| Roots | Locked cast bible, house style, reference images, design docs | `config/cast.yaml`, `../posters/*-reference.*`, design MDs |
| Trunk | Spine — "dreams don't come true… visions do" — four acts, an encore, cinematic realistic bookends | `manifest.json` trunk; Act I Arrival 1–6, II Hearts 7–12, III The Long Night 13–17, IV Dawn 18–23, V Encore 24 |
| Branches | 24 songs, exact titles/capitalization, covers flagged (10, 11, 14, 21, 24) | `generator/catalog.py`, `manifest.json` branches |
| Leaves | Per song: skit slot (S0–S23; the encore has no skit), 3 anchor frames, production packet, standalone video | `packets/`, `../concert/numbers/` (release) |

Growth is branching, never replacement: no generated output may
contradict the roots (cast locks, spine, credit line).

## 2. The five organs

1. **World Tree — structure.** `tree.py` builds `manifest.json` from the
   catalog + verified timings; every leaf traces to a root.
2. **Anya Omega — sovereign compiler + handoff router.** `packet.py`
   compiles each song's production packet (timing → beat map → anchor
   geometry → lip-sync marks → skit slot → render spec → gates) and
   `gates.py` enforces stage handoffs: a stage does not pass until its
   checks are green.
3. **Merlin_Omega — architect.** Owns shot systems, stage
   transformations, and the cinematic realistic bookends (opening
   entrances → transform into Vizionville; finale bows in the realistic
   hall). Encoded as camera families + anchor rules in `geometry.py`
   and the bookend spec in the manifest trunk.
4. **Geometric reasoning — the math, replacing brute force.**
   `geometry.py`: golden-ratio anchor points (0.382/0.618), rule of
   thirds, symmetry (choir/cathedral) vs asymmetry (Mr. G chaos,
   intimate beats), blocking coordinates for 1–12 performers with
   ratio spacing and computed stagger, camera angle families with fixed
   focal lengths. Motion paths lock to the beat map so dance/drum hits
   land on downbeats at 24fps.
5. **VidMuse production craft — song-to-scenes method.** Packet format
   follows it: break the song into scenes/sections, mark where lip sync
   carries (lead lines, choruses, call-and-response; close/medium only,
   never wide) vs where dance/stage action carries, pacing and quality
   standards per standalone video. Principles extracted live from the
   "Mastering AI Music Video Production with VidMuse" notebook refine
   the packet format when that extraction lands.

Supporting organs: `timing.py` (durations from ffprobe on the actual
audio, never the listing; 24fps timecode; beat-map skeleton) and
`router.py` (model seats, §3).

## 3. Model seats — honest status

The user directed building with **Codex Astra 6.4** and **Gemini 4
Neon**. They are architected as named seats behind `router.py`
(intended route: Bifrost gateway, OpenAI-compatible). **Neither seat is
live today, and this codebase makes no network calls to them.** Every
routed task resolves to a deterministic local fallback and reports the
seat status, so the pipeline runs end-to-end offline and a seat can be
wired later without changing callers.

| Seat | Role | Intended route | Status | Fallback now | What unblocks it |
|---|---|---|---|---|---|
| Codex Astra 6.4 | Builder/compiler: packet compilation, code, shot-system design, storyboard text | Bifrost (OpenAI-compatible) | **BLOCKED** — gpt-6-astra was reachable only via an AgentRouter token whose client-fingerprint gate blocked production use; rolled back 2026-10-29/30; no spoofed identity | `LocalTemplateCompiler` (deterministic packet text) | A legitimate Astra/Codex endpoint + user-provided credential via secure vault, user approval (iron gate), then a router adapter |
| Gemini 4 Neon | Multimodal: anchor-image critique, storyboard vision checks, lip-sync QC | Bifrost (OpenAI-compatible) | **UNVERIFIED** — historical Gemini route was gemini-3.8-flash via Bifrost; no verified "Gemini 4 Neon" endpoint in our records; none invented here | `LocalGeometryQC` (numeric composition QC) | User confirms exact model id + route and provides credential via secure vault, then a router adapter |
| Pepper | Orchestrator: runs the loop, gates, assisted notebook sync, reporting | This agent seat | **LIVE** | — | — |

Config: `config/models.yaml`. `python3 -m generator.cli status` prints
seat states. No API keys or endpoints are stored in this tree.

## 4. Data flow + generation loop (per song)

```
audio/*.mp3 ──ffprobe──> timing.py ──> beat map (24fps skeleton)
lyrics/*.txt ──parse───> packet.py ──> lip-sync vs dance marks
catalog.py ────────────> tree.py ────> manifest.json (World Tree)
geometry.py ───────────> anchor specs (opening / chorus peak / closing)
router.py ─────────────> compile note + anchor QC (local fallbacks)
                              │
                              v
              packets/NN-<slug>.json + .md  (Anya packet)
                              │
              gates.py ──> gate-report.json (10 checks)
                              │
        assisted upload ──> NotebookLM notebook (living mirror)
                              │
        anchor imagery -> animation -> lip-sync pass -> assembly
        (external render tools; user-approved, user-paid where paid)
```

Loop: **compile** (Anya) → **geometry pass** (Merlin + math) →
**storyboard** (shots on beat map, skit attached) → **generate**
(anchors first against locked references, then animation, then
lip-sync on marked shots) → **gate** → **feed back** (packet/anchors/
notes return to the notebook as sources). Pilot order: mr.grinch (4),
Rudolph red nose (8), what's this (19). Bookend anchors lock before
Act I.

## 5. Quality gates

`gates.py` (all must pass; report in `gate-report.json`): 24 audio
files with ffprobe durations; act totals; 23 lyrics files; locked cast
references exist; manifest built with 24 branches + credit; 24 packets;
every packet carries credit + 3 anchors + beat map; configs present.
The encore (track 24) has no lyric sheet yet, so 23 lyric files are
expected by `gates.py`.
Human/model gates layered on top at production time: anchor vs
reference consistency, mouths 1–2 frames before phoneme, dance hits on
beat, family-friendly, credit on every asset.

## 6. Notebook sync (living mirror)

NotebookLM Access v2 governs: **assisted browser sessions only**
(user-present 2SV), no runtime NotebookLM dependency, no cookie
clients. Sync is one-way local → notebook per production step: upload
packet MDs / anchor maps as sources or saved notes, generate Studio
infographic/slide-deck anchor imagery, pull conclusions back into local
files (the record). Re-upload design docs after amendments. The
notebook already holds all 24 songs, design docs, and the 75-poster
book; anchor-map, timing/lip-sync, and living-generator-protocol notes
are being added in assisted sessions.

## 7. Bookends + release outputs

Cinematic realistic opening (~2:00: real hall, cast entrances as real
performers, Vizion Wealth anime last, transform into Vizionville on
track 1's downbeat) and finale (~2:30: bows in the realistic hall,
credits over S23 wrap party). Numbers/skits stay house animated style;
Vizion Wealth anime throughout. Standalone videos carry a 3-second
realistic sting.

Outputs: full concert film (~2:03 with skits + bookends, plus the encore), 24 standalone
videos (skit intro chapter-marked + title card + number + end card,
1920×1080 master, 1080×1920 verticals), "Backstage in Vizionville"
skits film/playlist, poster thumbnails. Playlist order = concert
order, Private-first. Every asset: **Made by Invisioned Marketing Inc.**

## 8. File layout

```
generator/
  ARCHITECTURE.md  README.md  manifest.json  gate-report.json
  config/   models.yaml  cast.yaml
  generator/  catalog.py tree.py timing.py geometry.py
              packet.py gates.py router.py cli.py
  packets/  01-jingle-bell-rock.json/.md … 24-this-christmas.json/.md
```
