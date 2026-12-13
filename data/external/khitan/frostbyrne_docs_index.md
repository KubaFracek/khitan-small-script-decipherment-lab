---
title: "Khitan small script: grapheme distribution predicts sound class (validated), with pre-registered predictions for undeciphered graphemes"
---

# Khitan small script: grapheme distribution predicts sound class

*An internal, falsifiable test on the machine-readable Khitan small script corpus, with pre-registered predictions for the graphemes Kane (2009) left unread.*

Code and data: <https://github.com/Frostbyrne/khitan-graphemes>

## What was done

- **Corpus.**
  - We used every Khitan small script text currently available in Unicode: 8 texts on Wikisource (CC BY-SA 4.0), transcribed after Kane 2009.
  - That gives 3,883 undamaged words (blocks), 9,846 grapheme tokens and 333 grapheme types.
  - We joined these to Kane's (2009) readings as listed by BabelStone. Kane's list covers 99.8% of tokens and leaves 53 corpus graphemes (188 tokens) unread.
  - The machine-readable corpus is released as `data/kss_corpus.json` (CC BY-SA 4.0).
- **Question.** Does a grapheme's *distribution* predict properties of its *sound value*? Distribution here means where it sits in the block (initial, medial, final, alone) and which graphemes precede and follow it (PPMI-weighted).
- **Properties tested:**
  - the value begins with a vowel
  - the value ends with a vowel
  - the value is a pure vowel
  - the value is back-vowel (a/o/u) rather than front (e)
- **Test.**
  - Leave-one-out k-nearest-neighbours (k=5, cosine) over the 198 graphemes that have a Kane phonetic value and occur at least 3 times.
  - Statistic: balanced accuracy.
  - Null: the same procedure with the labels permuted across graphemes (1,000 permutations).

## Results

| Property (Kane value) | n | Balanced accuracy | Null mean / 95th pct | p (perm.) | Min. freq 5 |
|---|---|---|---|---|---|
| Vowel-initial | 198 | **0.70** | 0.50 / 0.56 | ≤0.001 | 0.70, p≤0.001 |
| Vowel-final | 198 | **0.62** | 0.50 / 0.57 | ≤0.001 | 0.62, p=0.003 |
| Pure vowel | 198 | **0.60** | 0.50 / 0.53 | 0.002 | 0.58, p=0.006 |
| Back vs front (harmony) | 148 | **0.74** | 0.50 / 0.54 | ≤0.001 | 0.71, p≤0.001 |

The distributional profile of a Khitan grapheme carries real, transferable information about the *kind* of sound it writes: vowel or consonant onset, open or closed, harmony class. This is the expected signature of a phonographic component in a script with vowel harmony. It also gives a model-independent check that can be applied to any proposed reading.

**Caveat on circularity.** Some of Kane's values were themselves inferred partly from context and vowel harmony, so this test cannot fully separate "the script behaves phonologically" from "Kane's readings are internally consistent". Both are informative, but neither is proof of any single value.

## Pre-registered predictions for unread graphemes

For the 21 graphemes that Kane left unread and that occur at least 3 times, we publish the model's class predictions (vote shares out of 5) **before** any comparison with later readings: `PREREGISTERED_PREDICTIONS.json`.

SHA-256 of the file: `07641e0ca2b88e8671b63748386d8c424c6a6b0d786a2503c9d24f0711a7849f`. It is also attached to release v1.0.

Any future reading of these graphemes can be scored against them. Given the accuracies above, a reading that contradicts a high-vote prediction on several properties deserves scrutiny.

## What we could not do (honest negatives)

- **No temporal held-out test is possible with public data.**
  - The newest values we could map to Unicode (Peng 2023, *Acta Orientalia Hung.* 76: 647–663, using CWJ numbering = Kane numbering for undecimalled glyphs) mostly *revise* graphemes Kane had already read: 066, 160, 282 and 320.
  - The one grapheme Kane left blank (198) occurs once in the corpus.
  - The 2017 CWJ table of 300 values is print-only.
- **Kane vs Peng disputes** (anecdotal, n=4). The class-level out-of-sample predictions:
  - 066 *tủ*/*e*: favour Kane's *tủ*, which matches on 3 of 4 properties against 0 of 4 for *e*.
  - 320 *yỏ*/*bul*: weakly favour Kane.
  - 282 *fẻi*/*ku*: weakly favour Peng's *ku*, on the back vowel.
  - 160 *giỏ*/*pa*: cannot tell them apart.
  - These are not evidence of correctness at this sample size.
- **No lexical (Mongolic cognate) decipherment was attempted.** We found no openly licensed, machine-readable Mongolic comparative lexicon, and Khitan is para-Mongolic, so cognate signal would be weak. This remains the natural next step for anyone with such a lexicon.


## v2: a reading-proposal engine, with calibrated accuracy

**Goal.** Propose sound values for unread graphemes and report how often such proposals are right, measured by leave-one-out on the 198–240 graphemes Kane did read.

### Attempt 1: rank Kane's whole value inventory. Failed.

For a held-out grapheme, the engine scored all 213 values in Kane's inventory by three signals:
- phonotactic fit under a character 4-gram model trained only on words that do not contain the grapheme
- spelling-variant matches
- the distributional class prior

Weights were tuned by 2-fold cross-validation over graphemes. Results:
- top-10 accuracy 6.1%, against a permutation null of 5.4% (p = 0.38); median rank 109 of 213
- the language-model component alone is *worse* than chance, because its likelihood ratio is biased toward longer values

It also has a design flaw. Most of Kane's values belong to exactly one grapheme, so the true value of a genuinely unread grapheme is probably *outside* Kane's inventory. **We do not use this engine for proposals.**

### Attempt 2: a calibrated alternation rule. Weak but real.

**Rule.** If unread grapheme X occurs in words that are identical, grapheme for grapheme, to attested words except that X is replaced by a single read grapheme Y, propose value(X) = value(Y). Use the most frequent such Y, and only when it is unique.

**Filter.** Keep the proposal only if value(Y) agrees with X's own distributionally predicted sound classes (see v1). This screens out paradigm alternations, such as different suffixes in the same slot.

**Calibration** (leave-one-out on read graphemes; 1,000-permutation nulls; all p ≤ 0.002):

| Rule variant | Proposals made | Exact value | Same onset | Same vowel nucleus |
|---|---|---|---|---|
| Unfiltered (≥1 pair) | 96 | 10% (null 0.5%) | 41% (null 23%) | 43% (null 12%) |
| Class-filtered (≥1 pair) | 32 | 12% (null 0.5%) | 41% (null 16%) | **66%** (null 12%) |
| Class-filtered (≥3 pairs) | 27 | 11% | 44% | **67%** |

The rule recovers exact values at about 20× chance, but only about 1 time in 10. Its useful output is the **vowel nucleus**: about two-thirds correct after filtering, against 12% by chance. The onset consonant is right about 40% of the time, against 16%. The unfiltered errors show why exact values fail: most single-slot alternations are grammatical paradigms (*ai*/*ar*, *al*/*ai*, *en*/*de*), not graphemes that share a value.

**Circularity caveat.** Kane himself used alternations and context. This calibration measures how well the rule reproduces expert readings, which is the right standard for a proposal tool, but it is not independent confirmation of those readings.

### Proposals for unread graphemes (testable predictions)

The file is `PROPOSED_READINGS.json`, SHA-256 `7fa746eccc11c8779f2218513e06c41919a2c8224206e9e3218142a52737948a`, and is attached to release v2.0. Each proposal carries the calibrated accuracy of the rule variant that produced it.

| Grapheme | Freq | Proposed value | Via alternant | Class-consistent | Calibrated nucleus / onset / exact |
|---|---|---|---|---|---|
| U+18BC2 𘯂 | 10 | **ho** (nucleus *o*, onset *h*) | U+18B5E 𘭞 ×3 | yes | 67% / 44% / 11% |
| U+18BB4 𘮴 | 12 | **s** (nucleus *—*, onset *s*) | U+18C37 𘰷 ×2 | yes | 64% / 39% / 10% |
| U+18BFF 𘯿 | 2 | **c** (nucleus *—*, onset *c*) | U+18CBD 𘲽 ×1 | yes | 66% / 41% / 12% |
| U+18C14 𘰔 | 1 | **hor** (nucleus *o*, onset *h*) | U+18B3E 𘬾 ×1 | yes | 66% / 41% / 12% |
| U+18B9F 𘮟 | 6 | **a** (nucleus *a*, onset *—*) | U+18BFA 𘯺 ×2 | no | 42% / 39% / 10% |
| U+18CD1 𘳑 | 10 | **ra** (nucleus *a*, onset *r*) | U+18B6A 𘭪 ×1 | no | 43% / 41% / 10% |
| U+18B5F 𘭟 | 2 | **hu** (nucleus *u*, onset *h*) | U+18CB2 𘲲 ×1 | no | 43% / 41% / 10% |
| U+18B3D 𘬽 | 1 | **ei** (nucleus *ei*, onset *—*) | U+18B1C 𘬜 ×1 | no | 43% / 41% / 10% |

**How to read the table.** Under the calibration, a class-consistent proposal gets the vowel right about 2 times in 3 and the full value about 1 time in 9. The strongest single case is U+18BC2 𘯂 → *ho*: it alternates with 𘭞 *ho* in three word pairs, including 𘯂𘱸 ~ 𘭞𘱸, and agrees with its predicted class. These are hypotheses for specialists to check against rubbings and context, not readings.

## Reproduce

```
./fetch_data.sh && python3 src/parse_kane.py && python3 src/build_corpus.py
python3 src/distributional_test.py 3   # validation + predictions (minimum frequency 3)
python3 src/distributional_test.py 5   # robustness
python3 src/reading_engine.py 3 && python3 src/evaluate_engine.py 3   # v2 attempt 1 (negative)
python3 src/alternation_rule.py && python3 src/rule_refine.py && python3 src/final_proposals.py   # v2 calibrated rule + proposals
```

## Sources

- Kane, D. 2009, *The Kitan Language and Script*, Brill. Readings as listed at <https://www.babelstone.co.uk/Khitan/Kane2009List.html>.
- Wikisource Khitan portal (CC BY-SA 4.0): <https://wikisource.org/wiki/Wikisource:Main_Page/Khitan>
- West, A., source mappings for Khitan small script in Unicode: <https://www.babelstone.co.uk/Khitan/KSS_Mappings.pdf>
- Peng, D. 2023, *Acta Orientalia Hung.* 76(4): 647–663: <https://real.mtak.hu/191998/1/062-article-p647.pdf>
- Apatóczky & Kempf 2017, *Acta Orientalia Hung.* 70(2): <https://real.mtak.hu/56019/1/062.2017.70.2.1.pdf>

*Prepared with AI assistance (Claude). Corrections welcome via issues.*
