#!/usr/bin/env python3
"""ru_aosp_v2: AOSP's Russian list with the words of spoken Russian lifted.

The same fix build_de_aosp_v2.py made for German. AOSP counted written text, so
the words people type to each other all day sit tens of thousands of places down:
`привет` at 81 (rank 72,065), `спасибо` 89, `ладно` 76, against `пример` 128.
On the app's scale that puts `привет` 3.8 nats behind `пример` and 1.9 behind
`примет`, more than a clean stroke's detour to the в costs them, so a carefully
drawn `привет` glided as `пример` (Play reviews of 0.6.5). The counted list
(data/ru/ru_full.txt.gz, from subtitles) has `привет` at rank 99, so the same
two rules as German:

  - a word the counted list holds at least 20,000 times and 16 times over AOSP's
    figure goes to the geometric mean of the two;
  - a lower-case Cyrillic word AOSP lacks at 5,000 or more goes in at a quarter
    of its count, unless it is under three letters, offensive, subtitle noise
    (OCR slips, names lower-cased) or a word AOSP spells with ё (`еще` for
    `ещё`: one stroke, and the list's spelling stays the one offered).

One-letter words keep AOSP's figures: it rates `я`, `в` and `с` low on purpose,
and a glide never draws one.

Usage: build_ru_aosp_v2.py
"""
import gzip
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data" / "ru"
TOP_LOG2 = 28.0  # AospScores in the app
STEPS = 8.59
CYRILLIC = re.compile(r"^[а-яё]+(?:-[а-яё]+)*$")
NOISE = {"ёто", "теб", "врн", "рэй", "кэтрин"}


def count(f):
    return 2 ** (TOP_LOG2 + (f - 255) / STEPS)


def score(n):
    return max(0, min(255, round(255 + STEPS * (math.log2(n) - TOP_LOG2))))


def main():
    header, aosp = [], {}
    for line in gzip.open(ROOT / "ru_aosp.txt.gz", "rt", encoding="utf-8"):
        if line.startswith("#"):
            header.append(line)
        elif line.strip():
            word, f = line.rsplit(None, 1)
            aosp[word] = int(f)
    counted = {}
    for line in gzip.open(ROOT / "ru_full.txt.gz", "rt", encoding="utf-8"):
        parts = line.split()
        if len(parts) == 2 and not line.startswith("#"):
            counted.setdefault(parts[0], int(parts[1]))
    offensive = {
        line.strip().lower()
        for line in gzip.open(ROOT / "ru_offensive.txt.gz", "rt", encoding="utf-8")
    }
    written = {}
    for word in aosp:
        written.setdefault(word.lower(), word)
    yo_folded = {word.replace("ё", "е") for word in written if "ё" in word}
    out = dict(aosp)
    lifted = added = 0
    for word, n in counted.items():
        own = written.get(word)
        if own is not None:
            if len(word) >= 2 and n >= 20_000 and n > 16 * count(aosp[own]):
                out[own] = max(aosp[own], score(math.sqrt(count(aosp[own]) * n)))
                lifted += 1
        elif (
            n >= 5_000 and len(word) >= 3 and CYRILLIC.match(word)
            and word not in offensive and word not in NOISE and word not in yo_folded
        ):
            out[word] = score(n / 4)
            added += 1
    target = ROOT / "ru_aosp_v2.txt.gz"
    with gzip.GzipFile(target, "wb", mtime=0) as raw:
        for line in header:
            raw.write(line.encode())
        raw.write(b"# Spoken Russian lifted from ru_full (FrequencyWords, MIT): scripts/build_ru_aosp_v2.py\n")
        for word, f in sorted(out.items(), key=lambda kv: (-kv[1], kv[0])):
            raw.write(f"{word} {f}\n".encode())
    print(f"{len(out)} words, {lifted} lifted, {added} added, {target.stat().st_size} bytes")


main()
