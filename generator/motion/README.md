# Motion Edition • London Frost

The World Tree catalog feeds timing, packet generation, the 24-track manifest and stage preparation. Track 24 is an encore after S23. It has eleven editorial cues. Gating still requires the lyric file and human sign-off. The renderer uses spectral energy for mouth movement. The performers are provisional 2D rigs with three-dimensional ornaments.

## Rebuild the encore

Use a separate clean checkout on Linux with Node 22, npm, Python 3.11+, NumPy, SciPy, Pillow, g++, libcairo.so.2 and FFmpeg with libx264.

1. Place the original recording at `audio/24 - This Christmas.mp3` in the repository root. Keep it outside Git. Copy the original Complete Sources references directory and the Motion kit fonts directory into `generator/motion/`. The two fonts are Montserrat_700Bold.ttf and PlayfairDisplay_400Regular_Italic.ttf.
2. In `generator/`, run `python3 -m generator.cli packet 24`. With all masters present, run `python3 -m generator.cli build-tree` to refresh measured times. MP3 container times may differ slightly between encodings. Run `python3 -m generator.cli gates` to inspect missing production inputs.
3. Run `bash motion/build.sh` from `generator/`. The build uses [Sculta](https://github.com/wrong-nebula/sculta) 0.4.7 via its locked GPL-3.0-or-later npm CLI dependency. Strict mesh evaluation emits OBJ for the renderer and GLB for reuse. The projection in frost.hpp expects the supplied beveled box topology. Sculta itself is not bundled in the website.
4. Inspect `motion/out/24-This-Christmas.mp4` and `motion/work/24.qc`. The full decode and seven audio samples check delivery integrity. They do not verify lip sync. Original act results come from the prior Motion exports. The Sculta scene is enabled for track 24 only.

## Deployment

From the repository root run `node tools/build-static.mjs` in a clean workspace. Vercel serves dist only. The static player accepts local numbered MP4s and retains them in browser memory until the page closes. The original media, generator code and review copies stay out of the deployment.
