#!/usr/bin/env python3
"""Imports the store copy and slides of the four apps into the site (run it when a store listing changes).

Reads, from the sibling iOS repos (../iOS/<repo>/docs/app-store):
- <lang>.md, section "## Descrizione": the free feature list (first CAPS heading), the PRO list, the notes about limits
  and price, and the privacy sentence (with its footnote, if any). The subscription legalese and the links are left out.
- final/iphone-1206x2622/<lang>/NN.png: every store slide, saved as assets/img/<lang>/<key>-sNN.jpg (720 px, JPEG).
- screenshots/iphone-6.9/<lang>/NN.png: two raw captures per app (SCREENS), saved as <key>-h1.jpg / -h2.jpg (750 px),
  and one for the feature section (FEATURE), saved as <key>-feature.jpg.
Writes content/apps/<key>.json. Usage: python3 scripts/sync_store.py [key ...]   (then python3 build.py);
with keys (e.g. event) only those apps are imported.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IOS = ROOT.parent / "iOS"
LANGS = ["en", "it", "de", "fr", "es", "pt-BR", "pt-PT", "nl", "sv", "da", "no", "fi", "pl", "cs", "tr"]
# The first seven are in every app; the others only where the app has a listing (docs/app-store/<lang>.md) and, for
# the images, its slides and captures. What is missing falls back to English in build.py.
BASE_LANGS = LANGS[:7]
REPOS = {"payday": "TimeToPayday", "sub": "TimeToSub", "restructure": "TimeToRestructure", "event": "TimeToEvent"}
SLIDE_WIDTH = 720  # sharp at 240 CSS px on 3x screens
# Raw app captures (no store title or background) shown in a CSS phone frame: the opening of the app page (both)
# and the home card (the first). From docs/app-store/screenshots/iphone-6.9/<lang>/NN.png.
SCREENS = {"payday": ("01", "03"), "sub": ("01", "02"), "restructure": ("01", "05"), "event": ("01", "02")}
SCREEN_WIDTH = 750
# One raw capture for the feature section after the steps (APPFEATURE in strings.py), saved as <key>-feature.jpg.
FEATURE = {"payday": "08", "sub": "07", "restructure": "07", "event": "03"}


def description(md: str) -> list[str]:
    m = re.search(r"^## Descrizione\n(.*?)(?=^## )", md, re.S | re.M)
    if not m:
        raise ValueError("no '## Descrizione' section")
    return [line.rstrip() for line in m.group(1).strip().splitlines()]


def is_heading(line: str) -> bool:
    text = line.strip()
    return bool(text) and not text.startswith("•") and text == text.upper() and len(text) <= 40 and any(c.isalpha() for c in text)


def parse(md: str) -> dict:
    lines = description(md)
    headings = [i for i, line in enumerate(lines) if is_heading(line)]
    if len(headings) < 2:
        raise ValueError("expected a features heading and a PRO heading")
    free_at, pro_at = headings[0], headings[1]
    free = [l.lstrip("• ").strip() for l in lines[free_at + 1:pro_at] if l.strip().startswith("•")]
    pro, rest = [], []
    for line in lines[pro_at + 1:]:
        if line.strip().startswith("•") and not rest:
            pro.append(line.lstrip("• ").strip())
        elif line.strip():
            rest.append(line.strip())
    # Drop the links and the subscription legalese (the paragraph before the links, "Abbonamento: …" in every language).
    rest = [p for p in rest if "http" not in p]
    legalese = next((i for i, p in enumerate(rest) if re.match(r"^[^\s:]{3,20}\s?:\s", p) and len(p) > 120), None)
    if legalese is not None:
        rest = rest[:legalese]
    # Privacy: the paragraph about the data staying on the device, plus its "* …" footnote.
    privacy_at = next(i for i in range(len(rest) - 1, -1, -1) if not rest[i].startswith("*"))
    privacy = rest[privacy_at:]
    notes = rest[:privacy_at]
    return dict(free_title=lines[free_at].strip(), free=free, pro=pro, notes=notes, privacy=privacy)


def slides(key: str, repo: str) -> dict:
    counts = {}
    for lang in LANGS:
        src = IOS / repo / "docs/app-store/final/iphone-1206x2622" / lang
        files = sorted(src.glob("[0-9][0-9].png"))
        raw = IOS / repo / "docs/app-store/screenshots/iphone-6.9" / lang
        if lang not in BASE_LANGS and not files:
            continue
        out = ROOT / "assets/img" / lang
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob(f"{key}-s[0-9][0-9].jpg"):
            old.unlink()
        for n, png in enumerate(files, 1):
            dst = out / f"{key}-s{n:02d}.jpg"
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "68", "--resampleWidth", str(SLIDE_WIDTH),
                            str(png), "--out", str(dst)], check=True, capture_output=True)
        counts[lang] = len(files)
        for n, capture in enumerate(SCREENS[key], 1):
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "70", "--resampleWidth", str(SCREEN_WIDTH),
                            str(raw / f"{capture}.png"), "--out", str(out / f"{key}-h{n}.jpg")], check=True, capture_output=True)
        if key in FEATURE:
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "70", "--resampleWidth", str(SCREEN_WIDTH),
                            str(raw / f"{FEATURE[key]}.png"), "--out", str(out / f"{key}-feature.jpg")], check=True, capture_output=True)
    return counts


def main():
    (ROOT / "content/apps").mkdir(parents=True, exist_ok=True)
    keys = sys.argv[1:] or list(REPOS)
    unknown = [k for k in keys if k not in REPOS]
    if unknown:
        sys.exit(f"unknown app: {', '.join(unknown)} (one of {', '.join(REPOS)})")
    for key in keys:
        repo = REPOS[key]
        data = {}
        for lang in LANGS:
            path = IOS / repo / "docs/app-store" / f"{lang}.md"
            if lang not in BASE_LANGS and not path.exists():
                continue
            md = path.read_text(encoding="utf-8")
            try:
                data[lang] = parse(md)
            except (ValueError, StopIteration) as e:
                sys.exit(f"{repo} {lang}: {e}")
        data["slides"] = slides(key, repo)
        (ROOT / "content/apps" / f"{key}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        it = data["it"]
        print(f"{key}: {len(it['free'])} free, {len(it['pro'])} pro, {len(it['notes'])} notes, slides {data['slides']['it']}")


if __name__ == "__main__":
    main()
