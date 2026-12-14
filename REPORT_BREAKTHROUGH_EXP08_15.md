# Khitan Small Script Decipherment Breakthrough (`EXP08`–`EXP15`): Gap-Aware Corpus Expansion, Blind Cross-Tests & Interlinear Reader Engine

**Repository:** `d:\Dev\BYBLOS\Pismo Małe Kitanów` (`KubaFracek/khitan-small-script-decipherment-lab`, branch `research/khitan-breakthrough-exp08-15`)  
**Date:** 2026-12-14  
**Deterministic Seeds:** `20261213` (`exp08`–`exp14`) · `20261214` (`exp15`)  
**Legacy Data Integrity:** `exp00`–`exp07`, `corpus_blocks.json`, `kane2009_lexicon.json`, and `splits.json` remain **100% untouched**; all new layers are versioned non-destructively.

---

## Executive Summary (`EXP08`–`EXP15`)

Wave 1 (`EXP08`–`EXP15`) moved the laboratory from statistical sign classification on 8 Wikisource texts (`exp00`–`exp07`) to an **expanded 11-inscription gap-aware corpus (+71.4% blocks)**, **blind replication of phonological laws on the unseen *Epitaph of Yelü (Han) Gaoshi* (~1078 CE)**, and a **working interlinear reading engine (`src/khitan_reader.py`)**:

1. **Gap-Aware Foundations & Literature Reconciliation (`EXP08`–`EXP11`, `18/18` unit tests passing):**
   - Fixed the `exp00` parser bug that merged blocks across stone lacunae (`□`, `⬚`, `〇`), removing **98 false pairs** and **173 false triples** while preserving 5/5 authentic two-block Liao Chinese titles.
   - Flagged (without altering raw text) the Line 2 = Line 1 duplicate in `EmpressXuanyi_1101` and standardized layered annotation for the ZWJ-stripped Kane `#380` `qudug` ligature (`U+18C5B + U+18CD1`, 16 occurrences in `corpus_v3`).
   - Built the non-destructive multi-layer lexicon ([lexicon_multilayer_v2.json](data/processed/lexicon_multilayer_v2.json)) integrating **Kane (2009)**, **Ōtake (2017)**, the **blind `exp07` `/ö,ü/` vs `/o,u/` split**, **Róna-Tas (2026, Sec. 19.1)**, **Wu & Janhunen (2010)**, and recent literature (including fixing `U+18C99 = 附4` instead of `004 siu`).
2. **Zero-Leakage Blind Cross-Test of 26 Róna-Tas (2026) Proposals (`exp12`):**
   - Frozen Kane-only models from `exp01`–`exp07` corroborated Róna-Tas's Sec. 19.1 proposals at **ROC-AUC = `0.8889`** ($p = 0.0010$, BH-FDR $q = 0.0190$) for logogram/phonogram class, **ROC-AUC = `0.9524`** ($p = 0.0170$) for `V/VC` syllable shape, and significant Dagur/Middle Mongolian cognate gain over both Basque and Finnish controls ($p = 0.0400$).
   - **8 proposals were independently corroborated** (including `#350 d2` in `mo.d2 = mod` 'tree', `SeqGain = +1.217`; `#287 xar`; `#121 un3` refined to `/ün/`; `#212 od2`; `#316 zhul`; `#158 l4`; `#310 li4`; `#120 shi`), while **5 proposals revealed hard phonological/structural conflicts** (`#318 na2`, `#141 dalu`, `#063 ETERNAL`, `#204 de2`, `#363 che`).
3. **Corpus Expansion (`exp13`) & Blind Replication on *Gao Shi* (`exp14`):**
   - Expanded from **4,148 blocks / 10,399 tokens (8 texts)** to **7,108 legible blocks (+71.4%) / 17,663 tokens (+69.9%) across 11 inscriptions**, freezing the 100% vector-exact *Gao Shi* (~1078 CE, 744 blocks / 1,715 graphemes) as **`blind_test_v2`**.
   - On unseen *Gao Shi*, all three structural and phonological laws replicated at $p = 0.0010$: Logo/Phono **AUC = `0.8795`**, `/ö,ü/` split **`91.7%` (`22/24`, $\rho = 0.7576$, `2.95×` 2-way MI)**, and `(C)V → VC` overlap **`66.94%` (`72.69%` non-`i`, $z = +9.11$)**.
4. **Interlinear Reader Engine v1 (`src/khitan_reader.py` + `exp15`):**
   - Achieved **99.16% token readability** across 11 inscriptions, **96.0% (24/25) anchor recall** on bilingual *Langjun Xingji* (1134 CE, **100% phrase precision**), and **84.6% Top-1 (22/26)** / **92.3% Top-3 (24/26)** blind line retrieval on unseen *Gao Shi* ($z = +21.60, p = 0.0010$, MRR `0.8860`).

---

## Visual Summary Plates (Rendered in BabelStone Khitan Small Linear)

![Plate III — Breakthrough Progression EXP00–EXP15](assets/khitan_breakthrough_exp08_15_progress.png)

![Plate IV — How to Read Khitan Small Script Step by Step](assets/khitan_how_to_read_step_by_step.png)

---

## 1. Executive Technical Table (`EXP08`–`EXP15`)

| Experiment | Scope | Headline Verified Metric | Control / Gate | Artifacts |
|---|---|---|---|---|
| **`exp08`** | Literature Reconciliation (Róna-Tas 2026 Sec. 19.1) | **26 / 67** Kane-unread types (**100 / 240** tok) matched to RT2026 pp. 803–810 (24 phonetic + 2 semantic `ETERNAL`, `WINE`). | 26/26 verbatim PDF verification; Kane lexicon untouched. | [notes.md](experiments/exp08_literature_reconciliation/notes.md) |
| **`exp09`** | Exploratory Collocations (`#227`, `#307`) | `#227 → k.em`: `3/8` vs `15/1618` (`40.45×`, $p=3.5\times 10^{-5}$); `#307-244-080 → X → ku.u.un`: `3/3` vs `0/39` controls. | Explicitly tagged exploratory / post-hoc. | [notes.md](experiments/exp09_contextual_collocations/notes.md) |
| **`exp10`** | Formula & Ligature Audit (`#284`, `#277`) | `#284-089 → 159-339 → 262(/205)`: `3/6` (3/3 of all corpus hits across 3 epitaphs); `U+18CD1` preceded by `U+18C5B` in **10/10** blocks (`qudug`). | Exact match to BabelStone ZWJ spec; raw codepoints preserved. | [notes.md](experiments/exp10_formula_audit/notes.md) |
| **`exp11`** | Gap-Aware Audit & Corpus v2 | **145/145 lines, 0 mismatches**; removed **98** gap-crossing pairs (`4003→3905`) & **173** triples (`3858→3685`); flagged `Xuanyi L2` dup; **5/5** `exp03` Liao titles survive gap filter! | 9/9 unit tests OK (`test_exp11_and_v2.py`). | [notes.md](experiments/exp11_gap_aware_frontier/notes.md) · [frontier_67.csv](experiments/exp11_gap_aware_frontier/frontier_67.csv) |
| **`exp12`** | Blind Cross-Test of 26 RT2026 Proposals | Frozen Kane-only models predict RT2026 class at **ROC-AUC = `0.8889`** ($p=0.0010, q=0.0190$), V-init shape **AUC = `0.9524`** ($p=0.0170$), `SeqGain` beats Basque+Finnish (**$p=0.0400$**). **8 corroborated, 1 consistent, 5 conflicts, 12 underpowered.** | 1,000-perm nulls + BH-FDR; 4-class VH MI jumps **$4.24\times$** on legacy blind split. | [notes.md](experiments/exp12_ronatas2026_blind_crosstest/notes.md) · [PNG](experiments/exp12_ronatas2026_blind_crosstest/exp12_ronatas2026_blind_crosstest.png) |
| **`exp13`** | Corpus Expansion (+3 Epitaphs) & `blind_test_v2` | **7,108 legible blocks (+71.4%) / 17,663 tokens (+69.9%)** across 11 texts; **Gao Shi** (`blind_test_v2`, 744 blocks, **100.00%** Sec.5↔Sec.3 grapheme parity, 0% OCR noise); **Xiao Dilu** (910B) + **Yelü Xiangwen** (1,306B) via strict index inversion (`□` on all uncertain slots); **9 more signs** resolved (ws8 queue **40 → 31**, **98.94%** token cov.). | `splits_v2.json` frozen prior to `exp14`; zero PDFs in repo; `--verify-only` supported. | [notes.md](experiments/exp13_corpus_expansion/notes.md) · [PNG](experiments/exp13_corpus_expansion/exp13_corpus_expansion_frontier.png) |
| **`exp14`** | Multimodal Solver v2 & Blind *Gao Shi* Replication | LOO v2 beats v1 (`MRR@10 0.1298→0.1521` [+17.2%], `Top-3 17.77%`, `Vowel 50.57%`). **Blind *Gao Shi*:** Logo **AUC = `0.8795`**, `/ö,ü/` **91.7%** (`22/24`, $\rho=0.758$, 2-way MI **`2.95×`**), `(C)V→VC` **`66.94%`** (**`72.69%`** non-`i`, $z=+9.11$, MI `0.773` bits)! **5/5** unresolved targets in `Gao` blindly replicated; **0** unverified readings claimed. | Strictly zero access to `Gao` during training; Basque+Finnish controls + BH-FDR. | [notes.md](experiments/exp14_multimodal_decipherment_v2/notes.md) · [evidence_dossiers.json](experiments/exp14_multimodal_decipherment_v2/evidence_dossiers.json) · [PNG](experiments/exp14_multimodal_decipherment_v2/exp14_multimodal_v2_breakthrough.png) |
| **`exp15`** | **Khitan Interlinear Reader Engine** (`src/khitan_reader.py`) | **99.16%** token readability (`17,515/17,663`), **97.93%** clean blocks, **252** gap-aware phrases, **16** `qudug` ligatures. **Langjun 1134:** **96.0%** (24/25) anchor recall, **100% precision (14/14, F1=96.5%)**. **Blind Gao Shi:** **84.6% Top-1 (22/26)** & **92.3% Top-3 (24/26)** line retrieval vs 3.8% null (**$z=+21.60, p=0.0010$, MRR `0.8860`**)! | 9/9 reader unit tests OK (`test_khitan_reader.py`); 1,000-perm line-shuffle null; 62 conflict blocks explicitly flagged. | [notes.md](experiments/exp15_interlinear_reader/notes.md) · [readable_editions/](experiments/exp15_interlinear_reader/readable_editions/) · [PNG](experiments/exp15_interlinear_reader/exp15_reader_benchmark.png) |

---

## 2. Scientific Breakthroughs in Detail

### 2.1 Blind Cross-Validation & Falsification of 2026 Scholarly Proposals (`exp12` + `exp14`)
Because `exp01`–`exp07` were trained strictly on Daniel Kane (2009) without ever seeing Róna-Tas (2026), we obtained an exceptionally clean zero-leakage external validation benchmark:
- **Aggregate Confirmation:** Frozen Kane-only models predict Róna-Tas's lexical/phonetic class (`AUC = 0.8889`, `q = 0.0190`), vowel-initial syllable shape (`AUC = 0.9524`, `p = 0.0170`), and Para-Mongolic Dagur/Middle Mongolian cognate `SeqGain` above both unrelated negative controls (`Basque` & `Finnish`, `p = 0.0400`).
- **Headline Independent Convergences:**
  - **`U+18C70` (`𘱰`, `#350`):** Blind `exp05`/`exp07` predicted alternant `t` and vowel `o` in `mo-? / mo-?.en` matching Dagur `mood` ("tree"). Róna-Tas (2026, p. 809) independently assigns **`d2`** (`mo.d2 = mod`, `MongSG = +1.217`, control margin `+1.287`).
  - **`U+18B9F` (`𘮟`, `#287`):** Refuted Frostbyrne's `a`; Róna-Tas assigns **`xar`** (`71.4%` refined back harmony, Dagur `har` "black", `MongSG = +0.682`, margin `+0.189`).
  - **`U+18C8F` (`𘲏`, `#121`):** Róna-Tas assigns **`un3`** (`EXP02 p_vinit = 0.91` confirming `VC`), and our `exp07` polarity (`H_fb = +1.62` with front neighbors `er`/`en`) refines its vowel to **front-rounded `/ün/`**!
  - **`U+18BF3` (`𘯳`, WJ431 / RT `183.1`):** Scout addition **`car° / calo`** increases from `2 → 7` tokens in `corpus_v3` with **`10/11 (90.9%)` `back_a` neighbors** and `p_logo = 0.646`.
- **Five Exposed Conflicts Sharpened on the Expanded Corpus (`exp14`):**
  1. **`U+18BC4` (`𘯄`, `#318`, RT `na2`):** Grows `3 → 7` tokens (including 1 in blind `Gao`) with **`8/8 (100%)` `front_e` neighbors** and `0/2` `(C)V→VC` overlap (`[?].ei`, `[?].er`). Decisively falsifies back-`a` `na2` in favor of a front `Ce` reading.
  2. **`U+18CA7` (`𘲧`, `#141`, RT `dalu` vs CWJ `dol`):** Confirmed numeral `SEVEN` (`17` tokens in `v3`, incl. `2` in `Gao`), yet takes **`4/4 (100%)` `front_e` suffixes** (`-en`, `-er`, `-de`), directly favoring CWJ's front-rounded **`*döl(o)`** over back-`a` `dalu`.
  3. **`U+18B50` (`𘭐`, `#063`, RT gloss `ETERNAL`):** Grows `12 → 24` tokens (incl. `1` in `Gao`), yet behaves decisively like a **back-harmonic medial/final phonogram** (`p_logo = 0.205`, non-initial in `42%` of blocks: `p.X`, `n.X`, `lo.X`, `qu.X`; **`19 back_a`, `5 back_ou`, only `2 front_e`**). Either a phonetically used root or a non-logographic phonogram.
  4. **`U+18C0C` (`𘰌`, `#204`, RT `de2`):** **`15/16 (93.8%)` back neighbors** (`12 back_ou`, `3 back_a`, `1 front_e`), `MongSG = -0.741` — conflicts with front `de`.
  5. **`U+18C7D` (`𘱽`, `#363`, RT `che`):** `0/2` `(C)V→VC` overlap before `a.ar` (`1/6` harmony) — points to a back `Ca` value.

### 2.2 Zero-Leakage Blind Replication on *Epitaph of Yelü (Han) Gaoshi* (~1078 CE)
Freezing the newly digitized, 100%-vector-exact *Epitaph of Yelü Han Gaoshi* (`744` legible blocks, `1,715` graphemes, **1,727/1,727 = 100.00%** Sec. 5↔Sec. 3 grapheme parity) as `blind_test_v2` eliminated any concern about exposure of the legacy `exp06/07` holdout:
- **Structural Logogram vs. Phonogram Separation:** Blind **ROC-AUC = `0.8795`** (`gao_freq >= 3`, $n=133$, `perm_p = 0.0010`).
- **Front-Rounded `/ö,ü/` vs. Back-Rounded `/o,u/` Split:** Train-only `explore_v2` polarity $H_{\text{fb}}$ replicates on unseen `Gao` at **Spearman $\rho = 0.7576$ (`perm_p = 0.0010`)**, with **`22/24 (91.7%)` sign agreement** on polarized signs, multiplying blind `Gao` 2-way harmony MI by **`2.95×`** (`0.0448 → 0.1323` bits) and 4-way MI by **`1.79×`** (`0.1651 → 0.2959` bits).
- **Directional `(C)V → VC` Vowel-Overlapping Law:** Even stronger on vector-clean `Gao` than on the 8 Wikisource texts — **`66.94%` exact vowel match** (**`72.69%` excluding neutral `i`**!), MI = **`0.7727` bits**, vs permutation null `21.43%` (**$z = +9.11$, `perm_p = 0.0010`**)!

### 2.3 Making Khitan Small Script Readable (`src/khitan_reader.py` + `exp15`)
The deterministic CLI and library (`python -m src.khitan_reader --doc <id>` or `--text "<KSS>"`) decodes any Khitan Small Script text through five calibrated layers (Epigraphic + `□` lacunae + `qudug` ligatures → Revised `/ö,ü/` phonology → Multi-suffix Para-Mongolic morphology → Gap-aware 2+ block Chinese titles, calendar, formulae & cognates → Calibrated Tiers A–D):
- **Corpus-Wide Coverage (11 inscriptions, 7,108 blocks, 17,663 tokens):** **99.16%** token readability; **97.93%** of legible blocks free of unresolved signs; **42.53%** direct semantic glossing (`Tier A 38.60%` + `Tier B 3.93%`); **55.40%** phonetic + morphological parse (`Tier C`); only **2.07%** unresolved (`Tier D`).
- **Complete Interlinear Editions Generated:**
  - [Langjun Xingji (1134 CE, Bilingual — 92 blocks)](experiments/exp15_interlinear_reader/readable_editions/langjun_1134_interlinear.md) — **96.0% (24/25) anchor recall**, **100% precision (14/14, F1 = 96.5%)**
  - [Epitaph of Yelü Han Gaoshi (~1078 CE, Blind — 26 lines / 744 blocks)](experiments/exp15_interlinear_reader/readable_editions/gaoshi_1078_interlinear.md) — **84.6% Top-1 (22/26)** & **92.3% Top-3 (24/26)** Gold line retrieval ($z = +21.60, p = 0.0010$)
  - [Kaesong Bronze Mirror (28 blocks)](experiments/exp15_interlinear_reader/readable_editions/kaesong_mirror_interlinear.md)
  - [White Pagoda A & B (65 blocks)](experiments/exp15_interlinear_reader/readable_editions/white_pagoda_AB_interlinear.md)
  - [Empress Xuanyi (1101 CE, Opening & Imperial Columns)](experiments/exp15_interlinear_reader/readable_editions/empress_xuanyi_1101_excerpt.md)

---

## 3. Honest Limitations, Negative Findings & Falsification Record

1. **Zero Speculative Exact Readings Promoted (`BLIND_VALIDATED_READING = 0`):** On the 31 remaining unresolved signs, even after expanding the corpus by +71.4%, onset consonants remain distributionally uncalibrated without bilingual proper-name witnesses (`exp04`/`exp14`). We therefore certify **blind-replicated structural, vocalic, and formulaic profiles** for 5 high-frequency targets (`#227`, `#307`, `#299`, `#232`, `#284`) without inventing phonetic readings.
2. **Tier C (`55.4%` of blocks) Remains Phonologically/Morphologically Readable but Lexically Open:** As quantified honestly in the *Gao Shi* error analysis (`L05` and `L12`), phonetic Khitan personal names, rare native verbs, phonetic ordinals (`1st`), and orthographic title variants (`tai sh.en`) can be pronounced and morphologically parsed (`stem-GEN/INS/DAT/CAUS`), but cannot yet be automatically translated without an expanded historical Khitan onomasticon & verb lexicon.
3. **OCR Index Tier vs. Vector-Exact Tier:** *Xiao Dilu* (`910/1,109` blocks = `82.3%`) and *Yelü Xiangwen* (`1,306/1,611` blocks = `82.5%`) come from scanned Wu & Janhunen (2010) indices; every unverified or colliding coordinate is emitted as an explicit `□` gap barrier (zero guessing), and all `exp14` metrics are reported separately on `explore_v2_vector` vs `explore_v2_full`.
4. **Copyright Hygiene:** None of the 10 open-access PDFs downloaded for verification were committed to git; only clean structured JSON concordances, citations, and reproducible scripts are tracked.

---

## 4. Verification & Reproducibility Checklist

Run from repository root `d:\Dev\BYBLOS\Pismo Małe Kitanów`:
```bash
python -m compileall -q src experiments
python -m unittest discover -s tests -v
python experiments/exp08_literature_reconciliation/run.py
python experiments/exp09_contextual_collocations/run.py
python experiments/exp10_formula_audit/run.py
python experiments/exp11_gap_aware_frontier/run.py
python experiments/exp12_ronatas2026_blind_crosstest/run.py
python experiments/exp13_corpus_expansion/run.py --verify-only
python experiments/exp14_multimodal_decipherment_v2/run.py
python experiments/exp15_interlinear_reader/run.py
python src/render_breakthrough_plates.py
python -m src.khitan_reader --doc "大金皇弟都統經略郎君行記" --format markdown
```

## 5. Next-Phase Roadmap (Toward Complete Translation of the Liao Epitaph Corpus)
1. **Digitize Additional Published Epitaphs (`40+` known Liao inscriptions):** Target vector/critical editions of *Yelü Renxian*, *Daozong*, *Renyi*, *Xiao Zhonggong*, and *Yelü Zongjiao* to push the remaining 31 unresolved signs above `f ≥ 10`.
2. **Resolve the 5 `EXP12`/`EXP14` Vocalic Conflicts Epigraphically:** Systematically collect all rubbing witnesses for `U+18BC4` (`na2` vs `Ce`), `U+18CA7` (`dalu` vs `*döl`), `U+18B50` (`ETERNAL` vs back phonogram), `U+18C0C` (`de2` vs back), and `U+18C7D` (`che` vs `Ca`).
3. **Expand the Khitan Verb & Onomasticon Layer in `src/khitan_reader.py`:** Integrate systematic Liao/Jin personal-name matching from *Liao Shi* biographies and Para-Mongolic verbal root paradigms to lift semantic Tier A+B block coverage from **42.5% → 70%+**.
