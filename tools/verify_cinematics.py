"""Check the Christmas 26 Git LFS video sets or locally hydrated media, offline."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = "cinematics"
BASE = "00-christmas26-full-concert"
MANIFEST = BASE + ".SHA256SUMS.txt"
PARTS = [f"{BASE}.part{i}.mp4" for i in range(1, 4)]
V2_DIR = "cinematics-v2"
V2_BASE = "00-christmas26-full-concert.animated"
V2_MANIFEST = V2_BASE + ".SHA256SUMS.txt"
HEX = r"[0-9a-f]{64}"
# The London Frost encore (the last catalog track) has artwork and a silent
# preview on the site, but no film master in either LFS set. Both film sets
# cover the original 23-track show. Derived from generator/manifest.json.
ENCORE_TRACKS = 1


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def catalog(rev):
    return json.loads(git("show", f"{rev}:generator/manifest.json"))


def film_slugs(rev):
    data = catalog(rev)
    songs = int(data["totals"]["songs"])
    limit = songs - ENCORE_TRACKS
    require(limit > 0, "catalog has no film tracks")
    branches = sorted(data["branches"], key=lambda b: b["n"])
    films = [b for b in branches if b["n"] <= limit]
    require([b["n"] for b in films] == list(range(1, limit + 1)),
            "catalog film tracks are not numbered 1..N")
    return songs, [b["slug"] for b in films]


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
    folder = rev + ":" + DIR + "/"
    names = git("ls-tree", "--name-only", rev + ":" + DIR).splitlines()
    _, slugs = film_slugs(rev)
    tracks = sorted(n for n in names if re.fullmatch(r"\d\d-[\w-]+\.cinematic\.mp4", n))
    expected = [f"{i:02d}-{slug}.cinematic.mp4" for i, slug in enumerate(slugs, 1)]
    require(tracks == expected,
            f"expected exactly one cinematic for each catalog track 01–{len(slugs):02d}")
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


def parse_manifest_v2(text):
    entries = {}
    for row in text.splitlines():
        if not row.strip() or row.startswith("#"):
            continue
        match = re.fullmatch(f"({HEX})  (\\d+)  (\\S+)", row)
        require(match, f"malformed v2 manifest row: {row[:60]}")
        require(match.group(3) not in entries, f"duplicate v2 manifest row: {match.group(3)}")
        entries[match.group(3)] = (match.group(1), int(match.group(2)))
    return entries


def inventory_v2(rev):
    folder = rev + ":" + V2_DIR + "/"
    _, slugs = film_slugs(rev)
    names = git("ls-tree", "--name-only", rev + ":" + V2_DIR).splitlines()
    expected = ([V2_MANIFEST, V2_BASE + ".mp4"]
                + [f"{i:02d}-{slug}.animated.mp4" for i, slug in enumerate(slugs, 1)])
    require(sorted(names) == sorted(expected),
            "cinematics-v2 file set does not match the catalog")
    entries = parse_manifest_v2(git("show", folder + V2_MANIFEST))
    require(list(entries) == expected[1:], "v2 manifest rows do not match catalog order")
    for name in expected[1:]:
        obj = folder + name
        require(int(git("cat-file", "-s", obj)) < 1024, f"expected LFS pointer: {name}")
        pointer = git("show", obj).splitlines()
        require(len(pointer) == 3 and pointer[0] == "version https://git-lfs.github.com/spec/v1"
                and re.fullmatch("oid sha256:" + HEX, pointer[1])
                and re.fullmatch(r"size [1-9]\d*", pointer[2]), f"invalid pointer: {name}")
        require(entries[name] == (pointer[1].split(":")[1], int(pointer[2].split()[1])),
                f"pointer disagrees with v2 manifest: {name}")
    return entries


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


def verify_v2_files(directory, entries, film_only=False):
    names = [V2_BASE + ".mp4"] if film_only else list(entries)
    for name in names:
        path = directory / name
        digest, size = entries[name]
        require(not path.is_symlink() and path.is_file(), f"missing or linked file: {name}")
        require(path.stat().st_size == size, f"wrong size or unhydrated LFS pointer: {name}")
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(block)
        require(h.hexdigest() == digest, f"digest mismatch: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media", type=Path, help="directory of actual cinematics LFS files")
    parser.add_argument("--media-v2", type=Path, help="directory of actual cinematics-v2 LFS files")
    parser.add_argument("--film-only", action="store_true", help="skip individual track payloads")
    args = parser.parse_args()
    if args.film_only and not (args.media or args.media_v2):
        parser.error("--film-only requires --media or --media-v2")
    rev = git("rev-parse", "HEAD").strip()
    print("Revision", rev)
    songs, slugs = film_slugs(rev)
    entries, digest = inventory(rev)
    print(f"PASS index: {len(slugs)} track pointers, 3 film pointers and matching part manifest")
    v2_entries = inventory_v2(rev)
    print(f"PASS index v2: {len(slugs)} animated masters, full film pointer and checksum manifest")
    print(f"NOTE: catalog has {songs} tracks; film sets cover tracks 01–{len(slugs):02d}. "
          f"The encore track {songs} is site-only and has no LFS film master.")
    if args.media:
        verify_files(args.media, entries, digest, args.film_only)
        print("PASS bytes: film parts and combined film" +
              (" (track bytes skipped)" if args.film_only else f" and {len(slugs)} tracks"))
    if args.media_v2:
        verify_v2_files(args.media_v2, v2_entries, args.film_only)
        print("PASS bytes v2: full film" +
              (" (track bytes skipped)" if args.film_only else f" and {len(slugs)} masters"))
    if not args.media and not args.media_v2:
        print("NOT RUN: media bytes (supply --media / --media-v2); no LFS downloads performed")
    print("NOT RUN: decoding, creative review, lip sync and approval")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"FAIL: {error}")
