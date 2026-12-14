# EXP22: Visual Epigraphic Audit of the 5 Róna-Tas (2026) Conflicts & Top-5 Frontier Signs

- **Seed:** `20261213` | **Exact EXP19 Pre-Audit Parity Verified:** `True`
- **Audit Protocol:** 100% manual visual verification of EVERY non-vector scan witness against original printed PDF scans — **Chinggeltei et al. (1985)** *Qidan Xiaozi Yanjiu* (both the official Grapheme Concordance Index AND the vertical KSS facsimile text + neighbor concordance double-locks) and **Wu & Janhunen (2010)** *New Materials on the Khitan Small Script* (List of Blocks Index).
- **Ledger:** `experiments/exp22_visual_epigraphic_audit/verified_conflict_witnesses.json` (all 102 conflict witnesses + 31 top-5 frontier scan witnesses).
- **Non-Destructive Lexicon Update:** `data/processed/lexicon_multilayer_v4_verified.json`.

## 1. Executive Summary & Forensic OCR Catch

- **All 102 conflict witnesses audited:** 34 `VECTOR_EXACT_VERIFIED` + 68 non-vector scan witnesses (21 WJ2010 + 47 Ch85).
- **67 / 68 non-vector conflict witnesses (98.53%)** are **100% block-exact `CONFIRMED_ON_FACSIMILE`** (target sign AND every single harmony/directional neighbor inside each block confirmed visually).
- **1 real OCR artifact caught & purged (`OCR_ARTIFACT_REJECTED`):**
  - **`C063-W35` (`U+18B50 #063`, *Emperor Daozong* `Dao L26-slot25`, `block_idx=16`):** Chinggeltei (1985) Concordance p. 692 (PDF p. 697) prints `道 20—25` (standalone `#063`), NOT `道 26—25`. The `ch85_template_verified` digit matcher misread `0 → 6`, injecting a phantom standalone `#063` into `Dao L26-slot25`. Visual inspection of the *Daozong* facsimile (Ch85 p. 524, PDF p. 529, L26 col 2 slot 25) proves the stone actually prints **`#243` (`U+18C2B`, glossed `礼` 'rite')**! Purged completely from all verified statistics.
- **2 Ch85 editorial partial-damage restorations flagged for ultra-strict sensitivity:**
  - `C141-W21` (`U+18CA7 #141`, `Xu L9-slot28 [141,222,140]`, Ch85 p. 564) and `C063-W27` (`U+18B50 #063`, `Xu L48-slot19 [51,261,63,196]`, Ch85 p. 577) are explicitly indexed in Chinggeltei's Concordance but enclosed in dashed partial-damage boxes on the facsimile. Both primary (`N=101`) and ultra-strict undamaged (`N=99`) statistics are reported below.
- **Crucial `U+18C7D (#363)` forensic check (`C363-W12`, `Ren L25-slot12 [363,144]`):** High-DPI zoom of Ch85 p. 508 proves `#363 + #144 (un)` is 100% genuine on the facsimile (identical `#144` glyph to slot 11 directly above; Ch85 Concordance p. 718 has a minor typesetter typo printing `25-11②` instead of `25-12②`).
- **Top-5 frontier signs scan audit (`#227 U+18C1B`, `#307 U+18BB4`, `#326 U+18C52`, `#232 U+18C20`, `#284 U+18B9C`):** **5/5 (100%)** `blind_test_v3` (`Dao`/`Ren`) Ch85 witnesses and **26/26 (100%)** WJ2010 scan witnesses confirmed block-exact on facsimile (`U+18B9C` has 0 scan witnesses — 100% vector_exact).

## 2. Empirically Verified OCR/Template Pipeline Precision

| Pipeline | Subset | Audited `N` | Block-Exact Confirmed | Artifacts Rejected | Empirical Precision | 95% Clopper-Pearson CI |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `ocr_index_verified_v3` (WJ2010) | 5 Conflicts | 21 | 21 | 0 | **100.00%** | `[83.9%, 100.0%]` |
| `ocr_index_verified_v3` (WJ2010) | Top-5 Frontier | 26 | 26 | 0 | **100.00%** | `[86.8%, 100.0%]` |
| `ocr_index_verified_v3` (WJ2010) | **Combined Total** | 47 | 47 | 0 | **100.00%** | `[92.5%, 100.0%]` |
| `ch85_template_verified` (Chinggeltei 1985) | 5 Conflicts | 47 | 46 | 1 | **97.87%** | `[88.7%, 100.0%]` |
| `ch85_template_verified` (Chinggeltei 1985) | Top-5 Frontier | 5 | 5 | 0 | **100.00%** | `[47.8%, 100.0%]` |
| `ch85_template_verified` (Chinggeltei 1985) | **Combined Total** | 52 | 51 | 1 | **98.08%** | `[89.7%, 100.0%]` |
| **All Scan Pipelines Combined** | 5 Conflicts | 68 | 67 | 1 | **98.53%** | `[92.1%, 100.0%]` |
| **All Scan Pipelines Combined** | Top-5 Frontier | 31 | 31 | 0 | **100.00%** | `[88.8%, 100.0%]` |
| **All Scan Pipelines Combined** | **Combined Total** | 99 | 98 | 1 | **98.99%** | `[94.5%, 100.0%]` |

## 3. Side-by-Side Pre-Audit (`exp19` Raw v4) vs Post-Audit (`exp22` 100% Facsimile-Verified)

| Sign | RT2026 | Raw `N` (`vec`/`WJ`/`Ch85`) | Verified `N` (Strict `N`) | Pre-Audit (`exp19`) Primary Test & BH-FDR `q` | Post-Audit Primary (`N=101`) Test & BH-FDR `q` | Post-Audit Ultra-Strict (`N=99`) Test & BH-FDR `q` | Final Verdict |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| `U+18BC4` (#318) | `na2` | 11 (`4`/`3`/`4`) | **11** (11) | H2 0/12 (p=1.00e-07, **q=1.30e-06**; ub 0/6, q=0.001); Dir 0/7 (p=1.50e-03, **q=2.78e-03**) | H2 0/12 (p=1.00e-07, **q=1.30e-06**; ub 0/6, q=0.001); Dir 0/7 (p=1.50e-03, **q=2.78e-03**) | H2 0/12 (p=1.00e-07, **q=1.30e-06**; ub 0/6, q=0.001); Dir 0/7 (p=1.50e-03, **q=2.78e-03**) | **FACSIMILE_VERIFIED_FALSIFIED** |
| `U+18CA7` (#141) | `dalu (vs CWJ dol; SEVEN)` | 30 (`11`/`6`/`13`) | **30** (29) | H2 0/6 (p=3.16e-04, **q=6.85e-04**; ub 0/4, q=0.008) | H2 0/6 (p=3.16e-04, **q=6.85e-04**; ub 0/4, q=0.008) | H2 0/5 (p=1.21e-03, **q=2.62e-03**; ub 0/3, q=0.026) | **FACSIMILE_VERIFIED_FALSIFIED** |
| `U+18B50` (#063) | `ETERNAL` | 40 (`13`/`11`/`16`) | **39** (38) | non-init 13/40 (32.5%, stand 16/40); p=0.0408, **q=0.0531** | non-init 13/39 (33.3%, stand 15/39); p=0.0335, **q=0.0435** | non-init 12/38 (31.6%, stand 15/38); p=0.0592, **q=0.0667** | **FACSIMILE_VERIFIED_FALSIFIED** (strict: `REQUIRES_EPIGRAPHIC_REVIEW`) |
| `U+18C0C` (#204) | `de2` | 9 (`3`/`1`/`5`) | **9** (9) | H2 2/20 (p=7.30e-07, **q=4.76e-06**; ub 0/5, q=0.008) | H2 2/20 (p=7.30e-07, **q=4.76e-06**; ub 0/5, q=0.008) | H2 2/20 (p=7.30e-07, **q=4.76e-06**; ub 0/5, q=0.009) | **FACSIMILE_VERIFIED_FALSIFIED** |
| `U+18C7D` (#363) | `che` | 12 (`3`/`0`/`9`) | **12** (12) | H2 2/19 (p=1.85e-06, **q=8.03e-06**; ub 1/3, q=0.291); Dir 0/11 (p=3.64e-05, **q=1.18e-04**) | H2 2/19 (p=1.85e-06, **q=8.03e-06**; ub 1/3, q=0.291); Dir 0/11 (p=3.64e-05, **q=1.18e-04**) | H2 2/19 (p=1.85e-06, **q=8.03e-06**; ub 1/3, q=0.291); Dir 0/11 (p=3.64e-05, **q=1.18e-04**) | **FACSIMILE_VERIFIED_FALSIFIED** |

## 4. Detailed Epigraphic Findings per Conflict Sign

- **`U+18BC4` (#318, RT2026 `na2` → `*ne`):** **11/11 (100%) verified** (`4 vector + 3 WJ2010 + 4 Ch85`, 0 OCR artifacts). Every harmonic neighbor (`12/12 front_e`, `0 back`; `p=1.00e-07`, `q=1.30e-06`) and every non-`i` directional trigger (`0/7` match for `'a'`, observed `{'e': 7}`; `q=2.78e-03`) is facsimile-confirmed. Bonus epigraphic note: WJ2010 p. 356 also records 2 additional front-harmonic witnesses in *Xiao Dilu* (`D20-21`, `D23-3`: `[318,261,112,020]` = `?318.l.ge2.ei`) conservatively skipped by our v4 index parser, further strengthening `*ne`.
- **`U+18C7D` (#363, RT2026 `che` → `*cha`):** **12/12 (100%) verified** (`3 vector + 9 Ch85`, 0 OCR artifacts). All 10 `a`-triggers (`?363.a.ar` x6, `?363.a.[MONTH]` x4, incl. 3 in blind *Empress Renyi*) and the 1 `un`-trigger (`Ren L25-12 [363,144]`) are 100% visually confirmed on Ch85 facsimiles (`0/11` directional match for proposed `'e'`, `q=1.18e-04`; `2/19` front harmony, `q=8.03e-06`).
- **`U+18C0C` (#204, RT2026 `de2` → `*do/*du`):** **9/9 (100%) verified** (`3 vector + 1 WJ2010 + 5 Ch85`, 0 OCR artifacts). Every single neighbor in all 6 multi-glyph scan blocks (`D37-11`, `Xing 7-6`, `Ling 10-17`, `Ling 15-9`, `Xu 4-10`, `Xu 20-42`) is double-locked on facsimile and Concordance (`2/20` front harmony vs `18/20` back [`15 back_ou, 3 back_a`]; `p=7.30e-07`, `q=4.76e-06`; unique blocks `0/5`, `q=0.0084`).
- **`U+18CA7` (#141, RT2026 `dalu` → `*döl/*del` [SEVEN]):** **30/30 (100%) verified** (`11 vector + 6 WJ2010 + 13 Ch85`, 0 OCR artifacts). Standalone witnesses are explicitly glossed `七` ('seven') across *Xingzong*, *Daozong*, *Linggong*, *Zhonggong*, and *Gu Yelü*, while ALL `6` harmonic suffixations (`-en/-er/-de`) are 100% `front_e` (`0/6` back harmony, `p=3.16e-04`, `q=6.85e-04`; unique blocks `0/4`, `q=0.0075`). Remains significant under ultra-strict sensitivity excluding dashed-box `Xu L9-28` (`0/5`, `q=2.62e-03`; unique blocks `0/3`, `q=0.0257`).
- **`U+18B50` (#063, RT2026 `ETERNAL` → Dual Logogram/Phonogram Tension):** **39/40 verified (`13 vector + 11 WJ2010 + 15 Ch85`), 1 OCR artifact (`Dao L26-slot25`) caught and purged!** Purging the phantom standalone `#063` at `Dao L26-25` (true stone glyph `#243` `礼`) increases the non-initial proportion from `13/40 (32.5%, p=0.0408, q=0.0531)` to **`13/39 (33.3%, p=0.0335, q=0.0435 < 0.05)`** under the primary verified dataset (`FACSIMILE_VERIFIED_FALSIFIED` vs Kane pure-logogram baseline `19.8%`; `all_v4 p_logo` drops from `0.3479` to `0.3288`). However, under ultra-strict sensitivity ALSO removing the dashed-box partial-damage block `Xu L48-19` (`[51,261,63,196]`), non-initial usage is `12/38 (31.6%, p=0.0592, q=0.0667 > 0.05, REQUIRES_EPIGRAPHIC_REVIEW)`. Therefore, in our technical note we present `U+18B50` transparently as **borderline-significant dual logogram/phonogram evidence (`p=0.0335, q=0.0435` primary; `p=0.0592, q=0.0667` excluding dashed-box `Xu L48-19`)**, whereas the **4 vocalic conflicts (`#318`, `#363`, `#204`, `#141`) are 100% facsimile-verified with zero OCR artifacts and survive BOTH primary and ultra-strict BH-FDR `q < 0.003`!**
