"""Experiment 17: Liao Shi & Jin Shi Historical Onomasticon Cracking,
Cross-Biography Control Test (Champollion Test), and Direct Onset-Consonant Auditing.

Modules:
  - O1: Strict Gap-Aware Multi-Block Scanning (2-, 3-, 4-block) + 1,000-Permutation
        Reading-Shuffle Null Calibration + Tier C Unlocking Quantification.
  - O2: Strict Cross-Biography Control Test (M x M Champollion Matrix) using
        chronicle-only biography anchors with Row/Column Shuffle + Reading-Shuffle Nulls + BH-FDR.
  - O3: Direct Onset-Consonant Cracking for Unresolved Queue & 5 EXP12/14 Conflict Signs
        (U+18BC4, U+18CA7, U+18B50, U+18C0C, U+18C7D) with Triple Audit:
        (a) Corpus-wide occurrences, (b) EXP07/14 4-class harmony & (C)V->VC constraints,
        (c) 1,000-permutation empirical FPR.

Usage:
  python experiments/exp17_liaoshi_onomasticon_cracking/run.py
  python experiments/exp17_liaoshi_onomasticon_cracking/run.py --corpus data/processed/corpus_v4_scaled.json
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import pathlib
import re
import sys
import time
from collections import Counter, defaultdict
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.khitan_corpus import cp_hex, is_kss
from src.khitan_reader import (
    KhitanReader,
    TIER_A,
    TIER_B,
    TIER_C,
    TIER_D,
    apply_front_rounded_refinement,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"
ONOM_PATH = PROC_DIR / "liao_jin_onomasticon.json"
LEX_PATH = PROC_DIR / "lexicon_multilayer_v2.json"
SEED = 20261213

CONFLICT_CODEPOINTS = {"U+18BC4", "U+18CA7", "U+18B50", "U+18C0C", "U+18C7D"}
CATEGORIES = [
    "OFFICIAL_TITLE",
    "PREFECTURE_TOPONYM",
    "REIGN_ERA_DYNASTY",
    "BIOGRAPHICAL_PERSON_CLAN",
]

# ---------------------------------------------------------------------------
# 1. Liao-Khitan Phonology & Weighted Syllable Similarity Engine
# ---------------------------------------------------------------------------
VOWELS = set("aeiouöü")


def collapse_kss_phonetics(unit_readings: list[str]) -> str:
    """Join KSS phonogram readings while collapsing KSS vowel-overlapping spelling:
    e.g., ['g', 'ie', 'em'] -> 'giem', ['cau', 'ung'] -> 'caung', ['s', 'a', 'an'] -> 'san',
    ['da', 'ai'] -> 'dai', ['lu', 'uh'] -> 'luh', ['t', 'ie', 'en'] -> 'tien'."""
    if not unit_readings:
        return ""
    res = ""
    for part in unit_readings:
        p = re.sub(r"[^a-zöü]", "", part.lower())
        if not p:
            continue
        if not res:
            res = p
            continue
        # Overlap collapse: if res ends with vowel v and p starts with same vowel v (or 2-char vowel overlap)
        if len(res) >= 2 and len(p) >= 2 and res[-2:] == p[:2] and all(c in VOWELS for c in p[:2]):
            res = res + p[2:]
        elif res[-1] in VOWELS and p[0] == res[-1]:
            res = res + p[1:]
        elif res.endswith("au") and p.startswith("u"):
            res = res + p[1:]
        elif res.endswith("eu") and p.startswith("u"):
            res = res + p[1:]
        elif res.endswith("iu") and p.startswith("u"):
            res = res + p[1:]
        elif res.endswith("ie") and p.startswith("e"):
            res = res + p[1:]
        elif res.endswith("ia") and p.startswith("a"):
            res = res + p[1:]
        elif res.endswith("ö") and p.startswith("o"):
            res = res + p[1:]
        elif res.endswith("ü") and p.startswith("u"):
            res = res + p[1:]
        else:
            res = res + p
    # Collapse triple/double identical vowels (except keep 'ii' -> 'i' normalized)
    res = re.sub(r"([aeiouöü])\1+", r"\1", res)
    return res


def is_plausible_cn_syllable_block(collapsed: str, n_units: int) -> bool:
    """Filter out obvious polysyllabic native Khitan stems/inflected words."""
    if not collapsed or n_units > 4 or len(collapsed) > 7:
        return False
    # Count vowel clusters (allow 1 main syllable; rare 2 only if short like 's.ia.ae' or trailing -i)
    v_runs = re.findall(r"[aeiouöüy]+", collapsed)
    if len(v_runs) > 2:
        return False
    if len(v_runs) == 2 and len(collapsed) > 5:
        return False
    return True


def decompose_syl(syl: str) -> tuple[str, str, str, str]:
    """Return (onset_class, onset_str, nucleus_str, coda_class) for Liao-Khitan comparison."""
    s = syl.lower()
    if not s:
        return "ZERO", "", "", "OPEN"

    # Extract onset
    if s.startswith("ng"):
        onset, rest = "ng", s[2:]
        oclass = "VEL_NAS"
    elif s.startswith(("zh", "ch", "sh")):
        onset, rest = s[:2], s[2:]
        oclass = "PAL_SIB"
    elif s.startswith(("ts", "dz")):
        onset, rest = s[:2], s[2:]
        oclass = "ALV_SIB"
    elif s[0] in "zcs":
        onset, rest = s[0], s[1:]
        oclass = "ALV_SIB"
    elif s[0] in "j":
        onset, rest = s[0], s[1:]
        oclass = "PAL_SIB"
    elif s[0] in "pb":
        onset, rest = s[0], s[1:]
        oclass = "LAB_STOP"
    elif s[0] in "fv":
        onset, rest = s[0], s[1:]
        oclass = "LAB_FRIC"
    elif s[0] == "m":
        onset, rest = "m", s[1:]
        oclass = "LAB_NAS"
    elif s[0] in "td":
        onset, rest = s[0], s[1:]
        oclass = "COR_STOP"
    elif s[0] == "n":
        onset, rest = "n", s[1:]
        oclass = "COR_NAS"
    elif s[0] in "lr":
        onset, rest = s[0], s[1:]
        oclass = "LIQ"
    elif s[0] in "kgq":
        onset, rest = s[0], s[1:]
        oclass = "VEL_STOP"
    elif s[0] in "xh":
        onset, rest = s[0], s[1:]
        oclass = "VEL_FRIC"
    elif s[0] in "yw":
        onset, rest = s[0], s[1:]
        oclass = "ZERO"
    elif s[0] in VOWELS:
        onset, rest = "", s
        oclass = "ZERO"
    else:
        onset, rest = s[0], s[1:]
        oclass = "OTH"

    # Extract coda from rest
    if rest.endswith("ng"):
        nuc, cclass = rest[:-2], "NG"
    elif rest.endswith("m"):
        nuc, cclass = rest[:-1], "M"
    elif rest.endswith("n"):
        nuc, cclass = rest[:-1], "N"
    elif rest and rest[-1] in "ptkbdghr":
        nuc, cclass = rest[:-1], "ENT"
    elif rest and rest[-1] == "l":
        nuc, cclass = rest[:-1], "LIQ_C"
    else:
        nuc, cclass = rest, "OPEN"

    # Keep only vowel/glide chars in nucleus
    nuc = re.sub(r"[^aeiouöüyw]", "", nuc)
    return oclass, onset, nuc, cclass


# Strictly documented Liao-Khitan compatible onset class pairs & weights
ONSET_COMPAT: dict[tuple[str, str], float] = {
    ("LAB_STOP", "LAB_FRIC"): 0.85,  # Khitan p- for Liao Chinese f- (pu = 夫/府/奉/駙)
    ("LAB_FRIC", "LAB_STOP"): 0.85,
    ("ALV_SIB", "PAL_SIB"): 0.82,    # Liao sibilant coalescence (s.iang = 將/尚, c.ing = 承, s.ing = 青/興)
    ("PAL_SIB", "ALV_SIB"): 0.82,
    ("VEL_FRIC", "ZERO"): 0.58,      # Liao laryngeal/velar fricative weakening (h-/x- <-> 0)
    ("ZERO", "VEL_FRIC"): 0.58,
    ("VEL_NAS", "ZERO"): 0.68,       # Liao ng- attrition (銀 ngin/yin, 玉 ngü/yü)
    ("ZERO", "VEL_NAS"): 0.68,
    ("VEL_STOP", "VEL_FRIC"): 0.62,  # Liao k/g <-> x/h (校 kiau/hiau, 檢/咸 border)
    ("VEL_FRIC", "VEL_STOP"): 0.62,
    ("VEL_FRIC", "ALV_SIB"): 0.55,   # Northern early palatalization h-/x- before i -> s- (興 hing/sing)
    ("ALV_SIB", "VEL_FRIC"): 0.55,
    ("COR_NAS", "LIQ"): 0.60,        # Liao n- <-> r- (仁 rin/nin, 饒 riau/niau)
    ("LIQ", "COR_NAS"): 0.60,
}

# Precompute compatible onset-class expansion map for inverted indexing
COMPAT_ONSET_NEIGHBORS: dict[str, set[str]] = defaultdict(set)
ALL_OCLASSES = [
    "ZERO", "LAB_STOP", "LAB_FRIC", "LAB_NAS", "COR_STOP", "COR_NAS",
    "LIQ", "ALV_SIB", "PAL_SIB", "VEL_STOP", "VEL_FRIC", "VEL_NAS", "OTH",
]
for oc in ALL_OCLASSES:
    COMPAT_ONSET_NEIGHBORS[oc].add(oc)
for (a, b) in ONSET_COMPAT:
    COMPAT_ONSET_NEIGHBORS[a].add(b)


def _lev_sim(a: str, b: str) -> float:
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if not la or not lb:
        return 0.0
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * lb
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (0 if ca == cb else 1))
        prev = cur
    return 1.0 - prev[lb] / max(la, lb)


_VOICING_TRANS = str.maketrans("bdgqzxh", "ptkcsjj")
# Pre-decomposed syllable tuple: (oc, onset, nuc_raw, nuc_plain, nuc_set, has_fr, coda, vnorm)
SylFeat = tuple[str, str, str, str, frozenset[str], bool, str, str]
_FEAT_CACHE: dict[str, SylFeat] = {}
_SYL_SIM_CACHE: dict[tuple[str, str], float] = {}


def _get_decomp(syl: str) -> tuple[str, str, str, str]:
    f = _get_feat(syl)
    return f[0], f[1], f[2], f[6]


def _get_feat(syl: str) -> SylFeat:
    f = _FEAT_CACHE.get(syl)
    if f is None:
        oc, on, nuc, cc = decompose_syl(syl)
        has_fr = ("ö" in nuc) or ("ü" in nuc)
        nplain = nuc.replace("ö", "o").replace("ü", "u").replace("y", "i").replace("w", "u")
        nset = frozenset(nplain)
        vnorm = syl.replace("ö", "o").replace("ü", "u").translate(_VOICING_TRANS)
        f = (oc, on, nuc, nplain, nset, has_fr, cc, vnorm)
        _FEAT_CACHE[syl] = f
    return f


def _fast_syl_sim_feat(fa: SylFeat, fb: SylFeat, syl_a: str, syl_b: str, min_syl: float = 0.0) -> float:
    """Fast upper-bound short-circuited weighted phonological similarity."""
    if syl_a == syl_b:
        return 1.0
    oc_a, _, na, na_p, sa, a_fr, ca, va_n = fa
    oc_b, _, nb, nb_p, sb, b_fr, cb, vb_n = fb

    if oc_a == oc_b:
        onset_score = 1.0
    else:
        onset_score = ONSET_COMPAT.get((oc_a, oc_b), 0.0)
        if onset_score == 0.0:
            return 0.0

    # Coda score (cheap O(1) check)
    if ca == cb:
        coda_score = 1.0
    elif (ca == "ENT" and cb == "OPEN") or (ca == "OPEN" and cb == "ENT"):
        coda_score = 0.72
    elif (ca == "N" and cb == "NG") or (ca == "NG" and cb == "N"):
        coda_score = 0.60
    elif (ca == "M" and cb == "N") or (ca == "N" and cb == "M"):
        coda_score = 0.50
    elif (ca == "ENT" and cb == "LIQ_C") or (ca == "LIQ_C" and cb == "ENT"):
        coda_score = 0.75
    else:
        coda_score = 0.25

    # Upper-bound prune BEFORE nucleus & Levenshtein!
    base_oc = 0.40 * onset_score + 0.20 * coda_score
    if base_oc + 0.40 < min_syl:
        return 0.0

    # Nucleus score
    if not na and not nb:
        nuc_score = 0.85
    elif not na or not nb:
        if (oc_a in ("ALV_SIB", "PAL_SIB") and oc_b in ("ALV_SIB", "PAL_SIB")) and (na in ("", "i") and nb in ("", "i")):
            nuc_score = 0.85
        else:
            nuc_score = 0.25
    elif na == nb:
        nuc_score = 1.0
    elif na_p == nb_p:
        nuc_score = 0.96 if (a_fr == b_fr) else 0.88
    else:
        inter = sa & sb
        if inter:
            nuc_score = 0.78 if (len(inter) * 2 >= len(sa | sb)) else 0.65
        elif sa <= _ROUND_SET and sb <= _ROUND_SET:
            nuc_score = 0.72
        elif sa <= _FRONT_SET and sb <= _FRONT_SET:
            nuc_score = 0.65
        elif sa <= _LOW_SET and sb <= _LOW_SET:
            nuc_score = 0.40
        else:
            nuc_score = 0.15

    base_ocn = base_oc + 0.25 * nuc_score
    if base_ocn + 0.15 < min_syl:
        return 0.0

    ed = _lev_sim(va_n, vb_n)
    return round(base_ocn + 0.15 * ed, 4)


_ROUND_SET = frozenset("ou")
_FRONT_SET = frozenset("ei")
_LOW_SET = frozenset("aoe")


def liao_syllable_sim(kss_syl: str, liao_syl: str) -> float:
    """Weighted phonological similarity between a collapsed KSS syllable (with EXP07 /ö,ü/)
    and a 10th-12th c. Liao Northern LMC syllable. Returns 0.0..1.0."""
    if not kss_syl or not liao_syl:
        return 0.0
    if kss_syl == liao_syl:
        return 1.0
    key = (kss_syl, liao_syl)
    cached = _SYL_SIM_CACHE.get(key)
    if cached is not None:
        return cached
    score = _fast_syl_sim_feat(_get_feat(kss_syl), _get_feat(liao_syl), kss_syl, liao_syl, 0.0)
    _SYL_SIM_CACHE[key] = score
    return score


def best_variant_sim(kss_syl: str, var_list: list[str]) -> float:
    best = 0.0
    for v in var_list:
        s = liao_syllable_sim(kss_syl, v)
        if s > best:
            best = s
    return best


def benjamini_hochberg(pvals: list[float]) -> list[float]:
    n = len(pvals)
    if n == 0:
        return []
    order = sorted(range(n), key=lambda i: pvals[i])
    q = [0.0] * n
    prev = 1.0
    for rank_rev, idx in enumerate(reversed(order)):
        rank = n - rank_rev
        val = min(prev, pvals[idx] * n / rank)
        q[idx] = round(min(1.0, val), 6)
        prev = val
    return q


# ---------------------------------------------------------------------------
# 2. Ultra-Fast Unique-Syllable Two-Level Inverted Onomasticon Matcher
# ---------------------------------------------------------------------------
class IndexedOnomasticon:
    """Two-level inverted index:
      Level 1: onset_class -> ~35 unique Liao Chinese syllables (compared ONCE per kss_syl!)
      Level 2: (L, pos, cn_syl) -> list of entry_ids having cn_syl as a variant at (L, pos)
    Gives >100x speedup over scanning entry lists, enabling 1,000 full permutations in ~15s."""

    def __init__(self, entries: list[dict[str, Any]]) -> None:
        self.entries = entries
        # Unique Chinese variant syllables grouped by compatible KSS onset class
        cn_syls_by_oc_set: dict[str, set[str]] = defaultdict(set)
        # (L, pos) -> cn_syl -> list of entry_idx
        self.cn_to_entries: dict[tuple[int, int], dict[str, list[int]]] = {}
        for L in (2, 3, 4):
            for pos in range(L):
                self.cn_to_entries[(L, pos)] = defaultdict(list)

        for idx, e in enumerate(entries):
            L = e["length"]
            if L not in (2, 3, 4):
                continue
            for pos, vs in enumerate(e["liao_variants"]):
                seen_v = set()
                for v in vs:
                    if v in seen_v:
                        continue
                    seen_v.add(v)
                    self.cn_to_entries[(L, pos)][v].append(idx)
                    for oc in COMPAT_ONSET_NEIGHBORS[_get_decomp(v)[0]]:
                        cn_syls_by_oc_set[oc].add(v)

        self.cn_syls_by_oc: dict[str, list[tuple[str, SylFeat]]] = {
            oc: [(v, _get_feat(v)) for v in sorted(vs)] for oc, vs in cn_syls_by_oc_set.items()
        }
        self._cn_match_cache: dict[tuple[str, int], list[tuple[str, float]]] = {}
        self._slot_cache: dict[tuple[int, int, int, str], dict[int, float]] = {}

    def _match_cn_syls(self, kss_syl: str, ms_int: int, min_syl: float) -> list[tuple[str, float]]:
        key = (kss_syl, ms_int)
        cached = self._cn_match_cache.get(key)
        if cached is not None:
            return cached
        fa = _get_feat(kss_syl)
        cands = self.cn_syls_by_oc.get(fa[0])
        out: list[tuple[str, float]] = []
        if cands:
            for v, fb in cands:
                sm = _fast_syl_sim_feat(fa, fb, kss_syl, v, min_syl)
                if sm >= min_syl:
                    out.append((v, sm))
        self._cn_match_cache[key] = out
        return out

    def get_slot_matches(self, L: int, pos: int, kss_syl: str, min_syl: float) -> dict[int, float]:
        ms_int = int(round(min_syl * 1000))
        key = (L, pos, ms_int, kss_syl)
        res = self._slot_cache.get(key)
        if res is not None:
            return res
        matched_cns = self._match_cn_syls(kss_syl, ms_int, min_syl)
        out: dict[int, float] = {}
        if matched_cns:
            c2e = self.cn_to_entries[(L, pos)]
            for cn_v, sm in matched_cns:
                eids = c2e.get(cn_v)
                if eids:
                    for ei in eids:
                        prev = out.get(ei)
                        if prev is None or sm > prev:
                            out[ei] = sm
        self._slot_cache[key] = out
        return out

    def clear_perm_caches_if_large(self) -> None:
        if len(self._slot_cache) > 80000:
            self._slot_cache.clear()
        if len(self._cn_match_cache) > 60000:
            self._cn_match_cache.clear()
        if len(_SYL_SIM_CACHE) > 200000:
            _SYL_SIM_CACHE.clear()

    def match_span(
        self,
        kss_syls_full: tuple[str, ...],
        kss_syls_stem_last: tuple[str, ...] | None,
        min_mean: float,
        min_syl: float,
        allowed_indices: set[int] | None = None,
    ) -> tuple[float, int] | None:
        """Find highest-scoring entry matching a length-L KSS syllable tuple via fast dict intersection."""
        L = len(kss_syls_full)
        cands_to_try = (kss_syls_full,) if (kss_syls_stem_last is None or kss_syls_stem_last == kss_syls_full) else (kss_syls_full, kss_syls_stem_last)

        best_score = 0.0
        best_idx = -1
        for syl_tup in cands_to_try:
            maps = [self.get_slot_matches(L, p, syl_tup[p], min_syl) for p in range(L)]
            if any(not m for m in maps):
                continue
            # Intersect starting from smallest dict
            maps_sorted = sorted(maps, key=len)
            common = set(maps_sorted[0].keys())
            if allowed_indices is not None:
                common &= allowed_indices
            for m in maps_sorted[1:]:
                common &= m.keys()
                if not common:
                    break
            if not common:
                continue
            for ei in common:
                mean_s = sum(m[ei] for m in maps) / L
                if mean_s >= min_mean and mean_s > best_score:
                    best_score = mean_s
                    best_idx = ei
        if best_idx >= 0:
            return round(best_score, 4), best_idx
        return None

    def match_span_all(
        self,
        kss_syls_full: tuple[str, ...],
        kss_syls_stem_last: tuple[str, ...] | None,
        min_mean: float,
        min_syl: float,
        allowed_indices: set[int],
    ) -> list[tuple[int, float, tuple[str, ...]]]:
        """Return ALL matching entries in allowed_indices above threshold (for O2 multi-biography scoring)."""
        L = len(kss_syls_full)
        cands_to_try = (kss_syls_full,) if (kss_syls_stem_last is None or kss_syls_stem_last == kss_syls_full) else (kss_syls_full, kss_syls_stem_last)
        best_by_ei: dict[int, tuple[float, tuple[str, ...]]] = {}
        for syl_tup in cands_to_try:
            maps = [self.get_slot_matches(L, p, syl_tup[p], min_syl) for p in range(L)]
            if any(not m for m in maps):
                continue
            maps_sorted = sorted(maps, key=len)
            common = set(maps_sorted[0].keys()) & allowed_indices
            if not common:
                continue
            for m in maps_sorted[1:]:
                common &= m.keys()
                if not common:
                    break
            for ei in common:
                mean_s = sum(m[ei] for m in maps) / L
                if mean_s >= min_mean:
                    prev = best_by_ei.get(ei)
                    if prev is None or mean_s > prev[0]:
                        best_by_ei[ei] = (round(mean_s, 4), syl_tup)
        return [(ei, sc, st) for ei, (sc, st) in best_by_ei.items()]

    def match_masked_anchors(
        self,
        L: int,
        mask_pos: int,
        anc_syls: tuple[str, ...],
        min_mean: float,
        min_syl: float,
    ) -> list[tuple[int, float]]:
        """Return all entries whose L-1 non-masked positions match anc_syls above thresholds (for O3)."""
        anchor_positions = [p for p in range(L) if p != mask_pos]
        maps = [self.get_slot_matches(L, orig_p, anc_syls[k], min_syl) for k, orig_p in enumerate(anchor_positions)]
        if any(not m for m in maps):
            return []
        if len(maps) == 1:
            return [(ei, sm) for ei, sm in maps[0].items() if sm >= min_mean]
        maps_sorted = sorted(maps, key=len)
        common = set(maps_sorted[0].keys())
        for m in maps_sorted[1:]:
            common &= m.keys()
            if not common:
                break
        if not common:
            return []
        n_anc = L - 1
        out = []
        for ei in common:
            ms = sum(m[ei] for m in maps) / n_anc
            if ms >= min_mean:
                out.append((ei, ms))
        return out


# ---------------------------------------------------------------------------
# 3. Corpus Extraction & Baseline Tier C Characterization via KhitanReader
# ---------------------------------------------------------------------------
def extract_corpus_structures(
    corpus: dict[str, Any],
    lex_entries: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Run KhitanReader on all documents to get gap-free spans, baseline tiers,
    phonogram inventory, and exact unresolved/conflict sign occurrences."""
    reader = KhitanReader()
    # Map each known phonogram char -> its EXP07-refined phonetic reading
    phonogram_map: dict[str, str] = {}
    unresolved_chars: set[str] = set()
    conflict_chars: set[str] = set()
    sign_harmony_class: dict[str, str] = {}

    for ch, e in lex_entries.items():
        cp = e["codepoint"]
        if cp in CONFLICT_CODEPOINTS:
            conflict_chars.add(ch)
        tier = e.get("consensus_reading_for_display", {}).get("source_tier", "")
        if tier.startswith("tier4"):
            unresolved_chars.add(ch)
            continue
        # Strictly exclude logograms & ligatures (even if Róna-Tas 2026 lists Khitan lexical readings!)
        k = e.get("kane2009") or {}
        if k.get("category") in ("logogram", "composite_ligature"):
            continue
        # Extract best phonetic reading (prefer Kane + EXP07 /ö,ü/, else RT2026 / Scout)
        raw_r = k.get("norm_reading")
        if not raw_r:
            # Check corroborated/published proposals (skip conflict signs for O1/O2? Keep standard reader behavior,
            # while O3 explicitly masks conflict signs!)
            rt = e.get("ronatas2026_full_sec19_1") or {}
            sc = e.get("scout_9_additions") or {}
            raw_r = rt.get("norm_reading") or sc.get("norm_reading")
        if raw_r:
            ref = apply_front_rounded_refinement(raw_r, e.get("exp07_ou_split"))
            phonogram_map[ch] = ref
            # 4-way vowel harmony class
            h4 = e.get("refined_harmony_4way")
            if h4:
                sign_harmony_class[ch] = h4
            else:
                h3 = k.get("harmony_3way") or ((e.get("ronatas2026_full_sec19_1") or {}).get("phonology") or {}).get("harmony_3way")
                if h3:
                    sign_harmony_class[ch] = h3

    # Analyze every document
    doc_records: dict[str, Any] = {}
    # Store all gap-free phonetic spans (for O1 & O2) AND all gap-free spans with 1 target masked block (for O3)
    o1_spans_by_len: dict[int, list[dict[str, Any]]] = {2: [], 3: [], 4: []}
    o3_target_spans: list[dict[str, Any]] = []
    target_sign_occurrences: dict[str, list[dict[str, Any]]] = defaultdict(list)

    baseline_tier_counts = Counter()
    baseline_tierc_by_doc = Counter()
    all_target_chars = unresolved_chars | conflict_chars

    for doc_id, doc in corpus["documents"].items():
        res = reader.analyze_document(doc)
        doc_records[doc_id] = {
            "doc_id": doc_id,
            "short_id": doc.get("short_id", doc_id),
            "date_ce": doc.get("date_ce"),
            "n_legible_blocks": res["summary"]["n_legible_blocks"],
            "n_gap_slots": res["summary"]["n_gap_slots"],
            "tier_counts": dict(res["summary"]["block_tier_counts"]),
            "n_phonetic_blocks": 0,
        }
        for t, cnt in res["summary"]["block_tier_counts"].items():
            baseline_tier_counts[t] += cnt
        baseline_tierc_by_doc[doc_id] = res["summary"]["block_tier_counts"].get(TIER_C, 0)

        for ln in res["lines"]:
            line_no = ln["line_no"]
            blocks = ln["blocks"]

            # Record all occurrences of unresolved + conflict signs for O3 corpus audit
            for bi, blk in enumerate(blocks):
                if blk["is_gap"]:
                    continue
                raw_chars = [c for c in blk["raw"] if is_kss(c)]
                left_r = blocks[bi - 1]["refined_reading"] if bi > 0 and not blocks[bi - 1]["is_gap"] else "<GAP/BOS>"
                right_r = blocks[bi + 1]["refined_reading"] if bi + 1 < len(blocks) and not blocks[bi + 1]["is_gap"] else "<GAP/EOS>"
                for ch in set(raw_chars):
                    if ch in all_target_chars:
                        target_sign_occurrences[ch].append({
                            "doc_id": doc_id,
                            "short_id": doc.get("short_id", doc_id),
                            "line_no": line_no,
                            "block_idx": bi,
                            "raw_token": blk["raw"],
                            "raw_chars": raw_chars,
                            "reading": blk["refined_reading"],
                            "left_ctx": left_r,
                            "right_ctx": right_r,
                            "tier": blk["confidence_tier"],
                        })

            # Split line strictly at gap blocks (never cross □ or partial gaps!)
            def _has_gap(b: dict[str, Any]) -> bool:
                return bool(b["is_gap"]) or any(g in b["raw"] for g in ("□", "■", "◯", "○"))

            span_start = 0
            while span_start < len(blocks):
                if _has_gap(blocks[span_start]):
                    span_start += 1
                    continue
                span_end = span_start
                while span_end < len(blocks) and not _has_gap(blocks[span_end]):
                    span_end += 1

                # Precompute per-block char tuple & stem char tuple within this gap-free segment
                seg = blocks[span_start:span_end]
                seg_info = []
                for offset, blk in enumerate(seg):
                    raw_chars = tuple(c for c in blk["raw"] if is_kss(c))
                    stem_chars = None
                    if blk.get("suffix_chain") and len(raw_chars) >= 2:
                        sk = blk.get("stem_kane", "")
                        n_stem = len([x for x in sk.split(".") if x]) if sk else len(raw_chars)
                        if 1 <= n_stem < len(raw_chars):
                            stem_chars = raw_chars[:n_stem]

                    is_pure_phono = (
                        bool(raw_chars)
                        and all(c in phonogram_map for c in raw_chars)
                        and not any(c in conflict_chars for c in raw_chars)
                    )
                    if is_pure_phono:
                        doc_records[doc_id]["n_phonetic_blocks"] += 1

                    targets_in_blk = [c for c in raw_chars if c in all_target_chars]
                    # For O3, a block is a valid single-target masked block if it has 1 target sign
                    # and all OTHER signs in the block are known non-conflict phonograms
                    is_o3_masked_blk = (
                        len(targets_in_blk) == 1
                        and all((c in phonogram_map or c == targets_in_blk[0]) for c in raw_chars)
                        and len(raw_chars) <= 4
                    )

                    seg_info.append({
                        "block_idx": span_start + offset,
                        "raw_token": blk["raw"],
                        "raw_chars": raw_chars,
                        "stem_chars": stem_chars,
                        "is_pure_phono": is_pure_phono,
                        "is_o3_masked_blk": is_o3_masked_blk,
                        "target_char": targets_in_blk[0] if len(targets_in_blk) == 1 else None,
                        "tier": blk["confidence_tier"],
                        "refined_reading": blk["refined_reading"],
                        "suffix_tags": blk.get("morph_tags", []),
                    })

                # Enumerate 2, 3, 4-block windows strictly inside this gap-free segment
                seg_len = len(seg_info)
                for L in (2, 3, 4):
                    for i in range(seg_len - L + 1):
                        win = seg_info[i : i + L]
                        # O1/O2: all blocks pure phonogram
                        if all(w["is_pure_phono"] for w in win):
                            o1_spans_by_len[L].append({
                                "doc_id": doc_id,
                                "short_id": doc.get("short_id", doc_id),
                                "line_no": line_no,
                                "block_indices": tuple(w["block_idx"] for w in win),
                                "char_blocks": tuple(w["raw_chars"] for w in win),
                                "last_stem_chars": win[-1]["stem_chars"],
                                "tiers": tuple(w["tier"] for w in win),
                                "readings": tuple(w["refined_reading"] for w in win),
                                "raw_tokens": tuple(w["raw_token"] for w in win),
                            })
                        # O3: exactly 1 masked target block + L-1 pure phonogram anchor blocks
                        n_masked = sum(1 for w in win if w["is_o3_masked_blk"])
                        n_pure = sum(1 for w in win if w["is_pure_phono"])
                        if n_masked == 1 and n_pure == L - 1:
                            mp = next(k for k, w in enumerate(win) if w["is_o3_masked_blk"])
                            o3_target_spans.append({
                                "doc_id": doc_id,
                                "short_id": doc.get("short_id", doc_id),
                                "line_no": line_no,
                                "L": L,
                                "mask_pos": mp,
                                "target_char": win[mp]["target_char"],
                                "block_indices": tuple(w["block_idx"] for w in win),
                                "char_blocks": tuple(w["raw_chars"] for w in win),
                                "last_stem_chars": win[-1]["stem_chars"],
                                "readings": tuple(w["refined_reading"] for w in win),
                                "raw_tokens": tuple(w["raw_token"] for w in win),
                            })

                span_start = span_end

    return {
        "phonogram_map": phonogram_map,
        "unresolved_chars": unresolved_chars,
        "conflict_chars": conflict_chars,
        "sign_harmony_class": sign_harmony_class,
        "doc_records": doc_records,
        "o1_spans_by_len": o1_spans_by_len,
        "o3_target_spans": o3_target_spans,
        "target_sign_occurrences": target_sign_occurrences,
        "baseline_tier_counts": dict(baseline_tier_counts),
        "baseline_tierc_by_doc": dict(baseline_tierc_by_doc),
    }


# ---------------------------------------------------------------------------
# 4. Module O1: Gap-Aware Multi-Block Scanning + 1,000-Permutation Calibration
# ---------------------------------------------------------------------------
# Length-calibrated thresholds (strict for 2-block, calibrated for 3- and 4-block)
# Length-calibrated high-precision thresholds (tight for 2-block, calibrated for 3- and 4-block)
LEN_THRESHOLDS: dict[int, tuple[float, float]] = {
    2: (0.92, 0.86),  # (min_mean, min_per_syllable) — crisp precision on 2-block Chinese loans
    3: (0.83, 0.72),
    4: (0.78, 0.65),
}


def _o1_perm_worker(payload: tuple) -> dict[str, Any]:
    entries, blk_tuple_list, sig_meta_by_len, active_chars, active_vals, n_sub, seed_sub = payload
    rng = np.random.default_rng(seed_sub)
    onom_idx = IndexedOnomasticon(entries)
    out_l_types = {2: [], 3: [], 4: []}
    out_l_toks = {2: [], 3: [], 4: []}
    out_c_types = {c: [] for c in CATEGORIES}
    out_c_toks = {c: [] for c in CATEGORIES}
    out_tot_types = []
    out_tot_toks = []

    for pi in range(n_sub):
        if pi > 0 and pi % 100 == 0:
            onom_idx.clear_perm_caches_if_large()
        shuf_map = dict(zip(active_chars, rng.permutation(active_vals)))
        blk_syl = {}
        for bt in blk_tuple_list:
            col = collapse_kss_phonetics([shuf_map[c] for c in bt])
            blk_syl[bt] = col if is_plausible_cn_syllable_block(col, len(bt)) else None

        lt = {2: 0, 3: 0, 4: 0}
        ltk = {2: 0, 3: 0, 4: 0}
        ct = Counter()
        ctk = Counter()
        for L in (2, 3, 4):
            min_mean, min_syl = LEN_THRESHOLDS[L]
            for cb, ls, n_tok, _ in sig_meta_by_len[L]:
                syls_full = tuple(blk_syl[b] for b in cb)
                if any(s is None for s in syls_full):
                    continue
                syls_stem = None
                if ls is not None:
                    s_last = blk_syl[ls]
                    if s_last is not None:
                        syls_stem = syls_full[:-1] + (s_last,)
                res = onom_idx.match_span(syls_full, syls_stem, min_mean=min_mean, min_syl=min_syl)
                if res is not None:
                    _, ei = res
                    lt[L] += 1
                    ltk[L] += n_tok
                    cat = entries[ei]["category"]
                    ct[cat] += 1
                    ctk[cat] += n_tok
        for L in (2, 3, 4):
            out_l_types[L].append(lt[L])
            out_l_toks[L].append(ltk[L])
        for c in CATEGORIES:
            out_c_types[c].append(ct.get(c, 0))
            out_c_toks[c].append(ctk.get(c, 0))
        out_tot_types.append(sum(lt.values()))
        out_tot_toks.append(sum(ltk.values()))
    return {
        "l_types": out_l_types,
        "l_toks": out_l_toks,
        "c_types": out_c_types,
        "c_toks": out_c_toks,
        "tot_types": out_tot_types,
        "tot_toks": out_tot_toks,
    }


def run_module_o1(
    struct: dict[str, Any],
    onom_idx: IndexedOnomasticon,
    n_perm: int,
    rng: np.random.Generator,
) -> dict[str, Any]:
    t0 = time.time()
    real_rmap = struct["phonogram_map"]
    spans_by_len = struct["o1_spans_by_len"]

    # Collect all unique block char-tuples across O1 spans for fast bulk syllable evaluation
    all_blk_tuples: set[tuple[str, ...]] = set()
    # Group spans by exact signature (char_blocks, last_stem_chars) for ultra-fast permutation scans
    sig_meta_by_len: dict[int, list[tuple[tuple[tuple[str, ...], ...], tuple[str, ...] | None, int, int]]] = {}
    for L in (2, 3, 4):
        sig_toks: Counter = Counter()
        sig_tierc: Counter = Counter()
        for sp in spans_by_len[L]:
            key = (sp["char_blocks"], sp["last_stem_chars"])
            sig_toks[key] += 1
            sig_tierc[key] += sum(1 for t in sp["tiers"] if t == TIER_C)
            for b in sp["char_blocks"]:
                all_blk_tuples.add(b)
            if sp["last_stem_chars"] is not None:
                all_blk_tuples.add(sp["last_stem_chars"])
        sig_meta_by_len[L] = [(cb, ls, sig_toks[(cb, ls)], sig_tierc[(cb, ls)]) for (cb, ls) in sig_toks]

    blk_tuple_list = list(all_blk_tuples)

    def _compile_blk_syls(rmap: dict[str, str]) -> dict[tuple[str, ...], str | None]:
        out: dict[tuple[str, ...], str | None] = {}
        for bt in blk_tuple_list:
            col = collapse_kss_phonetics([rmap[c] for c in bt])
            out[bt] = col if is_plausible_cn_syllable_block(col, len(bt)) else None
        return out

    def _scan_fast(rmap: dict[str, str]):
        blk_syl = _compile_blk_syls(rmap)
        by_len_types = {2: 0, 3: 0, 4: 0}
        by_len_toks = {2: 0, 3: 0, 4: 0}
        by_cat_types = Counter()
        by_cat_toks = Counter()
        matched_sigs: dict[int, dict[tuple, tuple[float, int]]] = {2: {}, 3: {}, 4: {}}

        for L in (2, 3, 4):
            min_mean, min_syl = LEN_THRESHOLDS[L]
            for cb, ls, n_tok, _ in sig_meta_by_len[L]:
                syls_full = tuple(blk_syl[b] for b in cb)
                if any(s is None for s in syls_full):
                    continue
                syls_stem = None
                if ls is not None:
                    s_last = blk_syl[ls]
                    if s_last is not None:
                        syls_stem = syls_full[:-1] + (s_last,)
                res = onom_idx.match_span(syls_full, syls_stem, min_mean=min_mean, min_syl=min_syl)
                if res is not None:
                    sc, ei = res
                    by_len_types[L] += 1
                    by_len_toks[L] += n_tok
                    cat = onom_idx.entries[ei]["category"]
                    by_cat_types[cat] += 1
                    by_cat_toks[cat] += n_tok
                    matched_sigs[L][(cb, ls)] = (sc, ei)
        return by_len_types, by_len_toks, by_cat_types, by_cat_toks, matched_sigs

    # Real scan
    obs_l_types, obs_l_toks, obs_c_types, obs_c_toks, real_matched_sigs = _scan_fast(real_rmap)

    # Map real matches back to concrete corpus span instances & unique Tier C blocks unlocked!
    real_hits: list[dict[str, Any]] = []
    blk_syl_real = _compile_blk_syls(real_rmap)
    for L in (2, 3, 4):
        ms = real_matched_sigs[L]
        for sp in spans_by_len[L]:
            key = (sp["char_blocks"], sp["last_stem_chars"])
            if key in ms:
                sc, ei = ms[key]
                ent = onom_idx.entries[ei]
                kss_syls = [blk_syl_real[b] for b in sp["char_blocks"]]
                real_hits.append({
                    "doc_id": sp["doc_id"],
                    "short_id": sp["short_id"],
                    "line_no": sp["line_no"],
                    "block_indices": list(sp["block_indices"]),
                    "L": L,
                    "kss_tokens": " ".join(sp["raw_tokens"]),
                    "kss_readings": " ".join(sp["readings"]),
                    "kss_collapsed": kss_syls,
                    "zh": ent["zh"],
                    "category": ent["category"],
                    "gloss": ent["gloss"],
                    "liao_syls": ent["liao_syls"],
                    "sim": sc,
                    "n_tierc_blocks": sum(1 for t in sp["tiers"] if t == TIER_C),
                    "tiers": list(sp["tiers"]),
                })

    # Deduplicate unlocked Tier C block coordinates (prefer longest, then highest sim)
    real_hits_sorted = sorted(real_hits, key=lambda h: (-h["L"], -h["sim"]))
    unlocked_tierc_coords: dict[tuple[str, int, int], dict[str, Any]] = {}
    unlocked_any_coords: set[tuple[str, int, int]] = set()
    for h in real_hits_sorted:
        for bi, t in zip(h["block_indices"], h["tiers"]):
            coord = (h["doc_id"], h["line_no"], bi)
            unlocked_any_coords.add(coord)
            if t == TIER_C and coord not in unlocked_tierc_coords:
                unlocked_tierc_coords[coord] = {
                    "category": h["category"],
                    "L": h["L"],
                    "zh": h["zh"],
                    "sim": h["sim"],
                    "short_id": h["short_id"],
                }

    # Parallelized 1,000-permutation reading-shuffle null (deterministic chunk seeds!)
    active_chars = sorted({c for bt in blk_tuple_list for c in bt})
    active_vals = [real_rmap[c] for c in active_chars]
    null_l_types = {2: [], 3: [], 4: []}
    null_l_toks = {2: [], 3: [], 4: []}
    null_c_types = {c: [] for c in CATEGORIES}
    null_c_toks = {c: [] for c in CATEGORIES}
    null_total_toks = []
    null_total_types = []

    n_workers = min(4, max(1, os.cpu_count() or 1))
    if n_perm >= 40 and n_workers > 1:
        chunk_sizes = [n_perm // n_workers + (1 if i < n_perm % n_workers else 0) for i in range(n_workers)]
        tasks = [
            (onom_idx.entries, blk_tuple_list, sig_meta_by_len, active_chars, active_vals, cs, SEED + 1000 + wi)
            for wi, cs in enumerate(chunk_sizes) if cs > 0
        ]
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            for part in ex.map(_o1_perm_worker, tasks):
                for L in (2, 3, 4):
                    null_l_types[L].extend(part["l_types"][L])
                    null_l_toks[L].extend(part["l_toks"][L])
                for c in CATEGORIES:
                    null_c_types[c].extend(part["c_types"][c])
                    null_c_toks[c].extend(part["c_toks"][c])
                null_total_types.extend(part["tot_types"])
                null_total_toks.extend(part["tot_toks"])
    else:
        part = _o1_perm_worker((onom_idx.entries, blk_tuple_list, sig_meta_by_len, active_chars, active_vals, n_perm, SEED + 1000))
        for L in (2, 3, 4):
            null_l_types[L] = part["l_types"][L]
            null_l_toks[L] = part["l_toks"][L]
        for c in CATEGORIES:
            null_c_types[c] = part["c_types"][c]
            null_c_toks[c] = part["c_toks"][c]
        null_total_types = part["tot_types"]
        null_total_toks = part["tot_toks"]

    def _stats(obs: int, null_arr: list[int]) -> dict[str, Any]:
        arr = np.array(null_arr, dtype=float)
        mu = float(arr.mean())
        sd = float(arr.std())
        p = float((np.sum(arr >= obs) + 1) / (len(arr) + 1))
        enr = round(obs / mu, 3) if mu > 0 else (float("inf") if obs > 0 else 1.0)
        fpr = round(min(1.0, mu / obs), 4) if obs > 0 else 1.0
        z = round((obs - mu) / sd, 3) if sd > 0 else 0.0
        return {
            "observed": int(obs),
            "null_mean": round(mu, 2),
            "null_sd": round(sd, 2),
            "enrichment": enr,
            "empirical_fpr": fpr,
            "z_score": z,
            "perm_p": round(p, 5),
        }

    by_length_stats = {}
    for L in (2, 3, 4):
        by_length_stats[str(L)] = {
            "threshold_mean": LEN_THRESHOLDS[L][0],
            "threshold_min_syl": LEN_THRESHOLDS[L][1],
            "n_scanned_instances": len(spans_by_len[L]),
            "n_scanned_types": len(sig_meta_by_len[L]),
            "types": _stats(obs_l_types[L], null_l_types[L]),
            "tokens": _stats(obs_l_toks[L], null_l_toks[L]),
        }

    by_category_stats = {}
    for c in CATEGORIES:
        by_category_stats[c] = {
            "types": _stats(obs_c_types.get(c, 0), null_c_types[c]),
            "tokens": _stats(obs_c_toks.get(c, 0), null_c_toks[c]),
        }

    # Tier C unlocking breakdown
    tierc_by_cat = Counter(v["category"] for v in unlocked_tierc_coords.values())
    tierc_by_len = Counter(str(v["L"]) for v in unlocked_tierc_coords.values())
    tierc_by_doc = Counter(v["short_id"] for v in unlocked_tierc_coords.values())
    total_tierc = struct["baseline_tier_counts"].get(TIER_C, 0)

    # Also compute HIGH-PRECISION Tier C unlocking restricted strictly to length 3-4 OR exact/near-exact 2-block (sim >= 0.92)
    hp_tierc_coords: set[tuple[str, int, int]] = set()
    for h in real_hits_sorted:
        if h["L"] >= 3 or h["sim"] >= 0.92:
            for bi, t in zip(h["block_indices"], h["tiers"]):
                if t == TIER_C:
                    hp_tierc_coords.add((h["doc_id"], h["line_no"], bi))

    # Top unique matched Chinese phrases ranked by length, similarity, and frequency
    phrase_agg: dict[tuple[str, str, int], dict[str, Any]] = {}
    for h in real_hits:
        pk = (h["zh"], h["kss_readings"], h["L"])
        rec = phrase_agg.setdefault(pk, {
            "zh": h["zh"],
            "category": h["category"],
            "gloss": h["gloss"],
            "L": h["L"],
            "liao_syls": h["liao_syls"],
            "kss_readings": h["kss_readings"],
            "kss_collapsed": h["kss_collapsed"],
            "sim": h["sim"],
            "count": 0,
            "n_tierc_instances": 0,
            "docs": set(),
            "sample_loc": f"{h['short_id']} L{h['line_no']:02d}",
        })
        rec["count"] += 1
        rec["n_tierc_instances"] += h["n_tierc_blocks"]
        rec["docs"].add(h["short_id"])

    top_discoveries = []
    for rec in sorted(phrase_agg.values(), key=lambda x: (-x["L"], -x["sim"], -x["count"])):
        rec_out = {**rec, "docs": sorted(rec["docs"])}
        top_discoveries.append(rec_out)

    # Separate top discoveries by category & length for notes/figure
    top_by_len = {
        str(L): [d for d in top_discoveries if d["L"] == L][:20]
        for L in (4, 3, 2)
    }

    return {
        "runtime_sec": round(time.time() - t0, 2),
        "n_perm": n_perm,
        "overall_types": _stats(sum(obs_l_types.values()), null_total_types),
        "overall_tokens": _stats(sum(obs_l_toks.values()), null_total_toks),
        "by_length": by_length_stats,
        "by_category": by_category_stats,
        "tierc_unlocking": {
            "baseline_total_tierc_blocks": total_tierc,
            "unlocked_tierc_blocks_all_calibrated": len(unlocked_tierc_coords),
            "unlocked_tierc_pct_all_calibrated": round(100.0 * len(unlocked_tierc_coords) / max(total_tierc, 1), 2),
            "unlocked_tierc_blocks_high_precision": len(hp_tierc_coords),
            "unlocked_tierc_pct_high_precision": round(100.0 * len(hp_tierc_coords) / max(total_tierc, 1), 2),
            "unlocked_any_tier_blocks": len(unlocked_any_coords),
            "by_category": dict(tierc_by_cat),
            "by_length": dict(tierc_by_len),
            "by_document": dict(tierc_by_doc),
        },
        "top_discoveries_by_length": top_by_len,
        "all_hits_count": len(real_hits),
        "sample_hits_top50": top_discoveries[:50],
    }


# ---------------------------------------------------------------------------
# 5. Module O2: Strict Cross-Biography Control Test (Champollion Test!)
# ---------------------------------------------------------------------------
O2_THRESH: dict[int, tuple[float, float]] = {
    2: (0.92, 0.86),
    3: (0.83, 0.72),
    4: (0.78, 0.65),
}


def _row_z(mat: np.ndarray) -> np.ndarray:
    Z = np.zeros_like(mat)
    for r in range(mat.shape[0]):
        sd = mat[r].std()
        mu = mat[r].mean()
        Z[r] = (mat[r] - mu) / sd if sd > 1e-9 else 0.0
    return Z


def _diag_adv(mat: np.ndarray) -> tuple[float, float, float]:
    diag = np.diag(mat)
    mask = ~np.eye(mat.shape[0], dtype=bool)
    off = mat[mask]
    return float(diag.mean()), float(off.mean()), float(diag.mean() - off.mean())


def _score_o2_panel_from_ep_matches(
    panel_eps: list[str],
    ep_matched_map: dict[str, dict[int, tuple[float, int, str]]],
    bio_ent_weights: list[dict[int, float]],
    bio_weight_sums: list[float],
    doc_ph_map: dict[str, int],
    entries: list[dict[str, Any]],
    collect_witnesses: bool = False,
) -> tuple[np.ndarray, list[list[list[dict[str, Any]]]]]:
    """Compute K x K Cross-Biography alignment matrix S[i, j] using LINEAR phonetic-block
    density normalization (doc_ph / 1000.0) so epitaph length cannot bias diagonal vs off-diagonal."""
    K = len(panel_eps)
    S = np.zeros((K, K), dtype=float)
    witnesses = [[[] for _ in range(K)] for _ in range(K)]
    for i in range(K):
        wmap = bio_ent_weights[i]
        bio_norm = math.sqrt(bio_weight_sums[i])
        for j, ep_j in enumerate(panel_eps):
            doc_ph = max(doc_ph_map[ep_j], 30)
            doc_norm = doc_ph / 1000.0  # Linear density per 1,000 phonetic blocks!
            score = 0.0
            for ei, (ms, n_tok, kss_s) in ep_matched_map[ep_j].items():
                if ei in wmap:
                    contrib = wmap[ei] * (ms ** 2) * (1.0 + 0.35 * math.log1p(n_tok))
                    score += contrib
                    if collect_witnesses:
                        witnesses[i][j].append({
                            "zh": entries[ei]["zh"],
                            "liao_syls": entries[ei]["liao_syls"],
                            "kss_syls": kss_s,
                            "sim": ms,
                            "n_tok": n_tok,
                            "idf_contrib": round(contrib, 3),
                        })
            S[i, j] = score / (bio_norm * doc_norm)
    return S, witnesses


def _o2_perm_worker(payload: tuple) -> dict[str, Any]:
    (
        entries, bt_list, ep_spans, union_allowed,
        panel_specs, doc_ph_map, active_chars, active_vals, n_sub, seed_sub
    ) = payload
    rng = np.random.default_rng(seed_sub)
    onom_idx = IndexedOnomasticon(entries)

    out = {}
    for pname, panel_eps, _, _ in panel_specs:
        out[pname] = {
            "null_raw": [],
            "null_z": [],
            "per_bio_z": [[] for _ in range(len(panel_eps))],
        }

    all_eps = list(ep_spans.keys())
    for pi in range(n_sub):
        if pi > 0 and pi % 100 == 0:
            onom_idx.clear_perm_caches_if_large()
        shuf_map = dict(zip(active_chars, rng.permutation(active_vals)))
        blk_syl = {}
        for bt in bt_list:
            col = collapse_kss_phonetics([shuf_map[c] for c in bt])
            blk_syl[bt] = col if is_plausible_cn_syllable_block(col, len(bt)) else None

        ep_matched_map: dict[str, dict[int, tuple[float, int, str]]] = {}
        for ep in all_eps:
            matched_ei: dict[int, tuple[float, int, str]] = {}
            for L in (2, 3, 4):
                min_m, min_s = O2_THRESH[L]
                for cb, ls, n_tok in ep_spans[ep][L]:
                    sf = tuple(blk_syl[b] for b in cb)
                    if any(s is None for s in sf):
                        continue
                    ss = sf[:-1] + (blk_syl[ls],) if (ls is not None and blk_syl[ls] is not None) else None
                    for ei, ms, _ in onom_idx.match_span_all(sf, ss, min_mean=min_m, min_syl=min_s, allowed_indices=union_allowed):
                        prev = matched_ei.get(ei)
                        if prev is None or ms > prev[0]:
                            matched_ei[ei] = (ms, (prev[1] if prev else 0) + n_tok, "")
                        else:
                            matched_ei[ei] = (prev[0], prev[1] + n_tok, "")
            ep_matched_map[ep] = matched_ei

        for pname, panel_eps, bio_ent_weights, bio_weight_sums in panel_specs:
            S_null, _ = _score_o2_panel_from_ep_matches(
                panel_eps, ep_matched_map, bio_ent_weights, bio_weight_sums, doc_ph_map, entries, False
            )
            Z_null = _row_z(S_null)
            out[pname]["null_raw"].append(_diag_adv(S_null)[2])
            out[pname]["null_z"].append(_diag_adv(Z_null)[2])
            for i in range(len(panel_eps)):
                out[pname]["per_bio_z"][i].append(float(Z_null[i, i]))
    return out


def run_module_o2(
    struct: dict[str, Any],
    onom_data: dict[str, Any],
    onom_idx: IndexedOnomasticon,
    n_perm: int,
    rng: np.random.Generator,
) -> dict[str, Any]:
    """Build M x M matrix of chronicle-biography i vs KSS-epitaph j alignment.
    Evaluates BOTH full 8x8 biographical panel AND 4x4 Exact-Chronicle-Person Core
    (Yelu Dilie, Empress Xuanyi, Han/Gaoshi, Langjun) in ONE shared parallel 1,000-perm pass."""
    t0 = time.time()
    bio_profiles = onom_data["biography_profiles"]
    real_rmap = struct["phonogram_map"]
    spans_by_len = struct["o1_spans_by_len"]
    doc_records = struct["doc_records"]
    zh_to_idx = {e["zh"]: i for i, e in enumerate(onom_idx.entries)}

    ep_order = [ep for ep in bio_profiles if ep in doc_records]
    core_eps = [ep for ep in ep_order if bio_profiles[ep]["core_exact_bio"]]
    ep_set = set(ep_order)

    ep_spans: dict[str, dict[int, list[tuple[tuple[tuple[str, ...], ...], tuple[str, ...] | None, int]]]] = {
        ep: {2: [], 3: [], 4: []} for ep in ep_order
    }
    all_bt: set[tuple[str, ...]] = set()
    for L in (2, 3, 4):
        by_ep_sig: dict[str, Counter] = defaultdict(Counter)
        for sp in spans_by_len[L]:
            if sp["doc_id"] in ep_set:
                key = (sp["char_blocks"], sp["last_stem_chars"])
                by_ep_sig[sp["doc_id"]][key] += 1
                for b in sp["char_blocks"]:
                    all_bt.add(b)
                if sp["last_stem_chars"] is not None:
                    all_bt.add(sp["last_stem_chars"])
        for ep, cnts in by_ep_sig.items():
            ep_spans[ep][L] = [(cb, ls, n) for (cb, ls), n in cnts.items()]

    bt_list = list(all_bt)
    doc_ph_map = {ep: doc_records[ep]["n_phonetic_blocks"] for ep in ep_order}

    def _build_panel_weights(panel_eps: list[str]) -> tuple[list[dict[int, float]], list[float], set[int]]:
        K = len(panel_eps)
        ent_df = Counter()
        for ep in panel_eps:
            for zh in set(bio_profiles[ep]["entities"]):
                if zh in zh_to_idx:
                    ent_df[zh] += 1
        max_df = max(2, math.ceil(K * 0.45))
        bio_ent_weights: list[dict[int, float]] = []
        bio_weight_sums: list[float] = []
        allowed_u: set[int] = set()
        for ep in panel_eps:
            wmap: dict[int, float] = {}
            for zh in bio_profiles[ep]["entities"]:
                if zh in zh_to_idx and ent_df[zh] <= max_df:
                    ei = zh_to_idx[zh]
                    L_zh = len(zh)
                    idf = math.log((K + 1.0) / (ent_df[zh] + 0.5)) * (1.0 + 0.45 * (L_zh - 2))
                    wmap[ei] = idf
                    allowed_u.add(ei)
            bio_ent_weights.append(wmap)
            bio_weight_sums.append(max(sum(wmap.values()), 1.0))
        return bio_ent_weights, bio_weight_sums, allowed_u

    w_full, ws_full, u_full = _build_panel_weights(ep_order)
    w_core, ws_core, u_core = _build_panel_weights(core_eps)
    union_allowed = u_full | u_core
    panel_specs = [
        ("full_8_biographies", ep_order, w_full, ws_full),
        ("core_4_exact_chronicle_biographies", core_eps, w_core, ws_core),
    ]

    # Real scan once across all M epitaphs
    blk_syl_real = {}
    for bt in bt_list:
        col = collapse_kss_phonetics([real_rmap[c] for c in bt])
        blk_syl_real[bt] = col if is_plausible_cn_syllable_block(col, len(bt)) else None

    ep_matched_real: dict[str, dict[int, tuple[float, int, str]]] = {}
    for ep in ep_order:
        matched_ei: dict[int, tuple[float, int, str]] = {}
        for L in (2, 3, 4):
            min_m, min_s = O2_THRESH[L]
            for cb, ls, n_tok in ep_spans[ep][L]:
                sf = tuple(blk_syl_real[b] for b in cb)
                if any(s is None for s in sf):
                    continue
                ss = sf[:-1] + (blk_syl_real[ls],) if (ls is not None and blk_syl_real[ls] is not None) else None
                for ei, ms, st in onom_idx.match_span_all(sf, ss, min_mean=min_m, min_syl=min_s, allowed_indices=union_allowed):
                    prev = matched_ei.get(ei)
                    kss_str = " ".join(st)
                    if prev is None or ms > prev[0]:
                        matched_ei[ei] = (ms, (prev[1] if prev else 0) + n_tok, kss_str)
                    else:
                        matched_ei[ei] = (prev[0], prev[1] + n_tok, prev[2])
        ep_matched_real[ep] = matched_ei

    # Parallel 1,000-permutation reading-shuffle null (shared for both panels!)
    active_chars = sorted({c for bt in bt_list for c in bt})
    active_vals = [real_rmap[c] for c in active_chars]
    agg_null = {
        pname: {"null_raw": [], "null_z": [], "per_bio_z": [[] for _ in range(len(peps))]}
        for pname, peps, _, _ in panel_specs
    }

    n_workers = min(4, max(1, os.cpu_count() or 1))
    if n_perm >= 40 and n_workers > 1:
        chunk_sizes = [n_perm // n_workers + (1 if i < n_perm % n_workers else 0) for i in range(n_workers)]
        tasks = [
            (onom_idx.entries, bt_list, ep_spans, union_allowed, panel_specs, doc_ph_map, active_chars, active_vals, cs, SEED + 2000 + wi)
            for wi, cs in enumerate(chunk_sizes) if cs > 0
        ]
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            for part in ex.map(_o2_perm_worker, tasks):
                for pname, peps, _, _ in panel_specs:
                    agg_null[pname]["null_raw"].extend(part[pname]["null_raw"])
                    agg_null[pname]["null_z"].extend(part[pname]["null_z"])
                    for i in range(len(peps)):
                        agg_null[pname]["per_bio_z"][i].extend(part[pname]["per_bio_z"][i])
    else:
        part = _o2_perm_worker((onom_idx.entries, bt_list, ep_spans, union_allowed, panel_specs, doc_ph_map, active_chars, active_vals, n_perm, SEED + 2000))
        agg_null = part

    import itertools

    def _finalize_panel(pname: str, panel_eps: list[str], bio_ent_weights: list[dict[int, float]], bio_weight_sums: list[float]) -> dict[str, Any]:
        K = len(panel_eps)
        S_real, witnesses_real = _score_o2_panel_from_ep_matches(
            panel_eps, ep_matched_real, bio_ent_weights, bio_weight_sums, doc_ph_map, onom_idx.entries, True
        )
        Z_real = _row_z(S_real)
        d_raw, o_raw, adv_raw = _diag_adv(S_real)
        d_z, o_z, adv_z = _diag_adv(Z_real)

        # Row/column assignment shuffle null (exact for K<=5, else n_perm)
        if K <= 5:
            perms = list(itertools.permutations(range(K)))
            null_assign_raw = [_diag_adv(S_real[:, list(p)])[2] for p in perms]
            null_assign_z = [_diag_adv(Z_real[:, list(p)])[2] for p in perms]
            p_assign_raw = float(np.sum(np.array(null_assign_raw) >= adv_raw - 1e-12) / len(perms))
            p_assign_z = float(np.sum(np.array(null_assign_z) >= adv_z - 1e-12) / len(perms))
        else:
            null_assign_raw, null_assign_z = [], []
            for _ in range(n_perm):
                p = rng.permutation(K)
                null_assign_raw.append(_diag_adv(S_real[:, p])[2])
                null_assign_z.append(_diag_adv(Z_real[:, p])[2])
            p_assign_raw = float((np.sum(np.array(null_assign_raw) >= adv_raw) + 1) / (n_perm + 1))
            p_assign_z = float((np.sum(np.array(null_assign_z) >= adv_z) + 1) / (n_perm + 1))

        null_read_raw = agg_null[pname]["null_raw"]
        null_read_z = agg_null[pname]["null_z"]
        per_bio_null_z = agg_null[pname]["per_bio_z"]
        p_read_raw = float((np.sum(np.array(null_read_raw) >= adv_raw) + 1) / (n_perm + 1))
        p_read_z = float((np.sum(np.array(null_read_z) >= adv_z) + 1) / (n_perm + 1))

        per_bio_pvals = []
        per_bio_details = []
        for i, ep in enumerate(panel_eps):
            row = S_real[i]
            rank = int(1 + np.sum(row > row[i]))
            p_i = float((np.sum(np.array(per_bio_null_z[i]) >= Z_real[i, i]) + 1) / (n_perm + 1))
            per_bio_pvals.append(p_i)
            diag_w = sorted(witnesses_real[i][i], key=lambda x: -x["idf_contrib"])[:12]
            per_bio_details.append({
                "epitaph_id": ep,
                "short_id": bio_profiles[ep]["short_id"],
                "bio_label": bio_profiles[ep]["bio_label"],
                "core_exact_bio": bio_profiles[ep]["core_exact_bio"],
                "n_bio_exclusive_anchors": len(bio_ent_weights[i]),
                "diag_score": round(float(S_real[i, i]), 4),
                "offdiag_mean": round(float(np.mean([S_real[i, j] for j in range(K) if j != i])), 4),
                "diag_z": round(float(Z_real[i, i]), 3),
                "rank_among_epitaphs": rank,
                "top_matched_epitaph": bio_profiles[panel_eps[int(np.argmax(row))]]["short_id"],
                "perm_p_reading_shuffle": round(p_i, 5),
                "top_diagonal_witnesses": diag_w,
            })

        qvals = benjamini_hochberg(per_bio_pvals)
        for d, q in zip(per_bio_details, qvals):
            d["bh_fdr_q"] = q

        return {
            "panel_name": pname,
            "M": K,
            "epitaph_labels": [bio_profiles[ep]["short_id"] for ep in panel_eps],
            "bio_labels": [bio_profiles[ep]["bio_label"] for ep in panel_eps],
            "matrix_raw_normalized": [[round(float(v), 4) for v in row] for row in S_real],
            "matrix_row_z": [[round(float(v), 3) for v in row] for row in Z_real],
            "diag_mean_raw": round(d_raw, 4),
            "offdiag_mean_raw": round(o_raw, 4),
            "diag_advantage_raw": round(adv_raw, 4),
            "diag_mean_z": round(d_z, 4),
            "offdiag_mean_z": round(o_z, 4),
            "diag_advantage_z": round(adv_z, 4),
            "rank1_hits": sum(1 for d in per_bio_details if d["rank_among_epitaphs"] == 1),
            "top2_hits": sum(1 for d in per_bio_details if d["rank_among_epitaphs"] <= 2),
            "p_assign_shuffle_raw": round(p_assign_raw, 5),
            "p_assign_shuffle_z": round(p_assign_z, 5),
            "p_reading_shuffle_raw": round(p_read_raw, 5),
            "p_reading_shuffle_z": round(p_read_z, 5),
            "per_biography": per_bio_details,
        }

    full_panel = _finalize_panel("full_8_biographies", ep_order, w_full, ws_full)
    core_panel = _finalize_panel("core_4_exact_chronicle_biographies", core_eps, w_core, ws_core)

    return {
        "runtime_sec": round(time.time() - t0, 2),
        "n_perm": n_perm,
        "full_panel": full_panel,
        "core_exact_panel": core_panel,
    }


# ---------------------------------------------------------------------------
# 6. Module O3: Direct Onset-Consonant Cracking for Unresolved & Conflict Signs
# ---------------------------------------------------------------------------
def _vowel_to_h4(syl: str) -> str:
    s = syl.lower()
    if "ö" in s or "ü" in s:
        return "front_ou"
    if "a" in s:
        return "back_a"
    if "o" in s or "u" in s:
        return "back_ou"
    if "e" in s:
        return "front_e"
    return "neutral_i"


def _audit_harmony_consistency(
    target_ch: str,
    proposed_syl: str,
    occurrences: list[dict[str, Any]],
    sign_h4: dict[str, str],
    phonogram_map: dict[str, str],
) -> dict[str, Any]:
    """Audit proposed syllable against corpus-wide 4-class vowel harmony neighbors
    and directional (C)V -> VC overlap neighbors of `target_ch`."""
    prop_h4 = _vowel_to_h4(proposed_syl)
    nb_h4 = Counter()
    cv_vc_triggers = Counter()

    for occ in occurrences:
        chars = occ["raw_chars"]
        for idx, c in enumerate(chars):
            if c != target_ch:
                continue
            # Neighbor harmony within same block
            for j, nc in enumerate(chars):
                if j == idx:
                    continue
                nh = sign_h4.get(nc)
                if nh and nh != "neutral_i":
                    nb_h4[nh] += 1
            # Directional (C)V -> VC check: if right neighbor starts with a vowel (VC sign)
            if idx + 1 < len(chars):
                r_read = phonogram_map.get(chars[idx + 1], "")
                if r_read and r_read[0] in VOWELS:
                    cv_vc_triggers[r_read[0]] += 1
            # If left neighbor ends with a vowel (CV sign)
            if idx - 1 >= 0:
                l_read = phonogram_map.get(chars[idx - 1], "")
                if l_read and l_read[-1] in VOWELS:
                    cv_vc_triggers[f"left:{l_read[-1]}"] += 1

    # Compute 2-way (front vs back) and 4-way agreement
    prop_polarity = "front" if prop_h4 in ("front_e", "front_ou") else ("back" if prop_h4 in ("back_a", "back_ou") else "neutral")
    n_front = nb_h4["front_e"] + nb_h4["front_ou"]
    n_back = nb_h4["back_a"] + nb_h4["back_ou"]
    n_tot = n_front + n_back

    if prop_polarity == "neutral" or n_tot == 0:
        h_status = "NEUTRAL_OR_NO_HARMONY_NEIGHBORS"
        h_agree_2way = None
    else:
        agree = n_front if prop_polarity == "front" else n_back
        h_agree_2way = round(agree / n_tot, 3)
        h_status = "CONSISTENT" if h_agree_2way >= 0.60 else ("MIXED" if h_agree_2way >= 0.40 else "CONFLICT")

    # Check (C)V -> VC vowel overlap if target is followed by a VC sign
    prop_vowels = [c for c in proposed_syl.lower() if c in VOWELS]
    right_vc = {k: v for k, v in cv_vc_triggers.items() if not k.startswith("left:")}
    if right_vc and prop_vowels:
        last_v = prop_vowels[-1].replace("ö", "o").replace("ü", "u")
        vc_tot = sum(right_vc.values())
        vc_hit = sum(v for k, v in right_vc.items() if k.replace("ö", "o").replace("ü", "u") == last_v)
        cv_vc_rate = round(vc_hit / vc_tot, 3)
    else:
        cv_vc_rate = None

    return {
        "proposed_h4": prop_h4,
        "corpus_nb_h4": dict(nb_h4),
        "harmony_2way_agree_rate": h_agree_2way,
        "harmony_verdict": h_status,
        "cv_vc_triggers": dict(cv_vc_triggers),
        "cv_vc_right_match_rate": cv_vc_rate,
    }


def _infer_target_constraint(
    target_ch: str,
    masked_raw_chars: tuple[str, ...],
    target_cn_syl: str,
    rmap: dict[str, str],
) -> tuple[bool, str, str]:
    """Check if known graphemes inside the masked block are consistent with `target_cn_syl`
    as a SINGLE Chinese syllable (<=3 graphemes, known portion <=3 letters & <=1 vowel run),
    and extract the exact constrained onset/reading for `target_ch`."""
    if len(masked_raw_chars) > 3:
        return False, "TOO_LONG_FOR_SINGLE_CN_SYLLABLE", ""
    pos = masked_raw_chars.index(target_ch)
    if len(masked_raw_chars) == 1:
        oc, on, nuc, cc = _get_decomp(target_cn_syl)
        return True, "FULL_SYLLABLE", f"{target_cn_syl} (onset={on or '0'}, class={oc})"

    # Target is at start of block: e.g. [u] + known_rhyme (like [u].ung or [u].an)
    if pos == 0:
        known_tail = collapse_kss_phonetics([rmap[c] for c in masked_raw_chars[1:]])
        if not known_tail or len(known_tail) > 3 or len(re.findall(r"[aeiouöüy]+", known_tail)) > 1:
            return False, "INCONSISTENT_RHYME_LENGTH", ""
        # Check whether target_cn_syl's rhyme/coda matches known_tail!
        _, on_t, nuc_t, cc_t = _get_decomp(target_cn_syl)
        _, _, nuc_k, cc_k = _get_decomp(known_tail)
        coda_ok = (cc_t == cc_k) or ({cc_t, cc_k} <= {"N", "NG"}) or ({cc_t, cc_k} <= {"ENT", "OPEN"}) or ({cc_t, cc_k} <= {"ENT", "LIQ_C"})
        v_ok = (not nuc_k) or bool(set(nuc_t.replace("ö", "o").replace("ü", "u")) & set(nuc_k.replace("ö", "o").replace("ü", "u")))
        if coda_ok and v_ok:
            return True, "BLOCK_INITIAL_ONSET", f"{on_t or '0'}- (in {target_cn_syl} = [{on_t or '0'}]+{known_tail})"
        return False, "INCONSISTENT_RHYME", ""

    # Target is at end of block: e.g. known_onset + [u] (like s.[u] or g.[u])
    if pos == len(masked_raw_chars) - 1:
        known_head = collapse_kss_phonetics([rmap[c] for c in masked_raw_chars[:-1]])
        if not known_head or len(known_head) > 3 or len(re.findall(r"[aeiouöüy]+", known_head)) > 1:
            return False, "INCONSISTENT_ONSET_LENGTH", ""
        oc_t, on_t, nuc_t, cc_t = _get_decomp(target_cn_syl)
        oc_k = _get_decomp(known_head)[0]
        if oc_k in COMPAT_ONSET_NEIGHBORS[oc_t]:
            rem = target_cn_syl[len(on_t):] if on_t else target_cn_syl
            return True, "BLOCK_FINAL_RHYME", f"-{rem} (in {target_cn_syl} = {known_head}+[{rem}])"
        return False, "INCONSISTENT_ONSET", ""

    # Target is medial inside 3-grapheme block
    known_head = collapse_kss_phonetics([rmap[c] for c in masked_raw_chars[:pos]])
    known_tail = collapse_kss_phonetics([rmap[c] for c in masked_raw_chars[pos + 1:]])
    if len(known_head) > 2 or len(known_tail) > 2:
        return False, "INCONSISTENT_MEDIAL_LENGTH", ""
    oc_t, _, _, cc_t = _get_decomp(target_cn_syl)
    oc_k = _get_decomp(known_head)[0]
    cc_k = _get_decomp(known_tail)[3]
    if oc_k in COMPAT_ONSET_NEIGHBORS[oc_t] and (cc_t == cc_k or {cc_t, cc_k} <= {"N", "NG", "OPEN", "ENT"}):
        return True, "BLOCK_MEDIAL", f"medial in {target_cn_syl}"
    return False, "INCONSISTENT_MEDIAL", ""


def run_module_o3(
    struct: dict[str, Any],
    lex_entries: dict[str, dict[str, Any]],
    onom_idx: IndexedOnomasticon,
    n_perm: int,
    rng: np.random.Generator,
) -> dict[str, Any]:
    """Direct Onset-Consonant Cracking for all unresolved queue signs + 5 EXP12/14 conflict signs."""
    t0 = time.time()
    real_rmap = struct["phonogram_map"]
    target_spans = struct["o3_target_spans"]
    occurrences = struct["target_sign_occurrences"]
    sign_h4 = struct["sign_harmony_class"]
    conflict_chars = struct["conflict_chars"]

    # Anchor similarity thresholds for O3 (strict!)
    # L=2: single anchor block must score >= 0.90 (very tight)
    # L=3: 2 anchor blocks must average >= 0.82 (each >= 0.72)
    # L=4: 3 anchor blocks must average >= 0.78 (each >= 0.65)
    O3_ANCHOR_THRESH = {
        2: (0.90, 0.90),
        3: (0.82, 0.72),
        4: (0.78, 0.65),
    }

    # Pre-collect unique anchor blocks & target blocks
    all_bt: set[tuple[str, ...]] = set()
    for sp in target_spans:
        for bi, b in enumerate(sp["char_blocks"]):
            if bi != sp["mask_pos"]:
                all_bt.add(b)
        if sp["last_stem_chars"] is not None and sp["mask_pos"] != sp["L"] - 1:
            all_bt.add(sp["last_stem_chars"])
    bt_list = list(all_bt)

    def _scan_o3(rmap: dict[str, str], detailed: bool = False):
        blk_syl = {}
        for bt in bt_list:
            col = collapse_kss_phonetics([rmap[c] for c in bt])
            blk_syl[bt] = col if is_plausible_cn_syllable_block(col, len(bt)) else None

        best_per_target: dict[str, float] = defaultdict(float)
        hits_by_target: dict[str, list[dict[str, Any]]] = defaultdict(list)

        for sp in target_spans:
            L = sp["L"]
            mp = sp["mask_pos"]
            tch = sp["target_char"]
            min_m, min_s = O3_ANCHOR_THRESH[L]

            anchor_positions = [p for p in range(L) if p != mp]
            anc_syls_full = tuple(blk_syl[sp["char_blocks"][p]] for p in anchor_positions)
            if any(s is None for s in anc_syls_full):
                continue

            cands = [anc_syls_full]
            if sp["last_stem_chars"] is not None and mp != L - 1:
                s_last = blk_syl[sp["last_stem_chars"]]
                if s_last is not None:
                    alt = anc_syls_full[:-1] + (s_last,)
                    if alt != anc_syls_full:
                        cands.append(alt)

            masked_chars = sp["char_blocks"][mp]
            span_best = None
            span_best_score = 0.0

            for st in cands:
                anc_matches = onom_idx.match_masked_anchors(L, mp, st, min_mean=min_m, min_syl=min_s)
                if not anc_matches:
                    continue
                for ei, mean_anc in anc_matches:
                    ent = onom_idx.entries[ei]
                    vl = ent["liao_variants"]

                    # Check intra-block consistency with target Chinese syllable at position mp
                    target_cn_syl = ent["liao_syls"][mp]
                    cons, role, inferred = _infer_target_constraint(tch, masked_chars, target_cn_syl, rmap)
                    if not cons:
                        # Also try documented Liao variants at position mp
                        for alt_syl in vl[mp][1:]:
                            cons, role, inferred = _infer_target_constraint(tch, masked_chars, alt_syl, rmap)
                            if cons:
                                target_cn_syl = alt_syl
                                break
                    if not cons:
                        continue

                    # Composite rank score rewards longer anchored context (L=3,4 > L=2)
                    composite = round(mean_anc + 0.08 * (L - 2), 4)
                    if composite > span_best_score:
                        span_best_score = composite
                        if detailed:
                            span_best = {
                                "doc_id": sp["doc_id"],
                                "short_id": sp["short_id"],
                                "line_no": sp["line_no"],
                                "L": L,
                                "mask_pos": mp,
                                "raw_tokens": " ".join(sp["raw_tokens"]),
                                "kss_readings": " ".join(sp["readings"]),
                                "masked_block_chars": [cp_hex(c) for c in masked_chars],
                                "zh": ent["zh"],
                                "zh_target_char": ent["zh"][mp],
                                "category": ent["category"],
                                "gloss": ent["gloss"],
                                "liao_syls": ent["liao_syls"],
                                "proposed_target_syl": target_cn_syl,
                                "proposed_onset": _get_decomp(target_cn_syl)[1] or "ZERO",
                                "proposed_onset_class": _get_decomp(target_cn_syl)[0],
                                "constraint_role": role,
                                "inferred_constraint": inferred,
                                "anchor_mean_sim": round(mean_anc, 4),
                                "composite_score": composite,
                            }

            if span_best_score > 0:
                if span_best_score > best_per_target[tch]:
                    best_per_target[tch] = span_best_score
                if detailed and span_best is not None:
                    hits_by_target[tch].append(span_best)

        return best_per_target, hits_by_target

    real_best, real_hits_by_target = _scan_o3(real_rmap, detailed=True)

    # 1,000-permutation reading-shuffle null for O3 false-positive calibration!
    # Shuffle all known phonograms appearing in O3 anchor/masked blocks (leaving target signs masked!)
    active_chars = sorted({
        c for sp in target_spans
        for b in sp["char_blocks"]
        for c in b
        if c in real_rmap
    })
    active_vals = [real_rmap[c] for c in active_chars]
    null_scores_by_target: dict[str, list[float]] = {ch: [] for ch in real_hits_by_target}
    null_n_signs_hit: list[int] = []
    null_n_l34_signs_hit: list[int] = []

    for _ in range(n_perm):
        shuf_map = dict(zip(active_chars, rng.permutation(active_vals)))
        bpt, _ = _scan_o3(shuf_map, detailed=False)
        null_n_signs_hit.append(len(bpt))
        null_n_l34_signs_hit.append(sum(1 for sc in bpt.values() if sc >= 0.90))
        for ch in null_scores_by_target:
            null_scores_by_target[ch].append(bpt.get(ch, 0.0))

    # Build comprehensive audited dossiers for EVERY target sign (both hits AND honest misses!)
    audited_conflicts: list[dict[str, Any]] = []
    audited_unresolved_hits: list[dict[str, Any]] = []
    audited_unresolved_misses: list[dict[str, Any]] = []

    all_corpus_targets = sorted(
        (struct["unresolved_chars"] | conflict_chars) & set(occurrences.keys()),
        key=lambda c: -len(occurrences[c]),
    )

    for ch in all_corpus_targets:
        e = lex_entries[ch]
        cp = e["codepoint"]
        is_conflict = ch in conflict_chars
        occs = occurrences[ch]
        hits = sorted(real_hits_by_target.get(ch, []), key=lambda x: (-x["composite_score"], -x["L"]))

        existing_prop = None
        if is_conflict:
            existing_prop = (e.get("exp08_26_proposals") or {}).get("reading_or_gloss") or (e.get("ronatas2026_full_sec19_1") or {}).get("reading_clean")

        if hits:
            top = hits[0]
            null_arr = np.array(null_scores_by_target[ch], dtype=float)
            perm_p = float((np.sum(null_arr >= top["composite_score"]) + 1) / (n_perm + 1))
            null_hit_rate = float(np.mean(null_arr > 0))
            harm_audit = _audit_harmony_consistency(ch, top["proposed_target_syl"], occs, sign_h4, real_rmap)

            # Check if multiple independent witness frames agree on the same onset class!
            onset_votes = Counter(h["proposed_onset_class"] for h in hits)
            top_onset_cls, top_onset_cnt = onset_votes.most_common(1)[0]
            l34_hits = [h for h in hits if h["L"] >= 3]

            # Honest verdict assignment
            if perm_p <= 0.05 and harm_audit["harmony_verdict"] != "CONFLICT" and (len(l34_hits) >= 1 or top_onset_cnt >= 2):
                verdict = "STRONG_ONSET_CANDIDATE"
            elif perm_p <= 0.15 and harm_audit["harmony_verdict"] != "CONFLICT":
                verdict = "PLAUSIBLE_ONSET_LEAD"
            elif harm_audit["harmony_verdict"] == "CONFLICT":
                verdict = "HARMONY_CONFLICT_REJECTED"
            else:
                verdict = "HIGH_FPR_NOISE_REJECTED"

            dossier = {
                "codepoint": cp,
                "char": ch,
                "kane_no": (e.get("kane2009") or {}).get("kane_no"),
                "group": "EXP12_14_CONFLICT" if is_conflict else "UNRESOLVED_QUEUE",
                "existing_rt2026_proposal": existing_prop,
                "corpus_freq": len(occs),
                "n_o3_candidate_witnesses": len(hits),
                "n_l34_witnesses": len(l34_hits),
                "top_witness": top,
                "onset_class_votes": dict(onset_votes),
                "harmony_cv_vc_audit": harm_audit,
                "perm_p": round(perm_p, 5),
                "perm_any_hit_fpr": round(null_hit_rate, 4),
                "verdict": verdict,
                "other_corpus_contexts_sample": [
                    f"{o['short_id']} L{o['line_no']:02d}: {o['left_ctx']} | {o['reading']} | {o['right_ctx']}"
                    for o in occs[:6]
                ],
                "top3_witnesses": hits[:3],
            }
            if is_conflict:
                audited_conflicts.append(dossier)
            else:
                audited_unresolved_hits.append(dossier)
        else:
            # Honest miss report
            harm_summary = _audit_harmony_consistency(ch, "i", occs, sign_h4, real_rmap)
            miss = {
                "codepoint": cp,
                "char": ch,
                "kane_no": (e.get("kane2009") or {}).get("kane_no"),
                "group": "EXP12_14_CONFLICT" if is_conflict else "UNRESOLVED_QUEUE",
                "existing_rt2026_proposal": existing_prop,
                "corpus_freq": len(occs),
                "n_o3_candidate_witnesses": 0,
                "corpus_nb_h4": harm_summary["corpus_nb_h4"],
                "verdict": "NO_ANCHORED_CHINESE_FRAME_HIT",
                "other_corpus_contexts_sample": [
                    f"{o['short_id']} L{o['line_no']:02d}: {o['left_ctx']} | {o['reading']} | {o['right_ctx']}"
                    for o in occs[:4]
                ],
            }
            if is_conflict:
                audited_conflicts.append(miss)
            else:
                audited_unresolved_misses.append(miss)

    # Sort hits by verdict priority then perm_p
    v_order = {
        "STRONG_ONSET_CANDIDATE": 0,
        "PLAUSIBLE_ONSET_LEAD": 1,
        "HARMONY_CONFLICT_REJECTED": 2,
        "HIGH_FPR_NOISE_REJECTED": 3,
        "NO_ANCHORED_CHINESE_FRAME_HIT": 4,
    }
    audited_unresolved_hits.sort(key=lambda d: (v_order.get(d["verdict"], 9), d["perm_p"], -d["corpus_freq"]))
    audited_conflicts.sort(key=lambda d: (v_order.get(d["verdict"], 9), d.get("perm_p", 1.0)))

    verdict_counts_all = Counter(
        d["verdict"] for d in (audited_conflicts + audited_unresolved_hits + audited_unresolved_misses)
    )
    obs_signs_hit = len(real_hits_by_target)
    obs_l34_hit = sum(1 for sc in real_best.values() if sc >= 0.90)

    return {
        "runtime_sec": round(time.time() - t0, 2),
        "n_perm": n_perm,
        "n_total_target_signs_in_corpus": len(all_corpus_targets),
        "n_o3_masked_spans_scanned": len(target_spans),
        "n_signs_with_anchored_hit": obs_signs_hit,
        "null_mean_signs_with_hit": round(float(np.mean(null_n_signs_hit)), 2),
        "p_signs_with_hit": round(float((np.sum(np.array(null_n_signs_hit) >= obs_signs_hit) + 1) / (n_perm + 1)), 5),
        "n_signs_with_strong_l34_hit": obs_l34_hit,
        "null_mean_strong_l34_hit": round(float(np.mean(null_n_l34_signs_hit)), 2),
        "p_strong_l34_hit": round(float((np.sum(np.array(null_n_l34_signs_hit) >= obs_l34_hit) + 1) / (n_perm + 1)), 5),
        "verdict_counts": dict(verdict_counts_all),
        "conflict_signs_audit": audited_conflicts,
        "unresolved_hits_audit": audited_unresolved_hits,
        "unresolved_misses_count": len(audited_unresolved_misses),
        "unresolved_misses_top10": audited_unresolved_misses[:10],
    }


# ---------------------------------------------------------------------------
# 7. Publication-Quality Figure Renderer (exp17_liaoshi_cross_bio.png)
# ---------------------------------------------------------------------------
def render_figure(metrics: dict[str, Any], out_png: pathlib.Path) -> None:
    plt.rcParams.update({
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans", "Arial"],
        "axes.unicode_minus": False,
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.9,
    })

    fig = plt.figure(figsize=(16.5, 6.2), dpi=180, facecolor="white")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.25, 1.0, 1.05], wspace=0.34)

    # --- Panel A: Cross-Biography Control Matrix (Row-Z Heatmap) ---
    ax0 = fig.add_subplot(gs[0, 0])
    o2_full = metrics["module_o2_cross_biography"]["full_panel"]
    o2_core = metrics["module_o2_cross_biography"]["core_exact_panel"]
    Z = np.array(o2_full["matrix_row_z"], dtype=float)
    S = np.array(o2_full["matrix_raw_normalized"], dtype=float)
    M = Z.shape[0]
    ep_lbls = [s.replace("_1092", "\n1092").replace("_1101", "\n1101").replace("_1078", "\n1078").replace("_1134", "\n1134").replace("_1091", "\n1091").replace("_1100", "\n1100").replace("_1114", "\n1114") for s in o2_full["epitaph_labels"]]
    bio_lbls = [b.replace("LS_", "LS ").replace("JS_", "JS ").replace("_", " ") for b in o2_full["bio_labels"]]

    im = ax0.imshow(Z, cmap="RdYlBu_r", vmin=-1.5, vmax=2.2, aspect="auto")
    ax0.set_xticks(range(M))
    ax0.set_xticklabels(ep_lbls, fontsize=7.5, rotation=32, ha="right")
    ax0.set_yticks(range(M))
    ax0.set_yticklabels(bio_lbls, fontsize=7.8)
    ax0.set_title(
        f"A. Cross-Biography Control Matrix (Champollion Test)\n"
        f"Core 4×4 Diag Adv Z={o2_core['diag_advantage_z']:+.2f} (p_read={o2_core['p_reading_shuffle_z']:.4f}) | "
        f"Full 8×8 Z={o2_full['diag_advantage_z']:+.2f} (p={o2_full['p_reading_shuffle_z']:.4f})",
        fontsize=8.6,
        fontweight="bold",
        pad=10,
    )
    ax0.set_xlabel("KSS Epitaph (Target Inscription)", fontsize=8.5, fontweight="bold")
    ax0.set_ylabel("Liao Shi / Jin Shi Biography", fontsize=8.5, fontweight="bold")

    # Annotate cells and highlight diagonal with crisp gold/black frames
    for i in range(M):
        for j in range(M):
            val_z = Z[i, j]
            val_s = S[i, j]
            txt_col = "white" if abs(val_z) > 1.25 else "#0f172a"
            ax0.text(j, i, f"{val_z:+.1f}\n({val_s:.2f})", ha="center", va="center", fontsize=6.4, color=txt_col, fontweight="bold" if i == j else "normal")
        rect = plt.Rectangle((i - 0.48, i - 0.48), 0.96, 0.96, fill=False, edgecolor="#111827", linewidth=2.0)
        ax0.add_patch(rect)
    cbar = fig.colorbar(im, ax=ax0, fraction=0.045, pad=0.03)
    cbar.set_label("Row-Standardized Z-Score", fontsize=7.5)
    cbar.ax.tick_params(labelsize=7)

    # --- Panel B: O1 Multi-Block Enrichment & Tier C Unlocked by Category ---
    ax1 = fig.add_subplot(gs[0, 1])
    o1 = metrics["module_o1_multiblock_scan"]
    tc = o1["tierc_unlocking"]
    cat_short = {
        "OFFICIAL_TITLE": "Official\nTitles",
        "PREFECTURE_TOPONYM": "Prefectures &\nToponyms",
        "REIGN_ERA_DYNASTY": "Reign Eras &\nDynasties",
        "BIOGRAPHICAL_PERSON_CLAN": "Biographical\nPersons/Clans",
    }
    cats = list(cat_short.keys())
    obs_toks = [o1["by_category"][c]["tokens"]["observed"] for c in cats]
    null_toks = [o1["by_category"][c]["tokens"]["null_mean"] for c in cats]
    tierc_cnts = [tc["by_category"].get(c, 0) for c in cats]

    x = np.arange(len(cats))
    w = 0.27
    b1 = ax1.bar(x - w, obs_toks, width=w, color="#1d4ed8", label="Observed Span Hits")
    b2 = ax1.bar(x, null_toks, width=w, color="#94a3b8", label="1,000-Perm Null Mean")
    b3 = ax1.bar(x + w, tierc_cnts, width=w, color="#059669", label="Unique Tier C Blocks Unlocked")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax1.text(bar.get_x() + bar.get_width() / 2, h + max(obs_toks + [10]) * 0.015, f"{int(round(h))}", ha="center", va="bottom", fontsize=7.2, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels([cat_short[c] for c in cats], fontsize=8)
    ax1.set_ylabel("Count (Instances / Blocks)", fontsize=8.5, fontweight="bold")
    ax1.set_title(
        f"B. Liao/Jin Onomasticon Hits & Tier C Unlocking\n"
        f"Overall Enr={o1['overall_tokens']['enrichment']}× (p={o1['overall_tokens']['perm_p']:.4f}) | "
        f"Tier C Unlocked: {tc['unlocked_tierc_blocks_all_calibrated']}/{tc['baseline_total_tierc_blocks']} ({tc['unlocked_tierc_pct_all_calibrated']}%)",
        fontsize=8.6,
        fontweight="bold",
        pad=10,
    )
    ax1.legend(fontsize=7.3, loc="upper right", frameon=True)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.set_axisbelow(True)

    # --- Panel C: Length Enrichment + O3 Onset Cracking Audit Summary ---
    ax2 = fig.add_subplot(gs[0, 2])
    lens = ["2", "3", "4"]
    enrs = [o1["by_length"][L]["tokens"]["enrichment"] for L in lens]
    fprs = [100.0 * o1["by_length"][L]["tokens"]["empirical_fpr"] for L in lens]
    pvals = [o1["by_length"][L]["tokens"]["perm_p"] for L in lens]
    lx = np.arange(len(lens))
    colors = ["#3b82f6", "#7c3aed", "#db2777"]
    bars = ax2.bar(lx, enrs, width=0.52, color=colors, edgecolor="#1e293b", linewidth=0.8)
    ax2.axhline(1.0, color="#64748b", linestyle="--", linewidth=1.0, label="Null Baseline (1.0×)")
    for idx_b, (bar, fpr, pv) in enumerate(zip(bars, fprs, pvals)):
        h = bar.get_height()
        cap = min(h, 50.0)
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            h + max(enrs + [2.0]) * 0.03,
            f"{h:.2f}×\nFPR={fpr:.1f}%\np={pv:.4f}",
            ha="center",
            va="bottom",
            fontsize=7.6,
            fontweight="bold",
        )
    ax2.set_xticks(lx)
    ax2.set_xticklabels(["2-Block\nSpans", "3-Block\nSpans", "4-Block\nSpans"], fontsize=8.5, fontweight="bold")
    ax2.set_ylabel("Permutation Enrichment (Obs / Null Mean)", fontsize=8.5, fontweight="bold")
    ax2.set_ylim(0, max(enrs + [2.0]) * 1.28)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.set_axisbelow(True)

    o3 = metrics["module_o3_onset_cracking"]
    vc = o3["verdict_counts"]
    n_strong = vc.get("STRONG_ONSET_CANDIDATE", 0)
    n_plaus = vc.get("PLAUSIBLE_ONSET_LEAD", 0)
    ax2.set_title(
        f"C. Multi-Block Enrichment by Span Length\n"
        f"O3 Onset Cracking: {n_strong} Strong, {n_plaus} Plausible Leads (p_L34={o3['p_strong_l34_hit']:.4f})",
        fontsize=8.6,
        fontweight="bold",
        pad=10,
    )

    # Subtle summary callout box inside Panel C
    top_l4 = o1["top_discoveries_by_length"].get("4", [])[:2]
    top_l3 = o1["top_discoveries_by_length"].get("3", [])[:2]
    lines_box = ["Top Calibrated Anchors:"]
    for d in top_l4 + top_l3:
        lines_box.append(f"• {d['zh']} ({d['gloss'][:18]}) sim={d['sim']:.2f}")
    if len(lines_box) > 1:
        ax2.text(
            0.03, 0.96, "\n".join(lines_box),
            transform=ax2.transAxes,
            va="top", ha="left", fontsize=6.7,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8fafc", edgecolor="#cbd5e1", alpha=0.92),
        )

    fig.suptitle(
        f"EXP17: Liao Shi & Jin Shi Historical Onomasticon Cracking ({metrics['onomasticon_summary']['n_total_entities']:,} Entities, "
        f"{metrics['corpus_summary']['n_documents']} Inscriptions, {metrics['corpus_summary']['total_legible_blocks']:,} Blocks, 1,000 Permutations)",
        fontsize=11.0,
        fontweight="bold",
        y=0.99,
    )
    plt.subplots_adjust(top=0.83, bottom=0.16, left=0.08, right=0.98)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 8. Main Entrypoint
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="EXP17: Liao Shi Onomasticon & Onset-Consonant Cracking")
    parser.add_argument(
        "--corpus",
        type=pathlib.Path,
        default=None,
        help="Path to corpus JSON (defaults to corpus_v4_scaled.json if present, else corpus_v3_expanded.json)",
    )
    parser.add_argument("--n-perm", type=int, default=1000, help="Number of permutations (default: 1000)")
    parser.add_argument("--rebuild-onomasticon", action="store_true", help="Rebuild liao_jin_onomasticon.json from scratch cache")
    args = parser.parse_args()

    if args.corpus is not None:
        corpus_path = args.corpus
    elif (PROC_DIR / "corpus_v4_scaled.json").exists():
        corpus_path = PROC_DIR / "corpus_v4_scaled.json"
    else:
        corpus_path = PROC_DIR / "corpus_v3_expanded.json"

    if args.rebuild_onomasticon or not ONOM_PATH.exists():
        from experiments.exp17_liaoshi_onomasticon_cracking.build_onomasticon import build_onomasticon
        onom_data = build_onomasticon()
    else:
        onom_data = json.loads(ONOM_PATH.read_text(encoding="utf-8"))

    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    lex_entries = json.loads(LEX_PATH.read_text(encoding="utf-8"))["entries"]

    rng = np.random.default_rng(SEED)
    print(f"[EXP17] Corpus: {corpus_path.name} ({len(corpus['documents'])} docs) | Onomasticon: {onom_data['summary']['n_total_entities']} entities | n_perm={args.n_perm}", flush=True)

    t_start = time.time()
    onom_idx = IndexedOnomasticon(onom_data["entries"])
    struct = extract_corpus_structures(corpus, lex_entries)
    print(
        f"[EXP17] Extracted spans: L2={len(struct['o1_spans_by_len'][2])}, "
        f"L3={len(struct['o1_spans_by_len'][3])}, L4={len(struct['o1_spans_by_len'][4])}, "
        f"O3_masked={len(struct['o3_target_spans'])} | Baseline Tier C={struct['baseline_tier_counts'].get(TIER_C, 0)}",
        flush=True,
    )

    m_o1 = run_module_o1(struct, onom_idx, n_perm=args.n_perm, rng=rng)
    print(
        f"[EXP17-O1] Done in {m_o1['runtime_sec']}s | Overall tokens={m_o1['overall_tokens']['observed']} "
        f"(null={m_o1['overall_tokens']['null_mean']}, enr={m_o1['overall_tokens']['enrichment']}x, p={m_o1['overall_tokens']['perm_p']}) | "
        f"Tier C unlocked={m_o1['tierc_unlocking']['unlocked_tierc_blocks_all_calibrated']} ({m_o1['tierc_unlocking']['unlocked_tierc_pct_all_calibrated']}%)",
        flush=True,
    )

    m_o2 = run_module_o2(struct, onom_data, onom_idx, n_perm=args.n_perm, rng=rng)
    c4 = m_o2["core_exact_panel"]
    f8 = m_o2["full_panel"]
    print(
        f"[EXP17-O2] Done in {m_o2['runtime_sec']}s | Core 4x4 diag_adv_z={c4['diag_advantage_z']:+.3f} "
        f"(rank1={c4['rank1_hits']}/4, p_assign={c4['p_assign_shuffle_z']}, p_read={c4['p_reading_shuffle_z']}) | "
        f"Full 8x8 diag_adv_z={f8['diag_advantage_z']:+.3f} (rank1={f8['rank1_hits']}/8, p_assign={f8['p_assign_shuffle_z']}, p_read={f8['p_reading_shuffle_z']})",
        flush=True,
    )

    m_o3 = run_module_o3(struct, lex_entries, onom_idx, n_perm=args.n_perm, rng=rng)
    print(
        f"[EXP17-O3] Done in {m_o3['runtime_sec']}s | Signs with hit={m_o3['n_signs_with_anchored_hit']} "
        f"(null={m_o3['null_mean_signs_with_hit']}, p={m_o3['p_signs_with_hit']}) | "
        f"Verdicts={m_o3['verdict_counts']}",
        flush=True,
    )

    metrics = {
        "experiment": "exp17_liaoshi_onomasticon_cracking",
        "seed": SEED,
        "corpus_used": corpus_path.name,
        "total_runtime_sec": round(time.time() - t_start, 2),
        "corpus_summary": {
            "n_documents": len(corpus["documents"]),
            "total_legible_blocks": sum(d["n_legible_blocks"] for d in struct["doc_records"].values()),
            "total_phonetic_blocks": sum(d["n_phonetic_blocks"] for d in struct["doc_records"].values()),
            "baseline_tier_counts": struct["baseline_tier_counts"],
        },
        "onomasticon_summary": onom_data["summary"],
        "module_o1_multiblock_scan": m_o1,
        "module_o2_cross_biography": m_o2,
        "module_o3_onset_cracking": m_o3,
    }

    metrics_path = EXP_DIR / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    fig_path = EXP_DIR / "exp17_liaoshi_cross_bio.png"
    render_figure(metrics, fig_path)
    print(f"[EXP17] Saved {metrics_path.name} and {fig_path.name} in {metrics['total_runtime_sec']}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
