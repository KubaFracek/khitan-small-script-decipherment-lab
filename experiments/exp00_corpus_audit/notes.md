# Experiment 00: Corpus Audit, Kane 2009 Ground Truth & Frozen Blind Splits

## 1. Primary Khitan Small Script Corpus
- **Documents:** 8 complete Unicode KSS inscriptions from `wikisource.org` (cross-audited against `Frostbyrne/khitan-graphemes` `kss_corpus.json`).
- **Totals:** **4,148 word blocks**, **10,399 grapheme tokens**, **335 unique graphemes** observed (out of 470 Unicode KSS codepoints in N4725R). Mean block length = **2.51 graphemes/block**.
- **Kane 2009 Decipherment Status (observed in corpus):**
  - Phonograms: 224 types (9,600 tokens, 92.3%)
  - Logograms: 42 types (540 tokens, 5.2%)
  - Dual logogram+phonogram: 1 types (16 tokens, 0.2%)
  - Composite ligatures: 1 types (3 tokens)
  - **Undeciphered:** **67 types** (240 tokens, **2.3% of running text**!)

## 2. Frozen Validation Splits (`data/processed/splits.json`, seed=20261213)
- **Epitaph-Level Blind Holdout (`blind_test`):** 3 unseen inscriptions (`Empress Xuanyi 1101`, `Grand Preceptor Shilu 1100`, `White Pagoda B`) = **806 blocks (2,099 graphemes, 20.2%)**. Never used for exploratory training or candidate selection!
- **Exploratory Set (`explore_train`):** 5 inscriptions (`Yelü Dilie 1092`, `Xiao Hudujin 1091`, `Langjun 1134 bilingual`, `Kaesong Mirror`, `White Pagoda A`) = **3,342 blocks (8,300 graphemes)**.
- **Known-Grapheme Blind LOO Calibration Pool (`explore_train`, freq >= 3):**
  - **227 categorized graphemes** (logogram / phonogram / dual) for Stage B separation benchmark.
  - **194 phonetic graphemes** (173 at freq >= 5, 141 at freq >= 10) for Stage C–E LOO vowel-harmony & phonetic-value benchmarks.
- **Unread Target Pool (`explore_train`, freq >= 3):** **23 undeciphered graphemes** (15 at freq >= 5), of which **14 also recur in the blind held-out epitaphs** (enabling strict Stage F blind cross-epitaph validation!).

## 3. Verified Comparative Linguistic Corpora
- **Middle Mongolian (*Secret History of the Mongols*, 1228 CE):** 212 sections/lines, 5,401 tokens, 2,054 unique forms.
- **ILCAA 2026 Comparative Mongolic & Dagur Basic Vocabulary:** 921 comparative entries (794 Written Mongolian, **723 Dagur**, 734 Khamnigan types).
- **Baxter–Sagart Middle Chinese (2015):** 4,056 unique Chinese characters (4,959 readings) + Liao Early Mandarin normalizer.
- **Negative Controls (unrelated languages):** Basque UD-BDT (9,915 types, non-harmonic agglutinative) & Finnish UD-TDT (10,920 types, harmonic agglutinative).
