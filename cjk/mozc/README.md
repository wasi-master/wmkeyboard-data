# Mozc dictionaries, and zenz

`mozc-<version>.data` is Mozc's own system dictionary (`mozc.data`: the
dictionary, connection costs, segmenter, suggestion filter and the rest of
Mozc's data set), for WM Keyboard's optional Mozc engine for Japanese. The
keyboard downloads it as a CJK pack and checks it against the SHA-256 pinned
in `MozcData.kt`.

It is built, not edited: `native/mozc-jni/build.sh --data DIR` in the
keyboard's repository builds it from Mozc's sources at the release the
keyboard's `libwmmozc.so` is built from (target
`//data_manager/oss:mozc_dataset_for_oss`). The file's format belongs to that
release, so a Mozc update publishes a new file under a new name and the old
one stays for the app versions that pin it.

| File | Mozc release | Bytes | SHA-256 |
|---|---|---|---|
| `mozc-3.34.6239.data` | 3.34.6239 (`76887c679e1e4f156102e4bc62ea9cf9174678a3`) | 18,887,704 | `879a0132f03e4c5ee0ad0ca0f30b486f2e125ec82d7d9b86e0c3177d34b83ef9` |
| `mozc-3.35.6354.data` | 3.35.6354 (`0136c35782536cb43d710575c311cd4185982738`) | 19,001,738 | `7a47a2b3958baeb0796345aec2c3f380b1d783d6fa399c8a0c358a197bee6046` |
| `mozc-3.35.6354-wm1.data` | the same, with collocations and a suggestion filter added | 19,913,255 | `d1ffda9ee4b838c21b46f6e50c4f51afee85e49e5e66c61175f3f3b7df39cb39` |
| `mozc-3.35.6354-wm1-extended.data` | the same as `-wm1`, with about two million more words | 51,136,831 | `ea51a8a80186719abfbc59075e4e2f101ea2690238c6104bda4f2eadd2f1a1c4` |

Its sources are Mozc's `src/data` (IPAdic, ICOT, the Okinawa dictionary, and
Google's additions) and the Japanese usage dictionary Mozc pins. Their
notices, with those of the library, the additions and zenz, are in
`LICENSE_mozc.txt`.

## The additions (`-wm1`)

Open-source Mozc ships placeholders for its collocations and suggestion
filter, and leaves out the words Google mined from the web.
`native/mozc-jni/extras/build_extras.py` in the keyboard's repository makes
openly licensed replacements and packs them into one archive, which
`build.sh --data` builds both `-wm1` dictionaries from. The "Mozc
dictionaries" workflow ran all of it on GitHub Actions and checked the result
([run 46259937633](https://github.com/wasi-master/wmkeyboard/actions/runs/46259937633)).

| File | Bytes | SHA-256 |
|---|---|---|
| `mozc-extras-20261129.tar.xz` | 20,149,384 | `f62eadd54477fddea35d1d733a146397428f8584abbabba0c90d380346965014` |

- **Collocations:** 223,477 pairs of phrases seen three or more times in the
  Leipzig Corpora Collection's `jpn-jp_web_2020_1M` (CC BY 4.0), plus Mozc's
  own sample pairs.
- **Suggestion filter:** 233 words, from inappropriate-words-ja (MIT) and
  Mozc's own placeholder, without the words that have an ordinary or medical
  use.
- **Extended words:** 2,019,325 words from the Mozc UT dictionaries jawiki
  (CC BY-SA 4.0), SudachiDict (Apache-2.0, with UniDic and NEologd notices),
  NEologd (Apache-2.0), EDICT2 (CC BY-SA 4.0) and place names (public
  domain). The GPL dictionaries SKK-JISYO and alt-cannadic are not used, nor
  is personal-names, which gives no source for its names.

Material taken from CC BY-SA sources stays under CC BY-SA 4.0 in the extended
dictionary and in the archive. `SOURCES.tsv` in the archive lists every
downloaded input with its URL, SHA-256 and licence.

## zenz

`zenz-v3.2-xsmall-Q5_K_M-wm1.gguf` is
[zenz-v3.2-xsmall](https://huggingface.co/Miwa-Keita/zenz-v3.2-xsmall-gguf)
by Keita Miwa, CC BY-SA 4.0, from revision
`42cab8392a3727d1cf80932cf2275b7d523fbb9f`. The keyboard's "Neural
conversion" setting runs it.

Two header fields are changed so upstream llama.cpp can load it and stop at
the end of a conversion. The pre-tokenizer's name becomes `gpt-2`, and the end
token becomes 3, `</s>`. The weights are unchanged. The script is
`native/mozc-jni/extras/zenz_pretokenizer.py`, and the modified file is under
CC BY-SA 4.0 too.

| File | Bytes | SHA-256 |
|---|---|---|
| `zenz-v3.2-xsmall-Q5_K_M-wm1.gguf` | 20,970,272 | `ab18e7ab8a22959435b0f83e4f1cad6f452b84ef38a98362ee0f41f107a8f713` |
