# Experiment 13: Open-Access Corpus Expansion (`corpus_v3_expanded.json`), Fresh Blind Holdout (`blind_test_v2`), & Scout Literature Additions

## 1. Corpus Scale Expansion Summary
Three complete Khitan Small Script (KSS) epitaphs not present in the original 8 Wikisource texts (and confirmed absent from multilingual `wikisource.org`, `en.wikisource.org`, `zh.wikisource.org`, and `babelstone.co.uk`) were digitized from open-access primary critical editions and integrated into `data/processed/corpus_v3_expanded.json` using the exact gap-aware schema (`blocks` + `tokens_with_gaps` with explicit `□` lacuna barriers):

| Split / Tier | Documents | Fidelity Tier | Legible Blocks | Legible Graphemes | Unique Graphemes |
|---|---:|---|---:|---:|---:|
| `explore_v2_vector` (Wikisource 8) | 8 | `vector_exact` | 4,148 | 10,399 | 335 |
| `blind_test_v2` (**Gao Shi**, ~1078 CE) | 1 | `vector_exact` | **744** *(749 total slots)* | **1,715** *(1,717 legible incl. 2 flanking a lacuna; 1,727 slots)* | 205 |
| `DiX` + `Xiang` (Wu & Janhunen 2010) | 2 | `ocr_index_verified` | **2,216** *(2,242 verified slots)* | **5,549** | — |
| `explore_v2_full` (WS8 + DiX + Xiang, **excl. Gao**) | 10 | mixed (`vector_exact` + `ocr_index_verified`) | **6,364** (+53.4%) | **15,948** (+53.4%) | **362** |
| **Total `corpus_v3_expanded`** | **11** | 9 `vector_exact` + 2 `ocr_index_verified` | **7,108** (+71.4%) | **17,663** (+69.9%) | **364+** |

## 2. Digitization Verification Audits

### A. *Epitaph of Yelü (Han) Gaoshi* (`Gao`, CWJ No. 20, post-1076 / ~1078 CE) — **100% Vector-Exact `blind_test_v2`**
- **Source:** András Róna-Tas (2026), *Materials for Deciphering Khitan: The Gao Shi Inscription in Khitan Small Script and Beyond*, Vol. 1 Sec. 5 (pp. 281–284, native vector PUA linear text) mapped via Vol. 2 Sec. 19.1 (pp. 803–810) and `BabelStone_KSS_Mappings.pdf`.
- **Mandatory Sec. 5 vs Sec. 3 Cross-Check (all 26/26 lines):**
  - **Grapheme agreement:** **1,727 / 1,727 (100.00%)** across all 26 lines (25/26 lines identical; Line 3 matched 58/58 graphemes with Sec. 3 printing the opening 2 blocks of Line 4 at the end of Line 3).
  - **Block agreement:** **747 / 749 (99.73%)** (23/26 lines exact block-for-block; Lines 1 & 4 have 1 trivial typesetting space split each in Sec. 3 with identical graphemes).
- **Unicode Mapping Coverage:** **100.00% (0 unmapped Höhhot IDs)**. All 3 decimal sub-numbers in Gao Shi were visually verified against Róna-Tas Vol. 2 Sec. 19.1 and `BabelStone_KSS_Mappings.pdf`:
  - `082.1` (`aju`, 4×) → `U+18B66` (`𘭦`, WJ2010 `379 TENT`)
  - `141.1` (`daluo`, 1×) → `U+18CA8` (`𘲨`, WJ2010 `441 SEVEN°`)
  - `178.2` (`178.2`, 1×) → `U+18BEB` (`𘯫`, N4725R No. 236 / Jishi 2012)
  - `378.1` (`U+E232`, 10× across 5 blocks) → explicit `□` lacuna gap barriers in `tokens_with_gaps`.
- **Structured Gold Reference (`data/processed/gaoshi_gold_reference.json`):** Contains structured 26-line historical/entity anchors (Róna-Tas Vol. 1 Sec. 6) and the genealogically related Chinese *Epitaph of Han Dechang* (983 CE, Peng Daruhan in Vol. 2 Sec. 20) strictly for Phase 5 Reader validation.

### B. *Epitaph of Xiao Dilu* (`DiX`, 1114 CE) & *Epitaph of Yelü Xiangwen* (`Xiang`, 1091 CE) — `ocr_index_verified`
- **Source:** Wu Yingzhe & Juha Janhunen (2010), *New Materials on the Khitan Small Script*, Structured Block Index (pp. 273–372) inverted via bitmap horizontal table-rule segmentation + strict Col ①/② numeric ID ↔ Col ④ Romanization consistency + monotonic sort-order verification.
- **Zero-Guessing Policy:** Every missing, ambiguous, or colliding Index coordinate is emitted as an explicit `□` gap barrier in `tokens_with_gaps`; zero blocks were fabricated or guessed.
- **Recovery & Cross-Validation Metrics:**
  - Total Index table rows parsed: **1,446**; strictly verified rows: **1,155 (79.88%)** (`1,097` exact Col ①/② ID ↔ Col ④ Romanization matches + `58` strictly unambiguous `>=95%`-dominance monotonic-sort locked rows).
  - **`Xiao Dilu` (`DiX`, 51 lines):** **913 / 1,109 verified slots (82.33%)**, **910** complete legible blocks (**2,250** graphemes), **8** colliding coordinates dropped to `□`, **693 / 855 (81.05%)** verbatim Ch. 2 prose Romanization cross-check match.
  - **`Yelü Xiangwen` (`Xiang`, 48 lines):** **1,329 / 1,611 verified slots (82.50%)**, **1,306** complete legible blocks (**3,299** graphemes), **11** colliding coordinates dropped to `□`, **977 / 1,193 (81.89%)** verbatim Ch. 3 prose Romanization cross-check match.
- Downstream experiments (`exp14`) can toggle cleanly between `fidelity_tier == "vector_exact"` (9 docs, 4,892 blocks) and `explore_v2_full` (10 docs, 6,364 blocks) via `data/processed/splits_v2.json` (`SEED = 20261213`).

## 3. Scout Literature Additions (`data/processed/scout_literature_additions.json`)
- **26/26 EXP08 proposals verified verbatim** against Róna-Tas (2026) Vol. II Sec. 19.1 (pp. 803–810).
- **9 of the 40 unresolved signs (`frontier_67.csv`, 20 Wikisource-8 tokens) resolved to published proposals/allographs**, reducing the open unresolved queue from **40 → 31**:
  1. `U+18C69` (`343`, 4 tok): **`uid~ud`** allograph of `342` & `343.1` ('diligent/incorruptible' 勤; Tamirilaga 2025, p. 104).
  2. `U+18CB8` (`157`, 2 tok): **`l3`** (Róna-Tas 2026 Vol. 1 Sec. 10.9.9.1 p. 488; left as `157, n.i.` in Sec. 19.1).
  3. `U+18C14` (`221`, 1 tok): **`ñ`** undotted counterpart of `222 <ñ>` (Róna-Tas 2026 Vol. 1 pp. 35, 48, 308, 336).
  4. `U+18CD2` (`278`, 1 tok): **`LUCK4` (`= 275 LUCK` / *qudug* ligature family)** — not an independent phonetic sign (Róna-Tas 2026 Vol. 1 p. 338).
  5. `U+18BBA` (`WJ406`, 5 tok): **`tumˣ`** non-dotted counterpart of WJ `312 tum` (Wu & Janhunen 2010 pp. 47, 271; note Róna-Tas reads `312` as `lu3`).
  6. `U+18BB9` (`WJ405`, 2 tok): **`COMPOSE₃` (`= 308/310/316.2 COMPOSE`)** semantic logograph variant (Wu & Janhunen 2010 p. 47; Róna-Tas Vol. 1 p. 338).
  7. `U+18BD8` (`WJ451` = RT `165.1`, 2 tok): **`gu2`** confirmed homoglyph of `165 <gu>` (Wu & Janhunen 2010 p. 47; Róna-Tas Vol. 1 p. 316, Vol. 2 p. 806).
  8. `U+18BF3` (`WJ431` = RT `183.1`, 2 tok): **`car°` / `calo`** dotted masculine counterpart of `183 <car/cal>` (Wu & Janhunen 2010 p. 46; Róna-Tas Vol. 1 p. 317, Vol. 2 p. 806).
  9. `U+18CCB` (`WJ449` = RT `211.2`, 1 tok): **`EIGHTY` / `nai2`** numeral logograph (Wu & Janhunen 2010 p. 46; Róna-Tas Vol. 1 p. 317, Vol. 2 p. 807 fn. 23).
- **Parser Bug Caught:** `U+18C99` (`𘲙`) is `Ch1985 = 附4` (Appendix 4, BabelStone p. 42), NOT `004 <siu>` (`kane2009_lexicon.json` stripped `附` leaving `['4']`).
- **Additional 2023–2025 Updates Recorded:** Peng Daruhan (2023) 8 glyphs (`066 e`, `160 pæt/pa`, `164 yos`, `198/198.1 hiu`, `282 ku`, `320 bul/pu2`, `336.1 po/pau`, `339.1 k~ek`), Bai Yuanming (2025) (`024 du`, `188 tʃʰ~tʃ`), Qiu Qinglian (2025) (`055` distinct primitive glyph vs `110`/`350` variant pair), plus complete **454-entry Róna-Tas Sec. 19.1 ↔ Unicode crosswalk** (`390` mapped directly to Unicode).

## 4. Information-Theoretic Decodability Wall Analysis (`exp13_corpus_expansion_frontier.png`)

| Sign Cohort | `ws8` (`f>=5` / `f>=10`) | `explore_v2_full` (`f>=5` / `f>=10`) | `total_v3` incl. Gao (`f>=5` / `f>=10`) | Tokens (`ws8` → `exp_v2_full` → `total_v3`) |
|---|---:|---:|---:|---:|
| All 67 Original Unread Signs | 19 / 5 | **25 / 10** (+6 / +5) | **25 / 13** (+6 / +8) | 240 → **361** → **380** |
| **31 Still-Unresolved Signs** | 9 / 2 | **11 / 3** (+2 / +1) | **11 / 5** (+2 / +3) | 110 → **158** → **165** |

- **Newly crossed `f >= 5` in `explore_v2_full` (all 67):** `U+18BA3` (`#291`), `U+18BC4` (`#318 na2`), `U+18BD8` (`WJ451 gu2`), `U+18BF3` (`WJ431 car°`), `U+18C96` (`#128 ri2`), `U+18CB7` (`#156`).
- **Newly crossed `f >= 10` in `explore_v2_full` (all 67):** `U+18C52` (`#326`: 9→14), `U+18C5D` (`#336 ul2`), `U+18CA7` (`#141 dalu`), `U+18CC1` (`#212 od2`), `U+18BB7` (`#310 li4`).
- **Newly crossed in the 31 Still-Unresolved Cohort (`explore_v2_full`):** `U+18BA3` (`#291`: 3→7) and `U+18CB7` (`#156`: 2→8) cross `f >= 5`; `U+18C52` (`#326`: 9→14) crosses `f >= 10`; top targets `U+18C1B` (`#227`: 16→24, +1 in Gao = 25) and `U+18BB4` (`#307`: 12→22, +1 in Gao = 23) nearly double in statistical power!
- **23 additional Kane-undeciphered signs** outside `ws8` also appear for the first time in `corpus_v3_expanded` (led by `U+18C4B` 4×, `U+18CC2` 3×).

## 5. Reproducibility & Provenance
- Local open-access PDFs are cached outside git; NO copyrighted PDFs are committed to the repository.
- Running `python experiments/exp13_corpus_expansion/run.py --verify-only` validates all zero-leakage assertions, KSS-only invariants, frontier wall metrics, and regenerates `exp13_corpus_expansion_frontier.png` cleanly in any checkout.
