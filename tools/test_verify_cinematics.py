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
