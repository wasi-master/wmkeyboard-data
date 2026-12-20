#!/usr/bin/env python3
"""
Build data/ks/ks_latn.txt.gz, Kashmiri written in the Latin alphabet, from
the Kaeshir Dictionary's collected words (MIT):
https://github.com/izan-majeed/kaeshir-dictionary-data

    python3 scripts/import_kaeshir_ks_latn.py path/to/kashmiri/data/collected-words.json

collected-words.json gives each English headword its Kashmiri meanings in the
Latin letters people type in chats ("Cha:la:k, La:iki-ka:r, K:əbil") and a
Kashmiri example sentence in the same letters. Both are counted. The other
two files of the repo (Grierson's dictionary and the audio dictionary) write
Kashmiri in scholarly letters (ā, ι, ʰ, ḍ) that nobody types, so they are
left out.

The spelling is folded to the plain letters of the keyboard: the colon that
marks a long vowel goes, ə becomes a, and parts in brackets, such as the
gender mark "(m.)", are dropped. Each word's count is how often it appears,
plus one, so the app's noise cut (a count under 2) keeps every word.
"""

import collections
import gzip
import json
import os
import re
import sys
import unicodedata

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "ks", "ks_latn.txt.gz")

FOLD = str.maketrans({"ə": "a", "Ə": "a", "æ": "a", "é": "e", "ī": "i", "ñ": "n", "’": "'", "‘": "'"})
WORD = re.compile(r"[a-z]+(?:'[a-z]+)*")


def words(text):
    if not text or text.strip() in ("", "-"):
        return []
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\([^)]*\)", " ", text)
    text = text.translate(FOLD).lower()
    text = re.sub(r"[:~`]", "", text)
    return [w for w in WORD.findall(text) if len(w) > 1]


def main(path):
    with open(path, encoding="utf-8") as f:
        entries = json.load(f)
    counts = collections.Counter()
    for entry in entries:
        for field in ("englishMeaning", "kashmiriExample"):
            counts.update(words(entry.get(field)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    with gzip.open(OUT, "wt", encoding="utf-8") as out:
        for word, count in ranked:
            out.write(f"{word} {count + 1}\n")
    print(f"{OUT}: {len(ranked)} words")


if __name__ == "__main__":
    main(sys.argv[1])
