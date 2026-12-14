[Ancient Scripts Hub](https://github.com/KubaFracek/ancient-scripts-decipherment-lab)  /  **Khitan Small Script**

# Khitan Small Script Decipherment Lab

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](requirements.txt)
[![Corpus](https://img.shields.io/badge/corpus-19%20inscriptions%20%C2%B7%2013%2C252%20blocks-1b5e20.svg)](data/processed/corpus_v5_ceiling.json)
[![Readability](https://img.shields.io/badge/strict--blind%20reading-70.4%25%20semantic%20%C2%B7%2099.0%25%20signs-0b7285.svg)](experiments/exp24_wsd_and_reader_v3/notes.md)
[![Tests](https://img.shields.io/badge/unit%20tests-31%2F31%20passing-brightgreen.svg)](tests/)
[![Experiments](https://img.shields.io/badge/experiments-exp00--exp26-orange.svg)](experiments/)
[![License: MIT](https://img.shields.io/badge/code%20license-MIT-lightgrey.svg)](LICENSE)
[![Cite](https://img.shields.io/badge/cite-CITATION.cff-9cf.svg)](CITATION.cff)

**By [Jakub Frąckiewicz](https://github.com/KubaFracek)**

> **What is this project?**  
> The **Khitan Small Script** (created 925 CE in the Liao Dynasty) stacks 1 to 7 ancient signs into vertical word blocks encoding an extinct Para-Mongolic language. This open-source laboratory combines **19 gap-aware inscriptions (13,252 blocks / 33,318 signs)**, **three independent blind holdouts**, **100% manual PDF facsimile verification**, and a **Contextual WSD Interlinear Reader (`src/khitan_reader.py`)** to measure what can be rigorously read — and where mathematics stops and archaeology begins.

[Final Monograph (`EXP22–26`)](REPORT_FINAL_CEILING_EXP22_26.md) · [Technical Note (Róna-Tas 2026 Audit)](docs/technical_notes/TECHNICAL_NOTE_RONA_TAS_2026.md) · [2-Minute Reproducibility Guide](docs/technical_notes/REPRODUCIBILITY.md) · [Readable Interlinear Editions](experiments/exp24_wsd_and_reader_v3/readable_editions/) · [Original Monograph (`EXP00–07`)](REPORT.md)

---

## How to Read a Khitan Stone Inscription (Visual Step-by-Step)

Every Khitan glyph below is rendered from real Unicode 13.0 using Andrew West's BabelStone `KhitanSmallLinear.ttf`:

[![Plate IV — How to Read Khitan Small Script Step by Step](assets/khitan_how_to_read_step_by_step.png)](assets/khitan_how_to_read_step_by_step.png)

---

## Latest Milestone (`EXP22`–`EXP26`): 100% Facsimile Audit, Reader v3 WSD & Cognitive Ceiling

[![Plate VII — 100% Facsimile-Verified Audit, Reader v3 WSD & True Cognitive Ceiling](assets/khitan_plate7_conflict_epigraphic_audit.png)](assets/khitan_plate7_conflict_epigraphic_audit.png)

### Headline Verified Results Across All Three Waves (`exp00`–`exp26`)

| Wave & Experiments | Milestone | Headline Verified Metric | Strict Control / Audit |
| :--- | :--- | :--- | :--- |
| **Wave 1 (`exp00`–`exp07`)** | Foundation, Blind `/ö,ü/` Split & Vowel-Overlapping | **8 Wikisource texts (`4,148` blocks)** · Structural Logo/Phono **Blind AUC `0.858`** · Blind `/ö,ü/` vs `/o,u/` split (**$\rho=0.854$, `4.24×` MI**, vs **Ōtake 2017 Table 7 AUC `0.857`**, $p=0.008$) · `U+18CD1` proved `10/10` ZWJ-stripped `qudug` ligature · **8/8** Frostbyrne (2026) proposals falsified. | Frozen 3-epitaph `blind_test_v1` + Basque & Finnish controls (`seed=20261213`). |
| **Wave 2 (`exp08`–`exp15`)** | Gap-Aware Audit, Blind RT2026 Cross-Test & Reader v1 | Removed **98** false gap-crossing pairs (`exp11`) · Blind cross-test of **Róna-Tas (2026) Sec. 19.1** on frozen Kane-only models: **Class AUC `0.889` (`q=0.019`), V-init AUC `0.952`**, **8 corroborated** (incl. `#350 d2` = *mod* 'tree') · Expanded to **11 docs (`7,108` blocks)** with fresh `blind_test_v2` (*Gao Shi*: `(C)V→VC` **`72.7%` non-`i`**, `/ö,ü/` **`91.7%`**). | Zero training leakage; *Langjun* `96%` anchors; *Gao Shi* `84.6%` Top-1 line retrieval. |
| **Wave 3 (`exp16`–`exp26`)** | 19-Text Ceiling, 100% Facsimile Audit & Reader v3 WSD | **19 inscriptions (`13,252` blocks, `+219.5%` vs WS-8, `33,318` signs)** + fresh `blind_test_v3` (*Daozong* 1101 + *Renyi* 1076: **Logo AUC `0.903`, `/ö,ü/` `4.36×` MI**) · **98/99 (`98.99%`)** manual PDF facsimile audit (1 OCR artifact `Dao L26-25` caught & purged; **all 4 vocalic conflicts `#318 *ne`, `#363 *cha`, `#204 *do/*du`, `#141 *döl` 100% confirmed, `q < 0.003`**) · Reader v3 WSD: **50 → 0 errors**, **`70.4%`** strict-blind semantic reading (**`85.7%`** *Daozong*/*Renyi* Chinese parallels, **`100%`** *Langjun* anchors, **`100%`** *Gao Shi* Top-3!). | **31/31 unit tests passing**; zero-leakage LOO quarantine; honest **`0`** unverified novel readings (`BLIND_VALIDATED_READING = 0`). |

---

## Try the Khitan Interlinear Reader v3 Right Now

Decode any of the 19 inscriptions (in strict zero-leakage blind mode or full scholarly mode) or any custom Unicode Khitan Small Script string directly from your terminal:

```bash
pip install -r requirements.txt

# Read Emperor Daozong's Imperial Eulogy (1101 CE) in strict zero-leakage blind mode with SOV clause translation:
python -m src.khitan_reader --doc "Epitaph_for_Emperor_Daozong" --mode strict_blind --exclude-sigla Dao,Ren --translate --format markdown

# Decode a custom Unicode Khitan Small Script phrase:
python -m src.khitan_reader --text "𘲇 𘮝 𘱚𘮒𘲦 𘱛𘳑𘰕 𘬝𘱰𘲦" --translate --format markdown

# Run the complete verification test suite (31 unit tests):
python -m unittest discover -s tests -v
```

---

## Visual Plates Gallery (Typeset in BabelStone Khitan Small Linear)

<details open>
<summary><strong>Plate VI — Full-Sentence SOV Reading (Bilingual Langjun, Blind Daozong 1101 & Xiao Dilu Poetry)</strong></summary>

![Plate VI — Full-Sentence Khitan Reading](assets/khitan_plate6_full_sentence_reading.png)

</details>

<details>
<summary><strong>Plate V — Cracking Tier C (38.3% → 70.4%), Liao Shi Onomasticon & 5-Conflict Trial</strong></summary>

![Plate V — Cracking Tier C & 5-Conflict Trial](assets/khitan_plate5_tierC_and_liaoshi_breakthrough.png)

</details>

<details>
<summary><strong>Plate III — Progression EXP00–EXP15 & Plate I–II Original Script Primer & Glyph Atlas</strong></summary>

| Plate III (`EXP00–EXP15`) | Plate I (Script Primer) | Plate II (Discovery Glyph Atlas) |
|---|---|---|
| ![Plate III](assets/khitan_breakthrough_exp08_15_progress.png) | ![Plate I](assets/khitan_script_primer_blocks.png) | ![Plate II](assets/khitan_glyph_atlas_discoveries.png) |

</details>

---

## Key Documents & Readable Editions

- **Technical Note (Róna-Tas 2026 Audit):** [docs/technical_notes/TECHNICAL_NOTE_RONA_TAS_2026.md](docs/technical_notes/TECHNICAL_NOTE_RONA_TAS_2026.md) (concise 3–4 page summary of blind validations & facsimile-verified phonological conflicts)
- **2-Minute Reproducibility Guide:** [docs/technical_notes/REPRODUCIBILITY.md](docs/technical_notes/REPRODUCIBILITY.md)
- **Complete Final Ceiling Report (`EXP22–26`):** [REPORT_FINAL_CEILING_EXP22_26.md](REPORT_FINAL_CEILING_EXP22_26.md)
- **Clean WSD v3 Interlinear Editions:**
  - [Langjun Xingji (1134 CE — Bilingual, 25/25 anchors)](experiments/exp24_wsd_and_reader_v3/readable_editions/langjun_1134_v3_clean.md)
  - [Epitaph of Yelü Han Gaoshi (~1078 CE — Strict Blind, 100% Top-3)](experiments/exp24_wsd_and_reader_v3/readable_editions/gaoshi_1078_v3_strict_blind.md)
  - [Emperor Daozong Imperial Eulogy (1101 CE — Blind v3 vs Chinese Parallel)](experiments/exp24_wsd_and_reader_v3/readable_editions/daozong_1101_v3_vs_chinese_parallel.md)
  - [Empress Renyi Imperial Eulogy (1076 CE — Blind v3 vs Chinese Parallel)](experiments/exp24_wsd_and_reader_v3/readable_editions/renyi_1076_v3_vs_chinese_parallel.md)
  - [Xiao Chala Last Words (1113 CE — New Vector-Exact v5, 88.1% A+B)](experiments/exp24_wsd_and_reader_v3/readable_editions/xiaochala_1113_v3_interlinear.md)

---

[Credits & Third-Party Notices](NOTICE) · [Contributing](CONTRIBUTING.md) · [Compare All Four Ancient Scripts](https://github.com/KubaFracek/ancient-scripts-decipherment-lab)
