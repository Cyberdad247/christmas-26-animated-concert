"""Offline checks for the two static pages against generator/manifest.json."""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "generator" / "manifest.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


class TagCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.tags = set()

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        if tag == "img":
            self.images.append(dict(attrs))
        if tag == "article":
            require("tabindex" not in dict(attrs), "track card article must not be a focus stop")


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check_index(manifest):
    html = read("index.html")
    parser = TagCheck()
    parser.feed(html)
    require("credit" not in parser.tags, "unknown <credit> element in index.html")
    require("http://" not in html and "https://" not in html, "external URL in index.html")
    branches = sorted(manifest["branches"], key=lambda b: b["n"])
    cards = re.findall(r"<article class='track-card'>(.*?)</article>", html, re.S)
    require(len(cards) == len(branches),
            f"index has {len(cards)} track cards; manifest has {len(branches)}")
    for i, (card, branch) in enumerate(zip(cards, branches), 1):
        track = re.search(r"data-track='(\d+)'", card)
        require(track and int(track.group(1)) == i, f"track card {i} has a bad data-track")
        title = re.search(r"<div class='title'>(.*?)</div>", card, re.S)
        require(title and title.group(1).strip() == branch["title"],
                f"track card {i} title differs from manifest")
        duration = re.search(r"<div class='duration'>(.*?)</div>", card, re.S)
        require(duration and branch["duration"] in duration.group(1),
                f"track card {i} duration differs from manifest")
        image = re.search(r"<img class='art' src='([^']+)' alt=([\"'])(.*?)\2", card, re.S)
        require(image, f"track card {i} image markup is malformed")
        require(image.group(3).strip() != "", f"track card {i} has an empty alt")
        require((ROOT / image.group(1)).exists(), f"missing artwork {image.group(1)}")
    require(len(parser.images) == len(branches),
            f"index has {len(parser.images)} images; manifest has {len(branches)}")
    for image in parser.images:
        require(set(image) <= {"class", "src", "alt", "loading"},
                f"unexpected img attributes in index.html: {sorted(image)}")
        require(image.get("alt", "").strip() != "", "empty alt on an index image")
    print(f"PASS index.html: {len(branches)} track cards match manifest titles, durations and covers")


def check_concert(manifest):
    html = read("concert.html")
    parser = TagCheck()
    parser.feed(html)
    require("iframe" not in parser.tags, "unused iframe found in concert.html")
    require("00-christmas26-full-concert" in html,
            "concert.html does not accept the shipped film names")
    for image in parser.images:
        require(set(image) <= {"id", "alt", "src", "loading", "class"},
                f"unexpected img attributes in concert.html: {sorted(image)}")
    match = re.search(r"const T=(\[.*?\]);const grid", html, re.S)
    require(match, "track table not found in concert.html")
    tracks = json.loads(match.group(1))
    branches = sorted(manifest["branches"], key=lambda b: b["n"])
    require(len(tracks) == len(branches),
            f"concert has {len(tracks)} tracks; manifest has {len(branches)}")
    # Display-only titles the player uses where the manifest title is abbreviated.
    aliases = {
        21: ["Best 4 Him, Part 2 (Remix)"],
        22: ["Let It Fall"],
    }
    last_chapter = None
    for i, (track, branch) in enumerate(zip(tracks, branches), 1):
        require(track["n"] == i == branch["n"], f"track {i} numbering mismatch")
        bare = lambda text: re.sub(r"[^a-z0-9]+", "", text.casefold())
        allowed = [bare(branch["title"])] + [bare(a) for a in aliases.get(i, [])]
        require(any(a in bare(track["title"]) for a in allowed),
                f"concert track {i} title differs from manifest")
        require(track["dur"] == branch["duration"], f"concert track {i} duration differs from manifest")
        require((ROOT / track["preview"]).exists(), f"missing preview {track['preview']}")
        require((ROOT / track["art"]).exists(), f"missing artwork {track['art']}")
        chapter = track["chapter"]
        if i == 1:
            require(chapter == 0, "track 1 chapter must start at 0")
        else:
            require(chapter > last_chapter, f"chapter order broken at track {i}")
        last_chapter = chapter
    print(f"PASS concert.html: {len(tracks)} tracks match manifest titles, durations, covers and previews")


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    check_index(manifest)
    check_concert(manifest)
    print("NOT RUN: browser playback and visual review")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"FAIL: {error}")
