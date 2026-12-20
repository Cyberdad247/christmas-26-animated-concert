import hashlib
import tempfile
import unittest
from pathlib import Path

import verify_cinematics as v


class VerificationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.entries = {}
        for i, name in enumerate(v.PARTS + ["01-test.cinematic.mp4"]):
            data = bytes([i])
            (self.root / name).write_bytes(data)
            self.entries[name] = (hashlib.sha256(data).hexdigest(), 1)
        self.digest = hashlib.sha256(bytes(range(3))).hexdigest()

    def verify(self, **kwargs):
        v.verify_files(self.root, self.entries, self.digest, **kwargs)

    def test_valid(self):
        self.verify()

    def test_same_size_corruption(self):
        (self.root / v.PARTS[1]).write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.verify()

    def test_combined_hash(self):
        self.digest = "0" * 64
        with self.assertRaisesRegex(ValueError, "combined"):
            self.verify()

    def test_track_scope(self):
        (self.root / "01-test.cinematic.mp4").unlink()
        self.verify(film_only=True)
        with self.assertRaisesRegex(ValueError, "missing"):
            self.verify()

    def test_pointer_instead_of_video(self):
        (self.root / v.PARTS[0]).write_text("version https://git-lfs.github.com/spec/v1")
        with self.assertRaisesRegex(ValueError, "unhydrated"):
            self.verify()

    def test_reordered_manifest(self):
        rows = (v.ROOT / "cinematics" / v.MANIFEST).read_text().splitlines()
        v.parse_manifest("\n".join(rows))
        rows[2], rows[3] = rows[3], rows[2]
        with self.assertRaisesRegex(ValueError, "unexpected"):
            v.parse_manifest("\n".join(rows))

    def test_repository_index(self):
        entries, _ = v.inventory(v.git("rev-parse", "HEAD").strip())
        self.assertEqual(len(entries), 26)

    def test_v2_manifest(self):
        text = "# header\n" + "0" * 64 + "  10  film.mp4\n" + "1" * 64 + "  20  track.mp4\n"
        entries = v.parse_manifest_v2(text)
        self.assertEqual(entries["film.mp4"], ("0" * 64, 10))
        self.assertEqual(len(entries), 2)
        with self.assertRaisesRegex(ValueError, "malformed"):
            v.parse_manifest_v2("bad row\n")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            v.parse_manifest_v2("0" * 64 + "  1  a.mp4\n" + "1" * 64 + "  1  a.mp4\n")

    def test_v2_repository_index(self):
        entries = v.inventory_v2(v.git("rev-parse", "HEAD").strip())
        self.assertEqual(len(entries), 24)
        self.assertIn(v.V2_BASE + ".mp4", entries)
        self.assertIn("23-please-get-here.animated.mp4", entries)

    def test_v2_files(self):
        folder = self.root / "v2"
        folder.mkdir()
        name = v.V2_BASE + ".mp4"
        data = b"film"
        (folder / name).write_bytes(data)
        entries = {name: (hashlib.sha256(data).hexdigest(), len(data))}
        v.verify_v2_files(folder, entries)
        v.verify_v2_files(folder, entries, film_only=True)
        (folder / name).write_bytes(b"xxxx")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            v.verify_v2_files(folder, entries)
