#!/usr/bin/env python3
"""EXP14: Multimodal Hybrid Decipherment Solver v2, Zero-Leakage Blind Validation on
Yelü (Han) Gaoshi (1078 CE, blind_test_v2), Multi-Layer Lexicon v2 Builder, and
Full Evidence Dossiers for the Remaining Unresolved Frontier.

Strict zero-leakage architecture (SEED = 20261213):
  - Fits/calibrates strictly on `explore_v2_full` (10 docs, 6,364 blocks) AND
    `explore_v2_vector` (8 vector-exact docs, 4,148 blocks) for transparent ablation.
  - NEVER accesses `blind_test_v2` (`Epitaph_for_Yelü_Han_Gaoshi`, 744 blocks / 1,715
    graphemes) during training, feature calibration, or candidate ranking.
  - Evaluates four integrated signals:
      (1) Re-fitted 4-class vowel harmony (back_a, back_ou, front_e, front_öü, neutral_i)
      (2) Directional (C)V -> VC Vowel-Overlapping Law (EXP07)
      (3) Gap-aware cross-block collocation, suffix paradigm & formula features (EXP11)
      (4) Para-Mongolic (Middle Mongolian + ILCAA Dagur/WrMong/Khamnigan) + Liao Chinese
          anchor scorer calibrated against size-matched Basque & Finnish controls + 1,000-perm nulls.
  - Outputs:
      * data/processed/lexicon_multilayer_v2.json
      * experiments/exp14_multimodal_decipherment_v2/metrics.json
      * experiments/exp14_multimodal_decipherment_v2/evidence_dossiers.json
      * experiments/exp14_multimodal_decipherment_v2/notes.md
      * experiments/exp14_multimodal_decipherment_v2/exp14_multimodal_v2_breakthrough.png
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
sys.path.insert(0, str(ROOT))

from src.khitan_corpus import decompose_phonology, normalize_kane_reading
from src.comparanda import load_middle_chinese_lexicon
from experiments.exp01_logo_phono_separation.run import (
    extract_grapheme_features,
    fit_l2_logreg,
    predict_logreg,
    roc_auc_score_np,
)
from experiments.exp03_external_anchors_chinese.run import (
    LIAO_CHINESE_ANCHORS,
    levenshtein_sim,
    phonetic_norm,
)
from experiments.exp04_anchored_solver_calibration.run import (
    H3_CLASSES,
    SHAPE_CLASSES,
    FastCognateIndex,
    build_matched_size_control,
    build_mongolic_lexicon,
    coda_place_class,
    onset_place_class,
)
from experiments.exp05_unread_candidates_and_bilingual_audit.run import (
    build_gloss_lookup,
    find_best_cognate_gloss,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"
SEED = 20261213
N_PERM = 1000
N_BOOT = 1000

GAP_RE = re.compile(r"[□⬚〇]")
STRUCT_FEAT_KEYS = [
    "p_standalone",
    "p_initial_all",
    "p_initial_multi",
    "p_medial_multi",
    "p_final_multi",
    "p_final_all",
    "mean_rel_pos",
    "mean_block_len",
    "H_L",
    "H_R",
    "H_diff",
    "ttr_blocks",
    "log_left_stems",
    "log_right_tails",
    "suffix_score",
]


def is_gap(tok: str) -> bool:
    return bool(GAP_RE.search(tok))


def cp_str(ch: str) -> str:
    return f"U+{ord(ch):05X}"


def canon_vowel(v: str | None) -> str | None:
    if v is None:
        return None
    if v == "ü":
        return "u"
    if v == "ö":
        return "o"
    return v


def strip_digits(s: str) -> str:
    return re.sub(r"[0-9°]+", "", s).strip()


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


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    m = len(pvals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvals[i])
    qvals = [1.0] * m
    prev = 1.0
    for rev_i, idx in enumerate(reversed(order)):
        rank = m - rev_i
        val = min(prev, pvals[idx] * m / rank)
        qvals[idx] = val
        prev = val
    return qvals


def render_block(blk: list[str] | str, kane_lex: dict[str, Any]) -> str:
    parts = []
    for g in blk:
        k = kane_lex.get(g, {})
        if k.get("norm_reading"):
            parts.append(k["norm_reading"])
        elif k.get("gloss"):
            parts.append("[" + k["gloss"].split(",")[0].split(";")[0].strip() + "]")
        else:
            parts.append(f"?{ord(g):X}")
    return ".".join(parts)


# ---------------------------------------------------------------------------
# Gap-Aware Corpus Helpers for corpus_v3_expanded.json
# ---------------------------------------------------------------------------
def get_doc_blocks_and_clean_pairs(
    corpus_v3: dict[str, Any], doc_ids: list[str]
) -> tuple[list[list[str]], list[tuple[str, str, str, int, int, str | None, str | None]]]:
    """Return:
      - blocks: list[list[str]] of all legible word blocks in doc_ids
      - block_records: list of (doc_short_id, block_str, doc_id, line_no, block_idx_in_line,
                                clean_prev_block_str, clean_next_block_str)
        where clean_prev/clean_next are strictly None across line boundaries or □/⬚/〇 gaps!
    """
    blocks: list[list[str]] = []
    records: list[tuple[str, str, str, int, int, str | None, str | None]] = []
    for doc_id in doc_ids:
        doc = corpus_v3["documents"][doc_id]
        short_id = doc.get("short_id", doc_id)
        for ln in doc["lines"]:
            toks = ln.get("tokens_with_gaps")
            if toks is None:
                toks = ["".join(b) for b in ln["blocks"]]
            b_idx = 0
            for ti, tok in enumerate(toks):
                if is_gap(tok):
                    continue
                b_idx += 1
                blocks.append(list(tok))
                prev_tok = toks[ti - 1] if ti > 0 and not is_gap(toks[ti - 1]) else None
                next_tok = toks[ti + 1] if ti + 1 < len(toks) and not is_gap(toks[ti + 1]) else None
                records.append((short_id, tok, doc_id, ln["line_no"], b_idx, prev_tok, next_tok))
    return blocks, records


# ---------------------------------------------------------------------------
# Structural Logogram/Phonogram Classifier (EXP01 exact recipe on any split)
# ---------------------------------------------------------------------------
def fit_structural_model(
    train_blocks: list[list[str]], kane_lex: dict[str, Any], min_freq: int = 3
) -> dict[str, Any]:
    feats = extract_grapheme_features(train_blocks)
    X_rows, y_rows = [], []
    for ch, f in feats.items():
        if f["freq"] < min_freq:
            continue
        cat = kane_lex.get(ch, {}).get("category")
        if cat == "logogram":
            y_rows.append(1)
            X_rows.append([f[k] for k in STRUCT_FEAT_KEYS])
        elif cat == "phonogram":
            y_rows.append(0)
            X_rows.append([f[k] for k in STRUCT_FEAT_KEYS])
    X = np.array(X_rows, dtype=float)
    y = np.array(y_rows, dtype=int)
    mu = X.mean(axis=0)
    sd = X.std(axis=0) + 1e-9
    Xs = (X - mu) / sd
    theta = fit_l2_logreg(Xs, y, reg=2.0, class_weight_bal=True)

    # Score all graphemes observed in train_blocks
    scores = {}
    for ch, f in feats.items():
        xv = (np.array([[f[k] for k in STRUCT_FEAT_KEYS]], dtype=float) - mu) / sd
        p = float(predict_logreg(xv, theta)[0])
        scores[ch] = {
            **f,
            "p_logogram": round(p, 4),
            "predicted_class": "LIKELY_LOGOGRAM" if p >= 0.50 else "LIKELY_PHONOGRAM",
        }
    return {"mu": mu, "sd": sd, "theta": theta, "train_scores": scores}


def score_structural_on_blocks(
    model: dict[str, Any], blocks: list[list[str]]
) -> dict[str, dict[str, Any]]:
    feats = extract_grapheme_features(blocks)
    out = {}
    for ch, f in feats.items():
        xv = (np.array([[f[k] for k in STRUCT_FEAT_KEYS]], dtype=float) - model["mu"]) / model["sd"]
        p = float(predict_logreg(xv, model["theta"])[0])
        out[ch] = {
            **f,
            "p_logogram": round(p, 4),
            "predicted_class": "LIKELY_LOGOGRAM" if p >= 0.50 else "LIKELY_PHONOGRAM",
        }
    return out


# ---------------------------------------------------------------------------
# 4-Class /ö,ü/ Polarity Model (EXP07 G2 exact recipe on any training split)
# ---------------------------------------------------------------------------
def fit_hfb_ou_split(
    train_blocks: list[list[str]], kane_lex: dict[str, Any], rng: random.Random
) -> dict[str, Any]:
    probe_front_e = {
        ch for ch, info in kane_lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono") and info.get("harmony_3way") == "front_e"
    }
    probe_back_a = {
        ch for ch, info in kane_lex.items()
        if info.get("category") in ("phonogram", "dual_logo_phono") and info.get("harmony_3way") == "back_a"
    }

    obs: dict[str, list[int]] = defaultdict(list)
    freq = Counter()
    for b in train_blocks:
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

    all_fb = [x for lst in obs.values() for x in lst]
    base_p_front = sum(all_fb) / max(1, len(all_fb))
    base_logit = math.log(base_p_front / max(1e-9, 1.0 - base_p_front))

    def score_list(lst: list[int], do_boot: bool = False) -> tuple[float, int, int, float | None, float | None]:
        n = len(lst)
        nf = sum(lst)
        nb = n - nf
        p_sm = (nf + 1.0 * base_p_front) / (n + 1.0)
        h_fb = math.log(p_sm / max(1e-9, 1.0 - p_sm)) - base_logit
        lo, hi = None, None
        if do_boot and n >= 3:
            boots = []
            for _ in range(N_BOOT):
                sf = sum(lst[rng.randrange(n)] for _ in range(n))
                ps = (sf + 1.0 * base_p_front) / (n + 1.0)
                boots.append(math.log(ps / max(1e-9, 1.0 - ps)) - base_logit)
            lo = round(float(np.percentile(boots, 2.5)), 4)
            hi = round(float(np.percentile(boots, 97.5)), 4)
        return round(h_fb, 4), nf, nb, lo, hi

    front_ou: set[str] = set()
    back_ou: set[str] = set()
    profiles: dict[str, dict[str, Any]] = {}
    for ch, info in kane_lex.items():
        if info.get("category") not in ("phonogram", "dual_logo_phono"):
            continue
        lst = obs.get(ch, [])
        if len(lst) < 3:
            continue
        h_tr, nf, nb, lo, hi = score_list(lst, do_boot=(info.get("harmony_3way") == "back_ou" and len(lst) >= 5))
        profiles[ch] = {
            "char": ch,
            "cp": cp_str(ch),
            "reading": info.get("norm_reading"),
            "kane_h3": info.get("harmony_3way"),
            "train_freq": freq[ch],
            "train_n_front_e": nf,
            "train_n_back_a": nb,
            "train_n_fb": nf + nb,
            "H_fb_train": h_tr,
            "H_fb_ci95": [lo, hi],
        }
        if info.get("harmony_3way") == "back_ou" and (nf + nb) >= 5:
            if h_tr > 0.35:
                front_ou.add(ch)
            elif h_tr < -0.35:
                back_ou.add(ch)

    return {
        "base_p_front": base_p_front,
        "base_logit": base_logit,
        "probe_front_e": probe_front_e,
        "probe_back_a": probe_back_a,
        "front_ou_chars": front_ou,
        "back_ou_chars": back_ou,
        "profiles": profiles,
        "score_list": score_list,
    }


# ---------------------------------------------------------------------------
# Multimodal Hybrid Solver v2 (Training, LOO Calibration, & Unread Scoring)
# ---------------------------------------------------------------------------
class MultimodalSolverV2:
    """Integrates:
      1. Re-fitted 4-class vowel harmony (back_a, back_ou, front_e, front_öü) + H_fb
      2. Directional (C)V -> VC Vowel-Overlapping Law + positional syllable shape
      3. Within-block adjacency cosine + minimal-pair alternations + gap-aware cross-block cosine
      4. Para-Mongolic (Middle Mongolian + Dagur/WrMong/Khamnigan) SeqGain + Liao Chinese anchors
    """

    def __init__(
        self,
        split_name: str,
        blocks: list[list[str]],
        block_records: list[tuple[str, str, str, int, int, str | None, str | None]],
        kane_lex: dict[str, Any],
        hfb_model: dict[str, Any],
        idx_mong: FastCognateIndex,
        idx_basq: FastCognateIndex,
        idx_finn: FastCognateIndex,
        liao_anchors: list[dict[str, Any]],
    ) -> None:
        self.split_name = split_name
        self.blocks = blocks
        self.block_records = block_records
        self.kane_lex = kane_lex
        self.hfb_model = hfb_model
        self.idx_mong = idx_mong
        self.idx_basq = idx_basq
        self.idx_finn = idx_finn
        self.liao_anchors = liao_anchors

        self.freq = Counter(g for b in blocks for g in b)
        self.block_counts = Counter("".join(b) for b in blocks)
        self.known_phono = [
            g for g in self.freq
            if kane_lex.get(g, {}).get("category") == "phonogram" and kane_lex.get(g, {}).get("norm_reading")
        ]
        self.real_rmap = {g: kane_lex[g]["norm_reading"] for g in self.known_phono}
        self.all_phono_rmap = {
            g: kane_lex[g]["norm_reading"]
            for g in self.freq
            if kane_lex.get(g, {}).get("category") in ("phonogram", "dual_logo_phono")
            and kane_lex.get(g, {}).get("norm_reading")
        }
        self.cand_readings = sorted(set(self.real_rmap.values()))
        self.cand_meta = {r: decompose_phonology(r) for r in self.cand_readings}

        # Map each candidate reading -> whether its Kane graphemes lean front_öü or back_ou
        ou_reading_h4: dict[str, str] = {}
        for r in self.cand_readings:
            if self.cand_meta[r]["harmony_3way"] == "back_ou":
                gs = [g for g, rv in self.all_phono_rmap.items() if rv == r]
                n_fr = sum(1 for g in gs if g in hfb_model["front_ou_chars"])
                n_bk = sum(1 for g in gs if g in hfb_model["back_ou_chars"])
                if n_fr > n_bk:
                    ou_reading_h4[r] = "front_öü"
                elif n_bk > n_fr:
                    ou_reading_h4[r] = "back_ou"
                else:
                    ou_reading_h4[r] = "back_ou"
        self.reading_h4 = {}
        for r in self.cand_readings:
            h3 = self.cand_meta[r]["harmony_3way"]
            self.reading_h4[r] = ou_reading_h4.get(r, h3)

        # Grapheme -> 4-way harmony label (strictly from explore_v2 hfb_model!)
        self.g_h4: dict[str, str] = {}
        for g in self.all_phono_rmap:
            if g in hfb_model["front_ou_chars"]:
                self.g_h4[g] = "front_öü"
            elif g in hfb_model["back_ou_chars"]:
                self.g_h4[g] = "back_ou"
            else:
                h3 = kane_lex[g].get("harmony_3way")
                if h3 in ("back_a", "back_ou", "front_e"):
                    self.g_h4[g] = h3

        # 1. Precompute distributional & directional matrices
        self.all_chars = sorted(self.freq.keys())
        self.c_idx = {g: i for i, g in enumerate(self.all_chars)}
        M = len(self.all_chars)

        self.adj_left: dict[str, Counter] = defaultdict(Counter)
        self.adj_right: dict[str, Counter] = defaultdict(Counter)
        self.bag_cooc: dict[str, Counter] = defaultdict(Counter)
        self.left_vfinal: dict[str, Counter] = defaultdict(Counter)
        self.right_vinit: dict[str, Counter] = defaultdict(Counter)
        self.pos_counts: dict[str, Counter] = defaultdict(Counter)

        def is_vf(g: str) -> bool:
            inf = kane_lex.get(g, {})
            return (
                inf.get("category") in ("phonogram", "dual_logo_phono")
                and inf.get("syllable_type") in ("V", "CV")
                and inf.get("primary_vowel") is not None
            )

        def is_vi(g: str) -> bool:
            inf = kane_lex.get(g, {})
            return (
                inf.get("category") in ("phonogram", "dual_logo_phono")
                and inf.get("syllable_type") in ("V", "VC")
                and inf.get("primary_vowel") is not None
            )

        for blk in blocks:
            L = len(blk)
            for i, g in enumerate(blk):
                self.adj_left[g]["<BOS>" if i == 0 else blk[i - 1]] += 1
                self.adj_right[g]["<EOS>" if i == L - 1 else blk[i + 1]] += 1
                if L == 1:
                    self.pos_counts[g]["stand"] += 1
                elif i == 0:
                    self.pos_counts[g]["init"] += 1
                elif i == L - 1:
                    self.pos_counts[g]["fin"] += 1
                else:
                    self.pos_counts[g]["med"] += 1
                for j, nb in enumerate(blk):
                    if i != j:
                        self.bag_cooc[g][nb] += 1
                if i > 0 and is_vf(blk[i - 1]):
                    self.left_vfinal[g][blk[i - 1]] += 1
                if i + 1 < L and is_vi(blk[i + 1]):
                    self.right_vinit[g][blk[i + 1]] += 1

        # Within-block adjacency cosine
        ctx_vocab: dict[tuple[str, str], int] = {}
        for g in self.all_chars:
            for nb in self.adj_left[g]:
                ctx_vocab.setdefault(("L", nb), len(ctx_vocab))
            for nb in self.adj_right[g]:
                ctx_vocab.setdefault(("R", nb), len(ctx_vocab))
        X_ctx = np.zeros((M, len(ctx_vocab)), dtype=float)
        for g in self.all_chars:
            i = self.c_idx[g]
            for nb, c in self.adj_left[g].items():
                X_ctx[i, ctx_vocab[("L", nb)]] = math.log1p(c)
            for nb, c in self.adj_right[g].items():
                X_ctx[i, ctx_vocab[("R", nb)]] = math.log1p(c)
        X_ctx /= np.linalg.norm(X_ctx, axis=1, keepdims=True) + 1e-9
        self.COS_block = X_ctx @ X_ctx.T

        # Gap-aware cross-block context cosine (strictly using clean_prev / clean_next!)
        xb_left: dict[str, Counter] = defaultdict(Counter)
        xb_right: dict[str, Counter] = defaultdict(Counter)
        for _, bstr, _, _, _, c_prev, c_next in block_records:
            for g in set(bstr):
                if c_prev is not None:
                    xb_left[g][c_prev] += 1
                if c_next is not None:
                    xb_right[g][c_next] += 1
        self.xb_left = xb_left
        self.xb_right = xb_right

        xb_vocab: dict[tuple[str, str], int] = {}
        for g in self.all_chars:
            for nb, c in xb_left[g].items():
                if c >= 1:
                    xb_vocab.setdefault(("XL", nb), len(xb_vocab))
            for nb, c in xb_right[g].items():
                if c >= 1:
                    xb_vocab.setdefault(("XR", nb), len(xb_vocab))
        X_xb = np.zeros((M, max(1, len(xb_vocab))), dtype=float)
        for g in self.all_chars:
            i = self.c_idx[g]
            for nb, c in xb_left[g].items():
                X_xb[i, xb_vocab[("XL", nb)]] = math.log1p(c)
            for nb, c in xb_right[g].items():
                X_xb[i, xb_vocab[("XR", nb)]] = math.log1p(c)
        X_xb /= np.linalg.norm(X_xb, axis=1, keepdims=True) + 1e-9
        self.COS_xblock = X_xb @ X_xb.T

        # Minimal-pair alternations (substitutions in identical word-block frames)
        frame_map: dict[tuple[str, str], Counter] = defaultdict(Counter)
        for bstr, cnt in self.block_counts.items():
            if len(bstr) < 2:
                continue
            for pos in range(len(bstr)):
                frame_map[(bstr[:pos], bstr[pos + 1 :])][bstr[pos]] += cnt
        self.alt_nbrs: dict[str, Counter] = defaultdict(Counter)
        self.alt_strong: dict[str, Counter] = defaultdict(Counter)
        for (pr, sf), gc in frame_map.items():
            if len(gc) < 2 or len(gc) > 12:
                continue
            is_strong = (len(pr) + len(sf)) >= 2
            gs = list(gc.keys())
            for i in range(len(gs)):
                for j in range(i + 1, len(gs)):
                    g1, g2 = gs[i], gs[j]
                    self.alt_nbrs[g1][g2] += 1
                    self.alt_nbrs[g2][g1] += 1
                    if is_strong:
                        self.alt_strong[g1][g2] += 1
                        self.alt_strong[g2][g1] += 1

        # 2. Empirical positional shape likelihoods (trained on known phonograms)
        self.shape_feat_stats: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        shape_vecs: dict[str, list[np.ndarray]] = defaultdict(list)
        for g in self.known_phono:
            st = kane_lex[g].get("syllable_type")
            if st in SHAPE_CLASSES and self.freq[g] >= 3:
                shape_vecs[st].append(self._shape_vec(g))
        for st in SHAPE_CLASSES:
            arr = np.array(shape_vecs[st], dtype=float) if shape_vecs[st] else np.zeros((1, 6))
            self.shape_feat_stats[st] = (arr.mean(axis=0), arr.std(axis=0) + 0.15)
        self.shape_priors = Counter(kane_lex[g]["syllable_type"] for g in self.known_phono if kane_lex[g].get("syllable_type") in SHAPE_CLASSES)

        # 3. 4-class harmony co-occurrence transition table P(neighbor_h4 | target_h4)
        self.h4_classes = ["back_a", "back_ou", "front_e", "front_öü"]
        trans_h4 = {c1: Counter() for c1 in self.h4_classes}
        for blk in blocks:
            for i, g1 in enumerate(blk):
                c1 = self.g_h4.get(g1)
                if c1 not in trans_h4:
                    continue
                for j, g2 in enumerate(blk):
                    if i == j:
                        continue
                    c2 = self.g_h4.get(g2)
                    if c2 in trans_h4:
                        trans_h4[c1][c2] += 1
        self.log_trans_h4: dict[str, dict[str, float]] = {}
        for c1 in self.h4_classes:
            tot = sum(trans_h4[c1].values()) + 4.0
            self.log_trans_h4[c1] = {c2: math.log((trans_h4[c1][c2] + 1.0) / tot) for c2 in self.h4_classes}
        self.h4_priors = Counter(self.g_h4.values())

        # 4. Precompute 400-frame cognate reading baselines (strictly from this split!)
        self.sample_frames: list[tuple[str, str]] = []
        for bstr, _ in self.block_counts.most_common(400):
            if len(bstr) >= 2 and all(ch in self.all_phono_rmap for ch in bstr):
                pos = len(bstr) // 2
                self.sample_frames.append(
                    ("".join(self.all_phono_rmap[c] for c in bstr[:pos]),
                     "".join(self.all_phono_rmap[c] for c in bstr[pos + 1 :]))
                )
        self.bl_mong = {r: float(np.mean([idx_mong.word_score(p + r + s) for p, s in self.sample_frames])) for r in self.cand_readings}
        self.bl_basq = {r: float(np.mean([idx_basq.word_score(p + r + s) for p, s in self.sample_frames])) for r in self.cand_readings}
        self.bl_finn = {r: float(np.mean([idx_finn.word_score(p + r + s) for p, s in self.sample_frames])) for r in self.cand_readings}

        # Global primary vowel prior for directional Bayes smoothing
        self.v_prior = Counter(canon_vowel(kane_lex[g]["primary_vowel"]) for g in self.known_phono if kane_lex[g].get("primary_vowel"))
        self.v_prior_tot = max(1, sum(self.v_prior.values()))
        # Precompute phonetic_norm(r) for fast Liao Chinese anchor lookup + per-target score cache
        self.cand_phnorm = {r: phonetic_norm(r) for r in self.cand_readings}
        self._base_cache: dict[str, dict[str, Any]] = {}

    def _shape_vec(self, g: str) -> np.ndarray:
        n = max(1, self.freq[g])
        pc = self.pos_counts[g]
        n_lvf = sum(self.left_vfinal[g].values()) / n
        n_rvi = sum(self.right_vinit[g].values()) / n
        return np.array([
            pc["stand"] / n,
            pc["init"] / n,
            pc["med"] / n,
            pc["fin"] / n,
            n_lvf,
            n_rvi,
        ], dtype=float)

    def predict_4class_harmony(self, target: str) -> tuple[dict[str, float], str, float, int]:
        """Compute 4-class vowel harmony posterior strictly excluding `target` itself."""
        nb_counts = Counter()
        for nb, c in self.bag_cooc[target].items():
            if nb != target and nb in self.g_h4:
                nb_counts[self.g_h4[nb]] += c
        n_tok = sum(nb_counts.values())
        tot_p = sum(self.h4_priors.values()) + 4.0
        log_scores = {}
        for c1 in self.h4_classes:
            ls = math.log((self.h4_priors[c1] + 1.0) / tot_p)
            for c2, cnt in nb_counts.items():
                ls += cnt * self.log_trans_h4[c1][c2]
            log_scores[c1] = ls
        mx = max(log_scores.values())
        exps = {k: math.exp(v - mx) for k, v in log_scores.items()}
        z = sum(exps.values())
        post = {k: round(exps[k] / z, 4) for k in self.h4_classes}
        best_c = max(post, key=lambda k: post[k])
        return post, best_c, post[best_c], n_tok

    def predict_directional_vowel(self, target: str, w_dir: float = 4.0) -> tuple[dict[str, float], str, float, int]:
        """EXP07 G1 directional (C)V -> VC + bag-of-graphemes primary vowel posterior (strict LOO)."""
        dir_v = Counter()
        n_dir = 0
        for p, c in self.left_vfinal[target].items():
            if p != target:
                pv = canon_vowel(self.kane_lex[p]["primary_vowel"])
                if pv:
                    dir_v[pv] += c
                    n_dir += c
        for s, c in self.right_vinit[target].items():
            if s != target:
                sv = canon_vowel(self.kane_lex[s]["primary_vowel"])
                if sv:
                    dir_v[sv] += c
                    n_dir += c
        bag_v = Counter()
        for nb, c in self.bag_cooc[target].items():
            if nb != target and nb in self.all_phono_rmap:
                nv = canon_vowel(self.kane_lex[nb].get("primary_vowel"))
                if nv:
                    bag_v[nv] += c

        votes = {}
        for v in ("a", "e", "o", "u", "i"):
            prior = 0.25 * (self.v_prior[v] / self.v_prior_tot)
            votes[v] = prior + w_dir * dir_v[v] + bag_v[v]
        tot = sum(votes.values())
        post = {v: round(votes[v] / tot, 4) for v in ("a", "e", "o", "u", "i")}
        best_v = max(post, key=lambda k: post[k])
        return post, best_v, post[best_v], n_dir

    def predict_shape_posterior(self, target: str) -> tuple[dict[str, float], str, float]:
        vec = self._shape_vec(target)
        tot_p = sum(self.shape_priors.values()) + len(SHAPE_CLASSES)
        log_sc = {}
        for st in SHAPE_CLASSES:
            mu, sd = self.shape_feat_stats[st]
            ll = -0.5 * float(np.sum(((vec - mu) / sd) ** 2 + 2.0 * np.log(sd)))
            log_sc[st] = ll + math.log((self.shape_priors[st] + 1.0) / tot_p)
        mx = max(log_sc.values())
        exps = {k: math.exp(v - mx) for k, v in log_sc.items()}
        z = sum(exps.values())
        post = {k: round(exps[k] / z, 4) for k in SHAPE_CLASSES}
        best_s = max(post, key=lambda k: post[k])
        p_vinit = round(post["V"] + post["VC"], 4)
        return post, best_s, p_vinit

    def get_anchored_frames(self, target: str) -> list[dict[str, Any]]:
        frames = []
        for bstr, cnt in self.block_counts.items():
            if target in bstr and len(bstr) >= 2 and bstr.count(target) == 1:
                pos = bstr.index(target)
                if all(c in self.all_phono_rmap and c != target for idx, c in enumerate(bstr) if idx != pos):
                    pref = "".join(self.all_phono_rmap[c] for c in bstr[:pos])
                    suff = "".join(self.all_phono_rmap[c] for c in bstr[pos + 1 :])
                    frames.append({"block": bstr, "freq": cnt, "pref": pref, "suff": suff})
        frames.sort(key=lambda x: (-x["freq"], x["block"]))
        return frames

    def score_target(
        self,
        target: str,
        cognate_mode: str = "mongolic",
        use_v2_channels: bool = True,
    ) -> dict[str, Any]:
        """Rank all candidate readings for `target` strictly leaving out `target`'s own label."""
        if target not in self._base_cache:
            post_h4, pred_h4, conf_h4, n_h4 = self.predict_4class_harmony(target)
            post_dv, pred_dv, conf_dv, n_dir = self.predict_directional_vowel(target)
            post_sh, pred_sh, p_vinit = self.predict_shape_posterior(target)
            frames = self.get_anchored_frames(target)

            lv_cnt = Counter(canon_vowel(self.kane_lex[p]["primary_vowel"]) for p, c in self.left_vfinal[target].items() if p != target for _ in range(c))
            rv_cnt = Counter(canon_vowel(self.kane_lex[s]["primary_vowel"]) for s, c in self.right_vinit[target].items() if s != target for _ in range(c))
            n_lv = sum(lv_cnt.values())
            n_rv = sum(rv_cnt.values())

            alt_ex, alt_v, alt_on, alt_co = defaultdict(float), defaultdict(float), defaultdict(float), defaultdict(float)
            for nb, nf in self.alt_nbrs[target].items():
                if nb != target and nb in self.real_rmap:
                    rk = self.real_rmap[nb]
                    pm = self.cand_meta[rk]
                    wa = math.log1p(nf) + 0.6 * math.log1p(self.alt_strong[target][nb])
                    alt_ex[rk] += wa
                    if pm["primary_vowel"]: alt_v[canon_vowel(pm["primary_vowel"])] += wa
                    if pm["onset"]: alt_on[onset_place_class(pm["onset"])] += wa
                    if pm["coda"]: alt_co[coda_place_class(pm["coda"])] += wa

            ti = self.c_idx[target]
            ctx_ex, ctx_v, ctx_on, ctx_co = defaultdict(float), defaultdict(float), defaultdict(float), defaultdict(float)
            nbrs_blk = sorted(
                [(float(self.COS_block[ti, self.c_idx[k]]), k, self.real_rmap[k]) for k in self.known_phono if k != target],
                reverse=True,
            )[:12]
            for sm, _, rk in nbrs_blk:
                if sm <= 0.05:
                    continue
                pm = self.cand_meta[rk]
                wc = sm ** 2
                ctx_ex[rk] += wc
                if pm["primary_vowel"]: ctx_v[canon_vowel(pm["primary_vowel"])] += wc
                if pm["onset"]: ctx_on[onset_place_class(pm["onset"])] += wc
                if pm["coda"]: ctx_co[coda_place_class(pm["coda"])] += wc

            xb_ex, xb_v, xb_co = defaultdict(float), defaultdict(float), defaultdict(float)
            nbrs_xb = sorted(
                [(float(self.COS_xblock[ti, self.c_idx[k]]), k, self.real_rmap[k]) for k in self.known_phono if k != target],
                reverse=True,
            )[:10]
            for sm, _, rk in nbrs_xb:
                if sm <= 0.05:
                    continue
                pm = self.cand_meta[rk]
                wx = sm ** 2
                xb_ex[rk] += wx
                if pm["primary_vowel"]: xb_v[canon_vowel(pm["primary_vowel"])] += wx
                if pm["coda"]: xb_co[coda_place_class(pm["coda"])] += wx

            sg_m, sg_b, sg_f, n_mhits = {}, {}, {}, {}
            eval_frames = frames[:40]
            tot_fw = sum(math.log1p(f["freq"]) for f in eval_frames) or 1.0
            for r in self.cand_readings:
                if eval_frames:
                    acc_m = acc_b = acc_f = 0.0
                    hits_m = 0
                    for f in eval_frames:
                        fw = math.log1p(f["freq"])
                        w = f["pref"] + r + f["suff"]
                        wm = self.idx_mong.word_score(w)
                        acc_m += fw * wm
                        acc_b += fw * self.idx_basq.word_score(w)
                        acc_f += fw * self.idx_finn.word_score(w)
                        if wm >= 0.70:
                            hits_m += 1
                    sg_m[r] = acc_m / tot_fw - self.bl_mong[r]
                    sg_b[r] = acc_b / tot_fw - self.bl_basq[r]
                    sg_f[r] = acc_f / tot_fw - self.bl_finn[r]
                    n_mhits[r] = hits_m
                else:
                    sg_m[r] = sg_b[r] = sg_f[r] = 0.0
                    n_mhits[r] = 0

            zh_bonus = defaultdict(float)
            if eval_frames:
                for f in eval_frames[:12]:
                    p_n = phonetic_norm(f["pref"])
                    s_n = phonetic_norm(f["suff"])
                    if len(p_n) + len(s_n) < 2:
                        continue
                    fw = math.log1p(f["freq"])
                    for anc in self.liao_anchors:
                        for tgt in anc["targets_norm"]:
                            if tgt.startswith(p_n) and tgt.endswith(s_n):
                                rem = tgt[len(p_n) : len(tgt) - len(s_n) if s_n else len(tgt)]
                                if 1 <= len(rem) <= 3:
                                    for r in self.cand_readings:
                                        if self.cand_phnorm[r] == rem or (len(rem) >= 2 and levenshtein_sim(self.cand_phnorm[r], rem) >= 0.85):
                                            zh_bonus[r] += fw

            def znorm(d: dict[str, float]) -> dict[str, float]:
                vs = np.array([d[r] for r in self.cand_readings], dtype=float)
                sd = vs.std()
                return {r: 0.0 for r in self.cand_readings} if sd < 1e-9 else {r: float((d[r] - vs.mean()) / sd) for r in self.cand_readings}

            raw_h = {r: math.log(post_h4.get(self.reading_h4[r], 0.25) + 0.05) for r in self.cand_readings}
            raw_sh = {r: math.log(post_sh.get(self.cand_meta[r]["syllable_type"], 0.05) + 0.02) for r in self.cand_readings}
            raw_dir = {}
            for r in self.cand_readings:
                pm = self.cand_meta[r]
                pv = canon_vowel(pm["primary_vowel"])
                st = pm["syllable_type"]
                sc = math.log(post_dv.get(pv, 0.15) + 0.05) if pv else math.log(0.20)
                if st in ("V", "VC") and pv and n_lv > 0:
                    sc += 1.2 * (lv_cnt[pv] / n_lv)
                if st in ("V", "CV") and pv and n_rv > 0:
                    sc += 1.2 * (rv_cnt[pv] / n_rv)
                raw_dir[r] = sc

            raw_alt = {
                r: 1.6 * alt_ex[r]
                + 0.8 * alt_v[canon_vowel(self.cand_meta[r]["primary_vowel"]) or ""]
                + 0.6 * alt_on[onset_place_class(self.cand_meta[r]["onset"])]
                + 0.7 * alt_co[coda_place_class(self.cand_meta[r]["coda"])]
                for r in self.cand_readings
            }
            raw_ctx = {
                r: 1.3 * ctx_ex[r]
                + 0.7 * ctx_v[canon_vowel(self.cand_meta[r]["primary_vowel"]) or ""]
                + 0.5 * ctx_on[onset_place_class(self.cand_meta[r]["onset"])]
                + 0.8 * ctx_co[coda_place_class(self.cand_meta[r]["coda"])]
                for r in self.cand_readings
            }
            raw_xb = {
                r: 1.2 * xb_ex[r]
                + 0.6 * xb_v[canon_vowel(self.cand_meta[r]["primary_vowel"]) or ""]
                + 0.6 * xb_co[coda_place_class(self.cand_meta[r]["coda"])]
                for r in self.cand_readings
            }

            self._base_cache[target] = {
                "post_h4": post_h4, "pred_h4": pred_h4, "conf_h4": conf_h4, "n_h4": n_h4,
                "post_dv": post_dv, "pred_dv": pred_dv, "conf_dv": conf_dv, "n_dir": n_dir,
                "post_sh": post_sh, "pred_sh": pred_sh, "p_vinit": p_vinit,
                "frames": frames, "sg_m": sg_m, "sg_b": sg_b, "sg_f": sg_f, "n_mhits": n_mhits,
                "top_blk_nbrs": [(round(s, 3), cp_str(k), rk) for s, k, rk in nbrs_blk[:4]],
                "top_xb_nbrs": [(round(s, 3), cp_str(k), rk) for s, k, rk in nbrs_xb[:4]],
                "zh_z": znorm(raw_h), "zsh_z": znorm(raw_sh), "zdir_z": znorm(raw_dir),
                "zalt_z": znorm(raw_alt), "zctx_z": znorm(raw_ctx), "zxb_z": znorm(raw_xb),
                "zliao_z": znorm({r: zh_bonus[r] for r in self.cand_readings}),
                "zm_z": znorm(sg_m), "zb_z": znorm(sg_b), "zf_z": znorm(sg_f),
            }

        bc = self._base_cache[target]
        if cognate_mode == "mongolic":
            zcog_z = bc["zm_z"]
        elif cognate_mode == "basque":
            zcog_z = bc["zb_z"]
        elif cognate_mode == "finnish":
            zcog_z = bc["zf_z"]
        else:
            zcog_z = {r: 0.0 for r in self.cand_readings}

        if use_v2_channels:
            tot_sc = {
                r: (
                    0.90 * bc["zh_z"][r]
                    + 1.05 * bc["zdir_z"][r]
                    + 0.90 * bc["zsh_z"][r]
                    + 1.00 * bc["zalt_z"][r]
                    + 0.90 * bc["zctx_z"][r]
                    + 0.45 * bc["zxb_z"][r]
                    + 0.80 * zcog_z[r]
                    + 0.20 * bc["zliao_z"][r]
                )
                for r in self.cand_readings
            }
        else:
            tot_sc = {
                r: (
                    1.1 * bc["zh_z"][r]
                    + 0.9 * bc["zsh_z"][r]
                    + 0.9 * bc["zalt_z"][r]
                    + 0.8 * bc["zctx_z"][r]
                    + 0.8 * zcog_z[r]
                )
                for r in self.cand_readings
            }

        ranked = sorted(self.cand_readings, key=lambda r: -tot_sc[r])
        return {
            "ranked": ranked,
            "tot_sc": tot_sc,
            "post_h4": bc["post_h4"],
            "pred_h4": bc["pred_h4"],
            "conf_h4": bc["conf_h4"],
            "n_h4": bc["n_h4"],
            "post_dv": bc["post_dv"],
            "pred_dv": bc["pred_dv"],
            "conf_dv": bc["conf_dv"],
            "n_dir": bc["n_dir"],
            "post_sh": bc["post_sh"],
            "pred_sh": bc["pred_sh"],
            "p_vinit": bc["p_vinit"],
            "frames": bc["frames"],
            "sg_m": bc["sg_m"],
            "sg_b": bc["sg_b"],
            "sg_f": bc["sg_f"],
            "n_mhits": bc["n_mhits"],
            "top_blk_nbrs": bc["top_blk_nbrs"],
            "top_xb_nbrs": bc["top_xb_nbrs"],
        }

    def run_loo_evaluation(self, min_freq: int, cognate_mode: str = "mongolic", use_v2: bool = True) -> dict[str, Any]:
        targets = [g for g in self.known_phono if self.freq[g] >= min_freq]
        n = len(targets)
        hits_top1 = hits_top3 = hits_top5 = 0
        mrr_sum = 0.0
        h4_hits = h4_tot = 0
        h3_hits = h3_tot = 0
        pv_hits = pv_tot = 0
        sh_hits = 0
        co_hits = co_tot = 0
        true_sg_m, true_sg_b, true_sg_f = [], [], []

        for g in targets:
            true_r = self.real_rmap[g]
            true_m = self.cand_meta[true_r]
            res = self.score_target(g, cognate_mode=cognate_mode, use_v2_channels=use_v2)
            ranked = res["ranked"]
            top1 = ranked[0]
            top1_m = self.cand_meta[top1]

            rank = ranked.index(true_r) + 1 if true_r in ranked else 999
            if rank == 1:
                hits_top1 += 1
            if rank <= 3:
                hits_top3 += 1
            if rank <= 5:
                hits_top5 += 1
            if rank <= 10:
                mrr_sum += 1.0 / rank

            # Harmony (4-way and 3-way)
            if g in self.g_h4:
                h4_tot += 1
                if res["pred_h4"] == self.g_h4[g]:
                    h4_hits += 1
            if true_m["harmony_3way"] in H3_CLASSES:
                h3_tot += 1
                t1_h3 = top1_m["harmony_3way"]
                if t1_h3 == true_m["harmony_3way"]:
                    h3_hits += 1
            if true_m["primary_vowel"]:
                pv_tot += 1
                if canon_vowel(top1_m["primary_vowel"]) == canon_vowel(true_m["primary_vowel"]):
                    pv_hits += 1
            if top1_m["syllable_type"] == true_m["syllable_type"]:
                sh_hits += 1
            if true_m["coda"]:
                co_tot += 1
                if coda_place_class(top1_m["coda"]) == coda_place_class(true_m["coda"]):
                    co_hits += 1
            if len(res["frames"]) >= 3:
                true_sg_m.append(res["sg_m"][true_r])
                true_sg_b.append(res["sg_b"][true_r])
                true_sg_f.append(res["sg_f"][true_r])

        p_vs_b = float(stats.wilcoxon(true_sg_m, true_sg_b, alternative="greater").pvalue) if len(true_sg_m) >= 10 else 1.0
        p_vs_f = float(stats.wilcoxon(true_sg_m, true_sg_f, alternative="greater").pvalue) if len(true_sg_m) >= 10 else 1.0
        return {
            "n_eval": n,
            "exact_top1": round(hits_top1 / max(1, n), 4),
            "exact_top3": round(hits_top3 / max(1, n), 4),
            "exact_top5": round(hits_top5 / max(1, n), 4),
            "mrr_top10": round(mrr_sum / max(1, n), 4),
            "harmony_4way_posterior_acc": round(h4_hits / max(1, h4_tot), 4),
            "harmony_3way_top1": round(h3_hits / max(1, h3_tot), 4),
            "primary_vowel_top1": round(pv_hits / max(1, pv_tot), 4),
            "syllable_shape_top1": round(sh_hits / max(1, n), 4),
            "coda_class_top1": round(co_hits / max(1, co_tot), 4),
            "n_with_ge3_frames": len(true_sg_m),
            "true_mong_mean_seqgain": round(float(np.mean(true_sg_m)), 4) if true_sg_m else 0.0,
            "true_basq_mean_seqgain": round(float(np.mean(true_sg_b)), 4) if true_sg_b else 0.0,
            "true_finn_mean_seqgain": round(float(np.mean(true_sg_f)), 4) if true_sg_f else 0.0,
            "p_mong_gt_basq": round(p_vs_b, 5),
            "p_mong_gt_finn": round(p_vs_f, 5),
        }


# ---------------------------------------------------------------------------
# Module M2: Fresh Zero-Leakage Blind Validation on Yelü Han Gaoshi (1078 CE)
# ---------------------------------------------------------------------------
def run_blind_gao_validation(
    gao_blocks: list[list[str]],
    kane_lex: dict[str, Any],
    struct_model_full: dict[str, Any],
    struct_model_vec: dict[str, Any],
    hfb_full: dict[str, Any],
    hfb_vec: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    # ---- B1: Structural Logogram/Phonogram Classifier on Gao ----
    b1_out = {}
    for label, smodel in [("trained_on_explore_v2_full", struct_model_full), ("trained_on_explore_v2_vector", struct_model_vec)]:
        g_scores = score_structural_on_blocks(smodel, gao_blocks)
        res_by_f = {}
        for min_f in (2, 3):
            ys, ps = [], []
            for ch, sc in g_scores.items():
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
            # F1 at t=0.50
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
            res_by_f[f"gao_freq_ge_{min_f}"] = {
                "n_signs": len(ys),
                "n_logograms": int(y_arr.sum()),
                "n_phonograms": int((y_arr == 0).sum()),
                "blind_roc_auc": round(obs_auc, 4),
                "blind_f1_t05": round(f1, 4),
                "perm_p": round(p_perm, 4),
            }
        b1_out[label] = res_by_f

    # ---- B2: /ö,ü/ vs /o,u/ Polarity H_fb Replication & MI Jump on Gao ----
    b2_out = {}
    for label, hfb_m in [("trained_on_explore_v2_full", hfb_full), ("trained_on_explore_v2_vector", hfb_vec)]:
        probe_fe = hfb_m["probe_front_e"]
        probe_ba = hfb_m["probe_back_a"]
        gao_obs: dict[str, list[int]] = defaultdict(list)
        for b in gao_blocks:
            if len(b) < 2:
                continue
            for i, g in enumerate(b):
                for j, nb in enumerate(b):
                    if i == j:
                        continue
                    if nb in probe_fe:
                        gao_obs[g].append(1)
                    elif nb in probe_ba:
                        gao_obs[g].append(0)

        # Pair trained back_ou profiles with Gao H_fb (gao_n_fb >= 2 and >= 3)
        paired_ou = []
        paired_all = []
        for ch, prof in hfb_m["profiles"].items():
            gl = gao_obs.get(ch, [])
            if len(gl) < 2:
                continue
            h_g, nf_g, nb_g, _, _ = hfb_m["score_list"](gl, do_boot=False)
            row = {
                "char": ch,
                "cp": cp_str(ch),
                "reading": prof["reading"],
                "kane_h3": prof["kane_h3"],
                "H_fb_train": prof["H_fb_train"],
                "train_n_fb": prof["train_n_fb"],
                "H_fb_gao": h_g,
                "gao_n_fb": nf_g + nb_g,
            }
            if prof["train_n_fb"] >= 5:
                paired_all.append(row)
                if prof["kane_h3"] == "back_ou":
                    paired_ou.append(row)

        def corr_block(rows: list[dict[str, Any]], min_g_fb: int) -> dict[str, Any]:
            sub = [r for r in rows if r["gao_n_fb"] >= min_g_fb]
            if len(sub) < 5:
                return {"n": len(sub)}
            xt = np.array([r["H_fb_train"] for r in sub])
            xg = np.array([r["H_fb_gao"] for r in sub])
            sp = stats.spearmanr(xt, xg)
            pe = stats.pearsonr(xt, xg)
            obs_rho = float(sp.statistic)
            perm_r = []
            for _ in range(N_PERM):
                yg = list(xg)
                rng.shuffle(yg)
                perm_r.append(float(stats.spearmanr(xt, yg).statistic))
            p_perm = (1 + sum(1 for v in perm_r if v >= obs_rho)) / (N_PERM + 1)
            strong = [r for r in sub if abs(r["H_fb_train"]) >= 0.40]
            hits = sum(1 for r in strong if (r["H_fb_train"] > 0) == (r["H_fb_gao"] > 0))
            return {
                "n": len(sub),
                "spearman_rho": round(obs_rho, 4),
                "spearman_p_param": round(float(sp.pvalue), 5),
                "spearman_p_perm": round(p_perm, 4),
                "pearson_r": round(float(pe.statistic), 4),
                "n_strong": len(strong),
                "strong_sign_hits": hits,
                "strong_sign_rate": round(hits / max(1, len(strong)), 4),
            }

        # 2-way & 4-way harmony MI jump on Gao!
        def gao_harmony_mi(use_split: bool) -> dict[str, Any]:
            h2_p, h4_p = [], []
            for b in gao_blocks:
                for i in range(len(b)):
                    for j in range(i + 1, len(b)):
                        c1 = _get_h_cls(b[i], kane_lex, hfb_m, use_split)
                        c2 = _get_h_cls(b[j], kane_lex, hfb_m, use_split)
                        if c1[0] and c2[0]:
                            h2_p.append((c1[0], c2[0]))
                        if c1[1] and c2[1]:
                            h4_p.append((c1[1], c2[1]))
            return {
                "n_h2_pairs": len(h2_p),
                "h2_agree_rate": round(sum(1 for a, b in h2_p if a == b) / max(1, len(h2_p)), 4),
                "h2_mi_bits": round(mutual_info_bits(h2_p), 4),
                "n_h4_pairs": len(h4_p),
                "h4_mi_bits": round(mutual_info_bits(h4_p), 4),
            }

        mi_orig = gao_harmony_mi(False)
        mi_ref = gao_harmony_mi(True)
        b2_out[label] = {
            "ou_gao_n_fb_ge_2": corr_block(paired_ou, 2),
            "ou_gao_n_fb_ge_3": corr_block(paired_ou, 3),
            "all_phono_gao_n_fb_ge_2": corr_block(paired_all, 2),
            "gao_harmony_mi_kane_original": mi_orig,
            "gao_harmony_mi_refined_4way": mi_ref,
            "h2_mi_gain_factor": round(mi_ref["h2_mi_bits"] / max(1e-6, mi_orig["h2_mi_bits"]), 2),
            "h4_mi_gain_factor": round(mi_ref["h4_mi_bits"] / max(1e-6, mi_orig["h4_mi_bits"]), 2),
            "ou_scatter_points": paired_ou,
        }

    # ---- B3: Directional (C)V -> VC Vowel-Overlapping Law on Gao ----
    def is_vf(ch: str) -> bool:
        inf = kane_lex.get(ch, {})
        return inf.get("category") in ("phonogram", "dual_logo_phono") and inf.get("syllable_type") in ("V", "CV") and inf.get("primary_vowel") is not None

    def is_vi(ch: str) -> bool:
        inf = kane_lex.get(ch, {})
        return inf.get("category") in ("phonogram", "dual_logo_phono") and inf.get("syllable_type") in ("V", "VC") and inf.get("primary_vowel") is not None

    def is_vp(ch: str) -> bool:
        inf = kane_lex.get(ch, {})
        return inf.get("category") in ("phonogram", "dual_logo_phono") and inf.get("primary_vowel") is not None

    cv_vc, vc_cv, other_adj, non_adj, cv_vc_raw = [], [], [], [], []
    for b in gao_blocks:
        for i in range(len(b) - 1):
            g1, g2 = b[i], b[i + 1]
            if not (is_vp(g1) and is_vp(g2)):
                continue
            v1, v2 = canon_vowel(kane_lex[g1]["primary_vowel"]), canon_vowel(kane_lex[g2]["primary_vowel"])
            if is_vf(g1) and is_vi(g2):
                cv_vc.append((v1, v2))
                cv_vc_raw.append((g1, g2))
            elif is_vi(g1) and is_vf(g2):
                vc_cv.append((v1, v2))
            else:
                other_adj.append((v1, v2))
        for i in range(len(b)):
            for j in range(i + 2, len(b)):
                if is_vp(b[i]) and is_vp(b[j]):
                    non_adj.append((canon_vowel(kane_lex[b[i]]["primary_vowel"]), canon_vowel(kane_lex[b[j]]["primary_vowel"])))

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

    # 1,000-perm null on Gao (C)V -> VC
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
    p_ex = (1 + sum(1 for x in null_ex if x >= obs_ex)) / (N_PERM + 1)
    p_mi = (1 + sum(1 for x in null_mi if x >= obs_mi)) / (N_PERM + 1)

    b3_out = {
        "cv_to_vc_adjacent": {
            **sum_vpairs(cv_vc),
            "null_exact_vowel_match": round(float(np.mean(null_ex)), 4),
            "z_exact_vowel": round(z_ex, 2),
            "perm_p_exact_vowel": round(p_ex, 4),
            "null_mi_vowel_bits": round(float(np.mean(null_mi)), 4),
            "perm_p_mi_vowel": round(p_mi, 4),
        },
        "vc_to_cv_reverse": sum_vpairs(vc_cv),
        "other_adjacent": sum_vpairs(other_adj),
        "non_adjacent_within_block": sum_vpairs(non_adj),
    }

    return {"b1_structural_gao": b1_out, "b2_ou_split_gao": b2_out, "b3_vowel_overlap_gao": b3_out}


def _get_h_cls(ch: str, kane_lex: dict[str, Any], hfb_m: dict[str, Any], use_split: bool) -> tuple[str | None, str | None]:
    inf = kane_lex.get(ch, {})
    if inf.get("category") not in ("phonogram", "dual_logo_phono"):
        return None, None
    if use_split:
        if ch in hfb_m["front_ou_chars"]:
            return "front", "front_öü"
        if ch in hfb_m["back_ou_chars"]:
            return "back", "back_ou"
    h2 = inf.get("harmony_2way")
    h3 = inf.get("harmony_3way")
    return (h2 if h2 in ("front", "back") else None), (h3 if h3 in ("back_a", "back_ou", "front_e") else None)


# ---------------------------------------------------------------------------
# Module M2-B4: Evaluate Scout's 9 Newly Resolved + EXP12's 5 Conflicts on Expanded Corpus
# ---------------------------------------------------------------------------
def evaluate_specific_proposals_expanded(
    items: list[dict[str, Any]],
    corpus_v3: dict[str, Any],
    splits_v2: dict[str, Any],
    kane_lex: dict[str, Any],
    struct_full: dict[str, Any],
    solver_full: MultimodalSolverV2,
    hfb_full: dict[str, Any],
    gloss_lut: dict[str, Any],
) -> list[dict[str, Any]]:
    ws8_docs = set(splits_v2["explore_v2_vector"]["docs"])
    ocr_docs = {"Epitaph_for_Xiao_Dilu", "Epitaph_for_Yelü_Xiangwen"}
    gao_docs = set(splits_v2["blind_test_v2"]["docs"])

    def collect_for_docs(ch: str, doc_set: set[str]) -> dict[str, Any]:
        blks, recs = get_doc_blocks_and_clean_pairs(corpus_v3, sorted(doc_set))
        occ_blocks = Counter()
        witnesses = []
        nb_h3 = Counter()
        nb_h4 = Counter()
        dir_left = Counter()
        dir_right = Counter()
        n_init = n_stand = n_tot = 0
        for sid, bstr, _, lno, bidx, cprev, cnext in recs:
            if ch not in bstr:
                continue
            occ_blocks[bstr] += 1
            for i, g in enumerate(bstr):
                if g != ch:
                    continue
                n_tot += 1
                if len(bstr) == 1:
                    n_stand += 1
                    n_init += 1
                elif i == 0:
                    n_init += 1
                for j, nb in enumerate(bstr):
                    if i == j:
                        continue
                    inf = kane_lex.get(nb, {})
                    if inf.get("category") in ("phonogram", "dual_logo_phono"):
                        if inf.get("harmony_3way") in H3_CLASSES:
                            nb_h3[inf["harmony_3way"]] += 1
                        _, h4c = _get_h_cls(nb, kane_lex, hfb_full, True)
                        if h4c:
                            nb_h4[h4c] += 1
                if i > 0:
                    p = bstr[i - 1]
                    pi = kane_lex.get(p, {})
                    if pi.get("syllable_type") in ("V", "CV") and pi.get("primary_vowel"):
                        dir_left[(pi["norm_reading"], canon_vowel(pi["primary_vowel"]))] += 1
                if i + 1 < len(bstr):
                    s = bstr[i + 1]
                    si = kane_lex.get(s, {})
                    if si.get("syllable_type") in ("V", "VC") and si.get("primary_vowel"):
                        dir_right[(si["norm_reading"], canon_vowel(si["primary_vowel"]))] += 1
            witnesses.append({
                "doc": sid,
                "line": lno,
                "block_idx": bidx,
                "kss": bstr,
                "reading": render_block(bstr, kane_lex),
                "clean_prev": render_block(cprev, kane_lex) if cprev else "<GAP/BOL>",
                "clean_next": render_block(cnext, kane_lex) if cnext else "<GAP/EOL>",
            })
        return {
            "freq": n_tot,
            "p_initial": round(n_init / max(1, n_tot), 3) if n_tot else None,
            "p_standalone": round(n_stand / max(1, n_tot), 3) if n_tot else None,
            "nb_h3": dict(nb_h3),
            "nb_h4": dict(nb_h4),
            "left_cv_triggers": [(r, v, c) for (r, v), c in dir_left.most_common(5)],
            "right_vc_triggers": [(r, v, c) for (r, v), c in dir_right.most_common(5)],
            "top_blocks": [(b, render_block(b, kane_lex), c) for b, c in occ_blocks.most_common(6)],
            "witnesses_sample": witnesses[:8],
        }

    out = []
    all_docs = ws8_docs | ocr_docs | gao_docs
    all_blocks, _ = get_doc_blocks_and_clean_pairs(corpus_v3, sorted(all_docs))
    all_bcounts = Counter("".join(b) for b in all_blocks)
    all_rmap = {
        g: kane_lex[g]["norm_reading"]
        for g in kane_lex
        if kane_lex[g].get("category") in ("phonogram", "dual_logo_phono") and kane_lex[g].get("norm_reading")
    }

    for item in items:
        ch = item["char"]
        ws8_s = collect_for_docs(ch, ws8_docs)
        ocr_s = collect_for_docs(ch, ocr_docs)
        gao_s = collect_for_docs(ch, gao_docs)
        all_s = collect_for_docs(ch, all_docs)

        sc_exp = struct_full["train_scores"].get(ch, {})
        norm_r = item.get("norm_reading")
        sg_info = None
        if norm_r:
            frames = []
            for bstr, cnt in all_bcounts.items():
                if ch in bstr and len(bstr) >= 2 and bstr.count(ch) == 1:
                    pos = bstr.index(ch)
                    if all(c in all_rmap and c != ch for idx, c in enumerate(bstr) if idx != pos):
                        pref = "".join(all_rmap[c] for c in bstr[:pos])
                        suff = "".join(all_rmap[c] for c in bstr[pos + 1 :])
                        frames.append({"block": bstr, "freq": cnt, "pref": pref, "suff": suff})
            if frames:
                bl_m = float(np.mean([solver_full.idx_mong.word_score(p + norm_r + s) for p, s in solver_full.sample_frames]))
                bl_b = float(np.mean([solver_full.idx_basq.word_score(p + norm_r + s) for p, s in solver_full.sample_frames]))
                bl_f = float(np.mean([solver_full.idx_finn.word_score(p + norm_r + s) for p, s in solver_full.sample_frames]))
                tw = sum(math.log1p(f["freq"]) for f in frames)
                sm_m = sum(math.log1p(f["freq"]) * solver_full.idx_mong.word_score(f["pref"] + norm_r + f["suff"]) for f in frames) / tw
                sm_b = sum(math.log1p(f["freq"]) * solver_full.idx_basq.word_score(f["pref"] + norm_r + f["suff"]) for f in frames) / tw
                sm_f = sum(math.log1p(f["freq"]) * solver_full.idx_finn.word_score(f["pref"] + norm_r + f["suff"]) for f in frames) / tw
                wits = []
                for f in sorted(frames, key=lambda x: -x["freq"])[:6]:
                    fw = f["pref"] + norm_r + f["suff"]
                    wsc, gl = find_best_cognate_gloss(fw, solver_full.idx_mong, gloss_lut)
                    wits.append({"frame": f"{f['pref']}[{norm_r}]{f['suff']}", "freq": f["freq"], "word": fw, "score": round(wsc, 3), "gloss": gl})
                sg_info = {
                    "n_frames_all11": len(frames),
                    "mong_sg": round(sm_m - bl_m, 4),
                    "basq_sg": round(sm_b - bl_b, 4),
                    "finn_sg": round(sm_f - bl_f, 4),
                    "margin_vs_max_ctrl": round((sm_m - bl_m) - max(sm_b - bl_b, sm_f - bl_f), 4),
                    "top_witnesses": wits,
                }

        out.append({
            **item,
            "explore_v2_p_logo": sc_exp.get("p_logogram"),
            "explore_v2_struct_class": sc_exp.get("predicted_class"),
            "ws8": ws8_s,
            "ocr_dix_xiang": ocr_s,
            "blind_gao": gao_s,
            "all11_summary": {
                "freq": all_s["freq"],
                "p_initial": all_s["p_initial"],
                "p_standalone": all_s["p_standalone"],
                "nb_h3": all_s["nb_h3"],
                "nb_h4": all_s["nb_h4"],
                "left_cv_triggers": all_s["left_cv_triggers"],
                "right_vc_triggers": all_s["right_vc_triggers"],
                "top_blocks": all_s["top_blocks"],
            },
            "expanded_seqgain": sg_info,
        })
    return out


# ---------------------------------------------------------------------------
# Module M3: Evidence Dossiers for Remaining Unresolved Frontier (+ Gao Blind Test)
# ---------------------------------------------------------------------------
def build_frontier_dossiers(
    target_chars: list[str],
    corpus_v3: dict[str, Any],
    splits_v2: dict[str, Any],
    kane_lex: dict[str, Any],
    struct_full: dict[str, Any],
    solver_full: MultimodalSolverV2,
    hfb_full: dict[str, Any],
    scout_notes_by_cp: dict[str, dict[str, Any]],
    gloss_lut: dict[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    exp_docs = splits_v2["explore_v2_full"]["docs"]
    gao_docs = splits_v2["blind_test_v2"]["docs"]
    exp_blocks, exp_recs = get_doc_blocks_and_clean_pairs(corpus_v3, exp_docs)
    gao_blocks, gao_recs = get_doc_blocks_and_clean_pairs(corpus_v3, gao_docs)

    gao_struct = score_structural_on_blocks(struct_full, gao_blocks)
    gao_bcounts = Counter("".join(b) for b in gao_blocks)
    exp_bset = set("".join(b) for b in exp_blocks)

    # Index witnesses cleanly
    exp_wit_by_ch: dict[str, list[dict[str, Any]]] = defaultdict(list)
    gao_wit_by_ch: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for sid, bstr, _, lno, bidx, cprev, cnext in exp_recs:
        for ch in set(bstr):
            if ch in target_chars:
                exp_wit_by_ch[ch].append({
                    "doc": sid,
                    "line": lno,
                    "block_idx": bidx,
                    "kss": bstr,
                    "reading": render_block(bstr, kane_lex),
                    "clean_prev": render_block(cprev, kane_lex) if cprev else "<GAP/BOL>",
                    "clean_next": render_block(cnext, kane_lex) if cnext else "<GAP/EOL>",
                })
    for sid, bstr, _, lno, bidx, cprev, cnext in gao_recs:
        for ch in set(bstr):
            if ch in target_chars:
                gao_wit_by_ch[ch].append({
                    "doc": sid,
                    "line": lno,
                    "block_idx": bidx,
                    "kss": bstr,
                    "reading": render_block(bstr, kane_lex),
                    "clean_prev": render_block(cprev, kane_lex) if cprev else "<GAP/BOL>",
                    "clean_next": render_block(cnext, kane_lex) if cnext else "<GAP/EOL>",
                })

    # Precompute Gao H_fb observations and directional triggers
    gao_fb_obs: dict[str, list[int]] = defaultdict(list)
    gao_h4_obs: dict[str, Counter] = defaultdict(Counter)
    gao_dir_v: dict[str, Counter] = defaultdict(Counter)
    for b in gao_blocks:
        L = len(b)
        for i, g in enumerate(b):
            if g not in target_chars:
                continue
            for j, nb in enumerate(b):
                if i == j:
                    continue
                if nb in hfb_full["probe_front_e"]:
                    gao_fb_obs[g].append(1)
                elif nb in hfb_full["probe_back_a"]:
                    gao_fb_obs[g].append(0)
                _, h4c = _get_h_cls(nb, kane_lex, hfb_full, True)
                if h4c:
                    gao_h4_obs[g][h4c] += 1
            if i > 0:
                pi = kane_lex.get(b[i - 1], {})
                if pi.get("syllable_type") in ("V", "CV") and pi.get("primary_vowel"):
                    gao_dir_v[g][canon_vowel(pi["primary_vowel"])] += 1
            if i + 1 < L:
                si = kane_lex.get(b[i + 1], {})
                if si.get("syllable_type") in ("V", "VC") and si.get("primary_vowel"):
                    gao_dir_v[g][canon_vowel(si["primary_vowel"])] += 1

    # Also compute explore_v2_full H_fb with 1,000-bootstrap 95% CI for each target
    exp_fb_obs: dict[str, list[int]] = defaultdict(list)
    for b in exp_blocks:
        for i, g in enumerate(b):
            if g not in target_chars:
                continue
            for j, nb in enumerate(b):
                if i == j:
                    continue
                if nb in hfb_full["probe_front_e"]:
                    exp_fb_obs[g].append(1)
                elif nb in hfb_full["probe_back_a"]:
                    exp_fb_obs[g].append(0)

    dossiers = []
    compact_queue = []
    blind_p_indices = []
    blind_p_values = []

    for ch in target_chars:
        f_exp = solver_full.freq[ch]
        f_gao = sum(b.count(ch) for b in gao_blocks)
        cp = cp_str(ch)
        k_inf = kane_lex.get(ch, {})
        sc_exp = struct_full["train_scores"].get(ch, {})
        scout_note = scout_notes_by_cp.get(cp)

        if f_exp < 3 and f_gao == 0:
            compact_queue.append({
                "char": ch,
                "codepoint": cp,
                "kane_no": k_inf.get("kane_no"),
                "ch1985": k_inf.get("ch1985"),
                "freq_explore_v2": f_exp,
                "freq_blind_gao": f_gao,
                "p_logo_explore": sc_exp.get("p_logogram"),
                "scout_note": scout_note["note"] if scout_note else None,
                "verdict": "INSUFFICIENT_DATA",
            })
            continue

        # Detailed dossier!
        h_tr, nf_tr, nb_tr, ci_lo, ci_hi = hfb_full["score_list"](exp_fb_obs.get(ch, []), do_boot=True)
        # Morphological suffix paradigm (right tails when ch is initial; left stems when ch is final)
        right_tails = Counter()
        left_stems = Counter()
        for bstr, cnt in solver_full.block_counts.items():
            if ch not in bstr:
                continue
            if len(bstr) >= 2 and bstr[0] == ch:
                right_tails[render_block(bstr[1:], kane_lex)] += cnt
            if len(bstr) >= 2 and bstr[-1] == ch:
                left_stems[render_block(bstr[:-1], kane_lex)] += cnt

        # Clean cross-block collocations
        clean_left = Counter(w["clean_prev"] for w in exp_wit_by_ch[ch] if w["clean_prev"] != "<GAP/BOL>")
        clean_right = Counter(w["clean_next"] for w in exp_wit_by_ch[ch] if w["clean_next"] != "<GAP/EOL>")

        # Run Multimodal Solver v2 (if observed in explore_v2_full)
        solver_summary = None
        top5 = []
        if f_exp > 0:
            sres = solver_full.score_target(ch, cognate_mode="mongolic", use_v2_channels=True)
            for r in sres["ranked"][:5]:
                top5.append({
                    "reading": r,
                    "score": round(sres["tot_sc"][r], 3),
                    "h4": solver_full.reading_h4[r],
                    "shape": solver_full.cand_meta[r]["syllable_type"],
                    "mong_sg": round(sres["sg_m"][r], 4),
                    "basq_sg": round(sres["sg_b"][r], 4),
                    "finn_sg": round(sres["sg_f"][r], 4),
                    "margin_vs_ctrl": round(sres["sg_m"][r] - max(sres["sg_b"][r], sres["sg_f"][r]), 4),
                    "n_mong_hits": sres["n_mhits"][r],
                })
            # Top-1 cognate witnesses
            top1_r = sres["ranked"][0]
            top1_wits = []
            for f in sres["frames"][:5]:
                fw = f["pref"] + top1_r + f["suff"]
                wsc, gl = find_best_cognate_gloss(fw, solver_full.idx_mong, gloss_lut)
                top1_wits.append({"frame": f"{f['pref']}[{top1_r}]{f['suff']}", "freq": f["freq"], "word": fw, "score": round(wsc, 3), "gloss": gl})

            l_trig = [(kane_lex[p]["norm_reading"], canon_vowel(kane_lex[p]["primary_vowel"]), c) for p, c in solver_full.left_vfinal[ch].most_common(5)]
            r_trig = [(kane_lex[s]["norm_reading"], canon_vowel(kane_lex[s]["primary_vowel"]), c) for s, c in solver_full.right_vinit[ch].most_common(5)]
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

        # Strict Blind Validation on Gao (when present in Gao!)
        gao_val = None
        if f_gao > 0:
            gs = gao_struct.get(ch, {})
            struct_match = (
                gs.get("predicted_class") == sc_exp.get("predicted_class")
                if (gs and sc_exp) else None
            )
            gao_h4_c = dict(gao_h4_obs.get(ch, {}))
            gao_dom_h4 = gao_h4_obs[ch].most_common(1)[0][0] if gao_h4_obs.get(ch) else None
            h4_match = (
                (gao_dom_h4 == solver_summary["pred_harmony_4way"])
                if (gao_dom_h4 and solver_summary) else None
            )
            gao_dom_dv = gao_dir_v[ch].most_common(1)[0][0] if gao_dir_v.get(ch) else None
            dv_match = (
                (gao_dom_dv == solver_summary["pred_primary_vowel_dir"])
                if (gao_dom_dv and solver_summary) else None
            )

            # Check novel anchored frames in Gao for top-1 solver reading (if phonogram & f_exp >= 3)
            gao_frames = []
            for bstr, cnt in gao_bcounts.items():
                if ch in bstr and len(bstr) >= 2 and bstr.count(ch) == 1:
                    pos = bstr.index(ch)
                    if all(c in solver_full.all_phono_rmap and c != ch for idx, c in enumerate(bstr) if idx != pos):
                        pref = "".join(solver_full.all_phono_rmap[c] for c in bstr[:pos])
                        suff = "".join(solver_full.all_phono_rmap[c] for c in bstr[pos + 1 :])
                        gao_frames.append({"block": bstr, "freq": cnt, "novel": bstr not in exp_bset, "pref": pref, "suff": suff})

            gao_sg_m = gao_sg_ctrl = gao_perm_p = None
            if gao_frames and top5:
                r1 = top5[0]["reading"]
                tw = sum(math.log1p(f["freq"]) for f in gao_frames)
                obs_m = sum(math.log1p(f["freq"]) * solver_full.idx_mong.word_score(f["pref"] + r1 + f["suff"]) for f in gao_frames) / tw - solver_full.bl_mong[r1]
                obs_b = sum(math.log1p(f["freq"]) * solver_full.idx_basq.word_score(f["pref"] + r1 + f["suff"]) for f in gao_frames) / tw - solver_full.bl_basq[r1]
                obs_f = sum(math.log1p(f["freq"]) * solver_full.idx_finn.word_score(f["pref"] + r1 + f["suff"]) for f in gao_frames) / tw - solver_full.bl_finn[r1]
                gao_sg_m = round(obs_m, 4)
                gao_sg_ctrl = round(max(obs_b, obs_f), 4)
                # 1,000-perm null vs random Kane reading on these Gao frames
                null_s = []
                for _ in range(N_PERM):
                    rr = rng.choice(solver_full.cand_readings)
                    ns = sum(math.log1p(f["freq"]) * solver_full.idx_mong.word_score(f["pref"] + rr + f["suff"]) for f in gao_frames) / tw - solver_full.bl_mong[rr]
                    null_s.append(ns)
                gao_perm_p = round((1 + sum(1 for v in null_s if v >= obs_m)) / (N_PERM + 1), 4)
                blind_p_indices.append(len(dossiers))
                blind_p_values.append(gao_perm_p)

            gao_val = {
                "freq_blind_gao": f_gao,
                "gao_p_logo": gs.get("p_logogram"),
                "gao_struct_class": gs.get("predicted_class"),
                "struct_class_replicated": struct_match,
                "gao_h4_neighbors": gao_h4_c,
                "gao_dom_h4": gao_dom_h4,
                "h4_replicated": h4_match,
                "gao_dir_vowels": dict(gao_dir_v.get(ch, {})),
                "dir_vowel_replicated": dv_match,
                "n_gao_anchored_frames": len(gao_frames),
                "n_gao_novel_frames": sum(1 for f in gao_frames if f["novel"]),
                "top1_gao_mong_sg": gao_sg_m,
                "top1_gao_max_ctrl_sg": gao_sg_ctrl,
                "top1_gao_perm_p": gao_perm_p,
                "top1_gao_bh_fdr_q": None,
                "gao_witnesses": gao_wit_by_ch[ch],
            }

        # Check formulaic/gloss replication in Gao for known contextual notes (#284, #232, #299, #227, #307)
        formula_replicated_in_gao = False
        if gao_val and scout_note:
            gw_txt = " ".join(w["reading"] + " " + w["clean_prev"] + " " + w["clean_next"] for w in gao_wit_by_ch[ch])
            if cp == "U+18B9C" and "DAY.i" in gw_txt and "ui" in gw_txt:
                formula_replicated_in_gao = True
            elif cp == "U+18C20" and ("a.ai" in gw_txt or "o.oi" in gw_txt or "ai" in gw_txt):
                formula_replicated_in_gao = True
            elif cp == "U+18BAC" and "c.i" in gw_txt or ("ci" in gw_txt):
                formula_replicated_in_gao = True
            elif cp == "U+18C1B" and any(w["kss"] == ch for w in gao_wit_by_ch[ch]):
                formula_replicated_in_gao = True
            elif cp == "U+18BB4" and any(w["kss"].startswith(ch) for w in gao_wit_by_ch[ch]):
                formula_replicated_in_gao = True
            gao_val["formula_or_paradigm_replicated_in_gao"] = formula_replicated_in_gao

        dossiers.append({
            "char": ch,
            "codepoint": cp,
            "kane_no": k_inf.get("kane_no"),
            "ch1985": k_inf.get("ch1985"),
            "wj2010": k_inf.get("wj2010"),
            "freq_explore_v2": f_exp,
            "freq_blind_gao": f_gao,
            "freq_total_v3": f_exp + f_gao,
            "structural": {
                "p_logo_explore": sc_exp.get("p_logogram"),
                "predicted_class": sc_exp.get("predicted_class"),
                "p_standalone": round(sc_exp["p_standalone"], 3) if "p_standalone" in sc_exp else None,
                "p_initial_all": round(sc_exp["p_initial_all"], 3) if "p_initial_all" in sc_exp else None,
                "p_medial_multi": round(sc_exp["p_medial_multi"], 3) if "p_medial_multi" in sc_exp else None,
                "p_final_all": round(sc_exp["p_final_all"], 3) if "p_final_all" in sc_exp else None,
            },
            "h_fb_explore": {
                "H_fb": h_tr if (nf_tr + nb_tr) > 0 else None,
                "ci95": [ci_lo, ci_hi],
                "n_front_e": nf_tr,
                "n_back_a": nb_tr,
            },
            "morphological_paradigm": {
                "attached_right_tails": right_tails.most_common(6),
                "preceding_left_stems": left_stems.most_common(6),
                "clean_prev_blocks": clean_left.most_common(5),
                "clean_next_blocks": clean_right.most_common(5),
            },
            "scout_literature_note": scout_note,
            "solver_v2": solver_summary,
            "blind_gao_validation": gao_val,
            "explore_witnesses_sample": exp_wit_by_ch[ch][:10],
            "verdict": None,
            "verdict_rationale": None,
        })

    # Apply BH-FDR across all blind Gao SeqGain p-values and assign strictly honest verdicts!
    q_vals = benjamini_hochberg(blind_p_values)
    for d_idx, qv in zip(blind_p_indices, q_vals):
        dossiers[d_idx]["blind_gao_validation"]["top1_gao_bh_fdr_q"] = round(qv, 4)

    for d in dossiers:
        f_exp = d["freq_explore_v2"]
        gv = d["blind_gao_validation"]
        sv = d["solver_v2"]
        sc_cls = d["structural"]["predicted_class"]

        if f_exp < 3:
            d["verdict"] = "INSUFFICIENT_DATA"
            d["verdict_rationale"] = f"Low explore_v2_full frequency (f_exp={f_exp}, f_gao={d['freq_blind_gao']})."
            continue

        # Strict gate for BLIND_VALIDATED_READING:
        # Must be LIKELY_PHONOGRAM, present in Gao with >=2 novel anchored frames,
        # MongSG >= 0.25, MongSG > max(Basq, Finn) + 0.10, BH-FDR q < 0.05, AND structural/feature match!
        if (
            gv is not None
            and sc_cls == "LIKELY_PHONOGRAM"
            and gv["n_gao_novel_frames"] >= 2
            and gv["top1_gao_mong_sg"] is not None
            and gv["top1_gao_mong_sg"] >= 0.25
            and gv["top1_gao_mong_sg"] > (gv["top1_gao_max_ctrl_sg"] or 0.0) + 0.10
            and gv["top1_gao_bh_fdr_q"] is not None
            and gv["top1_gao_bh_fdr_q"] < 0.05
            and gv["struct_class_replicated"] is True
        ):
            d["verdict"] = "BLIND_VALIDATED_READING"
            d["verdict_rationale"] = (
                f"Passes all blind Gao reading gates: top1='{sv['top5_candidates'][0]['reading']}', "
                f"Gao MongSG={gv['top1_gao_mong_sg']:+.3f} vs ctrl={gv['top1_gao_max_ctrl_sg']:+.3f}, "
                f"BH-FDR q={gv['top1_gao_bh_fdr_q']:.4f}."
            )
        elif gv is not None and (
            gv.get("struct_class_replicated") is True
            or gv.get("h4_replicated") is True
            or gv.get("dir_vowel_replicated") is True
            or gv.get("formula_or_paradigm_replicated_in_gao") is True
        ):
            replicated = [
                k for k, v in [
                    ("structural_class", gv.get("struct_class_replicated")),
                    ("harmony_4way", gv.get("h4_replicated")),
                    ("dir_vowel", gv.get("dir_vowel_replicated")),
                    ("formula/paradigm", gv.get("formula_or_paradigm_replicated_in_gao")),
                ]
                if v is True
            ]
            d["verdict"] = "BLIND_VALIDATED_FEATURES_OR_GLOSS"
            d["verdict_rationale"] = (
                f"Replicated on unseen Gao Shi ({gv['freq_blind_gao']}x): {', '.join(replicated)}; "
                f"exact phonetic reading remains unvalidated (honest structural/gloss confirmation only)."
            )
        elif f_exp >= 4 and (
            (d["structural"]["p_logo_explore"] or 0.5) >= 0.65
            or (d["structural"]["p_logo_explore"] or 0.5) <= 0.30
            or (sv and sv["harmony_4way_conf"] >= 0.55 and sv["n_harmonic_cooc"] >= 3)
        ):
            d["verdict"] = "EXPANDED_CORPUS_STRUCTURAL_PROFILE"
            d["verdict_rationale"] = (
                f"Strong explore_v2_full profile (f={f_exp}, class={sc_cls} p_logo={d['structural']['p_logo_explore']}, "
                f"H4={sv['pred_harmony_4way']} conf={sv['harmony_4way_conf']:.2f}); unattested or unconfirmed in blind Gao."
            )
        else:
            d["verdict"] = "HYPOTHESIS_ONLY"
            d["verdict_rationale"] = f"Explore_v2_full f={f_exp}; tentative distributional leads only, no blind Gao confirmation."

    v_counts = Counter(d["verdict"] for d in dossiers)
    v_counts["INSUFFICIENT_DATA"] += len(compact_queue)
    return {
        "n_detailed_dossiers": len(dossiers),
        "n_compact_low_freq": len(compact_queue),
        "verdict_counts": dict(v_counts),
        "dossiers": dossiers,
        "compact_low_freq_queue": compact_queue,
    }


# ---------------------------------------------------------------------------
# Non-Destructive Builder for data/processed/lexicon_multilayer_v2.json
# ---------------------------------------------------------------------------
def build_lexicon_multilayer_v2(
    ml_v1: dict[str, Any],
    scout: dict[str, Any],
    exp12_metrics: dict[str, Any],
    b4_scout9: list[dict[str, Any]],
    b4_conflicts: list[dict[str, Any]],
    m3_dossiers: dict[str, Any],
) -> dict[str, Any]:
    entries_v1 = ml_v1["entries"]

    # Build lookup by Unicode char for every new layer
    sec19_by_char: dict[str, dict[str, Any]] = {}
    for row in scout.get("ronatas_2026_sec19_1_crosswalk", []):
        u = row.get("unicode")
        if not u or not u.startswith("U+"):
            continue
        ch = chr(int(u[2:], 16))
        rc = (row.get("reading_clean") or "").strip()
        is_gloss = bool(rc) and rc.isupper()
        norm_r = None if (not rc or is_gloss) else normalize_kane_reading(strip_digits(rc))
        sec19_by_char[ch] = {
            "hohhot_id": row.get("hohhot_id"),
            "pua_ronatas": row.get("pua_ronatas") or None,
            "reading_raw": row.get("reading_raw") or None,
            "reading_clean": rc or None,
            "kind": "semantic_gloss" if is_gloss else ("published_transcription" if rc else "unassigned_in_sec19_1"),
            "norm_reading": norm_r or None,
            "phonology": decompose_phonology(norm_r) if norm_r else None,
            "book_page": row.get("book_page"),
        }

    scout9_by_char = {item["char"]: item for item in scout.get("newly_resolved_from_40_queue", [])}
    bug_by_char = {item["char"]: item for item in scout.get("parser_bugs_identified", [])}
    ctx_by_char = {chr(int(item["codepoint"][2:], 16)): item for item in scout.get("contextual_and_variant_notes_remaining", [])}

    # Recent 2023-2025 literature layers
    rec_lit = scout.get("recent_2023_2025_literature_updates", {})
    peng_by_char: dict[str, dict[str, Any]] = {}
    for p in rec_lit.get("peng_daruhan_2023", {}).get("proposals", []):
        if p.get("unicode"):
            peng_by_char[chr(int(p["unicode"][2:], 16))] = {**p, "citation": rec_lit["peng_daruhan_2023"]["citation"]}

    bai_by_char: dict[str, dict[str, Any]] = {}
    for p in rec_lit.get("bai_yuanming_2025", {}).get("proposals", []):
        if p.get("unicode"):
            bai_by_char[chr(int(p["unicode"][2:], 16))] = {**p, "citation": rec_lit["bai_yuanming_2025"]["citation"]}

    tami_by_char: dict[str, dict[str, Any]] = {}
    for p in rec_lit.get("tamirilaga_2025", {}).get("proposals", []):
        if p.get("unicode"):
            tami_by_char[chr(int(p["unicode"][2:], 16))] = {**p, "citation": rec_lit["tamirilaga_2025"]["citation"]}

    # Qiu (2025): map hohhot_group ["055", "110", "350"] -> Unicode chars via Kane/Ch1985
    qiu_by_char: dict[str, dict[str, Any]] = {}
    ch_to_char = {}
    for ch, e in entries_v1.items():
        for cnum in e["kane2009"].get("ch1985") or []:
            cc = re.sub(r"[^0-9]", "", str(cnum))
            if cc and cc != "1985":
                ch_to_char[cc.zfill(3)] = ch
    for fnd in rec_lit.get("qiu_qinglian_2025", {}).get("findings", []):
        for hh in fnd.get("hohhot_group", []):
            ch = ch_to_char.get(hh.zfill(3))
            if ch:
                qiu_by_char[ch] = {**fnd, "citation": rec_lit["qiu_qinglian_2025"]["citation"]}

    exp12_by_char = {
        r["char"]: {
            "verdict": r["verdict"],
            "verdict_reasons": r["verdict_reasons"],
            "exp01_p_logo": r["exp01_p_logo"],
            "full8_mong_sg": r["full_8text"]["seqgain"].get("mong_seqgain"),
            "full8_margin_vs_ctrl": r["full_8text"]["seqgain"].get("mong_minus_max_ctrl"),
        }
        for r in exp12_metrics.get("per_proposal", [])
    }

    # EXP14 blind validation layer (combining B4 scout9, B4 conflicts, and M3 dossiers)
    exp14_by_char: dict[str, dict[str, Any]] = {}
    for item in b4_scout9:
        exp14_by_char[item["char"]] = {
            "role": "b4_scout9_expanded_test",
            "proposal": item["proposal"],
            "all11_freq": item["all11_summary"]["freq"],
            "blind_gao_freq": item["blind_gao"]["freq"],
            "explore_v2_p_logo": item["explore_v2_p_logo"],
            "expanded_seqgain": item["expanded_seqgain"],
        }
    for item in b4_conflicts:
        exp14_by_char[item["char"]] = {
            "role": "b4_exp12_conflict_retest",
            "proposal": item["proposal"],
            "all11_freq": item["all11_summary"]["freq"],
            "blind_gao_freq": item["blind_gao"]["freq"],
            "explore_v2_p_logo": item["explore_v2_p_logo"],
            "all11_nb_h3": item["all11_summary"]["nb_h3"],
            "all11_nb_h4": item["all11_summary"]["nb_h4"],
            "expanded_seqgain": item["expanded_seqgain"],
        }
    for d in m3_dossiers["dossiers"]:
        exp14_by_char[d["char"]] = {
            "role": "m3_unresolved_frontier_dossier",
            "verdict": d["verdict"],
            "verdict_rationale": d["verdict_rationale"],
            "freq_explore_v2": d["freq_explore_v2"],
            "freq_blind_gao": d["freq_blind_gao"],
            "p_logo_explore": d["structural"]["p_logo_explore"],
            "pred_harmony_4way": d["solver_v2"]["pred_harmony_4way"] if d["solver_v2"] else None,
            "top1_solver_candidate": d["solver_v2"]["top5_candidates"][0]["reading"] if (d["solver_v2"] and d["solver_v2"]["top5_candidates"]) else None,
            "blind_gao_replicated": d["blind_gao_validation"] is not None and d["verdict"] in ("BLIND_VALIDATED_READING", "BLIND_VALIDATED_FEATURES_OR_GLOSS"),
        }

    entries_v2: dict[str, dict[str, Any]] = {}
    tier_counts = Counter()

    for ch in sorted(entries_v1.keys(), key=ord):
        e1 = entries_v1[ch]
        k = e1["kane2009"]
        s9 = scout9_by_char.get(ch)
        rt26 = e1.get("ronatas2026")
        cal = e1.get("babelstone_calendar")

        # Updated conservative consensus display hierarchy (non-destructive)
        if k.get("category") != "undeciphered":
            cons = e1["consensus_reading_for_display"]
        elif cal and any(x["type"] == "month_numeral" for x in cal):
            cons = e1["consensus_reading_for_display"]
        elif ch == "\U00018CD1":
            cons = e1["consensus_reading_for_display"]
        elif rt26 is not None:
            cons = {
                **e1["consensus_reading_for_display"],
                "exp12_verdict": exp12_by_char.get(ch, {}).get("verdict"),
            }
        elif s9 is not None:
            cons = {
                "display": f"?{s9['proposal']} [Scout2025/26]",
                "source_tier": "tier3_scout_literature_proposal",
                "proposal_category": s9["category"],
                "validated": False,
            }
        elif ch in ctx_by_char:
            cons = {
                "display": f"?U+{ord(ch):05X} [contextual_note]",
                "source_tier": "tier4_undeciphered_with_contextual_note",
                "validated": False,
            }
        else:
            cons = e1["consensus_reading_for_display"]
        tier_counts[cons["source_tier"]] += 1

        entries_v2[ch] = {
            "char": ch,
            "codepoint": e1["codepoint"],
            "kane2009": k,
            "otake2017": e1.get("otake2017"),
            "exp07_ou_split": e1.get("exp07_ou_split"),
            "ronatas2026_full_sec19_1": sec19_by_char.get(ch),
            "exp08_26_proposals": rt26,
            "scout_9_additions": s9,
            "peng2023": peng_by_char.get(ch),
            "bai2025": bai_by_char.get(ch),
            "tamirilaga2025": tami_by_char.get(ch),
            "qiu2025": qiu_by_char.get(ch),
            "u18c99_parser_fix": bug_by_char.get(ch),
            "contextual_glosses": ctx_by_char.get(ch),
            "babelstone_calendar": cal,
            "ligature_notes": e1.get("ligature_notes"),
            "exp12_crosstest_verdict": exp12_by_char.get(ch),
            "exp14_blind_validation": exp14_by_char.get(ch),
            "refined_harmony_4way": e1.get("refined_harmony_4way"),
            "consensus_reading_for_display": cons,
        }

    return {
        "schema_version": "lexicon_multilayer_v2",
        "description": (
            "Non-destructive multi-layer Khitan Small Script lexicon v2 merging Kane (2009), "
            "Otake (2017), EXP07 /ö,ü/ split, full 390-sign Róna-Tas (2026) Sec. 19.1 crosswalk, "
            "EXP08 26 proposals, Scout's 9 newly resolved signs, 2023-2025 journal updates "
            "(Peng 2023, Bai 2025, Tamirilaga 2025, Qiu 2025), U+18C99 parser fix, contextual glosses, "
            "EXP12 blind cross-test verdicts, and EXP14 Gao Shi blind validation."
        ),
        "summary": {
            "n_total_signs": len(entries_v2),
            "n_otake2017": sum(1 for e in entries_v2.values() if e["otake2017"]),
            "n_exp07_ou_split": sum(1 for e in entries_v2.values() if e["exp07_ou_split"]),
            "n_ronatas2026_full_sec19_1": len(sec19_by_char),
            "n_exp08_26_proposals": sum(1 for e in entries_v2.values() if e["exp08_26_proposals"]),
            "n_scout_9_additions": len(scout9_by_char),
            "n_peng2023": len(peng_by_char),
            "n_bai2025": len(bai_by_char),
            "n_tamirilaga2025": len(tami_by_char),
            "n_qiu2025": len(qiu_by_char),
            "n_u18c99_parser_fix": len(bug_by_char),
            "n_contextual_glosses": len(ctx_by_char),
            "n_exp12_crosstest_verdict": len(exp12_by_char),
            "n_exp14_blind_validation": len(exp14_by_char),
            "consensus_tier_counts": dict(tier_counts),
        },
        "entries": entries_v2,
    }


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------
def main() -> None:
    rng_py = random.Random(SEED)
    rng_np = np.random.default_rng(SEED)

    corpus_v3 = json.loads((PROC_DIR / "corpus_v3_expanded.json").read_text(encoding="utf-8"))
    splits_v2 = json.loads((PROC_DIR / "splits_v2.json").read_text(encoding="utf-8"))
    kane_lex = json.loads((PROC_DIR / "kane2009_lexicon.json").read_text(encoding="utf-8"))
    ml_v1 = json.loads((PROC_DIR / "lexicon_multilayer.json").read_text(encoding="utf-8"))
    scout = json.loads((PROC_DIR / "scout_literature_additions.json").read_text(encoding="utf-8"))
    comp_lex = json.loads((PROC_DIR / "comparanda_lexicons.json").read_text(encoding="utf-8"))
    exp04_metrics = json.loads((ROOT / "experiments" / "exp04_anchored_solver_calibration" / "metrics.json").read_text(encoding="utf-8"))
    exp12_metrics = json.loads((ROOT / "experiments" / "exp12_ronatas2026_blind_crosstest" / "metrics.json").read_text(encoding="utf-8"))

    # Compile Liao Chinese anchors (same Baxter-Sagart table as EXP03)
    mc_table = load_middle_chinese_lexicon()
    liao_anchors = []
    for zh, gloss, em_syls in LIAO_CHINESE_ANCHORS:
        mc_syls = [mc_table.get(ch, [{}])[0].get("liao_em", "") for ch in zh]
        targets = sorted(set(x for x in [phonetic_norm("".join(mc_syls)), phonetic_norm("".join(em_syls))] if len(x) >= 3))
        liao_anchors.append({"zh": zh, "gloss": gloss, "targets_norm": targets})

    # Comparative cognate indices (size-matched Basque & Finnish negative controls)
    mong_wts = build_mongolic_lexicon(comp_lex)
    idx_mong = FastCognateIndex(mong_wts, "MiddleMongolian+Dagur")
    idx_basq = FastCognateIndex(build_matched_size_control(comp_lex["basque_ctrl_freq"], idx_mong.n_forms, rng_np), "Basque")
    idx_finn = FastCognateIndex(build_matched_size_control(comp_lex["finnish_ctrl_freq"], idx_mong.n_forms, rng_np), "Finnish")
    gloss_lut = build_gloss_lookup(comp_lex)

    # Extract strictly separated splits (ZERO access to Gao during training!)
    vec_docs = splits_v2["explore_v2_vector"]["docs"]
    full_docs = splits_v2["explore_v2_full"]["docs"]
    gao_docs = splits_v2["blind_test_v2"]["docs"]
    assert not (set(full_docs) & set(gao_docs)), "DATA LEAKAGE: Gao in explore_v2_full!"

    vec_blocks, vec_recs = get_doc_blocks_and_clean_pairs(corpus_v3, vec_docs)
    full_blocks, full_recs = get_doc_blocks_and_clean_pairs(corpus_v3, full_docs)
    gao_blocks, gao_recs = get_doc_blocks_and_clean_pairs(corpus_v3, gao_docs)

    # Fit structural & 4-class /ö,ü/ models strictly on explore splits
    struct_vec = fit_structural_model(vec_blocks, kane_lex, min_freq=3)
    struct_full = fit_structural_model(full_blocks, kane_lex, min_freq=3)
    hfb_vec = fit_hfb_ou_split(vec_blocks, kane_lex, rng_py)
    hfb_full = fit_hfb_ou_split(full_blocks, kane_lex, rng_py)

    # Build Multimodal Solver v2 on BOTH explore_v2_vector and explore_v2_full
    solver_vec = MultimodalSolverV2("explore_v2_vector", vec_blocks, vec_recs, kane_lex, hfb_vec, idx_mong, idx_basq, idx_finn, liao_anchors)
    solver_full = MultimodalSolverV2("explore_v2_full", full_blocks, full_recs, kane_lex, hfb_full, idx_mong, idx_basq, idx_finn, liao_anchors)

    # ------------------------------------------------------------------
    # MODULE M1: LOO Calibration vs EXP04 v1
    # ------------------------------------------------------------------
    m1_vec_f5_v2 = solver_vec.run_loo_evaluation(5, "mongolic", use_v2=True)
    m1_vec_f10_v2 = solver_vec.run_loo_evaluation(10, "mongolic", use_v2=True)
    m1_full_f5_v2 = solver_full.run_loo_evaluation(5, "mongolic", use_v2=True)
    m1_full_f10_v2 = solver_full.run_loo_evaluation(10, "mongolic", use_v2=True)
    m1_full_f5_v1recipe = solver_full.run_loo_evaluation(5, "mongolic", use_v2=False)
    m1_full_f5_basq = solver_full.run_loo_evaluation(5, "basque", use_v2=True)
    m1_full_f5_finn = solver_full.run_loo_evaluation(5, "finnish", use_v2=True)

    # 1,000-permutation null for True SeqGain on explore_v2_full (freq >= 5, frames >= 3)
    f5_targets = [g for g in solver_full.known_phono if solver_full.freq[g] >= 5]
    sg_cache_t: dict[str, dict[str, float]] = {}
    t_with_f3 = []
    for g in f5_targets:
        fr = solver_full.get_anchored_frames(g)
        if len(fr) >= 3:
            t_with_f3.append((g, fr))
    obs_true_sg = m1_full_f5_v2["true_mong_mean_seqgain"]
    # Fast shuffled-label null across the t_with_f3 targets (permuting true readings among these targets!)
    true_rds = [solver_full.real_rmap[g] for g, _ in t_with_f3]
    # Precompute word scores for (target, reading) only when sampled? Better: precompute per-frame score map for unique readings in true_rds (~150 readings)
    uniq_rds = sorted(set(true_rds))
    sg_mat = np.zeros((len(t_with_f3), len(uniq_rds)), dtype=float)
    r_to_j = {r: j for j, r in enumerate(uniq_rds)}
    for i, (g, _) in enumerate(t_with_f3):
        sg_g = solver_full._base_cache[g]["sg_m"]
        for j, r in enumerate(uniq_rds):
            sg_mat[i, j] = sg_g[r]
    true_j = np.array([r_to_j[r] for r in true_rds], dtype=int)
    null_sg_shuf = []
    for _ in range(N_PERM):
        perm_j = rng_np.permutation(true_j)
        null_sg_shuf.append(float(np.mean(sg_mat[np.arange(len(t_with_f3)), perm_j])))
    p_sg_shuf = (1 + sum(1 for v in null_sg_shuf if v >= obs_true_sg)) / (N_PERM + 1)

    m1_results = {
        "exp04_v1_reference_freq5": exp04_metrics["ablation_loo_freq5"]["full_hybrid_mongolic"],
        "exp04_v1_reference_freq10": exp04_metrics["full_hybrid_loo_freq10"],
        "v2_explore_vector_freq5": m1_vec_f5_v2,
        "v2_explore_vector_freq10": m1_vec_f10_v2,
        "v2_explore_full_freq5": m1_full_f5_v2,
        "v2_explore_full_freq10": m1_full_f10_v2,
        "v1_recipe_on_explore_full_freq5": m1_full_f5_v1recipe,
        "v2_explore_full_freq5_basque_ctrl": m1_full_f5_basq,
        "v2_explore_full_freq5_finnish_ctrl": m1_full_f5_finn,
        "true_seqgain_1000perm_null": {
            "n_targets_ge3_frames": len(t_with_f3),
            "observed_mong_seqgain": obs_true_sg,
            "null_shuffled_mean": round(float(np.mean(null_sg_shuf)), 4),
            "null_shuffled_std": round(float(np.std(null_sg_shuf)), 4),
            "perm_p": round(p_sg_shuf, 4),
        },
    }

    # ------------------------------------------------------------------
    # MODULE M2: Fresh Zero-Leakage Blind Validation on Yelü Han Gaoshi (1078 CE)
    # ------------------------------------------------------------------
    m2_core = run_blind_gao_validation(gao_blocks, kane_lex, struct_full, struct_vec, hfb_full, hfb_vec, rng_py)

    # B4: Scout's 9 Newly Resolved Signs + EXP12's 5 Conflicts on Expanded Corpus
    scout9_specs = []
    for item in scout["newly_resolved_from_40_queue"]:
        prop = item["proposal"]
        ph = item.get("phonology") or {}
        norm_r = None
        if ph.get("syllable_type"):
            first_alt = re.split(r"[~/ ]", prop)[0]
            norm_r = normalize_kane_reading(strip_digits(first_alt))
        scout9_specs.append({
            "char": item["char"],
            "codepoint": item["codepoint"],
            "proposal": prop,
            "category": item["category"],
            "norm_reading": norm_r,
            "source": item["source"],
        })

    conflict5_specs = [
        {"char": "\U00018B50", "codepoint": "U+18B50", "proposal": "ETERNAL", "norm_reading": None, "exp12_issue": "Pure gloss vs EXP01/EXP06 phonogram p_logo=0.24/0.16"},
        {"char": "\U00018CA7", "codepoint": "U+18CA7", "proposal": "dalu (vs CWJ dol)", "norm_reading": "dalu", "exp12_issue": "SEVEN confirmed, but 0/3 back_a harmony (front -en/-er/-de)"},
        {"char": "\U00018BC4", "codepoint": "U+18BC4", "proposal": "na2", "norm_reading": "na", "exp12_issue": "0/2 harmony & 0/2 (C)V->VC overlap (front ei/er)"},
        {"char": "\U00018C0C", "codepoint": "U+18C0C", "proposal": "de2", "norm_reading": "de", "exp12_issue": "0/11 front harmony (9 back_ou, 2 back_a)"},
        {"char": "\U00018C7D", "codepoint": "U+18C7D", "proposal": "che", "norm_reading": "che", "exp12_issue": "0/2 (C)V->VC overlap in [che].a.ar"},
    ]

    b4_scout9 = evaluate_specific_proposals_expanded(scout9_specs, corpus_v3, splits_v2, kane_lex, struct_full, solver_full, hfb_full, gloss_lut)
    b4_conflicts = evaluate_specific_proposals_expanded(conflict5_specs, corpus_v3, splits_v2, kane_lex, struct_full, solver_full, hfb_full, gloss_lut)
    m2_results = {
        **m2_core,
        "b4_scout9_newly_resolved_expanded": b4_scout9,
        "b4_exp12_5_conflicts_expanded": b4_conflicts,
    }

    # ------------------------------------------------------------------
    # MODULE M3: Full Evidence Dossiers for Remaining Unresolved Frontier (+ U+18C69)
    # ------------------------------------------------------------------
    rt26_chars = {ch for ch, e in ml_v1["entries"].items() if e.get("ronatas2026")}
    scout9_chars = {item["char"] for item in scout["newly_resolved_from_40_queue"]}
    lig_chars = {"\U00018CD1"}
    resolved_excl = rt26_chars | (scout9_chars - {"\U00018C69"}) | lig_chars

    all_v3_chars = set(solver_full.freq.keys()) | set(g for b in gao_blocks for g in b)
    target_chars = [
        ch for ch in all_v3_chars
        if kane_lex.get(ch, {}).get("category") == "undeciphered" and ch not in resolved_excl
    ]
    target_chars.sort(key=lambda ch: (-(solver_full.freq[ch] + sum(b.count(ch) for b in gao_blocks)), ord(ch)))

    scout_notes_by_cp = {x["codepoint"]: x for x in scout.get("contextual_and_variant_notes_remaining", [])}
    m3_dossiers = build_frontier_dossiers(
        target_chars, corpus_v3, splits_v2, kane_lex, struct_full, solver_full, hfb_full, scout_notes_by_cp, gloss_lut, rng_py
    )

    # ------------------------------------------------------------------
    # Build data/processed/lexicon_multilayer_v2.json
    # ------------------------------------------------------------------
    ml_v2 = build_lexicon_multilayer_v2(ml_v1, scout, exp12_metrics, b4_scout9, b4_conflicts, m3_dossiers)
    (PROC_DIR / "lexicon_multilayer_v2.json").write_text(
        json.dumps(ml_v2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Save metrics.json and evidence_dossiers.json
    metrics = {
        "experiment": "exp14_multimodal_decipherment_v2",
        "seed": SEED,
        "n_perm": N_PERM,
        "corpus_splits": {
            "explore_v2_vector": splits_v2["explore_v2_vector"],
            "explore_v2_full": splits_v2["explore_v2_full"],
            "blind_test_v2": splits_v2["blind_test_v2"],
        },
        "lexicon_multilayer_v2_summary": ml_v2["summary"],
        "m1_loo_calibration_v2_vs_v1": m1_results,
        "m2_blind_gao_validation": m2_results,
        "m3_frontier_summary": {
            "n_total_unresolved_v3_evaluated": len(target_chars),
            "n_detailed_dossiers": m3_dossiers["n_detailed_dossiers"],
            "n_compact_low_freq": m3_dossiers["n_compact_low_freq"],
            "verdict_counts": m3_dossiers["verdict_counts"],
            "top_dossiers_overview": [
                {
                    "codepoint": d["codepoint"],
                    "kane_no": d["kane_no"],
                    "freq_exp": d["freq_explore_v2"],
                    "freq_gao": d["freq_blind_gao"],
                    "class": d["structural"]["predicted_class"],
                    "p_logo": d["structural"]["p_logo_explore"],
                    "pred_h4": d["solver_v2"]["pred_harmony_4way"] if d["solver_v2"] else None,
                    "top1": d["solver_v2"]["top5_candidates"][0]["reading"] if (d["solver_v2"] and d["solver_v2"]["top5_candidates"]) else None,
                    "verdict": d["verdict"],
                }
                for d in m3_dossiers["dossiers"]
            ],
        },
    }
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EXP_DIR / "evidence_dossiers.json").write_text(json.dumps(m3_dossiers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------
    # Publication-Grade 4-Panel Breakthrough Figure
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.8), dpi=160)
    fig.suptitle(
        "EXP14: Multimodal Solver v2 (LOO vs v1), Zero-Leakage Blind Validation on Yelü Han Gaoshi (1078 CE), & Unresolved Frontier",
        fontsize=12.8,
        fontweight="bold",
    )

    # Panel A: M1 LOO Calibration — EXP04 v1 vs EXP14 v2 (explore_v2_vector & explore_v2_full, freq >= 5)
    ax = axes[0, 0]
    m_keys = ["exact_top1", "exact_top3", "mrr_top10", "primary_vowel_top1", "syllable_shape_top1", "harmony_3way_top1"]
    m_lbls = ["Exact\nTop-1", "Exact\nTop-3", "MRR\n@10", "Primary\nVowel", "Syllable\nShape", "3-Way\nHarmony"]
    v1_vals = [m1_results["exp04_v1_reference_freq5"][k] for k in m_keys]
    v2_vec_vals = [m1_vec_f5_v2[k] for k in m_keys]
    v2_full_vals = [m1_full_f5_v2[k] for k in m_keys]
    x_a = np.arange(len(m_keys))
    w = 0.26
    ax.bar(x_a - w, v1_vals, width=w, color="#7f7f7f", edgecolor="black", linewidth=0.5, label=f"EXP04 v1 (n={m1_results['exp04_v1_reference_freq5']['n_eval']})")
    ax.bar(x_a, v2_vec_vals, width=w, color="#1f77b4", edgecolor="black", linewidth=0.5, label=f"EXP14 v2 Vector-8 (n={m1_vec_f5_v2['n_eval']})")
    ax.bar(x_a + w, v2_full_vals, width=w, color="#2ca02c", edgecolor="black", linewidth=0.5, label=f"EXP14 v2 Full-10 (n={m1_full_f5_v2['n_eval']})")
    for i in range(len(m_keys)):
        ax.text(x_a[i] - w, v1_vals[i] + 0.012, f"{v1_vals[i]:.2f}", ha="center", fontsize=6.8)
        ax.text(x_a[i] + w, v2_full_vals[i] + 0.012, f"{v2_full_vals[i]:.2f}", ha="center", fontsize=6.8, fontweight="bold")
    ax.set_xticks(x_a)
    ax.set_xticklabels(m_lbls, fontsize=8.5)
    ax.set_ylabel("Strict LOO Accuracy / MRR")
    ax.set_ylim(0, 0.85)
    ax.set_title("A. Strict LOO Calibration (freq ≥ 5): EXP04 v1 vs EXP14 Multimodal v2")
    ax.legend(frameon=False, fontsize=7.8, loc="upper left")

    # Panel B: Blind Validation on Gao Shi (1078 CE) — /ö,ü/ vs /o,u/ H_fb Replication
    ax = axes[0, 1]
    b2f = m2_core["b2_ou_split_gao"]["trained_on_explore_v2_full"]
    pts = b2f["ou_scatter_points"]
    xt = [p["H_fb_train"] for p in pts]
    xg = [p["H_fb_gao"] for p in pts]
    cols_b = ["#d62728" if v > 0.35 else ("#1f77b4" if v < -0.35 else "#888888") for v in xt]
    ax.scatter(xt, xg, c=cols_b, s=55, edgecolors="black", linewidths=0.7, alpha=0.88, zorder=3)
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.8)
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.8)
    for p in pts:
        if abs(p["H_fb_train"]) >= 0.7 or abs(p["H_fb_gao"]) >= 1.2:
            ax.annotate(p["reading"], (p["H_fb_train"], p["H_fb_gao"]), xytext=(4, 3), textcoords="offset points", fontsize=7.5)
    c2 = b2f["ou_gao_n_fb_ge_2"]
    ax.set_xlabel("Frozen explore_v2_full H_fb (log-odds front_e vs back_a)")
    ax.set_ylabel("Unseen Gao Shi (1078 CE) H_fb")
    ax.set_title(
        f"B. Fresh Blind /ö,ü/ Replication on Gao Shi (n={c2.get('n',0)}, ρ={c2.get('spearman_rho',0):.3f}, "
        f"p={c2.get('spearman_p_perm',1):.4f}; MI ×{b2f['h2_mi_gain_factor']})"
    )

    # Panel C: Fresh Blind Validation on Gao Shi — Directional (C)V -> VC Overlap & Structural AUC
    ax = axes[1, 0]
    b3 = m2_core["b3_vowel_overlap_gao"]
    cats_c = ["(C)V→VC\nAdjacent", "VC→(C)V\nReverse", "Other\nAdjacent", "Non-Adj\nBlock", "Perm\nNull"]
    rates_c = [
        b3["cv_to_vc_adjacent"]["exact_vowel_match"],
        b3["vc_to_cv_reverse"]["exact_vowel_match"],
        b3["other_adjacent"]["exact_vowel_match"],
        b3["non_adjacent_within_block"]["exact_vowel_match"],
        b3["cv_to_vc_adjacent"]["null_exact_vowel_match"],
    ]
    colors_c = ["#2ca02c", "#ff7f0e", "#1f77b4", "#9467bd", "#999999"]
    bars_c = ax.bar(cats_c, rates_c, color=colors_c, edgecolor="black", linewidth=0.6)
    for bar, val in zip(bars_c, rates_c):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.015, f"{val*100:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
    b1_f2 = m2_core["b1_structural_gao"]["trained_on_explore_v2_full"]["gao_freq_ge_2"]
    ax.set_ylabel("Exact Primary-Vowel Identity Rate")
    ax.set_ylim(0, 0.72)
    ax.set_title(
        f"C. Unseen Gao Shi (C)V→VC Law (z={b3['cv_to_vc_adjacent']['z_exact_vowel']:.2f}, "
        f"p={b3['cv_to_vc_adjacent']['perm_p_exact_vowel']:.4f}) | B1 AUC={b1_f2['blind_roc_auc']:.3f}"
    )

    # Panel D: Top Unresolved Frontier Targets (Frequency Growth ws8 -> v3 & Verdict)
    ax = axes[1, 1]
    top_d = m3_dossiers["dossiers"][:14]
    y_d = np.arange(len(top_d))[::-1]
    v_cols = {
        "BLIND_VALIDATED_READING": "#2ca02c",
        "BLIND_VALIDATED_FEATURES_OR_GLOSS": "#1f77b4",
        "EXPANDED_CORPUS_STRUCTURAL_PROFILE": "#ff7f0e",
        "HYPOTHESIS_ONLY": "#9467bd",
        "INSUFFICIENT_DATA": "#999999",
    }
    f_exps = [d["freq_explore_v2"] for d in top_d]
    f_gaos = [d["freq_blind_gao"] for d in top_d]
    d_cols = [v_cols[d["verdict"]] for d in top_d]
    d_lbls = [
        f"{d['codepoint']} (#{d['kane_no'] or '-'}) {'LOGO' if d['structural']['predicted_class']=='LIKELY_LOGOGRAM' else 'PHON'}"
        for d in top_d
    ]
    ax.barh(y_d, f_exps, color=d_cols, edgecolor="black", linewidth=0.5, alpha=0.88, label="explore_v2_full tokens")
    ax.barh(y_d, f_gaos, left=f_exps, color="#d62728", edgecolor="black", linewidth=0.5, hatch="//", label="Blind Gao tokens")
    ax.set_yticks(y_d)
    ax.set_yticklabels(d_lbls, fontsize=7.6)
    ax.set_xlabel("Attested Corpus Tokens (explore_v2_full + blind Gao)")
    ax.set_title("D. Top 14 Unresolved Frontier Dossiers (Color = EXP14 Verdict)")
    for yv, fe, fg, d in zip(y_d, f_exps, f_gaos, top_d):
        tag = "GAO-VAL" if d["verdict"] == "BLIND_VALIDATED_FEATURES_OR_GLOSS" else ("PROF" if d["verdict"] == "EXPANDED_CORPUS_STRUCTURAL_PROFILE" else "HYP")
        ax.text(fe + fg + 0.4, yv, f"{fe+fg} [{tag}]", va="center", fontsize=7.2)
    ax.set_xlim(0, max(fe + fg for fe, fg in zip(f_exps, f_gaos)) * 1.28)
    ax.legend(frameon=False, fontsize=7.8, loc="lower right")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(EXP_DIR / "exp14_multimodal_v2_breakthrough.png", dpi=160)
    plt.close()

    # ------------------------------------------------------------------
    # Write Comprehensive notes.md
    # ------------------------------------------------------------------
    b1_f2 = m2_core["b1_structural_gao"]["trained_on_explore_v2_full"]["gao_freq_ge_2"]
    b1_f3 = m2_core["b1_structural_gao"]["trained_on_explore_v2_full"]["gao_freq_ge_3"]
    b2_f = m2_core["b2_ou_split_gao"]["trained_on_explore_v2_full"]
    b2_v = m2_core["b2_ou_split_gao"]["trained_on_explore_v2_vector"]
    b3_cv = m2_core["b3_vowel_overlap_gao"]["cv_to_vc_adjacent"]

    notes = [
        "# Experiment 14: Multimodal Hybrid Decipherment Solver v2 & Fresh Zero-Leakage Blind Validation on Yelü (Han) Gaoshi (1078 CE)",
        "",
        "## 1. Non-Destructive Multi-Layer Lexicon v2 (`data/processed/lexicon_multilayer_v2.json`)",
        f"- Total signs indexed: **{ml_v2['summary']['n_total_signs']}** (exact key parity with `kane2009_lexicon.json`, untouched).",
        f"- Preserves distinct layers: `kane2009`, `otake2017` ({ml_v2['summary']['n_otake2017']}), `exp07_ou_split` ({ml_v2['summary']['n_exp07_ou_split']}), `ronatas2026_full_sec19_1` ({ml_v2['summary']['n_ronatas2026_full_sec19_1']}), `exp08_26_proposals` ({ml_v2['summary']['n_exp08_26_proposals']}), `scout_9_additions` ({ml_v2['summary']['n_scout_9_additions']}), `peng2023` ({ml_v2['summary']['n_peng2023']}), `bai2025` ({ml_v2['summary']['n_bai2025']}), `tamirilaga2025` ({ml_v2['summary']['n_tamirilaga2025']}), `qiu2025` ({ml_v2['summary']['n_qiu2025']}), `u18c99_parser_fix` (1: `附4`), `contextual_glosses` ({ml_v2['summary']['n_contextual_glosses']}), `exp12_crosstest_verdict` ({ml_v2['summary']['n_exp12_crosstest_verdict']}), `exp14_blind_validation` ({ml_v2['summary']['n_exp14_blind_validation']}).",
        "",
        "## 2. Module M1: Strict LOO Calibration — EXP04 v1 vs EXP14 Multimodal Solver v2",
        "| Model & Split | N | Exact Top-1 | Exact Top-3 | MRR@10 | 4-Way VH | 3-Way VH | Primary Vowel | Syllable Shape | Coda Class | True MongSG (vs Basq / Finn) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        f"| EXP04 v1 (legacy explore, f≥5) | {m1_results['exp04_v1_reference_freq5']['n_eval']} | {m1_results['exp04_v1_reference_freq5']['exact_top1']:.4f} | {m1_results['exp04_v1_reference_freq5']['exact_top3']:.4f} | {m1_results['exp04_v1_reference_freq5']['mrr_top10']:.4f} | - | {m1_results['exp04_v1_reference_freq5']['harmony_3way_top1']:.4f} | {m1_results['exp04_v1_reference_freq5']['primary_vowel_top1']:.4f} | {m1_results['exp04_v1_reference_freq5']['syllable_shape_top1']:.4f} | {m1_results['exp04_v1_reference_freq5']['coda_class_top1']:.4f} | {m1_results['exp04_v1_reference_freq5']['true_reading_mean_seqgain']:+.4f} (+0.0351 / +0.0251) |",
        f"| EXP14 v2 Vector-8 (`explore_v2_vector`, f≥5) | {m1_vec_f5_v2['n_eval']} | {m1_vec_f5_v2['exact_top1']:.4f} | {m1_vec_f5_v2['exact_top3']:.4f} | {m1_vec_f5_v2['mrr_top10']:.4f} | {m1_vec_f5_v2['harmony_4way_posterior_acc']:.4f} | {m1_vec_f5_v2['harmony_3way_top1']:.4f} | {m1_vec_f5_v2['primary_vowel_top1']:.4f} | {m1_vec_f5_v2['syllable_shape_top1']:.4f} | {m1_vec_f5_v2['coda_class_top1']:.4f} | {m1_vec_f5_v2['true_mong_mean_seqgain']:+.4f} ({m1_vec_f5_v2['true_basq_mean_seqgain']:+.4f} / {m1_vec_f5_v2['true_finn_mean_seqgain']:+.4f}) |",
        f"| EXP14 v2 Full-10 (`explore_v2_full`, f≥5) | {m1_full_f5_v2['n_eval']} | **{m1_full_f5_v2['exact_top1']:.4f}** | **{m1_full_f5_v2['exact_top3']:.4f}** | **{m1_full_f5_v2['mrr_top10']:.4f}** | **{m1_full_f5_v2['harmony_4way_posterior_acc']:.4f}** | **{m1_full_f5_v2['harmony_3way_top1']:.4f}** | **{m1_full_f5_v2['primary_vowel_top1']:.4f}** | **{m1_full_f5_v2['syllable_shape_top1']:.4f}** | **{m1_full_f5_v2['coda_class_top1']:.4f}** | **{m1_full_f5_v2['true_mong_mean_seqgain']:+.4f}** ({m1_full_f5_v2['true_basq_mean_seqgain']:+.4f} / {m1_full_f5_v2['true_finn_mean_seqgain']:+.4f}; p_shuf={p_sg_shuf:.4f}) |",
        f"| EXP14 v2 Full-10 (`explore_v2_full`, f≥10) | {m1_full_f10_v2['n_eval']} | **{m1_full_f10_v2['exact_top1']:.4f}** | **{m1_full_f10_v2['exact_top3']:.4f}** | **{m1_full_f10_v2['mrr_top10']:.4f}** | **{m1_full_f10_v2['harmony_4way_posterior_acc']:.4f}** | **{m1_full_f10_v2['harmony_3way_top1']:.4f}** | **{m1_full_f10_v2['primary_vowel_top1']:.4f}** | **{m1_full_f10_v2['syllable_shape_top1']:.4f}** | **{m1_full_f10_v2['coda_class_top1']:.4f}** | **{m1_full_f10_v2['true_mong_mean_seqgain']:+.4f}** (p_vs_basq={m1_full_f10_v2['p_mong_gt_basq']:.5f}, p_vs_finn={m1_full_f10_v2['p_mong_gt_finn']:.5f}) |",
        f"| Ablation: v1 recipe on `explore_v2_full` (f≥5) | {m1_full_f5_v1recipe['n_eval']} | {m1_full_f5_v1recipe['exact_top1']:.4f} | {m1_full_f5_v1recipe['exact_top3']:.4f} | {m1_full_f5_v1recipe['mrr_top10']:.4f} | {m1_full_f5_v1recipe['harmony_4way_posterior_acc']:.4f} | {m1_full_f5_v1recipe['harmony_3way_top1']:.4f} | {m1_full_f5_v1recipe['primary_vowel_top1']:.4f} | {m1_full_f5_v1recipe['syllable_shape_top1']:.4f} | {m1_full_f5_v1recipe['coda_class_top1']:.4f} | {m1_full_f5_v1recipe['true_mong_mean_seqgain']:+.4f} |",
        "",
        "## 3. Module M2: Fresh Zero-Leakage Blind Validation on *Epitaph of Yelü Han Gaoshi* (1078 CE, 744 blocks / 1,715 graphemes)",
        f"- **B1 (Structural Logogram/Phonogram Classifier on Gao):**",
        f"  - `gao_freq >= 2` (n={b1_f2['n_signs']}, {b1_f2['n_logograms']} logo / {b1_f2['n_phonograms']} phono): **ROC-AUC = {b1_f2['blind_roc_auc']:.4f}**, F1 = {b1_f2['blind_f1_t05']:.4f}, **`perm_p = {b1_f2['perm_p']:.4f}`**.",
        f"  - `gao_freq >= 3` (n={b1_f3['n_signs']}, {b1_f3['n_logograms']} logo / {b1_f3['n_phonograms']} phono): **ROC-AUC = {b1_f3['blind_roc_auc']:.4f}**, F1 = {b1_f3['blind_f1_t05']:.4f}, **`perm_p = {b1_f3['perm_p']:.4f}`**.",
        f"- **B2 (`/ö,ü/` vs `/o,u/` Polarity $H_{{\\text{{fb}}}}$ Replication on Gao):**",
        f"  - Trained on `explore_v2_full` (`gao_n_fb >= 2`, n={b2_f['ou_gao_n_fb_ge_2'].get('n')}): **Spearman $\\rho$ = {b2_f['ou_gao_n_fb_ge_2'].get('spearman_rho')}**, **`perm_p = {b2_f['ou_gao_n_fb_ge_2'].get('spearman_p_perm')}`**, strong sign agreement = **{b2_f['ou_gao_n_fb_ge_2'].get('strong_sign_hits')}/{b2_f['ou_gao_n_fb_ge_2'].get('n_strong')} ({b2_f['ou_gao_n_fb_ge_2'].get('strong_sign_rate')})**.",
        f"  - Trained on `explore_v2_vector` (`gao_n_fb >= 2`, n={b2_v['ou_gao_n_fb_ge_2'].get('n')}): **Spearman $\\rho$ = {b2_v['ou_gao_n_fb_ge_2'].get('spearman_rho')}**, **`perm_p = {b2_v['ou_gao_n_fb_ge_2'].get('spearman_p_perm')}`**.",
        f"  - **Gao 2-way Harmony MI Jump:** `{b2_f['gao_harmony_mi_kane_original']['h2_mi_bits']:.4f} -> {b2_f['gao_harmony_mi_refined_4way']['h2_mi_bits']:.4f} bits` (**`{b2_f['h2_mi_gain_factor']}×`**!); 4-way MI `{b2_f['gao_harmony_mi_kane_original']['h4_mi_bits']:.4f} -> {b2_f['gao_harmony_mi_refined_4way']['h4_mi_bits']:.4f} bits` (**`{b2_f['h4_mi_gain_factor']}×`**!).",
        f"- **B3 (Directional `(C)V → VC` Vowel-Overlapping Law on Gao):**",
        f"  - Adjacent `(C)V → VC` (n={b3_cv['n']}, non-i={b3_cv['n_non_i']}): exact vowel match = **{b3_cv['exact_vowel_match']:.4f}** (non-i **{b3_cv['exact_vowel_match_non_i']:.4f}**), MI = **{b3_cv['mi_vowel_bits']:.4f} bits**, vs null {b3_cv['null_exact_vowel_match']:.4f} (**`z = {b3_cv['z_exact_vowel']}`, `perm_p = {b3_cv['perm_p_exact_vowel']:.4f}`**).",
        f"  - Reverse `VC → (C)V`: {m2_core['b3_vowel_overlap_gao']['vc_to_cv_reverse']['exact_vowel_match']:.4f}; Non-adjacent within-block: {m2_core['b3_vowel_overlap_gao']['non_adjacent_within_block']['exact_vowel_match']:.4f}.",
        "",
        "## 4. Module M2-B4: EXP12's 5 Conflicts & Scout's 9 Newly Resolved Signs on Expanded Corpus",
        "### EXP12's 5 Conflicts Revisited with `DiX`, `Xiang`, and Blind `Gao` Witnesses",
    ]
    for c in b4_conflicts:
        sg = c["expanded_seqgain"]
        sg_s = f"MongSG={sg['mong_sg']:+.3f} (margin={sg['margin_vs_max_ctrl']:+.3f}, frames={sg['n_frames_all11']})" if sg else "no_frames"
        notes.append(
            f"- **{c['codepoint']} (`{c['proposal']}`)**: ws8={c['ws8']['freq']} + OCR={c['ocr_dix_xiang']['freq']} + Gao={c['blind_gao']['freq']} (total=**{c['all11_summary']['freq']}**), "
            f"`p_logo_exp={c['explore_v2_p_logo']}`, `p_init={c['all11_summary']['p_initial']}`, H3={c['all11_summary']['nb_h3']}, H4={c['all11_summary']['nb_h4']}, {sg_s}"
        )

    notes.extend(["", "### Scout's 9 Newly Resolved Signs on Expanded Corpus"])
    for s in b4_scout9:
        sg = s["expanded_seqgain"]
        sg_s = f"MongSG={sg['mong_sg']:+.3f} (margin={sg['margin_vs_max_ctrl']:+.3f})" if sg else "no_frames"
        notes.append(
            f"- **{s['codepoint']} (`{s['proposal']}`)**: ws8={s['ws8']['freq']} + OCR={s['ocr_dix_xiang']['freq']} + Gao={s['blind_gao']['freq']} (total=**{s['all11_summary']['freq']}**), "
            f"`p_logo_exp={s['explore_v2_p_logo']}`, H4={s['all11_summary']['nb_h4']}, {sg_s}"
        )

    notes.extend([
        "",
        f"## 5. Module M3: Unresolved Frontier Evidence Dossiers (`verdict_counts = {m3_dossiers['verdict_counts']}`)",
        "| Unicode | Kane | f(exp/Gao) | Class (`p_logo`) | H4 (`conf`) | Dir Vowel | Top-1 Solver | Verdict |",
        "|---|---|---:|---|---|---|---|---|",
    ])
    for d in m3_dossiers["dossiers"]:
        sv = d["solver_v2"]
        h4_s = f"{sv['pred_harmony_4way']} ({sv['harmony_4way_conf']:.2f})" if sv else "-"
        dv_s = f"{sv['pred_primary_vowel_dir']} (n={sv['n_dir_triggers']})" if sv else "-"
        t1_s = f"`{sv['top5_candidates'][0]['reading']}` (SG={sv['top5_candidates'][0]['mong_sg']:+.2f})" if (sv and sv["top5_candidates"]) else "-"
        notes.append(
            f"| {d['codepoint']} | {d['kane_no'] or '-'} | {d['freq_explore_v2']}/{d['freq_blind_gao']} | "
            f"{d['structural']['predicted_class'] or '-'} ({d['structural']['p_logo_explore']}) | {h4_s} | {dv_s} | {t1_s} | **{d['verdict']}** |"
        )
    notes.append("")
    (EXP_DIR / "notes.md").write_text("\n".join(notes), encoding="utf-8")

    # Console summary
    print("=== EXP14 COMPLETE ===")
    print(f"lexicon_multilayer_v2.json: {ml_v2['summary']}")
    print(f"M1 LOO (f>=5) v1={m1_results['exp04_v1_reference_freq5']['exact_top1']:.4f}/{m1_results['exp04_v1_reference_freq5']['exact_top3']:.4f}/{m1_results['exp04_v1_reference_freq5']['mrr_top10']:.4f} "
          f"-> v2_vec={m1_vec_f5_v2['exact_top1']:.4f}/{m1_vec_f5_v2['exact_top3']:.4f}/{m1_vec_f5_v2['mrr_top10']:.4f} "
          f"-> v2_full={m1_full_f5_v2['exact_top1']:.4f}/{m1_full_f5_v2['exact_top3']:.4f}/{m1_full_f5_v2['mrr_top10']:.4f}")
    print(f"M1 True MongSG (full f>=5): {m1_full_f5_v2['true_mong_mean_seqgain']:+.4f} vs Basq {m1_full_f5_v2['true_basq_mean_seqgain']:+.4f} (p={m1_full_f5_v2['p_mong_gt_basq']:.5f}), Finn {m1_full_f5_v2['true_finn_mean_seqgain']:+.4f} (p={m1_full_f5_v2['p_mong_gt_finn']:.5f}), perm_p_shuf={p_sg_shuf:.4f}")
    print(f"M2-B1 Blind Gao Structural AUC (f>=2 / f>=3): {b1_f2['blind_roc_auc']:.4f} (p={b1_f2['perm_p']:.4f}) / {b1_f3['blind_roc_auc']:.4f} (p={b1_f3['perm_p']:.4f})")
    print(f"M2-B2 Blind Gao /ö,ü/ rho={b2_f['ou_gao_n_fb_ge_2'].get('spearman_rho')} (p={b2_f['ou_gao_n_fb_ge_2'].get('spearman_p_perm')}), H2 MI x{b2_f['h2_mi_gain_factor']}")
    print(f"M2-B3 Blind Gao (C)V->VC exact={b3_cv['exact_vowel_match']:.4f} (non-i={b3_cv['exact_vowel_match_non_i']:.4f}), z={b3_cv['z_exact_vowel']}, p={b3_cv['perm_p_exact_vowel']:.4f}")
    print(f"M3 Frontier verdicts: {m3_dossiers['verdict_counts']}")


if __name__ == "__main__":
    main()
