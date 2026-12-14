# Experiment 14: Multimodal Hybrid Decipherment Solver v2 & Fresh Zero-Leakage Blind Validation on Yelü (Han) Gaoshi (1078 CE)

## 1. Non-Destructive Multi-Layer Lexicon v2 (`data/processed/lexicon_multilayer_v2.json`)
- Total signs indexed: **470** (exact key parity with `kane2009_lexicon.json`, untouched).
- Preserves distinct layers: `kane2009`, `otake2017` (38), `exp07_ou_split` (43), `ronatas2026_full_sec19_1` (390), `exp08_26_proposals` (26), `scout_9_additions` (9), `peng2023` (6), `bai2025` (2), `tamirilaga2025` (3), `qiu2025` (3), `u18c99_parser_fix` (1: `附4`), `contextual_glosses` (8), `exp12_crosstest_verdict` (26), `exp14_blind_validation` (35).

## 2. Module M1: Strict LOO Calibration — EXP04 v1 vs EXP14 Multimodal Solver v2
| Model & Split | N | Exact Top-1 | Exact Top-3 | MRR@10 | 4-Way VH | 3-Way VH | Primary Vowel | Syllable Shape | Coda Class | True MongSG (vs Basq / Finn) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| EXP04 v1 (legacy explore, f≥5) | 172 | 0.0814 | 0.1512 | 0.1298 | - | 0.6296 | 0.4768 | 0.4709 | 0.2400 | +0.0858 (+0.0351 / +0.0251) |
| EXP14 v2 Vector-8 (`explore_v2_vector`, f≥5) | 180 | 0.0667 | 0.1722 | 0.1368 | 0.5786 | 0.6357 | 0.4937 | 0.4833 | 0.2692 | +0.0681 (+0.0302 / +0.0228) |
| EXP14 v2 Full-10 (`explore_v2_full`, f≥5) | 197 | **0.0863** | **0.1777** | **0.1521** | **0.5425** | **0.6405** | **0.5057** | **0.4822** | **0.2105** | **+0.0747** (+0.0545 / +0.0368; p_shuf=0.0010) |
| EXP14 v2 Full-10 (`explore_v2_full`, f≥10) | 175 | **0.0857** | **0.1886** | **0.1584** | **0.5588** | **0.6471** | **0.5359** | **0.4971** | **0.2245** | **+0.0692** (p_vs_basq=0.30553, p_vs_finn=0.16923) |
| Ablation: v1 recipe on `explore_v2_full` (f≥5) | 197 | 0.0914 | 0.1675 | 0.1447 | 0.5425 | 0.6471 | 0.5115 | 0.4822 | 0.2105 | +0.0747 |

## 3. Module M2: Fresh Zero-Leakage Blind Validation on *Epitaph of Yelü Han Gaoshi* (1078 CE, 744 blocks / 1,715 graphemes)
- **B1 (Structural Logogram/Phonogram Classifier on Gao):**
  - `gao_freq >= 2` (n=155, 21 logo / 134 phono): **ROC-AUC = 0.8595**, F1 = 0.5385, **`perm_p = 0.0010`**.
  - `gao_freq >= 3` (n=133, 18 logo / 115 phono): **ROC-AUC = 0.8795**, F1 = 0.5217, **`perm_p = 0.0010`**.
- **B2 (`/ö,ü/` vs `/o,u/` Polarity $H_{\text{fb}}$ Replication on Gao):**
  - Trained on `explore_v2_full` (`gao_n_fb >= 2`, n=30): **Spearman $\rho$ = 0.7576**, **`perm_p = 0.001`**, strong sign agreement = **22/24 (0.9167)**.
  - Trained on `explore_v2_vector` (`gao_n_fb >= 2`, n=30): **Spearman $\rho$ = 0.7625**, **`perm_p = 0.001`**.
  - **Gao 2-way Harmony MI Jump:** `0.0448 -> 0.1323 bits` (**`2.95×`**!); 4-way MI `0.1651 -> 0.2959 bits` (**`1.79×`**!).
- **B3 (Directional `(C)V → VC` Vowel-Overlapping Law on Gao):**
  - Adjacent `(C)V → VC` (n=248, non-i=216): exact vowel match = **0.6694** (non-i **0.7269**), MI = **0.7727 bits**, vs null 0.2143 (**`z = 9.11`, `perm_p = 0.0010`**).
  - Reverse `VC → (C)V`: 0.2963; Non-adjacent within-block: 0.2719.

## 4. Module M2-B4: EXP12's 5 Conflicts & Scout's 9 Newly Resolved Signs on Expanded Corpus
### EXP12's 5 Conflicts Revisited with `DiX`, `Xiang`, and Blind `Gao` Witnesses
- **U+18B50 (`ETERNAL`)**: ws8=12 + OCR=11 + Gao=1 (total=**24**), `p_logo_exp=0.2053`, `p_init=0.708`, H3={'back_ou': 5, 'front_e': 2, 'back_a': 19}, H4={'back_ou': 5, 'front_e': 2, 'back_a': 19}, no_frames
- **U+18CA7 (`dalu (vs CWJ dol)`)**: ws8=9 + OCR=6 + Gao=2 (total=**17**), `p_logo_exp=0.7743`, `p_init=1.0`, H3={'front_e': 4}, H4={'front_e': 4}, MongSG=+1.274 (margin=+0.490, frames=5)
- **U+18BC4 (`na2`)**: ws8=3 + OCR=3 + Gao=1 (total=**7**), `p_logo_exp=0.1082`, `p_init=0.857`, H3={'front_e': 8}, H4={'front_e': 8}, MongSG=+0.113 (margin=+0.200, frames=6)
- **U+18C0C (`de2`)**: ws8=3 + OCR=1 + Gao=0 (total=**4**), `p_logo_exp=0.1219`, `p_init=0.75`, H3={'back_a': 3, 'back_ou': 12, 'front_e': 1}, H4={'back_a': 3, 'back_ou': 12, 'front_e': 1}, MongSG=-0.741 (margin=-0.486, frames=3)
- **U+18C7D (`che`)**: ws8=3 + OCR=0 + Gao=0 (total=**3**), `p_logo_exp=0.3475`, `p_init=1.0`, H3={'back_a': 5, 'front_e': 1}, H4={'back_a': 5, 'front_e': 1}, MongSG=+0.038 (margin=+0.293, frames=2)

### Scout's 9 Newly Resolved Signs on Expanded Corpus
- **U+18C69 (`uid~ud`)**: ws8=4 + OCR=0 + Gao=0 (total=**4**), `p_logo_exp=0.0304`, H4={'back_a': 3}, MongSG=-0.572 (margin=-0.291)
- **U+18CB8 (`l3`)**: ws8=2 + OCR=0 + Gao=0 (total=**2**), `p_logo_exp=0.019`, H4={'back_ou': 1, 'front_e': 1}, MongSG=+0.917 (margin=+0.151)
- **U+18C14 (`ñ`)**: ws8=1 + OCR=0 + Gao=0 (total=**1**), `p_logo_exp=0.1514`, H4={'front_e': 2}, MongSG=+0.420 (margin=-0.028)
- **U+18CD2 (`LUCK4`)**: ws8=1 + OCR=0 + Gao=0 (total=**1**), `p_logo_exp=0.1435`, H4={'front_e': 1}, no_frames
- **U+18BBA (`tumx`)**: ws8=5 + OCR=2 + Gao=0 (total=**7**), `p_logo_exp=0.0153`, H4={'back_a': 3, 'front_e': 2, 'back_ou': 2}, MongSG=+0.080 (margin=+0.083)
- **U+18BB9 (`COMPOSE3 / COMPOSE2`)**: ws8=2 + OCR=2 + Gao=0 (total=**4**), `p_logo_exp=0.2416`, H4={'front_öü': 3, 'front_e': 4}, no_frames
- **U+18BD8 (`gu2`)**: ws8=2 + OCR=3 + Gao=0 (total=**5**), `p_logo_exp=0.0379`, H4={}, MongSG=+0.184 (margin=-0.079)
- **U+18BF3 (`car° / calo`)**: ws8=2 + OCR=5 + Gao=0 (total=**7**), `p_logo_exp=0.6456`, H4={'back_a': 10, 'back_ou': 1}, MongSG=+0.263 (margin=-0.190)
- **U+18CCB (`EIGHTY / nai2`)**: ws8=1 + OCR=1 + Gao=0 (total=**2**), `p_logo_exp=0.8463`, H4={}, no_frames

## 5. Module M3: Unresolved Frontier Evidence Dossiers (`verdict_counts = {'BLIND_VALIDATED_FEATURES_OR_GLOSS': 5, 'EXPANDED_CORPUS_STRUCTURAL_PROFILE': 11, 'HYPOTHESIS_ONLY': 3, 'INSUFFICIENT_DATA': 36}`)
| Unicode | Kane | f(exp/Gao) | Class (`p_logo`) | H4 (`conf`) | Dir Vowel | Top-1 Solver | Verdict |
|---|---|---:|---|---|---|---|---|
| U+18C1B | 227 | 24/1 | LIKELY_LOGOGRAM (0.8792) | front_e (0.31) | e (n=1) | `ju` (SG=+0.88) | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| U+18BB4 | 306 | 22/1 | LIKELY_LOGOGRAM (0.7233) | front_e (0.86) | e (n=18) | `nen` (SG=+0.41) | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| U+18C52 | 326 | 14/0 | LIKELY_PHONOGRAM (0.2629) | back_a (1.00) | a (n=4) | `ta` (SG=+0.10) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18BAC | 299 | 9/2 | LIKELY_PHONOGRAM (0.4865) | back_a (0.63) | a (n=1) | `xua` (SG=+0.48) | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| U+18C20 | 232 | 9/2 | LIKELY_PHONOGRAM (0.4479) | front_e (0.62) | i (n=11) | `qid` (SG=-0.10) | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| U+18B61 | 079 | 8/0 | LIKELY_LOGOGRAM (0.9602) | back_ou (0.38) | u (n=0) | `ku` (SG=+0.00) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18CB7 | 156 | 8/0 | LIKELY_LOGOGRAM (0.5132) | front_e (0.57) | u (n=3) | `hor` (SG=+0.56) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18B9C | 284 | 6/1 | LIKELY_LOGOGRAM (0.8174) | front_öü (0.50) | u (n=0) | `zu` (SG=+0.95) | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| U+18BA3 | 291 | 7/0 | LIKELY_LOGOGRAM (0.8169) | front_öü (0.45) | e (n=2) | `ho` (SG=+0.18) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18B47 | 055 | 6/0 | LIKELY_PHONOGRAM (0.0675) | front_e (0.34) | e (n=5) | `ke` (SG=+0.44) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18B3C | 045 | 5/0 | LIKELY_PHONOGRAM (0.0515) | back_ou (0.91) | u (n=2) | `lu` (SG=-0.31) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18B52 | - | 4/0 | LIKELY_PHONOGRAM (0.2119) | back_ou (0.38) | i (n=0) | `qo` (SG=+0.43) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18B79 | 108 | 4/0 | LIKELY_PHONOGRAM (0.0507) | front_e (0.64) | e (n=5) | `zu` (SG=+0.04) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18C00 | 194 | 4/0 | LIKELY_PHONOGRAM (0.1327) | back_a (0.72) | a (n=2) | `xa` (SG=-0.16) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18C4B | 265 | 4/0 | LIKELY_LOGOGRAM (0.9365) | back_ou (0.38) | u (n=0) | `ku` (SG=+0.00) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18C69 | 343 | 4/0 | LIKELY_PHONOGRAM (0.0304) | back_a (0.86) | a (n=0) | `tai` (SG=-0.11) | **EXPANDED_CORPUS_STRUCTURAL_PROFILE** |
| U+18B5F | 077 | 3/0 | LIKELY_PHONOGRAM (0.0296) | back_ou (0.85) | o (n=2) | `ong` (SG=+0.96) | **HYPOTHESIS_ONLY** |
| U+18BC7 | - | 3/0 | LIKELY_PHONOGRAM (0.0907) | back_a (0.83) | u (n=1) | `ang` (SG=+0.15) | **HYPOTHESIS_ONLY** |
| U+18CC2 | - | 3/0 | LIKELY_PHONOGRAM (0.1071) | back_ou (0.81) | u (n=1) | `au` (SG=-0.31) | **HYPOTHESIS_ONLY** |
| U+18B11 | 012 | 0/1 | - (None) | - | - | - | **INSUFFICIENT_DATA** |
| U+18BEB | - | 0/1 | - (None) | - | - | - | **INSUFFICIENT_DATA** |
| U+18CA8 | - | 0/1 | - (None) | - | - | - | **INSUFFICIENT_DATA** |
