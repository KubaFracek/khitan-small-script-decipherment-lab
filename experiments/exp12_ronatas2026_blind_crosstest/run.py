#!/usr/bin/env python3
"""EXP12: Strictly Blind External Cross-Validation of All 26 Róna-Tas (2026) Proposals
Against Frozen Pre-Registered EXP01-EXP07 Models (Trained Exclusively on Kane 2009).

Scientific premise:
  EXP01-EXP07 were trained strictly on Kane (2009) and never saw Róna-Tas (2026).
  The 26 proposals from Róna-Tas (2026, vol. II, pp. 803-810; indexed in EXP08)
  therefore constitute a genuinely external, independent test set for our
  structural, harmonic, directional vowel-overlapping, and Para-Mongolic cognate models.

Methodology:
  - Deterministic SEED = 20261213, 1,000-permutation nulls, Benjamini-Hochberg FDR.
  - Reports BOTH `explore_train` (5-text frozen split) AND `full_8text_kane_only`
    (all 8 texts using strictly Kane 2009 neighbors; zero cross-contamination among
    Róna-Tas proposals).
  - Evaluates four orthogonal axes per proposal:
      (a) Structural class & syllable shape (EXP01 p_logo + EXP02 p_vinit / initiality)
      (b) Vowel harmony agreement (Kane 3-way AND EXP07 blind-validated 4-way /ö,ü/ split)
      (c) Directional (C)V -> VC vowel-overlapping law (EXP07 G1)
      (d) Para-Mongolic cognate SeqGain (Middle Mongolian + Dagur vs Basque & Finnish controls)
  - Computes corpus-wide 4-class harmony & (C)V -> VC MI upgrade from EXP07 /ö,ü/ split
    + corroborated Róna-Tas readings.
  - Assigns each of the 26 proposals a transparent, rule-based verdict:
      INDEPENDENTLY_CORROBORATED | PARTIALLY_CONSISTENT | CONFLICTING_EVIDENCE | UNDERPOWERED
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import sys
from collections import Counter, defaultdict
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.khitan_corpus import decompose_phonology
from experiments.exp04_anchored_solver_calibration.run import (
    FastCognateIndex,
    build_matched_size_control,
    build_mongolic_lexicon,
)
from experiments.exp05_unread_candidates_and_bilingual_audit.run import (
    build_gloss_lookup,
    find_best_cognate_gloss,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"
SEED = 20261213
N_PERM = 1000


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


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i])
    qvals = [1.0] * m
    prev = 1.0
    for rank_rev, idx in enumerate(reversed(order)):
        rank = m - rank_rev
        val = min(prev, pvals[idx] * m / rank)
        qvals[idx] = val
        prev = val
    return qvals


def canon_vowel(v: str | None) -> str | None:
    if v is None:
        return None
    if v == "ü":
        return "u"
    if v == "ö":
        return "o"
    return v


def compute_context_stats_for_split(
    blocks: list[list[str]],
    kane_lex: dict[str, dict[str, Any]],
    front_ou_chars: set[str],
    back_ou_chars: set[str],
    base_p_front: float,
) -> dict[str, Any]:
    """Compute strictly Kane-2009-only within-block neighbor counts, directional
    (C)V -> VC trigger counts, positional stats, and 1-unknown-slot anchored frames."""
    kane_rmap = {
        ch: info["norm_reading"]
        for ch, info in kane_lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono") and info.get("norm_reading")
    }
    probe_front_e = {
        ch for ch, info in kane_lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono")
        and info.get("harmony_3way") == "front_e"
    }
    probe_back_a = {
        ch for ch, info in kane_lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono")
        and info.get("harmony_3way") == "back_a"
    }

    def is_vfinal(ch: str) -> bool:
        info = kane_lex.get(ch, {})
        return (
            info.get("category") in ("phonogram", "dual_logo_phono")
            and info.get("syllable_type") in ("V", "CV")
            and info.get("primary_vowel") is not None
        )

    def is_vinit(ch: str) -> bool:
        info = kane_lex.get(ch, {})
        return (
            info.get("category") in ("phonogram", "dual_logo_phono")
            and info.get("syllable_type") in ("V", "VC")
            and info.get("primary_vowel") is not None
        )

    def h2_refined(ch: str) -> str | None:
        info = kane_lex.get(ch, {})
        if info.get("category") not in ("phonogram", "dual_logo_phono"):
            return None
        if ch in front_ou_chars:
            return "front"
        if ch in back_ou_chars:
            return "back"
        h2 = info.get("harmony_2way")
        return h2 if h2 in ("front", "back") else None

    freq = Counter()
    pos_counts: dict[str, Counter] = defaultdict(Counter)
    nb_h3: dict[str, Counter] = defaultdict(Counter)
    nb_h2_kane: dict[str, Counter] = defaultdict(Counter)
    nb_h2_ref4: dict[str, Counter] = defaultdict(Counter)
    nb_fb_probe: dict[str, list[int]] = defaultdict(list)
    left_cv: dict[str, Counter] = defaultdict(Counter)    # (char, reading, primary_vowel)
    right_vc: dict[str, Counter] = defaultdict(Counter)   # (char, reading, primary_vowel)
    block_counts = Counter("".join(b) for b in blocks)

    for b in blocks:
        L = len(b)
        for i, g in enumerate(b):
            freq[g] += 1
            if L == 1:
                pos_counts[g]["standalone"] += 1
                pos_counts[g]["initial"] += 1
            else:
                if i == 0:
                    pos_counts[g]["initial"] += 1
                    pos_counts[g]["initial_multi"] += 1
                elif i == L - 1:
                    pos_counts[g]["final_multi"] += 1
                else:
                    pos_counts[g]["medial_multi"] += 1

            # Within-block Kane-only neighbors
            for j, nb in enumerate(b):
                if i == j:
                    continue
                n_info = kane_lex.get(nb, {})
                if n_info.get("category") in ("phonogram", "dual_logo_phono"):
                    h3 = n_info.get("harmony_3way")
                    if h3 in ("back_a", "back_ou", "front_e"):
                        nb_h3[g][h3] += 1
                    h2k = n_info.get("harmony_2way")
                    if h2k in ("front", "back"):
                        nb_h2_kane[g][h2k] += 1
                    h2r = h2_refined(nb)
                    if h2r in ("front", "back"):
                        nb_h2_ref4[g][h2r] += 1
                    if nb in probe_front_e:
                        nb_fb_probe[g].append(1)
                    elif nb in probe_back_a:
                        nb_fb_probe[g].append(0)

            # Directional (C)V -> VC neighbors
            if i > 0 and is_vfinal(b[i - 1]):
                p = b[i - 1]
                left_cv[g][(p, kane_lex[p]["norm_reading"], canon_vowel(kane_lex[p]["primary_vowel"]))] += 1
            if i + 1 < L and is_vinit(b[i + 1]):
                s = b[i + 1]
                right_vc[g][(s, kane_lex[s]["norm_reading"], canon_vowel(kane_lex[s]["primary_vowel"]))] += 1

    base_logit = math.log(base_p_front / max(1e-9, 1.0 - base_p_front))

    def get_hfb(ch: str) -> tuple[float | None, int, int]:
        lst = nb_fb_probe.get(ch, [])
        if not lst:
            return None, 0, 0
        nf = sum(lst)
        nb = len(lst) - nf
        p_sm = (nf + 1.0 * base_p_front) / (len(lst) + 1.0)
        return round(math.log(p_sm / max(1e-9, 1.0 - p_sm)) - base_logit, 4), nf, nb

    # 1-unknown-slot anchored frames (all other graphemes in block must have Kane 2009 norm_reading!)
    anchored_frames: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for bstr, cnt in block_counts.items():
        if len(bstr) < 2:
            continue
        for ch in set(bstr):
            if bstr.count(ch) != 1:
                continue
            pos = bstr.index(ch)
            if all(c in kane_rmap for idx, c in enumerate(bstr) if idx != pos):
                pref = "".join(kane_rmap[c] for c in bstr[:pos])
                suff = "".join(kane_rmap[c] for c in bstr[pos + 1 :])
                anchored_frames[ch].append({"block": bstr, "freq": cnt, "pref": pref, "suff": suff})
    for ch in anchored_frames:
        anchored_frames[ch].sort(key=lambda x: (-x["freq"], x["block"]))

    return {
        "freq": freq,
        "pos_counts": pos_counts,
        "nb_h3": nb_h3,
        "nb_h2_kane": nb_h2_kane,
        "nb_h2_ref4": nb_h2_ref4,
        "get_hfb": get_hfb,
        "left_cv": left_cv,
        "right_vc": right_vc,
        "anchored_frames": anchored_frames,
        "block_counts": block_counts,
        "kane_rmap": kane_rmap,
    }


def eval_harmony_for_reading(
    ch: str,
    phono: dict[str, Any] | None,
    ctx: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate a proposed phonetic reading's harmony agreement against Kane-only neighbors."""
    h3_cnt = ctx["nb_h3"][ch]
    h2k_cnt = ctx["nb_h2_kane"][ch]
    h2r_cnt = ctx["nb_h2_ref4"][ch]
    hfb, nf_pr, nb_pr = ctx["get_hfb"](ch)
    n_h3 = sum(h3_cnt.values())
    n_h2k = sum(h2k_cnt.values())
    n_h2r = sum(h2r_cnt.values())

    if not phono or not phono.get("harmony_3way"):
        return {
            "evaluable": False,
            "reason": "no_vowel_or_semantic_gloss",
            "n_h3_neighbors": n_h3,
            "nb_h3_counts": dict(h3_cnt),
            "nb_h2_kane_counts": dict(h2k_cnt),
            "nb_h2_ref4_counts": dict(h2r_cnt),
            "H_fb": hfb,
            "H_fb_n_front_e": nf_pr,
            "H_fb_n_back_a": nb_pr,
        }

    prop_h3 = phono["harmony_3way"]
    prop_h2 = phono["harmony_2way"]
    if prop_h3 == "neutral_i":
        return {
            "evaluable": False,
            "reason": "neutral_i_transparent",
            "prop_h3": prop_h3,
            "prop_h2": prop_h2,
            "n_h3_neighbors": n_h3,
            "nb_h3_counts": dict(h3_cnt),
            "nb_h2_kane_counts": dict(h2k_cnt),
            "nb_h2_ref4_counts": dict(h2r_cnt),
            "H_fb": hfb,
            "H_fb_n_front_e": nf_pr,
            "H_fb_n_back_a": nb_pr,
        }

    # Note: for proposed `back_ou` (o/u), in 4-way refined Khitan phonology `o/u` in Latin
    # transcription (like Kane & Róna-Tas) can represent either back /o,u/ OR front-rounded /ö,ü/!
    # We report strict back_ou agreement AND note if H_fb strongly suggests front-rounded /ö,ü/!
    h3_rate = h3_cnt[prop_h3] / n_h3 if n_h3 > 0 else None
    h2k_rate = h2k_cnt[prop_h2] / n_h2k if n_h2k > 0 else None
    h2r_rate = h2r_cnt[prop_h2] / n_h2r if n_h2r > 0 else None
    dom_h3 = h3_cnt.most_common(1)[0][0] if n_h3 > 0 else None
    dom_h2r = h2r_cnt.most_common(1)[0][0] if n_h2r > 0 else None
    front_rounded_note = (
        prop_h3 == "back_ou"
        and hfb is not None
        and hfb > 0.45
        and (nf_pr + nb_pr) >= 2
    )

    return {
        "evaluable": n_h3 > 0,
        "prop_h3": prop_h3,
        "prop_h2": prop_h2,
        "n_h3_neighbors": n_h3,
        "h3_match_tokens": h3_cnt[prop_h3],
        "h3_agree_rate": round(h3_rate, 4) if h3_rate is not None else None,
        "dom_h3": dom_h3,
        "dom_h3_match": (dom_h3 == prop_h3) if dom_h3 else None,
        "n_h2_kane_neighbors": n_h2k,
        "h2_kane_agree_rate": round(h2k_rate, 4) if h2k_rate is not None else None,
        "n_h2_ref4_neighbors": n_h2r,
        "h2_ref4_match_tokens": h2r_cnt[prop_h2],
        "h2_ref4_agree_rate": round(h2r_rate, 4) if h2r_rate is not None else None,
        "dom_h2_ref4": dom_h2r,
        "dom_h2_ref4_match": (dom_h2r == prop_h2) if dom_h2r else None,
        "nb_h3_counts": dict(h3_cnt),
        "nb_h2_kane_counts": dict(h2k_cnt),
        "nb_h2_ref4_counts": dict(h2r_cnt),
        "H_fb": hfb,
        "H_fb_n_front_e": nf_pr,
        "H_fb_n_back_a": nb_pr,
        "possible_front_rounded_ou": front_rounded_note,
    }


def eval_dir_overlap_for_reading(
    ch: str,
    phono: dict[str, Any] | None,
    ctx: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate directional (C)V -> VC vowel-overlapping law for a proposed reading."""
    if not phono or not phono.get("syllable_type"):
        return {"evaluable": False, "n_triggers": 0, "n_matches": 0, "triggers": []}

    stype = phono["syllable_type"]
    pv = canon_vowel(phono.get("primary_vowel"))
    triggers = []
    # (C)V proposed -> check right-adjacent known VC/V
    if stype in ("V", "CV") and pv is not None:
        for (nb_ch, nb_r, nb_v), cnt in ctx["right_vc"][ch].items():
            triggers.append(
                {
                    "direction": "target_CV->right_VC",
                    "neighbor": nb_r,
                    "neighbor_vowel": nb_v,
                    "count": cnt,
                    "exact_match": nb_v == pv,
                }
            )
    # VC/V proposed -> check left-adjacent known (C)V
    if stype in ("V", "VC") and pv is not None:
        for (nb_ch, nb_r, nb_v), cnt in ctx["left_cv"][ch].items():
            triggers.append(
                {
                    "direction": "left_CV->target_VC",
                    "neighbor": nb_r,
                    "neighbor_vowel": nb_v,
                    "count": cnt,
                    "exact_match": nb_v == pv,
                }
            )

    n_tot = sum(t["count"] for t in triggers)
    n_hit = sum(t["count"] for t in triggers if t["exact_match"])
    non_i = [t for t in triggers if pv != "i" and t["neighbor_vowel"] != "i"]
    n_non_i = sum(t["count"] for t in non_i)
    n_hit_non_i = sum(t["count"] for t in non_i if t["exact_match"])

    return {
        "evaluable": n_tot > 0,
        "prop_shape": stype,
        "prop_vowel": pv,
        "n_triggers": n_tot,
        "n_matches": n_hit,
        "match_rate": round(n_hit / n_tot, 4) if n_tot > 0 else None,
        "n_triggers_non_i": n_non_i,
        "n_matches_non_i": n_hit_non_i,
        "match_rate_non_i": round(n_hit_non_i / n_non_i, 4) if n_non_i > 0 else None,
        "triggers": triggers,
    }


def eval_seqgain_for_reading(
    ch: str,
    norm_reading: str | None,
    ctx: dict[str, Any],
    idx_mong: FastCognateIndex,
    idx_basq: FastCognateIndex,
    idx_finn: FastCognateIndex,
    sample_frames: list[tuple[str, str]],
    gloss_lut: dict[str, list[tuple[str, str, str]]],
    bl_cache: dict[str, tuple[float, float, float]],
) -> dict[str, Any]:
    """Evaluate Para-Mongolic (Middle Mongolian + Dagur) SeqGain vs size-matched Basque/Finnish controls."""
    frames = ctx["anchored_frames"].get(ch, [])
    if not norm_reading or not frames:
        return {
            "evaluable": False,
            "n_anchored_frames": len(frames),
            "mong_seqgain": None,
            "basq_seqgain": None,
            "finn_seqgain": None,
            "mong_minus_max_ctrl": None,
            "n_mong_hits": 0,
            "witnesses": [],
        }

    if norm_reading not in bl_cache:
        bl_m = float(np.mean([idx_mong.word_score(p + norm_reading + s) for p, s in sample_frames]))
        bl_b = float(np.mean([idx_basq.word_score(p + norm_reading + s) for p, s in sample_frames]))
        bl_f = float(np.mean([idx_finn.word_score(p + norm_reading + s) for p, s in sample_frames]))
        bl_cache[norm_reading] = (bl_m, bl_b, bl_f)
    bl_m, bl_b, bl_f = bl_cache[norm_reading]

    tot_w = sum(math.log1p(f["freq"]) for f in frames)
    sm_m = sum(math.log1p(f["freq"]) * idx_mong.word_score(f["pref"] + norm_reading + f["suff"]) for f in frames) / tot_w
    sm_b = sum(math.log1p(f["freq"]) * idx_basq.word_score(f["pref"] + norm_reading + f["suff"]) for f in frames) / tot_w
    sm_f = sum(math.log1p(f["freq"]) * idx_finn.word_score(f["pref"] + norm_reading + f["suff"]) for f in frames) / tot_w

    sg_m = sm_m - bl_m
    sg_b = sm_b - bl_b
    sg_f = sm_f - bl_f
    margin = sg_m - max(sg_b, sg_f)

    witnesses = []
    n_hits = 0
    for f in frames:
        full_w = f["pref"] + norm_reading + f["suff"]
        wsc, gloss_txt = find_best_cognate_gloss(full_w, idx_mong, gloss_lut)
        if wsc >= 0.70:
            n_hits += 1
        witnesses.append(
            {
                "block": f["block"],
                "freq": f["freq"],
                "frame": f"{f['pref']}[{norm_reading}]{f['suff']}",
                "transcribed": full_w,
                "mong_score": round(wsc, 3),
                "cognate_gloss": gloss_txt,
            }
        )

    return {
        "evaluable": True,
        "n_anchored_frames": len(frames),
        "n_anchored_tokens": sum(f["freq"] for f in frames),
        "mong_raw_score": round(sm_m, 4),
        "mong_seqgain": round(sg_m, 4),
        "basq_seqgain": round(sg_b, 4),
        "finn_seqgain": round(sg_f, 4),
        "mong_minus_max_ctrl": round(margin, 4),
        "n_mong_hits": n_hits,
        "witnesses": witnesses[:8],
    }


def compute_corpus_mi_upgrade(
    blocks: list[list[str]],
    kane_lex: dict[str, dict[str, Any]],
    front_ou_chars: set[str],
    back_ou_chars: set[str],
    corroborated_rt: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Compute corpus-wide within-block harmony MI & (C)V -> VC overlap accuracy/MI under:
      1. Kane (2009) original 3-way/2-way
      2. Kane + EXP07 blind-validated /ö,ü/ 4-class split
      3. Kane + EXP07 /ö,ü/ split + corroborated Róna-Tas (2026) readings
    """

    def run_variant(mode: str) -> dict[str, Any]:
        h2_map: dict[str, str] = {}
        h4_map: dict[str, str] = {}
        v_map: dict[str, str] = {}
        sh_map: dict[str, str] = {}

        for ch, info in kane_lex.items():
            if info.get("category") not in ("phonogram", "dual_logo_phono"):
                continue
            pv = canon_vowel(info.get("primary_vowel"))
            st = info.get("syllable_type")
            if pv:
                v_map[ch] = pv
            if st:
                sh_map[ch] = st
            h3 = info.get("harmony_3way")
            h2 = info.get("harmony_2way")
            if mode == "kane_original":
                if h2 in ("front", "back"):
                    h2_map[ch] = h2
                if h3 in ("back_a", "back_ou", "front_e"):
                    h4_map[ch] = h3
            else:
                if ch in front_ou_chars:
                    h2_map[ch] = "front"
                    h4_map[ch] = "front_öü"
                elif ch in back_ou_chars:
                    h2_map[ch] = "back"
                    h4_map[ch] = "back_ou"
                else:
                    if h2 in ("front", "back"):
                        h2_map[ch] = h2
                    if h3 in ("back_a", "back_ou", "front_e"):
                        h4_map[ch] = h3

        if mode == "exp07_plus_corroborated_rt2026":
            for ch, ph in corroborated_rt.items():
                pv = canon_vowel(ph.get("primary_vowel"))
                st = ph.get("syllable_type")
                if pv:
                    v_map[ch] = pv
                if st:
                    sh_map[ch] = st
                h3 = ph.get("harmony_3way")
                h2 = ph.get("harmony_2way")
                if ph.get("override_front_ou"):
                    h2_map[ch] = "front"
                    h4_map[ch] = "front_öü"
                else:
                    if h2 in ("front", "back"):
                        h2_map[ch] = h2
                    if h3 in ("back_a", "back_ou", "front_e"):
                        h4_map[ch] = h3

        # Within-block harmony pairs
        h2_pairs = []
        h4_pairs = []
        cv_vc_pairs = []
        for b in blocks:
            L = len(b)
            for i in range(L):
                for j in range(i + 1, L):
                    g1, g2 = b[i], b[j]
                    if g1 in h2_map and g2 in h2_map:
                        h2_pairs.append((h2_map[g1], h2_map[g2]))
                    if g1 in h4_map and g2 in h4_map:
                        h4_pairs.append((h4_map[g1], h4_map[g2]))
            for i in range(L - 1):
                g1, g2 = b[i], b[i + 1]
                if (
                    sh_map.get(g1) in ("V", "CV")
                    and sh_map.get(g2) in ("V", "VC")
                    and g1 in v_map
                    and g2 in v_map
                ):
                    cv_vc_pairs.append((v_map[g1], v_map[g2]))

        h2_rate = sum(1 for a, b in h2_pairs if a == b) / max(1, len(h2_pairs))
        h4_rate = sum(1 for a, b in h4_pairs if a == b) / max(1, len(h4_pairs))
        cv_rate = sum(1 for a, b in cv_vc_pairs if a == b) / max(1, len(cv_vc_pairs))
        cv_noni = [(a, b) for a, b in cv_vc_pairs if a != "i" and b != "i"]
        cv_noni_rate = sum(1 for a, b in cv_noni if a == b) / max(1, len(cv_noni))
        return {
            "n_h2_pairs": len(h2_pairs),
            "h2_agree_rate": round(h2_rate, 4),
            "h2_mi_bits": round(mutual_info_bits(h2_pairs), 4),
            "n_h4_pairs": len(h4_pairs),
            "h4_agree_rate": round(h4_rate, 4),
            "h4_mi_bits": round(mutual_info_bits(h4_pairs), 4),
            "n_cv_vc_pairs": len(cv_vc_pairs),
            "cv_vc_exact_vowel_rate": round(cv_rate, 4),
            "cv_vc_non_i_exact_vowel_rate": round(cv_noni_rate, 4),
            "cv_vc_mi_bits": round(mutual_info_bits(cv_vc_pairs), 4),
        }

    return {
        "kane_original": run_variant("kane_original"),
        "exp07_ou_split_4class": run_variant("exp07_ou_split_4class"),
        "exp07_plus_corroborated_rt2026": run_variant("exp07_plus_corroborated_rt2026"),
    }


def assign_verdict(rec: dict[str, Any]) -> tuple[str, list[str]]:
    """Transparent, rule-based verdict assignment for each of the 26 Róna-Tas (2026) proposals.

    Rules (applied uniformly, no manual overrides):
      1. CONFLICTING_EVIDENCE:
         - Semantic gloss with freq_all >= 3 where EXP01/EXP06 strongly classify it as a
           non-initial phonogram (p_logo < 0.35 and p_initial_all < 0.50), OR
         - Phonetic reading with freq_all >= 3 that has a clear harmony/directional contradiction:
           (a) directional (C)V -> VC triggers >= 2 with 0% non-i match, OR
           (b) non-neutral harmony neighbors >= 2 with 0% refined-2way AND 0% 3-way agreement
               (excluding possible front-rounded /ö,ü/ readings of Latin o/u), OR
           (c) strong structural-class inversion (bound VC/CV/C reading with p_logo >= 0.65 and
               0% non-initial usage, unless explicitly documented root word) paired with negative SeqGain.
      2. UNDERPOWERED:
         - freq_all <= 2 (too sparse for reliable blind evaluation), OR
         - Semantic gloss with no contradicting structural evidence (cannot be phonetically tested).
      3. INDEPENDENTLY_CORROBORATED:
         - freq_all >= 3 AND zero contradiction flags AND >= 2 independent corroborating signals from:
           [S1] Structural match (CVC/POLY/standalone root -> p_logo >= 0.50 or p_initial_all >= 0.70;
                CV/C/bound-VC phonogram -> p_logo < 0.45; VC phonogram -> p_vinit >= 0.60)
           [S2] Harmony match (full_8text non-neutral harmony agreement >= 0.55 on >= 2 neighbors,
                OR neutral 'i' occurring in mixed front+back contexts, OR EXP02 predicted h3 match)
           [S3] Directional (C)V -> VC overlap match (rate >= 0.50 on >= 1 trigger)
           [S4] Para-Mongolic SeqGain corroboration (mong_seqgain >= 0.15 AND mong_minus_max_ctrl > 0.05
                AND n_mong_hits >= 1, OR external BabelStone calendar exact match)
      4. PARTIALLY_CONSISTENT:
         - freq_all >= 3 AND zero contradiction flags AND exactly 1 corroborating signal
           (or mixed evidence where one axis corroborates and another is neutral/absent).
    """
    reasons: list[str] = []
    conflicts: list[str] = []
    supports: list[str] = []

    freq_all = rec["freq_all"]
    kind = rec["kind"]
    phono = rec["phonology"] or {}
    stype = phono.get("syllable_type")
    pv = phono.get("primary_vowel")
    p_logo = rec["exp01_p_logo"]
    p_init = rec["full_p_initial_all"]
    p_vinit = rec["exp02_p_vinit"]
    e02_h3 = rec["exp02_pred_harmony_3way"]
    e07_v = rec["exp07_pred_vowel"]
    hm = rec["full_8text"]["harmony"]
    ov = rec["full_8text"]["dir_overlap"]
    sg = rec["full_8text"]["seqgain"]
    cal_match = rec["babelstone_calendar_anchor"]

    # Check semantic glosses first
    if kind == "semantic_gloss":
        if freq_all <= 2:
            return "UNDERPOWERED", [f"Semantic gloss only with freq_all={freq_all} (cannot test phonetically)."]
        if p_logo is not None and p_logo < 0.35:
            conflicts.append(
                f"Semantic gloss '{rec['reading_or_gloss']}' conflicts with frozen EXP01 p_logo={p_logo:.2f} "
                f"(and EXP06 blind p_logo={rec.get('exp06_blind_p_logo')}), non-initial rate={1-p_init:.2f}, "
                f"EXP02 p_vinit={p_vinit:.2f} (behaves as a medial/final phonogram rather than a pure logogram)."
            )
            return "CONFLICTING_EVIDENCE", conflicts
        return "UNDERPOWERED", ["Semantic gloss only; structurally plausible as logogram but untestable phonetically."]

    if freq_all <= 2:
        note = f"Low corpus frequency (freq_all={freq_all}, freq_exp={rec['freq_explore']})."
        if sg["evaluable"] and sg["mong_seqgain"] is not None and sg["mong_seqgain"] >= 0.30 and sg["mong_minus_max_ctrl"] > 0.15:
            note += f" Notable anecdotal cognate signal: MongSG={sg['mong_seqgain']:+.3f} (margin={sg['mong_minus_max_ctrl']:+.3f})."
        return "UNDERPOWERED", [note]

    # --- Structural signal [S1] ---
    # Distinguish lexical/root forms (CVC, POLY, standalone particle ul2, root od2) vs bound phonograms (CV, C, bound VC)
    is_root_like_proposal = stype in ("CVC", "POLY") or rec["reading_or_gloss"] in ("ul2", "od2")
    if is_root_like_proposal:
        if (p_logo is not None and p_logo >= 0.50) or p_init >= 0.70:
            supports.append(
                f"S1_STRUCTURAL: root/stem '{rec['reading_or_gloss']}' ({stype}) matches EXP01 p_logo={p_logo} / initial_rate={p_init:.2f}."
            )
        elif p_logo is not None and p_logo < 0.30:
            conflicts.append(f"STRUCTURAL_CONFLICT: root/CVC proposal has low EXP01 p_logo={p_logo:.2f}.")
    else:
        # CV, C, or bound VC (e.g. un3)
        if p_logo is not None and p_logo < 0.45:
            extra = ""
            if stype == "VC" and p_vinit is not None and p_vinit >= 0.60:
                extra = f" AND EXP02 p_vinit={p_vinit:.2f} (strongly predicts V/VC!)"
            elif stype == "C" and p_vinit is not None and p_vinit >= 0.35:
                extra = f" AND non-initial coda distribution (p_init={p_init:.2f}, EXP02 p_vinit={p_vinit:.2f})"
            supports.append(
                f"S1_STRUCTURAL: phonogram '{rec['reading_or_gloss']}' ({stype}) matches EXP01 p_logo={p_logo:.2f}{extra}."
            )
        elif p_logo is not None and p_logo >= 0.65:
            conflicts.append(
                f"STRUCTURAL_CONFLICT: phonogram proposal '{rec['reading_or_gloss']}' ({stype}) has logogram-like EXP01 p_logo={p_logo:.2f}."
            )

    # --- Harmony signal [S2] ---
    if hm.get("evaluable"):
        n_h = hm["n_h3_neighbors"]
        r3 = hm["h3_agree_rate"]
        r2 = hm["h2_ref4_agree_rate"]
        n2 = hm["n_h2_ref4_neighbors"]
        if hm.get("possible_front_rounded_ou"):
            # e.g., un3 in front contexts -> compatible with front-rounded /ün/ in 4-way Khitan phonology!
            supports.append(
                f"S2_HARMONY_4WAY: Latin '{rec['reading_or_gloss']}' (o/u) matches EXP02 back_ou={e02_h3=='back_ou'} "
                f"while H_fb={hm['H_fb']:+.2f} indicates front-rounded /ö,ü/ subclass."
            )
        elif n_h >= 2 and (r3 == 0.0) and (n2 >= 2 and r2 == 0.0):
            conflicts.append(
                f"HARMONY_CONFLICT: proposed {hm['prop_h3']} has 0/{n_h} 3-way and 0/{n2} refined 2-way agreement "
                f"(neighbors={hm['nb_h3_counts']})."
            )
        elif (r3 is not None and r3 >= 0.50 and n_h >= 2) or (r2 is not None and r2 >= 0.60 and n2 >= 2):
            supports.append(
                f"S2_HARMONY: proposed {hm['prop_h3']} agrees with Kane neighbors "
                f"(3-way={r3:.2f} [{hm['h3_match_tokens']}/{n_h}], ref4-2way={r2:.2f} [{hm['h2_ref4_match_tokens']}/{n2}])."
            )
        elif e02_h3 == hm.get("prop_h3") and n_h >= 1:
            supports.append(f"S2_HARMONY_EXP02: matches frozen EXP02 predicted harmony '{e02_h3}'.")
    elif hm.get("reason") == "neutral_i_transparent":
        # Check if neutral 'i' genuinely spans both front and back blocks
        c2 = hm.get("nb_h2_ref4_counts", {})
        if c2.get("front", 0) >= 1 and c2.get("back", 0) >= 1:
            supports.append(
                f"S2_HARMONY_NEUTRAL_I: neutral vowel 'i' transparently co-occurs with both front ({c2.get('front',0)}) and back ({c2.get('back',0)}) neighbors."
            )

    # --- Directional (C)V -> VC Overlap signal [S3] ---
    if ov.get("evaluable"):
        n_ni = ov["n_triggers_non_i"]
        r_ni = ov["match_rate_non_i"]
        if n_ni >= 2 and r_ni == 0.0:
            conflicts.append(
                f"DIR_OVERLAP_CONFLICT: 0/{n_ni} non-i directional (C)V->VC matches "
                f"(proposed vowel '{ov['prop_vowel']}' vs triggers {[(t['neighbor'], t['neighbor_vowel'], t['count']) for t in ov['triggers']]})."
            )
        elif ov["n_triggers"] >= 1 and (ov["match_rate"] or 0.0) >= 0.50:
            supports.append(
                f"S3_DIR_OVERLAP: directional (C)V->VC match {ov['n_matches']}/{ov['n_triggers']} ({ov['match_rate']:.2f})."
            )

    # Also check direct contradiction with EXP07 directional prediction on non-neutral CV/VC
    if e07_v and pv and pv != "i" and e07_v != pv and stype == "CV":
        # Only flag if not already captured above
        if not any("DIR_OVERLAP_CONFLICT" in c for c in conflicts):
            conflicts.append(
                f"EXP07_VOWEL_CONFLICT: EXP07 directional predictor predicted '{e07_v}' vs proposed '{pv}'."
            )

    # --- Para-Mongolic Cognate SeqGain signal [S4] ---
    if sg.get("evaluable") and sg["mong_seqgain"] is not None:
        if sg["mong_seqgain"] >= 0.15 and sg["mong_minus_max_ctrl"] > 0.05 and sg["n_mong_hits"] >= 1:
            supports.append(
                f"S4_COGNATE_SEQGAIN: MongSG={sg['mong_seqgain']:+.3f} > max(Basq={sg['basq_seqgain']:+.3f}, "
                f"Finn={sg['finn_seqgain']:+.3f}) (margin={sg['mong_minus_max_ctrl']:+.3f}, hits={sg['n_mong_hits']}/{sg['n_anchored_frames']})."
            )
    if cal_match:
        supports.append(f"S4_CALENDAR_ANCHOR: BabelStone calendar confirms '{cal_match}'.")

    # Decide verdict cleanly
    if conflicts:
        # Distinguish pure conflict vs partial conflict (e.g. dalu: confirmed SEVEN calendar anchor + p_logo=0.69,
        # but vowel 'a' of 'dalu' conflicts with front suffixes -en/-er/-de -> highlight both!)
        return "CONFLICTING_EVIDENCE", conflicts + supports
    if len(supports) >= 2:
        return "INDEPENDENTLY_CORROBORATED", supports
    if len(supports) == 1:
        return "PARTIALLY_CONSISTENT", supports
    return "PARTIALLY_CONSISTENT", ["No contradictions detected, but limited positive signal on Kane-only frames."]


def main() -> None:
    rng_py = random.Random(SEED)
    rng_np = np.random.default_rng(SEED)

    corpus = json.loads((PROC_DIR / "corpus_blocks.json").read_text(encoding="utf-8"))
    kane_lex = json.loads((PROC_DIR / "kane2009_lexicon.json").read_text(encoding="utf-8"))
    ml_lex = json.loads((PROC_DIR / "lexicon_multilayer.json").read_text(encoding="utf-8"))["entries"]
    splits = json.loads((PROC_DIR / "splits.json").read_text(encoding="utf-8"))
    struct_cls = json.loads((PROC_DIR / "exp01_structural_classes.json").read_text(encoding="utf-8"))
    exp02_data = json.loads((PROC_DIR / "exp02_harmony_shape_preds.json").read_text(encoding="utf-8"))
    exp05_data = json.loads((PROC_DIR / "exp05_preregistered_candidates.json").read_text(encoding="utf-8"))
    exp06_metrics = json.loads((ROOT / "experiments" / "exp06_blind_epitaph_validation" / "metrics.json").read_text(encoding="utf-8"))
    exp07_metrics = json.loads((ROOT / "experiments" / "exp07_vowel_overlapping_bilingual" / "metrics.json").read_text(encoding="utf-8"))
    comp_lex = json.loads((PROC_DIR / "comparanda_lexicons.json").read_text(encoding="utf-8"))

    # Splits
    exp_docs = set(splits["epitaph_split"]["explore_train_docs"])
    blind_docs = set(splits["epitaph_split"]["blind_test_docs"])
    exp_blocks = [b for d, doc in corpus["documents"].items() if d in exp_docs for b in doc["blocks"]]
    blind_blocks = [b for d, doc in corpus["documents"].items() if d in blind_docs for b in doc["blocks"]]
    all_blocks = [b for doc in corpus["documents"].values() for b in doc["blocks"]]

    # Frozen lookups from EXP02, EXP05, EXP06, EXP07
    exp02_by_char = {u["char"]: u for u in exp02_data["unread_predictions"]}
    exp05_phono_by_char = {u["char"]: u for u in exp05_data["phonogram_proposals"]}
    exp05_logo_by_char = {u["char"]: u for u in exp05_data["logogram_profiles"]}
    exp06_struct_by_char = {u["char"]: u for u in exp06_metrics["test_f1_structural_generalization"]["details"]}
    exp07_dir_by_char = {u["char"]: u for u in exp07_metrics["g1_vowel_overlapping"]["unread_phonogram_directional_predictions"]}

    ou_profiles = exp07_metrics["g2_ou_front_back_split"]["all_ou_profiles"]
    base_p_front = exp07_metrics["g2_ou_front_back_split"]["train_base_p_front_vs_back_a"]
    front_ou_chars = {r["char"] for r in ou_profiles if r["H_fb_train"] > 0.35}
    back_ou_chars = {r["char"] for r in ou_profiles if r["H_fb_train"] < -0.35}

    # Build exact EXP04/EXP05 Para-Mongolic & size-matched Basque/Finnish cognate indices
    mong_wts = build_mongolic_lexicon(comp_lex)
    idx_mong = FastCognateIndex(mong_wts, "MiddleMongolian+Dagur")
    idx_basq = FastCognateIndex(build_matched_size_control(comp_lex["basque_ctrl_freq"], idx_mong.n_forms, rng_np), "Basque")
    idx_finn = FastCognateIndex(build_matched_size_control(comp_lex["finnish_ctrl_freq"], idx_mong.n_forms, rng_np), "Finnish")
    gloss_lut = build_gloss_lookup(comp_lex)

    # Context stats for explore_train AND full_8text_kane_only
    ctx_exp = compute_context_stats_for_split(exp_blocks, kane_lex, front_ou_chars, back_ou_chars, base_p_front)
    ctx_full = compute_context_stats_for_split(all_blocks, kane_lex, front_ou_chars, back_ou_chars, base_p_front)

    # Sample frames for baseline subtraction (same protocol as EXP05, using explore_train blocks)
    kane_rmap = ctx_exp["kane_rmap"]
    sample_frames: list[tuple[str, str]] = []
    for bstr, _ in ctx_exp["block_counts"].most_common(400):
        if len(bstr) >= 2 and all(ch in kane_rmap for ch in bstr):
            pos = len(bstr) // 2
            sample_frames.append(("".join(kane_rmap[c] for c in bstr[:pos]), "".join(kane_rmap[c] for c in bstr[pos + 1 :])))

    bl_cache: dict[str, tuple[float, float, float]] = {}

    # ------------------------------------------------------------------
    # 1. Per-proposal blind evaluation across all 26 Róna-Tas (2026) signs
    # ------------------------------------------------------------------
    rt_chars = [ch for ch, e in ml_lex.items() if e.get("ronatas2026") is not None]
    rt_chars.sort(key=lambda ch: (-ctx_full["freq"][ch], ord(ch)))

    per_proposal = []
    for ch in rt_chars:
        entry = ml_lex[ch]
        rt = entry["ronatas2026"]
        phono = rt["phonology"]
        norm_r = rt["norm_reading"]

        sc_info = struct_cls.get(ch, {})
        e02 = exp02_by_char.get(ch, {})
        e05_p = exp05_phono_by_char.get(ch)
        e05_l = exp05_logo_by_char.get(ch)
        e06_s = exp06_struct_by_char.get(ch, {})
        e07_d = exp07_dir_by_char.get(ch, {})

        f_exp = ctx_exp["freq"][ch]
        f_full = ctx_full["freq"][ch]
        p_init_full = ctx_full["pos_counts"][ch]["initial"] / max(1, f_full)
        p_stand_full = ctx_full["pos_counts"][ch]["standalone"] / max(1, f_full)

        cal_list = entry.get("babelstone_calendar") or []
        cal_anchor = "; ".join(f"{x['type']}:{x['gloss']}" for x in cal_list) if cal_list else None

        exp_eval = {
            "harmony": eval_harmony_for_reading(ch, phono, ctx_exp),
            "dir_overlap": eval_dir_overlap_for_reading(ch, phono, ctx_exp),
            "seqgain": eval_seqgain_for_reading(
                ch, norm_r, ctx_exp, idx_mong, idx_basq, idx_finn, sample_frames, gloss_lut, bl_cache
            ),
        }
        full_eval = {
            "harmony": eval_harmony_for_reading(ch, phono, ctx_full),
            "dir_overlap": eval_dir_overlap_for_reading(ch, phono, ctx_full),
            "seqgain": eval_seqgain_for_reading(
                ch, norm_r, ctx_full, idx_mong, idx_basq, idx_finn, sample_frames, gloss_lut, bl_cache
            ),
        }

        rec = {
            "char": ch,
            "codepoint": f"U+{ord(ch):05X}",
            "hohhot_id": rt["hohhot_id"],
            "kane_no": entry["kane2009"].get("kane_no"),
            "page": rt["page"],
            "reading_or_gloss": rt["reading_or_gloss"],
            "norm_reading": norm_r,
            "kind": rt["kind"],
            "phonology": phono,
            "notes": rt["notes"],
            "competing_readings": rt["competing_readings"],
            "freq_explore": f_exp,
            "freq_blind": f_full - f_exp,
            "freq_all": f_full,
            "full_p_initial_all": round(p_init_full, 4),
            "full_p_standalone": round(p_stand_full, 4),
            "exp01_p_logo": round(sc_info["p_logogram"], 4) if "p_logogram" in sc_info else None,
            "exp01_predicted_class": sc_info.get("predicted_class"),
            "exp06_blind_p_logo": e06_s.get("blind_p_logo"),
            "exp02_pred_harmony_3way": e02.get("pred_harmony_3way"),
            "exp02_harmony_conf": e02.get("harmony_conf"),
            "exp02_pred_shape": e02.get("pred_syllable_shape"),
            "exp02_p_vinit": e02.get("p_vowel_initial_V_VC"),
            "exp05_tier": e05_p["tier"] if e05_p else ("LOGOGRAM_PROFILE" if e05_l else None),
            "exp05_top3": [x["reading"] for x in e05_p["top3_readings"]] if e05_p else None,
            "exp07_pred_vowel": e07_d.get("pred_primary_vowel_combined"),
            "exp07_pred_conf": e07_d.get("conf_combined"),
            "babelstone_calendar_anchor": cal_anchor,
            "explore_train": exp_eval,
            "full_8text": full_eval,
        }
        verdict, verdict_reasons = assign_verdict(rec)
        rec["verdict"] = verdict
        rec["verdict_reasons"] = verdict_reasons
        per_proposal.append(rec)

    verdict_counts = Counter(r["verdict"] for r in per_proposal)

    # ------------------------------------------------------------------
    # 2. Aggregate Statistical Tests (1,000-Permutation Nulls + BH-FDR)
    # ------------------------------------------------------------------
    # Candidate pool of real Kane (2009) phonogram readings (for matched random-reading null!)
    kane_phono_pool = [
        (info["norm_reading"], decompose_phonology(info["norm_reading"]))
        for info in kane_lex.values()
        if info.get("category") in ("phonogram", "dual_logo_phono") and info.get("norm_reading")
    ]
    kane_non_i_pool = [
        (r, ph) for r, ph in kane_phono_pool if ph.get("harmony_3way") in ("back_a", "back_ou", "front_e")
    ]
    kane_v_shape_pool = [
        (r, ph) for r, ph in kane_phono_pool if ph.get("syllable_type") in ("V", "CV", "VC") and ph.get("primary_vowel")
    ]

    aggregate_tests: dict[str, Any] = {}
    p_registry: list[tuple[str, float]] = []

    # (i) Structural class AUC: EXP01 p_logo separating RT gloss/CVC/POLY/standalone-root vs CV/C/bound-VC
    # Note: exclude semantic gloss U+18B50? NO — keep ALL proposals with EXP01 p_logo to be 100% honest,
    # AND also report phonetic-only (24 proposals, excluding semantic glosses)!
    for label, include_gloss in [("all_in_exp01", True), ("phonetic_only_in_exp01", False)]:
        sub = [
            r for r in per_proposal
            if r["exp01_p_logo"] is not None and (include_gloss or r["kind"] == "published_transcription")
        ]
        y_root = [
            1 if (
                r["kind"] == "semantic_gloss"
                or (r["phonology"] or {}).get("syllable_type") in ("CVC", "POLY")
                or r["reading_or_gloss"] in ("ul2", "od2")
            ) else 0
            for r in sub
        ]
        s_logo = [r["exp01_p_logo"] for r in sub]
        obs_auc = roc_auc_manual(y_root, s_logo)
        null_aucs = []
        for _ in range(N_PERM):
            yp = list(y_root)
            rng_py.shuffle(yp)
            null_aucs.append(roc_auc_manual(yp, s_logo))
        p_auc = (1 + sum(1 for v in null_aucs if v >= obs_auc)) / (N_PERM + 1)
        aggregate_tests[f"structural_p_logo_auc_{label}"] = {
            "n_signs": len(sub),
            "n_root_or_gloss": sum(y_root),
            "n_phonogram": len(y_root) - sum(y_root),
            "roc_auc": round(obs_auc, 4),
            "null_mean_auc": round(float(np.mean(null_aucs)), 4),
            "perm_p": round(p_auc, 4),
        }
        p_registry.append((f"structural_p_logo_auc_{label}", p_auc))

    # (ia) Syllable shape / vowel-initiality test on EXP02 p_vinit (for signs in EXP02)
    # Compare EXP02 p_vinit for RT V/VC/C coda-like vs consonant-initial CV/CVC/POLY
    sub_sh = [
        r for r in per_proposal
        if r["exp02_p_vinit"] is not None and r["kind"] == "published_transcription"
    ]
    # Test 1: Strict non-initial phonograms (VC/C excluding initial-only root ul2/od2) vs C-initial (CV/CVC/POLY)
    y_coda_vc = [
        1 if ((r["phonology"] or {}).get("syllable_type") in ("VC", "C") and r["reading_or_gloss"] not in ("ul2", "od2")) else 0
        for r in sub_sh
    ]
    s_vinit = [r["exp02_p_vinit"] for r in sub_sh]
    obs_auc_sh = roc_auc_manual(y_coda_vc, s_vinit)
    null_sh = []
    for _ in range(N_PERM):
        yp = list(y_coda_vc)
        rng_py.shuffle(yp)
        null_sh.append(roc_auc_manual(yp, s_vinit))
    p_sh = (1 + sum(1 for v in null_sh if v >= obs_auc_sh)) / (N_PERM + 1)
    aggregate_tests["syllable_shape_bound_vc_c_vs_cinit_exp02_vinit"] = {
        "n_signs": len(sub_sh),
        "n_bound_vc_c": sum(y_coda_vc),
        "roc_auc": round(obs_auc_sh, 4),
        "null_mean_auc": round(float(np.mean(null_sh)), 4),
        "perm_p": round(p_sh, 4),
    }
    p_registry.append(("syllable_shape_bound_vc_c_vs_cinit_exp02_vinit", p_sh))

    # (ii) Harmony agreement permutation tests (freq >= 2 and freq >= 3; explore_train and full_8text)
    for split_key, ctx in [("explore_train", ctx_exp), ("full_8text", ctx_full)]:
        for min_f in (2, 3):
            f_field = "freq_explore" if split_key == "explore_train" else "freq_all"
            sub_h = [
                r for r in per_proposal
                if r["kind"] == "published_transcription"
                and r[f_field] >= min_f
                and r[split_key]["harmony"].get("evaluable")
            ]
            if not sub_h:
                continue
            # Token-weighted AND macro-mean agreement on 3-way AND refined 4-way (2-way)
            obs_tok_h3 = sum(r[split_key]["harmony"]["h3_match_tokens"] for r in sub_h) / max(
                1, sum(r[split_key]["harmony"]["n_h3_neighbors"] for r in sub_h)
            )
            obs_macro_h3 = float(np.mean([r[split_key]["harmony"]["h3_agree_rate"] for r in sub_h]))
            obs_tok_h2r = sum(r[split_key]["harmony"]["h2_ref4_match_tokens"] for r in sub_h) / max(
                1, sum(r[split_key]["harmony"]["n_h2_ref4_neighbors"] for r in sub_h)
            )
            obs_macro_h2r = float(np.mean([r[split_key]["harmony"]["h2_ref4_agree_rate"] for r in sub_h]))

            # Null: sample random Kane non-i phonogram reading for each sign in sub_h
            null_tok_h3, null_tok_h2r = [], []
            for _ in range(N_PERM):
                m3, t3, m2, t2 = 0, 0, 0, 0
                for r in sub_h:
                    _, rand_ph = rng_py.choice(kane_non_i_pool)
                    ch = r["char"]
                    c3 = ctx["nb_h3"][ch]
                    c2 = ctx["nb_h2_ref4"][ch]
                    m3 += c3[rand_ph["harmony_3way"]]
                    t3 += sum(c3.values())
                    m2 += c2[rand_ph["harmony_2way"]]
                    t2 += sum(c2.values())
                null_tok_h3.append(m3 / max(1, t3))
                null_tok_h2r.append(m2 / max(1, t2))

            p_h3 = (1 + sum(1 for v in null_tok_h3 if v >= obs_tok_h3)) / (N_PERM + 1)
            p_h2r = (1 + sum(1 for v in null_tok_h2r if v >= obs_tok_h2r)) / (N_PERM + 1)
            tkey = f"harmony_{split_key}_freq_ge_{min_f}"
            aggregate_tests[tkey] = {
                "n_signs": len(sub_h),
                "n_neighbor_tokens_h3": sum(r[split_key]["harmony"]["n_h3_neighbors"] for r in sub_h),
                "obs_tok_h3_agree": round(obs_tok_h3, 4),
                "obs_macro_h3_agree": round(obs_macro_h3, 4),
                "null_tok_h3_mean": round(float(np.mean(null_tok_h3)), 4),
                "perm_p_h3": round(p_h3, 4),
                "n_neighbor_tokens_h2_ref4": sum(r[split_key]["harmony"]["n_h2_ref4_neighbors"] for r in sub_h),
                "obs_tok_h2_ref4_agree": round(obs_tok_h2r, 4),
                "obs_macro_h2_ref4_agree": round(obs_macro_h2r, 4),
                "null_tok_h2_ref4_mean": round(float(np.mean(null_tok_h2r)), 4),
                "perm_p_h2_ref4": round(p_h2r, 4),
            }
            p_registry.append((f"{tkey}_h3", p_h3))
            p_registry.append((f"{tkey}_h2_ref4", p_h2r))

    # (iii) Directional (C)V -> VC vowel-overlapping permutation test
    for split_key, ctx in [("explore_train", ctx_exp), ("full_8text", ctx_full)]:
        sub_ov = [
            r for r in per_proposal
            if r["kind"] == "published_transcription" and r[split_key]["dir_overlap"].get("evaluable")
        ]
        tot_tr = sum(r[split_key]["dir_overlap"]["n_triggers"] for r in sub_ov)
        tot_hit = sum(r[split_key]["dir_overlap"]["n_matches"] for r in sub_ov)
        tot_ni = sum(r[split_key]["dir_overlap"]["n_triggers_non_i"] for r in sub_ov)
        tot_hit_ni = sum(r[split_key]["dir_overlap"]["n_matches_non_i"] for r in sub_ov)
        obs_ov = tot_hit / max(1, tot_tr)
        obs_ov_ni = tot_hit_ni / max(1, tot_ni)

        null_ov = []
        for _ in range(N_PERM):
            nh, nt = 0, 0
            for r in sub_ov:
                _, rand_ph = rng_py.choice(kane_v_shape_pool)
                ev = eval_dir_overlap_for_reading(r["char"], rand_ph, ctx)
                nh += ev["n_matches"]
                nt += ev["n_triggers"]
            null_ov.append(nh / max(1, nt) if nt > 0 else 0.0)
        p_ov = (1 + sum(1 for v in null_ov if v >= obs_ov)) / (N_PERM + 1)
        tkey = f"dir_overlap_{split_key}"
        aggregate_tests[tkey] = {
            "n_signs": len(sub_ov),
            "n_triggers": tot_tr,
            "n_matches": tot_hit,
            "obs_match_rate": round(obs_ov, 4),
            "n_triggers_non_i": tot_ni,
            "n_matches_non_i": tot_hit_ni,
            "obs_match_rate_non_i": round(obs_ov_ni, 4),
            "null_mean_rate": round(float(np.mean(null_ov)), 4),
            "perm_p": round(p_ov, 4),
        }
        p_registry.append((tkey, p_ov))

    # (iv) Para-Mongolic Cognate SeqGain permutation test (Mongolic vs random Kane readings & vs Basque/Finnish controls!)
    kane_all_readings = sorted({r for r, _ in kane_phono_pool})
    # Pre-cache baselines for all Kane readings
    for r_str in kane_all_readings:
        if r_str not in bl_cache:
            bl_cache[r_str] = (
                float(np.mean([idx_mong.word_score(p + r_str + s) for p, s in sample_frames])),
                float(np.mean([idx_basq.word_score(p + r_str + s) for p, s in sample_frames])),
                float(np.mean([idx_finn.word_score(p + r_str + s) for p, s in sample_frames])),
            )

    for split_key, ctx in [("explore_train", ctx_exp), ("full_8text", ctx_full)]:
        sub_sg = [
            r for r in per_proposal
            if r["kind"] == "published_transcription" and r[split_key]["seqgain"].get("evaluable")
        ]
        obs_m = float(np.mean([r[split_key]["seqgain"]["mong_seqgain"] for r in sub_sg]))
        obs_b = float(np.mean([r[split_key]["seqgain"]["basq_seqgain"] for r in sub_sg]))
        obs_f = float(np.mean([r[split_key]["seqgain"]["finn_seqgain"] for r in sub_sg]))
        obs_margin = float(np.mean([r[split_key]["seqgain"]["mong_minus_max_ctrl"] for r in sub_sg]))

        # Precompute per-sign score table for all candidate readings (fast!)
        # Null A: sample random Kane phonogram reading per sign
        # Null B: shuffle the Róna-Tas readings among the signs in sub_sg
        rt_readings_sub = [r["norm_reading"] for r in sub_sg]
        sign_r_scores: dict[tuple[str, str], tuple[float, float]] = {}

        def get_sg_and_margin(ch: str, rd: str) -> tuple[float, float]:
            key = (ch, rd)
            if key not in sign_r_scores:
                ev = eval_seqgain_for_reading(
                    ch, rd, ctx, idx_mong, idx_basq, idx_finn, sample_frames, gloss_lut, bl_cache
                )
                sign_r_scores[key] = (ev["mong_seqgain"] or 0.0, ev["mong_minus_max_ctrl"] or 0.0)
            return sign_r_scores[key]

        null_rand_m, null_rand_margin = [], []
        null_shuf_m, null_shuf_margin = [], []
        for _ in range(N_PERM):
            # Null A: random Kane phonogram
            ms, mgs = [], []
            for r in sub_sg:
                rd = rng_py.choice(kane_all_readings)
                sm, mg = get_sg_and_margin(r["char"], rd)
                ms.append(sm)
                mgs.append(mg)
            null_rand_m.append(float(np.mean(ms)))
            null_rand_margin.append(float(np.mean(mgs)))

            # Null B: shuffled Róna-Tas readings across these signs
            perm_rds = list(rt_readings_sub)
            rng_py.shuffle(perm_rds)
            ms2, mgs2 = [], []
            for r, rd in zip(sub_sg, perm_rds):
                sm, mg = get_sg_and_margin(r["char"], rd)
                ms2.append(sm)
                mgs2.append(mg)
            null_shuf_m.append(float(np.mean(ms2)))
            null_shuf_margin.append(float(np.mean(mgs2)))

        p_rand_m = (1 + sum(1 for v in null_rand_m if v >= obs_m)) / (N_PERM + 1)
        p_rand_mg = (1 + sum(1 for v in null_rand_margin if v >= obs_margin)) / (N_PERM + 1)
        p_shuf_m = (1 + sum(1 for v in null_shuf_m if v >= obs_m)) / (N_PERM + 1)
        p_shuf_mg = (1 + sum(1 for v in null_shuf_margin if v >= obs_margin)) / (N_PERM + 1)

        # Paired Wilcoxon signed-rank: Mongolic SeqGain vs max(Basque, Finnish) across signs
        diffs = [r[split_key]["seqgain"]["mong_minus_max_ctrl"] for r in sub_sg]
        n_pos = sum(1 for d in diffs if d > 0)
        wilcox_p = (
            float(stats.wilcoxon(diffs, alternative="greater").pvalue)
            if len([d for d in diffs if d != 0]) >= 5
            else None
        )

        tkey = f"seqgain_{split_key}"
        aggregate_tests[tkey] = {
            "n_signs": len(sub_sg),
            "mean_mong_seqgain": round(obs_m, 4),
            "mean_basq_seqgain": round(obs_b, 4),
            "mean_finn_seqgain": round(obs_f, 4),
            "mean_mong_minus_max_ctrl": round(obs_margin, 4),
            "n_mong_beats_both_controls": n_pos,
            "wilcoxon_greater_p": round(wilcox_p, 4) if wilcox_p is not None else None,
            "null_rand_kane_mean_mong_sg": round(float(np.mean(null_rand_m)), 4),
            "perm_p_vs_rand_kane_mong_sg": round(p_rand_m, 4),
            "null_rand_kane_mean_margin": round(float(np.mean(null_rand_margin)), 4),
            "perm_p_vs_rand_kane_margin": round(p_rand_mg, 4),
            "null_shuffled_rt_mean_mong_sg": round(float(np.mean(null_shuf_m)), 4),
            "perm_p_vs_shuffled_rt_mong_sg": round(p_shuf_m, 4),
            "null_shuffled_rt_mean_margin": round(float(np.mean(null_shuf_margin)), 4),
            "perm_p_vs_shuffled_rt_margin": round(p_shuf_mg, 4),
        }
        p_registry.append((f"{tkey}_vs_rand_kane_mong", p_rand_m))
        p_registry.append((f"{tkey}_vs_rand_kane_margin", p_rand_mg))
        p_registry.append((f"{tkey}_vs_shuffled_rt_mong", p_shuf_m))

    # Apply Benjamini-Hochberg FDR across all registered aggregate permutation tests
    q_vals = benjamini_hochberg([p for _, p in p_registry])
    fdr_table = [
        {"test": name, "perm_p": round(p, 4), "bh_fdr_q": round(q, 4)}
        for (name, p), q in zip(p_registry, q_vals)
    ]

    # ------------------------------------------------------------------
    # 3. Corpus-Wide 4-Class Vowel Harmony & (C)V -> VC MI Upgrade
    # ------------------------------------------------------------------
    corroborated_rt_map: dict[str, dict[str, Any]] = {}
    for r in per_proposal:
        if r["verdict"] == "INDEPENDENTLY_CORROBORATED" and r["kind"] == "published_transcription" and r["phonology"]:
            ph_copy = dict(r["phonology"])
            if r["full_8text"]["harmony"].get("possible_front_rounded_ou"):
                ph_copy["override_front_ou"] = True
            corroborated_rt_map[r["char"]] = ph_copy

    mi_upgrade = {
        "n_corroborated_rt_phonetic_added": len(corroborated_rt_map),
        "corroborated_rt_added_list": [
            f"U+{ord(ch):05X}:{ml_lex[ch]['ronatas2026']['reading_or_gloss']}" for ch in corroborated_rt_map
        ],
        "explore_train": compute_corpus_mi_upgrade(exp_blocks, kane_lex, front_ou_chars, back_ou_chars, corroborated_rt_map),
        "blind_test": compute_corpus_mi_upgrade(blind_blocks, kane_lex, front_ou_chars, back_ou_chars, corroborated_rt_map),
        "full_8text": compute_corpus_mi_upgrade(all_blocks, kane_lex, front_ou_chars, back_ou_chars, corroborated_rt_map),
    }

    # ------------------------------------------------------------------
    # 4. Save metrics.json
    # ------------------------------------------------------------------
    metrics = {
        "experiment": "exp12_ronatas2026_blind_crosstest",
        "seed": SEED,
        "n_perm": N_PERM,
        "n_proposals_tested": len(per_proposal),
        "verdict_counts": dict(verdict_counts),
        "aggregate_tests": aggregate_tests,
        "bh_fdr_summary": fdr_table,
        "corpus_mi_upgrade": mi_upgrade,
        "per_proposal": per_proposal,
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------
    # 5. Publication-Grade 4-Panel Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 10.5), dpi=160)
    fig.suptitle(
        "EXP12: Strictly Blind External Cross-Validation of 26 Róna-Tas (2026) Proposals vs Frozen EXP01–EXP07 Models",
        fontsize=13,
        fontweight="bold",
    )

    verdict_colors = {
        "INDEPENDENTLY_CORROBORATED": "#2ca02c",
        "PARTIALLY_CONSISTENT": "#1f77b4",
        "CONFLICTING_EVIDENCE": "#d62728",
        "UNDERPOWERED": "#999999",
    }

    # Panel A: Structural Class Separation (EXP01 p_logo vs Proposal Type)
    ax = axes[0, 0]
    sub_a = [r for r in per_proposal if r["exp01_p_logo"] is not None]
    sub_a.sort(key=lambda r: r["exp01_p_logo"])
    y_pos = np.arange(len(sub_a))
    vals = [r["exp01_p_logo"] for r in sub_a]
    cols = [verdict_colors[r["verdict"]] for r in sub_a]
    lbls = [
        f"U+{r['codepoint'][-3:]} {r['reading_or_gloss']} ({(r['phonology'] or {}).get('syllable_type') or 'GLOSS'}, f={r['freq_all']})"
        for r in sub_a
    ]
    ax.barh(y_pos, vals, color=cols, edgecolor="black", linewidth=0.5, alpha=0.88)
    ax.axvline(0.50, color="black", linestyle="--", linewidth=1.0, label="EXP01 Logo/Phono Gate (0.50)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(lbls, fontsize=7.5)
    ax.set_xlabel("Frozen EXP01 Blind p(Logogram)")
    auc_ph = aggregate_tests["structural_p_logo_auc_phonetic_only_in_exp01"]
    ax.set_title(
        f"A. Structural Alignment (Phonetic AUC={auc_ph['roc_auc']:.3f}, p={auc_ph['perm_p']:.4f})"
    )
    ax.set_xlim(0, 1.05)
    ax.legend(frameon=False, fontsize=8, loc="lower right")

    # Panel B: Para-Mongolic SeqGain vs Max Unrelated Control (full_8text, Kane-only frames)
    ax = axes[0, 1]
    sub_b = [
        r for r in per_proposal
        if r["kind"] == "published_transcription" and r["full_8text"]["seqgain"].get("evaluable")
    ]
    xs_b = [max(r["full_8text"]["seqgain"]["basq_seqgain"], r["full_8text"]["seqgain"]["finn_seqgain"]) for r in sub_b]
    ys_b = [r["full_8text"]["seqgain"]["mong_seqgain"] for r in sub_b]
    sz_b = [40 + 18 * r["full_8text"]["seqgain"]["n_anchored_frames"] for r in sub_b]
    cs_b = [verdict_colors[r["verdict"]] for r in sub_b]
    ax.scatter(xs_b, ys_b, c=cs_b, s=sz_b, edgecolors="black", linewidths=0.7, alpha=0.88, zorder=3)
    lo_b = min(xs_b + ys_b + [-0.6]) - 0.15
    hi_b = max(xs_b + ys_b + [1.5]) + 0.25
    ax.plot([lo_b, hi_b], [lo_b, hi_b], linestyle="--", color="gray", linewidth=1.0, label="Mongolic = max(Basque, Finnish)")
    # Explicit non-overlapping label offsets (dx, dy) in points for clustered points
    custom_off = {
        "d2": (6, 4), "nas": (6, 3), "hoii": (6, -2), "dalu": (7, 2), "mu2": (-54, 6),
        "xar": (6, 3), "do2": (6, 3), "mod": (-58, 4),
        "shi": (-58, 5), "l4": (4, 8), "na2": (6, -9), "ri3": (6, -3),
        "kus": (6, 4), "od2": (6, -8), "che": (-54, 4), "zhul": (6, -8),
        "de2": (-50, -10), "li4": (-12, 9), "hus": (6, 6), "un3": (-18, -12), "ri2": (6, -4),
    }
    for r, x, y in zip(sub_b, xs_b, ys_b):
        dx, dy = custom_off.get(r["reading_or_gloss"], (5, 3))
        ax.annotate(
            f"{r['reading_or_gloss']} (U+{r['codepoint'][-3:]})",
            (x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.2,
            arrowprops=dict(arrowstyle="-", color="#666666", lw=0.45) if abs(dx) > 15 or abs(dy) > 8 else None,
        )
    sg_full = aggregate_tests["seqgain_full_8text"]
    ax.set_xlim(lo_b, hi_b + 0.12)
    ax.set_ylim(min(ys_b) - 0.22, max(ys_b) + 0.22)
    ax.set_xlabel("max(Basque, Finnish) Size-Matched Control SeqGain")
    ax.set_ylabel("Middle Mongolian + Dagur SeqGain")
    ax.set_title(
        f"B. Cognate SeqGain ({sg_full['n_mong_beats_both_controls']}/{sg_full['n_signs']} beat controls, "
        f"p_rand={sg_full['perm_p_vs_rand_kane_mong_sg']:.4f})"
    )
    ax.legend(frameon=False, fontsize=8, loc="upper left")

    # Panel C: Within-Block Harmony Agreement & Corpus-Wide 4-Class MI Upgrade
    ax = axes[1, 0]
    splits_lbl = ["explore_train", "blind_test", "full_8text"]
    x_c = np.arange(len(splits_lbl))
    w_c = 0.25
    mi_kane = [mi_upgrade[s]["kane_original"]["h2_mi_bits"] for s in splits_lbl]
    mi_e07 = [mi_upgrade[s]["exp07_ou_split_4class"]["h2_mi_bits"] for s in splits_lbl]
    mi_rt = [mi_upgrade[s]["exp07_plus_corroborated_rt2026"]["h2_mi_bits"] for s in splits_lbl]
    ax.bar(x_c - w_c, mi_kane, width=w_c, color="#7f7f7f", edgecolor="black", linewidth=0.5, label="Kane (2009) 2-way")
    ax.bar(x_c, mi_e07, width=w_c, color="#1f77b4", edgecolor="black", linewidth=0.5, label="+ EXP07 /ö,ü/ 4-class split")
    ax.bar(x_c + w_c, mi_rt, width=w_c, color="#2ca02c", edgecolor="black", linewidth=0.5, label="+ Corroborated RT2026")
    for idx_s in range(len(splits_lbl)):
        ax.text(x_c[idx_s] - w_c, mi_kane[idx_s] + 0.004, f"{mi_kane[idx_s]:.3f}", ha="center", fontsize=7.5)
        ax.text(x_c[idx_s], mi_e07[idx_s] + 0.004, f"{mi_e07[idx_s]:.3f}", ha="center", fontsize=7.5)
        ax.text(x_c[idx_s] + w_c, mi_rt[idx_s] + 0.004, f"{mi_rt[idx_s]:.3f}", ha="center", fontsize=7.5)
    ax.set_xticks(x_c)
    ax.set_xticklabels(["Explore Train\n(5 texts)", "Blind Test\n(3 epitaphs)", "Full Corpus\n(8 texts)"])
    ax.set_ylabel("Within-Block 2-Way Harmony MI (bits)")
    ax.set_title("C. Corpus-Wide Harmony MI Upgrade (Kane → EXP07 /ö,ü/ → +RT2026)")
    ax.set_ylim(0, max(mi_rt + [0.15]) * 1.28)
    ax.legend(frameon=False, fontsize=8, loc="upper right")

    # Panel D: Rule-Based Verdict Breakdown of All 26 Proposals (Types & Tokens)
    ax = axes[1, 1]
    v_order = ["INDEPENDENTLY_CORROBORATED", "PARTIALLY_CONSISTENT", "CONFLICTING_EVIDENCE", "UNDERPOWERED"]
    v_short = ["Independently\nCorroborated", "Partially\nConsistent", "Conflicting\nEvidence", "Underpowered\n(f≤2 / gloss)"]
    t_cnts = [verdict_counts.get(v, 0) for v in v_order]
    tok_cnts = [sum(r["freq_all"] for r in per_proposal if r["verdict"] == v) for v in v_order]
    x_d = np.arange(len(v_order))
    b1 = ax.bar(x_d - 0.18, t_cnts, width=0.35, color=[verdict_colors[v] for v in v_order], edgecolor="black", linewidth=0.6, label="Sign Types (total=26)")
    ax2 = ax.twinx()
    b2 = ax2.bar(x_d + 0.18, tok_cnts, width=0.35, color=[verdict_colors[v] for v in v_order], edgecolor="black", linewidth=0.6, alpha=0.45, hatch="//", label="Corpus Tokens (total=100)")
    for i, (tc, tkc) in enumerate(zip(t_cnts, tok_cnts)):
        ax.text(x_d[i] - 0.18, tc + 0.3, str(tc), ha="center", fontsize=8.5, fontweight="bold")
        ax2.text(x_d[i] + 0.18, tkc + 1.0, str(tkc), ha="center", fontsize=8.5)
    ax.set_xticks(x_d)
    ax.set_xticklabels(v_short, fontsize=8.5)
    ax.set_ylabel("Number of Sign Types")
    ax2.set_ylabel("Total Corpus Tokens")
    ax.set_title("D. Blind Cross-Test Verdict Summary (26 Róna-Tas 2026 Proposals)")
    ax.set_ylim(0, max(t_cnts + [5]) * 1.25)
    ax2.set_ylim(0, max(tok_cnts + [10]) * 1.25)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig_path = EXP_DIR / "exp12_ronatas2026_blind_crosstest.png"
    plt.savefig(fig_path, dpi=160)
    plt.close()

    # ------------------------------------------------------------------
    # 6. Write Comprehensive notes.md
    # ------------------------------------------------------------------
    lines = [
        "# Experiment 12: Strictly Blind External Cross-Validation of 26 Róna-Tas (2026) Proposals",
        "",
        "## 1. Scientific Design & Zero-Leakage Protocol",
        "- All models in `EXP01`–`EXP07` were trained **exclusively on Kane (2009)** and never saw Róna-Tas (2026).",
        "- All 26 proposals from Róna-Tas (2026, vol. II, pp. 803–810; 100 corpus tokens) are evaluated using strictly Kane-2009-only neighbors (no Róna-Tas proposal is ever used to score another).",
        "- Both `explore_train` (frozen 5-text split) and `full_8text` (all 8 texts, Kane-only context) are reported separately.",
        f"- Deterministic `SEED = {SEED}`, `{N_PERM}` permutations per null, Benjamini-Hochberg FDR correction across the aggregate test family.",
        "",
        "## 2. Aggregate Statistical Tests (1,000-Permutation Nulls + BH-FDR)",
        "| Test | N | Observed | Null Mean | Perm p | BH-FDR q |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    q_map = {x["test"]: x["bh_fdr_q"] for x in fdr_table}

    def fmt_row(label: str, n: Any, obs: Any, nul: Any, p: float, qk: str) -> str:
        return f"| {label} | {n} | {obs} | {nul} | {p:.4f} | {q_map.get(qk, 1.0):.4f} |"

    st_all = aggregate_tests["structural_p_logo_auc_all_in_exp01"]
    st_ph = aggregate_tests["structural_p_logo_auc_phonetic_only_in_exp01"]
    sh_t = aggregate_tests["syllable_shape_bound_vc_c_vs_cinit_exp02_vinit"]
    lines.append(fmt_row(f"EXP01 p_logo AUC (all {st_all['n_signs']} in explore_train)", st_all["n_signs"], f"{st_all['roc_auc']:.4f}", f"{st_all['null_mean_auc']:.4f}", st_all["perm_p"], "structural_p_logo_auc_all_in_exp01"))
    lines.append(fmt_row(f"EXP01 p_logo AUC ({st_ph['n_signs']} phonetic proposals)", st_ph["n_signs"], f"{st_ph['roc_auc']:.4f}", f"{st_ph['null_mean_auc']:.4f}", st_ph["perm_p"], "structural_p_logo_auc_phonetic_only_in_exp01"))
    lines.append(fmt_row("EXP02 p_vinit AUC (bound VC/C vs C-initial)", sh_t["n_signs"], f"{sh_t['roc_auc']:.4f}", f"{sh_t['null_mean_auc']:.4f}", sh_t["perm_p"], "syllable_shape_bound_vc_c_vs_cinit_exp02_vinit"))

    for sk in ("explore_train", "full_8text"):
        for mf in (2, 3):
            tk = f"harmony_{sk}_freq_ge_{mf}"
            if tk in aggregate_tests:
                d = aggregate_tests[tk]
                lines.append(fmt_row(f"Harmony 3-way ({sk}, f≥{mf})", f"{d['n_signs']} ({d['n_neighbor_tokens_h3']} tok)", f"{d['obs_tok_h3_agree']:.4f}", f"{d['null_tok_h3_mean']:.4f}", d["perm_p_h3"], f"{tk}_h3"))
                lines.append(fmt_row(f"Harmony refined-4way 2-way ({sk}, f≥{mf})", f"{d['n_signs']} ({d['n_neighbor_tokens_h2_ref4']} tok)", f"{d['obs_tok_h2_ref4_agree']:.4f}", f"{d['null_tok_h2_ref4_mean']:.4f}", d["perm_p_h2_ref4"], f"{tk}_h2_ref4"))
        dov = aggregate_tests[f"dir_overlap_{sk}"]
        lines.append(fmt_row(f"Directional (C)V→VC overlap ({sk})", f"{dov['n_signs']} ({dov['n_triggers']} trig)", f"{dov['obs_match_rate']:.4f}", f"{dov['null_mean_rate']:.4f}", dov["perm_p"], f"dir_overlap_{sk}"))
        dsg = aggregate_tests[f"seqgain_{sk}"]
        lines.append(fmt_row(f"Mongolic+Dagur SeqGain vs rand Kane ({sk})", dsg["n_signs"], f"{dsg['mean_mong_seqgain']:+.4f}", f"{dsg['null_rand_kane_mean_mong_sg']:+.4f}", dsg["perm_p_vs_rand_kane_mong_sg"], f"seqgain_{sk}_vs_rand_kane_mong"))
        lines.append(fmt_row(f"SeqGain Margin (Mong−Ctrl) vs rand Kane ({sk})", dsg["n_signs"], f"{dsg['mean_mong_minus_max_ctrl']:+.4f}", f"{dsg['null_rand_kane_mean_margin']:+.4f}", dsg["perm_p_vs_rand_kane_margin"], f"seqgain_{sk}_vs_rand_kane_margin"))
        lines.append(fmt_row(f"Mongolic+Dagur SeqGain vs shuffled RT ({sk})", dsg["n_signs"], f"{dsg['mean_mong_seqgain']:+.4f}", f"{dsg['null_shuffled_rt_mean_mong_sg']:+.4f}", dsg["perm_p_vs_shuffled_rt_mong_sg"], f"seqgain_{sk}_vs_shuffled_rt_mong"))

    lines.extend(
        [
            "",
            "## 3. Corpus-Wide 4-Class Vowel Harmony & `(C)V → VC` MI Upgrade",
            f"- Corroborated phonetic RT2026 signs added in stage 3: `{mi_upgrade['corroborated_rt_added_list']}`",
            "| Split | Model | H2 Rate | H2 MI (bits) | H4/H3 MI (bits) | (C)V→VC Exact Vowel | (C)V→VC MI (bits) |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for sk in ("explore_train", "blind_test", "full_8text"):
        for mk in ("kane_original", "exp07_ou_split_4class", "exp07_plus_corroborated_rt2026"):
            d = mi_upgrade[sk][mk]
            lines.append(
                f"| {sk} | `{mk}` | {d['h2_agree_rate']:.4f} | {d['h2_mi_bits']:.4f} | "
                f"{d['h4_mi_bits']:.4f} | {d['cv_vc_exact_vowel_rate']:.4f} | {d['cv_vc_mi_bits']:.4f} |"
            )

    lines.extend(
        [
            "",
            f"## 4. Verdict Distribution Across All 26 Proposals: `{dict(verdict_counts)}`",
            "| Unicode | Proposal | Kind | f(all/exp) | EXP01 p_logo | EXP02 H3 / V-init | Full H3 / Ref4-2way | Dir (C)V→VC | Mong SG (Margin) | Verdict |",
            "|---|---|---|---:|---:|---|---|---|---|---|",
        ]
    )
    for r in per_proposal:
        hm = r["full_8text"]["harmony"]
        ov = r["full_8text"]["dir_overlap"]
        sg = r["full_8text"]["seqgain"]
        h_str = f"{hm.get('h3_agree_rate')}/{hm.get('h2_ref4_agree_rate')}" if hm.get("evaluable") else (hm.get("reason") or "-")
        o_str = f"{ov['n_matches']}/{ov['n_triggers']}" if ov.get("evaluable") else "-"
        s_str = f"{sg['mong_seqgain']:+.3f} ({sg['mong_minus_max_ctrl']:+.3f})" if sg.get("evaluable") else "-"
        e2_str = f"{r['exp02_pred_harmony_3way']}/{r['exp02_p_vinit']:.2f}" if r["exp02_p_vinit"] is not None else "-"
        pl_str = f"{r['exp01_p_logo']:.2f}" if r["exp01_p_logo"] is not None else "-"
        lines.append(
            f"| {r['codepoint']} | `{r['reading_or_gloss']}` | {r['kind'][:4]} | {r['freq_all']}/{r['freq_explore']} | "
            f"{pl_str} | {e2_str} | {h_str} | {o_str} | {s_str} | **{r['verdict']}** |"
        )

    lines.extend(["", "## 5. Detailed Case Notes on Key Proposals & Conflicts"])
    for r in per_proposal:
        if r["verdict"] in ("INDEPENDENTLY_CORROBORATED", "CONFLICTING_EVIDENCE") or r["codepoint"] in (
            "U+18C70", "U+18BC2", "U+18B9F", "U+18CC1", "U+18C5D", "U+18CA7", "U+18B50", "U+18BC4", "U+18C8F", "U+18C7D"
        ):
            wits = r["full_8text"]["seqgain"].get("witnesses", [])[:3]
            wit_s = "; ".join(f"`{w['frame']}`→`{w['transcribed']}` ({w['cognate_gloss'] or 'no hit'})" for w in wits)
            lines.append(f"- **{r['codepoint']} (`{r['reading_or_gloss']}`, f={r['freq_all']}) → `{r['verdict']}`**")
            for rs in r["verdict_reasons"]:
                lines.append(f"  - {rs}")
            if wit_s:
                lines.append(f"  - Anchored witnesses: {wit_s}")

    lines.append("")
    (EXP_DIR / "notes.md").write_text("\n".join(lines), encoding="utf-8")

    # Console summary
    print("=== EXP12 COMPLETE ===")
    print(f"Verdict counts (26 proposals): {dict(verdict_counts)}")
    print("\n--- AGGREGATE TESTS ---")
    for row in fdr_table:
        print(f"  {row['test']:<48} perm_p={row['perm_p']:.4f}  BH_FDR_q={row['bh_fdr_q']:.4f}")
    print("\n--- PER-PROPOSAL VERDICTS ---")
    for r in per_proposal:
        sg = r["full_8text"]["seqgain"]
        sg_s = f"MongSG={sg['mong_seqgain']:+.3f} (margin={sg['mong_minus_max_ctrl']:+.3f})" if sg["evaluable"] else "no_frames"
        print(
            f"  {r['codepoint']} {r['reading_or_gloss']:<8} f={r['freq_all']:2d} | {r['verdict']:<27} | {sg_s}"
        )


if __name__ == "__main__":
    main()
