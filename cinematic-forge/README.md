# Camelot Cinematic Forge Ω v1.0 — local extension
Run `python forge/run.py` with Python 3.11+, eSpeak and FFmpeg installed. No network is used by this runner. `--scene S00` runs a single job. SQLite records status; input and output hashes permit verified reuse. Draft voices are intentionally not approved character identities. The 24 existing short chapter slots are preserved; these are performance cues, not the full design's 23:40 skits. S23 retains the previous cut's placement before London Frost. The original film is not modified.

Sculta: existing seven OBJ/GLB meshes and pinned generator are included in the local distribution. Run the original mesh script from generator/motion after installing its pinned npm dependency. Blender import adapter: `blender -b -P forge/blender_import.py` (not tested; Blender unavailable). Rigging, facial shapes, Rhubarb/WhisperX, Kokoro/Piper, OTIO, Redis and deployment remain future integrations. The envelope JSON is not phoneme timing. G4/G5 remain pending. Original renderer source retained for reference; its original media and font dependencies are not bundled.

Local package output: 24 mono 48 kHz draft dialogue WAVs, frame-based envelopes, voice passports, source-hashed job manifests, SQLite queue, per-scene receipts. All existing music and film assets stay untouched. Credit: Made by Invisioned Marketing Inc.

Repository integration is incremental: this documentation does not imply that the complete local package has been uploaded. Private media and generated output are excluded.
