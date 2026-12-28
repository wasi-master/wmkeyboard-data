#!/usr/bin/env python3
"""tl_full_v2: Filipino counted from sentences, with the English taken out.

tl_full counted Tagalog Wikipedia: `ako` (I) stood at 185, a hair over `High`
at 172, `ikaw` under `Dutch`, and the tail was film and song titles in English.
A swipe or a correction in Filipino therefore read English names (app issue
#1996). The next-word packs were counted from sentences, the Leipzig corpora
and Tatoeba, and hold the words people say to each other, so:

  - a word's count is what the pairs hold it in, added to tl_full's own;
  - titles of several words go: the app reads words, and offered whole titles;
  - a word that is commoner in English than here goes unless the sentences hold
    it, and one they do hold is counted by the sentences alone; the everyday
    English words (`the`, `of`, `for`) go whatever the sentences quote;
  - spellings that differ only in a capital are one word, in its commoner case,
    so `Ang` and `ang` stop competing.

Usage: build_tl_full_v2.py
"""
import gzip
import re
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
WORD = re.compile(r"^[A-Za-zÑñÁÉÍÓÚÀÈÌÒÙÂÊÎÔÛáéíóúàèìòùâêîôû]+(?:['’-][A-Za-zÑñáéíóúàèìòùâêîôû]+)*$")
# English is asked this deep; past it the words are names both languages write.
ENGLISH_RANK = 60_000
# Down to here a word a tenth as common as in English is English being quoted.
EVERYDAY_RANK = 5_000
# Sentences of the example corpora about one person.
NAMES = {"tom", "mary", "john"}


def rows(path):
    for line in gzip.open(path, "rt", encoding="utf-8"):
        if line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[-1].isdigit():
            yield parts[:-1], int(parts[-1])


def sentences():
    """How often each word was seen in the sentence corpora, read off the pairs."""
    total = Counter()
    for pack in ("tl/tl_bigrams.txt.gz", "fil/fil_bigrams.txt.gz"):
        left, right = Counter(), Counter()
        for words, n in rows(DATA / pack):
            if len(words) == 2:
                left[words[0].lower()] += n
                right[words[1].lower()] += n
        for word in left.keys() | right.keys():
            total[word] += max(left[word], right[word])
    return total


def main():
    english, everyday = {}, set()
    for i, (words, n) in enumerate(rows(DATA / "en/en_full.txt.gz")):
        if i >= ENGLISH_RANK:
            break
        if len(words) == 1:
            english.setdefault(words[0].lower(), n)
            if i < EVERYDAY_RANK:
                everyday.add(words[0].lower())
    english_total = sum(english.values())

    cased = defaultdict(Counter)
    for words, n in rows(DATA / "tl/tl_full.txt.gz"):
        if len(words) == 1 and WORD.match(words[0]):
            cased[words[0].lower()][words[0]] += n
    said = sentences()
    said_total = sum(said.values())
    listed_total = sum(sum(c.values()) for c in cased.values())

    out = {}
    dropped = 0
    for word in cased.keys() | said.keys():
        if not WORD.match(word) or len(word) == 1 and word not in ("a", "o"):
            continue
        listed = sum(cased[word].values())
        spoken = said[word]
        share = (listed + spoken) / (listed_total + said_total)
        if word in english and share < 2 * english[word] / english_total:
            quoted = word in everyday and share < 0.1 * english[word] / english_total
            if (spoken < 40 or quoted) and word not in NAMES:
                dropped += 1
                continue
            listed = 0
        count = listed + (spoken if word not in NAMES else spoken // 50)
        if count < 2:
            continue
        # Pairs are lower-cased, so a word they alone hold stays that way.
        spelling = cased[word].most_common(1)[0][0] if cased[word] else word
        if spelling != word and cased[word][word] * 3 >= cased[word][spelling]:
            spelling = word
        out[spelling] = count
    target = DATA / "tl/tl_full_v2.txt.gz"
    with gzip.GzipFile(target, "wb", mtime=0) as raw:
        for word, n in sorted(out.items(), key=lambda kv: (-kv[1], kv[0])):
            raw.write(f"{word} {n}\n".encode())
    print(f"{len(out)} words, {dropped} English dropped, {target.stat().st_size} bytes")


main()
