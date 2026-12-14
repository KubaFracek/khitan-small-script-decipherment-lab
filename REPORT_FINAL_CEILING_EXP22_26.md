# Khitan Small Script Decipherment — Final Wave (`EXP22`–`EXP26`): 100% Facsimile Audit, True Open-Source Ceiling & Contextual WSD

**Repository:** `KubaFracek/khitan-small-script-decipherment-lab` (`main`)  
**Author:** Jakub Frąckiewicz  
**Date:** 2026-12-14  
**Verification Status:** `compileall` = 0 · **31/31 unit tests passing** · `git diff --check` = 0 · **0 copyrighted PDFs in git** · **0 legacy experiments (`exp00`–`exp07`) modified**.

---

## Executive Verdict: Facsimile Audit, True Open-Source Ceiling & Honest Boundaries

The third and final research wave (`EXP22`–`EXP26`) closed the laboratory under maximum epigraphic and statistical rigor, establishing three definitive conclusions:

### 1. 100% Manual Visual Facsimile Audit on Original PDF Scans (`exp22`) — Zero OCR Artifacts Retained
Every non-vector scan witness supporting the 5 Róna-Tas (2026) conflict signs (`68` witnesses) and top-5 frontier signs (`31` witnesses) was inspected directly on high-DPI PDF scans of *Chinggeltei et al. (1985)* and *Wu & Janhunen (2010)* (**99 scan witnesses total**):
* **Empirical scan pipeline accuracy:** WJ2010 = **47/47 (`100.00%`)**, Chinggeltei 1985 = **51/52 (`98.08%`)**, combined = **98/99 (`98.99%`)**.
* **1 real OCR artifact caught & purged:** `Dao L26-slot25` for `U+18B50 (#063)` (digit template confused `道 20—25` with `道 26—25`; the actual facsimile on Ch85 p. 524 prints `#243 礼`). After removing it, `#063` shows `13/39 (33.3%)` non-initial occurrences (`p = 0.0335, q = 0.0435`), and excluding damaged dashed-box `Xu L48-19` yields `q = 0.0667` — honestly classified as borderline `DUAL_LOGO_PHONO`.
* **ALL 4 vocalic conflicts with Róna-Tas (2026, Sec. 19.1) survive 100% visual facsimile audit with ZERO OCR artifacts (`BH-FDR q < 0.003` in both primary and ultra-strict sets):**
  1. **`#318` (`U+18BC4`, `na2` → `*ne`):** `11/11` confirmed (`0/12` back harmony `q = 1.30e-06`, `0/7` `(C)V→VC` for `a` `q = 2.78e-03`, plus 2 additional front-harmonic witnesses on WJ2010 p. 356).
  2. **`#363` (`U+18C7D`, `che` → `*cha`):** `12/12` confirmed (`0/11` `(C)V→VC` for `e`, `10× a`, `q = 1.18e-04`; `2/19` front harmony `q = 8.03e-06`; including blind *Renyi* `L25-12` zoom-confirmed on Ch85 p. 508).
  3. **`#204` (`U+18C0C`, `de2` → `*do/*du`):** `9/9` confirmed (`2/20` front harmony vs `18/20` back, `q = 4.76e-06`; unique blocks `0/5`, `q = 0.0084`).
  4. **`#141` (`U+18CA7`, `dalu` → retain `SEVEN`, revise pronunciation toward `*döl`):** `30/30` confirmed (`30/30` block-initial across 12 epitaphs, yet `0/6` back harmony = `6/6 front_e`, `q = 6.85e-04`; ultra-strict `0/5`, `q = 2.62e-03`).

### 2. Physical Corpus Ceiling `v5` (`exp23`), Reader v3 WSD Purity (`exp24`) & Formal Cognitive Boundary (`exp25`)
* **Maximum Open-Access Corpus Ceiling (`corpus_v5_ceiling.json`):** **19 inscriptions, 13,252 legible blocks (+219.5% vs WS-8), 33,318 graphemes, 402 unique signs** — adding the vector-exact ***Xiao Chala* (1113 CE, 84 blocks / 204 graphemes with Chinese parallel)** decoded via exact `Menksoft-khitan-1` font mapping in Wu (2018). The remaining 10/17 pre-2020 PDFs contain raster rubbings without numerical concordances, defining the physical open-access digitization boundary.
* **Contextual WSD in Reader v3 (`exp24`):** On a deterministic stratified 200-block quality audit, exotic/out-of-domain, homophony, and POS-incompatible gloss errors dropped from **`50/200 (25.0%)` → `0/200 (0.0%)`** (50 fixed, 0 regressions, **31/31 unit tests passing**), eliminating collisions such as `hur.u = "dendrobium"` and `eu.n = "to die"` in *Langjun* L01.
* **First Quantitative `blind_test_v3` Benchmark Against Complete Chinese Parallel Eulogies (`daozong_renyi_chinese_parallels.json`):** Under strict zero-leakage quarantine (`strict_blind -Dao -Ren`), Reader v3 recovers **`48/56 (85.7%)`** Classical Chinese parallel anchors (**Daozong 29/32 = `90.6%`**, section-localized **$p = 0.0110$**; **Renyi 19/24 = `79.2%`**), and achieves **`88.1%` semantic A+B coverage** (`99.51%` token readability) on newly added *Xiao Chala* (1113).
* **Formal Heaps' Law Ceiling (`exp25` — "Where Math Stops and Archaeology Begins"):**
  - The grapheme inventory is strongly saturated: **$\beta_g = 0.1704$ ($R^2 = 0.9838$)** (`402/470` Unicode KSS signs already attested).
  - The word-block lexicon stays open: **$\beta_b = 0.7687$ ($R^2 = 0.9997$)**, with **`24.31%` corpus hapax legomena (`3,222 / 13,252` blocks at `f = 1`)** (`34.14%` at `f ≤ 2`).
  - This maps nearly 1:1 onto the remaining **`27.17%`** `Tier C` blocks in strict-blind `v5` (`70.40%` semantic A+B coverage). Digitizing the remaining ~25 print-only Liao/Jin epitaphs (~65k tokens) is projected to lift `unres31` signs at `f ≥ 10` from `10` to `~18.8/31` and semantic A+B toward **~78–82%**, while the **final ~18–22% (rare personal names, hapax verbs, poetic reduplications, unattested onset consonants)** requires new bilingual archaeological discoveries.

### 3. Technical Notes & Reproducibility Documentation (`docs/technical_notes/`)
1. **[TECHNICAL_NOTE_RONA_TAS_2026.md](docs/technical_notes/TECHNICAL_NOTE_RONA_TAS_2026.md)** — Concise 3–4 page technical summary of blind validations, 100% facsimile-verified vocalic conflicts, Unicode errata, and explicit zero results.
2. **[REPRODUCIBILITY.md](docs/technical_notes/REPRODUCIBILITY.md)** — 1-page terminal verification guide to reproduce every metric in ~2 minutes.
3. **[Plate VII — Facsimile Audit, Reader v3 WSD & True Ceiling](assets/khitan_plate7_conflict_epigraphic_audit.png)** — Single-page visual summary rendered in BabelStone `KhitanSmallLinear.ttf`.

---

![Plate VII — 100% Facsimile Audit, Reader v3 WSD & True Cognitive Ceiling](assets/khitan_plate7_conflict_epigraphic_audit.png)

---

## Executive Technical Summary (`EXP22`–`EXP25`)

| Experiment | Focus | Key Verified Result | Artifacts |
|---|---|---|---|
| **`exp22`** | 100% Manual Facsimile Audit of 5 Conflicts + Top-5 Frontier | **98/99 (`98.99%`)** block-exact on PDF scans (`WJ2010: 47/47 = 100%`, `Ch85: 51/52 = 98.1%`); **1 OCR artifact (`Dao L26-25`) caught & purged**. All **4/4** vocalic conflicts (`#318`, `#363`, `#204`, `#141`) survive primary & ultra-strict BH-FDR (`q < 0.003`); `#063` primary `q=0.0435` / strict `q=0.0667`. | [notes.md](experiments/exp22_visual_epigraphic_audit/notes.md) · [ledger](experiments/exp22_visual_epigraphic_audit/verified_conflict_witnesses.json) · [lexicon_v4](data/processed/lexicon_multilayer_v4_verified.json) |
| **`exp23`** | True Open-Access Corpus Ceiling (`v5`) & *Daozong*/*Renyi* Parallels | **19 inscriptions, 13,252 blocks (+219.5% vs WS-8), 33,318 graphemes** (+ vector-exact *Xiao Chala* 1113, 84B via exact `Menksoft-khitan-1` TTF decoding); complete Classical Chinese stone eulogies for *Daozong* (36L, 32 anchors) & *Renyi* (33L, 24 anchors). | [notes.md](experiments/exp23_corpus_v5_maximum_ceiling/notes.md) · [PNG](experiments/exp23_corpus_v5_maximum_ceiling/exp23_scaling_ceiling_curve.png) |
| **`exp24`** | Contextual WSD & Reader v3 + Chinese Parallel Benchmark | 200-block WSD audit: **`50/200 (25.0%) → 0/200 (0.0%)` errors**; **31/31 tests OK**. Blind *Daozong*/*Renyi* Chinese parallels: **`48/56 (85.7%)`** (*Daozong* `29/32 = 90.6%`, section-loc `p=0.011`). Full `v5` strict-blind A+B = **`70.40%`**; *Xiao Chala* **`88.1%`** A+B. | [notes.md](experiments/exp24_wsd_and_reader_v3/notes.md) · [editions](experiments/exp24_wsd_and_reader_v3/readable_editions/) · [PNG](experiments/exp24_wsd_and_reader_v3/exp24_wsd_and_v3_benchmark.png) |
| **`exp25`** | Formal Heaps/Zipf Scaling & Archaeological Ceiling | Graphemes saturate ($\beta_g = 0.1704, R^2 = 0.984$); word blocks stay open ($\beta_b = 0.7687, R^2 = 0.9997$; **`24.31%` hapax blocks**). Full ~45 known epitaphs (~65k tokens) projected to lift `unres31 f≥10` `10 → ~18.8/31` (~78–82% A+B), leaving final ~18–22% behind the archaeological bilingual wall. | [notes.md](experiments/exp25_true_ceiling_analysis/notes.md) · [PNG](experiments/exp25_true_ceiling_analysis/exp25_true_ceiling_curves.png) |
