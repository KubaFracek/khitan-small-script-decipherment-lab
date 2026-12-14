# Experiment 16: Corpus Scaling v4 (18 Inscriptions) & Frozen `blind_test_v3`

**Mode:** `cached_json_verification` · **Seed:** `20261213`
- **Corpus v4 Total:** **18 inscriptions**, **13,168 legible blocks** (`+217.45%` vs WS-8 `4,148`; `+85.26%` vs v3 `7,108`), **33,114 legible graphemes**, **402 unique types**.
- **Upgraded Wu & Janhunen (2010) (`98.98%` held-out row precision on pp. 331–372):** *Xiao Dilu* (`DiX`) **974/1,109 (87.8%)** blocks (Base lines 44–51 tagged `poetry`); *Yelü Xiangwen* (`Xiang`) **1,417/1,611 (88.0%)** blocks.
- **7 Newly Digitized Chinggeltei (1985) Epitaphs (`93.6%`–`95.5%` grapheme precision vs Wikisource-8 *Xuanyi* & *Langjun*):** *Daozong* (793B), *Empress Renyi* (443B), *Xingzong* (583B), *Xiao Linggong* (413B), *Prince of Xu* (1,459B), *Xiao Zhonggong* (1,688B), *Gu Yelü* (506B) = **+5,885 blocks / +14,975 graphemes**.
- **Fresh Frozen `blind_test_v3`:** `Epitaph_for_Emperor_Daozong` (1101 CE) + `Epitaph_for_Empress_Renyi` (1076 CE) = **1,236 legible blocks / 3,255 graphemes** (both have parallel Chinese imperial eulogies; strictly isolated from `explore_v3_full` = 11,188 blocks and `blind_test_v2` = *Gao Shi* 744 blocks).

## Decodability Wall Shift (`ws8 → v3 → v4`)
- **Original 67 Kane unread:** `f ≥ 5`: **19 → 25 → 45**; `f ≥ 10`: **5 → 13 → 27**.
- **31 Still-Unresolved WS-8 signs:** `f ≥ 5`: **9 → 11 → 19**; `f ≥ 10`: **2 → 5 → 10** (`110 → 283` tokens!).

## 5 `EXP12/14` Conflict Signs Growth
| Codepoint | RT2026 | WS-8 | v3 | v4 Explore | Blind v2 (Gao) | Blind v3 (Dao+Renyi) | v4 Total |
|---|---|---:|---:|---:|---:|---:|---:|
| `U+18BC4` | `na2` | 3 | 7 | 9 | 1 | 1 | **11** |
| `U+18CA7` | `dalu` | 9 | 17 | 24 | 2 | 4 | **30** |
| `U+18B50` | `ETERNAL` | 12 | 24 | 33 | 1 | 6 | **40** |
| `U+18C0C` | `de2` | 3 | 4 | 9 | 0 | 0 | **9** |
| `U+18C7D` | `che` | 3 | 3 | 8 | 0 | 4 | **12** |

![Experiment 16 Corpus Scaling & Frontier Shift](exp16_corpus_scaling_frontier.png)
