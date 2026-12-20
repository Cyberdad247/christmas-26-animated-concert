"""Offline unit tests for tools/check_release.py (no ffmpeg needed)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_release as r  # noqa: E402


def probe(video=True, audio=True, duration=250.8):
    return {
        "duration": duration,
        "size": 10,
        "video": {"codec_name": "h264", "width": 1920, "height": 1080} if video else None,
        "audio": {"codec_name": "aac", "channels": 2} if audio else None,
    }


class CheckReleaseTest(unittest.TestCase):
    def setUp(self):
        self.track = {"n": 1, "slug": "jingle-bell-rock", "duration_s": 250.8}

    def test_find_track_by_number_slug_and_file_name(self):
        branches = r.load_catalog()
        self.assertEqual(r.find_track(branches, "1")["slug"], "jingle-bell-rock")
        self.assertEqual(r.find_track(branches, "this-christmas")["n"], 24)
        self.assertEqual(
            r.find_track(branches, "02-silver.animated.mp4")["n"], 2)
        with self.assertRaisesRegex(ValueError, "no catalog track"):
            r.find_track(branches, "25")

    def test_parse_probe(self):
        data = {
            "streams": [
                {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080},
                {"codec_type": "audio", "codec_name": "aac", "channels": 2},
            ],
            "format": {"duration": "250.8", "size": "36706542"},
        }
        got = r.parse_probe(json.dumps(data))
        self.assertEqual(got["duration"], 250.8)
        self.assertEqual(got["size"], 36706542)
        self.assertEqual(got["audio"]["channels"], 2)

    def test_parse_volume_and_decode_errors(self):
        text = "[Parsed_volumedetect_0] mean_volume: -14.8 dB\n" \
               "[Parsed_volumedetect_0] max_volume: -0.0 dB\n"
        self.assertEqual(r.parse_volume(text), (-14.8, -0.0))
        self.assertEqual(r.parse_volume("nothing"), (None, None))
        bad = "ok line\n[h264] Error while decoding stream\ncorrupt frame\n"
        self.assertEqual(len(r.decode_errors(bad)), 2)

    def rows(self, **kw):
        args = dict(track=self.track, probe=probe(), errors=[], mean_db=-14.8,
                    expected_sha=None, actual_sha="a" * 64)
        args.update(kw)
        return {name: ok for name, ok, _ in r.evaluate(**args)}

    def test_all_checks_pass(self):
        self.assertTrue(all(self.rows().values()))

    def test_each_failure_is_reported(self):
        self.assertFalse(self.rows(probe=probe(duration=200.0))["full length"])
        self.assertFalse(self.rows(probe=probe(video=False))["video decode"])
        self.assertFalse(self.rows(errors=["decode error"])["video decode"])
        self.assertFalse(self.rows(probe=probe(audio=False))["stereo AAC"])
        mono = probe()
        mono["audio"]["channels"] = 1
        self.assertFalse(self.rows(probe=mono)["stereo AAC"])
        self.assertFalse(self.rows(mean_db=-60.0)["audible sound"])
        self.assertFalse(self.rows(mean_db=None)["audible sound"])
        self.assertFalse(self.rows(expected_sha="b" * 64)["sha256 integrity"])

    def test_lookup_sha256_v2_and_v1_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            v2 = Path(tmp) / "v2.txt"
            v1 = Path(tmp) / "v1.txt"
            v2.write_text(f"# header\n{'a' * 64}  12  film.mp4\n")
            v1.write_text(f"{'b' * 64}  track.cinematic.mp4  (99 bytes)\n")
            self.assertEqual(r.lookup_sha256("film.mp4", v2, v1),
                             ("a" * 64, 12))
            self.assertEqual(r.lookup_sha256("track.cinematic.mp4", v2, v1),
                             ("b" * 64, 99))
            self.assertEqual(r.lookup_sha256("other.mp4", v2, v1), (None, None))


if __name__ == "__main__":
    unittest.main()
