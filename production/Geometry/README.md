# Christmas 26 • Private review tools

Copy the Geometry directory to a fresh folder outside the public checkout. Extract Christmas26-Complete-Sources.zip alongside Geometry there. Run commands from that folder on Linux with Python 3, NumPy, Pillow, DejaVu Sans, g++, FFmpeg and ffprobe with libx264 and AAC. Scripts overwrite their own work files. No network calls, publication or approval changes. Keep original recordings separate. Use a fresh directory for each revision.

## Poster visualizers

    g++ -O3 -ffast-math Geometry/stream.cpp -o stream
    python Geometry/batch.py 1 2 11
    python Geometry/qc26.py 1 2 11

Pass any track numbers from 1 through 23. For the complete set use $(seq 1 23) as the arguments in Bash. The review videos show unchanged subjects with moving snow, spectrum bars and ribbons. Visual changes between stills are time-based. The 35 frequency bands come from the mix in 1,000-sample windows at 24 kHz. QC checks artist, title, frame count, start times, duration and five one-second waveform samples per file at 12 kHz. Do not run Python with optimization enabled because validation uses assertions. The CSV describes the delivered files, whose encoder presets vary. These checks cannot certify vocal animation.

## Gold Tree and geometric blocking

    python Geometry/blocking.py 'media/01 - jingle bell rock.mp3'
    (cd Geometry/T01 && cp '../../media/01 - jingle bell rock.mp3' song.mp3 && python map.py && bash render.sh)
    cp Geometry/Christmas26-Jingle-Bell-Rock.mp4 .
    bash Geometry/transition.sh
    python Geometry/bridges.py

The alternate Gold Tree renderer is specific to the 250.8-second recording. The skit uses the last five seconds of this render, 40 seconds of original cue animation and the first eight seconds of the T02 poster visualizer. It includes guide tones and text in place of recorded dialogue.

The geometric reasoning notebook inspired the circle within a square, root-two divisions and perturbation tests. The 24 m floor, 2.5 m tree radius, 1 m personal reach, additional 0.2 m error and ±5 degree rotations are project assumptions. Check 960 frames starting at 101 seconds. The X and Z coordinates in marks.csv are floor positions in meters. B1 through B4 represent the four Breakout Boyz without assigning uncertain vocal identities. The test rejects an intentional collision. It does not model limbs, props or camera occlusion.

StoryForge informed the setup, question, reversal and handoff in the backstage notes. Keep S14 quiet and match the drum grip across S20. These are proposed additions. The final skit performances, voice casting and character rigs remain open.


Made by Invisioned Marketing Inc. • 1vizionrecords
