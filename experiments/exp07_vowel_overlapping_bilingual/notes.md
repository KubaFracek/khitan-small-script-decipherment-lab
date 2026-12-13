# EXP07 Notes — Vowel-Overlapping Law, Blind /ö, ü/ vs /o, u/ Split, and Bilingual Epigraphic Resolution

## G1. Directional Vowel-Overlapping Law (`(C)V1 -> V1C`)
- **Explore Train (`N=1420` `(C)V -> VC` pairs):** Exact primary-vowel match = **54.7%** (non-`i`: **61.1%**, 3-way harmony: **66.0%**), vs permutation null **21.5%** (`z = +8.52`, `p = 0.0010`), MI = **0.464 bits** (`p = 0.0010`).
- **Blind Test (`N=388` pairs on 3 unseen epitaphs):** Exact primary-vowel match = **51.8%** (non-`i`: **58.3%**), vs null **22.1%** (`z = +6.17`, `p = 0.0010`).
- Reverse direction (`VC -> (C)V`): Train **20.1%** (MI = 0.163 bits); Non-adjacent within-block: **29.1%** (MI = 0.069 bits).
- **LOO 5-Way Primary Vowel Calibration (`freq >= 10`, `N=123`):**
  - Bag-of-graphemes only: **49.6%** 5-way vowel, **61.1%** 3-way harmony
  - Directional Vowel-Overlapping + Bag Combined: **53.7%** 5-way vowel (**57.7%** when `n_dir >= 2`), **62.0%** 3-way harmony

## G2. Blind Discovery of Front/Central-Rounded (`/ö, ü, ɵ/`) vs Back-Rounded (`/o, u/`) Inside Kane (2009)
- Scored **43** Kane `o/u` phonograms (`train_n_fb >= 5`) purely from `explore_train` front-`e` vs back-`a` co-occurrence log-odds `H_fb`.
- Subclasses discovered: `{'CANDIDATE_FRONT_ROUNDED_oe_ue': 14, 'LEAN_FRONT_ROUNDED': 5, 'NEUTRAL_OR_MIXED': 7, 'LEAN_BACK_ROUNDED': 7, 'CONFIRMED_BACK_ROUNDED_o_u': 10}`.
- **Blind Validation 1 (3 Unseen Epitaphs, `N=27`):** Spearman `rho = 0.854` (perm `p = 0.0010`), Pearson `r = 0.821`, Strong-polarity sign agreement = **19/21 (90.5%)**.
- **Blind Validation 2 (External Ground Truth — Otake 2017 Table 7 & Table 4, `N=21`):** All Front/Palatalized vs Plain Back ROC-AUC = **0.857** (`p = 0.0080`); **Strictly inside rounded vowels (`N=8`):** ROC-AUC = **0.750** (`p = 0.2308`).
- **Blind Validation 3 (Para-Mongolic Cognate Vowel Frontness):** 2x2 contingency = `[[4, 15], [0, 3]]`, Fisher OR = `inf`, one-sided `p = 0.52987`.
- **Blind Epitaph 2-Way Harmony Gain:** Splitting Kane's `o/u` bucket raises blind 2-way front/back harmony MI from **0.0144 bits** to **0.0610 bits** (**4.24x** gain!).

## G3. Epigraphic & Bilingual Resolution of Top Unread Signs
- **U+18CD1 (`#277`):** **10/10 (100%)** follow `U+18C5B` (`#335 ia`), proving it is the ZWJ-stripped right component of Kane `#380` ligature `qudug` (`𘱛‍𘳑`), independently confirmed by the bilingual name *Xiao Hudujin* (`萧胡睹堇 = 𘱛𘳑𘰕 = qudug-in`).
- **U+18C5D (`#336`):** 9/9 (100%) standalone clause-boundary sign; BabelStone's edition of *Langjun 1134* Line 2 reads `U+18CAD` (`giu`, 44/45 = 97.8% standalone clause particle) in the exact slot where Wikisource reads `U+18C5D`.
- **U+18C1B (`#227`), U+18C52 (`#326`), U+18BB4 (`#306`), U+18B9C (`#284`):** Full bilingual/morphological case files saved in `metrics.json`.
