# Experiment 18: Khitan Root & Verb Lexicon — Cracking `Tier C` (55.4% Blocks) with Zero-Leakage Provenance & POS-Constrained Cognates

**Deterministic Seed:** `20261213`  
**Output Lexicon:** `data/processed/khitan_root_lexicon.json`

## 1. Track A: Zero-Leakage Provenance-Tagged Scholarly Roots
Parsed **1,256** entries from Róna-Tas (2026) Vol. 1 Sec. 4 (*Extended Lexicon*, pp. 115–280) + **70** verified Wu & Janhunen (2010) stems + Kane (2009) core vocabulary → **790 merged scholarly roots** + **776 scholarly phrases**:
- **Zero-Leakage Isolation for Blind *Gao Shi*:** **`628`** roots (`607` phrases) are **attested outside *Gao Shi*** (`attested_outside_gaoshi = true`), while **`162`** roots (`169` phrases) attested ONLY in *Gao Shi* are strictly quarantined in `strict_blind` evaluation!
- **Consensus Tiers:** `CONFIRMED_BILINGUAL`: `134` · `CROSS_AUTHOR_CONSENSUS`: `435` · `SINGLE_AUTHOR_PROPOSAL`: `221`.
- **POS Breakdown:** `NOUN_COMMON`: `412` · `TITLE_PROPER`: `141` · `VERB`: `131` · `MODIFIER_PARTICLE`: `106`.
- **`Tier C` Rescue Impact (out of `3,938` `Tier C` blocks in `exp15`):**
  - **Strict Blind (attested OUTSIDE *Gao Shi*):** **`1,948 / 3,938` blocks (`49.47%`)** and **`169 / 351` (`48.15%`)** recurring stems (`f ≥ 3`) rescued with ZERO leakage!
  - **Full Scholarly Mode:** **`2,292 / 3,938` blocks (`58.20%`)** and **`210 / 351` (`59.83%`)** recurring stems rescued!

## 2. Track B: Morpho-Syntactic POS Classifier & POS-Constrained Cognate Induction
- **LOO POS Classifier (`n = 283` known stems outside *Gao Shi*, 500-perm null):**
  - Ridge LOO: **Acc = `52.65%`**, **Macro-F1 = `0.4263`**, **`VERB` ROC-AUC = `0.7396`** (`F1 = 0.500`), `MODIFIER_PARTICLE` AUC = `0.6733`, `TITLE_PROPER` AUC = `0.6527`, `NOUN_COMMON` F1 = `0.6369`.
- **POS-Constrained Para-Mongolic Cognate Matching vs Size- & POS-Matched Basque & Finnish UD Controls (`VERB: 550`, `NOUN: 1,899`, `MODIFIER: 721`):**
  - **Known Khitan Stems (`n = 397`):** Mongolic mean similarity **`0.7781`** vs Basque **`0.6930`** (`+0.0852`, **`p = 0.001`**) and harmonic Finnish **`0.7004`** (`+0.0778`, **`p = 0.001`**). Gold-POS matching raises margin to `+0.0889` / `+0.0813` and top-1 semantic hits (`17 → 19`).
  - **Unglossed Recurring `Tier C` Stems (`n = 141`, 2,000 perms):** Collective Para-Mongolic signal strongly beats BOTH POS-matched **Basque (`+0.0685`, `p = 0.001`)** and **Finnish (`+0.0580`, `p = 0.001`)** — **yet `0 / 141` individual stems survive BH-FDR ($q < 0.05$ or $0.10$) on phonology alone**, proving honestly that collective Para-Mongolic affinity is real while individual novel etymologies still require contextual or bilingual confirmation!

## 3. Track C: Khitan Poetry & Elegiac Parallelism Audit
- Across 4 poetic/elegiac sections (*Xiao Dilu* 8-line poem, *Empress Xuanyi*, *Yelü Dilie*, *Xiao Hudujin*) vs prose controls:
  - **Reduplication & *Figura Etymologica*:** **`1.632` vs `0.212` per 100 adjacent pairs — `7.69×` poetic enrichment (`p = 0.001` hypergeometric)!**
  - *Empress Xuanyi* elegy specifically shows elevated stem reduplication (`p = 0.006`) and adjacent inflected-tag parallelism (`p = 0.040`).

![Experiment 18 Root POS Classifier & POS-Constrained Cognates](exp18_root_pos_and_cognates.png)
