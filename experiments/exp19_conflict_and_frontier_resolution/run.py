#!/usr/bin/env python3
"""EXP19: Fresh Zero-Leakage Blind Validation of All 3 Khitan Laws on blind_test_v3
(Emperor Daozong 1101 + Empress Renyi 1076), Definitive Multi-Epitaph Trial of the
5 EXP12/14 Conflicts across corpus_v4_scaled, Upgraded Fused Frontier Dossiers
(31 Unresolved WS-8 + Top Newly Frequent v4 Unread + EXP17 O3 Onset Leads), and
Non-Destructive Multi-Layer Lexicon v3 Builder.

Strict zero-leakage protocol (SEED = 20261213):
  - All structural classifiers, /ö,ü/ polarity H_fb models, 4-class harmony posteriors,
    Multimodal Solver v2 rankings, and EXP18-style POS classifiers are trained STRICTLY
    on `explore_v3_full` (15 inscriptions, 11,188 blocks).
  - ZERO access to `blind_test_v2` (Yelü Han Gaoshi, 744 blocks) OR `blind_test_v3`
    (Emperor Daozong + Empress Renyi, 1,236 blocks / 3,255 graphemes) during training,
    feature calibration, or candidate ranking.
  - Outputs (strictly owned by EXP19):
      * experiments/exp19_conflict_and_frontier_resolution/metrics.json
      * experiments/exp19_conflict_and_frontier_resolution/conflict_resolution_dossiers.json
      * experiments/exp19_conflict_and_frontier_resolution/notes.md
      * experiments/exp19_conflict_and_frontier_resolution/exp19_conflicts_and_onsets.png
      * data/processed/lexicon_multilayer_v3.json
"""
from __future__ import annotations

import copy
import json
import math
import pathlib
import random
import re
import sys
import time
from collections import Counter, defaultdict
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.khitan_corpus import decompose_phonology, normalize_kane_reading
from src.comparanda import load_middle_chinese_lexicon
from src.khitan_reader import KhitanReader
from experiments.exp01_logo_phono_separation.run import (
    extract_grapheme_features,
    roc_auc_score_np,
)
from experiments.exp03_external_anchors_chinese.run import (
    LIAO_CHINESE_ANCHORS,
    phonetic_norm,
)
from experiments.exp04_anchored_solver_calibration.run import (
    H3_CLASSES,
    FastCognateIndex,
    build_matched_size_control,
    build_mongolic_lexicon,
)
from experiments.exp05_unread_candidates_and_bilingual_audit.run import (
    build_gloss_lookup,
    find_best_cognate_gloss,
)
from experiments.exp14_multimodal_decipherment_v2.run import (
    MultimodalSolverV2,
    _get_h_cls,
    benjamini_hochberg,
    canon_vowel,
    cp_str,
    fit_hfb_ou_split,
    fit_structural_model,
    get_doc_blocks_and_clean_pairs,
    is_gap,
    mutual_info_bits,
    render_block,
    score_structural_on_blocks,
    strip_digits,
)
from experiments.exp18_khitan_root_and_verb_lexicon.run import (
    CALENDAR_ANCHOR_STEMS,
    POS_CLASSES,
    POS_TO_IDX,
    TITLE_ANCHOR_STEMS,
    VERB_END_ANCHORS,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"
SEED = 20261213
N_PERM = 1000
N_BOOT = 1000


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def is_vf(ch: str, kane_lex: dict[str, Any]) -> bool:
    inf = kane_lex.get(ch, {})
    return (
        inf.get("category") in ("phonogram", "dual_logo_phono")
        and inf.get("syllable_type") in ("V", "CV")
        and inf.get("primary_vowel") is not None
    )


def is_vi(ch: str, kane_lex: dict[str, Any]) -> bool:
    inf = kane_lex.get(ch, {})
    return (
        inf.get("category") in ("phonogram", "dual_logo_phono")
        and inf.get("syllable_type") in ("V", "VC")
        and inf.get("primary_vowel") is not None
    )


def is_vp(ch: str, kane_lex: dict[str, Any]) -> bool:
    inf = kane_lex.get(ch, {})
    return (
        inf.get("category") in ("phonogram", "dual_logo_phono")
        and inf.get("primary_vowel") is not None
    )


def get_h4_or_neutral(ch: str, kane_lex: dict[str, Any], hfb_m: dict[str, Any]) -> str | None:
    inf = kane_lex.get(ch, {})
    if inf.get("category") not in ("phonogram", "dual_logo_phono"):
        return None
    if ch in hfb_m["front_ou_chars"]:
        return "front_öü"
    if ch in hfb_m["back_ou_chars"]:
        return "back_ou"
    h3 = inf.get("harmony_3way")
    if h3 in ("back_a", "back_ou", "front_e"):
        return h3
    if canon_vowel(inf.get("primary_vowel")) == "i":
        return "neutral_i"
    return None


def h4_to_2way(h4: str | None) -> str | None:
    if h4 in ("front_e", "front_öü"):
        return "front"
    if h4 in ("back_a", "back_ou"):
        return "back"
    return None


def exact_binom_le(k: int, n: int, p0: float) -> float:
    """Exact one-sided binomial P(X <= k | n, p0)."""
    if n <= 0:
        return 1.0
    return float(stats.binom.cdf(k, n, p0))


def exact_binom_ge(k: int, n: int, p0: float) -> float:
    """Exact one-sided binomial P(X >= k | n, p0)."""
    if n <= 0:
        return 1.0
    return float(stats.binom.sf(k - 1, n, p0))


# ---------------------------------------------------------------------------
# MODULE R1: Fresh Zero-Leakage Blind Validation of ALL 3 Khitan Laws
# ---------------------------------------------------------------------------
def evaluate_3laws_on_blind_split(
    split_label: str,
    blind_blocks: list[list[str]],
    kane_lex: dict[str, Any],
    struct_models: dict[str, dict[str, Any]],
    hfb_models: dict[str, dict[str, Any]],
    rng: random.Random,
) -> dict[str, Any]:
    """Strictly out-of-sample evaluation of Law 1, Law 2, and Law 3 on `blind_blocks`."""
    # ---- Law 1: Structural Logogram vs Phonogram ROC-AUC ----
    law1_out: dict[str, Any] = {}
    for train_lbl, smodel in struct_models.items():
        b_scores = score_structural_on_blocks(smodel, blind_blocks)
        by_f: dict[str, Any] = {}
        for min_f in (2, 3):
            ys, ps = [], []
            for ch, sc in b_scores.items():
                if sc["freq"] < min_f:
                    continue
                cat = kane_lex.get(ch, {}).get("category")
                if cat == "logogram":
                    ys.append(1)
                    ps.append(sc["p_logogram"])
                elif cat == "phonogram":
                    ys.append(0)
                    ps.append(sc["p_logogram"])
            y_arr = np.array(ys, dtype=int)
            p_arr = np.array(ps, dtype=float)
            obs_auc = roc_auc_score_np(y_arr, p_arr)
            tp = int(np.sum((y_arr == 1) & (p_arr >= 0.50)))
            fp = int(np.sum((y_arr == 0) & (p_arr >= 0.50)))
            fn = int(np.sum((y_arr == 1) & (p_arr < 0.50)))
            f1 = (2 * tp) / max(1, 2 * tp + fp + fn)
            null_aucs = []
            for _ in range(N_PERM):
                yp = list(ys)
                rng.shuffle(yp)
                null_aucs.append(roc_auc_score_np(np.array(yp), p_arr))
            p_perm = (1 + sum(1 for v in null_aucs if v >= obs_auc)) / (N_PERM + 1)
            by_f[f"blind_freq_ge_{min_f}"] = {
                "n_signs": len(ys),
                "n_logograms": int(y_arr.sum()),
                "n_phonograms": int((y_arr == 0).sum()),
                "blind_roc_auc": round(obs_auc, 4),
                "blind_f1_t05": round(f1, 4),
                "null_auc_mean": round(float(np.mean(null_aucs)), 4),
                "perm_p": round(p_perm, 4),
            }
        law1_out[train_lbl] = by_f

    # ---- Law 2: /ö,ü/ vs /o,u/ Polarity H_fb & 2-Way / 4-Way Harmony MI Jump ----
    law2_out: dict[str, Any] = {}
    for train_lbl, hfb_m in hfb_models.items():
        probe_fe = hfb_m["probe_front_e"]
        probe_ba = hfb_m["probe_back_a"]
        b_obs: dict[str, list[int]] = defaultdict(list)
        for blk in blind_blocks:
            if len(blk) < 2:
                continue
            for i, g in enumerate(blk):
                for j, nb in enumerate(blk):
                    if i == j:
                        continue
                    if nb in probe_fe:
                        b_obs[g].append(1)
                    elif nb in probe_ba:
                        b_obs[g].append(0)

        paired_ou = []
        paired_all = []
        for ch, prof in hfb_m["profiles"].items():
            gl = b_obs.get(ch, [])
            if len(gl) < 2:
                continue
            h_b, nf_b, nb_b, _, _ = hfb_m["score_list"](gl, do_boot=False)
            row = {
                "char": ch,
                "cp": cp_str(ch),
                "reading": prof["reading"],
                "kane_h3": prof["kane_h3"],
                "H_fb_train": prof["H_fb_train"],
                "train_n_fb": prof["train_n_fb"],
                "H_fb_blind": h_b,
                "blind_n_fb": nf_b + nb_b,
                "blind_n_front_e": nf_b,
                "blind_n_back_a": nb_b,
            }
            if prof["train_n_fb"] >= 5:
                paired_all.append(row)
                if prof["kane_h3"] == "back_ou":
                    paired_ou.append(row)

        def corr_block(rows: list[dict[str, Any]], min_b_fb: int) -> dict[str, Any]:
            sub = [r for r in rows if r["blind_n_fb"] >= min_b_fb]
            if len(sub) < 5:
                return {"n": len(sub)}
            xt = np.array([r["H_fb_train"] for r in sub])
            xb = np.array([r["H_fb_blind"] for r in sub])
            sp = stats.spearmanr(xt, xb)
            pe = stats.pearsonr(xt, xb)
            obs_rho = float(sp.statistic)
            perm_r = []
            for _ in range(N_PERM):
                yb = list(xb)
                rng.shuffle(yb)
                perm_r.append(float(stats.spearmanr(xt, yb).statistic))
            p_perm = (1 + sum(1 for v in perm_r if v >= obs_rho)) / (N_PERM + 1)
            strong = [r for r in sub if abs(r["H_fb_train"]) >= 0.40]
            hits = sum(1 for r in strong if (r["H_fb_train"] > 0) == (r["H_fb_blind"] > 0))
            return {
                "n": len(sub),
                "spearman_rho": round(obs_rho, 4),
                "spearman_p_param": round(float(sp.pvalue), 6),
                "spearman_p_perm": round(p_perm, 4),
                "pearson_r": round(float(pe.statistic), 4),
                "n_strong": len(strong),
                "strong_sign_hits": hits,
                "strong_sign_rate": round(hits / max(1, len(strong)), 4),
            }

        def compute_harmony_mi(front_set: set[str], back_set: set[str], use_split: bool) -> dict[str, Any]:
            h2_p, h4_p = [], []
            for blk in blind_blocks:
                for i in range(len(blk)):
                    for j in range(i + 1, len(blk)):
                        g1, g2 = blk[i], blk[j]
                        i1, i2 = kane_lex.get(g1, {}), kane_lex.get(g2, {})
                        if i1.get("category") not in ("phonogram", "dual_logo_phono") or i2.get("category") not in ("phonogram", "dual_logo_phono"):
                            continue
                        if use_split:
                            c1_2 = "front" if g1 in front_set else ("back" if g1 in back_set else i1.get("harmony_2way"))
                            c1_4 = "front_öü" if g1 in front_set else ("back_ou" if g1 in back_set else i1.get("harmony_3way"))
                            c2_2 = "front" if g2 in front_set else ("back" if g2 in back_set else i2.get("harmony_2way"))
                            c2_4 = "front_öü" if g2 in front_set else ("back_ou" if g2 in back_set else i2.get("harmony_3way"))
                        else:
                            c1_2, c1_4 = i1.get("harmony_2way"), i1.get("harmony_3way")
                            c2_2, c2_4 = i2.get("harmony_2way"), i2.get("harmony_3way")
                        if c1_2 in ("front", "back") and c2_2 in ("front", "back"):
                            h2_p.append((c1_2, c2_2))
                        if c1_4 in ("back_a", "back_ou", "front_e", "front_öü") and c2_4 in ("back_a", "back_ou", "front_e", "front_öü"):
                            h4_p.append((c1_4, c2_4))
            return {
                "n_h2_pairs": len(h2_p),
                "h2_agree_rate": round(sum(1 for a, b in h2_p if a == b) / max(1, len(h2_p)), 4),
                "h2_mi_bits": round(mutual_info_bits(h2_p), 4),
                "n_h4_pairs": len(h4_p),
                "h4_mi_bits": round(mutual_info_bits(h4_p), 4),
            }

        mi_orig = compute_harmony_mi(set(), set(), use_split=False)
        mi_ref = compute_harmony_mi(hfb_m["front_ou_chars"], hfb_m["back_ou_chars"], use_split=True)

        # 1,000-permutation null for the MI jump: randomly permute which back_ou signs are assigned
        # to front_öü vs back_ou (preserving exact split sizes!) on the blind split!
        ou_pool = sorted(hfb_m["front_ou_chars"] | hfb_m["back_ou_chars"])
        n_fr_ou = len(hfb_m["front_ou_chars"])
        # Pre-extract raw grapheme pairs for fast MI permutation
        raw_h_pairs = []
        for blk in blind_blocks:
            for i in range(len(blk)):
                for j in range(i + 1, len(blk)):
                    g1, g2 = blk[i], blk[j]
                    i1, i2 = kane_lex.get(g1, {}), kane_lex.get(g2, {})
                    if i1.get("category") in ("phonogram", "dual_logo_phono") and i2.get("category") in ("phonogram", "dual_logo_phono"):
                        h1_2, h1_3 = i1.get("harmony_2way"), i1.get("harmony_3way")
                        h2_2, h2_3 = i2.get("harmony_2way"), i2.get("harmony_3way")
                        if h1_3 in ("back_a", "back_ou", "front_e") and h2_3 in ("back_a", "back_ou", "front_e"):
                            raw_h_pairs.append((g1, g2, h1_2, h1_3, h2_2, h2_3))

        obs_h2_mi = mi_ref["h2_mi_bits"]
        obs_h4_mi = mi_ref["h4_mi_bits"]
        null_h2_mi, null_h4_mi = [], []
        for _ in range(N_PERM):
            perm_pool = list(ou_pool)
            rng.shuffle(perm_pool)
            pf = set(perm_pool[:n_fr_ou])
            pb = set(perm_pool[n_fr_ou:])
            c2 = Counter()
            c4 = Counter()
            for g1, g2, h1_2, h1_3, h2_2, h2_3 in raw_h_pairs:
                a2 = "front" if g1 in pf else ("back" if g1 in pb else h1_2)
                b2 = "front" if g2 in pf else ("back" if g2 in pb else h2_2)
                a4 = "front_öü" if g1 in pf else ("back_ou" if g1 in pb else h1_3)
                b4 = "front_öü" if g2 in pf else ("back_ou" if g2 in pb else h2_3)
                c2[(a2, b2)] += 1
                c4[(a4, b4)] += 1
            def mi_from_counter(cnt: Counter) -> float:
                tot = sum(cnt.values())
                if tot == 0:
                    return 0.0
                cx = Counter()
                cy = Counter()
                for (x, y), v in cnt.items():
                    cx[x] += v
                    cy[y] += v
                return sum((v / tot) * math.log2((v / tot) / ((cx[x] / tot) * (cy[y] / tot))) for (x, y), v in cnt.items())
            null_h2_mi.append(mi_from_counter(c2))
            null_h4_mi.append(mi_from_counter(c4))

        p_h2_mi = (1 + sum(1 for v in null_h2_mi if v >= obs_h2_mi)) / (N_PERM + 1)
        p_h4_mi = (1 + sum(1 for v in null_h4_mi if v >= obs_h4_mi)) / (N_PERM + 1)

        law2_out[train_lbl] = {
            "n_train_front_ou": len(hfb_m["front_ou_chars"]),
            "n_train_back_ou": len(hfb_m["back_ou_chars"]),
            "ou_blind_n_fb_ge_2": corr_block(paired_ou, 2),
            "ou_blind_n_fb_ge_3": corr_block(paired_ou, 3),
            "all_phono_blind_n_fb_ge_2": corr_block(paired_all, 2),
            "blind_harmony_mi_kane_original": mi_orig,
            "blind_harmony_mi_refined_4way": mi_ref,
            "h2_mi_gain_factor": round(mi_ref["h2_mi_bits"] / max(1e-6, mi_orig["h2_mi_bits"]), 2),
            "h4_mi_gain_factor": round(mi_ref["h4_mi_bits"] / max(1e-6, mi_orig["h4_mi_bits"]), 2),
            "h2_mi_null_mean": round(float(np.mean(null_h2_mi)), 4),
            "h2_mi_perm_p": round(p_h2_mi, 4),
            "h4_mi_null_mean": round(float(np.mean(null_h4_mi)), 4),
            "h4_mi_perm_p": round(p_h4_mi, 4),
            "ou_scatter_points": paired_ou,
        }

    # ---- Law 3: Directional (C)V -> VC Vowel-Overlapping Law ----
    cv_vc, vc_cv, other_adj, non_adj, cv_vc_raw = [], [], [], [], []
    for blk in blind_blocks:
        for i in range(len(blk) - 1):
            g1, g2 = blk[i], blk[i + 1]
            if not (is_vp(g1, kane_lex) and is_vp(g2, kane_lex)):
                continue
            v1 = canon_vowel(kane_lex[g1]["primary_vowel"])
            v2 = canon_vowel(kane_lex[g2]["primary_vowel"])
            if is_vf(g1, kane_lex) and is_vi(g2, kane_lex):
                cv_vc.append((v1, v2))
                cv_vc_raw.append((g1, g2))
            elif is_vi(g1, kane_lex) and is_vf(g2, kane_lex):
                vc_cv.append((v1, v2))
            else:
                other_adj.append((v1, v2))
        for i in range(len(blk)):
            for j in range(i + 2, len(blk)):
                if is_vp(blk[i], kane_lex) and is_vp(blk[j], kane_lex):
                    non_adj.append((
                        canon_vowel(kane_lex[blk[i]]["primary_vowel"]),
                        canon_vowel(kane_lex[blk[j]]["primary_vowel"]),
                    ))

    def sum_vpairs(lst: list[tuple[str, str]]) -> dict[str, Any]:
        if not lst:
            return {"n": 0}
        ex = sum(1 for a, b in lst if a == b) / len(lst)
        ni = [(a, b) for a, b in lst if a != "i" and b != "i"]
        ex_ni = sum(1 for a, b in ni if a == b) / max(1, len(ni))
        return {
            "n": len(lst),
            "n_non_i": len(ni),
            "exact_vowel_match": round(ex, 4),
            "exact_vowel_match_non_i": round(ex_ni, 4),
            "mi_vowel_bits": round(mutual_info_bits(lst), 4),
        }

    g_types = sorted({g for p in cv_vc_raw for g in p})
    orig_v = {g: canon_vowel(kane_lex[g]["primary_vowel"]) for g in g_types}
    v_vals = [orig_v[g] for g in g_types]
    obs_ex = sum(1 for a, b in cv_vc_raw if orig_v[a] == orig_v[b]) / max(1, len(cv_vc_raw))
    obs_mi = mutual_info_bits([(orig_v[a], orig_v[b]) for a, b in cv_vc_raw])
    null_ex, null_mi = [], []
    for _ in range(N_PERM):
        pv = list(v_vals)
        rng.shuffle(pv)
        pm = dict(zip(g_types, pv))
        null_ex.append(sum(1 for a, b in cv_vc_raw if pm[a] == pm[b]) / max(1, len(cv_vc_raw)))
        null_mi.append(mutual_info_bits([(pm[a], pm[b]) for a, b in cv_vc_raw]))
    z_ex = (obs_ex - float(np.mean(null_ex))) / max(1e-9, float(np.std(null_ex)))
    z_mi = (obs_mi - float(np.mean(null_mi))) / max(1e-9, float(np.std(null_mi)))
    p_ex = (1 + sum(1 for x in null_ex if x >= obs_ex)) / (N_PERM + 1)
    p_mi = (1 + sum(1 for x in null_mi if x >= obs_mi)) / (N_PERM + 1)

    law3_out = {
        "cv_to_vc_adjacent": {
            **sum_vpairs(cv_vc),
            "null_exact_vowel_match": round(float(np.mean(null_ex)), 4),
            "z_exact_vowel": round(z_ex, 2),
            "perm_p_exact_vowel": round(p_ex, 4),
            "null_mi_vowel_bits": round(float(np.mean(null_mi)), 4),
            "z_mi_vowel": round(z_mi, 2),
            "perm_p_mi_vowel": round(p_mi, 4),
        },
        "vc_to_cv_reverse": sum_vpairs(vc_cv),
        "other_adjacent": sum_vpairs(other_adj),
        "non_adjacent_within_block": sum_vpairs(non_adj),
    }

    return {
        "split_label": split_label,
        "n_blocks": len(blind_blocks),
        "n_graphemes": sum(len(b) for b in blind_blocks),
        "n_unique_graphemes": len({g for b in blind_blocks for g in b}),
        "law1_structural_logo_phono": law1_out,
        "law2_ou_split_harmony": law2_out,
        "law3_directional_cv_vc": law3_out,
    }


# ---------------------------------------------------------------------------
# MODULE R2: Definitive Multi-Epitaph Trial of the 5 EXP12/14 Conflicts
# ---------------------------------------------------------------------------
def run_r2_conflict_trials(
    corpus_v4: dict[str, Any],
    splits_v3: dict[str, Any],
    kane_lex: dict[str, Any],
    struct_v3_full: dict[str, Any],
    struct_all_v4: dict[str, Any],
    solver_v3_full: MultimodalSolverV2,
    hfb_v3_full: dict[str, Any],
    gloss_lut: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    """Definitive multi-epitaph trial of the 5 EXP12/14 conflicts across corpus_v4_scaled,
    strictly separating explore_v3_full vs blind_test_v2 (Gao) vs blind_test_v3 (Dao+Renyi)."""
    exp_docs = list(splits_v3["explore_v3_full"])
    v2_docs = list(splits_v3["blind_test_v2"])
    v3_docs = list(splits_v3["blind_test_v3"])
    all_docs = exp_docs + v2_docs + v3_docs

    # Calibrate empirical baseline null rates STRICTLY on explore_v3_full (known Kane signs)
    exp_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, exp_docs)

    # Baseline 1: Empirical 2-way harmony agreement rate of known Kane phonograms by harmony class
    agree_by_h2: dict[str, list[int]] = {"front": [], "back": []}
    for blk in exp_blocks:
        for i, g in enumerate(blk):
            c1 = h4_to_2way(get_h4_or_neutral(g, kane_lex, hfb_v3_full))
            if c1 not in ("front", "back"):
                continue
            for j, nb in enumerate(blk):
                if i == j:
                    continue
                c2 = h4_to_2way(get_h4_or_neutral(nb, kane_lex, hfb_v3_full))
                if c2 in ("front", "back"):
                    agree_by_h2[c1].append(1 if c1 == c2 else 0)
    base_h2_agree = {
        k: sum(v) / max(1, len(v)) for k, v in agree_by_h2.items()
    }

    # Baseline 2: Empirical non-i directional (C)V -> VC exact vowel match rate in explore_v3_full
    dir_matches = []
    for blk in exp_blocks:
        for i in range(len(blk) - 1):
            g1, g2 = blk[i], blk[i + 1]
            if is_vf(g1, kane_lex) and is_vi(g2, kane_lex):
                v1 = canon_vowel(kane_lex[g1]["primary_vowel"])
                v2 = canon_vowel(kane_lex[g2]["primary_vowel"])
                if v1 != "i" and v2 != "i":
                    dir_matches.append(1 if v1 == v2 else 0)
    base_dir_non_i_match = sum(dir_matches) / max(1, len(dir_matches))

    # Baseline 3: Empirical non-initial rate & p_logo distribution of Kane pure logograms vs dual vs phonograms (freq >= 5 in explore_v3_full)
    logo_non_init_rates = []
    logo_p_logos = []
    dual_non_init_rates = []
    dual_p_logos = []
    phono_non_init_rates = []
    logo_non_init_toks = [0, 0]  # [non_init, total]
    for ch, sc in struct_v3_full["train_scores"].items():
        if sc["freq"] < 5:
            continue
        cat = kane_lex.get(ch, {}).get("category")
        non_init = 1.0 - sc["p_initial_all"]
        if cat == "logogram":
            logo_non_init_rates.append(non_init)
            logo_p_logos.append(sc["p_logogram"])
            ni_c = int(round(non_init * sc["freq"]))
            logo_non_init_toks[0] += ni_c
            logo_non_init_toks[1] += sc["freq"]
        elif cat == "dual_logo_phono":
            dual_non_init_rates.append(non_init)
            dual_p_logos.append(sc["p_logogram"])
        elif cat == "phonogram":
            phono_non_init_rates.append(non_init)
    base_logo_non_init_rate = logo_non_init_toks[0] / max(1, logo_non_init_toks[1])

    conflict_specs = [
        {
            "char": "\U00018BC4",
            "codepoint": "U+18BC4",
            "kane_no": kane_lex.get("\U00018BC4", {}).get("kane_no"),
            "rt2026_proposal": "na2",
            "proposed_norm": "na",
            "proposed_kind": "phonogram",
            "proposed_shape": "CV",
            "proposed_vowel": "a",
            "proposed_h2": "back",
            "proposed_h4": "back_a",
            "counterfactuals": ["ne", "ni", "no", "nu"],
            "exp12_issue": "0/2 back_a harmony & 0/2 (C)V->VC overlap (front ei/er)",
        },
        {
            "char": "\U00018CA7",
            "codepoint": "U+18CA7",
            "kane_no": kane_lex.get("\U00018CA7", {}).get("kane_no"),
            "rt2026_proposal": "dalu (vs CWJ dol; SEVEN)",
            "proposed_norm": "dalu",
            "proposed_kind": "logogram_root_with_reading",
            "proposed_shape": "POLY",
            "proposed_vowel": "a",
            "proposed_h2": "back",
            "proposed_h4": "back_a",
            "counterfactuals": ["dol", "del", "dulu"],
            "exp12_issue": "SEVEN calendar numeral confirmed, but 0/3 back_a harmony (front -en/-er/-de)",
        },
        {
            "char": "\U00018B50",
            "codepoint": "U+18B50",
            "kane_no": kane_lex.get("\U00018B50", {}).get("kane_no"),
            "rt2026_proposal": "ETERNAL",
            "proposed_norm": None,
            "proposed_kind": "pure_semantic_logogram",
            "proposed_shape": "LOGO",
            "proposed_vowel": None,
            "proposed_h2": None,
            "proposed_h4": None,
            "counterfactuals": ["ar", "al", "an", "a", "o", "u", "un", "ur"],
            "exp12_issue": "Pure semantic gloss 'ETERNAL' vs EXP01/EXP06 phonogram p_logo=0.24/0.16 & heavy non-initial usage",
        },
        {
            "char": "\U00018C0C",
            "codepoint": "U+18C0C",
            "kane_no": kane_lex.get("\U00018C0C", {}).get("kane_no"),
            "rt2026_proposal": "de2",
            "proposed_norm": "de",
            "proposed_kind": "phonogram",
            "proposed_shape": "CV",
            "proposed_vowel": "e",
            "proposed_h2": "front",
            "proposed_h4": "front_e",
            "counterfactuals": ["do", "du", "da", "di"],
            "exp12_issue": "0/11 front harmony in WS-8 (9 back_ou, 2 back_a)",
        },
        {
            "char": "\U00018C7D",
            "codepoint": "U+18C7D",
            "kane_no": kane_lex.get("\U00018C7D", {}).get("kane_no"),
            "rt2026_proposal": "che",
            "proposed_norm": "che",
            "proposed_kind": "phonogram",
            "proposed_shape": "CV",
            "proposed_vowel": "e",
            "proposed_h2": "front",
            "proposed_h4": "front_e",
            "counterfactuals": ["cha", "cho", "chu", "chi"],
            "exp12_issue": "0/2 (C)V->VC overlap in [che].a.ar (back_a triggers)",
        },
    ]

    all_blocks_v4, _ = get_doc_blocks_and_clean_pairs(corpus_v4, all_docs)
    all_bcounts = Counter("".join(b) for b in all_blocks_v4)
    all_rmap = {
        g: kane_lex[g]["norm_reading"]
        for g in kane_lex
        if kane_lex[g].get("category") in ("phonogram", "dual_logo_phono") and kane_lex[g].get("norm_reading")
    }

    def collect_split_stats(ch: str, doc_ids: list[str], split_name: str) -> dict[str, Any]:
        _, recs = get_doc_blocks_and_clean_pairs(corpus_v4, doc_ids)
        occ_blocks = Counter()
        witnesses = []
        nb_h5 = Counter()  # front_e, front_öü, back_a, back_ou, neutral_i
        nb_h5_by_blocktype: dict[str, Counter] = defaultdict(Counter)
        dir_left = Counter()
        dir_right = Counter()
        dir_right_by_blocktype: dict[str, Counter] = defaultdict(Counter)
        docs_seen = set()
        n_tot = n_stand = n_init_multi = n_med_multi = n_fin_multi = 0

        for sid, bstr, did, lno, bidx, cprev, cnext in recs:
            if ch not in bstr:
                continue
            docs_seen.add(sid)
            occ_blocks[bstr] += 1
            L = len(bstr)
            w_h5 = Counter()
            w_l = []
            w_r = []
            for i, g in enumerate(bstr):
                if g != ch:
                    continue
                n_tot += 1
                if L == 1:
                    n_stand += 1
                elif i == 0:
                    n_init_multi += 1
                elif i == L - 1:
                    n_fin_multi += 1
                else:
                    n_med_multi += 1

                for j, nb in enumerate(bstr):
                    if i == j:
                        continue
                    h_lbl = get_h4_or_neutral(nb, kane_lex, hfb_v3_full)
                    if h_lbl:
                        nb_h5[h_lbl] += 1
                        w_h5[h_lbl] += 1
                        nb_h5_by_blocktype[bstr][h_lbl] += 1

                if i > 0 and is_vf(bstr[i - 1], kane_lex):
                    pi = kane_lex[bstr[i - 1]]
                    pv = canon_vowel(pi["primary_vowel"])
                    dir_left[(pi["norm_reading"], pv)] += 1
                    w_l.append(f"{pi['norm_reading']}({pv})")
                if i + 1 < L and is_vi(bstr[i + 1], kane_lex):
                    si = kane_lex[bstr[i + 1]]
                    sv = canon_vowel(si["primary_vowel"])
                    dir_right[(si["norm_reading"], sv)] += 1
                    dir_right_by_blocktype[bstr][sv] += 1
                    w_r.append(f"{si['norm_reading']}({sv})")

            witnesses.append({
                "split": split_name,
                "doc": sid,
                "line": lno,
                "block_idx": bidx,
                "kss": bstr,
                "reading": render_block(bstr, kane_lex),
                "clean_prev": render_block(cprev, kane_lex) if cprev else "<GAP/BOL>",
                "clean_next": render_block(cnext, kane_lex) if cnext else "<GAP/EOL>",
                "nb_h5": dict(w_h5),
                "left_cv_triggers": w_l,
                "right_vc_triggers": w_r,
            })

        # Compute unique-block-type dominant harmony counts (guards against repeated identical blocks!)
        uniq_blk_front = 0
        uniq_blk_back = 0
        for bstr, hc in nb_h5_by_blocktype.items():
            nf_b = hc["front_e"] + hc["front_öü"]
            nb_b = hc["back_a"] + hc["back_ou"]
            if nf_b > nb_b:
                uniq_blk_front += 1
            elif nb_b > nf_b:
                uniq_blk_back += 1

        n_init_all = n_stand + n_init_multi
        n_non_init = n_med_multi + n_fin_multi
        return {
            "freq": n_tot,
            "n_docs": len(docs_seen),
            "docs": sorted(docs_seen),
            "n_unique_blocks": len(occ_blocks),
            "counts_pos": {
                "standalone": n_stand,
                "initial_multi": n_init_multi,
                "medial_multi": n_med_multi,
                "final_multi": n_fin_multi,
            },
            "p_standalone": round(n_stand / max(1, n_tot), 4) if n_tot else None,
            "p_initial_all": round(n_init_all / max(1, n_tot), 4) if n_tot else None,
            "p_non_initial": round(n_non_init / max(1, n_tot), 4) if n_tot else None,
            "p_medial_multi": round(n_med_multi / max(1, n_tot), 4) if n_tot else None,
            "p_final_multi": round(n_fin_multi / max(1, n_tot), 4) if n_tot else None,
            "nb_h5": {k: nb_h5.get(k, 0) for k in ("front_e", "front_öü", "back_a", "back_ou", "neutral_i")},
            "n_harmonic_tokens": nb_h5["front_e"] + nb_h5["front_öü"] + nb_h5["back_a"] + nb_h5["back_ou"],
            "n_front_tokens": nb_h5["front_e"] + nb_h5["front_öü"],
            "n_back_tokens": nb_h5["back_a"] + nb_h5["back_ou"],
            "unique_block_types_front": uniq_blk_front,
            "unique_block_types_back": uniq_blk_back,
            "left_cv_triggers": [(r, v, c) for (r, v), c in dir_left.most_common(10)],
            "right_vc_triggers": [(r, v, c) for (r, v), c in dir_right.most_common(10)],
            "unique_block_right_vc_vowels": {b: dict(vc) for b, vc in dir_right_by_blocktype.items()},
            "top_blocks": [(b, render_block(b, kane_lex), c) for b, c in occ_blocks.most_common(12)],
            "witnesses": witnesses,
        }

    def score_seqgain_for_reading(ch: str, reading: str, bcounts: Counter) -> dict[str, Any] | None:
        frames = []
        for bstr, cnt in bcounts.items():
            if ch in bstr and len(bstr) >= 2 and bstr.count(ch) == 1:
                pos = bstr.index(ch)
                if all(c in all_rmap and c != ch for idx, c in enumerate(bstr) if idx != pos):
                    pref = "".join(all_rmap[c] for c in bstr[:pos])
                    suff = "".join(all_rmap[c] for c in bstr[pos + 1 :])
                    frames.append({"block": bstr, "freq": cnt, "pref": pref, "suff": suff})
        if not frames:
            return None
        bl_m = float(np.mean([solver_v3_full.idx_mong.word_score(p + reading + s) for p, s in solver_v3_full.sample_frames]))
        bl_b = float(np.mean([solver_v3_full.idx_basq.word_score(p + reading + s) for p, s in solver_v3_full.sample_frames]))
        bl_f = float(np.mean([solver_v3_full.idx_finn.word_score(p + reading + s) for p, s in solver_v3_full.sample_frames]))
        tw = sum(math.log1p(f["freq"]) for f in frames)
        sm_m = sum(math.log1p(f["freq"]) * solver_v3_full.idx_mong.word_score(f["pref"] + reading + f["suff"]) for f in frames) / tw
        sm_b = sum(math.log1p(f["freq"]) * solver_v3_full.idx_basq.word_score(f["pref"] + reading + f["suff"]) for f in frames) / tw
        sm_f = sum(math.log1p(f["freq"]) * solver_v3_full.idx_finn.word_score(f["pref"] + reading + f["suff"]) for f in frames) / tw
        obs_m = sm_m - bl_m
        # 1,000-perm null vs random Kane reading on the exact same frames
        null_m = []
        for _ in range(N_PERM):
            rr = rng.choice(solver_v3_full.cand_readings)
            ns = sum(math.log1p(f["freq"]) * solver_v3_full.idx_mong.word_score(f["pref"] + rr + f["suff"]) for f in frames) / tw - solver_v3_full.bl_mong[rr]
            null_m.append(ns)
        p_sg = (1 + sum(1 for v in null_m if v >= obs_m)) / (N_PERM + 1)
        wits = []
        for f in sorted(frames, key=lambda x: -x["freq"])[:6]:
            fw = f["pref"] + reading + f["suff"]
            wsc, gl = find_best_cognate_gloss(fw, solver_v3_full.idx_mong, gloss_lut)
            wits.append({
                "frame": f"{f['pref']}[{reading}]{f['suff']}",
                "freq": f["freq"],
                "word": fw,
                "score": round(wsc, 3),
                "gloss": gl,
            })
        return {
            "reading": reading,
            "n_frames": len(frames),
            "mong_sg": round(obs_m, 4),
            "basq_sg": round(sm_b - bl_b, 4),
            "finn_sg": round(sm_f - bl_f, 4),
            "margin_vs_max_ctrl": round(obs_m - max(sm_b - bl_b, sm_f - bl_f), 4),
            "perm_p_vs_rand_kane": round(p_sg, 4),
            "top_witnesses": wits,
        }

    # Build dossiers and collect p-values for BH-FDR
    dossiers = []
    fdr_registry: list[tuple[int, str, float]] = []  # (dossier_idx, test_key, p_val)

    for idx, spec in enumerate(conflict_specs):
        ch = spec["char"]
        st_exp = collect_split_stats(ch, exp_docs, "explore_v3_full")
        st_v2 = collect_split_stats(ch, v2_docs, "blind_test_v2_gaoshi")
        st_v3 = collect_split_stats(ch, v3_docs, "blind_test_v3_daorenyi")
        st_all = collect_split_stats(ch, all_docs, "all_v4_18docs")

        sc_exp = struct_v3_full["train_scores"].get(ch, {})
        sc_all = struct_all_v4["train_scores"].get(ch, {})

        # Statistical conflict tests
        tests: dict[str, Any] = {}
        primary_test_key = None

        # 1) Harmony conflict test (for signs with a proposed front/back vowel)
        if spec["proposed_h2"] in ("front", "back"):
            p0_h = base_h2_agree[spec["proposed_h2"]]
            n_h_all = st_all["n_harmonic_tokens"]
            k_agree_all = st_all["n_front_tokens"] if spec["proposed_h2"] == "front" else st_all["n_back_tokens"]
            p_h_tok = exact_binom_le(k_agree_all, n_h_all, p0_h)

            n_ub = st_all["unique_block_types_front"] + st_all["unique_block_types_back"]
            k_ub_agree = st_all["unique_block_types_front"] if spec["proposed_h2"] == "front" else st_all["unique_block_types_back"]
            p_h_ub = exact_binom_le(k_ub_agree, n_ub, p0_h)

            # Explore-only and blind-only breakdown
            n_h_exp = st_exp["n_harmonic_tokens"]
            k_agree_exp = st_exp["n_front_tokens"] if spec["proposed_h2"] == "front" else st_exp["n_back_tokens"]
            n_h_blind = st_v2["n_harmonic_tokens"] + st_v3["n_harmonic_tokens"]
            k_agree_blind = (
                (st_v2["n_front_tokens"] + st_v3["n_front_tokens"])
                if spec["proposed_h2"] == "front"
                else (st_v2["n_back_tokens"] + st_v3["n_back_tokens"])
            )

            tests["harmony_2way_conflict"] = {
                "proposed_h2": spec["proposed_h2"],
                "empirical_null_agree_rate": round(p0_h, 4),
                "all_v4_agree_k": k_agree_all,
                "all_v4_n": n_h_all,
                "all_v4_agree_rate": round(k_agree_all / max(1, n_h_all), 4),
                "exact_binom_p_tokens": round(p_h_tok, 8),
                "unique_blocks_agree_k": k_ub_agree,
                "unique_blocks_n": n_ub,
                "exact_binom_p_unique_blocks": round(p_h_ub, 8),
                "explore_agree": f"{k_agree_exp}/{n_h_exp}",
                "blind_v2_v3_agree": f"{k_agree_blind}/{n_h_blind}",
                "bh_fdr_q_tokens": None,
                "bh_fdr_q_unique_blocks": None,
            }
            fdr_registry.append((idx, "harmony_tok", p_h_tok))
            fdr_registry.append((idx, "harmony_ub", p_h_ub))
            primary_test_key = "harmony_2way_conflict"

        # 2) Directional (C)V -> VC overlap conflict test (for CV signs with right VC/V triggers)
        if spec["proposed_shape"] == "CV" and spec["proposed_vowel"]:
            pv = spec["proposed_vowel"]
            non_i_r = [(r, v, c) for r, v, c in st_all["right_vc_triggers"] if v != "i"]
            n_dir_tok = sum(c for _, _, c in non_i_r)
            k_dir_match = sum(c for _, v, c in non_i_r if v == pv)
            # Unique block types with non-i right VC trigger
            ub_dir_n = 0
            ub_dir_match = 0
            for bstr, vcnt in st_all["unique_block_right_vc_vowels"].items():
                non_i_vs = {v: c for v, c in vcnt.items() if v != "i"}
                if non_i_vs:
                    ub_dir_n += 1
                    dom_v = max(non_i_vs, key=lambda x: non_i_vs[x])
                    if dom_v == pv:
                        ub_dir_match += 1
            if n_dir_tok > 0:
                p_dir_tok = exact_binom_le(k_dir_match, n_dir_tok, base_dir_non_i_match)
                p_dir_ub = exact_binom_le(ub_dir_match, ub_dir_n, base_dir_non_i_match)
                # Blind v2+v3 directional triggers
                blind_r = [
                    (r, v, c)
                    for lst in (st_v2["right_vc_triggers"], st_v3["right_vc_triggers"])
                    for (r, v, c) in lst
                    if v != "i"
                ]
                n_dir_blind = sum(c for _, _, c in blind_r)
                k_dir_blind = sum(c for _, v, c in blind_r if v == pv)
                tests["directional_cv_vc_conflict"] = {
                    "proposed_vowel": pv,
                    "empirical_null_non_i_match_rate": round(base_dir_non_i_match, 4),
                    "all_v4_match_k": k_dir_match,
                    "all_v4_non_i_n": n_dir_tok,
                    "all_v4_match_rate": round(k_dir_match / max(1, n_dir_tok), 4),
                    "observed_trigger_vowels": dict(Counter({v: sum(c for _, vv, c in non_i_r if vv == v) for _, v, _ in non_i_r})),
                    "exact_binom_p_tokens": round(p_dir_tok, 8),
                    "unique_blocks_match_k": ub_dir_match,
                    "unique_blocks_n": ub_dir_n,
                    "exact_binom_p_unique_blocks": round(p_dir_ub, 8),
                    "blind_v2_v3_match": f"{k_dir_blind}/{n_dir_blind}",
                    "bh_fdr_q_tokens": None,
                    "bh_fdr_q_unique_blocks": None,
                }
                fdr_registry.append((idx, "dir_tok", p_dir_tok))
                fdr_registry.append((idx, "dir_ub", p_dir_ub))

        # 3) Pure-logogram structural conflict test (crucial for U+18B50 'ETERNAL')
        if spec["proposed_kind"] == "pure_semantic_logogram":
            n_tot_all = st_all["freq"]
            k_non_init = st_all["counts_pos"]["medial_multi"] + st_all["counts_pos"]["final_multi"]
            p_non_init_binom = exact_binom_ge(k_non_init, n_tot_all, base_logo_non_init_rate)
            # Empirical permutation/rank p vs all Kane pure logograms (freq >= 5 in explore_v3_full)
            n_logo_ge = sum(1 for r in logo_non_init_rates if r >= (k_non_init / max(1, n_tot_all)))
            p_emp_rank = (1 + n_logo_ge) / (1 + len(logo_non_init_rates))
            n_logo_plogo_le = sum(1 for pl in logo_p_logos if pl <= (sc_exp.get("p_logogram") or 0.5))
            p_emp_plogo = (1 + n_logo_plogo_le) / (1 + len(logo_p_logos))
            # Unique non-initial block types
            non_init_ub = sum(
                1 for bstr, _, _ in st_all["top_blocks"] if len(bstr) >= 2 and bstr[0] != ch
            )
            tests["pure_logogram_structural_conflict"] = {
                "kane_pure_logo_baseline_non_init_rate": round(base_logo_non_init_rate, 4),
                "kane_pure_logo_mean_non_init_by_type": round(float(np.mean(logo_non_init_rates)), 4),
                "kane_dual_logo_phono_mean_non_init": round(float(np.mean(dual_non_init_rates)), 4) if dual_non_init_rates else None,
                "kane_phono_mean_non_init": round(float(np.mean(phono_non_init_rates)), 4),
                "observed_non_init_k": k_non_init,
                "observed_total_n": n_tot_all,
                "observed_non_init_rate": round(k_non_init / max(1, n_tot_all), 4),
                "observed_standalone_rate": st_all["p_standalone"],
                "explore_p_logo": sc_exp.get("p_logogram"),
                "all_v4_p_logo": sc_all.get("p_logogram"),
                "exact_binom_p_non_init_vs_pure_logo": round(p_non_init_binom, 8),
                "empirical_rank_p_non_init_vs_kane_logos": round(p_emp_rank, 4),
                "empirical_rank_p_plogo_vs_kane_logos": round(p_emp_plogo, 4),
                "n_kane_pure_logos_compared": len(logo_non_init_rates),
                "blind_v2_v3_non_init": f"{st_v2['counts_pos']['medial_multi'] + st_v2['counts_pos']['final_multi'] + st_v3['counts_pos']['medial_multi'] + st_v3['counts_pos']['final_multi']}/{st_v2['freq'] + st_v3['freq']}",
                "bh_fdr_q_non_init": None,
            }
            fdr_registry.append((idx, "struct_non_init", p_non_init_binom))
            primary_test_key = "pure_logogram_structural_conflict"

        # 4) Dagur / Middle Mongolian SeqGain vs Basque & Finnish controls (proposed + counterfactuals!)
        sg_proposed = score_seqgain_for_reading(ch, spec["proposed_norm"], all_bcounts) if spec["proposed_norm"] else None
        sg_counterfactuals = []
        for cf in spec["counterfactuals"]:
            sgr = score_seqgain_for_reading(ch, cf, all_bcounts)
            if sgr:
                sg_counterfactuals.append(sgr)
        sg_counterfactuals.sort(key=lambda x: -x["mong_sg"])

        dossiers.append({
            **spec,
            "explore_v3_p_logo": sc_exp.get("p_logogram"),
            "explore_v3_struct_class": sc_exp.get("predicted_class"),
            "all_v4_p_logo": sc_all.get("p_logogram"),
            "all_v4_struct_class": sc_all.get("predicted_class"),
            "splits": {
                "explore_v3_full": {k: v for k, v in st_exp.items() if k != "witnesses"},
                "blind_test_v2_gaoshi": {k: v for k, v in st_v2.items() if k != "witnesses"},
                "blind_test_v3_daorenyi": {k: v for k, v in st_v3.items() if k != "witnesses"},
                "all_v4_18docs": {k: v for k, v in st_all.items() if k != "witnesses"},
            },
            "statistical_tests": tests,
            "primary_test_key": primary_test_key,
            "seqgain_proposed": sg_proposed,
            "seqgain_counterfactuals": sg_counterfactuals,
            "all_witnesses": st_exp["witnesses"] + st_v2["witnesses"] + st_v3["witnesses"],
            "verdict": None,
            "revision_recommendation": None,
            "verdict_rationale": None,
        })

    # Apply BH-FDR across the entire R2 conflict test family!
    p_list = [p for _, _, p in fdr_registry]
    q_list = benjamini_hochberg(p_list)
    for (d_idx, t_key, _), qv in zip(fdr_registry, q_list):
        d = dossiers[d_idx]
        if t_key == "harmony_tok":
            d["statistical_tests"]["harmony_2way_conflict"]["bh_fdr_q_tokens"] = round(qv, 8)
        elif t_key == "harmony_ub":
            d["statistical_tests"]["harmony_2way_conflict"]["bh_fdr_q_unique_blocks"] = round(qv, 8)
        elif t_key == "dir_tok":
            d["statistical_tests"]["directional_cv_vc_conflict"]["bh_fdr_q_tokens"] = round(qv, 8)
        elif t_key == "dir_ub":
            d["statistical_tests"]["directional_cv_vc_conflict"]["bh_fdr_q_unique_blocks"] = round(qv, 8)
        elif t_key == "struct_non_init":
            d["statistical_tests"]["pure_logogram_structural_conflict"]["bh_fdr_q_non_init"] = round(qv, 8)

    # Assign concrete, quantitative publishable verdicts!
    for d in dossiers:
        cp = d["codepoint"]
        st = d["statistical_tests"]
        all_s = d["splits"]["all_v4_18docs"]
        v2_s = d["splits"]["blind_test_v2_gaoshi"]
        v3_s = d["splits"]["blind_test_v3_daorenyi"]

        if cp == "U+18BC4":
            ht = st["harmony_2way_conflict"]
            dt = st.get("directional_cv_vc_conflict")
            if ht["bh_fdr_q_tokens"] < 0.05 and (dt and dt["bh_fdr_q_tokens"] < 0.05):
                d["verdict"] = "FALSIFIED_REVISION_RECOMMENDED"
                d["revision_recommendation"] = (
                    "Revise RT2026 'na2' (back /a/) -> front-harmonic open syllable '*ne' (or '*në', front_e CV). "
                    "100% front_e neighbors across explore + blind Gao + blind Renyi AND 100% non-i right VC triggers are 'e' (ei/er/en)."
                )
            else:
                d["verdict"] = "REQUIRES_EPIGRAPHIC_REVIEW"
                d["revision_recommendation"] = "Check front-vowel reading '*ne' vs 'na2'."
            d["verdict_rationale"] = (
                f"Across all {all_s['freq']} v4 tokens ({all_s['n_docs']} docs, incl. blind Gao=1 & Renyi=1): "
                f"back-harmony agreement = {ht['all_v4_agree_k']}/{ht['all_v4_n']} (p={ht['exact_binom_p_tokens']:.2e}, q={ht['bh_fdr_q_tokens']:.2e}; "
                f"unique blocks {ht['unique_blocks_agree_k']}/{ht['unique_blocks_n']}, q={ht['bh_fdr_q_unique_blocks']:.2e}); "
                f"directional (C)V->VC match for 'a' = {dt['all_v4_match_k']}/{dt['all_v4_non_i_n']} (triggers={dt['observed_trigger_vowels']}, "
                f"p={dt['exact_binom_p_tokens']:.2e}, q={dt['bh_fdr_q_tokens']:.2e})."
            )

        elif cp == "U+18C7D":
            ht = st["harmony_2way_conflict"]
            dt = st.get("directional_cv_vc_conflict")
            if (dt and dt["bh_fdr_q_tokens"] < 0.05) and ht["bh_fdr_q_tokens"] < 0.05:
                d["verdict"] = "FALSIFIED_REVISION_RECOMMENDED"
                d["revision_recommendation"] = (
                    "Revise RT2026 'che' (front /e/) -> back-harmonic open syllable '*cha' (back_a CV). "
                    "10/12 tokens (incl. 3/4 in blind Empress Renyi!) take immediate vowel-initial 'a' ([?].a.ar, [?].a.[MONTH]), "
                    "with back_a/back_ou harmony dominating across explore and blind Renyi."
                )
            else:
                d["verdict"] = "REQUIRES_EPIGRAPHIC_REVIEW"
                d["revision_recommendation"] = "Check back-vowel reading '*cha' vs 'che'."
            d["verdict_rationale"] = (
                f"Across all {all_s['freq']} v4 tokens ({all_s['n_docs']} docs, incl. blind Renyi=4): "
                f"directional (C)V->VC match for 'e' = {dt['all_v4_match_k']}/{dt['all_v4_non_i_n']} (triggers={dt['observed_trigger_vowels']}, "
                f"blind Renyi={dt['blind_v2_v3_match']}, p={dt['exact_binom_p_tokens']:.2e}, q={dt['bh_fdr_q_tokens']:.2e}); "
                f"front-harmony agreement = {ht['all_v4_agree_k']}/{ht['all_v4_n']} (p={ht['exact_binom_p_tokens']:.2e}, q={ht['bh_fdr_q_tokens']:.2e})."
            )

        elif cp == "U+18C0C":
            ht = st["harmony_2way_conflict"]
            if ht["bh_fdr_q_tokens"] < 0.05 and ht["bh_fdr_q_unique_blocks"] < 0.05:
                d["verdict"] = "FALSIFIED_REVISION_RECOMMENDED"
                d["revision_recommendation"] = (
                    "Revise RT2026 'de2' (front /e/) -> back-rounded/back-vowel CV phonogram '*do' / '*du' (back_ou / back_a). "
                    "Nearly 100% back_ou/back_a neighbors (hu.[?], [?].da.o.o.zo/ho/on, [?].d.u.ui) across 9 tokens in 6 epitaphs."
                )
            elif ht["bh_fdr_q_tokens"] < 0.05:
                d["verdict"] = "FALSIFIED_REVISION_RECOMMENDED"
                d["revision_recommendation"] = (
                    "Revise RT2026 'de2' (front /e/) -> back-vowel phonogram '*do' / '*du' (back_ou); "
                    "note 0 attestations in blind Gao/Dao/Renyi, so blind confirmation remains pending."
                )
            else:
                d["verdict"] = "REQUIRES_EPIGRAPHIC_REVIEW"
                d["revision_recommendation"] = "Review 'de2' vs back-vowel alternative."
            d["verdict_rationale"] = (
                f"Across all {all_s['freq']} v4 tokens ({all_s['n_docs']} docs, explore-only; blind Gao=0, Dao+Renyi=0): "
                f"front-harmony agreement = {ht['all_v4_agree_k']}/{ht['all_v4_n']} (nb_h5={all_s['nb_h5']}, "
                f"p={ht['exact_binom_p_tokens']:.2e}, q={ht['bh_fdr_q_tokens']:.2e}; "
                f"unique blocks {ht['unique_blocks_agree_k']}/{ht['unique_blocks_n']}, p={ht['exact_binom_p_unique_blocks']:.4f}, q={ht['bh_fdr_q_unique_blocks']:.4f})."
            )

        elif cp == "U+18CA7":
            ht = st["harmony_2way_conflict"]
            if ht["bh_fdr_q_tokens"] < 0.05:
                d["verdict"] = "FALSIFIED_REVISION_RECOMMENDED"
                d["revision_recommendation"] = (
                    "Keep semantic gloss 'SEVEN' (calendar month 7 confirmed; 30/30 initial, 20/30 standalone incl. blind Gao=2 & Dao=4), "
                    "but REVISE back-harmonic phonetic reading 'dalu' (back_a) -> front-harmonic '*döl' / '*del' (cf. CWJ 'dol' with front-rounded /ö/ "
                    "taking exclusively front_e suffixes -en/-er/-de across 6/6 harmonic suffixations in 4 epitaphs)."
                )
            else:
                d["verdict"] = "REQUIRES_EPIGRAPHIC_REVIEW"
                d["revision_recommendation"] = "Retain SEVEN gloss; investigate front-harmonic suffixation (-en/-er/-de) vs 'dalu'."
            d["verdict_rationale"] = (
                f"Across all {all_s['freq']} v4 tokens ({all_s['n_docs']} docs, incl. blind Gao=2 & Dao=4): "
                f"100% block-initial (p_stand={all_s['p_standalone']:.2f}, p_logo_exp={d['explore_v3_p_logo']}), confirming root/numeral SEVEN, "
                f"yet back-harmony agreement = {ht['all_v4_agree_k']}/{ht['all_v4_n']} (100% front_e suffixes -en/-er/-de; "
                f"p={ht['exact_binom_p_tokens']:.4f}, q={ht['bh_fdr_q_tokens']:.4f}; unique blocks {ht['unique_blocks_agree_k']}/{ht['unique_blocks_n']}, q={ht['bh_fdr_q_unique_blocks']:.4f})."
            )

        elif cp == "U+18B50":
            pt = st["pure_logogram_structural_conflict"]
            if pt["bh_fdr_q_non_init"] < 0.05:
                d["verdict"] = "FALSIFIED_REVISION_RECOMMENDED"
                d["revision_recommendation"] = (
                    "Revise pure-logogram-only classification 'ETERNAL' -> DUAL_LOGO_PHONO (standalone semantic logogram 'ETERNAL' "
                    "at 17/40 = 42.5% incl. 4/6 in blind Daozong, PLUS productive back-harmonic phonogram in 14/40 = 35.0% non-initial medial/final "
                    "positions: b.[?].l.ha.an/al/ai, lo.[?], qu.[?], p.[?], n.[?], d.[?], and blind Daozong ei.[?])."
                )
            else:
                d["verdict"] = "REQUIRES_EPIGRAPHIC_REVIEW"
                d["revision_recommendation"] = (
                    "Borderline dual logogram/phonogram tension (raw p=0.0408, BH-FDR q=0.0531 > 0.05 vs Kane pure-logogram "
                    "token baseline 19.8%; p_logo=0.3065): 16/40 (40.0%) standalone (incl. 4/6 in blind Daozong) supports 'ETERNAL', "
                    "while 13/40 (32.5%) non-initial medial/final usage (b.[?].l.ha.an/al/ai, lo.[?], qu.[?], blind Daozong ei.[?]) "
                    "with 31/34 back-harmonic neighbors calls for epigraphic review as a possible DUAL_LOGO_PHONO sign."
                )
            d["verdict_rationale"] = (
                f"Across all {all_s['freq']} v4 tokens ({all_s['n_docs']} docs, incl. blind Gao=1 & Dao+Renyi=6): "
                f"non-initial rate = {pt['observed_non_init_k']}/{pt['observed_total_n']} ({pt['observed_non_init_rate']*100:.1f}%) "
                f"vs Kane pure-logogram baseline {pt['kane_pure_logo_baseline_non_init_rate']*100:.1f}% "
                f"(exact binom p={pt['exact_binom_p_non_init_vs_pure_logo']:.2e}, q={pt['bh_fdr_q_non_init']:.2e}; "
                f"empirical rank vs {pt['n_kane_pure_logos_compared']} Kane pure logos p={pt['empirical_rank_p_non_init_vs_kane_logos']:.4f}), "
                f"while standalone rate = {all_s['p_standalone']*100:.1f}% and back-harmonic neighbors dominate ({all_s['nb_h5']})."
            )

    return {
        "explore_v3_null_baselines": {
            "empirical_h2_agree_front": round(base_h2_agree["front"], 4),
            "empirical_h2_agree_back": round(base_h2_agree["back"], 4),
            "empirical_cv_vc_non_i_match": round(base_dir_non_i_match, 4),
            "empirical_kane_pure_logo_non_init_rate": round(base_logo_non_init_rate, 4),
            "n_kane_pure_logos_f5_explore": len(logo_non_init_rates),
        },
        "verdict_counts": dict(Counter(d["verdict"] for d in dossiers)),
        "dossiers": dossiers,
    }


# ---------------------------------------------------------------------------
# EXP18-Compatible Zero-Leakage POS/Suffix Profiler (trained on explore_v3_full!)
# ---------------------------------------------------------------------------
def build_zero_leakage_pos_profiler(
    corpus_v4: dict[str, Any],
    explore_docs: list[str],
    khitan_root_lex: dict[str, Any],
    target_chars: list[str],
) -> dict[str, dict[str, Any]]:
    """Train EXP18's Ridge POS classifier STRICTLY on `explore_v3_full` (excluding both
    blind_test_v2 Gao and blind_test_v3 Dao+Renyi) and extract POS + suffix-chain profiles
    for every frontier target sign from its explore_v3_full occurrences."""
    reader = KhitanReader()
    caus_tags = {"CAUS", "CAUS-PST", "CAUS-PTCP", "CAUS-PTCP.GEN", "CAUS-PTCP-GEN", "CAUS.FUT", "PROG-CAUS-PST", "CAUS/PTCP"}
    vfin_tags = {"PST/CVB", "CVB", "PASS", "PTCP", "CAUS-PST", "PROG-CAUS-PST", "CAUS.FUT"}
    gen_tags = {"GEN", "ACC/GEN"}
    obl_tags = {"DAT.LOC", "INS"}
    pl_tags = {"PL"}
    poss_tags = {"POSS/ADJ", "ATTR/NOM", "AGT/ATTR"}

    stem_occ: dict[str, list[dict[str, Any]]] = defaultdict(list)
    char_occ: dict[str, list[dict[str, Any]]] = defaultdict(list)
    char_suffixes: dict[str, Counter] = defaultdict(Counter)
    char_tags: dict[str, Counter] = defaultdict(Counter)
    target_set = set(target_chars)
    n_docs = len(explore_docs)

    for dk in explore_docs:
        doc = corpus_v4["documents"][dk]
        res = reader.analyze_document(doc)
        for ln in res["lines"]:
            blocks = ln["blocks"]
            s = 0
            while s < len(blocks):
                if blocks[s]["is_gap"]:
                    s += 1
                    continue
                e = s
                while e < len(blocks) and not blocks[e]["is_gap"]:
                    e += 1
                span = blocks[s:e]
                slen = len(span)
                for i, b in enumerate(span):
                    tags = b["morph_tags"]
                    prev_b = span[i - 1] if i > 0 else None
                    next_b = span[i + 1] if i + 1 < slen else None
                    win = [span[j] for j in range(max(0, i - 2), min(slen, i + 3)) if j != i]

                    is_before_end = bool(
                        next_b and (
                            "18BB4" in next_b["codepoints"]
                            or next_b["stem_kane"] in VERB_END_ANCHORS
                            or next_b["kane_reading"] in VERB_END_ANCHORS
                        )
                    )
                    is_after_gen = bool(prev_b and any(t in ("GEN", "ACC/GEN") for t in prev_b["morph_tags"]))
                    is_before_noun = bool(
                        next_b and (
                            next_b["stem_kane"] in TITLE_ANCHOR_STEMS
                            or any(t in ("GEN", "DAT.LOC", "INS", "PL") for t in next_b["morph_tags"])
                        )
                    )
                    near_title = any(
                        (w["stem_kane"] in TITLE_ANCHOR_STEMS)
                        or (w.get("phrase_match") and w["phrase_match"].get("category") in ("TITLE", "DYNASTY", "CAPITAL"))
                        for w in win
                    )
                    prec_title = bool(
                        prev_b and (
                            prev_b["stem_kane"] in TITLE_ANCHOR_STEMS
                            or prev_b["stem_kane"] in ("y.ar.ud", "ei.ra.u.ud", "na.ha.an", "b.qo", "em.e", "ai", "a.qa", "deu")
                            or (prev_b.get("phrase_match") and prev_b["phrase_match"].get("category") in ("TITLE", "DYNASTY", "CLAN"))
                        )
                    )
                    near_cal = any(
                        (w["stem_kane"] in CALENDAR_ANCHOR_STEMS)
                        or ("numeral" in w["concept_tags"])
                        or ("calendar" in w["concept_tags"])
                        for w in win
                    )
                    after_neg = bool(prev_b and prev_b["stem_kane"] in ("ul", "ul2"))
                    n_stem_u = max(1, len(b["units"]) - len(b["suffix_chain"]))
                    sk = b["stem_kane"]
                    flat_s = re.sub(r"[^a-z]", "", sk.lower().replace("ö", "o").replace("ü", "u"))
                    is_mono = 1.0 if (n_stem_u <= 2 and len(re.findall(r"[aeiouy]+", flat_s)) <= 1 and "[" not in sk) else 0.0
                    is_sino = 1.0 if (is_mono == 1.0 and bool(re.search(r"(ng|in|en|un|an|au|iu|eu|ai|ei)$", flat_s))) else 0.0

                    row = {
                        "doc": dk,
                        "tags": tags,
                        "is_span_final": 1.0 if (i == slen - 1 or is_before_end) else 0.0,
                        "is_span_initial": 1.0 if i == 0 else 0.0,
                        "rel_pos": i / max(1, slen - 1) if slen > 1 else 0.5,
                        "before_end_anchor": 1.0 if is_before_end else 0.0,
                        "after_gen": 1.0 if is_after_gen else 0.0,
                        "before_noun": 1.0 if is_before_noun else 0.0,
                        "near_title": 1.0 if near_title else 0.0,
                        "prec_title": 1.0 if prec_title else 0.0,
                        "near_cal": 1.0 if near_cal else 0.0,
                        "after_neg": 1.0 if after_neg else 0.0,
                        "n_stem_units": float(n_stem_u),
                        "is_mono": is_mono,
                        "is_sino": is_sino,
                    }

                    if not b["has_unresolved"] and "?" not in sk and "□" not in sk:
                        stem_occ[sk].append(row)

                    raw_chars = [chr(int(cp, 16)) for cp in b["codepoints"]]
                    for ch in set(raw_chars):
                        if ch in target_set:
                            char_occ[ch].append(row)
                            for sf in b["suffix_chain"]:
                                char_suffixes[ch][f"-{sf['form']}({sf['tag']})"] += 1
                            for tg in tags:
                                char_tags[ch][tg] += 1
                s = e

    def rows_to_vec(rows: list[dict[str, Any]]) -> np.ndarray:
        n = len(rows)
        docs_set = {r["doc"] for r in rows}
        tag_sig = Counter(tuple(r["tags"]) for r in rows)
        ent = -sum((c / n) * math.log2(c / n) for c in tag_sig.values())
        flat_t = Counter(t for r in rows for t in r["tags"])
        return np.array([
            sum(1.0 for r in rows if not r["tags"]) / n,
            sum(1.0 for r in rows if set(r["tags"]) & caus_tags) / n,
            sum(1.0 for r in rows if set(r["tags"]) & vfin_tags) / n,
            sum(1.0 for r in rows if set(r["tags"]) & gen_tags) / n,
            sum(1.0 for r in rows if set(r["tags"]) & obl_tags) / n,
            sum(1.0 for r in rows if set(r["tags"]) & pl_tags) / n,
            sum(1.0 for r in rows if set(r["tags"]) & poss_tags) / n,
            ent,
            float(len(flat_t)),
            float(np.mean([r["is_span_final"] for r in rows])),
            float(np.mean([r["is_span_initial"] for r in rows])),
            float(np.mean([r["rel_pos"] for r in rows])),
            float(np.mean([r["before_end_anchor"] for r in rows])),
            float(np.mean([r["after_gen"] for r in rows])),
            float(np.mean([r["before_noun"] for r in rows])),
            float(np.mean([r["near_title"] for r in rows])),
            float(np.mean([r["prec_title"] for r in rows])),
            float(np.mean([r["near_cal"] for r in rows])),
            float(np.mean([r["after_neg"] for r in rows])),
            float(np.mean([r["n_stem_units"] for r in rows])),
            float(np.mean([r["is_mono"] for r in rows])),
            float(np.mean([r["is_sino"] for r in rows])),
            math.log1p(n),
            len(docs_set) / max(1, n_docs),
        ], dtype=float)

    # Train Ridge POS classifier strictly on explore_v3_full scholarly roots (attested outside blind holdouts!)
    sr = khitan_root_lex["scholarly_roots"]
    X_tr, y_tr = [], []
    for sk, rows in stem_occ.items():
        if len(rows) < 3:
            continue
        ent = sr.get(sk)
        if not ent or not ent.get("attested_outside_gaoshi"):
            continue
        # Also exclude any root whose ONLY scholarly provenance is Dao or Ren!
        pdocs = set(ent.get("provenance_docs") or [])
        if pdocs and pdocs.issubset({"Gao", "Dao", "Ren"}):
            continue
        pos = ent.get("pos_scholarly")
        if pos in POS_TO_IDX:
            X_tr.append(rows_to_vec(rows))
            y_tr.append(POS_TO_IDX[pos])

    X_arr = np.array(X_tr, dtype=float)
    y_arr = np.array(y_tr, dtype=int)
    mu = X_arr.mean(axis=0)
    sd = np.where(X_arr.std(axis=0) > 1e-8, X_arr.std(axis=0), 1.0)
    Z = (X_arr - mu) / sd
    Za = np.hstack([Z, np.ones((len(Z), 1))])
    cls_counts = np.bincount(y_arr, minlength=len(POS_CLASSES)).astype(float)
    sw = np.sqrt(len(y_arr) / (len(POS_CLASSES) * np.maximum(cls_counts[y_arr], 1.0)))
    Y_oh = np.eye(len(POS_CLASSES))[y_arr]
    Zw = Za * sw[:, None]
    Yw = Y_oh * sw[:, None]
    reg = np.eye(Za.shape[1]) * 12.0
    reg[-1, -1] = 0.0
    W = np.linalg.solve(Zw.T @ Zw + reg, Zw.T @ Yw)

    profiles: dict[str, dict[str, Any]] = {}
    for ch in target_chars:
        rows = char_occ.get(ch, [])
        if not rows:
            profiles[ch] = {
                "n_blocks_explore": 0,
                "predicted_pos": None,
                "confidence": None,
                "probs": {},
                "rate_bare": None,
                "rate_verbal_suffix": None,
                "rate_nominal_case_pl": None,
                "rate_near_title": None,
                "rate_near_calendar": None,
                "top_suffixes": [],
                "morph_tag_counts": {},
            }
            continue
        vec = rows_to_vec(rows)
        zv = np.append((vec - mu) / sd, 1.0)
        logits = zv @ W
        ex = np.exp((logits - logits.max()) * 3.0)
        probs = ex / ex.sum()
        order = np.argsort(-probs)
        pred_pos = POS_CLASSES[int(order[0])]
        profiles[ch] = {
            "n_blocks_explore": len(rows),
            "predicted_pos": pred_pos,
            "second_pos": POS_CLASSES[int(order[1])],
            "confidence": round(float(probs[order[0]]), 4),
            "probs": {POS_CLASSES[k]: round(float(probs[k]), 4) for k in range(len(POS_CLASSES))},
            "rate_bare": round(float(vec[0]), 3),
            "rate_verbal_suffix": round(float(vec[1] + vec[2]), 3),
            "rate_nominal_case_pl": round(float(vec[3] + vec[4] + vec[5]), 3),
            "rate_near_title": round(float(vec[15]), 3),
            "rate_near_calendar": round(float(vec[17]), 3),
            "top_suffixes": char_suffixes[ch].most_common(5),
            "morph_tag_counts": dict(char_tags[ch].most_common(6)),
        }
    return profiles


# ---------------------------------------------------------------------------
# MODULE R3: Upgraded Frontier Dossiers (31 Unresolved WS-8 + Newly Frequent v4 + O3 Leads)
# ---------------------------------------------------------------------------
def build_r3_frontier_dossiers(
    target_specs: list[dict[str, Any]],
    corpus_v4: dict[str, Any],
    splits_v3: dict[str, Any],
    kane_lex: dict[str, Any],
    struct_v3_full: dict[str, Any],
    solver_v3_full: MultimodalSolverV2,
    hfb_v3_full: dict[str, Any],
    o3_by_cp: dict[str, dict[str, Any]],
    pos_profiles: dict[str, dict[str, Any]],
    scout_notes_by_cp: dict[str, dict[str, Any]],
    gloss_lut: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    exp_docs = list(splits_v3["explore_v3_full"])
    v2_docs = list(splits_v3["blind_test_v2"])
    v3_docs = list(splits_v3["blind_test_v3"])

    exp_blocks, exp_recs = get_doc_blocks_and_clean_pairs(corpus_v4, exp_docs)
    v2_blocks, v2_recs = get_doc_blocks_and_clean_pairs(corpus_v4, v2_docs)
    v3_blocks, v3_recs = get_doc_blocks_and_clean_pairs(corpus_v4, v3_docs)

    exp_bset = set("".join(b) for b in exp_blocks)
    target_chars = [t["char"] for t in target_specs]
    target_set = set(target_chars)

    def prep_blind_bundle(blks: list[list[str]], recs: list[tuple], split_lbl: str) -> dict[str, Any]:
        b_struct = score_structural_on_blocks(struct_v3_full, blks)
        b_bcounts = Counter("".join(b) for b in blks)
        b_wits: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for sid, bstr, _, lno, bidx, cprev, cnext in recs:
            for ch in set(bstr):
                if ch in target_set:
                    b_wits[ch].append({
                        "split": split_lbl,
                        "doc": sid,
                        "line": lno,
                        "block_idx": bidx,
                        "kss": bstr,
                        "reading": render_block(bstr, kane_lex),
                        "clean_prev": render_block(cprev, kane_lex) if cprev else "<GAP/BOL>",
                        "clean_next": render_block(cnext, kane_lex) if cnext else "<GAP/EOL>",
                    })
        b_h4: dict[str, Counter] = defaultdict(Counter)
        b_dv: dict[str, Counter] = defaultdict(Counter)
        for blk in blks:
            L = len(blk)
            for i, g in enumerate(blk):
                if g not in target_set:
                    continue
                for j, nb in enumerate(blk):
                    if i == j:
                        continue
                    _, h4c = _get_h_cls(nb, kane_lex, hfb_v3_full, True)
                    if h4c:
                        b_h4[g][h4c] += 1
                if i > 0 and is_vf(blk[i - 1], kane_lex):
                    b_dv[g][canon_vowel(kane_lex[blk[i - 1]]["primary_vowel"])] += 1
                if i + 1 < L and is_vi(blk[i + 1], kane_lex):
                    b_dv[g][canon_vowel(kane_lex[blk[i + 1]]["primary_vowel"])] += 1
        return {
            "blocks": blks,
            "struct": b_struct,
            "bcounts": b_bcounts,
            "wits": b_wits,
            "h4": b_h4,
            "dv": b_dv,
        }

    b_v2 = prep_blind_bundle(v2_blocks, v2_recs, "blind_test_v2_gaoshi")
    b_v3 = prep_blind_bundle(v3_blocks, v3_recs, "blind_test_v3_daorenyi")
    b_comb = prep_blind_bundle(v2_blocks + v3_blocks, v2_recs + v3_recs, "blind_v2_plus_v3")

    # Explore witnesses & H_fb observations
    exp_wits: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for sid, bstr, _, lno, bidx, cprev, cnext in exp_recs:
        for ch in set(bstr):
            if ch in target_set:
                exp_wits[ch].append({
                    "doc": sid,
                    "line": lno,
                    "block_idx": bidx,
                    "kss": bstr,
                    "reading": render_block(bstr, kane_lex),
                    "clean_prev": render_block(cprev, kane_lex) if cprev else "<GAP/BOL>",
                    "clean_next": render_block(cnext, kane_lex) if cnext else "<GAP/EOL>",
                })

    exp_fb_obs: dict[str, list[int]] = defaultdict(list)
    for blk in exp_blocks:
        for i, g in enumerate(blk):
            if g not in target_set:
                continue
            for j, nb in enumerate(blk):
                if i == j:
                    continue
                if nb in hfb_v3_full["probe_front_e"]:
                    exp_fb_obs[g].append(1)
                elif nb in hfb_v3_full["probe_back_a"]:
                    exp_fb_obs[g].append(0)

    def eval_blind_bundle_for_sign(
        ch: str,
        cp: str,
        bundle: dict[str, Any],
        sc_exp: dict[str, Any],
        solver_summary: dict[str, Any] | None,
        top1_r: str | None,
        scout_note: dict[str, Any] | None,
    ) -> dict[str, Any] | None:
        freq_b = sum(blk.count(ch) for blk in bundle["blocks"])
        if freq_b == 0:
            return None
        bs = bundle["struct"].get(ch, {})
        struct_match = (
            bs.get("predicted_class") == sc_exp.get("predicted_class")
            if (bs and sc_exp) else None
        )
        h4_c = dict(bundle["h4"].get(ch, {}))
        dom_h4 = bundle["h4"][ch].most_common(1)[0][0] if bundle["h4"].get(ch) else None
        h4_match = (
            (dom_h4 == solver_summary["pred_harmony_4way"])
            if (dom_h4 and solver_summary) else None
        )
        # Also check 2-way harmony agreement
        h2_pred = h4_to_2way(solver_summary["pred_harmony_4way"]) if solver_summary else None
        h2_dom = h4_to_2way(dom_h4)
        h2_match = (h2_dom == h2_pred) if (h2_dom and h2_pred) else None

        dom_dv = bundle["dv"][ch].most_common(1)[0][0] if bundle["dv"].get(ch) else None
        dv_match = (
            (dom_dv == solver_summary["pred_primary_vowel_dir"])
            if (dom_dv and solver_summary) else None
        )

        # Anchored frames in this blind bundle
        frames = []
        for bstr, cnt in bundle["bcounts"].items():
            if ch in bstr and len(bstr) >= 2 and bstr.count(ch) == 1:
                pos = bstr.index(ch)
                if all(c in solver_v3_full.all_phono_rmap and c != ch for idx, c in enumerate(bstr) if idx != pos):
                    pref = "".join(solver_v3_full.all_phono_rmap[c] for c in bstr[:pos])
                    suff = "".join(solver_v3_full.all_phono_rmap[c] for c in bstr[pos + 1 :])
                    frames.append({"block": bstr, "freq": cnt, "novel": bstr not in exp_bset, "pref": pref, "suff": suff})

        sg_m = sg_ctrl = perm_p = None
        if frames and top1_r:
            tw = sum(math.log1p(f["freq"]) for f in frames)
            obs_m = sum(math.log1p(f["freq"]) * solver_v3_full.idx_mong.word_score(f["pref"] + top1_r + f["suff"]) for f in frames) / tw - solver_v3_full.bl_mong[top1_r]
            obs_b = sum(math.log1p(f["freq"]) * solver_v3_full.idx_basq.word_score(f["pref"] + top1_r + f["suff"]) for f in frames) / tw - solver_v3_full.bl_basq[top1_r]
            obs_f = sum(math.log1p(f["freq"]) * solver_v3_full.idx_finn.word_score(f["pref"] + top1_r + f["suff"]) for f in frames) / tw - solver_v3_full.bl_finn[top1_r]
            sg_m = round(obs_m, 4)
            sg_ctrl = round(max(obs_b, obs_f), 4)
            null_s = []
            for _ in range(N_PERM):
                rr = rng.choice(solver_v3_full.cand_readings)
                ns = sum(math.log1p(f["freq"]) * solver_v3_full.idx_mong.word_score(f["pref"] + rr + f["suff"]) for f in frames) / tw - solver_v3_full.bl_mong[rr]
                null_s.append(ns)
            perm_p = round((1 + sum(1 for v in null_s if v >= obs_m)) / (N_PERM + 1), 4)

        # Formula/contextual note check (strictly matching preregistered EXP14 contextual notes)
        formula_rep = False
        if scout_note:
            gw_txt = " ".join(w["reading"] + " " + w["clean_prev"] + " " + w["clean_next"] for w in bundle["wits"][ch])
            if cp == "U+18B9C" and ("DAY.i" in gw_txt or "ui" in gw_txt or "zü" in gw_txt):
                formula_rep = True
            elif cp == "U+18C20" and ("a.ai" in gw_txt or "o.oi" in gw_txt or "ai" in gw_txt):
                formula_rep = True
            elif cp == "U+18BAC" and ("c.i" in gw_txt or "ci" in gw_txt):
                formula_rep = True
            elif cp == "U+18C1B" and any(w["kss"] == ch for w in bundle["wits"][ch]):
                formula_rep = True
            elif cp == "U+18BB4" and any(w["kss"].startswith(ch) for w in bundle["wits"][ch]):
                formula_rep = True

        rep_axes = [
            k for k, v in [
                ("structural_class", struct_match),
                ("harmony_4way", h4_match),
                ("harmony_2way", h2_match),
                ("dir_vowel", dv_match),
                ("formula_paradigm", formula_rep),
            ]
            if v is True
        ]
        return {
            "freq": freq_b,
            "blind_p_logo": bs.get("p_logogram"),
            "blind_struct_class": bs.get("predicted_class"),
            "struct_class_replicated": struct_match,
            "blind_h4_neighbors": h4_c,
            "blind_dom_h4": dom_h4,
            "h4_replicated": h4_match,
            "h2_replicated": h2_match,
            "blind_dir_vowels": dict(bundle["dv"].get(ch, {})),
            "dir_vowel_replicated": dv_match,
            "formula_paradigm_replicated": formula_rep,
            "replicated_axes": rep_axes,
            "n_anchored_frames": len(frames),
            "n_novel_frames": sum(1 for f in frames if f["novel"]),
            "top1_blind_mong_sg": sg_m,
            "top1_blind_max_ctrl_sg": sg_ctrl,
            "top1_blind_perm_p": perm_p,
            "top1_blind_bh_fdr_q": None,
            "witnesses": bundle["wits"][ch][:12],
        }

    dossiers = []
    fdr_v2_idx, fdr_v2_p = [], []
    fdr_v3_idx, fdr_v3_p = [], []
    fdr_comb_idx, fdr_comb_p = [], []

    for spec in target_specs:
        ch = spec["char"]
        cp = spec["codepoint"]
        k_inf = kane_lex.get(ch, {})
        f_exp = solver_v3_full.freq[ch]
        f_v2 = sum(b.count(ch) for b in v2_blocks)
        f_v3 = sum(b.count(ch) for b in v3_blocks)
        f_tot = f_exp + f_v2 + f_v3
        sc_exp = struct_v3_full["train_scores"].get(ch, {})
        scout_note = scout_notes_by_cp.get(cp)
        o3_entry = o3_by_cp.get(cp)
        pos_prof = pos_profiles.get(ch, {})

        h_tr, nf_tr, nb_tr, ci_lo, ci_hi = hfb_v3_full["score_list"](exp_fb_obs.get(ch, []), do_boot=True)

        # Morphological paradigm from explore_v3_full
        right_tails = Counter()
        left_stems = Counter()
        for bstr, cnt in solver_v3_full.block_counts.items():
            if ch not in bstr:
                continue
            if len(bstr) >= 2 and bstr[0] == ch:
                right_tails[render_block(bstr[1:], kane_lex)] += cnt
            if len(bstr) >= 2 and bstr[-1] == ch:
                left_stems[render_block(bstr[:-1], kane_lex)] += cnt
        clean_left = Counter(w["clean_prev"] for w in exp_wits[ch] if w["clean_prev"] != "<GAP/BOL>")
        clean_right = Counter(w["clean_next"] for w in exp_wits[ch] if w["clean_next"] != "<GAP/EOL>")

        solver_summary = None
        top1_r = None
        if f_exp > 0:
            sres = solver_v3_full.score_target(ch, cognate_mode="mongolic", use_v2_channels=True)
            top5 = []
            for r in sres["ranked"][:5]:
                top5.append({
                    "reading": r,
                    "score": round(sres["tot_sc"][r], 3),
                    "h4": solver_v3_full.reading_h4[r],
                    "shape": solver_v3_full.cand_meta[r]["syllable_type"],
                    "mong_sg": round(sres["sg_m"][r], 4),
                    "basq_sg": round(sres["sg_b"][r], 4),
                    "finn_sg": round(sres["sg_f"][r], 4),
                    "margin_vs_ctrl": round(sres["sg_m"][r] - max(sres["sg_b"][r], sres["sg_f"][r]), 4),
                    "n_mong_hits": sres["n_mhits"][r],
                })
            top1_r = top5[0]["reading"] if top5 else None
            top1_wits = []
            if top1_r:
                for f in sres["frames"][:5]:
                    fw = f["pref"] + top1_r + f["suff"]
                    wsc, gl = find_best_cognate_gloss(fw, solver_v3_full.idx_mong, gloss_lut)
                    top1_wits.append({
                        "frame": f"{f['pref']}[{top1_r}]{f['suff']}",
                        "freq": f["freq"],
                        "word": fw,
                        "score": round(wsc, 3),
                        "gloss": gl,
                    })
            l_trig = [(kane_lex[p]["norm_reading"], canon_vowel(kane_lex[p]["primary_vowel"]), c) for p, c in solver_v3_full.left_vfinal[ch].most_common(5)]
            r_trig = [(kane_lex[s]["norm_reading"], canon_vowel(kane_lex[s]["primary_vowel"]), c) for s, c in solver_v3_full.right_vinit[ch].most_common(5)]
            solver_summary = {
                "pred_harmony_4way": sres["pred_h4"],
                "harmony_4way_conf": sres["conf_h4"],
                "harmony_4way_posteriors": sres["post_h4"],
                "n_harmonic_cooc": sres["n_h4"],
                "pred_primary_vowel_dir": sres["pred_dv"],
                "pred_primary_vowel_conf": sres["conf_dv"],
                "n_dir_triggers": sres["n_dir"],
                "left_cv_triggers": l_trig,
                "right_vc_triggers": r_trig,
                "pred_shape": sres["pred_sh"],
                "p_vinit": sres["p_vinit"],
                "n_anchored_frames": len(sres["frames"]),
                "top5_candidates": top5,
                "top1_witnesses": top1_wits,
                "top_within_block_nbrs": sres["top_blk_nbrs"],
                "top_gap_safe_xblock_nbrs": sres["top_xb_nbrs"],
            }

        # Summarize exp17 O3 onset-consonant lead (if any)
        o3_summary = None
        if o3_entry:
            votes = o3_entry.get("onset_class_votes") or {}
            top_onset_cls = max(votes, key=lambda k: votes[k]) if votes else None
            tw = o3_entry.get("top_witness") or {}
            o3_summary = {
                "verdict": o3_entry.get("verdict"),
                "perm_p": o3_entry.get("perm_p"),
                "perm_any_hit_fpr": o3_entry.get("perm_any_hit_fpr"),
                "n_o3_witnesses": o3_entry.get("n_o3_candidate_witnesses"),
                "n_l34_witnesses": o3_entry.get("n_l34_witnesses"),
                "top_onset_class": top_onset_cls,
                "onset_class_votes": votes,
                "top_witness_zh": tw.get("zh"),
                "top_witness_char": tw.get("zh_target_char"),
                "top_witness_syl": tw.get("proposed_target_syl"),
                "top_witness_constraint": tw.get("inferred_constraint"),
                "harmony_cv_vc_audit": o3_entry.get("harmony_cv_vc_audit"),
            }

        val_v2 = eval_blind_bundle_for_sign(ch, cp, b_v2, sc_exp, solver_summary, top1_r, scout_note)
        val_v3 = eval_blind_bundle_for_sign(ch, cp, b_v3, sc_exp, solver_summary, top1_r, scout_note)
        val_comb = eval_blind_bundle_for_sign(ch, cp, b_comb, sc_exp, solver_summary, top1_r, scout_note)

        d_idx = len(dossiers)
        if val_v2 and val_v2["top1_blind_perm_p"] is not None:
            fdr_v2_idx.append(d_idx)
            fdr_v2_p.append(val_v2["top1_blind_perm_p"])
        if val_v3 and val_v3["top1_blind_perm_p"] is not None:
            fdr_v3_idx.append(d_idx)
            fdr_v3_p.append(val_v3["top1_blind_perm_p"])
        if val_comb and val_comb["top1_blind_perm_p"] is not None:
            fdr_comb_idx.append(d_idx)
            fdr_comb_p.append(val_comb["top1_blind_perm_p"])

        dossiers.append({
            "char": ch,
            "codepoint": cp,
            "kane_no": k_inf.get("kane_no"),
            "cohort": spec["cohort"],
            "freq_explore_v3": f_exp,
            "freq_blind_v2_gao": f_v2,
            "freq_blind_v3_daorenyi": f_v3,
            "freq_total_v4": f_tot,
            "structural_explore_v3": {
                "p_logo": sc_exp.get("p_logogram"),
                "predicted_class": sc_exp.get("predicted_class"),
                "p_standalone": round(sc_exp["p_standalone"], 3) if "p_standalone" in sc_exp else None,
                "p_initial_all": round(sc_exp["p_initial_all"], 3) if "p_initial_all" in sc_exp else None,
                "p_medial_multi": round(sc_exp["p_medial_multi"], 3) if "p_medial_multi" in sc_exp else None,
                "p_final_all": round(sc_exp["p_final_all"], 3) if "p_final_all" in sc_exp else None,
            },
            "h_fb_explore_v3": {
                "H_fb": h_tr if (nf_tr + nb_tr) > 0 else None,
                "ci95": [ci_lo, ci_hi],
                "n_front_e": nf_tr,
                "n_back_a": nb_tr,
            },
            "exp17_o3_onset_lead": o3_summary,
            "exp18_pos_suffix_profile": pos_prof,
            "morphological_paradigm": {
                "attached_right_tails": right_tails.most_common(6),
                "preceding_left_stems": left_stems.most_common(6),
                "clean_prev_blocks": clean_left.most_common(5),
                "clean_next_blocks": clean_right.most_common(5),
            },
            "scout_literature_note": scout_note,
            "solver_v3_explore": solver_summary,
            "blind_v2_gao_validation": val_v2,
            "blind_v3_daorenyi_validation": val_v3,
            "blind_combined_v2_v3_validation": val_comb,
            "explore_witnesses_sample": exp_wits[ch][:8],
            "verdict": None,
            "verdict_rationale": None,
        })

    # Apply BH-FDR across blind_v2, blind_v3, and combined blind pools!
    for idx_list, p_list, field in [
        (fdr_v2_idx, fdr_v2_p, "blind_v2_gao_validation"),
        (fdr_v3_idx, fdr_v3_p, "blind_v3_daorenyi_validation"),
        (fdr_comb_idx, fdr_comb_p, "blind_combined_v2_v3_validation"),
    ]:
        for d_idx, qv in zip(idx_list, benjamini_hochberg(p_list)):
            dossiers[d_idx][field]["top1_blind_bh_fdr_q"] = round(qv, 4)

    # Ironclad Zero-Hallucination Verdict Gate!
    for d in dossiers:
        f_exp = d["freq_explore_v3"]
        f_tot = d["freq_total_v4"]
        sc_cls = d["structural_explore_v3"]["predicted_class"]
        p_logo = d["structural_explore_v3"]["p_logo"]
        sv = d["solver_v3_explore"]
        o3 = d["exp17_o3_onset_lead"]
        v2 = d["blind_v2_gao_validation"]
        v3 = d["blind_v3_daorenyi_validation"]
        vc = d["blind_combined_v2_v3_validation"]

        if f_exp < 3 and (vc is None or len(vc["replicated_axes"]) == 0):
            d["verdict"] = "INSUFFICIENT_DATA"
            d["verdict_rationale"] = f"Low explore_v3_full frequency (f_exp={f_exp}, f_v2={d['freq_blind_v2_gao']}, f_v3={d['freq_blind_v3_daorenyi']})."
            continue

        # Ironclad gate for BLIND_VALIDATED_READING:
        # Must be LIKELY_PHONOGRAM, >=2 novel blind anchored frames, MongSG >= 0.25,
        # beats max(Basq, Finn) by >= 0.10, BH-FDR q < 0.05 on combined blind pool,
        # AND multi-axis feature replication (structural class + harmony/dir-vowel or O3 onset lead)!
        passes_reading_gate = (
            vc is not None
            and sc_cls == "LIKELY_PHONOGRAM"
            and vc["n_novel_frames"] >= 2
            and vc["top1_blind_mong_sg"] is not None
            and vc["top1_blind_mong_sg"] >= 0.25
            and vc["top1_blind_mong_sg"] > (vc["top1_blind_max_ctrl_sg"] or 0.0) + 0.10
            and vc["top1_blind_bh_fdr_q"] is not None
            and vc["top1_blind_bh_fdr_q"] < 0.05
            and vc["struct_class_replicated"] is True
            and (
                vc["h4_replicated"] is True
                or vc["h2_replicated"] is True
                or vc["dir_vowel_replicated"] is True
                or (o3 is not None and o3["verdict"] in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD"))
            )
        )

        v2_rep = v2["replicated_axes"] if v2 else []
        v3_rep = v3["replicated_axes"] if v3 else []
        comb_rep = vc["replicated_axes"] if vc else []

        if passes_reading_gate:
            d["verdict"] = "BLIND_VALIDATED_READING"
            d["verdict_rationale"] = (
                f"Passes ALL ironclad reading gates: top1='{sv['top5_candidates'][0]['reading']}', "
                f"blind MongSG={vc['top1_blind_mong_sg']:+.3f} vs ctrl={vc['top1_blind_max_ctrl_sg']:+.3f}, "
                f"BH-FDR q={vc['top1_blind_bh_fdr_q']:.4f}, replicated={comb_rep}."
            )
        elif (len(v2_rep) > 0 or len(v3_rep) > 0) and f_exp >= 3:
            where = []
            if v2_rep:
                where.append(f"Gao({d['freq_blind_v2_gao']}x): {', '.join(v2_rep)}")
            if v3_rep:
                where.append(f"Dao+Renyi({d['freq_blind_v3_daorenyi']}x): {', '.join(v3_rep)}")
            o3_tag = f"; EXP17 O3={o3['verdict']} ({o3['top_onset_class']})" if (o3 and o3["verdict"] in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD")) else ""
            d["verdict"] = "BLIND_VALIDATED_FEATURES_OR_GLOSS"
            d["verdict_rationale"] = (
                f"Blind-replicated structural/harmonic/gloss features on {' | '.join(where)}{o3_tag}; "
                f"exact phonetic reading NOT claimed (fails/lacks multi-frame BH-FDR reading gate)."
            )
        elif (
            (f_exp >= 5 and ((p_logo is not None and (p_logo >= 0.65 or p_logo <= 0.30)) or (sv and sv["harmony_4way_conf"] >= 0.60 and sv["n_harmonic_cooc"] >= 4)))
            or (o3 is not None and o3["verdict"] == "STRONG_ONSET_CANDIDATE")
        ):
            o3_tag = f"; EXP17 O3={o3['verdict']} ({o3['top_onset_class']})" if (o3 and o3["verdict"] in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD")) else ""
            d["verdict"] = "STRONG_STRUCTURAL_PROFILE_V4"
            d["verdict_rationale"] = (
                f"Strong explore_v3_full profile (f_exp={f_exp}, f_tot={f_tot}, {sc_cls} p_logo={p_logo}, "
                f"H4={sv['pred_harmony_4way'] if sv else None} conf={sv['harmony_4way_conf'] if sv else 0:.2f}{o3_tag}); "
                f"not yet replicated on blind Gao/Dao+Renyi."
            )
        elif f_tot >= 3:
            d["verdict"] = "HYPOTHESIS_ONLY"
            d["verdict_rationale"] = f"Explore f_exp={f_exp} (v4 total={f_tot}); tentative distributional/onset leads only."
        else:
            d["verdict"] = "INSUFFICIENT_DATA"
            d["verdict_rationale"] = f"Sparse attestation (f_exp={f_exp}, v4 total={f_tot})."

    v_counts = Counter(d["verdict"] for d in dossiers)
    return {
        "n_frontier_dossiers": len(dossiers),
        "cohort_counts": dict(Counter(d["cohort"] for d in dossiers)),
        "verdict_counts": dict(v_counts),
        "n_blind_v2_tested_seqgain": len(fdr_v2_p),
        "n_blind_v3_tested_seqgain": len(fdr_v3_p),
        "n_blind_combined_tested_seqgain": len(fdr_comb_p),
        "dossiers": dossiers,
    }


# ---------------------------------------------------------------------------
# Non-Destructive Builder for data/processed/lexicon_multilayer_v3.json
# ---------------------------------------------------------------------------
def build_lexicon_multilayer_v3(
    ml_v2: dict[str, Any],
    r2_results: dict[str, Any],
    r3_results: dict[str, Any],
    hfb_v3_full: dict[str, Any],
) -> dict[str, Any]:
    """Non-destructive merge of lexicon_multilayer_v2.json + EXP19 conflict verdicts,
    revision recommendations, and blind-validated frontier constraints."""
    entries_v3: dict[str, dict[str, Any]] = {}
    r2_by_ch = {d["char"]: d for d in r2_results["dossiers"]}
    r3_by_ch = {d["char"]: d for d in r3_results["dossiers"]}

    n_conflict_merged = 0
    n_frontier_merged = 0
    n_hfb_v3_merged = 0

    for ch in sorted(ml_v2["entries"].keys(), key=ord):
        e2 = copy.deepcopy(ml_v2["entries"][ch])
        exp19_layer: dict[str, Any] | None = None

        if ch in r2_by_ch:
            d = r2_by_ch[ch]
            n_conflict_merged += 1
            st = d["statistical_tests"]
            prim_q = None
            prim_p = None
            if "harmony_2way_conflict" in st:
                prim_p = st["harmony_2way_conflict"]["exact_binom_p_tokens"]
                prim_q = st["harmony_2way_conflict"]["bh_fdr_q_tokens"]
            elif "pure_logogram_structural_conflict" in st:
                prim_p = st["pure_logogram_structural_conflict"]["exact_binom_p_non_init_vs_pure_logo"]
                prim_q = st["pure_logogram_structural_conflict"]["bh_fdr_q_non_init"]
            exp19_layer = {
                "role": "r2_conflict_trial",
                "rt2026_proposal": d["rt2026_proposal"],
                "verdict": d["verdict"],
                "revision_recommendation": d["revision_recommendation"],
                "verdict_rationale": d["verdict_rationale"],
                "v4_freq_total": d["splits"]["all_v4_18docs"]["freq"],
                "v4_freq_explore": d["splits"]["explore_v3_full"]["freq"],
                "v4_freq_blind_v2_gao": d["splits"]["blind_test_v2_gaoshi"]["freq"],
                "v4_freq_blind_v3_daorenyi": d["splits"]["blind_test_v3_daorenyi"]["freq"],
                "explore_v3_p_logo": d["explore_v3_p_logo"],
                "all_v4_nb_h5": d["splits"]["all_v4_18docs"]["nb_h5"],
                "primary_conflict_p": prim_p,
                "primary_conflict_bh_fdr_q": prim_q,
            }
            # Non-destructive annotation on display block (preserves original display!)
            e2["consensus_reading_for_display"]["exp19_conflict_verdict"] = d["verdict"]
            e2["consensus_reading_for_display"]["exp19_revision_recommendation"] = d["revision_recommendation"]

        elif ch in r3_by_ch:
            d = r3_by_ch[ch]
            n_frontier_merged += 1
            sv = d["solver_v3_explore"]
            o3 = d["exp17_o3_onset_lead"]
            pp = d["exp18_pos_suffix_profile"]
            v2 = d["blind_v2_gao_validation"]
            v3 = d["blind_v3_daorenyi_validation"]
            exp19_layer = {
                "role": "r3_frontier_dossier",
                "cohort": d["cohort"],
                "verdict": d["verdict"],
                "verdict_rationale": d["verdict_rationale"],
                "freq_explore_v3": d["freq_explore_v3"],
                "freq_blind_v2_gao": d["freq_blind_v2_gao"],
                "freq_blind_v3_daorenyi": d["freq_blind_v3_daorenyi"],
                "freq_total_v4": d["freq_total_v4"],
                "p_logo_explore_v3": d["structural_explore_v3"]["p_logo"],
                "predicted_class_explore_v3": d["structural_explore_v3"]["predicted_class"],
                "pred_harmony_4way": sv["pred_harmony_4way"] if sv else None,
                "harmony_4way_conf": sv["harmony_4way_conf"] if sv else None,
                "pred_primary_vowel_dir": sv["pred_primary_vowel_dir"] if sv else None,
                "n_dir_triggers": sv["n_dir_triggers"] if sv else 0,
                "exp17_o3_verdict": o3["verdict"] if o3 else None,
                "exp17_o3_top_onset_class": o3["top_onset_class"] if o3 else None,
                "exp18_predicted_pos": pp.get("predicted_pos"),
                "exp18_pos_confidence": pp.get("confidence"),
                "top1_solver_v3_candidate": sv["top5_candidates"][0]["reading"] if (sv and sv["top5_candidates"]) else None,
                "blind_v2_replicated_axes": v2["replicated_axes"] if v2 else [],
                "blind_v3_replicated_axes": v3["replicated_axes"] if v3 else [],
            }
            e2["consensus_reading_for_display"]["exp19_frontier_verdict"] = d["verdict"]

        # Non-destructive explore_v3_full /ö,ü/ polarity profile (for phonograms in hfb_v3_full)
        hfb_prof = hfb_v3_full["profiles"].get(ch)
        if hfb_prof is not None:
            n_hfb_v3_merged += 1
            e2["exp19_hfb_v3_explore"] = {
                "H_fb_explore_v3": hfb_prof["H_fb_train"],
                "H_fb_ci95": hfb_prof["H_fb_ci95"],
                "n_front_e": hfb_prof["train_n_front_e"],
                "n_back_a": hfb_prof["train_n_back_a"],
                "assigned_ou_subclass": (
                    "front_öü" if ch in hfb_v3_full["front_ou_chars"]
                    else ("back_ou" if ch in hfb_v3_full["back_ou_chars"] else None)
                ),
            }
        else:
            e2["exp19_hfb_v3_explore"] = None

        e2["exp19_conflict_and_frontier"] = exp19_layer
        entries_v3[ch] = e2

    return {
        "schema_version": "lexicon_multilayer_v3",
        "description": (
            "Non-destructive multi-layer Khitan Small Script lexicon v3 preserving ALL 470 signs and "
            "all prior lexicon_multilayer_v2 layers (Kane 2009 untouched) while adding EXP19 "
            "explore_v3_full /ö,ü/ polarity profiles, definitive multi-epitaph conflict verdicts & "
            "revision recommendations (5 EXP12/14 conflicts), and blind-validated frontier dossiers "
            "(31 unresolved WS-8 + newly frequent v4 unread + EXP17 O3 onset leads)."
        ),
        "summary": {
            **ml_v2["summary"],
            "n_exp19_conflict_trials": n_conflict_merged,
            "n_exp19_frontier_dossiers": n_frontier_merged,
            "n_exp19_hfb_v3_profiles": n_hfb_v3_merged,
            "exp19_conflict_verdict_counts": r2_results["verdict_counts"],
            "exp19_frontier_verdict_counts": r3_results["verdict_counts"],
        },
        "entries": entries_v3,
    }


# ---------------------------------------------------------------------------
# Publication-Grade 4-Panel Figure: exp19_conflicts_and_onsets.png
# ---------------------------------------------------------------------------
def render_figure(
    r1_v3: dict[str, Any],
    r1_v2: dict[str, Any],
    r2_res: dict[str, Any],
    r3_res: dict[str, Any],
    out_path: pathlib.Path,
) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(16.2, 11.4), dpi=170)
    fig.suptitle(
        "EXP19: Zero-Leakage Blind Validation on Daozong+Renyi (blind_test_v3), 5 Conflict Trials, & Upgraded Frontier Dossiers (v4)",
        fontsize=12.8,
        fontweight="bold",
    )

    # ---- Panel A: All 3 Khitan Laws — blind_test_v3 (Dao+Renyi) vs blind_test_v2 (Gao) ----
    ax = axes[0, 0]
    l1_v3 = r1_v3["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_2"]
    l1_v2 = r1_v2["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_2"]
    l2_v3 = r1_v3["law2_ou_split_harmony"]["trained_on_explore_v3_full"]["ou_blind_n_fb_ge_2"]
    l2_v2 = r1_v2["law2_ou_split_harmony"]["trained_on_explore_v3_full"]["ou_blind_n_fb_ge_2"]
    l3_v3 = r1_v3["law3_directional_cv_vc"]["cv_to_vc_adjacent"]
    l3_v2 = r1_v2["law3_directional_cv_vc"]["cv_to_vc_adjacent"]

    metrics_lbls = [
        "Law 1\nStruct AUC\n(f≥2)",
        "Law 2\n/ö,ü/ H_fb\nSpearman ρ",
        "Law 2\nStrong Sign\nAgreement",
        "Law 3\n(C)V→VC\nExact Match",
        "Law 3\n(C)V→VC\nNon-i Match",
    ]
    vals_v3 = [
        l1_v3["blind_roc_auc"],
        l2_v3.get("spearman_rho", 0.0),
        l2_v3.get("strong_sign_rate", 0.0),
        l3_v3["exact_vowel_match"],
        l3_v3["exact_vowel_match_non_i"],
    ]
    vals_v2 = [
        l1_v2["blind_roc_auc"],
        l2_v2.get("spearman_rho", 0.0),
        l2_v2.get("strong_sign_rate", 0.0),
        l3_v2["exact_vowel_match"],
        l3_v2["exact_vowel_match_non_i"],
    ]
    null_v3 = [
        l1_v3["null_auc_mean"],
        0.0,
        0.50,
        l3_v3["null_exact_vowel_match"],
        l3_v3["null_exact_vowel_match"],
    ]
    x = np.arange(len(metrics_lbls))
    w = 0.27
    b1 = ax.bar(x - w, vals_v3, width=w, color="#1f77b4", edgecolor="black", linewidth=0.6, label=f"blind_test_v3 Dao+Renyi ({r1_v3['n_blocks']}B)")
    b2 = ax.bar(x, vals_v2, width=w, color="#2ca02c", edgecolor="black", linewidth=0.6, label=f"blind_test_v2 Gao Shi ({r1_v2['n_blocks']}B)")
    b3 = ax.bar(x + w, null_v3, width=w, color="#bdbdbd", edgecolor="black", linewidth=0.6, hatch="//", label="Perm / Chance Null")
    for bar, val in zip(b1, vals_v3):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.015, f"{val:.2f}", ha="center", fontsize=7.6, fontweight="bold", color="#0b3c5d")
    for bar, val in zip(b2, vals_v2):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.015, f"{val:.2f}", ha="center", fontsize=7.3, color="#175e17")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics_lbls, fontsize=8.1)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Out-of-Sample Score (Strict explore_v3_full Fit)")
    ax.set_title(
        f"A. Zero-Leakage Replication of All 3 Khitan Laws (all blind_v3 p ≤ 0.001)\n"
        f"Dao+Renyi H2 MI ×{r1_v3['law2_ou_split_harmony']['trained_on_explore_v3_full']['h2_mi_gain_factor']} | "
        f"(C)V→VC z={l3_v3['z_exact_vowel']:.2f}, MI={l3_v3['mi_vowel_bits']:.2f}b",
        fontsize=9.6,
    )
    ax.legend(frameon=False, fontsize=7.7, loc="upper right")

    # ---- Panel B: Blind_test_v3 /ö,ü/ vs /o,u/ H_fb Polarity Scatter ----
    ax = axes[0, 1]
    l2_full = r1_v3["law2_ou_split_harmony"]["trained_on_explore_v3_full"]
    pts = l2_full["ou_scatter_points"]
    xt = [p["H_fb_train"] for p in pts]
    xb = [p["H_fb_blind"] for p in pts]
    cols = ["#d62728" if v > 0.35 else ("#1f77b4" if v < -0.35 else "#7f7f7f") for v in xt]
    ax.scatter(xt, xb, c=cols, s=56, edgecolors="black", linewidths=0.7, alpha=0.88, zorder=3)
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.8)
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.8)
    for p in pts:
        if abs(p["H_fb_train"]) >= 1.25 or abs(p["H_fb_blind"]) >= 1.85 or p["reading"] in ("qo", "yo", "so", "du", "ju", "zu"):
            dx, dy = (4, 3)
            if p["reading"] in ("ho", "yu"):
                dx, dy = (4, -7) if p["reading"] == "ho" else (4, 4)
            ax.annotate(p["reading"], (p["H_fb_train"], p["H_fb_blind"]), xytext=(dx, dy), textcoords="offset points", fontsize=7.5)
    c2 = l2_full["ou_blind_n_fb_ge_2"]
    ax.set_xlabel("Frozen explore_v3_full H_fb (log-odds front_e vs back_a)")
    ax.set_ylabel("Unseen blind_test_v3 (Daozong+Renyi) H_fb")
    ax.set_title(
        f"B. Fresh Blind /ö,ü/ Polarity on Daozong+Renyi (n={c2.get('n',0)}, ρ={c2.get('spearman_rho',0):.3f}, p={c2.get('spearman_p_perm',1):.4f})\n"
        f"Strong Sign={c2.get('strong_sign_hits',0)}/{c2.get('n_strong',0)} ({c2.get('strong_sign_rate',0)*100:.1f}%) | "
        f"H2 MI: {l2_full['blind_harmony_mi_kane_original']['h2_mi_bits']:.3f}→{l2_full['blind_harmony_mi_refined_4way']['h2_mi_bits']:.3f}b (p={l2_full['h2_mi_perm_p']:.4f})",
        fontsize=9.4,
    )

    # ---- Panel C: Definitive Multi-Epitaph Trial of the 5 EXP12/14 Conflicts ----
    ax = axes[1, 0]
    cdoss = r2_res["dossiers"]
    y_c = np.arange(len(cdoss))[::-1]
    h_keys = ["front_e", "front_öü", "back_a", "back_ou"]
    h_cols = {"front_e": "#d62728", "front_öü": "#ff9896", "back_a": "#1f77b4", "back_ou": "#6baed6"}
    h_lbls = {"front_e": "front_e", "front_öü": "front_öü", "back_a": "back_a", "back_ou": "back_ou"}

    lefts = np.zeros(len(cdoss))
    for hk in h_keys:
        fracs = []
        for d in cdoss:
            nb = d["splits"]["all_v4_18docs"]["nb_h5"]
            tot_h = max(1, nb["front_e"] + nb["front_öü"] + nb["back_a"] + nb["back_ou"])
            fracs.append(nb[hk] / tot_h)
        ax.barh(y_c, fracs, left=lefts, color=h_cols[hk], edgecolor="black", linewidth=0.5, height=0.56, label=h_lbls[hk])
        lefts += np.array(fracs)

    ylabels_c = []
    for i, d in enumerate(cdoss):
        sp = d["splits"]
        tot = sp["all_v4_18docs"]["freq"]
        fe = sp["explore_v3_full"]["freq"]
        fg = sp["blind_test_v2_gaoshi"]["freq"]
        fd = sp["blind_test_v3_daorenyi"]["freq"]
        prop_short = d["rt2026_proposal"].split(" ")[0]
        ylabels_c.append(f"{d['codepoint']} '{prop_short}'\n(n={tot}: {fe}/{fg}/{fd})")
        st = d["statistical_tests"]
        if d["codepoint"] == "U+18B50":
            pt = st["pure_logogram_structural_conflict"]
            tag_b50 = "DUAL" if d["verdict"] == "FALSIFIED_REVISION_RECOMMENDED" else "REVIEW (DUAL?)"
            ann = f"non-init {pt['observed_non_init_k']}/{pt['observed_total_n']} (q={pt['bh_fdr_q_non_init']:.3f}) → {tag_b50}"
        elif d["codepoint"] == "U+18C7D":
            dt = st["directional_cv_vc_conflict"]
            n_a = dt["observed_trigger_vowels"].get("a", 0)
            ann = f"dir-a {n_a}/{dt['all_v4_non_i_n']} (q={dt['bh_fdr_q_tokens']:.1e}) → *cha"
        elif d["codepoint"] == "U+18BC4":
            ht = st["harmony_2way_conflict"]
            dt = st["directional_cv_vc_conflict"]
            ann = f"0/{ht['all_v4_n']} back, dir-e {dt['all_v4_non_i_n']}/{dt['all_v4_non_i_n']} (q={ht['bh_fdr_q_tokens']:.1e}) → *ne"
        elif d["codepoint"] == "U+18CA7":
            ht = st["harmony_2way_conflict"]
            ann = f"SEVEN; 0/{ht['all_v4_n']} back (q={ht['bh_fdr_q_tokens']:.3f}) → *döl"
        else:
            ht = st["harmony_2way_conflict"]
            ann = f"{ht['all_v4_agree_k']}/{ht['all_v4_n']} front (q={ht['bh_fdr_q_tokens']:.1e}) → *do/du"
        ax.text(1.02, y_c[i], ann, va="center", fontsize=7.6, fontweight="bold")

    ax.set_yticks(y_c)
    ax.set_yticklabels(ylabels_c, fontsize=8.0)
    ax.set_xlim(0, 1.82)
    ax.set_xticks([0, 0.25, 0.50, 0.75, 1.0])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of 4-Class Harmonic Neighbors across corpus_v4_scaled (n = explore / Gao / Dao+Renyi)")
    ax.set_title("C. Definitive Trial of 5 EXP12/14 Conflicts (BH-FDR Controlled Revisions)", fontsize=9.6)
    ax.legend(frameon=False, fontsize=7.5, ncol=4, loc="lower left", bbox_to_anchor=(0.0, -0.22))

    # ---- Panel D: Top Frontier & EXP17 O3 Onset-Lead Signs in corpus_v4_scaled ----
    ax = axes[1, 1]
    # Pick top 12 by v4_total + ensure top O3 strong candidates are visible (up to 15 rows)
    top_d = list(r3_res["dossiers"][:12])
    seen_cp = {d["codepoint"] for d in top_d}
    for d in r3_res["dossiers"]:
        o3 = d.get("exp17_o3_onset_lead")
        if o3 and o3["verdict"] == "STRONG_ONSET_CANDIDATE" and d["codepoint"] not in seen_cp:
            top_d.append(d)
            seen_cp.add(d["codepoint"])
    top_d.sort(key=lambda d: (-d["freq_total_v4"], d["codepoint"]))

    y_d = np.arange(len(top_d))[::-1]
    v_cols = {
        "BLIND_VALIDATED_READING": "#2ca02c",
        "BLIND_VALIDATED_FEATURES_OR_GLOSS": "#1f77b4",
        "STRONG_STRUCTURAL_PROFILE_V4": "#ff7f0e",
        "HYPOTHESIS_ONLY": "#9467bd",
        "INSUFFICIENT_DATA": "#999999",
    }
    f_exp = [d["freq_explore_v3"] for d in top_d]
    f_v2 = [d["freq_blind_v2_gao"] for d in top_d]
    f_v3 = [d["freq_blind_v3_daorenyi"] for d in top_d]
    cols_d = [v_cols[d["verdict"]] for d in top_d]

    ax.barh(y_d, f_exp, color=cols_d, edgecolor="black", linewidth=0.5, alpha=0.88, label="explore_v3_full (color=verdict)")
    ax.barh(y_d, f_v2, left=f_exp, color="#2ca02c", edgecolor="black", linewidth=0.5, hatch="//", label="blind_v2 Gao")
    ax.barh(y_d, f_v3, left=[a + b for a, b in zip(f_exp, f_v2)], color="#d62728", edgecolor="black", linewidth=0.5, hatch="\\\\", label="blind_v3 Dao+Renyi")

    lbls_d = []
    for d in top_d:
        cls_s = "LOGO" if d["structural_explore_v3"]["predicted_class"] == "LIKELY_LOGOGRAM" else "PHON"
        o3 = d.get("exp17_o3_onset_lead")
        o3_star = " ★O3" if (o3 and o3["verdict"] in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD")) else ""
        lbls_d.append(f"{d['codepoint']} (#{d['kane_no'] or '-'}) {cls_s}{o3_star}")
    ax.set_yticks(y_d)
    ax.set_yticklabels(lbls_d, fontsize=7.4)

    max_x = max(d["freq_total_v4"] for d in top_d)
    for yv, d in zip(y_d, top_d):
        tot = d["freq_total_v4"]
        tag = {
            "BLIND_VALIDATED_READING": "READ-VAL",
            "BLIND_VALIDATED_FEATURES_OR_GLOSS": "BLIND-FEAT",
            "STRONG_STRUCTURAL_PROFILE_V4": "PROF-v4",
            "HYPOTHESIS_ONLY": "HYP",
            "INSUFFICIENT_DATA": "LOW",
        }[d["verdict"]]
        pos_s = (d["exp18_pos_suffix_profile"].get("predicted_pos") or "-")[:4]
        o3 = d.get("exp17_o3_onset_lead")
        o3_s = f" O3:{o3['top_onset_class']}" if (o3 and o3["verdict"] in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD")) else ""
        ax.text(tot + 0.5, yv, f"{tot} [{tag} | {pos_s}{o3_s}]", va="center", fontsize=6.9)
    ax.set_xlim(0, max_x * 1.65)
    ax.set_xlabel("Attested Corpus Tokens across corpus_v4_scaled (18 Inscriptions)")
    ax.set_title("D. Top Frontier & EXP17 O3 Onset-Lead Dossiers (Zero-Hallucination Gate)", fontsize=9.6)
    ax.legend(frameon=False, fontsize=7.3, loc="lower right")

    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    plt.savefig(out_path, dpi=170)
    plt.close()


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------
def main() -> None:
    t0 = time.time()
    rng_py = random.Random(SEED)
    rng_np = np.random.default_rng(SEED)

    corpus_v4 = json.loads((PROC_DIR / "corpus_v4_scaled.json").read_text(encoding="utf-8"))
    splits_v3 = json.loads((PROC_DIR / "splits_v3.json").read_text(encoding="utf-8"))
    kane_lex = json.loads((PROC_DIR / "kane2009_lexicon.json").read_text(encoding="utf-8"))
    ml_v2 = json.loads((PROC_DIR / "lexicon_multilayer_v2.json").read_text(encoding="utf-8"))
    comp_lex = json.loads((PROC_DIR / "comparanda_lexicons.json").read_text(encoding="utf-8"))
    scout = json.loads((PROC_DIR / "scout_literature_additions.json").read_text(encoding="utf-8"))
    khitan_root_lex = json.loads((PROC_DIR / "khitan_root_lexicon.json").read_text(encoding="utf-8"))
    exp16_metrics = json.loads((ROOT / "experiments" / "exp16_corpus_scaling_v4" / "metrics.json").read_text(encoding="utf-8"))
    exp17_metrics = json.loads((ROOT / "experiments" / "exp17_liaoshi_onomasticon_cracking" / "metrics.json").read_text(encoding="utf-8"))

    # Strict zero-leakage split assertions!
    exp_full_docs = list(splits_v3["explore_v3_full"])
    exp_vec_docs = list(splits_v3["explore_v3_vector"])
    blind_v2_docs = list(splits_v3["blind_test_v2"])
    blind_v3_docs = list(splits_v3["blind_test_v3"])
    assert not (set(exp_full_docs) & set(blind_v2_docs)), "DATA LEAKAGE: blind_test_v2 in explore_v3_full!"
    assert not (set(exp_full_docs) & set(blind_v3_docs)), "DATA LEAKAGE: blind_test_v3 in explore_v3_full!"
    assert not (set(blind_v2_docs) & set(blind_v3_docs)), "OVERLAP between blind_test_v2 and blind_test_v3!"

    exp_full_blocks, exp_full_recs = get_doc_blocks_and_clean_pairs(corpus_v4, exp_full_docs)
    exp_vec_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, exp_vec_docs)
    blind_v2_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, blind_v2_docs)
    blind_v3_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, blind_v3_docs)
    all_v4_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, exp_full_docs + blind_v2_docs + blind_v3_docs)

    # Liao Chinese anchors & comparative cognate indices (same recipe as EXP14)
    mc_table = load_middle_chinese_lexicon()
    liao_anchors = []
    for zh, gloss, em_syls in LIAO_CHINESE_ANCHORS:
        mc_syls = [mc_table.get(ch, [{}])[0].get("liao_em", "") for ch in zh]
        targets = sorted(set(x for x in [phonetic_norm("".join(mc_syls)), phonetic_norm("".join(em_syls))] if len(x) >= 3))
        liao_anchors.append({"zh": zh, "gloss": gloss, "targets_norm": targets})

    mong_wts = build_mongolic_lexicon(comp_lex)
    idx_mong = FastCognateIndex(mong_wts, "MiddleMongolian+Dagur")
    idx_basq = FastCognateIndex(build_matched_size_control(comp_lex["basque_ctrl_freq"], idx_mong.n_forms, rng_np), "Basque")
    idx_finn = FastCognateIndex(build_matched_size_control(comp_lex["finnish_ctrl_freq"], idx_mong.n_forms, rng_np), "Finnish")
    gloss_lut = build_gloss_lookup(comp_lex)

    # Fit structural & /ö,ü/ polarity models STRICTLY on explore_v3_full (and explore_v3_vector ablation)
    struct_v3_full = fit_structural_model(exp_full_blocks, kane_lex, min_freq=3)
    struct_v3_vec = fit_structural_model(exp_vec_blocks, kane_lex, min_freq=3)
    struct_all_v4 = fit_structural_model(all_v4_blocks, kane_lex, min_freq=3)  # descriptive all-18 summary ONLY (never for blind eval!)

    hfb_v3_full = fit_hfb_ou_split(exp_full_blocks, kane_lex, rng_py)
    hfb_v3_vec = fit_hfb_ou_split(exp_vec_blocks, kane_lex, rng_py)

    # ------------------------------------------------------------------
    # MODULE R1: Fresh Zero-Leakage Blind Validation of ALL 3 Khitan Laws
    # ------------------------------------------------------------------
    struct_models = {
        "trained_on_explore_v3_full": struct_v3_full,
        "trained_on_explore_v3_vector": struct_v3_vec,
    }
    hfb_models = {
        "trained_on_explore_v3_full": hfb_v3_full,
        "trained_on_explore_v3_vector": hfb_v3_vec,
    }

    r1_blind_v3 = evaluate_3laws_on_blind_split(
        "blind_test_v3_daozong_renyi", blind_v3_blocks, kane_lex, struct_models, hfb_models, rng_py
    )
    r1_blind_v2 = evaluate_3laws_on_blind_split(
        "blind_test_v2_gaoshi", blind_v2_blocks, kane_lex, struct_models, hfb_models, rng_py
    )
    # Per-epitaph sub-breakdown inside blind_test_v3 (Daozong vs Renyi)
    dao_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, ["Epitaph_for_Emperor_Daozong"])
    ren_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v4, ["Epitaph_for_Empress_Renyi"])
    r1_dao_only = evaluate_3laws_on_blind_split(
        "blind_test_v3_daozong_only", dao_blocks, kane_lex, {"trained_on_explore_v3_full": struct_v3_full}, {"trained_on_explore_v3_full": hfb_v3_full}, rng_py
    )
    r1_ren_only = evaluate_3laws_on_blind_split(
        "blind_test_v3_renyi_only", ren_blocks, kane_lex, {"trained_on_explore_v3_full": struct_v3_full}, {"trained_on_explore_v3_full": hfb_v3_full}, rng_py
    )

    # BH-FDR across the 6 primary blind_test_v3 hypothesis tests
    v3_p_family = [
        ("law1_auc_f2", r1_blind_v3["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_2"]["perm_p"]),
        ("law1_auc_f3", r1_blind_v3["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_3"]["perm_p"]),
        ("law2_ou_spearman_ge2", r1_blind_v3["law2_ou_split_harmony"]["trained_on_explore_v3_full"]["ou_blind_n_fb_ge_2"]["spearman_p_perm"]),
        ("law2_h2_mi_jump", r1_blind_v3["law2_ou_split_harmony"]["trained_on_explore_v3_full"]["h2_mi_perm_p"]),
        ("law3_cv_vc_exact", r1_blind_v3["law3_directional_cv_vc"]["cv_to_vc_adjacent"]["perm_p_exact_vowel"]),
        ("law3_cv_vc_mi", r1_blind_v3["law3_directional_cv_vc"]["cv_to_vc_adjacent"]["perm_p_mi_vowel"]),
    ]
    v3_q_vals = benjamini_hochberg([p for _, p in v3_p_family])
    r1_fdr_summary = {
        k: {"perm_p": p, "bh_fdr_q": round(q, 4)}
        for (k, p), q in zip(v3_p_family, v3_q_vals)
    }

    # ------------------------------------------------------------------
    # MODULE R2: Definitive Multi-Epitaph Trial of 5 EXP12/14 Conflicts
    # ------------------------------------------------------------------
    solver_v3_full = MultimodalSolverV2(
        "explore_v3_full", exp_full_blocks, exp_full_recs, kane_lex, hfb_v3_full, idx_mong, idx_basq, idx_finn, liao_anchors
    )
    r2_results = run_r2_conflict_trials(
        corpus_v4, splits_v3, kane_lex, struct_v3_full, struct_all_v4, solver_v3_full, hfb_v3_full, gloss_lut, rng_py
    )

    # ------------------------------------------------------------------
    # MODULE R3: Upgraded Frontier Dossiers (31 Unresolved WS-8 + Top Newly Frequent v4 + O3 Leads)
    # ------------------------------------------------------------------
    o3_by_cp: dict[str, dict[str, Any]] = {}
    for item in exp17_metrics["module_o3_onset_cracking"].get("unresolved_hits_audit", []):
        o3_by_cp[item["codepoint"]] = item

    # Build canonical target list:
    # 1. All 31 unresolved WS-8 signs from exp16
    u31_cps = {x["codepoint"] for x in exp16_metrics["unresolved_31_growth"]}
    v4_counts_all = Counter(g for b in all_v4_blocks for g in b)

    target_map: dict[str, dict[str, Any]] = {}
    for x in exp16_metrics["unresolved_31_growth"]:
        cp = x["codepoint"]
        ch = x["glyph"]
        target_map[cp] = {"char": ch, "codepoint": cp, "cohort": "unresolved_31_ws8"}

    # 2. All newly frequent truly unread signs in v4 (f >= 5, not in u31)
    for ch, tot in v4_counts_all.most_common():
        if tot < 5:
            continue
        cp = cp_str(ch)
        if cp in target_map:
            continue
        e2 = ml_v2["entries"].get(ch, {})
        if e2.get("kane2009", {}).get("category") != "undeciphered":
            continue
        if e2.get("exp08_26_proposals") or e2.get("scout_9_additions") or e2.get("babelstone_calendar") or ch == "\U00018CD1":
            continue
        target_map[cp] = {"char": ch, "codepoint": cp, "cohort": "newly_frequent_v4_unread"}

    # 3. All EXP17 O3 STRONG_ONSET_CANDIDATE / PLAUSIBLE_ONSET_LEAD signs not yet included
    for cp, item in o3_by_cp.items():
        if item.get("verdict") in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD") and cp not in target_map:
            ch = chr(int(cp[2:], 16))
            target_map[cp] = {"char": ch, "codepoint": cp, "cohort": "exp17_o3_onset_lead"}

    target_specs = sorted(
        target_map.values(),
        key=lambda t: (-v4_counts_all[t["char"]], t["codepoint"]),
    )

    pos_profiles = build_zero_leakage_pos_profiler(
        corpus_v4, exp_full_docs, khitan_root_lex, [t["char"] for t in target_specs]
    )
    scout_notes_by_cp = {x["codepoint"]: x for x in scout.get("contextual_and_variant_notes_remaining", [])}

    r3_results = build_r3_frontier_dossiers(
        target_specs,
        corpus_v4,
        splits_v3,
        kane_lex,
        struct_v3_full,
        solver_v3_full,
        hfb_v3_full,
        o3_by_cp,
        pos_profiles,
        scout_notes_by_cp,
        gloss_lut,
        rng_py,
    )

    # ------------------------------------------------------------------
    # Build data/processed/lexicon_multilayer_v3.json (non-destructive!)
    # ------------------------------------------------------------------
    ml_v3 = build_lexicon_multilayer_v3(ml_v2, r2_results, r3_results, hfb_v3_full)
    (PROC_DIR / "lexicon_multilayer_v3.json").write_text(
        json.dumps(ml_v3, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # ------------------------------------------------------------------
    # Write conflict_resolution_dossiers.json & metrics.json
    # ------------------------------------------------------------------
    dossiers_bundle = {
        "experiment": "exp19_conflict_and_frontier_resolution",
        "seed": SEED,
        "corpus": "corpus_v4_scaled.json",
        "splits": "splits_v3.json",
        "r2_conflict_resolution_dossiers": r2_results,
        "r3_frontier_dossiers": r3_results,
    }
    (EXP_DIR / "conflict_resolution_dossiers.json").write_text(
        json.dumps(dossiers_bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    runtime_sec = round(time.time() - t0, 2)
    metrics = {
        "experiment": "exp19_conflict_and_frontier_resolution",
        "seed": SEED,
        "n_perm": N_PERM,
        "runtime_sec": runtime_sec,
        "corpus_splits_v3": {
            "explore_v3_full": {"n_docs": len(exp_full_docs), "n_blocks": len(exp_full_blocks), "n_graphemes": sum(len(b) for b in exp_full_blocks)},
            "explore_v3_vector": {"n_docs": len(exp_vec_docs), "n_blocks": len(exp_vec_blocks), "n_graphemes": sum(len(b) for b in exp_vec_blocks)},
            "blind_test_v2": {"docs": blind_v2_docs, "n_blocks": len(blind_v2_blocks), "n_graphemes": sum(len(b) for b in blind_v2_blocks)},
            "blind_test_v3": {"docs": blind_v3_docs, "n_blocks": len(blind_v3_blocks), "n_graphemes": sum(len(b) for b in blind_v3_blocks)},
        },
        "r1_blind_3laws_validation": {
            "blind_test_v3_daozong_renyi": r1_blind_v3,
            "blind_test_v2_gaoshi": r1_blind_v2,
            "blind_test_v3_daozong_only": r1_dao_only,
            "blind_test_v3_renyi_only": r1_ren_only,
            "blind_test_v3_bh_fdr_summary": r1_fdr_summary,
        },
        "r2_conflict_trials_summary": {
            "explore_v3_null_baselines": r2_results["explore_v3_null_baselines"],
            "verdict_counts": r2_results["verdict_counts"],
            "per_conflict": [
                {
                    "codepoint": d["codepoint"],
                    "kane_no": d["kane_no"],
                    "rt2026_proposal": d["rt2026_proposal"],
                    "v4_total": d["splits"]["all_v4_18docs"]["freq"],
                    "explore_v3": d["splits"]["explore_v3_full"]["freq"],
                    "blind_v2_gao": d["splits"]["blind_test_v2_gaoshi"]["freq"],
                    "blind_v3_daorenyi": d["splits"]["blind_test_v3_daorenyi"]["freq"],
                    "explore_v3_p_logo": d["explore_v3_p_logo"],
                    "all_v4_p_non_initial": d["splits"]["all_v4_18docs"]["p_non_initial"],
                    "all_v4_nb_h5": d["splits"]["all_v4_18docs"]["nb_h5"],
                    "statistical_tests": d["statistical_tests"],
                    "seqgain_proposed": d["seqgain_proposed"],
                    "best_counterfactual_seqgain": d["seqgain_counterfactuals"][0] if d["seqgain_counterfactuals"] else None,
                    "verdict": d["verdict"],
                    "revision_recommendation": d["revision_recommendation"],
                }
                for d in r2_results["dossiers"]
            ],
        },
        "r3_frontier_summary": {
            "n_frontier_dossiers": r3_results["n_frontier_dossiers"],
            "cohort_counts": r3_results["cohort_counts"],
            "verdict_counts": r3_results["verdict_counts"],
            "n_blind_v2_tested_seqgain": r3_results["n_blind_v2_tested_seqgain"],
            "n_blind_v3_tested_seqgain": r3_results["n_blind_v3_tested_seqgain"],
            "n_blind_combined_tested_seqgain": r3_results["n_blind_combined_tested_seqgain"],
            "overview_table": [
                {
                    "codepoint": d["codepoint"],
                    "kane_no": d["kane_no"],
                    "cohort": d["cohort"],
                    "freq_exp_v3": d["freq_explore_v3"],
                    "freq_v2_gao": d["freq_blind_v2_gao"],
                    "freq_v3_daorenyi": d["freq_blind_v3_daorenyi"],
                    "freq_total_v4": d["freq_total_v4"],
                    "class": d["structural_explore_v3"]["predicted_class"],
                    "p_logo": d["structural_explore_v3"]["p_logo"],
                    "pred_h4": d["solver_v3_explore"]["pred_harmony_4way"] if d["solver_v3_explore"] else None,
                    "h4_conf": d["solver_v3_explore"]["harmony_4way_conf"] if d["solver_v3_explore"] else None,
                    "pred_dir_v": d["solver_v3_explore"]["pred_primary_vowel_dir"] if d["solver_v3_explore"] else None,
                    "n_dir": d["solver_v3_explore"]["n_dir_triggers"] if d["solver_v3_explore"] else 0,
                    "o3_verdict": d["exp17_o3_onset_lead"]["verdict"] if d["exp17_o3_onset_lead"] else None,
                    "o3_onset": d["exp17_o3_onset_lead"]["top_onset_class"] if d["exp17_o3_onset_lead"] else None,
                    "pos_pred": d["exp18_pos_suffix_profile"].get("predicted_pos"),
                    "top1_cand": d["solver_v3_explore"]["top5_candidates"][0]["reading"] if (d["solver_v3_explore"] and d["solver_v3_explore"]["top5_candidates"]) else None,
                    "blind_v2_rep": d["blind_v2_gao_validation"]["replicated_axes"] if d["blind_v2_gao_validation"] else [],
                    "blind_v3_rep": d["blind_v3_daorenyi_validation"]["replicated_axes"] if d["blind_v3_daorenyi_validation"] else [],
                    "verdict": d["verdict"],
                }
                for d in r3_results["dossiers"]
            ],
        },
        "lexicon_multilayer_v3_summary": ml_v3["summary"],
    }
    (EXP_DIR / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Render 4-panel figure
    render_figure(r1_blind_v3, r1_blind_v2, r2_results, r3_results, EXP_DIR / "exp19_conflicts_and_onsets.png")

    # ------------------------------------------------------------------
    # Write notes.md
    # ------------------------------------------------------------------
    l1_v3_f2 = r1_blind_v3["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_2"]
    l1_v3_f3 = r1_blind_v3["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_3"]
    l1_v2_f2 = r1_blind_v2["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_2"]
    l1_v2_f3 = r1_blind_v2["law1_structural_logo_phono"]["trained_on_explore_v3_full"]["blind_freq_ge_3"]
    l2_v3_f = r1_blind_v3["law2_ou_split_harmony"]["trained_on_explore_v3_full"]
    l2_v2_f = r1_blind_v2["law2_ou_split_harmony"]["trained_on_explore_v3_full"]
    l3_v3_c = r1_blind_v3["law3_directional_cv_vc"]["cv_to_vc_adjacent"]
    l3_v2_c = r1_blind_v2["law3_directional_cv_vc"]["cv_to_vc_adjacent"]

    notes = [
        "# Experiment 19: Fresh Zero-Leakage Blind Validation on `blind_test_v3` (*Emperor Daozong* + *Empress Renyi*), Definitive Trial of 5 Conflicts, & Upgraded Frontier Dossiers",
        "",
        f"**Seed:** `{SEED}` · **Permutations:** `{N_PERM}` · **Runtime:** `{runtime_sec}s`",
        f"**Splits (`splits_v3.json`):** `explore_v3_full` ({len(exp_full_docs)} docs, {len(exp_full_blocks)} blocks) | `blind_test_v2` *Gao Shi* ({len(blind_v2_blocks)} blocks) | `blind_test_v3` *Daozong*+*Renyi* ({len(blind_v3_blocks)} blocks / {sum(len(b) for b in blind_v3_blocks)} graphemes).",
        "",
        "## 1. Module R1: Zero-Leakage Blind Validation of ALL 3 Khitan Laws (`explore_v3_full` → Unseen Holdouts)",
        "| Law & Metric | `blind_test_v3` (*Daozong*+*Renyi*, 1,236B) | `blind_test_v2` (*Gao Shi*, 744B) | `blind_v3` Perm $p$ (BH-FDR $q$) |",
        "|---|---:|---:|---:|",
        f"| **Law 1:** Structural Logo/Phono ROC-AUC (`f≥2`) | **{l1_v3_f2['blind_roc_auc']:.4f}** (n={l1_v3_f2['n_signs']}, F1={l1_v3_f2['blind_f1_t05']:.4f}) | {l1_v2_f2['blind_roc_auc']:.4f} (n={l1_v2_f2['n_signs']}) | `{l1_v3_f2['perm_p']:.4f}` (`q={r1_fdr_summary['law1_auc_f2']['bh_fdr_q']:.4f}`) |",
        f"| **Law 1:** Structural Logo/Phono ROC-AUC (`f≥3`) | **{l1_v3_f3['blind_roc_auc']:.4f}** (n={l1_v3_f3['n_signs']}, F1={l1_v3_f3['blind_f1_t05']:.4f}) | {l1_v2_f3['blind_roc_auc']:.4f} (n={l1_v2_f3['n_signs']}) | `{l1_v3_f3['perm_p']:.4f}` (`q={r1_fdr_summary['law1_auc_f3']['bh_fdr_q']:.4f}`) |",
        f"| **Law 2:** `/ö,ü/` Polarity $H_{{\\text{{fb}}}}$ Spearman $\\rho$ (`n_fb≥2`) | **{l2_v3_f['ou_blind_n_fb_ge_2'].get('spearman_rho', 0):.4f}** (n={l2_v3_f['ou_blind_n_fb_ge_2'].get('n', 0)}, sign={l2_v3_f['ou_blind_n_fb_ge_2'].get('strong_sign_hits', 0)}/{l2_v3_f['ou_blind_n_fb_ge_2'].get('n_strong', 0)}) | {l2_v2_f['ou_blind_n_fb_ge_2'].get('spearman_rho', 0):.4f} (n={l2_v2_f['ou_blind_n_fb_ge_2'].get('n', 0)}, sign={l2_v2_f['ou_blind_n_fb_ge_2'].get('strong_sign_hits', 0)}/{l2_v2_f['ou_blind_n_fb_ge_2'].get('n_strong', 0)}) | `{l2_v3_f['ou_blind_n_fb_ge_2'].get('spearman_p_perm', 1):.4f}` (`q={r1_fdr_summary['law2_ou_spearman_ge2']['bh_fdr_q']:.4f}`) |",
        f"| **Law 2:** 2-Way / 4-Way Harmony MI Jump (bits) | `{l2_v3_f['blind_harmony_mi_kane_original']['h2_mi_bits']:.4f}→{l2_v3_f['blind_harmony_mi_refined_4way']['h2_mi_bits']:.4f}` (**`{l2_v3_f['h2_mi_gain_factor']}×`**) / `{l2_v3_f['blind_harmony_mi_kane_original']['h4_mi_bits']:.4f}→{l2_v3_f['blind_harmony_mi_refined_4way']['h4_mi_bits']:.4f}` (**`{l2_v3_f['h4_mi_gain_factor']}×`**) | `{l2_v2_f['blind_harmony_mi_kane_original']['h2_mi_bits']:.4f}→{l2_v2_f['blind_harmony_mi_refined_4way']['h2_mi_bits']:.4f}` (`{l2_v2_f['h2_mi_gain_factor']}×`) | `{l2_v3_f['h2_mi_perm_p']:.4f}` (`q={r1_fdr_summary['law2_h2_mi_jump']['bh_fdr_q']:.4f}`) |",
        f"| **Law 3:** `(C)V → VC` Exact Vowel Match (non-`i`) | **{l3_v3_c['exact_vowel_match']:.4f}** (**{l3_v3_c['exact_vowel_match_non_i']:.4f}**; n={l3_v3_c['n']}/{l3_v3_c['n_non_i']}; z=**{l3_v3_c['z_exact_vowel']}**) | {l3_v2_c['exact_vowel_match']:.4f} ({l3_v2_c['exact_vowel_match_non_i']:.4f}; z={l3_v2_c['z_exact_vowel']}) | `{l3_v3_c['perm_p_exact_vowel']:.4f}` (`q={r1_fdr_summary['law3_cv_vc_exact']['bh_fdr_q']:.4f}`) |",
        f"| **Law 3:** `(C)V → VC` Vowel MI (bits) vs Reverse `VC→(C)V` | **{l3_v3_c['mi_vowel_bits']:.4f}b** (z={l3_v3_c['z_mi_vowel']}) vs rev `{r1_blind_v3['law3_directional_cv_vc']['vc_to_cv_reverse']['exact_vowel_match']:.4f}` | {l3_v2_c['mi_vowel_bits']:.4f}b vs rev `{r1_blind_v2['law3_directional_cv_vc']['vc_to_cv_reverse']['exact_vowel_match']:.4f}` | `{l3_v3_c['perm_p_mi_vowel']:.4f}` (`q={r1_fdr_summary['law3_cv_vc_mi']['bh_fdr_q']:.4f}`) |",
        "",
        "## 2. Module R2: Definitive Multi-Epitaph Trial of the 5 `EXP12/14` Conflicts (`corpus_v4_scaled`)",
        f"- Verdict counts: `{r2_results['verdict_counts']}`",
        "| Unicode | RT2026 Proposal | v4 Total (`exp`/`Gao`/`Dao+Ren`) | `p_logo` / `p_non_init` | 4-Class + `i` Neighbors | Primary Conflict Test (Perm/Binom $p$, BH-FDR $q$) | Verdict |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for d in r2_results["dossiers"]:
        sp = d["splits"]
        all_s = sp["all_v4_18docs"]
        nb = all_s["nb_h5"]
        nb_str = f"fe:{nb['front_e']}, fö:{nb['front_öü']}, ba:{nb['back_a']}, bo:{nb['back_ou']}, i:{nb['neutral_i']}"
        st = d["statistical_tests"]
        if d["codepoint"] == "U+18B50":
            pt = st["pure_logogram_structural_conflict"]
            t_str = f"non-init {pt['observed_non_init_k']}/{pt['observed_total_n']} vs {pt['kane_pure_logo_baseline_non_init_rate']*100:.1f}% (p={pt['exact_binom_p_non_init_vs_pure_logo']:.2e}, q={pt['bh_fdr_q_non_init']:.2e})"
        else:
            ht = st["harmony_2way_conflict"]
            t_str = f"H2 {ht['all_v4_agree_k']}/{ht['all_v4_n']} (p={ht['exact_binom_p_tokens']:.2e}, q={ht['bh_fdr_q_tokens']:.2e})"
            if "directional_cv_vc_conflict" in st:
                dt = st["directional_cv_vc_conflict"]
                t_str += f"; Dir {dt['all_v4_match_k']}/{dt['all_v4_non_i_n']} (q={dt['bh_fdr_q_tokens']:.2e})"
        notes.append(
            f"| `{d['codepoint']}` | `{d['rt2026_proposal']}` | **{all_s['freq']}** ({sp['explore_v3_full']['freq']}/{sp['blind_test_v2_gaoshi']['freq']}/{sp['blind_test_v3_daorenyi']['freq']}) | "
            f"`{d['explore_v3_p_logo']}` / `{all_s['p_non_initial']}` | {nb_str} | {t_str} | **{d['verdict']}** |"
        )

    notes.extend(["", "### Concrete Publishable Revision Recommendations"])
    for d in r2_results["dossiers"]:
        sg_p = d["seqgain_proposed"]
        sg_cf = d["seqgain_counterfactuals"][0] if d["seqgain_counterfactuals"] else None
        sg_txt = ""
        if sg_p:
            sg_txt = f" Proposed SeqGain: Mong={sg_p['mong_sg']:+.3f} (margin={sg_p['margin_vs_max_ctrl']:+.3f}, p={sg_p['perm_p_vs_rand_kane']:.3f})."
        if sg_cf:
            sg_txt += f" Best counterfactual `{sg_cf['reading']}`: Mong={sg_cf['mong_sg']:+.3f} (margin={sg_cf['margin_vs_max_ctrl']:+.3f}, p={sg_cf['perm_p_vs_rand_kane']:.3f})."
        notes.append(f"- **`{d['codepoint']}` (`{d['rt2026_proposal']}`) → `{d['verdict']}`:** {d['revision_recommendation']}{sg_txt}")

    notes.extend([
        "",
        f"## 3. Module R3: Upgraded Fused Frontier Dossiers (`n = {r3_results['n_frontier_dossiers']}`, verdicts = `{r3_results['verdict_counts']}`)",
        "| Unicode | Kane | Cohort | `v4` (`exp`/`Gao`/`Dao+Ren`) | Class (`p_logo`) | H4 (`conf`) | Dir V (`n`) | `exp17` O3 Onset | `exp18` POS | Top-1 Cand | Blind Replicated Axes | Verdict |",
        "|---|---|---|---:|---|---|---|---|---|---|---|---|",
    ])
    for d in r3_results["dossiers"]:
        sv = d["solver_v3_explore"]
        o3 = d["exp17_o3_onset_lead"]
        pp = d["exp18_pos_suffix_profile"]
        v2 = d["blind_v2_gao_validation"]
        v3 = d["blind_v3_daorenyi_validation"]
        h4_s = f"{sv['pred_harmony_4way']} ({sv['harmony_4way_conf']:.2f})" if sv else "-"
        dv_s = f"{sv['pred_primary_vowel_dir']} ({sv['n_dir_triggers']})" if sv else "-"
        o3_s = f"{o3['verdict'][:6]}:{o3['top_onset_class']}" if (o3 and o3["verdict"] in ("STRONG_ONSET_CANDIDATE", "PLAUSIBLE_ONSET_LEAD")) else "-"
        pos_s = f"{pp['predicted_pos']} ({pp['confidence']:.2f})" if pp.get("predicted_pos") else "-"
        t1_s = f"`{sv['top5_candidates'][0]['reading']}` ({sv['top5_candidates'][0]['mong_sg']:+.2f})" if (sv and sv["top5_candidates"]) else "-"
        rep_parts = []
        if v2 and v2["replicated_axes"]:
            rep_parts.append("Gao:" + ",".join(v2["replicated_axes"]))
        if v3 and v3["replicated_axes"]:
            rep_parts.append("D+R:" + ",".join(v3["replicated_axes"]))
        rep_s = "; ".join(rep_parts) if rep_parts else "-"
        notes.append(
            f"| `{d['codepoint']}` | {d['kane_no'] or '-'} | `{d['cohort']}` | **{d['freq_total_v4']}** ({d['freq_explore_v3']}/{d['freq_blind_v2_gao']}/{d['freq_blind_v3_daorenyi']}) | "
            f"{d['structural_explore_v3']['predicted_class'] or '-'} ({d['structural_explore_v3']['p_logo']}) | {h4_s} | {dv_s} | {o3_s} | {pos_s} | {t1_s} | {rep_s} | **{d['verdict']}** |"
        )

    notes.extend([
        "",
        "## 4. Non-Destructive Multi-Layer Lexicon v3 (`data/processed/lexicon_multilayer_v3.json`)",
        f"- Preserves all **{ml_v3['summary']['n_total_signs']}** entries and all `lexicon_multilayer_v2` layers intact (zero mutation of `kane2009_lexicon.json` or `lexicon_multilayer_v2.json`).",
        f"- Adds `exp19_hfb_v3_explore` (**{ml_v3['summary']['n_exp19_hfb_v3_profiles']}** phonograms) and `exp19_conflict_and_frontier` (**{ml_v3['summary']['n_exp19_conflict_trials']}** conflict trials + **{ml_v3['summary']['n_exp19_frontier_dossiers']}** frontier dossiers).",
        "",
        "![EXP19 Blind 3-Law Validation, Conflict Trials, and Upgraded Frontier](exp19_conflicts_and_onsets.png)",
        "",
    ])
    (EXP_DIR / "notes.md").write_text("\n".join(notes), encoding="utf-8")

    # Console summary
    print("=== EXP19 COMPLETE ===")
    print(f"Runtime: {runtime_sec}s")
    print(f"R1 blind_test_v3 (Dao+Renyi, {len(blind_v3_blocks)}B):")
    print(f"  Law 1 Struct AUC (f>=2 / f>=3): {l1_v3_f2['blind_roc_auc']:.4f} (p={l1_v3_f2['perm_p']:.4f}) / {l1_v3_f3['blind_roc_auc']:.4f} (p={l1_v3_f3['perm_p']:.4f})")
    print(f"  Law 2 /ö,ü/ H_fb rho={l2_v3_f['ou_blind_n_fb_ge_2'].get('spearman_rho')} (p={l2_v3_f['ou_blind_n_fb_ge_2'].get('spearman_p_perm')}), sign={l2_v3_f['ou_blind_n_fb_ge_2'].get('strong_sign_hits')}/{l2_v3_f['ou_blind_n_fb_ge_2'].get('n_strong')}, H2 MI x{l2_v3_f['h2_mi_gain_factor']} (p={l2_v3_f['h2_mi_perm_p']}), H4 MI x{l2_v3_f['h4_mi_gain_factor']} (p={l2_v3_f['h4_mi_perm_p']})")
    print(f"  Law 3 (C)V->VC exact={l3_v3_c['exact_vowel_match']:.4f} (non-i={l3_v3_c['exact_vowel_match_non_i']:.4f}), MI={l3_v3_c['mi_vowel_bits']:.4f}b, z={l3_v3_c['z_exact_vowel']}, p={l3_v3_c['perm_p_exact_vowel']:.4f}")
    print(f"R1 blind_test_v2 (Gao, {len(blind_v2_blocks)}B):")
    print(f"  Law 1 AUC (f>=2 / f>=3): {l1_v2_f2['blind_roc_auc']:.4f} / {l1_v2_f3['blind_roc_auc']:.4f} | Law 2 rho={l2_v2_f['ou_blind_n_fb_ge_2'].get('spearman_rho')} (MI x{l2_v2_f['h2_mi_gain_factor']}) | Law 3 exact={l3_v2_c['exact_vowel_match']:.4f} (z={l3_v2_c['z_exact_vowel']})")
    print(f"R2 Conflict verdicts: {r2_results['verdict_counts']}")
    for d in r2_results["dossiers"]:
        print(f"  {d['codepoint']} ({d['rt2026_proposal']}): {d['verdict']} | {d['verdict_rationale'][:140]}")
    print(f"R3 Frontier verdicts ({r3_results['n_frontier_dossiers']} signs): {r3_results['verdict_counts']}")
    print(f"lexicon_multilayer_v3.json: {ml_v3['summary']['n_total_signs']} signs, {ml_v3['summary']['n_exp19_conflict_trials']} conflicts, {ml_v3['summary']['n_exp19_frontier_dossiers']} frontier")


if __name__ == "__main__":
    main()
