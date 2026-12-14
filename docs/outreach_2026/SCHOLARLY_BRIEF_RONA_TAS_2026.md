# Blind Computational Corroboration and Facsimile-Verified Phonological Audit of the Khitan Small Script Sign Inventory (Róna-Tas 2026, Sec. 19.1)

**Prepared by:** Jakub Frąckiewicz — *Ancient Scripts Decipherment Lab* (`KubaFracek/khitan-small-script-decipherment-lab`)  
**Date:** December 2026  
**Scope:** Exploratory computational philology, blind out-of-sample replication, and facsimile-verified phonological audit across 19 Liao/Jin inscriptions (13,252 word blocks / 33,318 grapheme tokens). **No claim of full decipherment or novel phonetic reading of unread signs is made.**

---

## 1. Purpose & Methodological Safeguards

Following the publication of András Róna-Tas's monumental two-volume monograph *Materials for Deciphering Khitan: The Gao Shi Inscription in Khitan Small Script and Beyond* (ELTE, Budapest, 2026; with Peng Daruhan's edition of the Chinese inscription of Han Dechang), we conducted an independent, strictly blind computational audit of the revised Höhhot sign list in Vol. II, Section 19.1 (pp. 803–810).

To eliminate confirmation bias and circularity, our pipeline enforces four safeguards:
1. **Strict Zero-Leakage Training Separation:** Baseline structural, vowel-harmony, and vowel-overlapping models (`exp01`–`exp07`) were trained exclusively on Daniel Kane's (2009) sign index (pp. 301–305 via BabelStone) on the 8 public Unicode Wikisource inscriptions, with **zero exposure** to Róna-Tas (2026) or to any of the newly digitized epitaphs.
2. **Three Independent Frozen Blind Holdouts:**
   - `blind_test_v1` (`exp06`–`exp07`): *Empress Xuanyi* (1101), *Grand Preceptor Shilu* (1100), *White Pagoda B* (`806` blocks / `2,099` graphemes).
   - `blind_test_v2` (`exp13`–`exp14`): *Epitaph of Yelü (Han) Gaoshi* (~1078 CE, Róna-Tas 2026 Vol. 1 Sec. 5 cross-verified against Sec. 3 at **100.00% grapheme parity** [`1,727/1,727`] and **99.73% block parity** [`747/749`]; `744` legible blocks / `1,715` graphemes).
   - `blind_test_v3` (`exp16`, `exp19`): *Imperial Eulogy for Emperor Daozong* (1101 CE, `793` blocks) + *Imperial Eulogy for Empress Renyi* (1076 CE, `443` blocks) from Chinggeltei et al. (1985), total `1,236` legible blocks / `3,255` graphemes.
3. **100% Manual Visual Facsimile Verification (`exp22`):** Every non-vector witness supporting the 5 phonological/structural conflicts below (`68` scan witnesses across Wu & Janhunen 2010 and Chinggeltei et al. 1985) was manually inspected on high-DPI PDF scans against both the official Concordance/Index and vertical facsimile plates (**98.99%** combined block-exact precision across 99 audited conflict + frontier scan witnesses; **1 real OCR artifact** at `Dao L26-slot25` caught and purged prior to final statistics).
4. **Permutation Nulls, Unrelated-Language Negative Controls & BH-FDR:** All tests use 1,000-permutation nulls (`seed = 20261213`), size-matched unrelated agglutinative negative controls (**Basque** UD-BDT and **harmonic Finnish** UD-TDT), and Benjamini–Hochberg FDR correction.

---

## 2. Independent Blind Corroboration of Róna-Tas (2026) Sec. 19.1 (`exp08`, `exp12`)

Crosswalking Kane (2009) against Róna-Tas (2026) Vol. II pp. 803–810 accounts for **26 of 67** signs unglossed in Kane (2009) (`100` tokens in Wikisource-8; 24 phonetic proposals + 2 semantic glosses `ETERNAL`, `WINE`), verified 26/26 verbatim against the published table. Evaluating these 26 proposals blindly using frozen Kane-only models (`exp01`–`exp07`) yields strong independent statistical corroboration:

- **Structural Class (`exp01` zero-frequency logogram vs. phonogram classifier):** **ROC-AUC = `0.8889`** (`N = 20` phonetic proposals in `explore_train`, `perm_p = 0.0010`, **`BH-FDR q = 0.0190`**; all `22` proposals: `AUC = 0.8843`, `q = 0.0190`).
- **Syllable Shape (`exp02` vowel-initial/bound `V/VC/C` vs. `C`-initial classifier):** **ROC-AUC = `0.9524`** (`N = 10`, `perm_p = 0.0170`).
- **Para-Mongolic Cognate Signal (`SeqGain`, Middle Mongolian *Secret History* + ILCAA Dagur vs. size-matched Basque & Finnish):** Mean `SeqGain = +0.2431` vs. random Kane `+0.0351` (`perm_p = 0.0320`), exceeding the stricter of Basque/Finnish controls by **`+0.0945` vs. `-0.0968`** (`perm_p = 0.0400`).
- **Eight Proposals Independently Corroborated Across Multiple Axes:**
  - `#350` (`U+18C70`) **`d2`**: Independently predicted by blind `exp05`/`exp07` as alternant `t` in `mo-? / mo-?.en` matching Dagur `mood` ('tree'); `SeqGain = +1.217` (control margin `+1.287`).
  - `#287` (`U+18B9F`) **`xar`**: `71.4%` refined back harmony, Dagur `har` ('black'), `SeqGain = +0.682` (margin `+0.189`), refuting earlier amatorial reading `a`.
  - `#121` (`U+18C8F`) **`un3`**: `exp02` vowel-initial posterior `P(V/VC) = 0.91`; train polarity `H_fb = +1.62` (front neighbors `er`/`en`) further suggests **front-rounded `/ün/`**.
  - `#212` (`U+18CC1`) **`od2`**, `#316` (`U+18BC2`) **`zhul`** (front-rounded polarity `H_fb = +0.54`, refuting earlier `ho`), `#158` (`U+18CB9`) **`l4`**, `#310` (`U+18BB7`) **`li4`**, `#120` (`U+18C8E`) **`shi`** (plus consistent standalone negation particle `#336` `U+18C5D` **`ul2`**, `9/9` standalone in Wikisource-8).

---

## 3. Blind Replication of Three Structural & Phonological Laws Across Three Unseen Holdouts (`exp07`, `exp14`, `exp19`)

| Law / Quantitative Test | `blind_test_v1` (*Xuanyi, Shilu, Pagoda B*, `806` B) | `blind_test_v2` (*Yelü Han Gaoshi*, `744` B) | `blind_test_v3` (*Daozong + Renyi*, `1,236` B) | External / Null Calibration |
|---|---|---|---|---|
| **1. Structural Logogram vs. Phonogram** | ROC-AUC = **`0.8578`** | ROC-AUC = **`0.8795`** (`f≥3`) | ROC-AUC = **`0.9027`** (`f≥3`, `n=167`) | 1,000-perm **`p = 0.0010`** (`q = 0.0010`) |
| **2. Blind `/ö,ü/` vs. `/o,u/` Split inside Kane (2009)** | $\rho = 0.854$, `19/21` (`90.5%`), 2-way MI **`4.24×`** | $\rho = 0.758$, `22/24` (`91.7%`), 2-way MI **`2.95×`** | $\rho = 0.798$, `31/35` (`88.6%`), 2-way MI **`4.36×`** (`0.034 → 0.149` bits) | External test vs. **Ōtake (2017) Table 7** (`N=21`, zero leakage): **ROC-AUC = `0.8571` (`p = 0.0080`)** |
| **3. Directional `(C)V → VC` Vowel-Overlapping Law (Ōtake 2017)** | `51.8%` exact (`58.3%` non-`i`), MI `0.426` bits ($z=+6.17$) | **`66.94%`** exact (**`72.69%`** non-`i`), MI **`0.773`** bits ($z=+9.11$) | **`54.95%`** exact (**`60.04%`** non-`i`), MI **`0.421`** bits ($z_{\text{MI}}=+9.04$) | 1,000-perm **`p = 0.0010`** vs. null `21.4–22.7%` and reverse `VC→(C)V` `20–32%` |

These replications confirm quantitatively that separating front/central-rounded `/ö, ü, ɵ/` from back-rounded `/o, u, ʊ/` inside Kane's `o/u` notation (e.g., `#089 *zü`, `#021 *mö` in *mör* 'path', `#319 *gö` in *göer/ger*, `#372 *ü` vs. back `#245 u`, `#186 o`, `#149 ju`, `#118 qu`) multiplies unseen-epitaph 2-way vowel-harmony mutual information by **3.0×–4.4×** across every chronological and dynastic stratum.

---

## 4. Facsimile-Verified Phonological Audit of 4+1 Conflict Signs in Sec. 19.1 (`exp19`, `exp22`)

Across all 18 `corpus_v4` inscriptions (`13,168` legible blocks; every scan witness manually verified on original PDF facsimiles in `exp22`), **four vocalic proposals in Sec. 19.1 show statistically significant conflicts (`BH-FDR q < 0.003`, zero OCR artifacts)**, while one semantic gloss (`#063 ETERNAL`) shows borderline dual logogram/phonogram behavior:

| Höhhot # (Unicode) | Róna-Tas (2026) Value | Facsimile-Verified `N` (`vec`/`WJ`/`Ch85`) | Observed Phonological / Structural Evidence (100% Facsimile-Verified) | Exact `p` & BH-FDR `q` (Primary / Ultra-Strict) | Suggested Revision for Philological Review |
|---|---|---:|---|---|---|
| **`#318`** (`U+18BC4`) | `na2` (p. 809) | **11** (`4`/`3`/`4`; 0 artifacts) | **`0/12`** back harmony (`12/12 front_e`, `0` back; unique blocks `0/6`); **`0/7`** `(C)V→VC` match for `a` (all 7 triggers are `e`: `ei/er/en`, incl. blind *Renyi* `?.en`). *(Bonus: WJ2010 p. 356 adds 2 more front-harmonic `Xiao Dilu` witnesses `D20-21`, `D23-3`.)* | H2: `p=1.00e-07`, **`q=1.30e-06`** (ub `q=0.001`); Dir: `p=1.50e-03`, **`q=2.78e-03`** | Front-vowel CV **`*ne`** (or front-harmonic syllable) rather than back-`a` `na2`. |
| **`#363`** (`U+18C7D`) | `che` (p. 810) | **12** (`3`/`0`/`9`; 0 artifacts) | **`0/11`** `(C)V→VC` match for `e` (`10× a` in `?.a.ar` & `?.a.[MONTH]`, `1× u` in facsimile-confirmed *Renyi* `L25-12 [363,144]` Ch85 p. 508 — note minor Ch85 Concordance p. 718 typo `25-11②`); **`2/19`** front harmony (`17 back_a`). | Dir: `p=3.64e-05`, **`q=1.18e-04`**; H2: `p=1.85e-06`, **`q=8.03e-06`** | Back-`a` CV **`*cha`** rather than front-`e` `che`. |
| **`#204`** (`U+18C0C`) | `de2` (p. 807) | **9** (`3`/`1`/`5`; 0 artifacts) | **`2/20`** front harmony vs. **`18/20`** back (`15 back_ou, 3 back_a`) across all 6 multi-glyph scan blocks (`D37-11`, `Xing 7-6`, `Ling 10-17`, `Ling 15-9`, `Xu 4-10`, `Xu 20-42`; unique blocks `0/5`). | H2: `p=7.30e-07`, **`q=4.76e-06`** (ub `0/5`, **`q=0.0084`**) | Back-rounded CV **`*do / *du`** rather than front `de2`. *(Blind replication in unseen texts pending.)* |
| **`#141`** (`U+18CA7`) | `dalu` (p. 805; CWJ `dol`, `SEVEN`) | **30** (`11`/`6`/`13`; 0 artifacts; strict `29`) | `30/30` (`100%`) block-initial across 12 epitaphs (`p_logo = 0.857`), confirming numeral `SEVEN`; yet **`0/6`** back harmony (`6/6` suffixations `-en/-er/-de` are `front_e`; unique blocks `0/4`). | H2: `p=3.16e-04`, **`q=6.85e-04`** (strict `N=29`: `0/5`, **`q=2.62e-03`**) | Retain **`SEVEN`**, revise phonetic vowel toward front-rounded **`*döl / *del`** (consistent with CWJ `dol` under Law 2). |
| **`#063`** (`U+18B50`) | `ETERNAL` (p. 804, semantic gloss) | **39** (`13`/`11`/`15`; **1 OCR artifact `Dao L26-25` purged!**; strict `38`) | `15/39` (`38.5%`) standalone supports semantic `ETERNAL`, yet **`13/39` (`33.3%`)** appear non-initially (`b.[?].l.ha`, `lo.[?]`, `qu.[?]`, `p.[?]`, `n.[?]`, `d.[?]`, blind *Daozong* `ei.[?]`) with `31/34` back-harmonic neighbors (`p_logo = 0.329`). | Primary: `p=0.0335`, **`q=0.0435`**; Ultra-strict (excl. dashed-box `Xu L48-19`): `p=0.0592`, **`q=0.0667`** | **Borderline epigraphic review:** probable dual logogram/phonogram (`DUAL_LOGO_PHONO`), or two graphic variants conflated in Unicode. |

---

## 5. Technical Unicode & Corpus-Hygiene Errata (`exp00`, `exp10`, `exp11`, `exp13`)

For digital epigraphy and Unicode maintainers (BabelStone / Wikisource):
1. **`U+16FE4` Filler Splitting (`exp00`):** Removing `U+16FE4` prior to segmenting `U+18B00..U+18CFF` runs prevents **30** stacked word blocks in Wikisource-8 from erroneously splitting into two fragments.
2. **ZWJ-Stripped Ligature `U+18C5B + U+18CD1` (`exp07`, `exp10`):** Across Wikisource-8 (`10/10`) and `corpus_v4` (`16/16`), `U+18CD1` (`#277`) exclusively follows `U+18C5B` (`#335 ia`), forming the ZWJ-stripped Kane `#380` ligature **`qudug`** ('blessing/fortune'; *Xiao Hudujin* `萧胡睹堇 = 𘱛𘳑𘰕`), explaining prior automated misreadings (`ra`).
3. **Explicit Lacuna Barriers (`exp11`):** Dropping `□`, `⬚`, `〇` without retaining barriers created **98 false adjacent pairs** and **173 false triples** across stone lacunae in Wikisource-8 (and `EmpressXuanyi_1101` Line 2 duplicates Line 1's cover inscription).
4. **Concordance Parser Erratum `U+18C99` (`exp13`):** In downstream JSON tables that stripped CJK prefix `附`, `U+18C99` was erroneously mapped to `004 <siu>`; BabelStone `KSS_Mappings.pdf` p. 42 confirms it is **`附4` (Appendix 4)**.

---

## 6. Explicit Limitations & Zero Results (What Computational Methods Cannot Yet Solve)

1. **Zero Novel Unattested Phonetic Readings Claimed (`BLIND_VALIDATED_READING = 0`):** Distributional models reliably recover structural class (`AUC = 0.86–0.90`), vowel harmony (`70–92%`), and syllable shape (`AUC = 0.79–0.95`), but **cannot calibrate onset consonants without direct bilingual/proper-name witnesses** (`exp04` onset $p = 0.258$; `exp14`/`exp19` zero unread signs pass multi-axis blind `SeqGain` + BH-FDR). We therefore certify structural/vocalic profiles for **15** blind-replicated unresolved signs (`#227`, `#307`, `#326`, `#232`, `#284`, etc.) without guessing exact readings.
2. **Individual Unglossed Cognates Fail BH-FDR (`exp18`):** Across `141` recurring unglossed `Tier C` stems, POS-constrained Para-Mongolic matching beats size- and POS-matched Basque (`+0.0685`, $p=0.001$) and Finnish (`+0.0580`, $p=0.001$) **collectively**, yet **`0/141`** single stems survive BH-FDR ($q < 0.10$) without contextual/bilingual anchors.
3. **Physical Open-Access Digitization Ceiling (`exp23`):** All 8 Unicode Wikisource texts, all 9 major Chinggeltei (1985) inscriptions, Wu & Janhunen (2010) *Xiao Dilu* + *Yelü Xiangwen*, Róna-Tas (2026) *Gao Shi*, and Wu (2018) *Xiao Chala* are now encoded (`19` texts, `13,252` blocks). Remaining ~25+ published Liao/Jin epitaphs exist primarily in pre-2020 raster rubbings or print-only monographs (Liu 2014; Chinggeltei et al. 2017).

**Full open-source repository & reproducible verification scripts:**  
`https://github.com/KubaFracek/khitan-small-script-decipherment-lab` (complete witness ledger: `experiments/exp22_visual_epigraphic_audit/verified_conflict_witnesses.json`).
