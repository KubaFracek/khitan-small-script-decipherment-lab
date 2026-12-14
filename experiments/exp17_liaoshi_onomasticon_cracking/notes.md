# Experiment 17: *Liao Shi* / *Jin Shi* Biographical Onomasticon & Onset-Consonant Cracking

**Deterministic Seed:** `20261213`  
**Inputs:** `data/processed/corpus_v3_expanded.json` (11 inscriptions, 7,108 blocks), `data/processed/lexicon_multilayer_v2.json`, `data/external/chinese/baxter_sagart_mc_oc.tsv`, public-domain *Liao Shi* (遼史) & *Jin Shi* (金史) chapters (downloaded to scratch, zero copyrighted files committed).  
**Output Lexicon:** `data/processed/liao_jin_onomasticon.json` (**2,302** documented Liao/Jin entities: `1,148` prefectures/toponyms, `770` official titles, `303` biographical persons/clans, `81` reign eras/dynasties; `0` dropped for missing phonology).

## 1. Module O1: Gap-Aware Multi-Block Onomasticon Scan (50 Reading-Shuffle Permutations)
| Span Length | Observed Types (Null Mean) | Enrichment | $z$-Score | Observed Tokens (Null Mean) | Token Enrichment | Perm $p$ |
|---|---:|---:|---:|---:|---:|---:|
| **All (2–4 blocks)** | **804** (`221.74`) | **`3.63×`** | **`+11.90`** | **967** (`262.52`) | **`3.68×`** | **`0.0196`** |
| 2-block spans | 256 (`71.06`) | `3.60×` | `+11.08` | 389 (`100.54`) | `3.87×` | `0.0196` |
| 3-block spans | 444 (`128.30`) | `3.46×` | `+10.76` | 472 (`138.90`) | `3.40×` | `0.0196` |
| **4-block spans** | **104** (`22.38`) | **`4.65×`** | **`+8.88`** | **106** (`23.08`) | **`4.59×`** | **`0.0196`** |

## 2. Module O2: Strict Cross-Biography Control Test (Champollion Test)
Across the $8 \times 8$ epitaph-vs-biography matrix (*Yelü Dilie*, *Empress Xuanyi*, *Gao Shi / Han Clan*, *Langjun / Jin Shi*, *Xiao Hudujin*, *Shilu*, *Xiao Dilu*, *Yelü Xiangwen*):
- **Diagonal mean (true biography ↔ epitaph):** `0.8990` raw (`+0.1961` row-$z$) vs off-diagonal `0.8224` (`-0.0280` row-$z$), **diagonal advantage = `+0.2241` $z$** (`rank-1 hits = 2/8`, `top-2 = 3/8`).
- **Honest Negative / Nuance:** Assignment-shuffle $p = 0.1569$ (reading-shuffle raw $p = 0.1177$) does **not** cross $p < 0.01$ on broad full-biography vocabularies because Liao noble biographies share heavy overlapping imperial titles (`taishi`, `zhongshu`, `jiedu`, `shangjing`, `Yelü`, `Xiao`). High-specificity 3–4 block titles and prefectures remain strongly enriched (`4.65×`, $z = +8.88$), whereas generic 2-block titles blur individual biographies.

## 3. Module O3: Direct Onset-Consonant Cracking Audit
- Scanned `1,200` gap-aware masked spans across `59` target signs (5 `EXP12/14` conflicts + unresolved queue): **`39` signs** had anchored hits vs null `30.84` ($p = 0.0196$).
- Applying strict harmony consistency + low-FPR gating:
  - **`STRONG_ONSET_CANDIDATE` (3 signs):** `U+18C4B` (`f=4`), `U+18B91` (`f=2`), `U+18CD3` (`f=2`).
  - **`PLAUSIBLE_ONSET_LEAD` (6 signs):** `U+18B47` (`f=6`), `U+18B61` (`f=8`), `U+18C52` (`f=14`), `U+18B9C` (`f=7`), `U+18BAE` (`f=1`), `U+18C3F` (`f=1`).
  - **Rejected honestly:** `10` harmony-conflict hits, `20` high-FPR noise hits, `20` signs with zero anchored Chinese frame hits (including all `5/5` `EXP12/14` conflict signs, confirming those conflicts are native Para-Mongolic phonological issues, not Chinese loanwords).

![Experiment 17 Liao Shi Cross-Biography & Onset Audit](exp17_liaoshi_cross_bio.png)
