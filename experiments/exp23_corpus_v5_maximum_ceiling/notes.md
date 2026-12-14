# Experiment 23: Open-Access KSS Corpus Ceiling (`corpus_v5_ceiling.json`) & `blind_test_v3` Chinese Parallels

**Mode:** `verify_only_existing_v5` · **Seed:** `20261213` · **All 18 `v4` docs preserved identically:** `True`

## 1. Key Findings — Reaching the True Open-Access Digitization Ceiling
- **Corpus v5 Ceiling (`data/processed/corpus_v5_ceiling.json`):** **19 inscriptions**, **13,252 legible blocks** (`+219.48%` vs WS-8 `4,148`; `+84` blocks vs v4 `13,168`), **33,318 legible graphemes**, **402 unique grapheme types**.
- **New High-Fidelity Addition (`Epitaph_for_Xiao_Chala_Excerpt`, 1113 CE):** Extracted from native vector TrueType font (`DTMCXR+Menksoft-khitan-1`) in Wu Yingzhe (2018, *Philology of the Grasslands*, Brill, pp. 384–393): **Line 5 (19 canonical blocks) + Lines 11–13 'Last Words' (65 canonical blocks) = 84 blocks / 204 graphemes** (`vector_exact`), accompanied by exact parallel Classical Chinese text. All 125 Wu (2018) PUA codepoints were shape-verified 1-to-1 against Unicode 13.0 (`KhitanSmallLinear` TTF, median NCC `0.890`, 14/14 lowest-NCC stroke-for-stroke visually verified) and validated blindly on Wu (2018) p. 388 *Yelü Xiangwen* L34–35 (**17/18 = 94.4%** verbatim in `corpus_v4`, 100% of attested non-lacuna tokens; 63/84 = 75.0% of *Xiao Chala* blocks attested verbatim in `v4`). *Provenance caveat recorded:* Liu Fengzhu (2014, 2015) questioned the rubbing's authenticity, whereas Wu Yingzhe (2018) treats it as authentic.
- **Why `13,252` Blocks Is the Physical Open-Access High-Fidelity Wall (`>= 90%` Precision):**
  1. **Multilingual Wikisource (`Category:Khitan small script`):** Confirmed exhaustively at exactly **8 inscriptions** (all in WS-8).
  2. **Chinggeltei et al. (1985) (*Qidan Xiaozi Yanjiu*, 872 pp.):** Complete TOC & concordance audit confirms all **9 major inscriptions** are already digitized (7 in `v4` + 2 in WS-8 `vector_exact`). Only minor Sec. 10 fragments remain (pp. 618–626: *Balahada Cave* `洞₁–₃` ~74B with 32% subscript collision, *Qingling Murals* `画 I–XXVI` mostly damaged, plus 4–20B mirror/coin/tally fragments).
  3. **Pre-2020 Scanned Journal Editions (10 audited PDFs + 352-entry Altaica catalog):** Because Unicode 13.0 only standardized Khitan Small Script (`U+18B00–U+18CFF`) in March 2020, pre-2020 Chinese journal editions (*Yelü Zongjiao*, *Xiao Jushi*, *Yelü Fubushu*, *Taishuzu*, *Yelü Zhixian*, *Yelü Yongning*, etc.) publish KSS inscriptions exclusively as raster hand-drawn calligraphic facsimiles (`摹本`) or stone rubbings (`拓本`) with zero numeric ID grids and zero vector fonts — below the `>= 90%` automated fidelity threshold. Comprehensive printed compendia (Liu Fengzhu 2014; Chinggeltei et al. 2017) remain copyrighted print-only monographs.

## 2. Scaling Trajectory (`WS-8 → v3 → v4 → v5`)
| Stage | Docs | Legible Blocks | Legible Graphemes | Unique Types | `orig67` (`f≥5`/`f≥10`) | `unres31` (`f≥5`/`f≥10`) |
|---|---:|---:|---:|---:|---|---|
| `WS-8` (EXP00) | 8 | 4,148 | 10,399 | 335 | 19 / 5 | 9 / 2 |
| `v3` (EXP13) | 11 | 7,108 | 17,663 | 366 | 25 / 13 | 11 / 5 |
| `v4` (EXP16) | 18 | 13,168 | 33,114 | 402 | 45 / 27 | 19 / 10 |
| **`v5` Ceiling (EXP23)** | **19** | **13,252** | **33,318** | **402** | **46 / 27** | **19 / 10** |

### 5 Conflict Signs (`WS-8 → v3 → v4 → v5`)
| Codepoint | RT2026 | WS-8 | v3 | v4 | v5 Total | Δ (`v5-v4`) |
|---|---|---:|---:|---:|---:|---:|
| `U+18BC4` | `na2` | 3 | 7 | 11 | **11** | +0 |
| `U+18CA7` | `dalu` | 9 | 17 | 30 | **30** | +0 |
| `U+18B50` | `ETERNAL` | 12 | 24 | 40 | **40** | +0 |
| `U+18C0C` | `de2` | 3 | 4 | 9 | **9** | +0 |
| `U+18C7D` | `che` | 3 | 3 | 12 | **12** | +0 |

## 3. Classical Chinese Parallels for Frozen `blind_test_v3` (`data/processed/daozong_renyi_chinese_parallels.json`)
- **Emperor Daozong (`道宗仁聖大孝文皇帝哀冊`, 1101 CE):** Complete **36-line (1,140-char)** authentic Classical Chinese stone eulogy transcribed directly from Chinggeltei et al. (1985) pp. 532–538 (composed by Grand Councillor Yelü Yan `耶律儼`; Khitan parallel composed by Yelü Gu `耶律固`), segmented into **5 thematic sections** with **32 structured benchmark anchors** (eras `壽昌/乾統/清寧`, sexagenary `辛巳` 1101 CE, titles, `永福陵/慶陵`, heir `延禧`, `Liao Shi` Vol. 21/26 & Kane 2009 cross-validation notes).
- **Empress Renyi (`仁懿皇后哀冊`, 1076 CE):** Complete **33-line (757-char)** authentic Classical Chinese stone eulogy transcribed directly from Chinggeltei et al. (1985) pp. 510–515 (composed by Grand Councillor Yelü Xiaojie `耶律孝傑`; Khitan L32 parallel composed by Chen Fu `陳甫`), segmented into **5 thematic sections** with **24 structured benchmark anchors** (eras `大康/清寧`, sexagenary `丙辰` 1076 CE, `皇太后/皇帝弘基`, `慶州/興陵`, age 62 in Khitan L12, `Liao Shi` Vol. 71 & Kane 2009 cross-validation notes).

## 4. Comprehensive Audit of 17 Candidate Open-Access PDFs
| PDF | Pages | Encoding / Scan Type | Classification |
|---|---:|---|---|
| `Wu_2018_Xiao_Chala_Last_Words.pdf` | 14 | Native vector TTF (DTMCXR+Menksoft-khitan-1, 559 PUA chars, 125 unique) | `DIGITIZABLE_HIGH_FIDELITY` |
| `Chinggeltei_1985_Qidan_Xiaozi_Yanjiu.pdf` | 872 | Scanned monograph with structured numeric concordance grid (pp. 157-489) + Chinese eulogy plates (pp. 510-515, 532-538) | `EXHAUSTED_IN_V4_PLUS_CHINESE_PARALLELS` |
| `Wu_2012_Hudujin.pdf` | 35 | Native vector TTF (Menksoft--khitan-1, 1,038 PUA chars) | `ALREADY_IN_CORPUS_VECTOR_EXACT` |
| `Shimunek_2017_Xuanyi.pdf` | 20 | Native vector TTF (BabelStoneKhitanSmallGlyphs + Menksoftkhitan1, 880 PUA chars) | `ALREADY_IN_CORPUS_VECTOR_EXACT` |
| `Liu_Yu_1981_Xiao_Zhonggong.pdf` | 3 | Scanned 3-page Chinese research note (image-only) | `ALREADY_IN_CORPUS_CH85` |
| `Kane_2009_Kitan_Language_and_Script.pdf` | 320 | Native vector text (legacy QIDAN custom font + Latin transcription) | `REFERENCE_AND_ALREADY_IN_CORPUS` |
| `Shimunek_2007_MA_Thesis.pdf` | 160 | Native vector text (phonological reconstruction & ~150-entry wordform glossary) | `REFERENCE_GLOSSARY_ONLY` |
| `Liu_2010_Yelu_Zongjiao.pdf` | 17 | Scanned journal (Wenshi 2010/4): hand-drawn calligraphic facsimile columns (摹本, pp. 219-226) | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Guo_Liu_2009_Xiao_Jushi.pdf` | 31 | Scanned journal (Wenshi 2009/1): hand-drawn calligraphic facsimile columns (摹本, pp. 245-257) | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Gai_Liu_2008_Yelu_Fubushu.pdf` | 31 | CNKI scan with Chinese-only OCR layer; KSS text is scanned hand-drawn facsimile (摹本, pp. 99-111, 0 PUA/KSS/3-digit codes) | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Han_1991_Yelu_Renxian.pdf` | 9 | CNKI scan with noisy Chinese OCR; commentary + 56-glyph phonetic table only | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Wu_2002_Yelu_Renxian.pdf` | 6 | CNKI scan; selective word commentary with inline raster KSS words | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Zhao_Bao_2001_Yelu_Zhixian.pdf` | 4 | CNKI scan (Minzu Yuwen 2001): 1-page tiny hand-drawn damaged facsimile (p. 40) + Chinese epitaph (p. 41) | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Zheng_2002_Yelu_Yongning.pdf` | 5 | CNKI scan (Minzu Yuwen 2002): 1-page low-contrast stone rubbing scan (拓本, p. 81) | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Han_Yoshimoto_2007_Liangguowang.pdf` | 5 | Scanned Chinese genealogical & chronological commentary only | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Qinggele_Liu_2003_Taishuzu.pdf` | 8 | CNKI scan (Minzu Yuwen 2003/5): Chinese parallel eulogy (p. 16) + 3-page dense hand-drawn KSS facsimile (摹本, pp. 17-19) | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |
| `Aisin_2010_Hudugu_Guangling.pdf` | 8 | Scanned Japanese translation & historical commentary only | `INACCESSIBLE_OR_LOW_FIDELITY_CEILING` |

![Experiment 23 Open-Access Corpus Scaling Ceiling](exp23_scaling_ceiling_curve.png)
