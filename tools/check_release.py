"""Check one Christmas 26 master against the private release gate, offline.

The gate has six checks. Each must pass before a track is released:
  1. Catalog match: the file maps to one track in generator/manifest.json.
  2. Full length: the video duration matches the catalog duration.
  3. Video decode: the whole stream decodes with no errors.
  4. Audio stream: an AAC stereo audio stream is present.
  5. Audible sound: the mean audio level is above the minimum.
  6. SHA-256: the file digest matches the checksum row when one is known.

Usage:
  python3 tools/check_release.py MASTER.mp4 [--track N] [--sha256 HEX]

The tool reads local files only. It never uploads, downloads or writes media.
ffmpeg and ffprobe must be on PATH. A pass is a technical check only; it does
not replace the producer's rights review in RIGHTS.md.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "generator" / "manifest.json"
V2_SUMS = ROOT / "cinematics-v2" / "00-christmas26-full-concert.animated.SHA256SUMS.txt"
V1_SUMS = ROOT / "cinematics" / "00-christmas26-full-concert.SHA256SUMS.txt"
HEX = r"[0-9a-f]{64}"
DEFAULT_TOLERANCE = 2.0
DEFAULT_MIN_MEAN_DB = -50.0


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_catalog(path=MANIFEST):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return sorted(data["branches"], key=lambda b: b["n"])


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def find_track(branches, value):
    """Find one catalog track by number, slug or numbered file name."""
    text = str(value).strip()
    match = re.match(r"^(\d{1,2})[-_ ]", Path(text).name)
    if text.isdigit():
        number = int(text)
    elif match:
        number = int(match.group(1))
    else:
        for branch in branches:
            if text.lower() == branch["slug"].lower():
                return branch
        require(False, f"no catalog track for: {value}")
    for branch in branches:
        if branch["n"] == number:
            return branch
    require(False, f"no catalog track number: {number}")


def lookup_sha256(name, v2_path=V2_SUMS, v1_path=V1_SUMS):
    """Return the expected digest for a file name from the checksum manifests."""
    v2 = Path(v2_path)
    if v2.is_file():
        for row in v2.read_text(encoding="utf-8").splitlines():
            if not row.strip() or row.startswith("#"):
                continue
            match = re.fullmatch(f"({HEX})  (\\d+)  (\\S+)", row)
            if match and match.group(3) == name:
                return match.group(1), int(match.group(2))
    v1 = Path(v1_path)
    if v1.is_file():
        for row in v1.read_text(encoding="utf-8").splitlines():
            match = re.fullmatch(f"({HEX})  (\\S+)  \\((\\d+) bytes\\)", row)
            if match and match.group(2) == name:
                return match.group(1), int(match.group(3))
    return None, None


def parse_probe(text):
    """Extract the stream and duration facts from ffprobe JSON output."""
    data = json.loads(text)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    videos = [s for s in streams if s.get("codec_type") == "video"]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    try:
        duration = float(fmt["duration"])
    except (KeyError, TypeError, ValueError):
        duration = None
    return {
        "duration": duration,
        "size": int(fmt["size"]) if fmt.get("size") else None,
        "video": videos[0] if videos else None,
        "audio": audios[0] if audios else None,
    }


def parse_volume(text):
    """Read mean_volume and max_volume from ffmpeg volumedetect stderr."""
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", text)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", text)
    return (float(mean.group(1)) if mean else None,
            float(peak.group(1)) if peak else None)


def decode_errors(text):
    """Return stderr lines that report a decode or demux error."""
    bad = []
    for line in text.splitlines():
        low = line.lower()
        if "error" in low or "invalid data" in low or "corrupt" in low:
            bad.append(line.strip())
    return bad


def evaluate(track, probe, errors, mean_db, expected_sha, actual_sha,
             tolerance=DEFAULT_TOLERANCE, min_mean_db=DEFAULT_MIN_MEAN_DB):
    """Build the list of (check, ok, detail) rows for the release gate."""
    rows = []
    rows.append(("catalog match", True,
                 f"track {track['n']:02d} {track['slug']}"))
    want = float(track["duration_s"])
    got = probe.get("duration")
    ok = got is not None and abs(got - want) <= tolerance
    rows.append(("full length", ok,
                 f"{got if got is not None else 'unknown'} s, catalog {want} s"))
    video = probe.get("video")
    ok = video is not None and not errors
    if video is None:
        detail = "no video stream"
    elif errors:
        detail = f"{len(errors)} error line(s): {errors[0][:80]}"
    else:
        detail = f"{video.get('codec_name')} {video.get('width')}x{video.get('height')} clean decode"
    rows.append(("video decode", ok, detail))
    audio = probe.get("audio")
    ok = (audio is not None and audio.get("codec_name") == "aac"
          and int(audio.get("channels") or 0) == 2)
    detail = ("no audio stream" if audio is None else
              f"{audio.get('codec_name')} {audio.get('channels')} channel(s)")
    rows.append(("stereo AAC", ok, detail))
    ok = mean_db is not None and mean_db >= min_mean_db
    rows.append(("audible sound", ok,
                 f"mean {mean_db} dB (min {min_mean_db} dB)"))
    if expected_sha:
        ok = actual_sha == expected_sha
    else:
        ok = actual_sha is not None
    rows.append(("sha256 integrity", ok,
                 ("matches checksum" if expected_sha and ok else
                  "no checksum row; digest recorded" if ok else
                  "digest mismatch")))
    return rows


def run_ffprobe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        check=True, capture_output=True, text=True)
    return parse_probe(out.stdout)


def run_decode(path):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {path}: {out.stderr[-400:]}")
    return out.stderr


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("master", help="path to a local master MP4")
    parser.add_argument("--track", help="track number or slug (default: file name)")
    parser.add_argument("--sha256", help="expected sha256 hex digest")
    parser.add_argument("--tolerance", type=float, default=DEFAULT_TOLERANCE,
                        help="allowed duration difference in seconds")
    parser.add_argument("--min-mean-db", type=float, default=DEFAULT_MIN_MEAN_DB,
                        help="minimum mean audio level in dB")
    args = parser.parse_args(argv)

    path = Path(args.master)
    if not path.is_file():
        print(f"FAIL: not a file: {path}")
        return 1
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"FAIL: {tool} is not on PATH")
            return 1

    try:
        track = find_track(load_catalog(), args.track or path.name)
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1

    probe = run_ffprobe(path)
    stderr = run_decode(path)
    mean_db, max_db = parse_volume(stderr)
    digest = sha256_file(path)
    expected, _ = lookup_sha256(path.name)
    if args.sha256:
        expected = args.sha256.lower()
    errors = decode_errors(stderr)
    rows = evaluate(track, probe, errors, mean_db, expected, digest,
                    args.tolerance, args.min_mean_db)

    print(f"release gate: {path.name}")
    for name, ok, detail in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name:<18} {detail}")
    print(f"info  sha256 {digest}  bytes {path.stat().st_size}"
          + (f"  max_volume {max_db} dB" if max_db is not None else ""))
    return 0 if all(ok for _, ok, _ in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
