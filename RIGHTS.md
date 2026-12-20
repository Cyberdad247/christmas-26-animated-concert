# Rights, clearances and release boundary

This file is a tracking note, not legal advice. The producer confirms each item before a public release.

## Release boundary

- Public builds serve only cover art, track text and silent seven-second previews.
- Full-length masters stay private. Do not push them to a public repository or serve them from an unauthenticated public URL.
- `cinematics/` and `cinematics-v2/` hold full masters in Git LFS. The repository must stay private while they are stored there, or the media must move to private storage.
- Local playback in `concert.html` uses files chosen by the user. Those files stay on the device and are not uploaded.
- Release one track at a time, after its technical checks and the producer's approval pass.
- Every asset carries the credit line: Made by Invisioned Marketing Inc.

## Release gate

Run `python3 tools/check_release.py <master>.mp4` on each master before release. The six checks are: catalog match, full-length duration, clean video decode, stereo AAC audio, audible sound level, SHA-256 integrity. The tool prints PASS or FAIL for each check and the file digest for the release record.

## Release line status · 2026-12-20

From the shared release thread:

- Track 01 `Jingle Bell Rock` and track 02 `Silver` have full-length masters verified with sound in the private release line (540p, 24 fps, about 101 MB each).
- Private cloud storage and authenticated Vercel playback are not set up yet. No full recording has a public upload or a public streaming link.
- Tracks 03–24 wait in concert order. Each track needs the release gate and the rights review before it goes out.
- Cinematic character refinement for track 01 is open.

## Track status

Status values: `ORIGINAL` (first-party work), `COVER` (third-party song, licence needed), `TO CONFIRM` (not recorded yet).

| # | Manifest title | Remix/cover flag | Status | Notes |
|---|---|---|---|---|
| 1 | jingle bell rock | | TO CONFIRM | Title matches a well-known song; confirm author and licence |
| 2 | silver | | TO CONFIRM | |
| 3 | coming to town | | TO CONFIRM | Title may reference a classic song; confirm |
| 4 | mr.grinch | | TO CONFIRM | Title matches a third-party character; check character rights and song rights |
| 5 | Santa Claus | | TO CONFIRM | |
| 6 | jingle bells | | TO CONFIRM | Traditional melody; confirm arrangement and recording |
| 7 | gilded winter | | TO CONFIRM | |
| 8 | Rudolph red nose | | TO CONFIRM | Title matches a third-party character; check character and song rights |
| 9 | Only You Under My Tree | | TO CONFIRM | |
| 10 | Gettin' Nuttin' For Christmas (Remix) | cover | TO CONFIRM | Confirm source song and remix licence |
| 11 | Only You Under My Tree (Remix) | cover | TO CONFIRM | Confirm source and remix licence |
| 12 | Last December | | TO CONFIRM | |
| 13 | last Christmas | | TO CONFIRM | Title matches a well-known song; confirm |
| 14 | North Pole Bounce (Remix) | cover | TO CONFIRM | Confirm source and remix licence |
| 15 | alone December | | TO CONFIRM | |
| 16 | Dancing around the tree | | TO CONFIRM | |
| 17 | most wonderful time | | TO CONFIRM | Title matches a well-known song; confirm |
| 18 | Joy to the World | | TO CONFIRM | Traditional melody; confirm arrangement and recording |
| 19 | what's this | | TO CONFIRM | Title matches a third-party song; confirm |
| 20 | best for him | | TO CONFIRM | |
| 21 | best 4 him prt.2 (Remix) | cover | TO CONFIRM | Confirm source and remix licence |
| 22 | let it falll | | TO CONFIRM | |
| 23 | please get here | | TO CONFIRM | |
| 24 | This Christmas | cover | TO CONFIRM | London Frost encore; confirm source and licence |

## Other items to confirm

- **Audio provenance:** who generated or recorded each master, and what the tool terms allow for commercial release.
- **Artwork and imagery:** who made each cover, keyframe and render, and what the tool terms allow.
- **Style and lookalike references:** the design docs cite third-party studios and characters as style anchors. Confirm the final characters and designs do not copy protected works.
- **Cast and likeness:** confirm that names and characters are first-party or cleared.
- **Public site domain:** `christmas-26-animated-concert.vercel.app` serves the public preview build only.
