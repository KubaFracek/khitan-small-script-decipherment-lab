# Experiment 25: Formal Cognitive & Epigraphic Ceiling Analysis ("Where Math Stops and Archaeology Begins")

**Corpus:** `corpus_v5_ceiling.json` (**19 inscriptions, 13,252 legible blocks, 33,318 graphemes, 402 unique graphemes, 4,848 unique word blocks**; `200` random document orderings, `SEED = 20261213`).

## 1. Empirical Scaling Laws (Heaps & Zipf)
- **Grapheme Inventory (Heaps' Law):** $V_g(N) = 69.31 \cdot N^{0.1704}$ ($R^2 = 0.98380$) — **strongly saturating** (`402 / 470` Unicode signs already observed).
- **Word-Block Lexicon (Heaps' Law):** $V_b(B) = 3.32 \cdot B^{0.7687}$ ($R^2 = 0.99968$) — **highly open** (`3,222` hapax word-blocks = **`24.3%`** of all running blocks; **`34.1%`** occur `≤ 2` times!).
- **Zipf Exponents:** Graphemes $\alpha_g = 1.267$ ($R^2 = 0.9428$); Word Blocks $\alpha_b = 0.827$ ($R^2 = 0.9752$).

## 2. Extrapolation to the Full Known Liao/Jin Epigraphic Corpus (~45 Epitaphs)
| Corpus Size (Graphemes) | Approx. Epitaphs | Est. Blocks | Heaps Unique Glyphs | Projected `unres31` `f ≥ 5` | Projected `unres31` `f ≥ 10` |
|---:|---:|---:|---:|---:|---:|
| 33,318 | 19.0 | 13,252 | 408.6 | 19.0 / 31 | **10.0 / 31** |
| 50,000 | 28.5 | 19,887 | 437.9 | 24.4 / 31 | **14.9 / 31** |
| 65,000 | 37.1 | 25,853 | 457.9 | 26.1 / 31 | **18.8 / 31** |
| 100,000 | 57.0 | 39,774 | 470.0 | 27.9 / 31 | **23.9 / 31** |

## 3. Where Math Stops and Archaeology Begins
- **Already Achieved (`strict_blind` LOO on 19 inscriptions):** **`99.02%`** token readability, **`70.40%`** semantic block understanding (`Tier A = 37.07%`, `Tier B = 33.33%`), **`0/200` (`0.0%`)** WSD homophony errors on the 200-block audit (`exp24`), and **`85.7%`** (`48/56`) recovery of *Daozong*/*Renyi* Classical Chinese parallel anchors.
- **Engineering / Digitization Barrier (~8–12 pp additional semantic gain):** Digitizing the remaining ~25 print-only / pre-2020 raster Liao/Jin epitaphs (Liu 2014; Chinggeltei 2017; ~65,000 total graphemes) would push `unres31` signs at `f ≥ 10` from `10` to `~15.4 / 31` and lift semantic coverage toward **~78–82%**.
- **Fundamental Archaeological / Information-Theoretic Ceiling (final ~18–22%):** Uncalibrated onset consonants (`BLIND_VALIDATED_READING = 0`), single unglossed cognates failing BH-FDR (`0/141`), `24.3%` hapax word-blocks (personal names, rare native verbs), and poetic reduplications (`7.69×` in elegies). Crossing this final ~20% requires newly excavated bilingual inscriptions.

![Experiment 25 Formal Ceiling Curves](exp25_true_ceiling_curves.png)
