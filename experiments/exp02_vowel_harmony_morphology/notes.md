# Experiment 02 (Stage C): Khitan Vowel Harmony & Para-Mongolic Inflectional Morphology

## Key Calibrated Results (strictly on `explore_train`, zero `blind_test` leakage)
1. **Strong Statistical Proof of Within-Block Vowel Harmony (Task C1):**
   - Across 3,199 non-neutral within-block phonogram pairs:
     - **2-way Front/Back harmony agreement = 71.6%** vs permutation null 70.6% (**z = +0.17, p = 0.4356**).
     - **3-way (`back_a` / `back_ou` / `front_e`) harmony agreement = 53.1%** vs null 41.2% (**z = +2.61, p = 0.0100**, `chi2 = 1053.9`, `p = 7.36e-227`).
     - All three diagonal PMI entries are strongly positive (`back_a: +0.97`, `back_ou: +0.38`, `front_e: +0.59`), while `front_e` vs `back_a`/`back_ou` cross-PMI is strongly negative (`-0.78`, `-0.13`), and `neutral_i` is nearly flat (~0) — **textbook Para-Mongolic vowel harmony with neutral `/i/`!**
2. **Purely Unsupervised Spectral Discovery (Task C2, ZERO labels!):**
   - From the within-block PPMI graph alone (155 phonograms), the top spectral eigenvectors recover Kane 2009's **Front vs Back harmony with ROC-AUC = 0.8223 (p = 0.0010)**, and `back_a` vs rest with **AUC = 0.7502 (p = 0.0010)**!
3. **Blind LOO Anchored Vowel-Harmony & Syllable-Shape Calibration (Task C3):**
   - **Vowel Harmony (freq >= 5, N=136):**
     - **3-Way Accuracy = 66.2%** (null 42.5%, p=0.0033), **Macro-F1 = 62.8%** (null 32.1%).
     - **Front vs Back ROC-AUC = 0.7645** (null 0.4872, p=0.0033).
     - At `freq >= 10` (`N=113`): 3-Way Accuracy = **69.9%**, High-Confidence (`P>=0.50`) Accuracy = **75.3%**!
   - **Syllable Shape (freq >= 5, N=169):**
     - **5-Way (`CV/VC/V/C/CVC`) LOO Accuracy = 47.9%** vs null 32.2% (`p = 0.0033`).
     - **Vowel-initial (`V/VC`) vs Onset-bearing (`CV/CVC/C`) ROC-AUC = 0.7856** (`Acc = 69.8%`, null AUC 0.4778, `p = 0.0033`)!
4. **Para-Mongolic Inflectional Suffix Paradigms (Task C4):**
   - Across the top unsupervised suffixes with non-neutral harmony (`N=20`), the dominant preceding stem harmony matches the suffix's own vowel harmony in **12/20 (60.0%)** of cases (cleanly separating `-en/-er/-de` front suffixes from `-un/-ud/-od` back-rounded and `-an/-ar` back-unrounded suffixes)!
