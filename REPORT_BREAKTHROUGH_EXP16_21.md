# Khitan Small Script Decipherment — Second Wave (`EXP16`–`EXP21`): Scaling to 18 Inscriptions, Cracking `Tier C` (`38.3% → 70.3%` Strict Blind) & Full-Sentence SOV Reading

**Repository:** `d:\Dev\BYBLOS\Pismo Małe Kitanów` (`KubaFracek/khitan-small-script-decipherment-lab`, branch `research/khitan-crack-tierC-exp16-21`)  
**Date:** 2026-12-14  
**Deterministic Seeds:** `20261213` (`exp16`–`exp19`) · `20261214` (`exp20`)  
**Integrity Guarantee:** All prior experiments (`exp00`–`exp15`), legacy processed files (`corpus_blocks.json`, `kane2009_lexicon.json`, `splits.json`, `splits_v2.json`), and all 18 legacy unit tests remain **100% intact** (`25/25` total unit tests passing). Zero copyrighted PDFs exist in git.

---

## Executive Summary: What Was Cracked, What Replicated Blindly, and Where the Hard Wall Lies

Following Wave 1 (`EXP08`–`EXP15`), four concrete bottlenecks separated token-level phonology from full-sentence semantic reading: (1) **`Tier C = 55.4%`** of word blocks lacking root glosses, (2) **corpus scale** (11 inscriptions), (3) **onset consonants** uncalibrated without bilingual anchors, and (4) **5 open conflicts** in Róna-Tas (2026). Wave 2 (`EXP16`–`EXP21`) tackled each systematically:

1. **Corpus Tripled Relative to Public Unicode (`exp16`):** Expanded from 8 Wikisource inscriptions (`4,148` blocks / `10,399` graphemes) to **18 inscriptions, `13,168` legible blocks (+217.5%) and `33,114` graphemes** (`corpus_v4_scaled.json`) by completing *Xiao Dilu* (87.8%) and *Yelü Xiangwen* (88.0%, `98.98%` held-out precision) and digitizing **7 major epitaphs from Chinggeltei (1985)** (`93.6%–95.5%` grapheme precision vs Wikisource-8). Two imperial eulogies with Chinese parallels (**Emperor Daozong 1101** + **Empress Renyi 1076**, `1,236` blocks) were frozen *before* modeling as **`blind_test_v3`**.
2. **Cracking the `Tier C` Semantic Barrier With Zero Data Leakage (`exp18` + `exp20`):**
   - Across all 18 `v4` inscriptions (`13,168` blocks), strict Leave-One-Document-Out (`strict_blind`) semantic coverage (`Tier A + B`) jumped from **`38.29%` → `70.28%` (`+31.99 pp`)** (`71.60%` in full scholarly mode), cutting `Tier C` in half (`59.26% → 27.27%`, rescuing `4,213 / 7,804 = 54.0%` of previously unglossed blocks without inflating `Tier A`).
   - **Bilingual *Langjun Xingji* (1134 CE, `strict_blind -Lang`):** Semantic coverage **`67.4% → 84.8%`**, parallel anchors **`25/25 (100.0%)`**, multi-block phrase precision **`100.0%` (`15/15`, `F1 = 100.0%`)**.
   - **Unseen *Gao Shi* (~1078 CE, `strict_blind` — 162 *Gao*-only roots & 169 phrases quarantined):** Semantic coverage **`55.6% → 82.9%` (`+27.3 pp`)**, **Top-1 retrieval `84.6% → 92.3%` (`24/26` lines)**, **Top-3 retrieval `92.3% → 100.0%` (`26/26`)**, MRR **`0.9615`** ($z=+21.78, p=0.001$).
   - **Fresh `blind_test_v3` (*Daozong* 1101 + *Renyi* 1076, `strict_blind -Dao -Ren`):** `98.71%` token readability, semantic jump **`33.09% → 63.43%` (`+30.34 pp`)**, automatically recovering the imperial eulogy title (`皇帝 哀册`), court offices (`崇祿大夫`, `檢校`, `左院`), and Daozong's exact death year (**Shouchang Year 7, White Snake *xinsi* = 1101 CE**).
3. **All Three Structural & Phonological Laws Passed Their Third Consecutive Blind Replication (`blind_test_v3`, `exp19`, $p = 0.0010, q = 0.0010$):**
   - Logogram vs. phonogram classifier: **ROC-AUC = `0.9027`** (`f ≥ 3`, $n=167$).
   - `/ö,ü/` vs. `/o,u/` vowel split: **$\rho = 0.7978$, `31/35` (`88.6%`) sign agreement, 2-way harmony MI gain `4.36×` (`0.0341 → 0.1487` bits)**.
   - Directional `(C)V → VC` vowel-overlapping law: **`54.95%`** (`60.04%` excluding neutral `i`, MI `0.4212` bits, $z_{\text{MI}} = +9.04$).
4. **4 of 5 Conflicts in Róna-Tas (2026) Statistically Falsified Past BH-FDR (`exp19`):**
   - `U+18BC4` (`na2` → **`*ne`**): `0/12` back harmony (`q = 1.30e-06`), `0/7` `(C)V→VC` (`q = 2.78e-03`, including blind *Renyi*).
   - `U+18C7D` (`che` → **`*cha`**): `0/11` `(C)V→VC` for `e` (`10× a`, `0/4` in blind *Renyi*, `q = 1.18e-04`), `2/19` front harmony (`q = 8.03e-06`).
   - `U+18C0C` (`de2` → **`*do/*du`**): `2/20` front harmony (`q = 4.76e-06`, unique blocks `0/5`, `q = 8.35e-03`).
   - `U+18CA7` (`dalu` → retain `SEVEN`, revise vowel to front-rounded **`*döl`**): `30/30` initial across 12 epitaphs, yet `0/6` back harmony (`6/6 front_e`, `q = 6.85e-04`).
   - `U+18B50` (`ETERNAL`, 40 tok.): `16/40` standalone vs `13/40` non-initial (`q = 0.0531`) — graded `REQUIRES_EPIGRAPHIC_REVIEW` (probable dual logogram/phonogram).
5. **What Remains Open (Honest Scientific Boundaries):**
   - **~27.3% of blocks (`Tier C`)** remain phonetic personal names, rare native verbs, and poetic reduplications (elegiac poetry exhibits **`7.69×`** reduplication enrichment, $p=0.001$, e.g., `g.e.ung g.e.ung` and `xi.ri xi.ri` in *Xiao Dilu* L44).
   - **Single unglossed cognates (`exp18`) and novel phonetic readings (`exp19`):** `Tier C` stems collectively beat Basque and Finnish ($p = 0.001$), yet **`0 / 141`** single stems and **`0`** unread signs pass BH-FDR for an exact unattested reading (`BLIND_VALIDATED_READING = 0`, alongside **15** blind-validated structural/vocalic profiles).
   - **Short-stem homophony** (subsequently resolved in `exp24` Reader v3 Contextual WSD).

---

## Monograph Visual Plates V & VI (BabelStone Khitan Small Linear)

![Plate V — Cracking Tier C, Liao Shi Onomasticon & Definitive 5-Conflict Trial](assets/khitan_plate5_tierC_and_liaoshi_breakthrough.png)

![Plate VI — Full-Sentence Khitan Reading: Bilingual, Blind v3 & Elegiac Poetry](assets/khitan_plate6_full_sentence_reading.png)

---

## 1. Master Quantitative Summary (`EXP16`–`EXP20`)

| Experiment | Scope | Verified Headline Results | Controls & Strict Gates | Key Artifacts |
|---|---|---|---|---|
| **`exp16`** | Corpus Scaling v4 & `blind_test_v3` | **18 inscriptions, 13,168 legible blocks (+217.5% vs WS-8), 33,114 graphemes.** Upgraded *DiX* (87.8%) & *Xiang* (88.0%, `98.98%` held-out precision) + 7 new Chinggeltei (1985) epitaphs (`93.6–95.5%` grapheme precision vs WS-8). Unresolved 31 signs at `f ≥ 10`: **`2 → 10` (5×)**! | Fresh `blind_test_v3` (*Daozong* 1101 + *Renyi* 1076 = 1,236 blocks) frozen prior to `exp19`/`exp20`; `--verify-only` passes. | [notes.md](experiments/exp16_corpus_scaling_v4/notes.md) · [PNG](experiments/exp16_corpus_scaling_v4/exp16_corpus_scaling_frontier.png) |
| **`exp17`** | *Liao Shi* / *Jin Shi* Onomasticon & Onsets | **2,302** documented Liao/Jin entities (`1,148` places, `770` titles, `303` bio, `81` eras). Multi-block enrichment: **`3.68×` tokens ($z=+12.47$)**, 4-block **`4.65×` ($z=+8.88$)**. **3 strong + 6 plausible** onset leads (`U+18C4B`, `U+18B91`, `U+18CD3`, `U+18C52`, `U+18B61`, `U+18B47`, `U+18B9C`...). | Honest O2 cross-biography control (`+0.224 z`, $p=0.157$ due to shared imperial titles); 0/5 conflicts in Chinese frames. | [notes.md](experiments/exp17_liaoshi_onomasticon_cracking/notes.md) · [PNG](experiments/exp17_liaoshi_onomasticon_cracking/exp17_liaoshi_cross_bio.png) |
| **`exp18`** | Root/Verb Lexicon, POS & Poetry | **790** provenance-tagged scholarly roots (**628 outside *Gao Shi***; **162 *Gao*-only quarantined**) + **776** phrases; rescues **`49.47%`** of `Tier C` strictly outside *Gao Shi*. LOO POS `VERB` **AUC = `0.7396`**. POS-constrained cognates beat Basque (`+0.0685`) & Finnish (`+0.0580`, **$p=0.001$**). Poetry reduplication **`7.69×` ($p=0.001$)**! | Honest negative: `0/141` single unglossed `Tier C` stems survive BH-FDR on phonology alone. | [notes.md](experiments/exp18_khitan_root_and_verb_lexicon/notes.md) · [PNG](experiments/exp18_khitan_root_and_verb_lexicon/exp18_root_pos_and_cognates.png) |
| **`exp19`** | Definitive 5-Conflict Trial & `blind_test_v3` Laws | **Blind `v3` (*Dao+Renyi*):** Logo **AUC = `0.9027`**, `/ö,ü/` **88.6%** ($\rho=0.798$, 2-way MI **`4.36×`**), `(C)V→VC` **`54.95%` / `60.04%` non-`i`** ($z_{\text{MI}}=+9.04$, all **$p=q=0.0010$**). **4/5 conflicts falsified past BH-FDR** (`U+18BC4 *ne`, `U+18C7D *cha`, `U+18C0C *do/*du`, `U+18CA7 *döl`), `U+18B50` graded `REQUIRES_EPIGRAPHIC_REVIEW`. Blind-validated frontier tripled **`5 → 15`**! | `BLIND_VALIDATED_READING = 0` (zero-hallucination gate upheld); 102 conflict witness blocks + 40 dossiers saved. | [notes.md](experiments/exp19_conflict_and_frontier_resolution/notes.md) · [dossiers](experiments/exp19_conflict_and_frontier_resolution/conflict_resolution_dossiers.json) · [PNG](experiments/exp19_conflict_and_frontier_resolution/exp19_conflicts_and_onsets.png) |
| **`exp20`** | **Khitan Interlinear Reader v2 & SOV Translator** | **Full 18-doc `v4` (`strict_blind` LODO):** Token Read. **`99.02%`**, Semantic **`A+B: 38.29% → 70.28% (+31.99 pp!)`**, `54.0%` of `Tier C` cracked! **Langjun 1134:** **`84.8% A+B`**, **`25/25 (100%)` anchors**, **`F1 = 100%`**. **Blind *Gao Shi* (`strict_blind`):** **`82.9% A+B`**, **Top-1 `92.3%`**, **Top-3 `100.0%` (`26/26`)**, **MRR `0.9615`** ($z=+21.78$). **Blind `v3` (*Dao+Renyi*):** **`63.43% A+B` (+30.34 pp)**! | **25/25 unit tests passing** (incl. automated zero-leakage quarantine assertions); `3,156` SOV clauses segmented with explicit `[?]` tags. | [notes.md](experiments/exp20_interlinear_reader_v2/notes.md) · [readable_editions/](experiments/exp20_interlinear_reader_v2/readable_editions/) · [PNG](experiments/exp20_interlinear_reader_v2/exp20_reader_v2_benchmark.png) |

---

## 2. Reproducible Verification Commands

From `d:\Dev\BYBLOS\Pismo Małe Kitanów`:
```bash
python -m compileall -q src experiments
python -m unittest discover -s tests -v
python experiments/exp16_corpus_scaling_v4/run.py --verify-only
python experiments/exp17_liaoshi_onomasticon_cracking/run.py
python experiments/exp18_khitan_root_and_verb_lexicon/run.py
python experiments/exp19_conflict_and_frontier_resolution/run.py
python experiments/exp20_interlinear_reader_v2/run.py
python src/render_breakthrough_plates_v2.py
python -m src.khitan_reader --doc "Epitaph_for_Emperor_Daozong" --mode strict_blind --exclude-sigla Dao,Ren --translate --format markdown
```
