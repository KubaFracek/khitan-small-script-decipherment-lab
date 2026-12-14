# Experiment 19: Fresh Zero-Leakage Blind Validation on `blind_test_v3` (*Emperor Daozong* + *Empress Renyi*), Definitive Trial of 5 Conflicts, & Upgraded Frontier Dossiers

**Seed:** `20261213` · **Permutations:** `1000` · **Runtime:** `45.97s`
**Splits (`splits_v3.json`):** `explore_v3_full` (15 docs, 11188 blocks) | `blind_test_v2` *Gao Shi* (744 blocks) | `blind_test_v3` *Daozong*+*Renyi* (1236 blocks / 3255 graphemes).

## 1. Module R1: Zero-Leakage Blind Validation of ALL 3 Khitan Laws (`explore_v3_full` → Unseen Holdouts)
| Law & Metric | `blind_test_v3` (*Daozong*+*Renyi*, 1,236B) | `blind_test_v2` (*Gao Shi*, 744B) | `blind_v3` Perm $p$ (BH-FDR $q$) |
|---|---:|---:|---:|
| **Law 1:** Structural Logo/Phono ROC-AUC (`f≥2`) | **0.8913** (n=185, F1=0.5185) | 0.8616 (n=155) | `0.0010` (`q=0.0010`) |
| **Law 1:** Structural Logo/Phono ROC-AUC (`f≥3`) | **0.9027** (n=167, F1=0.5306) | 0.8708 (n=133) | `0.0010` (`q=0.0010`) |
| **Law 2:** `/ö,ü/` Polarity $H_{\text{fb}}$ Spearman $\rho$ (`n_fb≥2`) | **0.7978** (n=45, sign=31/35) | 0.7752 (n=30, sign=22/24) | `0.0010` (`q=0.0010`) |
| **Law 2:** 2-Way / 4-Way Harmony MI Jump (bits) | `0.0341→0.1487` (**`4.36×`**) / `0.1490→0.2309` (**`1.55×`**) | `0.0448→0.1200` (`2.68×`) | `0.0010` (`q=0.0010`) |
| **Law 3:** `(C)V → VC` Exact Vowel Match (non-`i`) | **0.5495** (**0.6004**; n=586/523; z=**6.81**) | 0.6694 (0.7269; z=8.99) | `0.0010` (`q=0.0010`) |
| **Law 3:** `(C)V → VC` Vowel MI (bits) vs Reverse `VC→(C)V` | **0.4212b** (z=9.04) vs rev `0.3216` | 0.7727b vs rev `0.2963` | `0.0010` (`q=0.0010`) |

## 2. Module R2: Definitive Multi-Epitaph Trial of the 5 `EXP12/14` Conflicts (`corpus_v4_scaled`)
- Verdict counts: `{'FALSIFIED_REVISION_RECOMMENDED': 4, 'REQUIRES_EPIGRAPHIC_REVIEW': 1}`
| Unicode | RT2026 Proposal | v4 Total (`exp`/`Gao`/`Dao+Ren`) | `p_logo` / `p_non_init` | 4-Class + `i` Neighbors | Primary Conflict Test (Perm/Binom $p$, BH-FDR $q$) | Verdict |
|---|---|---:|---:|---|---|---|
| `U+18BC4` | `na2` | **11** (9/1/1) | `0.1576` / `0.0909` | fe:12, fö:0, ba:0, bo:0, i:3 | H2 0/12 (p=1.00e-07, q=1.30e-06); Dir 0/7 (q=2.78e-03) | **FALSIFIED_REVISION_RECOMMENDED** |
| `U+18CA7` | `dalu (vs CWJ dol; SEVEN)` | **30** (24/2/4) | `0.8574` / `0.0` | fe:6, fö:0, ba:0, bo:0, i:0 | H2 0/6 (p=3.16e-04, q=6.85e-04) | **FALSIFIED_REVISION_RECOMMENDED** |
| `U+18B50` | `ETERNAL` | **40** (33/1/6) | `0.3065` / `0.325` | fe:3, fö:0, ba:24, bo:7, i:1 | non-init 13/40 vs 19.8% (p=4.08e-02, q=5.31e-02) | **REQUIRES_EPIGRAPHIC_REVIEW** |
| `U+18C0C` | `de2` | **9** (9/0/0) | `0.1209` / `0.3333` | fe:1, fö:1, ba:3, bo:15, i:2 | H2 2/20 (p=7.30e-07, q=4.76e-06) | **FALSIFIED_REVISION_RECOMMENDED** |
| `U+18C7D` | `che` | **12** (8/0/4) | `0.5504` / `0.0` | fe:1, fö:1, ba:17, bo:0, i:1 | H2 2/19 (p=1.85e-06, q=8.03e-06); Dir 0/11 (q=1.18e-04) | **FALSIFIED_REVISION_RECOMMENDED** |

### Concrete Publishable Revision Recommendations
- **`U+18BC4` (`na2`) → `FALSIFIED_REVISION_RECOMMENDED`:** Revise RT2026 'na2' (back /a/) -> front-harmonic open syllable '*ne' (or '*në', front_e CV). 100% front_e neighbors across explore + blind Gao + blind Renyi AND 100% non-i right VC triggers are 'e' (ei/er/en). Proposed SeqGain: Mong=+0.207 (margin=+0.155, p=0.597). Best counterfactual `nu`: Mong=+0.670 (margin=+0.121, p=0.073).
- **`U+18CA7` (`dalu (vs CWJ dol; SEVEN)`) → `FALSIFIED_REVISION_RECOMMENDED`:** Keep semantic gloss 'SEVEN' (calendar month 7 confirmed; 30/30 initial, 20/30 standalone incl. blind Gao=2 & Dao=4), but REVISE back-harmonic phonetic reading 'dalu' (back_a) -> front-harmonic '*döl' / '*del' (cf. CWJ 'dol' with front-rounded /ö/ taking exclusively front_e suffixes -en/-er/-de across 6/6 harmonic suffixations in 4 epitaphs). Proposed SeqGain: Mong=+1.117 (margin=+0.338, p=0.021). Best counterfactual `dulu`: Mong=+1.035 (margin=+0.344, p=0.054).
- **`U+18B50` (`ETERNAL`) → `REQUIRES_EPIGRAPHIC_REVIEW`:** Borderline dual logogram/phonogram tension (raw p=0.0408, BH-FDR q=0.0531 > 0.05 vs Kane pure-logogram token baseline 19.8%; p_logo=0.3065): 16/40 (40.0%) standalone (incl. 4/6 in blind Daozong) supports 'ETERNAL', while 13/40 (32.5%) non-initial medial/final usage (b.[?].l.ha.an/al/ai, lo.[?], qu.[?], blind Daozong ei.[?]) with 31/34 back-harmonic neighbors calls for epigraphic review as a possible DUAL_LOGO_PHONO sign. Best counterfactual `o`: Mong=-0.053 (margin=-0.093, p=0.084).
- **`U+18C0C` (`de2`) → `FALSIFIED_REVISION_RECOMMENDED`:** Revise RT2026 'de2' (front /e/) -> back-rounded/back-vowel CV phonogram '*do' / '*du' (back_ou / back_a). Nearly 100% back_ou/back_a neighbors (hu.[?], [?].da.o.o.zo/ho/on, [?].d.u.ui) across 9 tokens in 6 epitaphs. Proposed SeqGain: Mong=+0.205 (margin=+0.242, p=0.065). Best counterfactual `da`: Mong=-0.042 (margin=-0.337, p=0.331).
- **`U+18C7D` (`che`) → `FALSIFIED_REVISION_RECOMMENDED`:** Revise RT2026 'che' (front /e/) -> back-harmonic open syllable '*cha' (back_a CV). 10/12 tokens (incl. 3/4 in blind Empress Renyi!) take immediate vowel-initial 'a' ([?].a.ar, [?].a.[MONTH]), with back_a/back_ou harmony dominating across explore and blind Renyi. Proposed SeqGain: Mong=+0.261 (margin=+0.265, p=0.597). Best counterfactual `chu`: Mong=+0.668 (margin=+0.809, p=0.257).

## 3. Module R3: Upgraded Fused Frontier Dossiers (`n = 40`, verdicts = `{'BLIND_VALIDATED_FEATURES_OR_GLOSS': 15, 'HYPOTHESIS_ONLY': 9, 'STRONG_STRUCTURAL_PROFILE_V4': 11, 'INSUFFICIENT_DATA': 5}`)
| Unicode | Kane | Cohort | `v4` (`exp`/`Gao`/`Dao+Ren`) | Class (`p_logo`) | H4 (`conf`) | Dir V (`n`) | `exp17` O3 Onset | `exp18` POS | Top-1 Cand | Blind Replicated Axes | Verdict |
|---|---|---|---:|---|---|---|---|---|---|---|---|
| `U+18C1B` | 227 | `unresolved_31_ws8` | **44** (42/1/1) | LIKELY_LOGOGRAM (0.9153) | front_e (0.50) | e (3) | - | MODIFIER_PARTICLE (0.50) | `lu` (-0.13) | Gao:structural_class,formula_paradigm; D+R:structural_class,formula_paradigm | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18BB4` | 306 | `unresolved_31_ws8` | **29** (28/1/0) | LIKELY_PHONOGRAM (0.449) | front_e (0.95) | e (21) | - | VERB (0.36) | `neu` (+0.50) | Gao:structural_class,harmony_4way,harmony_2way,dir_vowel,formula_paradigm | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18C52` | 326 | `unresolved_31_ws8` | **24** (22/0/2) | LIKELY_PHONOGRAM (0.1896) | back_a (1.00) | e (7) | PLAUSI:PAL_SIB | VERB (0.48) | `ke` (+0.27) | D+R:structural_class,dir_vowel | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18BAC` | 299 | `unresolved_31_ws8` | **17** (14/2/1) | LIKELY_LOGOGRAM (0.6278) | back_a (0.60) | a (1) | - | NOUN_COMMON (0.36) | `xua` (+0.46) | - | **HYPOTHESIS_ONLY** |
| `U+18C20` | 232 | `unresolved_31_ws8` | **16** (12/2/2) | LIKELY_LOGOGRAM (0.5269) | front_e (0.57) | i (11) | - | NOUN_COMMON (0.30) | `ku` (+0.29) | Gao:harmony_4way,harmony_2way,formula_paradigm; D+R:structural_class | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B61` | 079 | `unresolved_31_ws8` | **15** (14/0/1) | LIKELY_LOGOGRAM (0.9802) | back_ou (0.37) | u (0) | PLAUSI:PAL_SIB | MODIFIER_PARTICLE (0.61) | `lu` (+0.00) | D+R:structural_class | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B5F` | 077 | `unresolved_31_ws8` | **12** (11/0/1) | LIKELY_PHONOGRAM (0.1374) | back_ou (0.85) | o (8) | - | TITLE_PROPER (0.34) | `ong` (+0.03) | D+R:structural_class,harmony_2way | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18BA3` | 291 | `unresolved_31_ws8` | **12** (11/0/1) | LIKELY_LOGOGRAM (0.7509) | front_öü (0.47) | e (2) | - | TITLE_PROPER (0.31) | `ho` (+0.04) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18CB7` | 156 | `unresolved_31_ws8` | **12** (10/0/2) | LIKELY_PHONOGRAM (0.4555) | front_öü (0.66) | u (5) | - | NOUN_COMMON (0.36) | `hor` (+0.64) | D+R:structural_class,harmony_2way | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18C97` | 129 | `newly_frequent_v4_unread` | **11** (11/0/0) | LIKELY_PHONOGRAM (0.0573) | back_ou (0.88) | u (8) | - | TITLE_PROPER (0.40) | `ku` (+0.31) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B79` | 108 | `unresolved_31_ws8` | **10** (8/0/2) | LIKELY_PHONOGRAM (0.0701) | front_e (0.73) | e (9) | - | TITLE_PROPER (0.36) | `en` (-0.27) | D+R:structural_class,harmony_2way | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B47` | 055 | `unresolved_31_ws8` | **8** (7/0/1) | LIKELY_PHONOGRAM (0.0746) | back_ou (0.52) | e (6) | PLAUSI:ALV_SIB | VERB (0.39) | `ke` (+0.33) | D+R:structural_class | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B2C` | 035 | `unresolved_31_ws8` | **7** (7/0/0) | LIKELY_LOGOGRAM (0.9746) | back_ou (0.37) | u (0) | - | MODIFIER_PARTICLE (0.55) | `ku` (+0.00) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B9C` | 284 | `unresolved_31_ws8` | **7** (6/1/0) | LIKELY_LOGOGRAM (0.6987) | front_öü (0.62) | u (0) | PLAUSI:PAL_SIB | TITLE_PROPER (0.31) | `zu` (+0.99) | Gao:harmony_4way,harmony_2way | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18C00` | 194 | `unresolved_31_ws8` | **7** (7/0/0) | LIKELY_PHONOGRAM (0.1337) | back_a (0.96) | a (2) | - | TITLE_PROPER (0.51) | `ka` (+0.71) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18C9B` | 132 | `unresolved_31_ws8` | **7** (5/0/2) | LIKELY_PHONOGRAM (0.1177) | front_e (0.58) | e (3) | - | NOUN_COMMON (0.32) | `tu` (+0.78) | D+R:structural_class,harmony_2way | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B3C` | 045 | `unresolved_31_ws8` | **6** (6/0/0) | LIKELY_PHONOGRAM (0.0489) | back_ou (0.90) | a (3) | - | VERB (0.35) | `lu` (-0.24) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18BF1` | 182 | `unresolved_31_ws8` | **6** (3/0/3) | LIKELY_LOGOGRAM (0.9512) | back_ou (0.37) | u (0) | - | MODIFIER_PARTICLE (0.42) | `lu` (+0.00) | D+R:structural_class | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18C0B` | 203 | `unresolved_31_ws8` | **6** (4/0/2) | LIKELY_PHONOGRAM (0.0806) | back_a (0.92) | a (4) | - | TITLE_PROPER (0.53) | `an` (+0.51) | D+R:structural_class,harmony_4way,harmony_2way,dir_vowel | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B60` | 078 | `unresolved_31_ws8` | **5** (5/0/0) | LIKELY_PHONOGRAM (0.2264) | back_a (0.65) | a (5) | - | MODIFIER_PARTICLE (0.36) | `xa` (+0.29) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B7B` | 110 | `newly_frequent_v4_unread` | **5** (5/0/0) | LIKELY_PHONOGRAM (0.0602) | front_öü (0.50) | o (6) | - | TITLE_PROPER (0.42) | `oi` (+0.98) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B90` | 095 | `newly_frequent_v4_unread` | **5** (2/0/3) | LIKELY_PHONOGRAM (0.2247) | back_ou (0.37) | u (1) | - | NOUN_COMMON (0.29) | `ku` (+0.94) | D+R:structural_class,dir_vowel | **HYPOTHESIS_ONLY** |
| `U+18BA8` | 296 | `newly_frequent_v4_unread` | **5** (4/0/1) | LIKELY_PHONOGRAM (0.0464) | back_ou (0.64) | u (3) | - | VERB (0.33) | `da` (+0.68) | D+R:structural_class,dir_vowel | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18BBF` | 313 | `newly_frequent_v4_unread` | **5** (5/0/0) | LIKELY_PHONOGRAM (0.0928) | back_a (0.36) | a (2) | - | TITLE_PROPER (0.52) | `iang` (+0.07) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B12` | 013 | `unresolved_31_ws8` | **4** (3/0/1) | LIKELY_PHONOGRAM (0.0448) | front_öü (0.53) | u (2) | - | TITLE_PROPER (0.33) | `tu` (+0.05) | D+R:structural_class,harmony_2way | **BLIND_VALIDATED_FEATURES_OR_GLOSS** |
| `U+18B3D` | 046 | `unresolved_31_ws8` | **4** (2/0/2) | LIKELY_PHONOGRAM (0.0956) | back_a (0.53) | a (2) | - | TITLE_PROPER (0.29) | `ta` (-0.14) | D+R:structural_class | **HYPOTHESIS_ONLY** |
| `U+18B52` | - | `unresolved_31_ws8` | **4** (4/0/0) | LIKELY_PHONOGRAM (0.259) | back_ou (0.37) | i (0) | - | MODIFIER_PARTICLE (0.48) | `ho` (+0.60) | - | **HYPOTHESIS_ONLY** |
| `U+18B82` | 065 | `unresolved_31_ws8` | **4** (2/0/2) | LIKELY_PHONOGRAM (0.0663) | back_ou (0.37) | u (0) | - | TITLE_PROPER (0.42) | `lu` (+0.00) | D+R:structural_class | **HYPOTHESIS_ONLY** |
| `U+18BAE` | 301 | `exp17_o3_onset_lead` | **4** (4/0/0) | LIKELY_PHONOGRAM (0.0189) | front_e (0.71) | e (2) | PLAUSI:VEL_STOP | TITLE_PROPER (0.38) | `un` (+0.34) | - | **HYPOTHESIS_ONLY** |
| `U+18C1F` | 231 | `unresolved_31_ws8` | **4** (4/0/0) | LIKELY_PHONOGRAM (0.1927) | front_e (0.51) | a (1) | - | VERB (0.52) | `kai` (+0.50) | - | **HYPOTHESIS_ONLY** |
| `U+18C4B` | 265 | `exp17_o3_onset_lead` | **4** (4/0/0) | LIKELY_LOGOGRAM (0.9633) | back_ou (0.37) | u (0) | STRONG:PAL_SIB | TITLE_PROPER (0.44) | `lu` (+0.00) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18CD3` | 271 | `exp17_o3_onset_lead` | **4** (4/0/0) | LIKELY_PHONOGRAM (0.0475) | back_ou (0.41) | a (2) | STRONG:PAL_SIB | NOUN_COMMON (0.34) | `uh` (-0.40) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B91` | 096 | `exp17_o3_onset_lead` | **3** (3/0/0) | LIKELY_LOGOGRAM (0.5619) | back_ou (0.37) | i (3) | STRONG:PAL_SIB | TITLE_PROPER (0.41) | `qid` (+0.19) | - | **STRONG_STRUCTURAL_PROFILE_V4** |
| `U+18B93` | 044 | `unresolved_31_ws8` | **3** (2/0/1) | LIKELY_LOGOGRAM (0.9152) | back_ou (0.37) | u (0) | - | TITLE_PROPER (0.53) | `lu` (+0.00) | D+R:structural_class | **HYPOTHESIS_ONLY** |
| `U+18BC7` | - | `unresolved_31_ws8` | **3** (3/0/0) | LIKELY_PHONOGRAM (0.0767) | back_a (0.78) | u (1) | - | MODIFIER_PARTICLE (0.32) | `ta` (+0.71) | - | **HYPOTHESIS_ONLY** |
| `U+18B14` | - | `unresolved_31_ws8` | **2** (2/0/0) | LIKELY_PHONOGRAM (0.0933) | back_a (0.50) | a (1) | - | NOUN_COMMON (0.33) | `xa` (+0.52) | - | **INSUFFICIENT_DATA** |
| `U+18BFC` | - | `unresolved_31_ws8` | **2** (2/0/0) | LIKELY_PHONOGRAM (0.0349) | back_ou (0.42) | u (1) | - | NOUN_COMMON (0.35) | `mu` (+0.84) | - | **INSUFFICIENT_DATA** |
| `U+18C3F` | 256 | `unresolved_31_ws8` | **1** (1/0/0) | LIKELY_LOGOGRAM (0.646) | back_ou (0.37) | u (0) | PLAUSI:VEL_NAS | MODIFIER_PARTICLE (0.49) | `lu` (+0.00) | - | **INSUFFICIENT_DATA** |
| `U+18C99` | - | `unresolved_31_ws8` | **1** (1/0/0) | LIKELY_PHONOGRAM (0.0079) | back_ou (0.37) | u (0) | - | NOUN_COMMON (0.50) | `iung` (+0.04) | - | **INSUFFICIENT_DATA** |
| `U+18CA5` | - | `unresolved_31_ws8` | **1** (1/0/0) | LIKELY_PHONOGRAM (0.0378) | back_a (0.36) | a (2) | - | VERB (0.51) | `ang` (+0.77) | - | **INSUFFICIENT_DATA** |

## 4. Non-Destructive Multi-Layer Lexicon v3 (`data/processed/lexicon_multilayer_v3.json`)
- Preserves all **470** entries and all `lexicon_multilayer_v2` layers intact (zero mutation of `kane2009_lexicon.json` or `lexicon_multilayer_v2.json`).
- Adds `exp19_hfb_v3_explore` (**190** phonograms) and `exp19_conflict_and_frontier` (**5** conflict trials + **40** frontier dossiers).

![EXP19 Blind 3-Law Validation, Conflict Trials, and Upgraded Frontier](exp19_conflicts_and_onsets.png)
