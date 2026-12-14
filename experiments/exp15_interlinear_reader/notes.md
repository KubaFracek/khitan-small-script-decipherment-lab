# EXP15 — Khitan Small Script Interlinear Reader & Blind Parallel Validation

## 1. Mission & System Architecture
Phase 5 converts our decipherment stack (Kane 2009 + Ōtake 2017 + EXP07 blind-validated `/ö,ü/` split + EXP08/EXP12 Róna-Tas 2026 blind cross-test + Scout 2010–2025 literature additions + EXP11/EXP13 gap-aware corpus) into a **production-grade, deterministic, scientifically honest Interlinear Reader & Morphological Glossing Engine** ([src/khitan_reader.py](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/src/khitan_reader.py)).

Key architectural guarantees:
1. **Unified Non-Destructive Multi-Layer Lexicon:** Overlays `lexicon_multilayer.json`, `scout_literature_additions.json` (9 newly resolved signs + `U+18C99` Appendix 4 `附4` bug fix + contextual glosses `#307/#299/#284/#232`), and `exp12_ronatas2026_blind_crosstest/metrics.json` verdicts (separating the 8 corroborated signs from the 5 `CONFLICTING_EVIDENCE` proposals, explicitly tagged `[EXP12-CONFLICT]`). Side-by-side raw Kane (2009) vs blind-validated `/ö,ü/` phonology (`#089 zü`, `#021 mö`, `#319 gö`, `#372 ü`, `#066 tü`, `#019 yü`, `#224 mü`, `#344 üd`). Automatic ZWJ-stripped ligature resolution (`U+18C5B + U+18CD1` → **`qudug`**, "blessing/fortune").
2. **Para-Mongolic Morphological Analyzer:** Iterative multi-suffix segmentation (`-l.ha-al.un` `CAUS-PTCP-GEN`, `-l.ge-ei` `CAUS-PST`, `-en/-un/-in/-an/-n` `GEN`, `-er/-ar/-ur` `INS`, `-de/-do/-da/-du` `DAT.LOC`, `-i/-ii` `ACC/GEN`, `-ud/-d/-s` `PL`, `-ji/-qi` `CVB`, `-tu` `POSS/ADJ`, `-ng` `ATTR/NOM`) guarded by a phonotactic stem-validity constraint (never stranding bare consonant onsets) plus 4-class vowel harmony and `(C)V → VC` vowel-overlapping consistency audits.
3. **Gap-Aware Phrase, Calendar, Title & Cognate Engine:** Splits every line on `□` lacunae and partial-lacuna blocks so multi-block phrases **never cross gaps or line boundaries**. Combines sexagenary calendar & compound numeral parsing, a curated Liao/Jin historical title/dynasty/era/capital inventory (~100 entries) backed by strict monosyllabic Baxter–Sagart Liao Early Mandarin phonological matching, an established EN+PL Khitan core lexicon, and a high-precision ILCAA Dagur / Written Mongolian `COGNATE_CANDIDATE` fallback.
4. **Calibrated 4-Tier Honesty Model:** Every block is strictly graded into `TIER_A_CONFIRMED`, `TIER_B_LITERATURE_OR_COGNATE`, `TIER_C_PHONO_MORPH_ONLY`, or `TIER_D_UNRESOLVED_OR_GAP`. No sign outside Kane/Calendar/Ligature can be promoted to Tier A.

---

## 2. Corpus-Wide Readability Audit (All 11 Inscriptions, 7,108 Legible Blocks)

| Metric | Value |
|---|---:|
| Total Inscriptions (`corpus_v3_expanded.json`) | 11 |
| Total Legible Blocks (+ Lacuna Slots) | **7,108** (+ 606 gap slots) |
| Total Legible Grapheme Tokens | **17,663** |
| **Token-Level Readability** | **17,515 / 17,663 (99.16%)** |
| **Tier A — Confirmed Lexicon / Logogram / Title / Calendar / Ligature** | **2,742 blocks (38.58%)** |
| **Tier B — Corroborated / Scout Lit. / Contextual Formula / Cognate** | **275 blocks (3.87%)** |
| **Tier C — Phonetically Readable + Morphologically Segmented** | **3,940 blocks (55.43%)** |
| **Tier D — Contains Unresolved Sign** | **151 blocks (2.12%)** |
| **Total Blocks Free of Unresolved Signs (Tiers A+B+C)** | **6,957 / 7,108 (97.88%)** |
| Multi-Block Historical Phrases / Calendar Frames Detected | **252** |
| Automatic `qudug` Ligatures Resolved | **16** |
| Blocks Honestly Flagged with `EXP12-CONFLICT` | **62** |
| 4-Class Vowel Harmony Consistency (Multi-Vowel Blocks) | **1,851 / 2,904 (63.7%)** |
| `(C)V → VC` Vowel-Overlap Consistency ($n = 1,790$ pairs) | **57.5%** exact vowel · **70.5%** harmony |

### Token Provenance Breakdown (17,663 Legible Grapheme Tokens)
- `KANE_2009`: **17,233** (97.57%)
- `RONATAS_2026_PROPOSAL`: **86** (0.49%)
- `RONATAS_2026_CORROBORATED`: **63** (0.36%)
- `CONTEXTUAL_GLOSS`: **52** (0.29%)
- `SCOUT_LITERATURE_2010_2025`: **32** (0.18%)
- `LIGATURE_QUDUG`: **31** (0.18%)
- `CALENDAR_ANCHOR`: **18** (0.10%)
- `UNRESOLVED`: **148** (0.84%)

### Per-Inscription Breakdown

| Inscription (`short_id`) | Blocks | Token Readability | Tier A | Tier B | Tier C | Tier D | Phrases | `qudug` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `YeluDilie_1092` | 1,659 | 99.31% | 34.7% | 3.5% | 60.0% | 1.8% | 59 | 3 |
| `XiaoHudujin_1091` | 1,532 | 99.07% | 37.6% | 4.4% | 55.7% | 2.3% | 39 | 4 |
| `YeluXiangwen_1091` | 1,306 | 98.78% | 39.2% | 3.6% | 54.2% | 3.0% | 32 | 4 |
| `XiaoDilu_1114` | 910 | 98.98% | 37.1% | 4.6% | 55.7% | 2.5% | 11 | 1 |
| `Gaoshi_1078` *(unseen)* | 744 | 99.77% | 52.4% | 3.2% | 43.8% | 0.5% | 62 | 0 |
| `EmpressXuanyi_1101` | 628 | 99.35% | 34.1% | 3.8% | 60.4% | 1.8% | 27 | 3 |
| `Shilu_1100` | 144 | 100.00% | 40.3% | 5.6% | 54.2% | 0.0% | 5 | 0 |
| `Langjun_1134` *(bilingual)* | 92 | 99.56% | 59.8% | 7.6% | 31.5% | 1.1% | 14 | 0 |
| `WhitePagodaB` | 34 | 98.18% | 38.2% | 0.0% | 58.8% | 2.9% | 3 | 0 |
| `WhitePagodaA` | 31 | 98.41% | 25.8% | 0.0% | 71.0% | 3.2% | 0 | 1 |
| `KaesongMirror` | 28 | 96.10% | 14.3% | 7.1% | 67.9% | 10.7% | 0 | 0 |

---

## 3. Benchmark 1 — Bilingual *Langjun Xingji* (1134 CE, 92 Blocks)

Aligned clause-by-clause against the Classical Chinese parallel inscription (`大金皇弟都統經略郎君行記`):
- **Token Readability:** **224 / 225 (99.56%)** — only `#227 U+18C1B` (Line 3 blk #7) remains undeciphered.
- **Block Readability:** Tier A **59.8%** (55/92) + Tier B **7.6%** (7/92) = **67.4% semantic coverage**; **98.9%** phonetically/morphologically readable (Tiers A+B+C).
- **Parallel Anchor Recall:** **24 / 25 (96.0%)** verified anchors recovered (`大金`, `皇弟`, `都統`, `經略`, `郎君`, `疆場`, `無事`, `梁山`, `唐`, `乾陵`, `殿`, `無`, `回廊`, `歸`, `天會`, `十二[年]`, `甲寅`, `仲冬`, `十四日`, `尚書`, `職方郎中`, `黃應期`, `王圭`, `題`).
  - *Single missed anchor:* `宥州刺史` (Line 6, written with Khitan-internal transcription `ei.au g.ün ... c.iau qu.ui`, intentionally not forced to avoid double-matching the repeated verb/title `c.iau qu.ui`).
- **Multi-Block Phrase Detection:** **14 / 14 = 100.0% Precision**, **93.3% Recall**, **F1 = 96.5%** (zero hallucinated phrases!).
- **Morphological Highlights:** `g.ür-en` (`state-GEN`), `ta.ang-en` (`Tang-GEN`), `l.ing-de` (`Qianling-DAT.LOC`), `s.qo.zo-l.ha.al.un` (`renovate-CAUS-PTCP-GEN`), `p.od.l.un-qi` (`return-CVB`).

---

## 4. Benchmark 2 — Unseen *Epitaph of Yelü (Han) Gaoshi* (~1078 CE, 26 Lines / 744 Blocks)

**Zero-overfitting blind benchmark:** `src/khitan_reader.py` was built strictly from Kane (2009), *Liao Shi* / *Jin Shi* standard historical titles, and EXP07/08/12/Scout layers—without inspecting Gao Shi's text. Each of the 26 lines was scored symmetrically against `data/processed/gaoshi_gold_reference.json` (Róna-Tas 2026 Sec. 6 line-by-line English translation) using IDF-weighted concept cosine similarity against a **1,000-permutation line-shuffled null** (`seed = 20261214`):

| Validation Metric (26 Lines) | Observed | Null Mean ± SD (1,000 perms) | $z$-score | Empirical $p$ |
|---|---:|---:|---:|---:|
| **Mean Diagonal Concept Cosine** | **0.5587** | 0.1360 ± 0.0254 | **+16.65** | **0.0010** |
| **Mean Diagonal Concept Jaccard** | **0.4090** | 0.0725 ± 0.0156 | **+21.55** | **0.0010** |
| **Top-1 Line Retrieval Accuracy** | **84.6% (22 / 26)** | 3.8% ± 3.7% | **+21.60** | **0.0010** |
| **Top-3 Line Retrieval Accuracy** | **92.3% (24 / 26)** | 11.5% ± 5.9% | **+13.62** | **0.0010** |
| **Top-5 Line Retrieval Accuracy** | **92.3% (24 / 26)** | — | — | — |
| **Mean Reciprocal Rank (MRR)** | **0.8860** | 0.1483 ± 0.0365 | **+20.22** | **0.0010** |
| **Micro Gold Concept Recall** | **67.5% (135 / 200)** | — | — | — |

### Highlights Recovered Blind on Unseen *Gao Shi*
- **L01 (`opening_title`, Rank 1.0, cos = 0.769):** `秦王` (Prince of Qin), `中書令` (Chief of Secretarial Council), `國公` (Duke of State), `g.ür-en` (state-GEN), `gö.er-en` (tent/lineage-GEN).
- **L02 (`author_colophon`, Rank 1.0, cos = 0.513):** `御前日曆` (Imperial Daily Agenda `#284-zü [DAY]-i ui`), `Yelü` (`ei.ra.ü.üd`), `[COMPOSE]-a.ar` (`compose-INS`).
- **L13 (`gaoshi_birth_1015`, Rank 1.0, cos = 0.936, 13/13 concepts):** `開泰` (Kaitai era), `重熙` (Chongxi era), `blue/green hare year`, `month 6`, `day 2`, `yellow/gold hare year`.
- **L14–L25 (`career_1039_1076`, 11/12 lines Rank 1.0):** Automatically recovered `小將軍` (Junior General), `大將軍` (Great General), `領授` (`#232-i o.oi` "was awarded"), `節度使` (Jiedushi), `清寧` (Qingning era), `步軍` (Infantry Army), `皇帝` (Emperor), `工部尚書` (Minister of Works), `咸雍` (Xianyong era), `龍虎軍` (Dragon-Tiger Army), `通判` (Controller-General), and exact year numerals (`year 4, 5, 6, 10, 11, 17, 18, 2`).

### Honest Error Analysis (What the Reader Misses)
1. **Line 05 (`genealogy_8_sons_2_3_4`, Rank 17.0, 0/6 concepts):** Lists Han Kuangsi's 2nd, 3rd, and 4th sons (*Han Deqing*, *Han Dezhang*, *Han Derang*) using Khitan phonetic renderings of personal names (`Cu-ung-ung`, `Pu-ie-ên`, `H-ing-iñ Yau Ge`), Khitan ordinal forms not yet in the numeral logogram table, and an orthographic variant of `si tu`.
2. **Line 12 (`genealogy_guosan_children_4_summary`, Rank 7.0, 3/7 concepts):** Heavy proper-name density (`S-299`, `Eu-úr-bun`, `G-ui Ge`, `Har-hu`) leaves most blocks in Tier C (`PHONO_MORPH_ONLY`), where phonetic/morphological parsing succeeds cleanly while personal names remain unglossed.
3. **Systematic lexical gaps (`top_missed_concepts`):** Ordinal `1st` (7×, written phonetically rather than with logogram `[ONE]`), `taishi` allograph `tai sh.en` (3×, e.g. L02), `shari` spelling `s.a.ri` vs `sh.a.ri` (3×), `zhaotao` allograph (3×), and `doro p.ai.ss-en` (2×, Bureau of Seals spelled with `ss` instead of `s.i`). All 55.4% of corpus blocks in Tier C represent open lexical stems (personal names, toponyms, and unglossed native Para-Mongolic verbs/nouns) whose phonology and suffix structure are now cleanly segmented for future philological work.

---

## 5. Deliverables Generated
- Core Engine & CLI: [src/khitan_reader.py](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/src/khitan_reader.py)
- Unit Tests (9/9 passing): [tests/test_khitan_reader.py](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/tests/test_khitan_reader.py)
- Quantitative Benchmark & Metrics: [run.py](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/run.py), [metrics.json](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/metrics.json)
- 4-Panel Publication Figure: [exp15_reader_benchmark.png](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/exp15_reader_benchmark.png)
- Readable Interlinear Editions:
  - [langjun_1134_interlinear.md](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/readable_editions/langjun_1134_interlinear.md) (92 blocks + Classical Chinese parallel)
  - [kaesong_mirror_interlinear.md](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/readable_editions/kaesong_mirror_interlinear.md) (28 blocks)
  - [white_pagoda_AB_interlinear.md](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/readable_editions/white_pagoda_AB_interlinear.md) (65 blocks)
  - [empress_xuanyi_1101_excerpt.md](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/readable_editions/empress_xuanyi_1101_excerpt.md) (Title + Lines 1–12)
  - [gaoshi_1078_interlinear.md](file:///d:/Dev/BYBLOS/Pismo%20Małe%20Kitanów/experiments/exp15_interlinear_reader/readable_editions/gaoshi_1078_interlinear.md) (26 lines / 744 blocks + Róna-Tas Sec. 6 Gold diagnostics)
