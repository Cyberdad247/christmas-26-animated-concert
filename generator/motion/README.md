# Christmas 26 · Sculta concert

The first four acts lead into a London Frost encore. The new film combines 24 music videos, 24 brief scored backstage dialogue cards and an end credit. Timing is in frames at 24 fps. The original film concept with longer live-action bookends and voiced skits remains a separate production goal.

## How the renderer works

The generator assigns every song a renderer, mesh builder, cover and chapter. The locked npm CLI for [Sculta](https://github.com/wrong-nebula/sculta) 0.4.7 runs in strict mode to export seven meshes as OBJ and GLB. It is a separate GPL-3.0-or-later tool, excluded from the static site. The software rasterizer reads the OBJ meshes, transforms the articulated head, shoulders, arms, hands, torso, legs and props, and resolves occlusion with a depth buffer. A shared clock drives weight shifts, elbow and knee articulation, mouth opening, camera movement and rotating stage lights. The system uses music energy for the mouth movement. It does not infer words. Background projections and excerpts from prior pilots are 2D. The arm and leg movement cycles repeat.

## Rebuild

Use a fresh Linux checkout with 18 GB free, Node.js 22, npm, Python 3.11 or later, Pillow, NumPy, SciPy, GNU g++ and FFmpeg with ffprobe, libx264 and libvpx. Keep private inputs outside version control.

1. Copy the 23 original MP3s from the Complete Sources media directory to audio/ at repository root. Add the encore as audio/24 - This Christmas.mp3. Retain the numbered filenames.
2. Place Christmas26-Bifrost.mp4, mr.grinch pilot.mp4, Rudolph red nose pilot.mp4 and what's this pilot.mp4 at repository root.
3. Copy the Complete Sources references and art directories and the Motion Edition fonts into generator/motion/. The supplied production kit includes the fonts and packets.
4. Run bash generator/motion/build.sh. This creates meshes, cues, stage plates, interludes, full song videos in out/, split archives, previews and two chaptered films. The process runs one song at a time. The original encore workflow is preserved in legacy-encore.sh.
5. Use python3 generator/motion/test_pipeline.py to check the packet and chapter contract. Run node tools/build-static.mjs from the repository root for a web-only build. The static build copies only the two pages, covers and approved silent excerpts. Local files play through browser object URLs.

## Quality checks

Each song must decode without errors. Its frame count, video packet timestamps, A/V duration, full audio correlation and seven sampled windows are checked before the next render. The assembly step aligns decoded master audio to the nearest output frame with trailing silence. It verifies the compressed archives against individual checksums. inspect_film.py decodes the assembled movie and compares three windows per song against the original PCM. These checks cover technical delivery. Review character likeness, mouth shapes, dialogue and rights separately.
