# Experiment 11: Gap-Aware Corpus Audit, Complete 67-Sign Frontier & `corpus_blocks_v2_gap_aware.json`

## 1. Gap-Aware Structural Audit (100% Parity with Upstream Blocks)
- **Lines parsed & verified:** **145** (0 block mismatches against `corpus_blocks.json`).
- **Within-line adjacent pairs:** **4003 → 3905** clean pairs (**98** gap-crossing pairs removed).
- **Within-line triples:** **3858 → 3685** clean triples (**173** gap-crossing triples removed).
- **Duplicate adjacent-line candidates flagged (retained in raw):** `[{'doc': 'EmpressXuanyi_1101', 'line': 2, 'blocks': 7, 'glyphs': 16}]` (`EmpressXuanyi_1101` line 2 duplicates line 1: 7 blocks, 16 graphemes; excluding it yields **3680** clean triples).

## 2. Survival of Exploratory Contextual Patterns Under Gap Filtering
| Pattern | Eligible | Target | Hits | Baseline Hits |
|---|---:|---:|---:|---:|
| `227` (`U+18C1B`) → `k.em` (`YeluDilie_1092`) | 1568 | 8 | 3 | 15 |
| `307-244-080` → X → `ku.u.un` (Dilie + Hudujin) | 2881 | 3 | 3 | 14 |
| `284-089` → `159-339` → `262(/205)` (all docs) | 3685 | 6 | 3 | 3 |
| `232-339` → `a.ai` (Dilie + Hudujin) | 3027 | 3 | 2 | 15 |

## 3. Complete 67-Sign Undeciphered Frontier (`frontier_67.csv`)
- `published_proposal` (Róna-Tas 2026): **26 types** (100 tokens)
- `ligature_component` (`U+18CD1` in Kane #380 `qudug`): **1 type** (10 tokens)
- `unresolved` queue: **40 types** (130 tokens)

## 4. Impact Audit on EXP01–EXP07 & EXP03 2-Block Chinese Matches
- **Within-block analyses (EXP01, EXP02, EXP04, EXP05, EXP06, EXP07):** `within_block_stats_exp01_to_exp07_invariant = True` — 100% unchanged because all 4,148 word blocks are preserved identically.
- **EXP03 2-block Chinese title/era hits (`explore_train`):** Out of **5** hits:
  - **5/5** survive `freq >= 2` under strict within-line gap-aware filtering.
  - **0** hits lost ≥1 occurrence specifically to an explicit gap barrier (`□`/`⬚`/`〇`); **0** had reduced count from line-boundary or gap filtering; **0** dropped below `freq >= 2`.

| KSS Reading | Chinese | Gloss | EXP03 Flat | Within-Line | Gap-Aware Clean | Lost (Line) | Lost (Gap) | Survives ≥2 |
|---|---|---|---:|---:|---:|---:|---:|---|
| `l.iu s.eu` | 留守 | regent_governor | 3 | 3 | 3 | 0 | 0 | YES |
| `tai ui` | 太師 | grand_preceptor | 4 | 4 | 4 | 0 | 0 | YES |
| `tai sh` | 太師 | grand_preceptor | 3 | 3 | 3 | 0 | 0 | YES |
| `z.ie du` | 司徒 | minister_education | 2 | 2 | 2 | 0 | 0 | YES |
| `c.ang sh` | 尚書 | director_secretariat | 2 | 2 | 2 | 0 | 0 | YES |
