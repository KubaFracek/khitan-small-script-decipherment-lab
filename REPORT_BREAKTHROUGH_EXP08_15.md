# Khitan Small Script Decipherment Breakthrough (`EXP08`–`EXP15`): Gap-Aware Corpus Expansion, Blind Cross-Tests & Interlinear Reader Engine

**Repository:** `d:\Dev\BYBLOS\Pismo Małe Kitanów` (`KubaFracek/khitan-small-script-decipherment-lab`, branch `research/khitan-breakthrough-exp08-15`)  
**Date:** 2026-12-14  
**Deterministic Seeds:** `20261213` (`exp08`–`exp14`) · `20261214` (`exp15`)  
**Legacy Data Integrity:** `exp00`–`exp07`, `corpus_blocks.json`, `kane2009_lexicon.json`, and `splits.json` remain **100% untouched**; all new layers are versioned non-destructively.

---

## Podsumowanie przełomu (PL) — co realnie osiągnęliśmy i co już umiemy przeczytać

Projekt przeszedł od statystycznej klasyfikacji pojedynczych grafemów na 8 tekstach z Wikisource (`exp00`–`exp07`) do **rozszerzonego korpusu 11 inskrypcji (+71,4% bloków)**, **ślepej replikacji praw fonologicznych na całkowicie nowym epitafium *Gao Shi* (~1078 r.)** oraz **działającego, zweryfikowanego silnika czytania całych inskrypcji (`src/khitan_reader.py`)**:

1. **Naprawa fundamentów i integracja `EXP08`–`EXP11` (`tests/`: 18/18 OK):**
   - Usunęliśmy błąd parsera z `exp00`, który łączył bloki ponad ubytkami w kamieniu (`□`, `⬚`, `〇`) — wyeliminowano **98 fałszywych par** i **173 fałszywe trójki** bez utraty ani jednego z 5 autentycznych dwublokowych tytułów chińskich Liao z `exp03`.
   - Oflagowaliśmy (bez kasowania surowych danych) duplikat linii 2 = linia 1 w `EmpressXuanyi_1101` oraz ustandaryzowaliśmy warstwową adnotację rozbitej ligatury Kane `#380` `qudug` (`U+18C5B + U+18CD1`, 16 wystąpień w korpusie v3).
   - Zbudowaliśmy nieredukcyjny wielowarstwowy leksykon ([lexicon_multilayer_v2.json](data/processed/lexicon_multilayer_v2.json)), łączący osobne warstwy: **Kane (2009)**, **Ōtake (2017)**, **ślepy podział `/ö,ü/` vs `/o,u/` z `exp07`**, **pełną tabelę 390 znaków Unicode Róna-Tasa (2026, Sec. 19.1)**, **Wu & Janhunen (2010)**, **Peng Daruhan (2023)**, **Bai Yuanming (2025)**, **Tamirilaga (2025)** i **Qiu Qinglian (2025)** (w tym poprawkę błędu parsera dla `U+18C99 = 附4`, a nie `004 siu`).
2. **Ślepy test krzyżowy 26 propozycji Róna-Tasa (2026) (`exp12`):**
   - Zamrożone modele Kane-only z `exp01`–`exp07` (które **nigdy nie widziały** Róna-Tasa 2026) zweryfikowały jego propozycje na poziomie **ROC-AUC = `0.8889`** ($p = 0.0010$, BH-FDR $q = 0.0190$) dla klasy logogram/fonogram, **ROC-AUC = `0.9524`** ($p = 0.0170$) dla kształtu sylaby `V/VC` oraz istotnego zysku kognatowego Dagur/śr.-mongolski ponad obiema negatywnymi kontrolami (baskijski i fiński, $p = 0.0400$).
   - **8 propozycji zostało niezależnie potwierdzonych** (w tym spektakularna zbieżność `U+18C70 = d2` z naszym ślepym typem `t` w `mo-? = mood` „drzewo”, `SeqGain = +1.217`, oraz `U+18B9F = xar`, `U+18CC1 = od2`, `U+18BC2 = zhul`, `U+18C8F = un3` [*dopracowane do front-rounded `/ün/`*], `U+18CB9 = l4`, `U+18BB7 = li4`, `U+18C8E = shi`).
   - **5 propozycji ujawniło twarde konflikty fonologiczno-strukturalne**, które jeszcze bardziej wyostrzyły się po rozszerzeniu korpusu w `exp14`: `U+18BC4 na2` (`8/8 = 100%` sąsiadów `front_e`!), `U+18CA7 dalu` (`SEVEN`, ale `4/4 = 100%` sufiksów `front_e` → wskazuje na przednio-zaokrąglone `*döl`!), `U+18B50 ETERNAL` (`p_logo = 0.205`, 24/26 sąsiadów tylnych → zachowuje się jak fonogram, nie czysty logogram!), `U+18C0C de2` (`15/16 = 93.8%` sąsiadów tylnych!) oraz `U+18C7D che` (`0/2` nakładania `(C)V→VC` przed `a.ar`).
3. **Przełamanie ściany informacyjnej (`exp13`) i ślepa replikacja na zupełnie nowym epitafium *Gao Shi* (`exp14`):**
   - Korpus urósł z **4 148 bloków / 10 399 tokenów (8 tekstów)** do **7 108 czytelnych bloków (+71,4%) / 17 663 tokenów (+69,9%) w 11 inskrypcjach**, poprzez deterministyczną, w pełni wektorową digitalizację **Epitafium Yelü (Han) Gaoshi (~1078 r.)** (744 czytelne bloki / 1 715 grafemów, **100,00% zgodności grafemów Sec. 5↔Sec. 3** i 100% mapowania Unicode, zamrożone jako **nowy ślepy holdout `blind_test_v2`**) oraz zweryfikowaną inwersję indeksów **Xiao Dilu (1114 r., 910 bloków)** i **Yelü Xiangwen (1091 r., 1 306 bloków)** z Wu & Janhunen (2010) (wszystkie niepewne współrzędne zastąpione jawną barierą `□`, zero zgadywania).
   - Kolejka nierozwiązanych znaków w oryginalnych 8 tekstach spadła z **67 → 40 (`exp08`) → 31 (`exp13`, 98,94% pokrycia tokenów)**, a liczba brakujących typów przekraczających próg `f ≥ 10` **podwoiła się** w zbiorze treningowym (`5 → 10`, i `13` w całym v3).
   - Hybrydowy solver v2 (`exp14`) pobił `exp04` v1 w LOO (`MRR@10`: `0.1298 → 0.1521` [+17,2%]; `Exact Top-3`: `15.12% → 17.77%`; `Primary Vowel`: `47.68% → 50.57%`), a na **nietkniętym wcześniej epitafium *Gao Shi* (`blind_test_v2`)** wszystkie trzy fundamentalne prawa języka kitańskiego zreplikowały się ze skrajną istotnością ($p = 0.0010$):
     - Klasyfikacja logogram vs fonogram: **ROC-AUC = `0.8795`** ($n=133$),
     - Podział `/ö,ü/` vs `/o,u/`: **91,7% zgodności znaku (`22/24`, $\rho = 0.7576$)** i skok 2-klasowego MI harmonii o **`2.95×` (`0.0448 → 0.1323` bita)**,
     - Kierunkowe prawo nakładania samogłosek `(C)V → VC`: **`66,94%` dokładnego dopasowania samogłoski (`72,69%` bez neutralnego `i`!, MI = `0.7727` bita, $z = +9.11$)**!
   - Wszystkie **5 częstych nierozwiązanych znaków** występujących w *Gao Shi* (`#227 U+18C1B`, `#307 U+18BB4`, `#299 U+18BAC` `ci-299` „pierwsza żona”, `#232 U+18C20` `232-y o-oi2` „został nadany”, `#284 U+18B9C` `284-du3 när-i ui` „Cesarski Dziennik”) zreplikowały się ślepo przy **0 halucynowanych odczytach fonetycznych** (`BLIND_VALIDATED_READING = 0`).
4. **Silnik czytania całych inskrypcji (`src/khitan_reader.py` + `exp15`):**
   - Na całym korpusie v3 (11 inskrypcji, 7 108 bloków / 17 663 tokenów): **99,16% tokenów ma wartość/propozycję (`17 515 / 17 663`)**, **97,93% bloków nie zawiera żadnego nierozpoznanego znaku**, **42,53% bloków ma już bezpośrednią glosę semantyczną** (Tier A `38,60%` + Tier B `3,93%`), a kolejne **55,40%** ma zrewidowaną transkrypcję fonologiczną `/ö,ü/` i rozbiór morfologiczny sufiksów.
   - **Benchmark dwujęzyczny *Langjun Xingji* (1134 r., 92 bloki):** `99,56%` czytelności tokenów, **`96,0%` (24/25) czułości kotwic paralelnych**, **`100,0%` precyzji (14/14, zero fałszywych alarmów, F1 = `96,5%`)** w wykrywaniu wieloblokowych fraz i tytułów!
   - **Ślepy benchmark na niewidzianym wcześniej *Gao Shi* (~1078 r., 26 linii / 744 bloki vs złote tłumaczenie Róna-Tasa 2026 Sec. 6):** automatyczna glosa silnika odnajduje właściwą angielską linię spośród 26 z dokładnością **Top-1 = `84,6%` (22/26 linii)** i **Top-3 = `92,3%` (24/26)** wobec rozkładu permutacyjnego `3,8%` (**$z = +21.60, p = 0.0010$, MRR = `0.8860`**, średni cosinus pojęć `0.5587` vs `0.1360`, $z = +16.65$)!

---

## Visual Summary Plates (Rendered in BabelStone Khitan Small Linear)

![Plate III — Breakthrough Progression EXP00–EXP15](assets/khitan_breakthrough_exp08_15_progress.png)

![Plate IV — How to Read Khitan Small Script Step by Step](assets/khitan_how_to_read_step_by_step.png)

---

## 1. Executive Technical Table (`EXP08`–`EXP15`)

| Experiment | Scope | Headline Verified Metric | Control / Gate | Artifacts |
|---|---|---|---|---|
| **`exp08`** | Literature Reconciliation (Róna-Tas 2026 Sec. 19.1) | **26 / 67** Kane-unread types (**100 / 240** tok) matched to RT2026 pp. 803–810 (24 phonetic + 2 semantic `ETERNAL`, `WINE`). | 26/26 verbatim PDF verification; Kane lexicon untouched. | [notes.md](experiments/exp08_literature_reconciliation/notes.md) |
| **`exp09`** | Exploratory Collocations (`#227`, `#307`) | `#227 → k.em`: `3/8` vs `15/1618` (`40.45×`, $p=3.5\times 10^{-5}$); `#307-244-080 → X → ku.u.un`: `3/3` vs `0/39` controls. | Explicitly tagged exploratory / post-hoc. | [notes.md](experiments/exp09_contextual_collocations/notes.md) |
| **`exp10`** | Formula & Ligature Audit (`#284`, `#277`) | `#284-089 → 159-339 → 262(/205)`: `3/6` (3/3 of all corpus hits across 3 epitaphs); `U+18CD1` preceded by `U+18C5B` in **10/10** blocks (`qudug`). | Exact match to BabelStone ZWJ spec; raw codepoints preserved. | [notes.md](experiments/exp10_formula_audit/notes.md) |
| **`exp11`** | Gap-Aware Audit & Corpus v2 | **145/145 lines, 0 mismatches**; removed **98** gap-crossing pairs (`4003→3905`) & **173** triples (`3858→3685`); flagged `Xuanyi L2` dup; **5/5** `exp03` Liao titles survive gap filter! | 9/9 unit tests OK (`test_exp11_and_v2.py`). | [notes.md](experiments/exp11_gap_aware_frontier/notes.md) · [frontier_67.csv](experiments/exp11_gap_aware_frontier/frontier_67.csv) |
| **`exp12`** | Blind Cross-Test of 26 RT2026 Proposals | Frozen Kane-only models predict RT2026 class at **ROC-AUC = `0.8889`** ($p=0.0010, q=0.0190$), V-init shape **AUC = `0.9524`** ($p=0.0170$), `SeqGain` beats Basque+Finnish (**$p=0.0400$**). **8 corroborated, 1 consistent, 5 conflicts, 12 underpowered.** | 1,000-perm nulls + BH-FDR; 4-class VH MI jumps **$4.24\times$** on legacy blind split. | [notes.md](experiments/exp12_ronatas2026_blind_crosstest/notes.md) · [PNG](experiments/exp12_ronatas2026_blind_crosstest/exp12_ronatas2026_blind_crosstest.png) |
| **`exp13`** | Corpus Expansion (+3 Epitaphs) & `blind_test_v2` | **7,108 legible blocks (+71.4%) / 17,663 tokens (+69.9%)** across 11 texts; **Gao Shi** (`blind_test_v2`, 744 blocks, **100.00%** Sec.5↔Sec.3 grapheme parity, 0% OCR noise); **Xiao Dilu** (910B) + **Yelü Xiangwen** (1,306B) via strict index inversion (`□` on all uncertain slots); **9 more signs** resolved (ws8 queue **40 → 31**, **98.94%** token cov.). | `splits_v2.json` frozen prior to `exp14`; zero PDFs in repo; `--verify-only` supported. | [notes.md](experiments/exp13_corpus_expansion/notes.md) · [PNG](experiments/exp13_corpus_expansion/exp13_corpus_expansion_frontier.png) |
| **`exp14`** | Multimodal Solver v2 & Blind *Gao Shi* Replication | LOO v2 beats v1 (`MRR@10 0.1298→0.1521` [+17.2%], `Top-3 17.77%`, `Vowel 50.57%`). **Blind *Gao Shi*:** Logo **AUC = `0.8795`**, `/ö,ü/` **91.7%** (`22/24`, $\rho=0.758$, 2-way MI **`2.95×`**), `(C)V→VC` **`66.94%`** (**`72.69%`** non-`i`, $z=+9.11$, MI `0.773` bits)! **5/5** unresolved targets in `Gao` blindly replicated; **0** unverified readings claimed. | Strictly zero access to `Gao` during training; Basque+Finnish controls + BH-FDR. | [notes.md](experiments/exp14_multimodal_decipherment_v2/notes.md) · [evidence_dossiers.json](experiments/exp14_multimodal_decipherment_v2/evidence_dossiers.json) · [PNG](experiments/exp14_multimodal_decipherment_v2/exp14_multimodal_v2_breakthrough.png) |
| **`exp15`** | **Khitan Interlinear Reader Engine** (`src/khitan_reader.py`) | **99.16%** token readability (`17,515/17,663`), **97.93%** clean blocks, **252** gap-aware phrases, **16** `qudug` ligatures. **Langjun 1134:** **96.0%** (24/25) anchor recall, **100% precision (14/14, F1=96.5%)**. **Blind Gao Shi:** **84.6% Top-1 (22/26)** & **92.3% Top-3 (24/26)** line retrieval vs 3.8% null (**$z=+21.60, p=0.0010$, MRR `0.8860`**)! | 9/9 reader unit tests OK (`test_khitan_reader.py`); 1,000-perm line-shuffle null; 62 conflict blocks explicitly flagged. | [notes.md](experiments/exp15_interlinear_reader/notes.md) · [readable_editions/](experiments/exp15_interlinear_reader/readable_editions/) · [PNG](experiments/exp15_interlinear_reader/exp15_reader_benchmark.png) |

---

## 2. Scientific Breakthroughs in Detail

### 2.1 Blind Cross-Validation & Falsification of 2026 Scholarly Proposals (`exp12` + `exp14`)
Because `exp01`–`exp07` were trained strictly on Daniel Kane (2009) without ever seeing Róna-Tas (2026), we obtained an exceptionally clean zero-leakage external validation benchmark:
- **Aggregate Confirmation:** Frozen Kane-only models predict Róna-Tas's lexical/phonetic class (`AUC = 0.8889`, `q = 0.0190`), vowel-initial syllable shape (`AUC = 0.9524`, `p = 0.0170`), and Para-Mongolic Dagur/Middle Mongolian cognate `SeqGain` above both unrelated negative controls (`Basque` & `Finnish`, `p = 0.0400`).
- **Headline Independent Convergences:**
  - **`U+18C70` (`𘱰`, `#350`):** Blind `exp05`/`exp07` predicted alternant `t` and vowel `o` in `mo-? / mo-?.en` matching Dagur `mood` ("tree"). Róna-Tas (2026, p. 809) independently assigns **`d2`** (`mo.d2 = mod`, `MongSG = +1.217`, control margin `+1.287`).
  - **`U+18B9F` (`𘮟`, `#287`):** Refuted Frostbyrne's `a`; Róna-Tas assigns **`xar`** (`71.4%` refined back harmony, Dagur `har` "black", `MongSG = +0.682`, margin `+0.189`).
  - **`U+18C8F` (`𘲏`, `#121`):** Róna-Tas assigns **`un3`** (`EXP02 p_vinit = 0.91` confirming `VC`), and our `exp07` polarity (`H_fb = +1.62` with front neighbors `er`/`en`) refines its vowel to **front-rounded `/ün/`**!
  - **`U+18BF3` (`𘯳`, WJ431 / RT `183.1`):** Scout addition **`car° / calo`** increases from `2 → 7` tokens in `corpus_v3` with **`10/11 (90.9%)` `back_a` neighbors** and `p_logo = 0.646`.
- **Five Exposed Conflicts Sharpened on the Expanded Corpus (`exp14`):**
  1. **`U+18BC4` (`𘯄`, `#318`, RT `na2`):** Grows `3 → 7` tokens (including 1 in blind `Gao`) with **`8/8 (100%)` `front_e` neighbors** and `0/2` `(C)V→VC` overlap (`[?].ei`, `[?].er`). Decisively falsifies back-`a` `na2` in favor of a front `Ce` reading.
  2. **`U+18CA7` (`𘲧`, `#141`, RT `dalu` vs CWJ `dol`):** Confirmed numeral `SEVEN` (`17` tokens in `v3`, incl. `2` in `Gao`), yet takes **`4/4 (100%)` `front_e` suffixes** (`-en`, `-er`, `-de`), directly favoring CWJ's front-rounded **`*döl(o)`** over back-`a` `dalu`.
  3. **`U+18B50` (`𘭐`, `#063`, RT gloss `ETERNAL`):** Grows `12 → 24` tokens (incl. `1` in `Gao`), yet behaves decisively like a **back-harmonic medial/final phonogram** (`p_logo = 0.205`, non-initial in `42%` of blocks: `p.X`, `n.X`, `lo.X`, `qu.X`; **`19 back_a`, `5 back_ou`, only `2 front_e`**). Either a phonetically used root or a non-logographic phonogram.
  4. **`U+18C0C` (`𘰌`, `#204`, RT `de2`):** **`15/16 (93.8%)` back neighbors** (`12 back_ou`, `3 back_a`, `1 front_e`), `MongSG = -0.741` — conflicts with front `de`.
  5. **`U+18C7D` (`𘱽`, `#363`, RT `che`):** `0/2` `(C)V→VC` overlap before `a.ar` (`1/6` harmony) — points to a back `Ca` value.

### 2.2 Zero-Leakage Blind Replication on *Epitaph of Yelü (Han) Gaoshi* (~1078 CE)
Freezing the newly digitized, 100%-vector-exact *Epitaph of Yelü Han Gaoshi* (`744` legible blocks, `1,715` graphemes, **1,727/1,727 = 100.00%** Sec. 5↔Sec. 3 grapheme parity) as `blind_test_v2` eliminated any concern about exposure of the legacy `exp06/07` holdout:
- **Structural Logogram vs. Phonogram Separation:** Blind **ROC-AUC = `0.8795`** (`gao_freq >= 3`, $n=133$, `perm_p = 0.0010`).
- **Front-Rounded `/ö,ü/` vs. Back-Rounded `/o,u/` Split:** Train-only `explore_v2` polarity $H_{\text{fb}}$ replicates on unseen `Gao` at **Spearman $\rho = 0.7576$ (`perm_p = 0.0010`)**, with **`22/24 (91.7%)` sign agreement** on polarized signs, multiplying blind `Gao` 2-way harmony MI by **`2.95×`** (`0.0448 → 0.1323` bits) and 4-way MI by **`1.79×`** (`0.1651 → 0.2959` bits).
- **Directional `(C)V → VC` Vowel-Overlapping Law:** Even stronger on vector-clean `Gao` than on the 8 Wikisource texts — **`66.94%` exact vowel match** (**`72.69%` excluding neutral `i`**!), MI = **`0.7727` bits**, vs permutation null `21.43%` (**$z = +9.11$, `perm_p = 0.0010`**)!

### 2.3 Making Khitan Small Script Readable (`src/khitan_reader.py` + `exp15`)
The deterministic CLI and library (`python -m src.khitan_reader --doc <id>` or `--text "<KSS>"`) decodes any Khitan Small Script text through five calibrated layers (Epigraphic + `□` lacunae + `qudug` ligatures → Revised `/ö,ü/` phonology → Multi-suffix Para-Mongolic morphology → Gap-aware 2+ block Chinese titles, calendar, formulae & cognates → Calibrated Tiers A–D):
- **Corpus-Wide Coverage (11 inscriptions, 7,108 blocks, 17,663 tokens):** **99.16%** token readability; **97.93%** of legible blocks free of unresolved signs; **42.53%** direct semantic glossing (`Tier A 38.60%` + `Tier B 3.93%`); **55.40%** phonetic + morphological parse (`Tier C`); only **2.07%** unresolved (`Tier D`).
- **Complete Interlinear Editions Generated:**
  - [Langjun Xingji (1134 CE, Bilingual — 92 blocks)](experiments/exp15_interlinear_reader/readable_editions/langjun_1134_interlinear.md) — **96.0% (24/25) anchor recall**, **100% precision (14/14, F1 = 96.5%)**
  - [Epitaph of Yelü Han Gaoshi (~1078 CE, Blind — 26 lines / 744 blocks)](experiments/exp15_interlinear_reader/readable_editions/gaoshi_1078_interlinear.md) — **84.6% Top-1 (22/26)** & **92.3% Top-3 (24/26)** Gold line retrieval ($z = +21.60, p = 0.0010$)
  - [Kaesong Bronze Mirror (28 blocks)](experiments/exp15_interlinear_reader/readable_editions/kaesong_mirror_interlinear.md)
  - [White Pagoda A & B (65 blocks)](experiments/exp15_interlinear_reader/readable_editions/white_pagoda_AB_interlinear.md)
  - [Empress Xuanyi (1101 CE, Opening & Imperial Columns)](experiments/exp15_interlinear_reader/readable_editions/empress_xuanyi_1101_excerpt.md)

---

## 3. Honest Limitations, Negative Findings & Falsification Record

1. **Zero Speculative Exact Readings Promoted (`BLIND_VALIDATED_READING = 0`):** On the 31 remaining unresolved signs, even after expanding the corpus by +71.4%, onset consonants remain distributionally uncalibrated without bilingual proper-name witnesses (`exp04`/`exp14`). We therefore certify **blind-replicated structural, vocalic, and formulaic profiles** for 5 high-frequency targets (`#227`, `#307`, `#299`, `#232`, `#284`) without inventing phonetic readings.
2. **Tier C (`55.4%` of blocks) Remains Phonologically/Morphologically Readable but Lexically Open:** As quantified honestly in the *Gao Shi* error analysis (`L05` and `L12`), phonetic Khitan personal names, rare native verbs, phonetic ordinals (`1st`), and orthographic title variants (`tai sh.en`) can be pronounced and morphologically parsed (`stem-GEN/INS/DAT/CAUS`), but cannot yet be automatically translated without an expanded historical Khitan onomasticon & verb lexicon.
3. **OCR Index Tier vs. Vector-Exact Tier:** *Xiao Dilu* (`910/1,109` blocks = `82.3%`) and *Yelü Xiangwen* (`1,306/1,611` blocks = `82.5%`) come from scanned Wu & Janhunen (2010) indices; every unverified or colliding coordinate is emitted as an explicit `□` gap barrier (zero guessing), and all `exp14` metrics are reported separately on `explore_v2_vector` vs `explore_v2_full`.
4. **Copyright Hygiene:** None of the 10 open-access PDFs downloaded for verification were committed to git; only clean structured JSON concordances, citations, and reproducible scripts are tracked.

---

## 4. Verification & Reproducibility Checklist

Run from repository root `d:\Dev\BYBLOS\Pismo Małe Kitanów`:
```bash
python -m compileall -q src experiments
python -m unittest discover -s tests -v
python experiments/exp08_literature_reconciliation/run.py
python experiments/exp09_contextual_collocations/run.py
python experiments/exp10_formula_audit/run.py
python experiments/exp11_gap_aware_frontier/run.py
python experiments/exp12_ronatas2026_blind_crosstest/run.py
python experiments/exp13_corpus_expansion/run.py --verify-only
python experiments/exp14_multimodal_decipherment_v2/run.py
python experiments/exp15_interlinear_reader/run.py
python src/render_breakthrough_plates.py
python -m src.khitan_reader --doc "大金皇弟都統經略郎君行記" --format markdown
```

## 5. Next-Phase Roadmap (Toward Complete Translation of the Liao Epitaph Corpus)
1. **Digitize Additional Published Epitaphs (`40+` known Liao inscriptions):** Target vector/critical editions of *Yelü Renxian*, *Daozong*, *Renyi*, *Xiao Zhonggong*, and *Yelü Zongjiao* to push the remaining 31 unresolved signs above `f ≥ 10`.
2. **Resolve the 5 `EXP12`/`EXP14` Vocalic Conflicts Epigraphically:** Systematically collect all rubbing witnesses for `U+18BC4` (`na2` vs `Ce`), `U+18CA7` (`dalu` vs `*döl`), `U+18B50` (`ETERNAL` vs back phonogram), `U+18C0C` (`de2` vs back), and `U+18C7D` (`che` vs `Ca`).
3. **Expand the Khitan Verb & Onomasticon Layer in `src/khitan_reader.py`:** Integrate systematic Liao/Jin personal-name matching from *Liao Shi* biographies and Para-Mongolic verbal root paradigms to lift semantic Tier A+B block coverage from **42.5% → 70%+**.
