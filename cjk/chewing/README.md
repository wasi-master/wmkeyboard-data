# Chewing dictionary

`chewing-<release>.dat` is the system dictionary of WM Keyboard's optional
Chewing engine for Zhuyin (libchewing): libchewing-data's single characters
(`dict/chewing/word.csv`) and phrases (`dict/chewing/tsi.csv`) in libchewing's
binary trie format, both in one file. The keyboard downloads it as a CJK pack
and checks it against the SHA-256 pinned in `ChewingData.kt`.

It is built, not edited: `native/chewing-jni/build.sh --data DIR` in the
keyboard's repository fetches libchewing-data at the pinned release, checks
its commit, and compiles it with the crate's `chewing-dictc`. The output
depends only on the sources, so the same release always gives the same bytes.
The trie format is libchewing's, read by the `chewing` crate version the
keyboard's `libwmchewing.so` is built from; a new release of either publishes
a new file under a new name, and the old one stays for the app versions that
pin it.

| File | libchewing-data release | Bytes | SHA-256 |
|---|---|---|---|
| `chewing-2026.3.22.dat` | v2026.3.22 (`c44e81aef24b06f1509f19e1be54c99812d0c43f`) | 4,507,083 | `cd00aea1eadaaeab55ea8a080e0c3c4ea3b7f3f10733feb351b6eb15103ebf20` |

libchewing-data is LGPL-2.1-or-later, Copyright (c) libchewing Core Team;
the licence text is `../LICENSE_chewing.txt`.
