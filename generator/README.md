# Christmas 26 — Living Generator

Working local code for the animated-concert generator. Python 3 stdlib
only, fully offline, no Docker. Architecture: [ARCHITECTURE.md](ARCHITECTURE.md).

**Made by Invisioned Marketing Inc.**

## Run

```bash
cd ~/workspace/christmas-26/generator
python3 -m generator.cli build-tree   # World Tree manifest.json (24 songs)
python3 -m generator.cli packet all   # 24 production packets (JSON+MD)
python3 -m generator.cli packet 4     # one packet (mr.grinch, pilot #1)
python3 -m generator.cli gates        # quality gates -> gate-report.json
python3 -m generator.cli status       # model-seat status
```

See [Motion Edition](motion/README.md) for the optional Sculta render path. The encore follows S23 and has no extra skit. Lyrics and performance approval remain pending.

## Proven (ran 2026-12-17)

- Manifest: 23 branches, music **95:07** by ffprobe (5,707.32s; the
  Suno listing's 94:58 rounds), acts Arrival 25:44 / Hearts 24:04 /
  The Long Night 19:48 / Dawn 25:31, 24 skits = 1,420s (23:40).
- 23 packets generated, each with beat-map skeleton (24fps), lip-sync
  vs dance marks parsed from lyric structure, 3 geometric anchor specs
  with blocking coordinates, skit slot, render spec, gate checklist.
- Gates: **10/10 PASS** (`gate-report.json`).

## Pending / not claimed

- **Codex Astra 6.4 seat: BLOCKED.** Only route ever seen was an
  AgentRouter token blocked by a client-fingerprint gate; rolled back
  2026-10-29/30, no spoofed identity. Local template compiler stands in.
- **Gemini 4 Neon seat: UNVERIFIED.** No verified endpoint in our
  records (historical route: gemini-3.8-flash via Bifrost). Local
  geometry QC stands in; no vision calls are made.
- Beat-map section boundaries are placeholders until beat-marking /
  forced alignment locks them; BPM/downbeats not yet measured.
- Notebook principle extraction (Beyond Brute Force, Anya Omega, World
  Tree, VidMuse) is in flight in an assisted NotebookLM session; its
  results refine packet format/geometry rules when they land.
- Animation rendering and lip-sync generation are external tools
  (user-approved; paid tools are the user's signup/payment — no billing
  actions by the agent). Tracks 21–23 poster art still pending.
