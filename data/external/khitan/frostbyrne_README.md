# khitan-graphemes

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25011778.svg)](https://doi.org/10.5281/zenodo.25011778)

**Khitan small script: a grapheme's distribution predicts the sound class of its value.** Validated by leave-one-out against Kane 2009 readings with permutation nulls; balanced accuracy 0.60–0.74, all p ≤ 0.002. This repository also contains **pre-registered predictions** for 21 graphemes Kane left unread, and a machine-readable corpus of all 8 Unicode Khitan texts on Wikisource (3,883 words, 9,846 graphemes; CC BY-SA 4.0).

**v2: a reading-proposal engine with calibrated accuracy.** Ranking Kane's whole inventory fails: it is at chance, p = 0.38, and this is reported as a negative. A class-filtered grapheme-alternation rule gets the vowel nucleus right about 65% of the time (null 12%), the onset about 40% (null 16%), and the exact value about 11% (null 0.5%), all in leave-one-out. It yields 8 testable proposals for unread graphemes (`PROPOSED_READINGS.json`, SHA-256 `7fa746ec…`).

Write-up: **https://frostbyrne.github.io/khitan-graphemes/** · Pre-registration SHA-256: `07641e0ca2b88e8671b63748386d8c424c6a6b0d786a2503c9d24f0711a7849f`

Licences: code is MIT; `data/kss_corpus.json` is CC BY-SA 4.0 (derived from Wikisource); results are CC0.
