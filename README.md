# Khitan Small Script Computational Decipherment Lab

A fully reproducible, blind-validated computational, linguistic, and epigraphic research pipeline investigating the **Khitan Small Script (KSS, Liao & Jin dynasties, 10th–12th c. CE)** — specifically separating logograms from phonograms and grammatical suffixes, discovering Para-Mongolic vowel harmony unsupervised, calibrating an anchored cross-reading & Mongolic/Dagur/Chinese cognate solver against shuffled-label and unrelated-language controls (**Basque** & **Finnish**), auditing prior automated proposals, and blindly validating unread-grapheme constraints on **3 completely held-out epitaphs**.

> **Full scientific write-up:** see [`REPORT.md`](REPORT.md).

---

## Key Verified Findings (`exp00`–`exp07`, `seed = 20261213`)

1. **Lossless Corpus & Dual Blind Splits (`exp00`):** Parsed all 8 public Unicode KSS inscriptions from `wikisource.org` (**4,148 word blocks, 10,399 grapheme tokens, 335 observed types, 67 undeciphered types**), fixing `U+16FE4` filler block-splitting (30 blocks), Kane 2009 `NFD` combining-diacritic phonology bugs, and the Kane `#380` ZWJ-ligature overwrite (`𘱛‍𘳑 = qudug` vs `#335 𘱛 = ia`). Froze a **79.8% / 20.2% epitaph-level blind split** (*Empress Xuanyi 1101*, *Grand Preceptor Shilu 1100*, *White Pagoda B* = 806 blocks, 2,099 graphemes locked until `exp06`) plus strict Leave-One-Out splits on Kane (2009).
2. **Two-Condition Structural Separation (`exp01`):** Purely structural (zero-frequency) Logogram vs. Phonogram classification achieves **LOO ROC-AUC = 0.8616** ($p = 0.0020$) and generalizes to the 3 unseen held-out epitaphs at **Blind ROC-AUC = 0.8578**. Nearly **half (11/23)** of frequent unread graphemes (`freq >= 3`) are **logograms**, not CV phonograms. Our unsupervised suffix score achieves **10/10 (100%) precision** at Top-10, recovering `-er, -en, -de, -i, -un, -ii, -ud, -n`.
3. **Unsupervised Vowel Harmony & Kane `o/u` Discovery (`exp02`):** Spectral embedding of the unlabeled within-block PPMI graph recovers Front/Back harmony at **ROC-AUC = 0.8223** ($p = 0.001$). Blind LOO anchored prediction (`freq >= 10`) achieves **69.9% 3-way accuracy** (**75.3%** at $P \ge 0.50$), **Front/Back AUC = 0.8300** ($p = 0.0033$), and **V/VC vs. C-initial Shape AUC = 0.7856**.
4. **Liao Chinese External Anchors (`exp03`):** 1-block Chinese matching fails permutation calibration ($p = 0.482$), whereas **2-block phrase alignment** recovers authentic Liao titles (`留守 l.iu s.eu`, `太師 tai sh`, `尚書 c.ang sh`, `節度 z.ie du`) at **$11.7\times$ enrichment ($p = 0.0066$)** — proving the 1-Chinese-character-per-Khitan-block rule.
5. **Hybrid Solver Calibration & Unrelated-Language Controls (`exp04`–`exp05`):** Full Hybrid LOO (`freq >= 5`, $N=173$) achieves **Exact Primary Vowel = 47.7%**, **Syllable Shape = 47.1%**, and **Coda Class = 24.0%** ($5.5\times$ null), while honestly proving **onset class is uncalibrated distributionally** ($p = 0.258$). On size-matched lexicons (~3,500 forms), true Kane readings yield higher `SeqGain` on **Middle Mongolian + Dagur** than on **Basque** ($p = 0.0245$) and **harmonic Finnish** ($p = 0.0080$). An independent audit of `Frostbyrne (2026)` rejects **8/8 proposals**.
6. **Blind Validation & Information-Theoretic Frontier (`exp06`):** **8/9 (88.9%)** pre-registered unread logograms pass blind validation (`p_init = 1.000`, incl. `U+18CA7 = SEVEN`, `U+18C5D` in *Langjun*, front human-status root `U+18BB4`, causative root `U+18C52`, calendar compound `U+18B9C`). Blind phonogram feature generalization: **2-Way VH = 4/4 (100%)**, **Shape = 4/5 (80%)**. **Exact Wall:** **38/67 (56.7%)** of unread types occur only **1–2 times** in the public Unicode corpus — below the empirical floor where known Kane phonograms collapse to chance (`23.5%` 3-way VH).
7. **Directional Vowel-Overlapping Law, Blind `/ö,ü/` vs `/o,u/` Split & Epigraphic Resolution (`exp07`):**
   - **Khitan `(C)V → VC` Vowel-Overlapping Law:** Train exact vowel match **54.7%** ($z=+8.5, p=0.0010$, MI `0.464` bits — $6.7\times$ higher than non-adjacent pairs), **Blind 51.8%** ($z=+6.2, p=0.0010$); lifts LOO 5-way primary-vowel prediction to **57.7%** (`n_dir >= 2`).
   - **Blind Discovery of Front-Rounded (`/ö, ü, ɵ/`) vs. Back-Rounded (`/o, u/`) Inside Kane (2009):** Replicates across the 3 completely unseen epitaphs at **Spearman $\rho = 0.854$ ($p = 0.0010$)** with **19/21 (90.5%)** sign agreement, quadrupling unseen-epitaph 2-way harmony MI **$4.24\times$** (`0.0144 → 0.0610` bits) and validating blindly against **Masami Ōtake (2017) Table 7** at **ROC-AUC = 0.8571 ($p = 0.0080$)** (e.g., splitting Kane homographic `#372 𘲆` = front `/ü/` vs `#245 𘰫` = back `/u, ʊ/`, and reclassifying `#021 mo` $\rightarrow$ `*mö` in `mör` "path").
   - **Definitive Epigraphic Proof for `U+18CD1 𘳑` (`#277`):** **10/10** corpus occurrences follow `U+18C5B` (`#335 ia`), proving it is the ZWJ-stripped right half of Kane `#380` ligature **`qudug`** (confirmed by BabelStone ZWJ spec & bilingual *Xiao Hudujin* `萧胡睹堇 = 𘱛𘳑𘰕 = qudug-in`), explaining why ZWJ-stripping tricks automated models (including Frostbyrne 2026) into predicting `ra`.

![Vowel-Overlapping Law & Blind /ö,ü/ vs /o,u/ Discovery](experiments/exp07_vowel_overlapping_bilingual/exp07_vowel_overlapping_and_ou_split.png)

---

## Repository Structure

```
Pismo Małe Kitanów/
├── REPORT.md                                    # Full publication-grade English report
├── README.md                                    # This overview
├── src/
│   ├── khitan_corpus.py                         # Lossless Wikisource KSS parser & Kane 2009 lexicon
│   └── comparanda.py                            # Secret History, ILCAA Dagur/Mongolic, Baxter-Sagart MC, UD controls
├── data/
│   ├── external/                                # Downloaded primary corpora (Khitan, Mongolic/Dagur, Middle Chinese)
│   └── processed/                               # Frozen corpus_blocks.json, kane2009_lexicon.json, splits.json, caches
└── experiments/
    ├── exp00_corpus_audit/                      # Corpus audit, comparanda verification, frozen splits + PNG
    ├── exp01_logo_phono_separation/             # Two-Condition separation, suffixes, positional grammar, alternations + PNG
    ├── exp02_vowel_harmony_morphology/          # Unsupervised spectral VH, LOO VH/shape predictors, suffix paradigms + PNG
    ├── exp03_external_anchors_chinese/          # 1- vs 2-block Liao Chinese title calibration, Langjun bilingual + PNG
    ├── exp04_anchored_solver_calibration/       # Hybrid LOO solver, ablations, permutation/Basque/Finnish controls + PNG
    ├── exp05_unread_candidates_and_bilingual_audit/  # Pre-registered unread proposals & Frostbyrne (2026) audit + PNG
    ├── exp06_blind_epitaph_validation/          # Strict blind holdout validation, Xuanyi readings, frontier curve + PNG
    └── exp07_vowel_overlapping_bilingual/       # Vowel-Overlapping Law, blind /ö,ü/ vs /o,u/ split, Langjun & U+18CD1 + PNG
```

## Quick Reproduction

```powershell
python experiments/exp00_corpus_audit/run.py
python experiments/exp01_logo_phono_separation/run.py
python experiments/exp02_vowel_harmony_morphology/run.py
python experiments/exp03_external_anchors_chinese/run.py
python experiments/exp04_anchored_solver_calibration/run.py
python experiments/exp05_unread_candidates_and_bilingual_audit/run.py
python experiments/exp06_blind_epitaph_validation/run.py
python experiments/exp07_vowel_overlapping_bilingual/run.py
```
