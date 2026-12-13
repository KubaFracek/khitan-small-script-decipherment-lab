# Experiment 05 (Stage E Part 2): Pre-Registered Unread Grapheme Proposals & Bilingual/Prior-Work Audit

## 1. Two-Condition Split of the 23 `explore_train` Undeciphered Targets (`freq >= 3`)
- **11 `LIKELY_LOGOGRAM` targets** (protected from bogus CV phonetic bijections!):
  - Includes **`U+18CA7` (`𘲧`)**, independently confirmed as **`SEVEN`** via BabelStone `calendar.js`!
  - Includes **`U+18C1B` (`𘰛`, f=16, 12 standalone + `X.g`)** and **`U+18C5D` (`𘱝`, f=7, 7/7 standalone)** — BOTH attested inside the **1134 CE Bilingual *Langjun Xingji* Stele**!
  - Includes **`U+18C52` (`𘱒`, f=8)** taking the unmistakable Para-Mongolic causative verbal paradigm `X-l-ha-ai` (4×) / `X-l-ha-ri-en` (1×), and **`U+18BB4` (`𘮴`, f=11)** taking strictly front/neutral suffixes (`X-ei` 7×, `X-s.ii` 3×, `X-ii` 1×).
- **12 `LIKELY_PHONOGRAM` targets** evaluated by the calibrated `exp04` Hybrid Solver:
  - Tier breakdown: `{'TIER_B_FEATURE_CONSTRAINED': 5, 'TIER_A_EXACT_CROSS_READING': 4, 'TIER_C_INSUFFICIENT_EVIDENCE': 3}`.
  - All proposals are **frozen prior to Stage F blind validation** on the 3 held-out epitaphs (`Empress Xuanyi 1101`, `Shilu 1100`, `White Pagoda B`).

## 2. Independent Audit of `Frostbyrne/khitan-graphemes` (2026) `PROPOSED_READINGS.json`
- **All 8/8 Frostbyrne proposals fail our hard falsification gates!**
- Most critically, Frostbyrne's #1 (`U+18BC2 = "ho"`) and #2 (`U+18BB4 = "s"`) proposals violate the **Two-Condition Theorem**: both are `LIKELY_LOGOGRAM` roots (`U+18BC2` alternates identically with numerals `SEVEN` and `TWO` in trivial 1-char suffix frames `X / X-en / X-de`!), while `U+18CD1 = "ra"` rests on a single frame and contradicts our empirically calibrated `back_ou` + `VC` posterior (`conf = 0.73`).
