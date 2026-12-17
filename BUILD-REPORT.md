# Build Report — Christmas 26 Least-Resource Concert Site

## What Was Built

- **`site/index.html`** — One self-contained static HTML file (inline CSS + vanilla JS, no frameworks, no CDN, no webfonts). 16.8 KB, well under the 120 KB target. Works from `file://` and any static host.
- **`site/artwork/`** — 23 cover JPEG images copied from `artwork/` workspace. Images are lazy-loaded via `<img>` tags with `src` attribute.
- **Audio** — Not copied into `site/`. Audio paths reference `../audio/NN - title.mp3` (127 MB stays out; host can mount, YouTube carries video versions). Shared `<audio>` element with `preload="none"`. Player degrades gracefully: if audio cannot play, a clear message displays.
- **YouTube** — Each track card has a `youtube` field (empty string for now). If set, card shows a "Watch" link directing to the YouTube video. Playlist section notes Private-first rollout.
- **Cast section** — Resonance (Sir Jide, Sir Tayo, Dame Ife + Wakandan touch), TRI queens Ruby/Emerald/Gold, Mr. G, Breakout Boyz, Sir Julian Sol, Vizion Wealth (anime). Signature colors as accents.
- **Living generator section** — Five organs + gates G0-G5, one line each.
- **Footer** — Credit line, Private-first note.

## Act Boundaries

- I Arrival (tracks 1–6): 25:44
- II Hearts (tracks 7–12): 24:04
- III The Long Night (tracks 13–17): 19:48
- IV Dawn (tracks 18–23): 25:31

## Verification Results

- 23 track cards present with exact titles and durations from packets/manifest
- No invented durations or titles
- No `http://` or `https://` asset references (except youtube field values, all empty)
- All 23 artwork JPEGs present in `site/artwork/`
- HTML size: 16.8 KB (target: < 120 KB)
- Family-friendly, accessible: buttons are `<element>`, alt text on art, works without JS
- Graceful audio degradation when audio files are absent

## Deployment

- Drop `site/` directory to any static file host (Netlify, Vercel, Cloudflare Pages, GitHub Pages, etc.)
- No build step required — the site is a single HTML file with inline CSS/JS
- Audio references (`../audio/NN - title.mp3`) expect an `/audio/` directory at the site root parent level
- YouTube links plug in via the `youtube` field per track; when set, the "Watch" link appears on the track card

## Rules Compliance

- Family-friendly: exact song titles/capitalization from packets
- No external requests at runtime — all assets are inline or local
- No tracking
- Accessible without JS: all content readable, alt text present
- Credit present: "Made by Invisioned Marketing Inc."