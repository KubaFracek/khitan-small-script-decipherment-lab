# Experiment 06 (Stage F): Blind Held-Out Epitaph Validation & Information-Theoretic Frontier

## Blind Validation Summary (3 completely unseen epitaphs: `Empress Xuanyi 1101`, `Shilu 1100`, `White Pagoda B` = 806 blocks, 2,099 graphemes)
1. **Test F1 — Two-Condition Structural Generalization:**
   - Frozen `exp01` structural classifier achieves **Blind ROC-AUC = 0.8578** (`F1 = 0.5600`) on unseen epitaphs (`N=150` known graphemes)!
   - Among the **14 unread targets recurring in `blind_test`**, **8/14 (57.1%)** preserve their exact Logogram vs Phonogram class on unseen epitaphs!
2. **Test F2 & F3 — Blind Vowel-Harmony & Syllable-Shape Generalization:**
   - Blind 2-Way Vowel-Harmony match = **4/4**, 3-Way match = **2/4**; Blind positional shape match = **4/5**.
3. **Test F4 — Hard Falsification Outcomes (`23` Pre-Registered Targets):**
   - Phonogram verdicts: `{'VALIDATED_BLIND_READING_AND_FEATURES': 1, 'INCONCLUSIVE_LOW_BLIND_COUNT': 2, 'VALIDATED_BLIND_FEATURES_ONLY': 2, 'UNATTESTED_IN_BLIND_TEST': 7}`
   - Logogram verdicts: `{'UNATTESTED_IN_BLIND_TEST': 2, 'VALIDATED_BLIND_LOGOGRAM': 8, 'REJECTED_LOGOGRAM_CLASS': 1}`
4. **Test F5 — Exact Information-Theoretic Frontier:**
   - Out of **67** undeciphered graphemes across the entire Unicode KSS corpus, **48/67 (71.6%)** occur `< 5` times (`44` occur only `1–2` times!).
   - On known Kane 2009 phonograms, reliable 3-way vowel-harmony recovery requires **`f >= 5`–`10` tokens** (`~65%`–`75%`), while exact syllable recovery below `f < 10` hits an irreducible information-theoretic wall without additional digitized Liao epitaphs!
