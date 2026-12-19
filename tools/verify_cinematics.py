"""Check the Christmas 26 Git LFS index or locally hydrated media, offline."""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "00-christmas26-full-concert"
MANIFEST = BASE + ".SHA256SUMS.txt"
PARTS = [f"{BASE}.part{i}.mp4" for i in range(1, 4)]
HEX = r"[0-9a-f]{64}"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def parse_manifest(text):
    lines = text.splitlines()
    require(len(lines) == 5, "expected two header lines and three film parts")
    total = re.fullmatch(r"# Reassemble: concatenate part1\+part2\+part3 in order -> "
                         + re.escape(BASE) + r"\.cinematic\.mp4 \((\d+) bytes\)", lines[0])
    digest = re.fullmatch(r"# original sha256: (" + HEX + ")", lines[1])
    require(total and digest, "invalid film metadata")
    parts = {}
    for name, row in zip(PARTS, lines[2:]):
        match = re.fullmatch(f"({HEX})  " + re.escape(name) + r"  \((\d+) bytes\)", row)
        require(match, f"unexpected or malformed film part: {name}")
        parts[name] = (match[1], int(match[2]))
    require(sum(size for _, size in parts.values()) == int(total[1]), "film size mismatch")
    return parts, digest[1]


def inventory(rev):
    folder = rev + ":cinematics/"
    names = git("ls-tree", "--name-only", rev + ":cinematics").splitlines()
    tracks = sorted(n for n in names if re.fullmatch(r"\d\d-[\w-]+\.cinematic\.mp4", n))
    require([n[:2] for n in tracks] == [f"{i:02}" for i in range(1, 24)],
            "expected exactly one cinematic for each track 01–23")
    parts, digest = parse_manifest(git("show", folder + MANIFEST))
    entries = {}
    for name in PARTS + tracks:
        obj = folder + name
        require(int(git("cat-file", "-s", obj)) < 1024, f"expected LFS pointer: {name}")
        pointer = git("show", obj).splitlines()
        require(len(pointer) == 3 and pointer[0] == "version https://git-lfs.github.com/spec/v1"
                and re.fullmatch("oid sha256:" + HEX, pointer[1])
                and re.fullmatch(r"size [1-9]\d*", pointer[2]), f"invalid pointer: {name}")
        entries[name] = (pointer[1].split(":")[1], int(pointer[2].split()[1]))
        if name in parts:
            require(entries[name] == parts[name], f"pointer disagrees with manifest: {name}")
    return entries, digest


def verify_files(directory, entries, expected, film_only=False):
    combined = hashlib.sha256()
    for name in PARTS + ([] if film_only else sorted(set(entries) - set(PARTS))):
        path = directory / name
        digest, size = entries[name]
        require(not path.is_symlink() and path.is_file(), f"missing or linked file: {name}")
        require(path.stat().st_size == size, f"wrong size or unhydrated LFS pointer: {name}")
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(block)
                if name in PARTS:
                    combined.update(block)
        require(h.hexdigest() == digest, f"digest mismatch: {name}")
    require(combined.hexdigest() == expected, "combined film digest mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media", type=Path, help="directory of actual LFS video files")
    parser.add_argument("--film-only", action="store_true", help="skip individual track payloads")
    args = parser.parse_args()
    if args.film_only and not args.media:
        parser.error("--film-only requires --media")
    rev = git("rev-parse", "HEAD").strip()
    print("Revision", rev)
    entries, digest = inventory(rev)
    print("PASS index: 23 track pointers, 3 film pointers and matching part manifest")
    if args.media:
        verify_files(args.media, entries, digest, args.film_only)
        print("PASS bytes: film parts and combined film" +
              (" (track bytes skipped)" if args.film_only else " and 23 tracks"))
    else:
        print("NOT RUN: media bytes (supply --media); no LFS downloads performed")
    print("NOT RUN: decoding, creative review, lip sync and approval")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"FAIL: {error}")
