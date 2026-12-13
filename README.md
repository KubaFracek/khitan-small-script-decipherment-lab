# Khitan Small Script Computational Decipherment & Epigraphic Research Lab

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](requirements.txt)
[![Reproducible Seed](https://img.shields.io/badge/seed-20261213-brightgreen.svg)](data/processed/splits.json)
[![Experiments](https://img.shields.io/badge/experiments-exp00--exp07-orange.svg)](experiments/)
[![License: MIT](https://img.shields.io/badge/code%20license-MIT-lightgrey.svg)](LICENSE)
[![CI](https://github.com/KubaFracek/khitan-small-script-decipherment-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/KubaFracek/khitan-small-script-decipherment-lab/actions/workflows/ci.yml)
[![Cite this repository](https://img.shields.io/badge/cite-CITATION.cff-9cf.svg)](CITATION.cff)

A fully reproducible, blind-validated computational, linguistic, and epigraphic investigation of the **Khitan Small Script (KSS, Liao & Jin dynasties, 10th–12th c. CE)** — built with strict anti-hallucination methodology: frozen epitaph-level blind holdout validation (**3 completely unseen inscriptions**), Leave-One-Out calibration against **Daniel Kane (2009)**, shuffled-label permutation nulls, size-matched unrelated-language negative controls (**Basque** & harmonic **Finnish**), and independent external validation against **Masami Ōtake (2017)** and bilingual Chinese–Khitan epigraphy.

> **Full scientific monograph:** **[`REPORT.md`](REPORT.md)**  
> **Master Research Hub:** **[`ancient-scripts-decipherment-lab`](https://github.com/KubaFracek/ancient-scripts-decipherment-lab)**  
> **Companion decipherment labs:** [`byblos-decipherment-lab`](https://github.com/KubaFracek/byblos-decipherment-lab) · [`rongorongo-decipherment-lab`](https://github.com/KubaFracek/rongorongo-decipherment-lab) · [`linear-a-decipherment-lab`](https://github.com/KubaFracek/linear-a-decipherment-lab)

---

## What Does Khitan Small Script Look Like? (Visual Primer for General Readers)

Because **Khitan Small Script** (`Unicode U+18B00–U+18CFF`) is an extinct 10th–12th century script, most web browsers and phones do **not** have a Khitan font installed and display raw characters as empty boxes (`□`). Every glyph below is rendered using Andrew West's authentic **BabelStone Khitan Small Linear** font (`assets/fonts/KhitanSmallLinear.ttf`) so anyone can immediately see what the script looks like and how words are built:

- **It looks like Chinese calligraphy, but works more like Korean Hangul + logograms:** A single Khitan word is written as a compact **vertical block of 1 to 7 smaller signs**, stacked in 2 columns and read **left-to-right, top-to-bottom**.
- **Two kinds of signs live side by side:** **Logograms** represent a whole word in 1 sign (e.g., `GREAT`, `GOLD / JIN`, `SEVEN`), while **phonograms** represent short sounds (`CV`, `VC`, `V`) that stack together to spell Para-Mongolic words and suffixes — for example, `qa + ha + an` stacks into one 3-sign block meaning **`Qaghan` ("Emperor")**.
- **Vowel harmony & vowel overlapping:** Just like Mongolian, front-vowel words take front suffixes (`-en`, `-er`, `-de`) and back-vowel words take back suffixes (`-an`, `-un`), and adjacent `CV → VC` signs inside a block repeat the same vowel (`ha → an`).

### Plate 1 — How Khitan Word Blocks Work & Real 12th-Century Inscription Readings
![How Khitan Small Script Works — Visual Primer](assets/khitan_script_primer_blocks.png)

### Plate 2 — Visual Glyph Atlas of Key Decipherment Discoveries (`exp01`–`exp07`)
![Visual Glyph Atlas of Key Decipherment Discoveries](assets/khitan_glyph_atlas_discoveries.png)

---

## Core Verified Findings (`exp00`–`exp07`, `seed = 20261213`)

| Stage | Investigation | Headline Quantitative Result | Calibration / Blind Control |
|---|---|---|---|
| **`exp00`** | Lossless Unicode Corpus & Splits | **8 inscriptions, 4,148 word blocks, 10,399 graphemes**, 335 observed types (**67 unread types, 240 tokens**). Fixed `U+16FE4` filler splits (30 blocks), NFD combining-diacritic bugs, and **Kane `#380` ZWJ-ligature overwrite** (`𘱛‍𘳑 = qudug` vs `#335 𘱛 = ia`). | Frozen **79.8% / 20.2%** epitaph-level blind split (*Empress Xuanyi 1101*, *Shilu 1100*, *White Pagoda B*) + LOO splits. |
| **`exp01`** | Two-Condition Separation | Purely structural (zero-frequency) **Logogram vs. Phonogram LOO ROC-AUC = `0.8616`**, **Blind ROC-AUC = `0.8578`**. **10/10 (100%)** unsupervised Top-10 suffixes are authentic Para-Mongolic case/plural markers (`-er, -en, -de, -i, -un, -ii, -ud, -n`). Positional grammar: $\chi^2 = 3{,}121.6$ ($p < 10^{-300}$). | 500-perm null AUC = `0.501` (**$p = 0.0020$**). **11/23 (47.8%)** frequent unread signs are logograms, not CV syllables. |
| **`exp02`** | Unsupervised Vowel Harmony | Unlabeled spectral embedding of within-block PPMI recovers Kane Front/Back harmony at **ROC-AUC = `0.8223`** ($p = 0.001$). Blind LOO (`freq >= 10`): **3-way Acc = `69.9%`** (**`75.3%`** at $P \ge 0.50$), **Front/Back AUC = `0.8300`**, **V/VC Shape AUC = `0.7856`**. | 300-perm null 3-way Acc = `42.9%` (**$p = 0.0033$**). Sharp `a` vs `e` exclusion (`PMI = -0.777`) exposes Kane's `o/u` conflation. |
| **`exp03`** | Liao Chinese External Anchors | 1-block Chinese matching is **noise** ($p = 0.482$). **2-block phrase alignment** recovers real Liao titles (`留守 l.iu s.eu`, `太師 tai sh`, `尚書 c.ang sh`, `節度 z.ie du`) at **$11.7\times$ enrichment ($p = 0.0066$)** — proving 1 Chinese character = 1 Khitan block. | 300-perm null on 44 Baxter–Sagart Early Mandarin anchors + 3 unread slots localized in bilingual *Langjun* (1134 CE). |
| **`exp04–05`** | Hybrid Solver & Prior-Work Audit | Full Hybrid LOO (`freq >= 5`, $N=173$): **Primary Vowel = `47.7%`**, **Syllable Shape = `47.1%`**, **Coda Class = `24.0%`** ($5.5\times$ null). **Honest negative:** distributional onset class is uncalibrated ($p = 0.258$). **Audit of `Frostbyrne (2026)`: 8/8 proposals rejected.** | Size-matched ~3,500-form controls: **Middle Mongolian + Dagur** beats **Basque** ($p = 0.0245$) and **harmonic Finnish** ($p = 0.0080$). |
| **`exp06`** | Blind Validation & Frontier | **8/9 (88.9%)** pre-registered unread logograms pass blind validation (`p_init = 1.000`, incl. `U+18CA7 = SEVEN`, *Langjun* `U+18C5D`, human-status root `U+18BB4`, causative root `U+18C52`, calendar compound `U+18B9C`). Blind phonogram features: **2-way VH = `4/4` (100%)**, **Shape = `4/5` (80%)**. | **Information-Theoretic Wall:** **38/67 (56.7%)** of unread types occur only **1–2 times** in public Unicode, where known Kane phonograms collapse to chance (`23.5%` 3-way VH). |
| **`exp07`** | **Vowel-Overlapping Law, Blind `/ö,ü/` Split & Epigraphy** | **Directional `(C)V → VC` Vowel-Overlapping Law:** Train exact vowel match **`54.7%`** ($z=+8.5, p=0.0010$, MI `0.464` bits — $6.7\times$ non-adj), **Blind `51.8%`** ($z=+6.2, p=0.0010$); lifts LOO 5-way vowel prediction to **`57.7%`**. **Blind `/ö,ü/` vs `/o,u/` Split inside Kane (2009):** replicates on 3 unseen epitaphs at **Spearman $\rho = 0.854$ ($p = 0.0010$, `19/21 = 90.5%` sign agreement)**, quadrupling blind 2-way harmony MI **$4.24\times$** (`0.0144 → 0.0610` bits)! **Definitive resolution of `U+18CD1` (`#277`):** `10/10` follow `U+18C5B` (`#335 ia`) as ZWJ-stripped Kane `#380` ligature **`qudug`** (confirmed by bilingual *Xiao Hudujin* `萧胡睹堇 = 𘱛𘳑𘰕`), explaining Frostbyrne (2026)'s false `ra` reading. | **External blind ground truth vs. Masami Ōtake (2017) Table 7 ($N=21$, zero training leakage):** **ROC-AUC = `0.8571` ($p = 0.0080$)** — cleanly separating Kane homographic `u` pairs (`#372 𘲆` = front `/ü/` vs `#245 𘰫` = back `/u, ʊ/`) and confirming `#021 mo` = `*mö` in *mör* ("path"). |

---

## Key Highlight: Blind-Replicated `/ö, ü/` vs. `/o, u/` Split Inside Kane (2009) (`exp07`)

Trained strictly on `explore_train` front-`e` vs. back-`a` co-occurrence log-odds ($H_{\text{fb}}$, zero labels from Ōtake 2017) and validated blindly on 3 held-out epitaphs:

| Grapheme | Unicode | Kane # & Reading | Train `(front_e, back_a)` | Train $H_{\text{fb}}$ | Blind $H_{\text{fb}}$ | Blind-Validated Vowel Class |
|---|---|---|---:|---:|---:|---|
| `𘭱` | `U+18B71` | `#089` `zu` | `(37, 0)` | **`+4.34`** | **`+2.96`** | **Front-Rounded (`*zü / *zö`)** |
| `𘭔` | `U+18B54` | `#066` `tu` | `(14, 0)` | **`+3.38`** | **`+1.11`** | **Front-Rounded (`*tü / *tö`)** |
| `𘬛` | `U+18B1B` | `#019` `iu` | `(11, 0)` | **`+3.15`** | **`+2.96`** | **Front-Rounded (`*yü / *iü`)** |
| `𘬝` | `U+18B1D` | `#021` `mo` | `(27, 1)` | **`+2.94`** | **`+2.73`** | **Front-Rounded (`*mö`, cf. `mo.er` = *mör* "path")** |
| `𘰗` | `U+18C17` | `#224` `mu` | `(8, 0)` | **`+2.85`** | **`+2.73`** | **Front-Rounded (`*mü`)** |
| `𘯆` | `U+18BC6` | `#319` `go` | `(18, 1)` | **`+2.54`** | **`+1.11`** | **Front-Rounded (`*gö`, cf. `go.er` = *göer/ger*)** |
| `𘲆` | `U+18C86` | `#372` `u` | `(28, 7)` | **`+1.37`** | **`+0.78`** | **Front-Rounded (`*ü`)** — *minimal pair vs. `#245` below* |
| `𘰫` | `U+18C2B` | `#245` `u` | `(1, 8)` | **`-1.71`** | **`-2.18`** | **Confirmed Back-Rounded (`/u, ʊ/`, Ōtake `ʊʊ`)** |
| `𘯶` | `U+18BF6` | `#186` `o` | `(9, 39)` | **`-1.39`** | **`-2.17`** | **Confirmed Back-Rounded (`/o/`, Ōtake `oo`)** |
| `𘲰` | `U+18CB0` | `#149` `ju` | `(3, 30)` | **`-2.13`** | **`-2.55`** | **Confirmed Back-Rounded (`/ju/`)** |
| `𘮄` | `U+18B84` | `#118` `qu` | `(0, 7)` | **`-2.69`** | **`-0.48`** | **Confirmed Back-Rounded (`/qu/`, uvular `q`)** |

---

## Visual Results Gallery

| Vowel-Overlapping Law & Blind `/ö,ü/` Split (`exp07`) | Blind Validation & Information Frontier (`exp06`) |
|---|---|
| ![exp07](experiments/exp07_vowel_overlapping_bilingual/exp07_vowel_overlapping_and_ou_split.png) | ![exp06](experiments/exp06_blind_epitaph_validation/exp06_blind_validation_frontier.png) |

| Two-Condition Structural Separation (`exp01`) | Unsupervised Spectral Harmony & Suffixes (`exp02`) |
|---|---|
| ![exp01](experiments/exp01_logo_phono_separation/exp01_logo_phono_separation.png) | ![exp02](experiments/exp02_vowel_harmony_morphology/exp02_vowel_harmony_morphology.png) |

| Liao Chinese External Anchors (`exp03`) | Hybrid Solver Calibration & Basque/Finnish Controls (`exp04`) |
|---|---|
| ![exp03](experiments/exp03_external_anchors_chinese/exp03_external_anchors_chinese.png) | ![exp04](experiments/exp04_anchored_solver_calibration/exp04_anchored_solver_calibration.png) |

| Corpus Audit & Frozen Splits (`exp00`) | Pre-Registered Unread Candidates & Audit (`exp05`) |
|---|---|
| ![exp00](experiments/exp00_corpus_audit/exp00_corpus_overview.png) | ![exp05](experiments/exp05_unread_candidates_and_bilingual_audit/exp05_unread_candidates.png) |

---

## Quick Reproduction

All 8 experiments are 100% deterministic (`SEED = 20261213`) and run end-to-end from the repository root:

```bash
pip install -r requirements.txt
python run_all.py
```

Or run any individual stage directly:

```bash
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_logo_phono_separation/run.py
python experiments/exp02_vowel_harmony_morphology/run.py
python experiments/exp03_external_anchors_chinese/run.py
python experiments/exp04_anchored_solver_calibration/run.py
python experiments/exp05_unread_candidates_and_bilingual_audit/run.py
python experiments/exp06_blind_epitaph_validation/run.py
python experiments/exp07_vowel_overlapping_bilingual/run.py
python src/render_visual_guides.py
```

---

## Repository Layout

```text
khitan-small-script-decipherment-lab/
├── REPORT.md                                       # Complete publication-grade English monograph
├── README.md                                       # Visual primer, glyph atlas & headline findings
├── LICENSE                                         # MIT (code) + external corpus & font attribution
├── requirements.txt                                # Minimal Python dependencies
├── run_all.py                                      # Deterministic one-command pipeline runner
├── MANIFEST.sha256                                 # Cryptographic SHA-256 manifest of all tracked files
├── assets/
│   ├── fonts/KhitanSmallLinear.ttf                 # BabelStone Khitan Small Linear TTF (Unicode U+18B00..U+18CFF)
│   ├── khitan_script_primer_blocks.png             # Plate 1: Layperson visual primer & real inscription blocks
│   └── khitan_glyph_atlas_discoveries.png          # Plate 2: Visual glyph atlas of exp01-exp07 discoveries
├── src/
│   ├── khitan_corpus.py                            # Lossless Wikisource KSS parser & Kane 2009 lexicon
│   ├── comparanda.py                               # Secret History, ILCAA Dagur/Mongolic, Baxter-Sagart MC, UD controls
│   └── render_visual_guides.py                     # Renders authentic KSS visual primer & discovery glyph atlas PNGs
├── data/
│   ├── external/                                   # Downloaded primary corpora (Khitan, Mongolic/Dagur, Middle Chinese)
│   └── processed/                                  # Frozen corpus_blocks.json, kane2009_lexicon.json, splits.json
└── experiments/
    ├── exp00_corpus_audit/                         # Corpus audit, comparanda verification, frozen splits + PNG
    ├── exp01_logo_phono_separation/                # Two-Condition separation, suffixes, positional grammar, alternations + PNG
    ├── exp02_vowel_harmony_morphology/             # Unsupervised spectral VH, LOO VH/shape predictors, suffix paradigms + PNG
    ├── exp03_external_anchors_chinese/             # 1- vs 2-block Liao Chinese title calibration, Langjun bilingual + PNG
    ├── exp04_anchored_solver_calibration/          # Hybrid LOO solver, ablations, permutation/Basque/Finnish controls + PNG
    ├── exp05_unread_candidates_and_bilingual_audit/# Pre-registered unread proposals & Frostbyrne (2026) audit + PNG
    ├── exp06_blind_epitaph_validation/             # Strict blind holdout validation, Xuanyi readings, frontier curve + PNG
    └── exp07_vowel_overlapping_bilingual/          # Vowel-Overlapping Law, blind /ö,ü/ split, Langjun & U+18CD1 + PNG
```
