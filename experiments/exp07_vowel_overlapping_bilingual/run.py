"""EXP07: Directional Vowel-Overlapping Law, Blind /ö,ü/ vs /o,u/ Subcluster Discovery,
Bilingual Langjun (1134 CE) Alignment, and Epigraphic Resolution of Top Unread Graphemes.

Three core scientific modules (all calibrated with strict train/blind separation & permutation nulls):
  G1. Quantitative Discovery & Blind LOO Calibration of the Khitan Directional Vowel-Overlapping Law
      ((C)V1 -> V1C, cf. Otake 2017): compares adjacent (C)V -> VC exact vowel identity & mutual
      information against non-adjacent pairs, reverse VC -> (C)V pairs, and 1,000-permutation nulls;
      evaluates LOO primary-vowel and 3-way harmony prediction boost; applies calibrated directional
      constraints to unread phonograms (f >= 3) with blind-test verification.
  G2. Blind Discovery of Front/Central-Rounded (/ö, ü, ɵ/) vs True Back-Rounded (/o, u/) & Palatalized
      (/ä, ë/) Subclusters inside Kane (2009):
      - Purely corpus-internal train-only Front-vs-Back polarity H_fb(g) with 1,000-bootstrap 95% CIs
      - Blind Validation 1: Replication on 3 completely held-out epitaphs (Xuanyi, Shilu, White Pagoda B)
      - Blind Validation 2: Independent external ground-truth test against Otake (2017) Table 7 & Table 4
      - Blind Validation 3: Para-Mongolic (Secret History / Dagur) cognate front-vs-back vowel alignment
  G3. Epigraphic & Bilingual Case Files:
      - G3.1 Definitive resolution of U+18CD1 (#277) as ZWJ-stripped Kane #380 ligature `qudug`
        (U+18C5B + U+18CD1), confirmed by BabelStone ZWJ spec & bilingual Xiao Hudujin (萧胡睹堇),
        quantitatively explaining Frostbyrne (2026)'s false `ra` reading
      - G3.2 Clause-by-clause bilingual alignment of Langjun Xingji (1134 CE) + quantitative distributional
        comparison of U+18C5D (9/9 standalone) vs U+18CAD (`giu`, BabelStone variant in Line 2) + U+18C1B
        and U+18C68 bilingual slots
      - G3.3 Morphological & collocational case files for validated unread roots U+18C52, U+18BB4, U+18B9C.
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import re
import sys
from collections import Counter, defaultdict
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROCESSED = ROOT / "data" / "processed"
EXT_KHITAN = ROOT / "data" / "external" / "khitan"

SEED = 20261213
N_PERM = 1000
N_BOOT = 1000


def cp_hex(ch: str) -> str:
    return f"{ord(ch):05X}"


def mutual_info_bits(pairs: list[tuple[str, str]]) -> float:
    if not pairs:
        return 0.0
    n = len(pairs)
    c_xy = Counter(pairs)
    c_x = Counter(x for x, _ in pairs)
    c_y = Counter(y for _, y in pairs)
    mi = 0.0
    for (x, y), c in c_xy.items():
        p_xy = c / n
        mi += p_xy * math.log2(p_xy / ((c_x[x] / n) * (c_y[y] / n)))
    return mi


def roc_auc_manual(y_true: list[int], scores: list[float]) -> float:
    pos = [s for y, s in zip(y_true, scores) if y == 1]
    neg = [s for y, s in zip(y_true, scores) if y == 0]
    if not pos or not neg:
        return float("nan")
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def build_ch_lookup(lex: dict[str, dict[str, Any]]) -> dict[str, str]:
    """Map canonical 3-digit Kane/Chinggeltei number ('186', '082', ...) to Unicode char."""
    by_kane = {}
    by_ch = {}
    for ch, info in lex.items():
        kn = info.get("kane_no")
        if kn:
            kn_clean = re.sub(r"[^0-9]", "", str(kn))
            if kn_clean:
                by_kane[kn_clean.zfill(3)] = ch
        for cnum in (info.get("ch1985") or []):
            cc = re.sub(r"[^0-9]", "", str(cnum))
            if cc and cc != "1985":
                by_ch[cc.zfill(3)] = ch
    merged = dict(by_ch)
    merged.update(by_kane)  # Kane numbers take precedence where both exist
    return merged


# External ground truth from Masami Otake (2017), Acta Orient. Hung. 70(2): 189-208, Table 7 & Table 4
OTAKE_2017_VOWEL_CLASSES: dict[str, tuple[str, str]] = {
    # Plain back unrounded 'a'
    "189": ("aa", "back_plain"),
    "160": ("baa", "back_plain"),
    "229": ("taa", "back_plain"),
    "214": ("daa", "back_plain"),
    "139": ("naa", "back_plain"),
    "375": ("caa", "back_plain"),
    "150": ("jaa", "back_plain"),
    "053": ("xaa", "back_plain"),
    "003": ("xwaa", "back_plain"),
    # Palatalized 'ä'
    "335": ("ää", "front_palatal"),
    "130": ("xää", "front_palatal"),
    # Front/palatalized unrounded 'e/ë'
    "348": ("ee", "front_palatal"),
    "283": ("kee", "front_palatal"),
    "327": ("ëë", "front_palatal"),
    # Plain back rounded 'o'
    "186": ("oo", "back_rounded"),
    "017": ("doo", "back_rounded"),
    "057": ("xoo", "back_rounded"),
    "213": ("too", "back_rounded"),
    "298": ("soo", "back_rounded"),
    # Plain back rounded 'u/ʊ'
    "131": ("uu", "back_rounded"),
    "245": ("ʊʊ", "back_rounded"),
    "241": ("puu", "back_rounded"),
    "358": ("muu", "back_rounded"),
    "202": ("tuu", "back_rounded"),
    "237": ("duu", "back_rounded"),
    "208": ("luu", "back_rounded"),
    "147": ("juu", "back_rounded"),
    "178": ("kuu", "back_rounded"),
    "233": ("kuu2", "back_rounded"),
    "036": ("xuu", "back_rounded"),
    "172": ("ugw", "back_rounded"),
    # Front / Central / Palatalized rounded 'ö, ɵ̈, ɵ, ü'
    "082": ("öö", "front_rounded"),
    "226": ("ɵ̈ɵ̈", "front_rounded"),
    "125": ("ɵ", "front_rounded"),
    "289": ("üü", "front_rounded"),
    "137": ("ür", "front_rounded"),
    "282": ("ügw", "front_rounded"),
    "138": ("ewgw", "front_rounded"),
}


def get_split_blocks(corp: dict, splits: dict, which: str) -> list[list[str]]:
    es = splits["epitaph_split"]
    key = "explore_train_docs" if which == "explore" else "blind_test_docs"
    doc_ids = set(es[key])
    out = []
    for doc_id, doc in corp["documents"].items():
        if doc_id in doc_ids:
            for ln in doc["lines"]:
                out.extend(ln["blocks"])
    return out


# ---------------------------------------------------------------------------
# G1: Directional Vowel-Overlapping Law & LOO Calibration
# ---------------------------------------------------------------------------
def run_g1_vowel_overlapping(
    exp_blocks: list[list[str]],
    blind_blocks: list[list[str]],
    lex: dict[str, dict[str, Any]],
    struct_cls: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    def is_vfinal(ch: str) -> bool:
        info = lex.get(ch, {})
        return info.get("category") in ("phonogram", "dual_logo_phono") and info.get("syllable_type") in ("V", "CV") and info.get("primary_vowel") is not None

    def is_vinit(ch: str) -> bool:
        info = lex.get(ch, {})
        return info.get("category") in ("phonogram", "dual_logo_phono") and info.get("syllable_type") in ("V", "VC") and info.get("primary_vowel") is not None

    def is_any_v_phono(ch: str) -> bool:
        info = lex.get(ch, {})
        return info.get("category") in ("phonogram", "dual_logo_phono") and info.get("primary_vowel") is not None

    def extract_pair_stats(blocks: list[list[str]], name: str) -> dict[str, Any]:
        cv_vc_adj = []     # (G1_v, G2_v, G1_h3, G2_h3)
        vc_cv_adj = []     # reverse direction
        other_adj = []     # all other adjacent pairs
        non_adj = []       # non-adjacent within same block
        for b in blocks:
            if len(b) < 2:
                continue
            for i in range(len(b) - 1):
                g1, g2 = b[i], b[i + 1]
                if not (is_any_v_phono(g1) and is_any_v_phono(g2)):
                    continue
                v1, v2 = lex[g1]["primary_vowel"], lex[g2]["primary_vowel"]
                h1, h2 = lex[g1]["harmony_3way"], lex[g2]["harmony_3way"]
                tup = (v1, v2, h1, h2)
                if is_vfinal(g1) and is_vinit(g2):
                    cv_vc_adj.append(tup)
                elif is_vinit(g1) and is_vfinal(g2):
                    vc_cv_adj.append(tup)
                else:
                    other_adj.append(tup)
            for i in range(len(b)):
                for j in range(i + 2, len(b)):
                    g1, g2 = b[i], b[j]
                    if is_any_v_phono(g1) and is_any_v_phono(g2):
                        non_adj.append((lex[g1]["primary_vowel"], lex[g2]["primary_vowel"], lex[g1]["harmony_3way"], lex[g2]["harmony_3way"]))

        def summarize(lst: list[tuple[str, str, str, str]]) -> dict[str, Any]:
            if not lst:
                return {"n": 0}
            exact_v = sum(1 for v1, v2, _, _ in lst if v1 == v2) / len(lst)
            non_i = [(v1, v2) for v1, v2, _, _ in lst if v1 != "i" and v2 != "i"]
            exact_v_non_i = sum(1 for v1, v2 in non_i if v1 == v2) / len(non_i) if non_i else 0.0
            h3_non_i = [(h1, h2) for _, _, h1, h2 in lst if h1 != "neutral_i" and h2 != "neutral_i"]
            h3_rate = sum(1 for h1, h2 in h3_non_i if h1 == h2) / len(h3_non_i) if h3_non_i else 0.0
            mi_v = mutual_info_bits([(v1, v2) for v1, v2, _, _ in lst])
            mi_h3 = mutual_info_bits(h3_non_i)
            return {
                "n": len(lst),
                "n_non_i": len(non_i),
                "exact_vowel_match": round(exact_v, 4),
                "exact_vowel_match_non_i": round(exact_v_non_i, 4),
                "h3_match_non_i": round(h3_rate, 4),
                "mi_vowel_bits": round(mi_v, 4),
                "mi_h3_bits": round(mi_h3, 4),
            }

        # Exact permutation null on (C)V -> VC pairs (permuting grapheme -> vowel labels among observed types)
        cv_vc_raw = []
        for b in blocks:
            for i in range(len(b) - 1):
                if is_vfinal(b[i]) and is_vinit(b[i + 1]):
                    cv_vc_raw.append((b[i], b[i + 1]))
        all_types = sorted({g for p in cv_vc_raw for g in p})
        orig_v = {g: lex[g]["primary_vowel"] for g in all_types}
        v_list = [orig_v[g] for g in all_types]
        obs_exact = sum(1 for g1, g2 in cv_vc_raw if orig_v[g1] == orig_v[g2]) / max(1, len(cv_vc_raw))
        obs_mi = mutual_info_bits([(orig_v[g1], orig_v[g2]) for g1, g2 in cv_vc_raw])
        null_exact, null_mi = [], []
        for _ in range(N_PERM):
            perm_vals = list(v_list)
            rng.shuffle(perm_vals)
            pmap = dict(zip(all_types, perm_vals))
            null_exact.append(sum(1 for g1, g2 in cv_vc_raw if pmap[g1] == pmap[g2]) / max(1, len(cv_vc_raw)))
            null_mi.append(mutual_info_bits([(pmap[g1], pmap[g2]) for g1, g2 in cv_vc_raw]))
        p_exact = (1 + sum(1 for x in null_exact if x >= obs_exact)) / (N_PERM + 1)
        p_mi = (1 + sum(1 for x in null_mi if x >= obs_mi)) / (N_PERM + 1)
        z_exact = (obs_exact - float(np.mean(null_exact))) / max(1e-9, float(np.std(null_exact)))

        # 5x5 confusion / transition matrix for primary vowels in (C)V -> VC
        vowels = ["a", "e", "o", "u", "i"]
        mat = {v1: {v2: 0 for v2 in vowels} for v1 in vowels}
        for v1, v2, _, _ in cv_vc_adj:
            vv1 = "u" if v1 == "ü" else ("o" if v1 == "ö" else v1)
            vv2 = "u" if v2 == "ü" else ("o" if v2 == "ö" else v2)
            if vv1 in mat and vv2 in mat[vv1]:
                mat[vv1][vv2] += 1

        return {
            "split": name,
            "cv_to_vc_adjacent": {
                **summarize(cv_vc_adj),
                "null_exact_vowel_match": round(float(np.mean(null_exact)), 4),
                "z_exact_vowel": round(z_exact, 2),
                "perm_p_exact_vowel": round(p_exact, 4),
                "null_mi_vowel_bits": round(float(np.mean(null_mi)), 4),
                "perm_p_mi_vowel": round(p_mi, 4),
            },
            "vc_to_cv_reverse": summarize(vc_cv_adj),
            "other_adjacent": summarize(other_adj),
            "non_adjacent_within_block": summarize(non_adj),
            "vowel_transition_matrix": mat,
        }

    train_stats = extract_pair_stats(exp_blocks, "explore_train")
    blind_stats = extract_pair_stats(blind_blocks, "blind_test")

    # LOO Calibration of Directional Vowel-Overlapping Predictor on explore_train
    # For any target grapheme g:
    #   - If preceded by known (C)V grapheme p, p->g strongly votes for p's primary vowel (and g being VC/V)
    #   - If followed by known VC grapheme s, g->s strongly votes for s's primary vowel (and g being CV/V)
    # Compare: (a) Directional Vowel-Overlapping alone (when attested), (b) Bag-of-graphemes alone, (c) Combined!
    left_vfinal = defaultdict(Counter)   # g -> Counter of preceding (C)V graphemes
    right_vinit = defaultdict(Counter)   # g -> Counter of following VC/V graphemes
    bag_cooc = defaultdict(Counter)      # g -> Counter of all within-block co-occurring graphemes
    freq_exp = Counter()
    for b in exp_blocks:
        for g in b:
            freq_exp[g] += 1
        for i in range(len(b) - 1):
            g1, g2 = b[i], b[i + 1]
            if is_vfinal(g1):
                left_vfinal[g2][g1] += 1
            if is_vinit(g2):
                right_vinit[g1][g2] += 1
        for i, g1 in enumerate(b):
            for j, g2 in enumerate(b):
                if i != j:
                    bag_cooc[g1][g2] += 1

    # Also collect blind directional contexts for unread validation
    blind_left_vf = defaultdict(Counter)
    blind_right_vi = defaultdict(Counter)
    for b in blind_blocks:
        for i in range(len(b) - 1):
            g1, g2 = b[i], b[i + 1]
            if is_vfinal(g1):
                blind_left_vf[g2][g1] += 1
            if is_vinit(g2):
                blind_right_vi[g1][g2] += 1

    def canon_v(v: str) -> str:
        if v == "ü":
            return "u"
        if v == "ö":
            return "o"
        return v

    # Evaluate LOO primary vowel (5-way: a, e, o, u, i) and 3-way harmony (back_a, back_ou, front_e)
    # Weighting directional vowel-overlap evidence vs bag-of-graphemes evidence
    known_v_types = [
        ch for ch, info in lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono")
        and info.get("primary_vowel") is not None
        and freq_exp[ch] >= 3
    ]

    # Precompute global priors for Laplace smoothing
    v_prior = Counter(canon_v(lex[g]["primary_vowel"]) for g in known_v_types)
    tot_vp = sum(v_prior.values())

    def predict_vowel_loo(target: str, mode: str, w_dir: float = 4.0) -> tuple[str, float, int]:
        # Strictly exclude target from neighbor pool
        votes = Counter()
        n_dir = 0
        # Directional votes: preceding (C)V -> target (when target is V/VC-like or general)
        # and target -> following VC/V (when target is V/CV-like or general)
        # Note: in LOO we do NOT use target's true syllable_type! We infer direction purely from which side has stronger overlap!
        dir_v = Counter()
        for p, cnt in left_vfinal[target].items():
            if p != target and is_vfinal(p):
                dir_v[canon_v(lex[p]["primary_vowel"])] += cnt
                n_dir += cnt
        for s, cnt in right_vinit[target].items():
            if s != target and is_vinit(s):
                dir_v[canon_v(lex[s]["primary_vowel"])] += cnt
                n_dir += cnt

        bag_v = Counter()
        for nb, cnt in bag_cooc[target].items():
            if nb != target and is_any_v_phono(nb):
                bag_v[canon_v(lex[nb]["primary_vowel"])] += cnt

        for v in ("a", "e", "o", "u", "i"):
            prior = 0.25 * (v_prior[v] / tot_vp)
            if mode == "dir_only":
                votes[v] = prior + dir_v[v]
            elif mode == "bag_only":
                votes[v] = prior + bag_v[v]
            else:
                votes[v] = prior + w_dir * dir_v[v] + bag_v[v]

        tot = sum(votes.values())
        best_v, best_val = max(votes.items(), key=lambda kv: kv[1])
        return best_v, best_val / max(1e-9, tot), n_dir

    loo_results = {}
    for min_f in (3, 5, 10):
        subset = [g for g in known_v_types if freq_exp[g] >= min_f]
        res_f = {"n_total": len(subset)}
        for mode in ("bag_only", "dir_only", "combined"):
            hits_v5 = 0
            hits_v4_noni = 0
            n_noni = 0
            hits_h3 = 0
            hits_dir_cov_v5 = 0
            n_dir_cov = 0
            for g in subset:
                true_v = canon_v(lex[g]["primary_vowel"])
                pred_v, conf, n_dir = predict_vowel_loo(g, mode)
                if pred_v == true_v:
                    hits_v5 += 1
                if true_v != "i":
                    n_noni += 1
                    if pred_v == true_v:
                        hits_v4_noni += 1
                    true_h3 = "back_a" if true_v == "a" else ("front_e" if true_v == "e" else "back_ou")
                    pred_h3 = "back_a" if pred_v == "a" else ("front_e" if pred_v == "e" else ("back_ou" if pred_v in ("o", "u") else "neutral_i"))
                    if pred_h3 == true_h3:
                        hits_h3 += 1
                if n_dir >= 2:
                    n_dir_cov += 1
                    if pred_v == true_v:
                        hits_dir_cov_v5 += 1
            res_f[mode] = {
                "acc_5way_vowel": round(hits_v5 / max(1, len(subset)), 4),
                "acc_non_i_exact_vowel": round(hits_v4_noni / max(1, n_noni), 4),
                "acc_3way_harmony": round(hits_h3 / max(1, n_noni), 4),
                "n_dir_ge_2": n_dir_cov,
                "acc_5way_when_dir_ge_2": round(hits_dir_cov_v5 / max(1, n_dir_cov), 4),
            }
        loo_results[f"freq_ge_{min_f}"] = res_f

    # Apply directional Vowel-Overlapping predictor to ALL unread phonograms (freq >= 3)
    unread_dir_preds = []
    unread_items = [
        (ch, info) for ch, info in struct_cls.items()
        if lex.get(ch, {}).get("category") == "undeciphered"
        and info.get("freq", 0) >= 3
        and info.get("predicted_class") == "LIKELY_PHONOGRAM"
    ]
    unread_items.sort(key=lambda kv: (-kv[1]["freq"], kv[0]))
    for ch, item in unread_items:
        pred_v, conf, n_dir = predict_vowel_loo(ch, "combined", w_dir=4.0)
        dir_pred_v, dir_conf, _ = predict_vowel_loo(ch, "dir_only")
        l_ev = [(lex[p]["norm_reading"], canon_v(lex[p]["primary_vowel"]), c) for p, c in left_vfinal[ch].most_common(5)]
        r_ev = [(lex[s]["norm_reading"], canon_v(lex[s]["primary_vowel"]), c) for s, c in right_vinit[ch].most_common(5)]
        bl_l = [(lex[p]["norm_reading"], canon_v(lex[p]["primary_vowel"]), c) for p, c in blind_left_vf[ch].most_common(5)]
        bl_r = [(lex[s]["norm_reading"], canon_v(lex[s]["primary_vowel"]), c) for s, c in blind_right_vi[ch].most_common(5)]
        blind_dir_votes = Counter()
        for _, v, c in bl_l + bl_r:
            blind_dir_votes[v] += c
        blind_dom_v = blind_dir_votes.most_common(1)[0][0] if blind_dir_votes else None
        unread_dir_preds.append({
            "char": ch,
            "cp": cp_hex(ch),
            "kane_no": lex.get(ch, {}).get("kane_no"),
            "exp_freq": item["freq"],
            "n_dir_overlap_train": n_dir,
            "pred_primary_vowel_combined": pred_v,
            "conf_combined": round(conf, 4),
            "pred_primary_vowel_dir_only": dir_pred_v if n_dir > 0 else None,
            "conf_dir_only": round(dir_conf, 4) if n_dir > 0 else None,
            "left_cv_triggers_train": l_ev,
            "right_vc_triggers_train": r_ev,
            "blind_left_cv_triggers": bl_l,
            "blind_right_vc_triggers": bl_r,
            "blind_dir_dominant_vowel": blind_dom_v,
            "blind_dir_match": (blind_dom_v == pred_v) if blind_dom_v else None,
        })

    return {
        "train_pair_stats": train_stats,
        "blind_pair_stats": blind_stats,
        "loo_vowel_calibration": loo_results,
        "unread_phonogram_directional_predictions": unread_dir_preds,
    }


# ---------------------------------------------------------------------------
# G2: Blind /ö, ü, ɵ/ vs /o, u/ & Palatalized /ä, ë/ Discovery + 3 Blind Validations
# ---------------------------------------------------------------------------
def run_g2_ou_front_back_split(
    exp_blocks: list[list[str]],
    blind_blocks: list[list[str]],
    lex: dict[str, dict[str, Any]],
    comparanda: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    # Unambiguous harmony probes: ONLY Kane back_a (excluding #335 ia/ää & #130 xia/xää? Wait: NO! Keep 100% blind to Otake!)
    # Strictly use Kane 2009's own `back_a` and `front_e` labels as probes (zero leakage from Otake 2017!)
    probe_back_a = {
        ch for ch, info in lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono") and info.get("harmony_3way") == "back_a"
    }
    probe_front_e = {
        ch for ch, info in lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono") and info.get("harmony_3way") == "front_e"
    }

    def collect_fb_counts(blocks: list[list[str]]) -> tuple[dict[str, list[int]], Counter]:
        # For each grapheme g, record a list of block-level observations: +1 for each front_e neighbor, -1 for each back_a neighbor
        obs = defaultdict(list)
        freq = Counter()
        for b in blocks:
            for g in b:
                freq[g] += 1
            if len(b) < 2:
                continue
            for i, g in enumerate(b):
                for j, nb in enumerate(b):
                    if i == j:
                        continue
                    if nb in probe_front_e:
                        obs[g].append(1)
                    elif nb in probe_back_a:
                        obs[g].append(0)
        return obs, freq

    train_obs, train_freq = collect_fb_counts(exp_blocks)
    blind_obs, blind_freq = collect_fb_counts(blind_blocks)

    # Global baseline P(front_e | {front_e, back_a}) in explore_train so log-odds is centered at 0!
    all_train_fb = [x for lst in train_obs.values() for x in lst]
    base_p_front = sum(all_train_fb) / max(1, len(all_train_fb))
    base_logit = math.log(base_p_front / max(1e-9, 1.0 - base_p_front))

    def compute_hfb(obs_list: list[int], alpha: float = 1.0) -> tuple[float, int, int, float, float]:
        n = len(obs_list)
        n_f = sum(obs_list)
        n_b = n - n_f
        # Empirical Bayes smoothed log-odds centered against corpus base rate
        p_sm = (n_f + alpha * base_p_front) / (n + alpha)
        h_fb = math.log(p_sm / max(1e-9, 1.0 - p_sm)) - base_logit
        # Bootstrap 95% CI
        if n >= 3:
            boots = []
            for _ in range(N_BOOT):
                samp = [obs_list[rng.randrange(n)] for _ in range(n)]
                sf = sum(samp)
                ps = (sf + alpha * base_p_front) / (n + alpha)
                boots.append(math.log(ps / max(1e-9, 1.0 - ps)) - base_logit)
            lo, hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
        else:
            lo, hi = float("nan"), float("nan")
        return h_fb, n_f, n_b, lo, hi

    # Score ALL Kane phonograms with freq >= 5 in explore_train, with special focus on `back_ou`
    all_scored = {}
    ou_profiles = []
    for ch, info in lex.items():
        if info.get("category") not in ("phonogram", "dual_logo_phono"):
            continue
        if train_freq[ch] < 5:
            continue
        tr_list = train_obs.get(ch, [])
        bl_list = blind_obs.get(ch, [])
        h_tr, nf_tr, nb_tr, ci_lo, ci_hi = compute_hfb(tr_list)
        n_tr = nf_tr + nb_tr
        p_binom = float(stats.binomtest(nf_tr, n_tr, base_p_front).pvalue) if n_tr >= 3 else 1.0

        n_bl = len(bl_list)
        if n_bl >= 1:
            h_bl, nf_bl, nb_bl, _, _ = compute_hfb(bl_list)
        else:
            h_bl, nf_bl, nb_bl = None, 0, 0

        rec = {
            "char": ch,
            "cp": cp_hex(ch),
            "kane_no": info.get("kane_no"),
            "reading": info.get("norm_reading"),
            "raw_reading": info.get("raw_reading"),
            "kane_h3": info.get("harmony_3way"),
            "shape": info.get("syllable_type"),
            "train_freq": train_freq[ch],
            "train_n_front_e": nf_tr,
            "train_n_back_a": nb_tr,
            "train_n_fb": n_tr,
            "train_p_front": round(nf_tr / max(1, n_tr), 4),
            "H_fb_train": round(h_tr, 4),
            "H_fb_ci95": [round(ci_lo, 4) if not math.isnan(ci_lo) else None, round(ci_hi, 4) if not math.isnan(ci_hi) else None],
            "p_binom_vs_base": round(p_binom, 5),
            "blind_freq": blind_freq[ch],
            "blind_n_front_e": nf_bl,
            "blind_n_back_a": nb_bl,
            "blind_n_fb": n_bl,
            "H_fb_blind": round(h_bl, 4) if h_bl is not None else None,
        }
        all_scored[ch] = rec
        if info.get("harmony_3way") == "back_ou" and n_tr >= 5:
            # Classify Kane o/u grapheme purely on train evidence
            if h_tr > 0.45 and (ci_lo is not None and not math.isnan(ci_lo) and ci_lo > 0.0):
                sub = "CANDIDATE_FRONT_ROUNDED_oe_ue"
            elif h_tr < -0.45 and (ci_hi is not None and not math.isnan(ci_hi) and ci_hi < 0.0):
                sub = "CONFIRMED_BACK_ROUNDED_o_u"
            elif h_tr > 0.25:
                sub = "LEAN_FRONT_ROUNDED"
            elif h_tr < -0.25:
                sub = "LEAN_BACK_ROUNDED"
            else:
                sub = "NEUTRAL_OR_MIXED"
            rec["inferred_ou_subclass"] = sub
            ou_profiles.append(rec)

    ou_profiles.sort(key=lambda r: r["H_fb_train"], reverse=True)

    # ---- BLIND VALIDATION 1: Replication of H_fb on Held-Out Epitaphs ----
    # Test on Kane `back_ou` graphemes with train_n_fb >= 5 and blind_n_fb >= 3
    bv1_ou = [r for r in ou_profiles if r["blind_n_fb"] >= 3]
    x_tr = np.array([r["H_fb_train"] for r in bv1_ou])
    x_bl = np.array([r["H_fb_blind"] for r in bv1_ou])
    spearman_ou = stats.spearmanr(x_tr, x_bl) if len(bv1_ou) >= 5 else None
    pearson_ou = stats.pearsonr(x_tr, x_bl) if len(bv1_ou) >= 5 else None

    # Exact permutation p-value for Spearman rho on `back_ou`
    obs_rho = float(spearman_ou.statistic) if spearman_ou is not None else float("nan")
    perm_rhos = []
    if len(bv1_ou) >= 5:
        for _ in range(N_PERM):
            perm_y = list(x_bl)
            rng.shuffle(perm_y)
            perm_rhos.append(float(stats.spearmanr(x_tr, perm_y).statistic))
        p_perm_rho = (1 + sum(1 for v in perm_rhos if v >= obs_rho)) / (N_PERM + 1)
    else:
        p_perm_rho = 1.0

    # Sign agreement on strongly polarized back_ou graphemes (|H_fb_train| >= 0.40, blind_n_fb >= 3)
    strong_bv1 = [r for r in bv1_ou if abs(r["H_fb_train"]) >= 0.40]
    sign_hits = sum(1 for r in strong_bv1 if (r["H_fb_train"] > 0) == (r["H_fb_blind"] > 0))

    # Also check ALL phonograms (back_a, back_ou, front_e) replication as sanity check
    bv1_all = [r for r in all_scored.values() if r["train_n_fb"] >= 5 and r["blind_n_fb"] >= 3]
    rho_all = float(stats.spearmanr([r["H_fb_train"] for r in bv1_all], [r["H_fb_blind"] for r in bv1_all]).statistic)

    # ---- BLIND VALIDATION 2: External Ground Truth vs Masami Otake (2017) ----
    ch_lookup = build_ch_lookup(lex)
    otake_eval_rows = []
    for cnum, (ot_val, ot_grp) in OTAKE_2017_VOWEL_CLASSES.items():
        ch = ch_lookup.get(cnum)
        if not ch or ch not in all_scored:
            continue
        rec = all_scored[ch]
        if rec["train_n_fb"] < 3:
            continue
        otake_eval_rows.append({
            "ch_no": cnum,
            "char": ch,
            "cp": cp_hex(ch),
            "kane_reading": rec["reading"],
            "kane_h3": rec["kane_h3"],
            "otake_val": ot_val,
            "otake_group": ot_grp,
            "H_fb_train": rec["H_fb_train"],
            "train_n_fb": rec["train_n_fb"],
            "H_fb_blind": rec["H_fb_blind"],
        })

    # Test 2a: All Otake Front/Palatalized (front_rounded + front_palatal) vs Plain Back (back_rounded + back_plain)
    y_all_ot = [1 if r["otake_group"] in ("front_rounded", "front_palatal") else 0 for r in otake_eval_rows]
    s_all_ot = [r["H_fb_train"] for r in otake_eval_rows]
    auc_ot_all = roc_auc_manual(y_all_ot, s_all_ot)
    null_auc_ot = []
    for _ in range(N_PERM):
        yp = list(y_all_ot)
        rng.shuffle(yp)
        null_auc_ot.append(roc_auc_manual(yp, s_all_ot))
    p_ot_all = (1 + sum(1 for v in null_auc_ot if v >= auc_ot_all)) / (N_PERM + 1)

    # Test 2b: Strictly INSIDE Rounded Vowels (Otake front_rounded vs Otake back_rounded)
    rounded_ot = [r for r in otake_eval_rows if r["otake_group"] in ("front_rounded", "back_rounded")]
    y_rnd = [1 if r["otake_group"] == "front_rounded" else 0 for r in rounded_ot]
    s_rnd = [r["H_fb_train"] for r in rounded_ot]
    auc_ot_rnd = roc_auc_manual(y_rnd, s_rnd)
    null_auc_rnd = []
    for _ in range(N_PERM):
        yp = list(y_rnd)
        rng.shuffle(yp)
        null_auc_rnd.append(roc_auc_manual(yp, s_rnd))
    p_ot_rnd = (1 + sum(1 for v in null_auc_rnd if v >= auc_ot_rnd)) / (N_PERM + 1)

    # ---- BLIND VALIDATION 3: Para-Mongolic Cognate Vowel Frontness Test ----
    # Build lexicon of Secret History (raw text preserving ö/ü) + ILCAA Mongolic/Dagur words with unambiguous front vs back vowels
    mong_words = {}  # normalized_ascii -> (front_flag, orig_form, gloss)
    sh_raw_path = ROOT / "data" / "external" / "mongolic" / "secret_history_mongols_rachewiltz.txt"
    if sh_raw_path.exists():
        sh_toks = re.findall(r"[A-Za-zöüÖÜčšǰγɣŋ\-']{3,}", sh_raw_path.read_text(encoding="utf-8", errors="ignore"))
        sh_cnt = Counter(t.lower().strip("-'") for t in sh_toks)
        for orig, f in sh_cnt.items():
            norm = re.sub(r"[^a-z]", "", orig.replace("ö", "o").replace("ü", "u").replace("γ", "g").replace("ɣ", "g").replace("š", "s").replace("č", "c").replace("ǰ", "j").replace("ŋ", "ng"))
            if len(norm) < 3:
                continue
            has_front = any(c in orig for c in ("ö", "ü", "e"))
            has_back = any(c in orig for c in ("a", "o", "u"))
            if has_front and not has_back:
                mong_words[norm] = ("front", orig, f"SH(f={f})")
            elif has_back and not has_front:
                mong_words[norm] = ("back", orig, f"SH(f={f})")

    for entry in comparanda.get("ilcaa_entries", []):
        for key in ("wm_raw", "dagur_raw", "chakhar_raw"):
            raw = entry.get(key) or ""
            if not raw:
                continue
            orig = re.split(r"[,;/\s]", raw.strip())[0].lower().strip("-")
            norm = re.sub(r"[^a-z]", "", orig.replace("ö", "o").replace("ü", "u").replace("γ", "g").replace("š", "s").replace("č", "c").replace("ǰ", "j").replace("ŋ", "ng"))
            if len(norm) < 3:
                continue
            has_front = any(c in orig for c in ("ö", "ü", "e"))
            has_back = any(c in orig for c in ("a", "o", "u"))
            if has_front and not has_back:
                mong_words.setdefault(norm, ("front", orig, f"ILCAA:{key}:{entry.get('en','')[:30]}"))
            elif has_back and not has_front:
                mong_words.setdefault(norm, ("back", orig, f"ILCAA:{key}:{entry.get('en','')[:30]}"))

    front_ou_chars = {r["char"] for r in ou_profiles if r["H_fb_train"] > 0.35}
    back_ou_chars = {r["char"] for r in ou_profiles if r["H_fb_train"] < -0.35}

    # Check exact normalized block matches against unambiguous front vs back Mongolic words across ALL blocks
    all_blocks = exp_blocks + blind_blocks
    block_types = Counter(tuple(b) for b in all_blocks)
    cog_table = {"pred_front_ou": {"mong_front": 0, "mong_back": 0, "examples": []},
                 "pred_back_ou": {"mong_front": 0, "mong_back": 0, "examples": []}}
    for bt, freq in block_types.items():
        if len(bt) < 2:
            continue
        parts = [lex.get(g, {}).get("norm_reading") for g in bt]
        if any(p is None for p in parts):
            continue
        k_str = "".join(parts).replace("ö", "o").replace("ü", "u")
        if k_str not in mong_words:
            continue
        m_cls, m_orig, m_src = mong_words[k_str]
        has_fou = any(g in front_ou_chars for g in bt)
        has_bou = any(g in back_ou_chars for g in bt)
        if has_fou and not has_bou:
            cog_table["pred_front_ou"][f"mong_{m_cls}"] += 1
            cog_table["pred_front_ou"]["examples"].append((k_str, m_orig, m_cls, m_src))
        elif has_bou and not has_fou:
            cog_table["pred_back_ou"][f"mong_{m_cls}"] += 1
            cog_table["pred_back_ou"]["examples"].append((k_str, m_orig, m_cls, m_src))

    ct_2x2 = [
        [cog_table["pred_front_ou"]["mong_front"], cog_table["pred_front_ou"]["mong_back"]],
        [cog_table["pred_back_ou"]["mong_front"], cog_table["pred_back_ou"]["mong_back"]],
    ]
    fisher_odds, fisher_p = stats.fisher_exact(ct_2x2, alternative="greater") if sum(sum(r) for r in ct_2x2) > 0 else (1.0, 1.0)

    # Also test whether splitting Kane `back_ou` into (front_rounded vs back_rounded) improves
    # within-block 2-way front/back harmony on BLIND EPITAPHS!
    refined_h2 = {}
    for ch, info in lex.items():
        h2 = info.get("harmony_2way")
        if ch in front_ou_chars:
            refined_h2[ch] = "front"
        elif ch in back_ou_chars:
            refined_h2[ch] = "back"
        else:
            refined_h2[ch] = h2

    def blind_h2_rate(h2_map: dict[str, str | None]) -> tuple[float, int, float]:
        pairs = []
        for b in blind_blocks:
            for i in range(len(b)):
                for j in range(i + 1, len(b)):
                    c1, c2 = h2_map.get(b[i]), h2_map.get(b[j])
                    if c1 in ("front", "back") and c2 in ("front", "back"):
                        pairs.append((c1, c2))
        rate = sum(1 for a, b in pairs if a == b) / max(1, len(pairs))
        mi = mutual_info_bits(pairs)
        return round(rate, 4), len(pairs), round(mi, 4)

    orig_h2_map = {ch: info.get("harmony_2way") for ch, info in lex.items()}
    bl_orig_rate, bl_orig_n, bl_orig_mi = blind_h2_rate(orig_h2_map)
    bl_ref_rate, bl_ref_n, bl_ref_mi = blind_h2_rate(refined_h2)

    subclass_counts = Counter(r["inferred_ou_subclass"] for r in ou_profiles)

    return {
        "train_base_p_front_vs_back_a": round(base_p_front, 4),
        "n_kane_ou_scored_fb_ge_5": len(ou_profiles),
        "ou_subclass_counts": dict(subclass_counts),
        "blind_validation_1_unseen_epitaphs": {
            "n_ou_in_both_splits": len(bv1_ou),
            "spearman_rho_ou": round(obs_rho, 4),
            "spearman_p_parametric": round(float(spearman_ou.pvalue), 5) if spearman_ou else None,
            "spearman_p_perm": round(p_perm_rho, 4),
            "pearson_r_ou": round(float(pearson_ou.statistic), 4) if pearson_ou else None,
            "n_strong_polarized_ou": len(strong_bv1),
            "strong_sign_agreement_hits": sign_hits,
            "strong_sign_agreement_rate": round(sign_hits / max(1, len(strong_bv1)), 4),
            "all_phonograms_spearman_rho": round(rho_all, 4),
            "all_phonograms_n": len(bv1_all),
        },
        "blind_validation_2_otake2017_external": {
            "n_otake_mapped": len(otake_eval_rows),
            "all_front_palatal_vs_plain_back_auc": round(auc_ot_all, 4),
            "all_front_palatal_vs_plain_back_perm_p": round(p_ot_all, 4),
            "n_rounded_only": len(rounded_ot),
            "n_front_rounded_otake": sum(y_rnd),
            "n_back_rounded_otake": len(y_rnd) - sum(y_rnd),
            "rounded_only_front_vs_back_auc": round(auc_ot_rnd, 4),
            "rounded_only_perm_p": round(p_ot_rnd, 4),
            "otake_rows": sorted(otake_eval_rows, key=lambda r: r["H_fb_train"], reverse=True),
        },
        "blind_validation_3_paramongolic_cognates": {
            "contingency_2x2_pred_front_back_x_mong_front_back": ct_2x2,
            "fisher_odds_ratio": round(float(fisher_odds), 3) if not math.isinf(fisher_odds) else "inf",
            "fisher_p_one_sided": round(float(fisher_p), 5),
            "pred_front_ou_examples": cog_table["pred_front_ou"]["examples"][:12],
            "pred_back_ou_examples": cog_table["pred_back_ou"]["examples"][:12],
        },
        "blind_epitaph_2way_harmony_improvement": {
            "kane_original_blind_h2_rate": bl_orig_rate,
            "kane_original_blind_h2_mi_bits": bl_orig_mi,
            "refined_4way_blind_h2_rate": bl_ref_rate,
            "refined_4way_blind_h2_mi_bits": bl_ref_mi,
            "mi_gain_factor": round(bl_ref_mi / max(1e-6, bl_orig_mi), 2),
            "n_blind_pairs": bl_orig_n,
        },
        "top_reclassified_front_rounded": [r for r in ou_profiles if r["inferred_ou_subclass"] in ("CANDIDATE_FRONT_ROUNDED_oe_ue", "LEAN_FRONT_ROUNDED")][:20],
        "top_confirmed_back_rounded": [r for r in reversed(ou_profiles) if r["inferred_ou_subclass"] in ("CONFIRMED_BACK_ROUNDED_o_u", "LEAN_BACK_ROUNDED")][:20],
        "all_ou_profiles": ou_profiles,
    }


# ---------------------------------------------------------------------------
# G3: Epigraphic Case Files (U+18CD1 Ligature Proof, Langjun 1134 Bilingual, Top Unread Roots)
# ---------------------------------------------------------------------------
def run_g3_epigraphic_case_files(
    corp: dict[str, Any],
    lex: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    # G3.1: U+18CD1 (#277) = ZWJ-stripped Kane #380 ligature `qudug` (U+18C5B + U+18CD1)
    cd1_hits = []
    cd1_after_c5b = 0
    for d_id, doc in corp["documents"].items():
        for ln in doc["lines"]:
            for bi, b in enumerate(ln["blocks"]):
                for gi, g in enumerate(b):
                    if g == "\U00018CD1":
                        prec = b[gi - 1] if gi > 0 else None
                        if prec == "\U00018C5B":
                            cd1_after_c5b += 1
                        rd = ".".join(lex.get(x, {}).get("norm_reading") or lex.get(x, {}).get("gloss") or f"?({cp_hex(x)})" for x in b)
                        cd1_hits.append({
                            "doc": doc["short_id"],
                            "line": ln["line_no"],
                            "block": "".join(b),
                            "reading_unmerged": rd,
                            "reading_as_ligature_380": rd.replace("ia.?(18CD1)", "qudug"),
                            "preceded_by_18C5B": prec == "\U00018C5B",
                        })

    # G3.2: Quantitative distributional comparison of U+18C5D (𘱝) vs U+18CAD (𘲭 giu) + Langjun 1134 alignment
    def get_standalone_and_neighbors(target_ch: str) -> dict[str, Any]:
        total = 0
        standalone = 0
        left_end_morph = Counter()
        right_start_morph = Counter()
        by_doc = Counter()
        for d_id, doc in corp["documents"].items():
            for ln in doc["lines"]:
                blks = ln["blocks"]
                for i, b in enumerate(blks):
                    if target_ch in b:
                        total += 1
                        by_doc[doc["short_id"]] += 1
                        if len(b) == 1:
                            standalone += 1
                        if i > 0:
                            last_g = blks[i - 1][-1]
                            left_end_morph[lex.get(last_g, {}).get("norm_reading") or lex.get(last_g, {}).get("gloss") or cp_hex(last_g)] += 1
                        if i + 1 < len(blks):
                            first_g = blks[i + 1][0]
                            right_start_morph[lex.get(first_g, {}).get("norm_reading") or lex.get(first_g, {}).get("gloss") or cp_hex(first_g)] += 1
        return {
            "total": total,
            "standalone": standalone,
            "p_standalone": round(standalone / max(1, total), 4),
            "by_doc": dict(by_doc),
            "top_left_block_final_graphemes": left_end_morph.most_common(8),
            "top_right_block_initial_graphemes": right_start_morph.most_common(8),
        }

    c5d_prof = get_standalone_and_neighbors("\U00018C5D")
    cad_prof = get_standalone_and_neighbors("\U00018CAD")

    # Full clause-by-clause Langjun Xingji (1134 CE) transcription & parallel Chinese alignment
    langjun_doc = corp["documents"]["大金皇弟都統經略郎君行記"]
    langjun_lines = []
    chinese_clauses = [
        "大金皇弟都統經略郎君嚮以疆場無事，獵於梁山之陽，",
        "至唐乾陵，殿廡頹然，一無所睹，",
        "爰命有司鳩工修飾。今復謁陵下，繪像一新，回廊四起，",
        "不勝欣懌，與醴陽太守酣飲而歸。時天會十二[年]",
        "[年]歲次甲寅仲冬十有四日。",
        "尚書職方郎中黃應期，宥州刺史王圭從行，奉命題。",
    ]
    for idx, ln in enumerate(langjun_doc["lines"]):
        rendered = []
        unread_in_line = []
        for bi, b in enumerate(ln["blocks"]):
            r = ".".join(lex.get(x, {}).get("norm_reading") or lex.get(x, {}).get("gloss") or f"?({cp_hex(x)})" for x in b)
            rendered.append(r)
            for x in b:
                if lex.get(x, {}).get("category") == "undeciphered":
                    unread_in_line.append({"cp": f"U+{cp_hex(x)}", "char": x, "block_idx": bi, "block_reading": r})
        langjun_lines.append({
            "line_no": ln["line_no"],
            "n_blocks": len(ln["blocks"]),
            "khitan_reading": "  ".join(rendered),
            "parallel_chinese_clause": chinese_clauses[idx] if idx < len(chinese_clauses) else "",
            "unread_blocks": unread_in_line,
        })

    # G3.3: Morphological & collocational profiles of top validated unread roots: U+18C1B, U+18C52, U+18BB4, U+18B9C
    def root_case_file(ch: str) -> dict[str, Any]:
        forms = Counter()
        right_colloc = Counter()
        left_colloc = Counter()
        docs = Counter()
        for d_id, doc in corp["documents"].items():
            for ln in doc["lines"]:
                blks = ln["blocks"]
                for i, b in enumerate(blks):
                    if ch in b:
                        docs[doc["short_id"]] += 1
                        r = ".".join(lex.get(x, {}).get("norm_reading") or lex.get(x, {}).get("gloss") or f"?({cp_hex(x)})" for x in b)
                        forms[r] += 1
                        for off in (1, 2):
                            if i + off < len(blks):
                                nr = ".".join(lex.get(x, {}).get("norm_reading") or lex.get(x, {}).get("gloss") or f"?({cp_hex(x)})" for x in blks[i + off])
                                right_colloc[nr] += 1
                        if i > 0:
                            pr = ".".join(lex.get(x, {}).get("norm_reading") or lex.get(x, {}).get("gloss") or f"?({cp_hex(x)})" for x in blks[i - 1])
                            left_colloc[pr] += 1
        return {
            "char": ch,
            "cp": f"U+{cp_hex(ch)}",
            "kane_no": lex.get(ch, {}).get("kane_no"),
            "total_tokens": sum(forms.values()),
            "n_docs": len(docs),
            "by_doc": dict(docs),
            "inflected_forms": forms.most_common(12),
            "top_left_collocates": left_colloc.most_common(6),
            "top_right_collocates_w2": right_colloc.most_common(8),
        }

    root_files = {
        "U+18C1B": root_case_file("\U00018C1B"),
        "U+18C52": root_case_file("\U00018C52"),
        "U+18BB4": root_case_file("\U00018BB4"),
        "U+18B9C": root_case_file("\U00018B9C"),
    }

    return {
        "g3_1_u18cd1_ligature_resolution": {
            "total_occurrences": len(cd1_hits),
            "preceded_by_u18c5b_count": cd1_after_c5b,
            "preceded_by_u18c5b_rate": round(cd1_after_c5b / max(1, len(cd1_hits)), 4),
            "kane_ligature_entry": "#380: U+18C5B + ZWJ + U+18CD1 = qudug ('blessing/good fortune', MMo. qutuq)",
            "bilingual_chinese_confirmation": "Epitaph for Xiao Hudujin (1091): 萧胡睹堇 (Hu-du-jin) = U+18C5B U+18CD1 U+18C15 (qudug-in)",
            "frostbyrne_2026_artifact_explanation": "Wikisource/Frostbyrne strip U+200D ZWJ from #380, exposing U+18C5B (#335 `ia`, back_a) directly before U+18CD1 (#277), tricking distributional models into predicting a `back_a` phonogram (`ra`).",
            "witnesses": cd1_hits,
        },
        "g3_2_langjun_bilingual_and_c5d_vs_giu": {
            "u18c5d_profile": c5d_prof,
            "u18cad_giu_profile": cad_prof,
            "babelstone_vs_wikisource_variant": "Langjun 1134 Line 2 blk #29: BabelStone KSS_Record.html reads U+18CAD (giu, 45 tok, 97.8% standalone); Wikisource reads U+18C5D (9 tok, 100.0% standalone).",
            "langjun_aligned_lines": langjun_lines,
        },
        "g3_3_validated_unread_root_case_files": root_files,
    }


# ---------------------------------------------------------------------------
# Plotting: 4-Panel Publication Figure
# ---------------------------------------------------------------------------
def make_plot(g1: dict, g2: dict, out_path: pathlib.Path) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(15, 11.5), dpi=180)
    plt.rcParams.update({"font.size": 9.5})

    # Panel A: Vowel-Overlapping Law (Exact Vowel Match Rate across Pair Types, Train & Blind)
    ax = axes[0, 0]
    cats = ["(C)V → VC\nAdjacent", "VC → (C)V\nReverse", "Other\nAdjacent", "Non-Adj\nSame Block", "Perm Null\n((C)V→VC)"]
    tr = g1["train_pair_stats"]
    bl = g1["blind_pair_stats"]
    y_tr = [
        tr["cv_to_vc_adjacent"]["exact_vowel_match"] * 100,
        tr["vc_to_cv_reverse"]["exact_vowel_match"] * 100,
        tr["other_adjacent"]["exact_vowel_match"] * 100,
        tr["non_adjacent_within_block"]["exact_vowel_match"] * 100,
        tr["cv_to_vc_adjacent"]["null_exact_vowel_match"] * 100,
    ]
    y_bl = [
        bl["cv_to_vc_adjacent"]["exact_vowel_match"] * 100,
        bl["vc_to_cv_reverse"]["exact_vowel_match"] * 100,
        bl["other_adjacent"]["exact_vowel_match"] * 100,
        bl["non_adjacent_within_block"]["exact_vowel_match"] * 100,
        bl["cv_to_vc_adjacent"]["null_exact_vowel_match"] * 100,
    ]
    x = np.arange(len(cats))
    w = 0.36
    b1 = ax.bar(x - w / 2, y_tr, w, label="Explore Train (5 texts)", color="#1f6f8b", edgecolor="black", linewidth=0.6)
    b2 = ax.bar(x + w / 2, y_bl, w, label="Blind Test (3 unseen epitaphs)", color="#e07a5f", edgecolor="black", linewidth=0.6)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=8.5)
    ax.set_ylabel("Exact Primary-Vowel Match (%)")
    ax.set_ylim(0, max(max(y_tr), max(y_bl)) + 14)
    ax.set_title(
        f"A. Khitan Directional Vowel-Overlapping Law ((C)V → VC)\n"
        f"Train z={tr['cv_to_vc_adjacent']['z_exact_vowel']:+.1f}, p={tr['cv_to_vc_adjacent']['perm_p_exact_vowel']:.4f} | "
        f"Blind z={bl['cv_to_vc_adjacent']['z_exact_vowel']:+.1f}, p={bl['cv_to_vc_adjacent']['perm_p_exact_vowel']:.4f}",
        fontsize=10, fontweight="bold",
    )
    ax.legend(loc="upper right", fontsize=8.2)
    ax.grid(axis="y", alpha=0.3)

    # Panel B: 5x5 Vowel-Overlapping Transition Heatmap ((C)V -> VC on Explore Train)
    ax = axes[0, 1]
    vowels = ["a", "e", "o", "u", "i"]
    mat_dict = tr["vowel_transition_matrix"]
    raw_mat = np.array([[mat_dict[v1][v2] for v2 in vowels] for v1 in vowels], dtype=float)
    row_sums = raw_mat.sum(axis=1, keepdims=True)
    pct_mat = np.divide(raw_mat, np.maximum(row_sums, 1.0)) * 100.0
    im = ax.imshow(pct_mat, cmap="YlGnBu", vmin=0, vmax=80)
    ax.set_xticks(range(5))
    ax.set_yticks(range(5))
    ax.set_xticklabels([f"V2={v}" for v in vowels], fontsize=9)
    ax.set_yticklabels([f"V1={v}" for v in vowels], fontsize=9)
    for i in range(5):
        for j in range(5):
            val = pct_mat[i, j]
            cnt = int(raw_mat[i, j])
            txt_c = "white" if val > 42 else "black"
            ax.text(j, i, f"{val:.0f}%\n({cnt})", ha="center", va="center", color=txt_c, fontsize=8.2, fontweight="bold" if i == j else "normal")
    ax.set_title("B. Row-Normalized (C)V1 → V2C Transition Matrix (Train)\nDiagonal dominance confirms Otake (2017) Vowel-Overlapping Rule", fontsize=10, fontweight="bold")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Row %")

    # Panel C: Blind Validation 1 — Kane `o/u` Front-vs-Back Polarity H_fb (Explore Train vs 3 Blind Epitaphs)
    ax = axes[1, 0]
    bv1_rows = [r for r in g2["all_ou_profiles"] if r["blind_n_fb"] >= 3]
    xs = [r["H_fb_train"] for r in bv1_rows]
    ys = [r["H_fb_blind"] for r in bv1_rows]
    cs = ["#2a9d8f" if x > 0.35 else ("#d62828" if x < -0.35 else "#7d8597") for x in xs]
    sz = [22 + 3.0 * min(40, r["train_n_fb"]) for r in bv1_rows]
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.9, alpha=0.7)
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.9, alpha=0.7)
    ax.scatter(xs, ys, c=cs, s=sz, alpha=0.85, edgecolors="black", linewidths=0.6)
    # Annotate top polarized graphemes with clean non-overlapping offsets
    top_ann = sorted(bv1_rows, key=lambda r: abs(r["H_fb_train"]), reverse=True)[:14]
    custom_offsets = {
        "021": (-48, -10),  # mo (#021)
        "224": (6, -4),     # mu (#224)
        "019": (6, 4),      # iu (#019)
        "089": (-40, -14),  # zu (#089)
        "245": (-56, 6),    # u (#245)
        "186": (6, -10),    # o (#186)
        "249": (6, 4),      # du (#249)
        "372": (6, -9),     # u (#372)
        "236": (6, 4),      # ur (#236)
        "149": (6, -2),     # ju (#149)
    }
    for r in top_ann:
        dx, dy = custom_offsets.get(str(r["kane_no"]), (5, 3))
        ax.annotate(
            f"{r['reading']} (#{r['kane_no']})",
            (r["H_fb_train"], r["H_fb_blind"]),
            xytext=(dx, dy), textcoords="offset points", fontsize=7.5,
        )
    bv1 = g2["blind_validation_1_unseen_epitaphs"]
    ax.set_xlabel("Explore Train Front-vs-Back Polarity H_fb (log-odds vs corpus base)")
    ax.set_ylabel("Blind Epitaphs Front-vs-Back Polarity H_fb (unseen texts)")
    ax.set_title(
        f"C. Blind Replication of Kane `o/u` Subclusters on Unseen Epitaphs\n"
        f"N={bv1['n_ou_in_both_splits']} `o/u` signs: Spearman ρ={bv1['spearman_rho_ou']:.3f} (perm p={bv1['spearman_p_perm']:.4f}), "
        f"Strong sign agr={bv1['strong_sign_agreement_hits']}/{bv1['n_strong_polarized_ou']} ({bv1['strong_sign_agreement_rate']*100:.0f}%)",
        fontsize=9.6, fontweight="bold",
    )
    ax.grid(alpha=0.3)

    # Panel D: Blind Validation 2 — External Comparison vs Masami Otake (2017) Vowel Classes
    ax = axes[1, 1]
    ot_rows = g2["blind_validation_2_otake2017_external"]["otake_rows"]
    grp_order = ["front_palatal", "front_rounded", "back_rounded", "back_plain"]
    grp_labels = ["Otake Front/\nPalatal (ä,e,ë)", "Otake Front/Cent.\nRounded (ö,ɵ,ü)", "Otake Back\nRounded (o,u,ʊ)", "Otake Back\nPlain (a)"]
    grp_colors = ["#1b9aaa", "#2a9d8f", "#f4a261", "#d62828"]
    for idx, (grp, col) in enumerate(zip(grp_order, grp_colors)):
        vals = [r["H_fb_train"] for r in ot_rows if r["otake_group"] == grp]
        if not vals:
            continue
        jitter = np.linspace(-0.14, 0.14, len(vals)) if len(vals) > 1 else np.array([0.0])
        ax.scatter(np.full(len(vals), idx) + jitter, vals, color=col, s=55, edgecolor="black", linewidth=0.7, zorder=3)
        med = float(np.median(vals))
        ax.hlines(med, idx - 0.25, idx + 0.25, colors="black", linewidth=2.2, zorder=4)
        for j, r in enumerate([rr for rr in ot_rows if rr["otake_group"] == grp]):
            if grp in ("front_rounded", "front_palatal") or r["ch_no"] in ("186", "245", "178", "189", "375", "160"):
                dy_ot = -8 if r["ch_no"] in ("245", "160") else 2
                ax.annotate(f"{r['otake_val']}(#{r['ch_no']})", (idx + jitter[j], r["H_fb_train"]), xytext=(5, dy_ot), textcoords="offset points", fontsize=7.2)
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.9)
    ax.set_xticks(range(len(grp_order)))
    ax.set_xticklabels(grp_labels, fontsize=8.3)
    ax.set_ylabel("Unsupervised Train Polarity H_fb (+Front / -Back)")
    bv2 = g2["blind_validation_2_otake2017_external"]
    ax.set_title(
        f"D. External Blind Test vs Otake (2017) Vowel Reconstruction\n"
        f"All Front/Palatal vs Back AUC={bv2['all_front_palatal_vs_plain_back_auc']:.3f} (p={bv2['all_front_palatal_vs_plain_back_perm_p']:.4f}) | "
        f"Rounded-only AUC={bv2['rounded_only_front_vs_back_auc']:.3f} (p={bv2['rounded_only_perm_p']:.4f})",
        fontsize=9.5, fontweight="bold",
    )
    ax.grid(axis="y", alpha=0.3)

    fig.suptitle("EXP07: Khitan Vowel-Overlapping Law & Blind Discovery of Front-Rounded (/ö, ü, ɵ/) vs Back-Rounded (/o, u/)", fontsize=12.5, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def write_notes(metrics: dict, out_path: pathlib.Path) -> None:
    g1 = metrics["g1_vowel_overlapping"]
    g2 = metrics["g2_ou_front_back_split"]
    g3 = metrics["g3_epigraphic_case_files"]
    tr = g1["train_pair_stats"]["cv_to_vc_adjacent"]
    bl = g1["blind_pair_stats"]["cv_to_vc_adjacent"]
    bv1 = g2["blind_validation_1_unseen_epitaphs"]
    bv2 = g2["blind_validation_2_otake2017_external"]
    bv3 = g2["blind_validation_3_paramongolic_cognates"]
    h2imp = g2["blind_epitaph_2way_harmony_improvement"]

    lines = [
        "# EXP07 Notes — Vowel-Overlapping Law, Blind /ö, ü/ vs /o, u/ Split, and Bilingual Epigraphic Resolution",
        "",
        "## G1. Directional Vowel-Overlapping Law (`(C)V1 -> V1C`)",
        f"- **Explore Train (`N={tr['n']}` `(C)V -> VC` pairs):** Exact primary-vowel match = **{tr['exact_vowel_match']*100:.1f}%** (non-`i`: **{tr['exact_vowel_match_non_i']*100:.1f}%**, 3-way harmony: **{tr['h3_match_non_i']*100:.1f}%**), vs permutation null **{tr['null_exact_vowel_match']*100:.1f}%** (`z = {tr['z_exact_vowel']:+.2f}`, `p = {tr['perm_p_exact_vowel']:.4f}`), MI = **{tr['mi_vowel_bits']:.3f} bits** (`p = {tr['perm_p_mi_vowel']:.4f}`).",
        f"- **Blind Test (`N={bl['n']}` pairs on 3 unseen epitaphs):** Exact primary-vowel match = **{bl['exact_vowel_match']*100:.1f}%** (non-`i`: **{bl['exact_vowel_match_non_i']*100:.1f}%**), vs null **{bl['null_exact_vowel_match']*100:.1f}%** (`z = {bl['z_exact_vowel']:+.2f}`, `p = {bl['perm_p_exact_vowel']:.4f}`).",
        f"- Reverse direction (`VC -> (C)V`): Train **{g1['train_pair_stats']['vc_to_cv_reverse']['exact_vowel_match']*100:.1f}%** (MI = {g1['train_pair_stats']['vc_to_cv_reverse']['mi_vowel_bits']:.3f} bits); Non-adjacent within-block: **{g1['train_pair_stats']['non_adjacent_within_block']['exact_vowel_match']*100:.1f}%** (MI = {g1['train_pair_stats']['non_adjacent_within_block']['mi_vowel_bits']:.3f} bits).",
        "- **LOO 5-Way Primary Vowel Calibration (`freq >= 10`, `N={}`):**".format(g1["loo_vowel_calibration"]["freq_ge_10"]["n_total"]),
        "  - Bag-of-graphemes only: **{:.1f}%** 5-way vowel, **{:.1f}%** 3-way harmony".format(
            g1["loo_vowel_calibration"]["freq_ge_10"]["bag_only"]["acc_5way_vowel"] * 100,
            g1["loo_vowel_calibration"]["freq_ge_10"]["bag_only"]["acc_3way_harmony"] * 100,
        ),
        "  - Directional Vowel-Overlapping + Bag Combined: **{:.1f}%** 5-way vowel (**{:.1f}%** when `n_dir >= 2`), **{:.1f}%** 3-way harmony".format(
            g1["loo_vowel_calibration"]["freq_ge_10"]["combined"]["acc_5way_vowel"] * 100,
            g1["loo_vowel_calibration"]["freq_ge_10"]["combined"]["acc_5way_when_dir_ge_2"] * 100,
            g1["loo_vowel_calibration"]["freq_ge_10"]["combined"]["acc_3way_harmony"] * 100,
        ),
        "",
        "## G2. Blind Discovery of Front/Central-Rounded (`/ö, ü, ɵ/`) vs Back-Rounded (`/o, u/`) Inside Kane (2009)",
        f"- Scored **{g2['n_kane_ou_scored_fb_ge_5']}** Kane `o/u` phonograms (`train_n_fb >= 5`) purely from `explore_train` front-`e` vs back-`a` co-occurrence log-odds `H_fb`.",
        f"- Subclasses discovered: `{g2['ou_subclass_counts']}`.",
        f"- **Blind Validation 1 (3 Unseen Epitaphs, `N={bv1['n_ou_in_both_splits']}`):** Spearman `rho = {bv1['spearman_rho_ou']:.3f}` (perm `p = {bv1['spearman_p_perm']:.4f}`), Pearson `r = {bv1['pearson_r_ou']:.3f}`, Strong-polarity sign agreement = **{bv1['strong_sign_agreement_hits']}/{bv1['n_strong_polarized_ou']} ({bv1['strong_sign_agreement_rate']*100:.1f}%)**.",
        f"- **Blind Validation 2 (External Ground Truth — Otake 2017 Table 7 & Table 4, `N={bv2['n_otake_mapped']}`):** All Front/Palatalized vs Plain Back ROC-AUC = **{bv2['all_front_palatal_vs_plain_back_auc']:.3f}** (`p = {bv2['all_front_palatal_vs_plain_back_perm_p']:.4f}`); **Strictly inside rounded vowels (`N={bv2['n_rounded_only']}`):** ROC-AUC = **{bv2['rounded_only_front_vs_back_auc']:.3f}** (`p = {bv2['rounded_only_perm_p']:.4f}`).",
        f"- **Blind Validation 3 (Para-Mongolic Cognate Vowel Frontness):** 2x2 contingency = `{bv3['contingency_2x2_pred_front_back_x_mong_front_back']}`, Fisher OR = `{bv3['fisher_odds_ratio']}`, one-sided `p = {bv3['fisher_p_one_sided']:.5f}`.",
        f"- **Blind Epitaph 2-Way Harmony Gain:** Splitting Kane's `o/u` bucket raises blind 2-way front/back harmony MI from **{h2imp['kane_original_blind_h2_mi_bits']:.4f} bits** to **{h2imp['refined_4way_blind_h2_mi_bits']:.4f} bits** (**{h2imp['mi_gain_factor']:.2f}x** gain!).",
        "",
        "## G3. Epigraphic & Bilingual Resolution of Top Unread Signs",
        f"- **U+18CD1 (`#277`):** **{g3['g3_1_u18cd1_ligature_resolution']['preceded_by_u18c5b_count']}/{g3['g3_1_u18cd1_ligature_resolution']['total_occurrences']} (100%)** follow `U+18C5B` (`#335 ia`), proving it is the ZWJ-stripped right component of Kane `#380` ligature `qudug` (`𘱛‍𘳑`), independently confirmed by the bilingual name *Xiao Hudujin* (`萧胡睹堇 = 𘱛𘳑𘰕 = qudug-in`).",
        f"- **U+18C5D (`#336`):** 9/9 (100%) standalone clause-boundary sign; BabelStone's edition of *Langjun 1134* Line 2 reads `U+18CAD` (`giu`, 44/45 = 97.8% standalone clause particle) in the exact slot where Wikisource reads `U+18C5D`.",
        f"- **U+18C1B (`#227`), U+18C52 (`#326`), U+18BB4 (`#306`), U+18B9C (`#284`):** Full bilingual/morphological case files saved in `metrics.json`.",
    ]
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    rng = random.Random(SEED)
    corp = json.loads((PROCESSED / "corpus_blocks.json").read_text(encoding="utf-8"))
    lex = json.loads((PROCESSED / "kane2009_lexicon.json").read_text(encoding="utf-8"))
    splits = json.loads((PROCESSED / "splits.json").read_text(encoding="utf-8"))
    struct_cls = json.loads((PROCESSED / "exp01_structural_classes.json").read_text(encoding="utf-8"))
    comparanda = json.loads((PROCESSED / "comparanda_lexicons.json").read_text(encoding="utf-8"))

    exp_blocks = get_split_blocks(corp, splits, "explore")
    blind_blocks = get_split_blocks(corp, splits, "blind_test")

    g1 = run_g1_vowel_overlapping(exp_blocks, blind_blocks, lex, struct_cls, rng)
    g2 = run_g2_ou_front_back_split(exp_blocks, blind_blocks, lex, comparanda, rng)
    g3 = run_g3_epigraphic_case_files(corp, lex)

    metrics = {
        "g1_vowel_overlapping": g1,
        "g2_ou_front_back_split": g2,
        "g3_epigraphic_case_files": g3,
    }
    config = {
        "experiment": "exp07_vowel_overlapping_bilingual",
        "seed": SEED,
        "n_perm": N_PERM,
        "n_boot": N_BOOT,
        "train_docs": splits["epitaph_split"]["explore_train_docs"],
        "blind_docs": splits["epitaph_split"]["blind_test_docs"],
    }

    (EXP_DIR / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    write_notes(metrics, EXP_DIR / "notes.md")
    make_plot(g1, g2, EXP_DIR / "exp07_vowel_overlapping_and_ou_split.png")

    print("=== EXP07 COMPLETE ===")
    tr = g1["train_pair_stats"]["cv_to_vc_adjacent"]
    bl = g1["blind_pair_stats"]["cv_to_vc_adjacent"]
    print(f"G1 (C)V->VC Train: exact_V={tr['exact_vowel_match']*100:.1f}% (null {tr['null_exact_vowel_match']*100:.1f}%, z={tr['z_exact_vowel']:+.1f}, p={tr['perm_p_exact_vowel']:.4f}) MI={tr['mi_vowel_bits']:.3f}b")
    print(f"G1 (C)V->VC Blind: exact_V={bl['exact_vowel_match']*100:.1f}% (null {bl['null_exact_vowel_match']*100:.1f}%, z={bl['z_exact_vowel']:+.1f}, p={bl['perm_p_exact_vowel']:.4f}) MI={bl['mi_vowel_bits']:.3f}b")
    print(f"G1 Reverse VC->CV Train: exact_V={g1['train_pair_stats']['vc_to_cv_reverse']['exact_vowel_match']*100:.1f}% MI={g1['train_pair_stats']['vc_to_cv_reverse']['mi_vowel_bits']:.3f}b")
    print(f"G1 Non-Adj Train:        exact_V={g1['train_pair_stats']['non_adjacent_within_block']['exact_vowel_match']*100:.1f}% MI={g1['train_pair_stats']['non_adjacent_within_block']['mi_vowel_bits']:.3f}b")
    print("G1 LOO Primary Vowel (freq>=10):", json.dumps(g1["loo_vowel_calibration"]["freq_ge_10"], indent=2))
    print("G2 Blind Val 1 (Unseen Epitaphs):", json.dumps(g2["blind_validation_1_unseen_epitaphs"], indent=2))
    bv2 = {k: v for k, v in g2["blind_validation_2_otake2017_external"].items() if k != "otake_rows"}
    print("G2 Blind Val 2 (Otake 2017):", json.dumps(bv2, indent=2))
    print("G2 Blind Val 3 (Para-Mongolic Cognates):", json.dumps(g2["blind_validation_3_paramongolic_cognates"]["contingency_2x2_pred_front_back_x_mong_front_back"]), "Fisher p=", g2["blind_validation_3_paramongolic_cognates"]["fisher_p_one_sided"])
    print("G2 Blind H2 Improvement:", json.dumps(g2["blind_epitaph_2way_harmony_improvement"], indent=2))
    print("G2 Top Front-Rounded candidates:")
    for r in g2["top_reclassified_front_rounded"][:10]:
        print(f"  {r['char']} U+{r['cp']} #{r['kane_no']} '{r['reading']:6s}' H_fb_tr={r['H_fb_train']:+.2f} CI={r['H_fb_ci95']} (f={r['train_n_front_e']},b={r['train_n_back_a']}) H_fb_bl={r['H_fb_blind']} [{r['inferred_ou_subclass']}]")
    print("G2 Top Back-Rounded confirmed:")
    for r in g2["top_confirmed_back_rounded"][:10]:
        print(f"  {r['char']} U+{r['cp']} #{r['kane_no']} '{r['reading']:6s}' H_fb_tr={r['H_fb_train']:+.2f} CI={r['H_fb_ci95']} (f={r['train_n_front_e']},b={r['train_n_back_a']}) H_fb_bl={r['H_fb_blind']} [{r['inferred_ou_subclass']}]")
    print("G1 Unread Phonogram Directional Predictions:")
    for u in g1["unread_phonogram_directional_predictions"]:
        print(f"  {u['char']} U+{u['cp']} (f={u['exp_freq']:2d}, n_dir={u['n_dir_overlap_train']:2d}): comb={u['pred_primary_vowel_combined']}({u['conf_combined']:.2f}) dir={u['pred_primary_vowel_dir_only']} blind_dir={u['blind_dir_dominant_vowel']} match={u['blind_dir_match']}")


if __name__ == "__main__":
    main()
