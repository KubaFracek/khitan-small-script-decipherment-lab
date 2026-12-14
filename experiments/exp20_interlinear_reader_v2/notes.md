# Experiment 20: Khitan Small Script Interlinear Reader v2 & Para-Mongolic SOV Clause Translator

**Deterministic Seed:** `20261214`  
**Engine:** [`src/khitan_reader.py`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/src/khitan_reader.py) (v2, 100% backward-compatible with v1)  
**Benchmark Runner:** [`experiments/exp20_interlinear_reader_v2/run.py`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/experiments/exp20_interlinear_reader_v2/run.py)  
**Assets Integrated (Read-Only):**
- `data/processed/corpus_v4_scaled.json` (**18 inscriptions**, **13,168 legible blocks**, **33,114 tokens**, including `blind_test_v2` *Gao Shi* and fresh `blind_test_v3` *Emperor Daozong* + *Empress Renyi*)
- `data/processed/khitan_root_lexicon.json` (`exp18`: **790** scholarly roots [`628` strictly outside *Gao Shi*, `162` *Gao Shi*-only quarantined in `strict_blind`] + **776** scholarly phrases [`607` outside *Gao Shi*])
- `data/processed/liao_jin_onomasticon.json` (`exp17`: **1,149** high-specificity 3–4 block Official Titles, Prefectures & Reign Eras with Liao LMC phonology)

---

## 1. Executive Summary — Cracking `Tier C` Without Data Leakage or `Tier A` Inflation

In `exp15` (Reader v1), token readability reached `99.16%`, yet **`55.4%`** of blocks on `corpus_v3` (**`59.26%`** across all 18 inscriptions in `corpus_v4`) remained in `Tier C` (`PHONO_MORPH_ONLY`), leaving semantic coverage (`Tier A+B`) at `38.29%` on `corpus_v4`.

Reader v2 integrates three explicit execution modes (`v1_core`, `strict_blind` with automatic per-document siglum quarantine, and `full_scholarly`), strict anti-inflation confidence mapping (`SINGLE_AUTHOR_PROPOSAL`, `CROSS_AUTHOR_CONSENSUS`, and algorithmic Liao-LMC matches stay in `Tier B`; only `CONFIRMED_BILINGUAL` roots with confirmed units enter `Tier A`), gap-aware 3–4 block Liao/Jin onomasticon matching, and an honest Para-Mongolic **SOV Clause Chunker & EN+PL Sentence Translator** (`translate_line_sov()`), where every unglossed `Tier C/D` stem is explicitly shown as `[stem?]` (**zero fabricated words**).

| Benchmark / Corpus | Mode | Legible Blocks | Token Read. | Tier A | Tier B | **Semantic A+B** | Tier C | Tier D | Multi-Block Phrases |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Corpus v4 (18 docs)** | `v1_core` | 13,168 | 99.02% | 35.05% | 3.24% | **38.29%** | 59.26% | 2.45% | 375 |
| **Corpus v4 (18 docs)** | **`v2 strict_blind` (LOO)** | 13,168 | 99.02% | 37.58% | 32.70% | **70.28% (`+32.0 pp`)** | **27.27%** | 2.45% | **739** |
| **Corpus v4 (18 docs)** | `v2 full_scholarly` | 13,168 | 99.02% | 37.59% | 34.01% | **71.60% (`+33.3 pp`)** | **25.96%** | 2.45% | **838** |
| **Langjun (1134 CE)** | `v1_core` | 92 | 99.56% | 59.78% | 7.61% | **67.39%** | 31.52% | 1.09% | 14 (Prec 100%) |
| **Langjun (1134 CE)** | **`v2 strict_blind (-Lang)`** | 92 | 99.56% | 60.87% | 23.91% | **84.78% (`+17.4 pp`)** | **14.13%** | 1.09% | **15 (Prec 100%)** |
| **Langjun (1134 CE)** | `v2 full_scholarly` | 92 | 99.56% | 60.87% | 23.91% | **84.78%** | **14.13%** | 1.09% | **17 (Prec 100%)** |
| **Gao Shi (~1078, Blind v2)** | `v1_core` | 744 | 99.77% | 52.42% | 3.23% | **55.65%** | 43.82% | 0.54% | 51 |
| **Gao Shi (~1078, Blind v2)** | **`v2 strict_blind` (0 Gao-only)** | 744 | 99.77% | 55.11% | 27.82% | **82.93% (`+27.3 pp`)** | **16.53%** | 0.54% | **80** |
| **Gao Shi (~1078, Blind v2)** | `v2 full_scholarly` | 744 | 99.77% | 55.11% | 42.34% | **97.45%** | **2.02%** | 0.54% | **164** |
| **Daozong + Renyi (Blind v3)** | `v1_core` | 1,236 | 98.71% | 30.26% | 2.83% | **33.09%** | 63.51% | 3.40% | 24 |
| **Daozong + Renyi (Blind v3)** | **`v2 strict_blind (-Dao,-Ren)`** | 1,236 | 98.71% | 31.72% | 31.72% | **63.43% (`+30.3 pp`)** | **33.17%** | 3.40% | **45** |
| **Daozong + Renyi (Blind v3)** | `v2 full_scholarly` | 1,236 | 98.71% | 31.72% | 32.61% | **64.32%** | **32.28%** | 3.40% | **50** |

**Key `Tier C` Cracking Result:** Across all 18 inscriptions (`13,168` blocks), Reader v2 cracks **`4,213 / 7,804` (`54.0%`)** of all v1 `Tier C` blocks in strict Leave-One-Document-Out blind mode (`4,386 / 7,804 = 56.2%` in full scholarly mode), while keeping `Tier A` growth strictly bounded (`35.05% → 37.58%`, zero inflation).

---

## 2. Benchmark 1 — Bilingual *Langjun Xingji* (1134 CE, 92 Blocks)

| Metric | `v1_core` (`exp15`) | `v2 strict_blind (-Lang)` | `v2 full_scholarly` |
|---|---:|---:|---:|
| Semantic Block Coverage (`Tier A+B`) | 67.4% | **84.8% (`+17.4 pp`)** | **84.8%** |
| Classical Chinese Parallel Anchor Recall | 24 / 25 (`96.0%`) | **25 / 25 (`100.0%`)** | **25 / 25 (`100.0%`)** |
| Multi-Block Phrase Precision | 100.0% (`14/14`) | **100.0% (`15/15`)** | **100.0% (`17/17`)** |
| Multi-Block Phrase Recall / **F1** | 93.3% / **96.5%** | **100.0% / 100.0%** | **100.0% / 100.0%** |

- In strict blind mode (quarantining *Langjun*-only entries), Reader v2 newly recovers `宥郡` (`ei.au g.ün`, matching *Youzhou* in Line 6's `宥州刺史`) without adding a single false-positive phrase from the 1,149-entry Liao/Jin 3–4 block onomasticon (`0` false positives!).
- In full scholarly mode, Reader v2 also resolves Line 2 `宫` (*palace hall*, `g.iu.ung t.ie.en`) and Line 4 `em2-en nai-d` (*local officials*, `有司`).

---

## 3. Benchmark 2 — Unseen *Gao Shi* (~1078 CE, 26 Lines / 744 Blocks, ZERO Leakage!)

In `mode="strict_blind"` with `exclude_doc_sigla={"Gao"}`, **all `162` roots and `169` phrases with `attested_outside_gaoshi == False` are strictly quarantined** (verified by unit test `tests/test_khitan_reader_v2.py`), leaving `628` outside-*Gao-Shi* roots and `603` phrases.

| Metric (1,000-Perm Line-Shuffle Null, Seed `20261214`) | `v1_core` (`exp15`) | **`v2 strict_blind` (ZERO Gao-only)** | `v2 full_scholarly` |
|---|---:|---:|---:|
| Semantic Block Coverage (`Tier A+B`) | 55.6% | **82.9% (`+27.3 pp`)** | 97.5% |
| Micro Gold Concept Recall (`200` instances) | 135 / 200 (`67.5%`) | **153 / 200 (`76.5%`, `+9.0 pp`)** | 164 / 200 (`82.0%`) |
| Diagonal IDF-Cosine vs Null | 0.562 | **0.5771** (null `0.1459`, $z = +18.06$, $p = 0.001$) | 0.629 |
| **Top-1 Line Retrieval** | 84.6% (`22/26`) | **92.3% (`24/26`)** ($z = +23.57$, $p = 0.001$) | 92.3% (`24/26`) |
| **Top-3 Line Retrieval** | 92.3% (`24/26`) | **100.0% (`26/26`!)** ($z = +15.06$, $p = 0.001$) | 100.0% (`26/26`) |
| **MRR** | 0.8860 | **0.9615** ($z = +21.78$, $p = 0.001$) | 0.9615 |
| Hard Line **`L05`** Retrieval Rank | `17.0 / 26` (`0` concepts) | **`2.0 / 26`** (`NUM_2`, `NUM_3`, `SON_CHILD`) | `2.0 / 26` |
| Hard Line **`L12`** Retrieval Rank | `7.0 / 26` (`3` concepts) | **`1.0 / 26`** (`NUM_2`, `NUM_4`, `SHARI`, `WIFE`, `XIANGGONG`) | `1.0 / 26` |

- **3–4 Block Liao/Jin Onomasticon Hits Recovered Blind on *Gao Shi*:** `大丞相` (*Great Prime Minister*, L06, Liao-LMC `0.939`), `興府軍` (L15, `0.915`), and `奉聖州` (*Fengsheng Prefecture*, L26, `0.975`)!
- Every single one of the 26 unseen lines now ranks inside the **Top-3 (`100.0%`)**, and **24 / 26 (`92.3%`)** retrieve at **Rank 1** with **ZERO** *Gao Shi*-only lexical knowledge!

---

## 4. Benchmark 3 — Fresh Unseen `blind_test_v3` (*Emperor Daozong* 1101 + *Empress Renyi* 1076)

Quarantining all `Dao`- and `Ren`-only entries (`7` roots and `15` phrases excluded):
- **Combined (`1,236` legible blocks, `3,103` tokens):**
  - Token Readability: **`98.71%`** (`Daozong`: `99.07%`, `Renyi`: `97.99%`)
  - Semantic Coverage (`Tier A+B`): **`33.09%` → `63.43%` (`+30.34 pp`)** (`Daozong`: `32.9% → 65.1%`; `Renyi`: `33.4% → 60.5%`)
  - Multi-Block Phrases Recovered: **`24` → `45`** (`Daozong`: `25`, `Renyi`: `20`), **`413` SOV clauses** segmented
  - Phonological Consistency: 4-class vowel harmony **`67.2%`** (*Daozong*) / **`63.9%`** (*Renyi*); `(C)V→VC` harmony overlap **`69.1%`** (*Daozong*) / **`75.0%`** (*Renyi*).
- **Notable Blind Recoveries:**
  - *Emperor Daozong* (1101 CE): `皇帝` (*Emperor*, L01), `哀册` (*imperial eulogy/memorial*, L01), `左院` (*left wing*, L02), `崇祿大夫` (*Grand Master of Splendid Happiness*, L02), `檢校` (*Acting*, L02), `寿昌` (*Shouchang era*, L04), `干支` (**white snake / *xinsi* = 1101 CE**, L04 — the exact year of Daozong's death!), and `道宗` (*Emperor Daozong*, L05).
  - *Empress Renyi* (1076 CE): `皇帝` (*Emperor*, L03/05/07), `清寧` (*Qingning era 1055–1064*, L07), and `皇太后` (*Empress Dowager*, L04/08/10 + L11 via 3-block Liao-LMC onomasticon match `0.933`).

---

## 5. Readable Interlinear + SOV Clause-Translated Editions Generated

All 5 editions include full interlinear tables plus bilingual EN & PL SOV clause translations with explicit `[stem?]` transparency:
1. [`readable_editions/langjun_1134_v2_translated.md`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/experiments/exp20_interlinear_reader_v2/readable_editions/langjun_1134_v2_translated.md) — All 6 lines with Classical Chinese parallel & EN/PL translations
2. [`readable_editions/gaoshi_1078_v2_strict_blind.md`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/experiments/exp20_interlinear_reader_v2/readable_editions/gaoshi_1078_v2_strict_blind.md) — All 26 lines strictly zero-leakage + Róna-Tas Sec. 6 Gold Reference diagnostics
3. [`readable_editions/daozong_1101_blind_v3_excerpt.md`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/experiments/exp20_interlinear_reader_v2/readable_editions/daozong_1101_blind_v3_excerpt.md) — Opening & imperial eulogy Lines 1–10 (`strict_blind`, `-Dao/-Ren`)
4. [`readable_editions/renyi_1076_blind_v3_excerpt.md`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/experiments/exp20_interlinear_reader_v2/readable_editions/renyi_1076_blind_v3_excerpt.md) — Opening & imperial eulogy Lines 1–11 (`strict_blind`, `-Dao/-Ren`)
5. [`readable_editions/xiaodilu_1114_poetry_v2.md`](file:///d:/Dev/BYBLOS/Pismo%20Ma%C5%82e%20Kitan%C3%B3w/experiments/exp20_interlinear_reader_v2/readable_editions/xiaodilu_1114_poetry_v2.md) — The 8-line Khitan elegiac poem (Base Lines 44–51), capturing poetic reduplications (`g.e.ung g.e.ung`, `xi.ri xi.ri`, `z.d.ha.[TENT] z.d.ha.[TENT]`) and phrases (`四海` *four lakes*, `捕喝` *monastery*, `初` *early winter*)

![EXP20 Khitan Small Script Interlinear Reader v2 Benchmark](exp20_reader_v2_benchmark.png)
