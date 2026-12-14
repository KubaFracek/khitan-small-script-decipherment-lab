# Experiment 12: Strictly Blind External Cross-Validation of 26 Róna-Tas (2026) Proposals

## 1. Scientific Design & Zero-Leakage Protocol
- All models in `EXP01`–`EXP07` were trained **exclusively on Kane (2009)** and never saw Róna-Tas (2026).
- All 26 proposals from Róna-Tas (2026, vol. II, pp. 803–810; 100 corpus tokens) are evaluated using strictly Kane-2009-only neighbors (no Róna-Tas proposal is ever used to score another).
- Both `explore_train` (frozen 5-text split) and `full_8text` (all 8 texts, Kane-only context) are reported separately.
- Deterministic `SEED = 20261213`, `1000` permutations per null, Benjamini-Hochberg FDR correction across the aggregate test family.

## 2. Aggregate Statistical Tests (1,000-Permutation Nulls + BH-FDR)
| Test | N | Observed | Null Mean | Perm p | BH-FDR q |
|---|---:|---:|---:|---:|---:|
| EXP01 p_logo AUC (all 22 in explore_train) | 22 | 0.8843 | 0.5030 | 0.0020 | 0.0190 |
| EXP01 p_logo AUC (20 phonetic proposals) | 20 | 0.8889 | 0.4979 | 0.0010 | 0.0190 |
| EXP02 p_vinit AUC (bound VC/C vs C-initial) | 10 | 0.9524 | 0.4981 | 0.0170 | 0.1076 |
| Harmony 3-way (explore_train, f≥2) | 8 (28 tok) | 0.3571 | 0.3601 | 0.5594 | 0.9663 |
| Harmony refined-4way 2-way (explore_train, f≥2) | 8 (28 tok) | 0.3571 | 0.5665 | 0.9421 | 1.0000 |
| Harmony 3-way (explore_train, f≥3) | 6 (19 tok) | 0.4211 | 0.3133 | 0.2498 | 0.4745 |
| Harmony refined-4way 2-way (explore_train, f≥3) | 6 (19 tok) | 0.4211 | 0.4508 | 0.8412 | 1.0000 |
| Directional (C)V→VC overlap (explore_train) | 3 (4 trig) | 0.0000 | 0.1325 | 1.0000 | 1.0000 |
| Mongolic+Dagur SeqGain vs rand Kane (explore_train) | 18 | +0.1920 | -0.0302 | 0.0290 | 0.1215 |
| SeqGain Margin (Mong−Ctrl) vs rand Kane (explore_train) | 18 | +0.0625 | -0.0987 | 0.0919 | 0.1940 |
| Mongolic+Dagur SeqGain vs shuffled RT (explore_train) | 18 | +0.1920 | +0.0411 | 0.0809 | 0.1922 |
| Harmony 3-way (full_8text, f≥2) | 10 (49 tok) | 0.2653 | 0.3419 | 0.7602 | 1.0000 |
| Harmony refined-4way 2-way (full_8text, f≥2) | 10 (49 tok) | 0.4082 | 0.6418 | 0.9730 | 1.0000 |
| Harmony 3-way (full_8text, f≥3) | 8 (43 tok) | 0.2558 | 0.3502 | 0.7692 | 1.0000 |
| Harmony refined-4way 2-way (full_8text, f≥3) | 8 (43 tok) | 0.3256 | 0.6119 | 0.9890 | 1.0000 |
| Directional (C)V→VC overlap (full_8text) | 5 (9 trig) | 0.0000 | 0.1756 | 1.0000 | 1.0000 |
| Mongolic+Dagur SeqGain vs rand Kane (full_8text) | 21 | +0.2431 | +0.0351 | 0.0320 | 0.1215 |
| SeqGain Margin (Mong−Ctrl) vs rand Kane (full_8text) | 21 | +0.0945 | -0.0968 | 0.0400 | 0.1265 |
| Mongolic+Dagur SeqGain vs shuffled RT (full_8text) | 21 | +0.2431 | +0.0874 | 0.0559 | 0.1518 |

## 3. Corpus-Wide 4-Class Vowel Harmony & `(C)V → VC` MI Upgrade
- Corroborated phonetic RT2026 signs added in stage 3: `['U+18BC2:zhul', 'U+18CC1:od2', 'U+18B9F:xar', 'U+18BB7:li4', 'U+18CB9:l4', 'U+18C8F:un3', 'U+18C70:d2', 'U+18C8E:shi']`
| Split | Model | H2 Rate | H2 MI (bits) | H4/H3 MI (bits) | (C)V→VC Exact Vowel | (C)V→VC MI (bits) |
|---|---|---:|---:|---:|---:|---:|
| explore_train | `kane_original` | 0.7162 | 0.0307 | 0.1173 | 0.5507 | 0.4560 |
| explore_train | `exp07_ou_split_4class` | 0.7083 | 0.1033 | 0.1796 | 0.5507 | 0.4560 |
| explore_train | `exp07_plus_corroborated_rt2026` | 0.7077 | 0.1030 | 0.1804 | 0.5507 | 0.4560 |
| blind_test | `kane_original` | 0.6831 | 0.0144 | 0.1001 | 0.5232 | 0.4089 |
| blind_test | `exp07_ou_split_4class` | 0.6692 | 0.0610 | 0.1619 | 0.5232 | 0.4089 |
| blind_test | `exp07_plus_corroborated_rt2026` | 0.6695 | 0.0608 | 0.1596 | 0.5232 | 0.4089 |
| full_8text | `kane_original` | 0.7087 | 0.0264 | 0.1124 | 0.5448 | 0.4330 |
| full_8text | `exp07_ou_split_4class` | 0.6995 | 0.0926 | 0.1698 | 0.5448 | 0.4330 |
| full_8text | `exp07_plus_corroborated_rt2026` | 0.6991 | 0.0923 | 0.1699 | 0.5448 | 0.4330 |

## 4. Verdict Distribution Across All 26 Proposals: `{'CONFLICTING_EVIDENCE': 5, 'INDEPENDENTLY_CORROBORATED': 8, 'PARTIALLY_CONSISTENT': 1, 'UNDERPOWERED': 12}`
| Unicode | Proposal | Kind | f(all/exp) | EXP01 p_logo | EXP02 H3 / V-init | Full H3 / Ref4-2way | Dir (C)V→VC | Mong SG (Margin) | Verdict |
|---|---|---|---:|---:|---|---|---|---|---|
| U+18B50 | `ETERNAL` | sema | 12/5 | 0.24 | back_a/0.59 | no_vowel_or_semantic_gloss | - | - | **CONFLICTING_EVIDENCE** |
| U+18BC2 | `zhul` | publ | 10/9 | 0.68 | back_a/0.00 | 0.25/0.5 | - | +0.040 (+0.200) | **INDEPENDENTLY_CORROBORATED** |
| U+18C5D | `ul2` | publ | 9/7 | 0.95 | back_ou/0.00 | - | - | - | **PARTIALLY_CONSISTENT** |
| U+18CA7 | `dalu` | publ | 9/8 | 0.69 | front_e/0.08 | 0.0/0.0 | - | +1.297 (+0.503) | **CONFLICTING_EVIDENCE** |
| U+18CC1 | `od2` | publ | 8/7 | 0.71 | back_ou/0.00 | 0.5/0.6667 | - | +0.002 (-0.413) | **INDEPENDENTLY_CORROBORATED** |
| U+18B9F | `xar` | publ | 6/3 | 0.57 | back_a/0.00 | 0.5714/0.7143 | - | +0.682 (+0.189) | **INDEPENDENTLY_CORROBORATED** |
| U+18BB7 | `li4` | publ | 5/5 | 0.10 | back_a/0.53 | neutral_i_transparent | - | -0.658 (-0.196) | **INDEPENDENTLY_CORROBORATED** |
| U+18CB9 | `l4` | publ | 5/4 | 0.13 | back_ou/0.35 | no_vowel_or_semantic_gloss | - | +0.289 (+0.139) | **INDEPENDENTLY_CORROBORATED** |
| U+18C8F | `un3` | publ | 4/4 | 0.11 | back_ou/0.91 | 0.5/0.5 | - | -0.716 (-0.455) | **INDEPENDENTLY_CORROBORATED** |
| U+18BC4 | `na2` | publ | 3/3 | 0.16 | front_e/0.17 | 0.0/0.0 | 0/2 | +0.296 (+0.009) | **CONFLICTING_EVIDENCE** |
| U+18C0C | `de2` | publ | 3/2 | 0.32 | - | 0.0/0.0 | - | -0.693 (-0.177) | **CONFLICTING_EVIDENCE** |
| U+18C70 | `d2` | publ | 3/3 | 0.04 | back_ou/0.63 | no_vowel_or_semantic_gloss | - | +1.217 (+1.287) | **INDEPENDENTLY_CORROBORATED** |
| U+18C7D | `che` | publ | 3/1 | 0.47 | - | 0.1667/0.1667 | 0/2 | +0.048 (+0.286) | **CONFLICTING_EVIDENCE** |
| U+18C8E | `shi` | publ | 3/2 | 0.12 | - | neutral_i_transparent | - | +0.255 (+0.349) | **INDEPENDENTLY_CORROBORATED** |
| U+18B0F | `hoii` | publ | 2/2 | 0.02 | - | - | - | +0.898 (+0.805) | **UNDERPOWERED** |
| U+18B2F | `ri3` | publ | 2/0 | - | - | neutral_i_transparent | 0/2 | +0.140 (+0.003) | **UNDERPOWERED** |
| U+18B39 | `mod` | publ | 2/1 | 0.47 | - | 0.0/1.0 | - | +0.436 (-0.978) | **UNDERPOWERED** |
| U+18BFF | `nas` | publ | 2/2 | 0.67 | - | 1.0/1.0 | - | +1.102 (+0.884) | **UNDERPOWERED** |
| U+18C96 | `ri2` | publ | 2/1 | 0.14 | - | neutral_i_transparent | 0/2 | -0.740 (-0.595) | **UNDERPOWERED** |
| U+18B38 | `kus` | publ | 1/1 | 0.44 | - | 0.0/1.0 | - | +0.090 (-0.355) | **UNDERPOWERED** |
| U+18B73 | `do2` | publ | 1/0 | - | - | 1.0/1.0 | 0/1 | +0.470 (+0.939) | **UNDERPOWERED** |
| U+18BE0 | `jel` | publ | 1/1 | 0.06 | - | 0.0/0.0 | - | - | **UNDERPOWERED** |
| U+18C05 | `hiu` | publ | 1/0 | - | - | - | - | - | **UNDERPOWERED** |
| U+18C16 | `mu2` | publ | 1/1 | 0.44 | - | - | - | +1.335 (-0.088) | **UNDERPOWERED** |
| U+18C68 | `WINE` | sema | 1/1 | 0.50 | - | no_vowel_or_semantic_gloss | - | - | **UNDERPOWERED** |
| U+18CC6 | `hus` | publ | 1/0 | - | - | 0.0/1.0 | - | -0.685 (-0.353) | **UNDERPOWERED** |

## 5. Detailed Case Notes on Key Proposals & Conflicts
- **U+18B50 (`ETERNAL`, f=12) → `CONFLICTING_EVIDENCE`**
  - Semantic gloss 'ETERNAL' conflicts with frozen EXP01 p_logo=0.24 (and EXP06 blind p_logo=0.1564), non-initial rate=0.42, EXP02 p_vinit=0.59 (behaves as a medial/final phonogram rather than a pure logogram).
- **U+18BC2 (`zhul`, f=10) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: root/stem 'zhul' (CVC) matches EXP01 p_logo=0.68 / initial_rate=0.90.
  - S2_HARMONY_4WAY: Latin 'zhul' (o/u) matches EXP02 back_ou=False while H_fb=+0.54 indicates front-rounded /ö,ü/ subclass.
  - Anchored witnesses: `[zhul]de`→`zhulde` (1-ED Dagur: chulee (space)); `[zhul]en`→`zhulen` (1-ED Dagur: chween (few)); `nai[zhul]un`→`naizhulun` (no hit)
- **U+18C5D (`ul2`, f=9) → `PARTIALLY_CONSISTENT`**
  - S1_STRUCTURAL: root/stem 'ul2' (VC) matches EXP01 p_logo=0.9481 / initial_rate=1.00.
- **U+18CA7 (`dalu`, f=9) → `CONFLICTING_EVIDENCE`**
  - HARMONY_CONFLICT: proposed back_a has 0/3 3-way and 0/3 refined 2-way agreement (neighbors={'front_e': 3}).
  - S1_STRUCTURAL: root/stem 'dalu' (POLY) matches EXP01 p_logo=0.6857 / initial_rate=1.00.
  - S4_COGNATE_SEQGAIN: MongSG=+1.297 > max(Basq=+0.639, Finn=+0.794) (margin=+0.503, hits=4/4).
  - S4_CALENDAR_ANCHOR: BabelStone calendar confirms 'month_numeral:seven'.
  - Anchored witnesses: `[dalu]de`→`dalude` (EXACT WrMong: dalu (scapula)); `[dalu]n`→`dalun` (1-ED WrMong: dalu (scapula)); `[dalu]er`→`daluer` (EXACT WrMong: dalu (scapula))
- **U+18CC1 (`od2`, f=8) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: root/stem 'od2' (VC) matches EXP01 p_logo=0.7099 / initial_rate=1.00.
  - S2_HARMONY: proposed back_ou agrees with Kane neighbors (3-way=0.50 [3/6], ref4-2way=0.67 [4/6]).
  - Anchored witnesses: `[od]i`→`odi` (no hit); `[od]u`→`odu` (EXACT WrMong: odu (now)); `[od]haalhunai`→`odhaalhunai` (no hit)
- **U+18B9F (`xar`, f=6) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: root/stem 'xar' (CVC) matches EXP01 p_logo=0.5698 / initial_rate=1.00.
  - S2_HARMONY: proposed back_a agrees with Kane neighbors (3-way=0.57 [4/7], ref4-2way=0.71 [5/7]).
  - S4_COGNATE_SEQGAIN: MongSG=+0.682 > max(Basq=+0.493, Finn=+0.336) (margin=+0.189, hits=2/3).
  - Anchored witnesses: `[xar]de`→`xarde` (EXACT Dagur: har (black)); `[xar]al`→`xaral` (1-ED WrMong: aral (shaft or thill of a cart)); `[xar]arhaalun`→`xararhaalun` (no hit)
- **U+18BB7 (`li4`, f=5) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: phonogram 'li4' (CV) matches EXP01 p_logo=0.10.
  - S2_HARMONY_NEUTRAL_I: neutral vowel 'i' transparently co-occurs with both front (4) and back (7) neighbors.
  - Anchored witnesses: `tbu[li]haan`→`tbulihaan` (no hit); `xzai[li]gen`→`xzailigen` (no hit); `xzai[li]geii`→`xzailigeii` (no hit)
- **U+18CB9 (`l4`, f=5) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: phonogram 'l4' (C) matches EXP01 p_logo=0.13 AND non-initial coda distribution (p_init=0.40, EXP02 p_vinit=0.35).
  - S4_COGNATE_SEQGAIN: MongSG=+0.289 > max(Basq=+0.102, Finn=+0.150) (margin=+0.139, hits=1/3).
  - Anchored witnesses: `po[l]ii`→`polii` (1-ED WrMong: bol- (become; be (Vi))); `mu[l]`→`mul` (no hit); `[l]ai`→`lai` (no hit)
- **U+18C8F (`un3`, f=4) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: phonogram 'un3' (VC) matches EXP01 p_logo=0.11 AND EXP02 p_vinit=0.91 (strongly predicts V/VC!).
  - S2_HARMONY_4WAY: Latin 'un3' (o/u) matches EXP02 back_ou=True while H_fb=+1.62 indicates front-rounded /ö,ü/ subclass.
  - Anchored witnesses: `p[un]`→`pun` (no hit); `soor[un]er`→`sooruner` (1-ED WrMong: orun (place; location)); `[un]enriii`→`unenriii` (no hit)
- **U+18BC4 (`na2`, f=3) → `CONFLICTING_EVIDENCE`**
  - HARMONY_CONFLICT: proposed back_a has 0/2 3-way and 0/2 refined 2-way agreement (neighbors={'front_e': 2}).
  - DIR_OVERLAP_CONFLICT: 0/2 non-i directional (C)V->VC matches (proposed vowel 'a' vs triggers [('ei', 'e', 1), ('er', 'e', 1)]).
  - S1_STRUCTURAL: phonogram 'na2' (CV) matches EXP01 p_logo=0.16.
  - Anchored witnesses: `[na]ei`→`naei` (1-ED Mongolic/SH match); `[na]er`→`naer` (1-ED Dagur: ner (wear; put on (Vt))); `li[na]`→`lina` (1-ED MidMong(SH): lin (SH freq=2))
- **U+18C0C (`de2`, f=3) → `CONFLICTING_EVIDENCE`**
  - HARMONY_CONFLICT: proposed front_e has 0/11 3-way and 0/11 refined 2-way agreement (neighbors={'back_ou': 9, 'back_a': 2}).
  - S1_STRUCTURAL: phonogram 'de2' (CV) matches EXP01 p_logo=0.32.
  - Anchored witnesses: `[de]daooho`→`dedaooho` (no hit); `[de]daoozo`→`dedaoozo` (no hit)
- **U+18C70 (`d2`, f=3) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: phonogram 'd2' (C) matches EXP01 p_logo=0.04 AND non-initial coda distribution (p_init=0.00, EXP02 p_vinit=0.63).
  - S4_COGNATE_SEQGAIN: MongSG=+1.217 > max(Basq=-0.382, Finn=-0.071) (margin=+1.287, hits=2/2).
  - Anchored witnesses: `mo[d]`→`mod` (EXACT Dagur: mood (tree)); `mo[d]en`→`moden` (EXACT Dagur: mood (tree))
- **U+18C7D (`che`, f=3) → `CONFLICTING_EVIDENCE`**
  - DIR_OVERLAP_CONFLICT: 0/2 non-i directional (C)V->VC matches (proposed vowel 'e' vs triggers [('a', 'a', 2)]).
  - Anchored witnesses: `[che]aar`→`cheaar` (1-ED Mongolic/SH match); `[che]harier`→`cheharier` (no hit)
- **U+18C8E (`shi`, f=3) → `INDEPENDENTLY_CORROBORATED`**
  - S1_STRUCTURAL: phonogram 'shi' (CV) matches EXP01 p_logo=0.12.
  - S2_HARMONY_NEUTRAL_I: neutral vowel 'i' transparently co-occurs with both front (1) and back (2) neighbors.
  - S4_COGNATE_SEQGAIN: MongSG=+0.255 > max(Basq=-0.095, Finn=-0.168) (margin=+0.349, hits=1/2).
  - Anchored witnesses: `eiju[shi]`→`eijushi` (no hit); `s[shi]du`→`sshidu` (EXACT WrMong: sidü(n) (tooth; teeth))
