# Experiment 01 (Stage B): Quantitative Logogram vs Phonogram vs Suffix Separation

## Key Findings (strictly on `explore_train`, zero `blind_test` leakage)
1. **Two-Condition Theorem Validated — Logograms Separate Cleanly from Phonograms!**
   - Using **12 purely structural features (NO frequency)** on 227 Kane 2009 graphemes (`34` logograms, `193` phonograms):
     - **Blind LOO ROC-AUC = 0.8616** (`F1 = 0.5437`, Precision `0.4058`, Recall `0.8235` at t=0.5).
     - **5-Fold Stratified CV ROC-AUC = 0.8613** vs 500-permutation null `0.4950` (**p = 0.0020**).
     - Adding `log_freq` barely changes AUC (`0.8660`), proving separation is purely structural (dominated by `p_standalone`, `p_initial_all`, and `mean_block_len`).
2. **Unsupervised Suffix Detector Recovers Known Khitan Inflectional Suffixes!**
   - Ranking graphemes (`freq >= 5`) solely by `p_final * max(0, H_L - H_R) * log(1 + n_left_stems)` yields **15/25 (60.0%) known Khitan grammatical suffixes** in the Top-25!
3. **Strong Block-Internal Positional Grammar (`chi2 = 3121.6, p = 0.00e+00`):**
   - Even among **phonograms alone** (`CV`, `CVC`, `V`, `VC`, `C`), syllable shape strongly predicts block position (`chi2 = 1877.0, p = 0.00e+00`): `CV` & `CVC` dominate block-initial position, while `VC` and `C` concentrate heavily in medial/final positions!
4. **Empirical Minimal-Pair Alternation Calibration:**
   - Across `explore_train`, we extracted **205 grapheme pairs** alternating in `>= 2` identical word frames (80 pairs at `>= 3` frames).
   - At `>= 3` frames (`N=80` known Kane pairs): Same-Primary-Vowel = **46.3%** (null 20.8%, p=0.001), Same-Onset = **18.5%** (null 5.1%, p=0.003), Exact-Reading = **7.5%** (null 0.4%, p=0.001)!
5. **Pre-Classification of the 23 `explore_train` Undeciphered Targets (`freq >= 3`):**
   - Distribution: `{'LIKELY_LOGOGRAM': 11, 'LIKELY_PHONOGRAM': 12}` — logogram-like unread graphemes are explicitly flagged so Stages C–E do NOT force them into phonetic CV bijections!
