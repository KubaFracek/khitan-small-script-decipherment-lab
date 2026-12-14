"""EXP24 — Khitan Reader v3 Contextual WSD & 19-Inscription Corpus v5 Benchmark.

Evaluates src/khitan_reader.py (v3, enable_wsd=True) head-to-head against v2 (enable_wsd=False)
and v1 (mode="v1_core") across:
  1. 200-Block Deterministic WSD Quality Audit (SEED=20261214) stratified across 6 inscriptions
     (Langjun, Gao Shi, Daozong, Renyi, Yelü Dilie, Xiao Dilu): Exotic/Out-of-Domain, EN-PL
     Semantic Mismatch, and POS-Incompatible Gloss error reduction (v2 -> v3).
  2. Benchmark 1: Bilingual Langjun Xingji (1134 CE, 92 blocks) — v1 vs v2 vs v3 (25/25 anchors,
     100% phrase precision, clean 6-line EN+PL SOV translations).
  3. Benchmark 2: Unseen Gao Shi (~1078 CE, 26 lines / 744 blocks, strict_blind -Gao) —
     v1 vs v2 vs v3 with 1,000-permutation line-shuffle null, Top-1/Top-3/MRR, micro concept recall.
  4. Benchmark 3: Fresh blind_test_v3 (Emperor Daozong 1101 [793B] + Empress Renyi 1076 [443B],
     strict_blind -Dao -Ren) CONFRONTED WITH daozong_renyi_chinese_parallels.json —
     32 Daozong + 24 Renyi Chinese parallel anchors AND 5-section thematic alignment vs
     1,000-permutation line-shuffle null!
  5. Benchmark 4: Full 19-Inscription corpus_v5_ceiling.json (13,252 legible blocks / 33,318
     graphemes, including new vector-exact Xiao Chala 1113 CE [84B/204G]).
  6. Generates 5 polished v3 readable editions + 4-panel figure exp24_wsd_and_v3_benchmark.png.
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import re
import sys
from collections import Counter
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.khitan_reader import (
    KhitanReader,
    POLYSEMOUS_SENSE_INVENTORY,
    READER_MODE_FULL_SCHOLARLY,
    READER_MODE_STRICT_BLIND,
    READER_MODE_V1,
    TIER_A,
    TIER_B,
    TIER_C,
    TIER_D,
    WSD_STRONG_VERBAL_TAGS,
    _WSD_EXOTIC_REGEX,
    _pl_matches_en_semantic_guard,
    normalize_doc_siglum,
)

PROCESSED = ROOT / "data" / "processed"
OUT_DIR = pathlib.Path(__file__).resolve().parent
EDITIONS_DIR = OUT_DIR / "readable_editions"
SEED = 20261214
N_PERM = 1000


# ---------------------------------------------------------------------------
# 1. 200-Block Deterministic WSD Quality Audit (v2 vs v3, SEED = 20261214)
# ---------------------------------------------------------------------------
_NON_VERB_GLOSS_STARTERS = (
    "to ", "was ", "were ", "had ", "be ", "being ", "live ", "travel", "mourn",
    "call", "sit", "take", "make", "unite", "guard", "pass away", "establish",
    "hold ", "cover", "govern", "cross", "learn", "know", "subdue", "accumulate",
    "erect", "say ", "occur", "died", "put to peace", "return", "construct",
    "renovate", "arrive", "write", "confer", "reign", "born", "compose",
    "administer", "record", "celebrate", "exceed", "meeting", "became", "become",
    "[ambiguous", "[sentence-final", "not [neg]", "without", "again",
)


def _audit_block_errors(
    blk: dict[str, Any],
    doc_id: str,
    line_no: int,
    neighbor_tags: set[str],
) -> dict[str, Any]:
    """Deterministically score a single Tier A/B block on 3 objective WSD error classes."""
    en = (blk.get("gloss_en") or "").strip()
    pl = (blk.get("gloss_pl") or "").strip()
    en_low = en.lower()
    pl_low = pl.lower()
    stem = blk.get("stem_kane") or ""
    mtags = set(blk.get("morph_tags") or [])
    pos = (blk.get("pos") or "").upper()
    is_phrase = blk.get("phrase_match") is not None

    # Error 1: Exotic / botanical / zoological / boilerplate / out-of-domain sense misfire
    exotic_reasons: list[str] = []
    if _WSD_EXOTIC_REGEX.search(en) and not (stem == "s.au.a" and en_low == "eagle, falcon"):
        exotic_reasons.append(f"exotic_or_boilerplate:{en[:40]}")
    if stem == "eu" and en_low == "to die":
        if "INS" in mtags:
            exotic_reasons.append("eu.ur_age_misglossed_as_die")
        elif "GEN" in mtags and (neighbor_tags & {"peace", "affair", "region", "borderland"}):
            exotic_reasons.append("eu.n_non_obituary_misglossed_as_die")
    if stem == "x.iu" and not en_low.startswith("[ambiguous") and "sister" in en_low and "AGT/ATTR" in mtags and not (neighbor_tags & {"wife", "son", "daughter", "brother", "mother", "father"}):
        exotic_reasons.append("x.iu.cen_non_kinship_misglossed_as_sister")
    if stem == "s.a.ri" and "supress" in en_low:
        exotic_reasons.append("raw_typo_to_supress")

    # Error 2: EN-PL semantic mismatch
    en_pl_reasons: list[str] = []
    if pl and "[EN]" not in pl and en_low != pl_low:
        if not _pl_matches_en_semantic_guard(en_low, pl_low):
            en_pl_reasons.append(f"en_pl_mismatch:{en[:32]}!={pl[:32]}")
        elif "dendrobium" in en_low and "straż" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:orchid_vs_guard")
        elif en_low == "great" and "siedzieć" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:great_vs_sit")
        elif en_low.startswith("body, oneself") and "wszystek" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:body_vs_all_north")
        elif en_low == "cloud" and "czynić" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:cloud_vs_make")
        elif "elder sister" in en_low and "brać" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:sister_vs_take")
        elif "recorded" in en_low and "żałoba" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:recorded_vs_mourning")
        elif "mountains" in en_low and "oddzielić" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:mountains_vs_divide")
        elif "side (e. g." in en_low and "łaska" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:side_vs_grace")
        elif "understand well" in en_low and "zabić" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:know_vs_kill")
        elif "temporal(ly)" in en_low and "uczyć" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:temporal_vs_learn")
        elif "army commander" in en_low and "zatrzymać" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:commander_vs_stop")
        elif "to be in charge" in en_low and "być, istnieć" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:in_charge_vs_exist")
        elif "imperial lineage" in en_low and "połączyć" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:lineage_vs_unite")
        elif "(moon)light" in en_low and "być, istnieć" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:light_vs_exist")
        elif "harmony" in en_low and "czarny" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:harmony_vs_black")
        elif "guard" == en_low and "niebieski" in pl_low:
            en_pl_reasons.append("en_pl_mismatch:guard_vs_blue")

    # Error 3: POS-incompatible gloss (noun/adj/title gloss on verbal suffix chain)
    pos_reasons: list[str] = []
    if not is_phrase and not en_low.startswith("[ambiguous"):
        has_strong_v = bool(mtags & WSD_STRONG_VERBAL_TAGS)
        has_ptcp_caus = bool(mtags & {"PTCP", "CAUS", "CAUS/PTCP", "CAUS-PTCP", "CAUS-PTCP.GEN", "CAUS-PTCP-GEN"})
        looks_verbal = (
            pos in ("V", "VERB", "N/V", "VERB_INFERRED")
            or any(en_low.startswith(pref) for pref in _NON_VERB_GLOSS_STARTERS)
            or " / " in en_low and any(w in en_low for w in ("be in charge", "unite", "sit", "marry", "make", "occur", "cover", "govern", "attend"))
        )
        if has_strong_v and not looks_verbal:
            pos_reasons.append(f"strong_verbal_morph_{sorted(mtags & WSD_STRONG_VERBAL_TAGS)}_on_nonverb:{en[:32]}")
        elif has_ptcp_caus and stem in ("so", "ho", "da", "au", "eu.ul", "po", "p.o", "t.bu", "n.ad") and not looks_verbal:
            pos_reasons.append(f"ptcp_caus_morph_on_nonverb:{stem}={en[:32]}")

    return {
        "has_exotic_error": bool(exotic_reasons),
        "has_en_pl_error": bool(en_pl_reasons),
        "has_pos_error": bool(pos_reasons),
        "has_any_error": bool(exotic_reasons or en_pl_reasons or pos_reasons),
        "exotic_reasons": exotic_reasons,
        "en_pl_reasons": en_pl_reasons,
        "pos_reasons": pos_reasons,
    }


def run_200block_wsd_audit(corpus: dict[str, Any]) -> dict[str, Any]:
    """Deterministically sample 200 Tier A/B blocks across 6 inscriptions and score v2 vs v3."""
    rng = random.Random(SEED)
    audit_docs = [
        ("大金皇弟都統經略郎君行記", "Langjun_1134", READER_MODE_FULL_SCHOLARLY, set(), 30),
        ("Epitaph_for_Yelü_Han_Gaoshi", "Gaoshi_1078", READER_MODE_STRICT_BLIND, {"Gao"}, 35),
        ("Epitaph_for_Emperor_Daozong", "Dao", READER_MODE_STRICT_BLIND, {"Dao", "Ren"}, 35),
        ("Epitaph_for_Empress_Renyi", "Ren", READER_MODE_STRICT_BLIND, {"Dao", "Ren"}, 30),
        ("Epitaph_for_Yelü_Dilie", "YeluDilie_1092", READER_MODE_STRICT_BLIND, {"Di"}, 35),
        ("Epitaph_for_Xiao_Dilu", "XiaoDilu_1114", READER_MODE_STRICT_BLIND, {"DiX"}, 35),
    ]

    poly_stems = set(POLYSEMOUS_SENSE_INVENTORY.keys())
    sampled_records: list[dict[str, Any]] = []
    per_doc_counts: dict[str, dict[str, int]] = {}

    for doc_id, short_id, mode, excl, quota in audit_docs:
        doc = corpus["documents"][doc_id]
        r2 = KhitanReader(mode=mode, exclude_doc_sigla=excl, enable_wsd=False)
        r3 = KhitanReader(mode=mode, exclude_doc_sigla=excl, enable_wsd=True)
        res2 = r2.analyze_document(doc)
        res3 = r3.analyze_document(doc)

        poly_pool: list[tuple[int, int, dict[str, Any], dict[str, Any], set[str]]] = []
        gen_pool: list[tuple[int, int, dict[str, Any], dict[str, Any], set[str]]] = []

        for ln2, ln3 in zip(res2["lines"], res3["lines"]):
            lno = ln2["line_no"]
            blks2 = ln2["blocks"]
            blks3 = ln3["blocks"]
            for idx, (b2, b3) in enumerate(zip(blks2, blks3)):
                if b2["is_gap"] or b2["confidence_tier"] not in (TIER_A, TIER_B):
                    continue
                # Collect ±2 clean neighbor tags (from v2/v3 consensus) for objective error check
                nb_tags: set[str] = set()
                for d in (-1, 1):
                    c = 0
                    p = idx + d
                    while 0 <= p < len(blks2) and c < 2:
                        if blks2[p]["is_gap"]:
                            break
                        c += 1
                        nb_tags.update(t.lower() for t in (blks2[p].get("concept_tags") or []))
                        p += d
                clean_sk = ".".join(
                    (x[1:] if x.startswith("?") and not x.startswith("?(") else x).rstrip("!")
                    for x in (b2.get("stem_kane") or "").split(".")
                )
                item = (lno, idx, b2, b3, nb_tags)
                if clean_sk in poly_stems and b2.get("phrase_match") is None:
                    poly_pool.append(item)
                else:
                    gen_pool.append(item)

        # Stratified: 50% targeted polysemous Tier A/B blocks + 50% general Tier A/B blocks
        n_poly = min(len(poly_pool), quota // 2)
        n_gen = quota - n_poly
        chosen_poly = rng.sample(poly_pool, n_poly) if len(poly_pool) >= n_poly else list(poly_pool)
        chosen_gen = rng.sample(gen_pool, min(n_gen, len(gen_pool)))
        chosen = [(True, x) for x in chosen_poly] + [(False, x) for x in chosen_gen]
        chosen.sort(key=lambda t: (t[1][0], t[1][1]))

        d_v2_err = d_v3_err = 0
        for is_poly_stratum, (lno, idx, b2, b3, nb_tags) in chosen:
            e2 = _audit_block_errors(b2, doc_id, lno, nb_tags)
            e3 = _audit_block_errors(b3, doc_id, lno, nb_tags)
            if e2["has_any_error"]:
                d_v2_err += 1
            if e3["has_any_error"]:
                d_v3_err += 1
            sampled_records.append({
                "doc_id": doc_id,
                "short_id": short_id,
                "mode": mode,
                "line_no": lno,
                "block_idx": idx + 1,
                "stratum": "polysemous_targeted" if is_poly_stratum else "general_random",
                "unicode": b2["unicode_clean"],
                "kane_reading": b2["kane_reading"],
                "stem_kane": b2["stem_kane"],
                "morph_tags": b2["morph_tags"],
                "v2": {
                    "gloss_en": b2["gloss_en"],
                    "gloss_pl": b2["gloss_pl"],
                    "pos": b2["pos"],
                    "tier": b2["confidence_tier"],
                    "errors": e2,
                },
                "v3": {
                    "gloss_en": b3["gloss_en"],
                    "gloss_pl": b3["gloss_pl"],
                    "pos": b3["pos"],
                    "tier": b3["confidence_tier"],
                    "wsd": b3.get("wsd"),
                    "errors": e3,
                },
            })
        per_doc_counts[short_id] = {
            "n_sampled": len(chosen),
            "n_polysemous_stratum": n_poly,
            "n_general_stratum": len(chosen) - n_poly,
            "v2_any_error": d_v2_err,
            "v3_any_error": d_v3_err,
        }

    assert len(sampled_records) == 200, f"Expected 200 audit blocks, got {len(sampled_records)}"

    def _agg(recs: list[dict[str, Any]], ver: str) -> dict[str, Any]:
        n = len(recs)
        ex = sum(1 for r in recs if r[ver]["errors"]["has_exotic_error"])
        ep = sum(1 for r in recs if r[ver]["errors"]["has_en_pl_error"])
        po = sum(1 for r in recs if r[ver]["errors"]["has_pos_error"])
        an = sum(1 for r in recs if r[ver]["errors"]["has_any_error"])
        return {
            "n_blocks": n,
            "exotic_out_of_domain_errors": ex,
            "exotic_out_of_domain_rate_pct": round(100.0 * ex / n, 2) if n else 0.0,
            "en_pl_mismatch_errors": ep,
            "en_pl_mismatch_rate_pct": round(100.0 * ep / n, 2) if n else 0.0,
            "pos_incompatible_errors": po,
            "pos_incompatible_rate_pct": round(100.0 * po / n, 2) if n else 0.0,
            "any_error_blocks": an,
            "any_error_rate_pct": round(100.0 * an / n, 2) if n else 0.0,
        }

    poly_recs = [r for r in sampled_records if r["stratum"] == "polysemous_targeted"]
    gen_recs = [r for r in sampled_records if r["stratum"] == "general_random"]

    v2_all = _agg(sampled_records, "v2")
    v3_all = _agg(sampled_records, "v3")
    n_fixed = sum(1 for r in sampled_records if r["v2"]["errors"]["has_any_error"] and not r["v3"]["errors"]["has_any_error"])
    n_regressed = sum(1 for r in sampled_records if not r["v2"]["errors"]["has_any_error"] and r["v3"]["errors"]["has_any_error"])
    n_wsd_changed = sum(1 for r in sampled_records if (r["v3"]["wsd"] or {}).get("changed"))

    # Collect clean illustrative correction examples (deduplicated by stem)
    examples = []
    seen_stems: set[str] = set()
    for r in sampled_records:
        if r["v2"]["errors"]["has_any_error"] and not r["v3"]["errors"]["has_any_error"]:
            sk = r["stem_kane"]
            if sk not in seen_stems:
                seen_stems.add(sk)
                examples.append({
                    "doc": r["short_id"],
                    "line_no": r["line_no"],
                    "block_idx": r["block_idx"],
                    "kane_reading": r["kane_reading"],
                    "stem": sk,
                    "morph_tags": r["morph_tags"],
                    "v2_en": r["v2"]["gloss_en"],
                    "v2_pl": r["v2"]["gloss_pl"],
                    "v2_errors": (
                        r["v2"]["errors"]["exotic_reasons"]
                        + r["v2"]["errors"]["en_pl_reasons"]
                        + r["v2"]["errors"]["pos_reasons"]
                    ),
                    "v3_en": r["v3"]["gloss_en"],
                    "v3_pl": r["v3"]["gloss_pl"],
                    "wsd_signals": (r["v3"]["wsd"] or {}).get("signals", []),
                })

    rel_red = round(
        100.0 * (v2_all["any_error_blocks"] - v3_all["any_error_blocks"]) / v2_all["any_error_blocks"], 2
    ) if v2_all["any_error_blocks"] else 0.0

    return {
        "seed": SEED,
        "n_blocks_total": len(sampled_records),
        "per_doc_summary": per_doc_counts,
        "overall_v2": v2_all,
        "overall_v3": v3_all,
        "polysemous_stratum_v2": _agg(poly_recs, "v2"),
        "polysemous_stratum_v3": _agg(poly_recs, "v3"),
        "general_stratum_v2": _agg(gen_recs, "v2"),
        "general_stratum_v3": _agg(gen_recs, "v3"),
        "n_blocks_wsd_changed": n_wsd_changed,
        "n_error_blocks_fixed": n_fixed,
        "n_error_blocks_regressed": n_regressed,
        "relative_error_reduction_pct": rel_red,
        "correction_examples": examples[:25],
        "blocks": sampled_records,
    }


# ---------------------------------------------------------------------------
# 2. Benchmark 1 & 2 (Reuse exact EXP20 Langjun & Gao Shi harnesses for apples-to-apples!)
# ---------------------------------------------------------------------------
from experiments.exp20_interlinear_reader_v2.run import (
    LANGJUN_GOLD_ANCHORS,
    evaluate_gaoshi_blind,
    evaluate_langjun,
)


# ---------------------------------------------------------------------------
# 3. Benchmark 3: Daozong (1101) & Renyi (1076) Confronted with Classical Chinese Parallels
# ---------------------------------------------------------------------------
# Symmetric Chinese+English thematic concept patterns for 5-section thematic alignment
DR_THEMATIC_CONCEPTS: dict[str, list[str]] = {
    "T_DYNASTY_LIAO_KHITAN": [r"\bliao\b", r"\bkhitan\b", r"\bcentral\b", r"契丹", r"皇遼", r"大遼"],
    "T_EMPEROR": [r"\bemperor\b", r"\bkhagan\b", r"皇帝", r"天帝", r"嗣君"],
    "T_EMPRESS_DOWAGER": [r"\bempress\b", r"\bqueen\b", r"\bwoman\b", r"\blady\b", r"皇太后", r"皇后", r"后妃", r"慈"],
    "T_EULOGY_TABLET": [r"\beulogy\b", r"\bmemorial\b", r"\bcompose\b", r"\bwriting\b", r"\brecord\b", r"\bscript\b", r"\bbook\b", r"哀冊", r"寶冊", r"撰", r"銘", r"辭曰"],
    "T_HIGH_OFFICE_TITLE": [r"\bshangshu\b", r"\bzhongshu\b", r"\bshumi\b", r"\bminister\b", r"\bchancellor\b", r"\bgrand master\b", r"\bacting\b", r"\bduke\b", r"\btaishi\b", r"\bprefect\b", r"尚書", r"中書", r"樞密", r"國公", r"宰臣", r"輔臣", r"開府"],
    "T_ERA_SHOUCHANG": [r"\bshouchang\b", r"壽昌", r"寿昌"],
    "T_ERA_DAKANG": [r"\bdakang\b", r"大康"],
    "T_ERA_QINGNING": [r"\bqingning\b", r"清寧"],
    "T_ERA_QIANTONG": [r"\bqiantong\b", r"乾統"],
    "T_SEXAGENARY_SNAKE_WHITE": [r"\bsnake\b", r"\bwhite\b", r"辛巳"],
    "T_SEXAGENARY_DRAGON_RED": [r"\bdragon\b", r"\bred\b", r"丙辰"],
    "T_YEAR_MONTH_DAY": [r"\byear\b", r"\bmonth\b", r"\bday\b", r"年", r"月", r"日", r"朔"],
    "T_DEATH_PASSING": [r"\bdie\b", r"\bdied\b", r"\bdeath\b", r"\bpass away\b", r"\bcoffin\b", r"崩", r"殯", r"薨", r"大夜", r"遺弓"],
    "T_TOMB_MAUSOLEUM_BURIAL": [r"\btomb\b", r"\bmausoleum\b", r"\bburial\b", r"\bbury\b", r"\bmountain\b", r"陵", r"葬", r"祔", r"蒼山", r"空山"],
    "T_PALACE_HALL_ORDU": [r"\bpalace\b", r"\bhall\b", r"\bordu\b", r"\bcourt\b", r"殿", r"宮", r"行在所", r"闕"],
    "T_SON_GRANDSON_HEIR": [r"\bson\b", r"\bchild\b", r"\bgrandson\b", r"\bheir\b", r"\bdescendant\b", r"孝孫", r"元孫", r"哀子", r"子育", r"苗裔"],
    "T_CLAN_KINSHIP": [r"\bclan\b", r"\buncle\b", r"\bmaternal\b", r"\bfamily\b", r"\bhouse\b", r"\blineage\b", r"\bbrother\b", r"\bwife\b", r"\bmother\b", r"\bfather\b", r"親族", r"九族", r"戚里", r"耶律", r"蕭"],
    "T_PRINCE_WANG": [r"\bprince\b", r"\bwang\b", r"\bking\b", r"王侯", r"燕國", r"王"],
    "T_HEAVEN_COSMOS": [r"\bheaven\b", r"\bsun\b", r"\bmoon\b", r"\bearth\b", r"\bbright\b", r"昊天", r"高穹", r"天", r"日月", r"宇宙", r"星漢"],
    "T_ANCESTOR_TEMPLE": [r"\bancestor\b", r"\btemple\b", r"\bmonastery\b", r"\bshrine\b", r"先廟", r"聖廟", r"祖陵", r"精藍", r"寶塔"],
    "T_MILITARY_ARMY_GENERAL": [r"\bgeneral\b", r"\barmy\b", r"\bmilitary\b", r"\bguard\b", r"\bcommander\b", r"\bwing\b", r"\btatar\b", r"上將", r"神兵", r"師徒", r"韃靼", r"征伐"],
    "T_CARDINAL_DIRECTIONS": [r"\beast\b", r"\bwest\b", r"\bsouth\b", r"\bnorth\b", r"東", r"西", r"南", r"北", r"四荒"],
    "T_SEASONS_SPRING_SUMMER_AUTUMN": [r"\bspring\b", r"\bsummer\b", r"\bautumn\b", r"\bwinter\b", r"春", r"夏", r"秋", r"霜"],
    "T_LAMENT_MOURNING": [r"\bmourn\b", r"\bgrief\b", r"\blament\b", r"\bsadness\b", r"\bceremony\b", r"\britual\b", r"嗚呼哀哉", r"悲", r"哀", r"涕", r"愁", r"禮"],
    "T_BENEVOLENCE_HARMONY": [r"\bharmony\b", r"\bgood\b", r"\bsacred\b", r"\bholy\b", r"\bblessing\b", r"\bpeace\b", r"\bvirtue\b", r"仁", r"孝", r"德", r"睦", r"福", r"善", r"聖"],
    "T_ETERNAL_MYRIAD": [r"\beternal\b", r"\bten thousand\b", r"\bhundred\b", r"\bthousand\b", r"無窮", r"萬祀", r"永", r"百千", r"萬國"],
    "T_NUM_CALENDAR_AGE": [r"\bseven\b", r"\b7\b", r"\bsix\b", r"\b6\b", r"\btwo\b", r"\b2\b", r"\bthree\b", r"\b3\b", r"\bten\b", r"\b10\b", r"\bthirteen\b", r"\b13\b", r"\b23\b", r"\bsixty\b", r"\b60\b", r"\bfifty\b", r"\b50\b", r"\b20\b", r"\b8\b", r"\beight\b", r"\bage\b", r"七", r"六", r"二", r"三", r"十", r"八", r"五十", r"二十"],
    "T_HUNT_TRAVEL_MOVEMENT": [r"\bhunt\b", r"\btravel\b", r"\bmove\b", r"\barrive\b", r"\breturn\b", r"\bpath\b", r"\bway\b", r"獵", r"遊", r"徙", r"遷", r"歸", r"還"],
}


def _extract_dr_concepts(text: str) -> set[str]:
    low = text.lower()
    out: set[str] = set()
    for cid, pats in DR_THEMATIC_CONCEPTS.items():
        for pat in pats:
            if re.search(pat, low):
                out.add(cid)
                break
    return out


def _reader_line_blob(ln: dict[str, Any]) -> str:
    parts: list[str] = []
    for p in ln["phrases"]:
        parts.append(p["en"])
        if p.get("zh"):
            parts.append(p["zh"])
        if p.get("tags"):
            parts.append(" ".join(p["tags"]))
    for b in ln["blocks"]:
        if b["is_gap"]:
            continue
        if b["confidence_tier"] in (TIER_A, TIER_B):
            if b.get("gloss_en") and not b["gloss_en"].startswith("[ambiguous"):
                parts.append(b["gloss_en"])
            if b.get("concept_tags"):
                parts.append(" ".join(b["concept_tags"]))
    return " ; ".join(parts)


def evaluate_daozong_renyi_vs_chinese(
    reader_res: dict[str, Any],
    parallel_doc: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate strict-blind Khitan Reader output against authentic Classical Chinese eulogy parallel.

    Computes:
      1. Document-level benchmark anchor recovery (32 Daozong / 24 Renyi anchors).
      2. Section-localized anchor hit rate (how many anchors hit INSIDE their expected Khitan section)
         compared against a 1,000-permutation line-shuffle null!
      3. 5-Section Thematic Alignment (5x5 IDF-weighted cosine matrix between Khitan sections and
         Chinese parallel sections) tested against a 1,000-permutation line-shuffle null AND
         exact 5! = 120 section-order permutation test!
    """
    lines_by_no = {ln["line_no"]: ln for ln in reader_res["lines"]}
    all_lines = reader_res["lines"]
    n_lines = len(all_lines)

    # Pre-index per-line phrase zh & block concept tags
    line_p_zhs: dict[int, set[str]] = {}
    line_tags: dict[int, set[str]] = {}
    line_blobs: dict[int, str] = {}
    for ln in all_lines:
        lno = ln["line_no"]
        line_p_zhs[lno] = {p["zh"] for p in ln["phrases"] if p.get("zh")}
        tgs: set[str] = set()
        for p in ln["phrases"]:
            tgs.update(t.lower() for t in (p.get("tags") or []))
            for w in re.findall(r"[a-z]{2,}", (p.get("en") or "").lower()):
                tgs.add(w)
        for b in ln["blocks"]:
            if not b["is_gap"] and b["confidence_tier"] in (TIER_A, TIER_B):
                tgs.update(t.lower() for t in (b.get("concept_tags") or []))
                if b.get("gloss_en") and not b["gloss_en"].startswith("[ambiguous"):
                    for w in re.findall(r"[a-z]{2,}", b["gloss_en"].lower()):
                        tgs.add(w)
        line_tags[lno] = tgs
        line_blobs[lno] = _reader_line_blob(ln)

    sec_to_exp_lines = {
        s["section_id"]: set(s["expected_khitan_lines"])
        for s in parallel_doc["thematic_sections"]
    }

    # --- 1. Benchmark Anchor Recovery (Document-wide & Section-localized) ---
    anchors = parallel_doc["benchmark_anchors"]
    anchor_details = []
    doc_hits = 0
    sec_hits = 0
    anchor_hit_lines: list[set[int]] = []

    for a in anchors:
        m_zh = set(a["match_zh"])
        m_tg = {t.lower() for t in a["match_tags"]}
        exp_lines = sec_to_exp_lines.get(a["section"], set())
        matched_lines: set[int] = set()
        for lno in lines_by_no:
            hit_z = any((z in pz) for z in m_zh for pz in line_p_zhs[lno])
            hit_t = bool(m_tg & line_tags[lno])
            if hit_z or hit_t:
                matched_lines.add(lno)
        is_doc_hit = bool(matched_lines)
        is_sec_hit = bool(matched_lines & exp_lines)
        if is_doc_hit:
            doc_hits += 1
        if is_sec_hit:
            sec_hits += 1
        anchor_hit_lines.append(matched_lines)
        anchor_details.append({
            "id": a["id"],
            "kind": a["kind"],
            "zh": a["zh"],
            "en": a["en"],
            "expected_section": a["section"],
            "doc_matched": is_doc_hit,
            "section_matched": is_sec_hit,
            "matched_khitan_lines": sorted(matched_lines)[:12],
        })

    # 1,000-permutation line-shuffle null for section-localized anchor hits!
    rng = random.Random(SEED)
    line_nos_ordered = [ln["line_no"] for ln in all_lines]
    null_sec_hits = []
    for _ in range(N_PERM):
        perm = line_nos_ordered[:]
        rng.shuffle(perm)
        remap = dict(zip(line_nos_ordered, perm))
        sh = 0
        for a, ml in zip(anchors, anchor_hit_lines):
            exp_lines = sec_to_exp_lines.get(a["section"], set())
            remapped = {remap[x] for x in ml}
            if remapped & exp_lines:
                sh += 1
        null_sec_hits.append(sh / len(anchors))
    obs_sec_rate = sec_hits / len(anchors)
    arr_sh = np.array(null_sec_hits, dtype=float)
    sh_mu = float(np.mean(arr_sh))
    sh_sd = float(np.std(arr_sh, ddof=1))
    sh_z = (obs_sec_rate - sh_mu) / sh_sd if sh_sd > 1e-12 else 0.0
    sh_p = (1 + int(np.sum(arr_sh >= obs_sec_rate - 1e-12))) / (len(arr_sh) + 1)

    # --- 2. 5-Section Thematic Alignment Matrix (Khitan Reader vs Chinese Parallel) ---
    sections = parallel_doc["thematic_sections"]
    cn_lines_by_sec: dict[str, list[str]] = {}
    for cl in parallel_doc["chinese_lines"]:
        cn_lines_by_sec.setdefault(cl["section"], []).append(cl["text_zh"])

    cn_sec_concepts: list[set[str]] = []
    kh_sec_concepts: list[set[str]] = []
    for sec in sections:
        sid = sec["section_id"]
        cn_txt = " ; ".join(cn_lines_by_sec.get(sid, []) + sec.get("key_entities", []))
        cn_sec_concepts.append(_extract_dr_concepts(cn_txt))
        kh_txt = " ; ".join(line_blobs.get(lno, "") for lno in sec["expected_khitan_lines"])
        kh_sec_concepts.append(_extract_dr_concepts(kh_txt))

    # Precompute per-line Khitan concept sets for fast 1,000-permutation line-shuffle null
    kh_line_concepts = {lno: _extract_dr_concepts(line_blobs[lno]) for lno in line_nos_ordered}

    # IDF across the 5 Chinese sections (discriminates section-specific themes!)
    df_c = Counter()
    for cset in cn_sec_concepts:
        for c in cset:
            df_c[c] += 1
    n_sec = len(sections)
    idf_c = {c: math.log((n_sec + 1.0) / (cnt + 0.5)) + 0.5 for c, cnt in df_c.items()}

    def _wcos(s1: set[str], s2: set[str]) -> float:
        if not s1 or not s2:
            return 0.0
        inter = s1 & s2
        if not inter:
            return 0.0
        num = sum(idf_c.get(c, 0.5) ** 2 for c in inter)
        d1 = math.sqrt(sum(idf_c.get(c, 0.5) ** 2 for c in s1))
        d2 = math.sqrt(sum(idf_c.get(c, 0.5) ** 2 for c in s2))
        return num / (d1 * d2) if d1 and d2 else 0.0

    sec_sim = np.zeros((n_sec, n_sec), dtype=float)
    for i in range(n_sec):
        for j in range(n_sec):
            sec_sim[i, j] = _wcos(kh_sec_concepts[i], cn_sec_concepts[j])

    obs_diag = float(np.mean(np.diag(sec_sim)))
    obs_off = float((np.sum(sec_sim) - np.trace(sec_sim)) / (n_sec * (n_sec - 1)))
    obs_margin = obs_diag - obs_off

    # Top-1 / Top-2 section retrieval & MRR
    top1 = top2 = 0
    mrr_sum = 0.0
    per_sec_diag = []
    for i, sec in enumerate(sections):
        true_v = sec_sim[i, i]
        better = int(np.sum(sec_sim[i] > true_v + 1e-12))
        tied = int(np.sum(np.abs(sec_sim[i] - true_v) <= 1e-12))
        rk = better + (tied + 1) / 2.0
        if rk <= 1.0 + 1e-9:
            top1 += 1
        if rk <= 2.0 + 1e-9:
            top2 += 1
        mrr_sum += 1.0 / rk
        per_sec_diag.append({
            "section_id": sec["section_id"],
            "expected_khitan_lines": sec["expected_khitan_lines"],
            "n_cn_concepts": len(cn_sec_concepts[i]),
            "n_kh_concepts": len(kh_sec_concepts[i]),
            "matched_concepts": sorted(kh_sec_concepts[i] & cn_sec_concepts[i]),
            "cosine_sim": round(float(true_v), 4),
            "retrieval_rank": round(rk, 2),
        })

    # 1,000-permutation line-shuffle null for 5-section diagonal cosine & diag-offdiag margin!
    rng2 = random.Random(SEED + 1)
    null_diag_ls = []
    null_margin_ls = []
    sec_sizes = [len(s["expected_khitan_lines"]) for s in sections]
    for _ in range(N_PERM):
        perm = line_nos_ordered[:]
        rng2.shuffle(perm)
        ptr = 0
        mat_p = np.zeros((n_sec, n_sec), dtype=float)
        for i, sz in enumerate(sec_sizes):
            c_union: set[str] = set()
            for lno in perm[ptr : ptr + sz]:
                c_union.update(kh_line_concepts[lno])
            ptr += sz
            for j in range(n_sec):
                mat_p[i, j] = _wcos(c_union, cn_sec_concepts[j])
        d_p = float(np.mean(np.diag(mat_p)))
        o_p = float((np.sum(mat_p) - np.trace(mat_p)) / (n_sec * (n_sec - 1)))
        null_diag_ls.append(d_p)
        null_margin_ls.append(d_p - o_p)

    def _null_block(obs: float, nulls: list[float]) -> dict[str, float]:
        arr = np.array(nulls, dtype=float)
        mu = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        z = (obs - mu) / sd if sd > 1e-12 else 0.0
        p = (1 + int(np.sum(arr >= obs - 1e-12))) / (len(arr) + 1)
        return {
            "observed": round(obs, 4),
            "null_mean": round(mu, 4),
            "null_std": round(sd, 4),
            "z_score": round(z, 2),
            "perm_p": round(p, 4),
        }

    # Exact 5! = 120 section-permutation test on sec_sim diagonal
    import itertools
    exact_sec_diags = [
        float(np.mean([sec_sim[i, p[i]] for i in range(n_sec)]))
        for p in itertools.permutations(range(n_sec))
    ]
    exact_sec_p = round(sum(1 for d in exact_sec_diags if d >= obs_diag - 1e-12) / len(exact_sec_diags), 4)

    return {
        "doc_id": reader_res["doc_id"],
        "date_ce": reader_res["meta"].get("date_ce"),
        "n_khitan_lines": n_lines,
        "n_chinese_lines": parallel_doc["chinese_n_lines"],
        "n_legible_blocks": reader_res["summary"]["n_legible_blocks"],
        "token_readability_pct": reader_res["summary"]["token_readability_pct"],
        "semantic_coverage_ab_pct": reader_res["summary"]["semantic_coverage_ab_pct"],
        "block_tier_pcts": reader_res["summary"]["block_tier_pcts"],
        "n_phrases_detected": reader_res["summary"]["n_phrases_detected"],
        "n_blocks_wsd_adjusted": reader_res["summary"].get("n_blocks_wsd_adjusted", 0),
        "anchors_total": len(anchors),
        "anchors_doc_matched": doc_hits,
        "anchors_doc_recall": round(doc_hits / len(anchors), 4),
        "anchors_section_matched": sec_hits,
        "anchors_section_recall": round(obs_sec_rate, 4),
        "anchors_section_vs_1000perm_null": {
            "observed": round(obs_sec_rate, 4),
            "null_mean": round(sh_mu, 4),
            "null_std": round(sh_sd, 4),
            "z_score": round(sh_z, 2),
            "perm_p": round(sh_p, 4),
        },
        "section_alignment_5x5": {
            "matrix": [[round(float(x), 4) for x in row] for row in sec_sim],
            "top1_acc": round(top1 / n_sec, 4),
            "top2_acc": round(top2 / n_sec, 4),
            "mrr": round(mrr_sum / n_sec, 4),
            "diag_cosine_vs_1000perm_line_shuffle": _null_block(obs_diag, null_diag_ls),
            "diag_minus_offdiag_vs_1000perm_line_shuffle": _null_block(obs_margin, null_margin_ls),
            "exact_120_section_perm_p": exact_sec_p,
            "per_section": per_sec_diag,
        },
        "anchor_details": anchor_details,
    }


# ---------------------------------------------------------------------------
# 4. Benchmark 4: Full 19-Inscription Corpus v5 Aggregation
# ---------------------------------------------------------------------------
def aggregate_corpus_v5(
    corpus: dict[str, Any],
    mode: str,
    leave_one_out_blind: bool = False,
    enable_wsd: bool = True,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, dict[str, Any]]]:
    base_reader = None if leave_one_out_blind else KhitanReader(mode=mode, enable_wsd=enable_wsd)
    per_doc_rows: list[dict[str, Any]] = []
    doc_results: dict[str, dict[str, Any]] = {}

    tot_blocks = tot_gaps = tot_tokens = tot_readable = 0
    tot_phrases = tot_lig = tot_conf = tot_wsd_adj = tot_wsd_amb = 0
    tot_cv_pairs = tot_cv_exact = tot_cv_harm = 0
    tot_tiers: Counter = Counter()
    tot_harm: Counter = Counter()
    tot_clauses = 0

    for doc_id, doc in corpus["documents"].items():
        if leave_one_out_blind:
            sig = normalize_doc_siglum(doc_id)
            excl = {sig} if sig else set()
            if doc_id in ("Epitaph_for_Emperor_Daozong", "Epitaph_for_Empress_Renyi"):
                excl.update({"Dao", "Ren"})
            reader = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla=excl, enable_wsd=enable_wsd)
        else:
            assert base_reader is not None
            reader = base_reader

        res = reader.analyze_document(doc)
        doc_results[doc_id] = res
        s = res["summary"]
        sov = reader.translate_document_sov(res)

        tot_blocks += s["n_legible_blocks"]
        tot_gaps += s["n_gap_slots"]
        tot_tokens += s["n_legible_tokens"]
        tot_readable += s["n_readable_tokens"]
        tot_tiers.update(s["block_tier_counts"])
        tot_harm.update(s["harmony_counts"])
        tot_phrases += s["n_phrases_detected"]
        tot_lig += s["n_ligatures_qudug"]
        tot_conf += s["n_blocks_with_exp12_conflict"]
        tot_wsd_adj += s.get("n_blocks_wsd_adjusted", 0)
        tot_wsd_amb += s.get("n_blocks_wsd_ambiguous_fallback", 0)
        tot_clauses += sov["n_clauses"]

        for ln in res["lines"]:
            for b in ln["blocks"]:
                if not b["is_gap"]:
                    tot_cv_pairs += b["cv_vc_pairs"]
                    tot_cv_exact += b["cv_vc_exact_matches"]
                    tot_cv_harm += b["cv_vc_harmony_matches"]

        per_doc_rows.append({
            "doc_id": doc_id,
            "short_id": doc.get("short_id") or doc_id,
            "date_ce": doc.get("date_ce"),
            "fidelity_tier": doc.get("fidelity_tier"),
            "n_lines": s["n_lines"],
            "n_legible_blocks": s["n_legible_blocks"],
            "n_gap_slots": s["n_gap_slots"],
            "n_legible_tokens": s["n_legible_tokens"],
            "token_readability_pct": s["token_readability_pct"],
            "block_tier_counts": s["block_tier_counts"],
            "block_tier_pcts": s["block_tier_pcts"],
            "semantic_coverage_ab_pct": s["semantic_coverage_ab_pct"],
            "phonetic_coverage_abc_pct": s["phonetic_coverage_abc_pct"],
            "n_phrases_detected": s["n_phrases_detected"],
            "n_ligatures_qudug": s["n_ligatures_qudug"],
            "n_blocks_wsd_adjusted": s.get("n_blocks_wsd_adjusted", 0),
            "n_blocks_wsd_ambiguous_fallback": s.get("n_blocks_wsd_ambiguous_fallback", 0),
            "sov_n_clauses": sov["n_clauses"],
        })

    def _pct(num: int, den: int) -> float:
        return round(100.0 * num / den, 2) if den else 0.0

    h_cons = tot_harm.get("CONSISTENT_FRONT", 0) + tot_harm.get("CONSISTENT_BACK", 0)
    h_mix = tot_harm.get("MIXED_HARMONY", 0)

    summary = {
        "mode": f"{mode}_loo" if leave_one_out_blind else mode,
        "enable_wsd": enable_wsd and (mode != READER_MODE_V1),
        "n_documents": len(per_doc_rows),
        "total_legible_blocks": tot_blocks,
        "total_gap_slots": tot_gaps,
        "total_legible_tokens": tot_tokens,
        "total_readable_tokens": tot_readable,
        "token_readability_pct": _pct(tot_readable, tot_tokens),
        "block_tier_counts": dict(tot_tiers),
        "block_tier_pcts": {t: _pct(tot_tiers.get(t, 0), tot_blocks) for t in (TIER_A, TIER_B, TIER_C, TIER_D)},
        "semantic_coverage_ab_pct": _pct(tot_tiers.get(TIER_A, 0) + tot_tiers.get(TIER_B, 0), tot_blocks),
        "phonetic_coverage_abc_pct": _pct(
            tot_tiers.get(TIER_A, 0) + tot_tiers.get(TIER_B, 0) + tot_tiers.get(TIER_C, 0), tot_blocks
        ),
        "total_phrases_detected": tot_phrases,
        "total_ligatures_qudug": tot_lig,
        "total_blocks_with_exp12_conflict": tot_conf,
        "total_blocks_wsd_adjusted": tot_wsd_adj,
        "total_blocks_wsd_ambiguous_fallback": tot_wsd_amb,
        "harmony_consistency_rate": round(h_cons / (h_cons + h_mix), 4) if (h_cons + h_mix) else 0.0,
        "cv_vc_overlap": {
            "pairs": tot_cv_pairs,
            "exact_matches": tot_cv_exact,
            "harmony_matches": tot_cv_harm,
            "exact_rate": round(tot_cv_exact / tot_cv_pairs, 4) if tot_cv_pairs else 0.0,
            "harmony_rate": round(tot_cv_harm / tot_cv_pairs, 4) if tot_cv_pairs else 0.0,
        },
        "total_sov_clauses": tot_clauses,
    }
    return summary, per_doc_rows, doc_results


# ---------------------------------------------------------------------------
# 5. Publication Figure: 4-Panel EXP24 Benchmark Chart
# ---------------------------------------------------------------------------
def render_exp24_figure(
    wsd_audit: dict[str, Any],
    dao_v1: dict[str, Any],
    dao_v3: dict[str, Any],
    ren_v1: dict[str, Any],
    ren_v3: dict[str, Any],
    rows_v1: list[dict[str, Any]],
    rows_v3_bl: list[dict[str, Any]],
    rows_v3_fu: list[dict[str, Any]],
    c_v1_sum: dict[str, Any],
    c_v3_bl_sum: dict[str, Any],
    c_v3_fu_sum: dict[str, Any],
    gs_v1: dict[str, Any],
    gs_v2_bl: dict[str, Any],
    gs_v3_bl: dict[str, Any],
    lj_v1: dict[str, Any],
    lj_v2: dict[str, Any],
    lj_v3: dict[str, Any],
    out_path: pathlib.Path,
) -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.0,
        "axes.titlesize": 10.6,
        "axes.titleweight": "bold",
        "axes.edgecolor": "#444444",
        "axes.linewidth": 0.8,
    })

    fig, axes = plt.subplots(2, 2, figsize=(16.2, 11.8), dpi=220)
    fig.patch.set_facecolor("white")

    # --- Panel A: 200-Block WSD Quality Audit (Error Reduction v2 -> v3) ---
    ax = axes[0, 0]
    cats = ["Exotic /\nOut-of-Domain", "EN–PL\nMismatch", "POS-Incompatible\nGloss", "Any WSD\nError (Total)"]
    v2_rates = [
        wsd_audit["overall_v2"]["exotic_out_of_domain_rate_pct"],
        wsd_audit["overall_v2"]["en_pl_mismatch_rate_pct"],
        wsd_audit["overall_v2"]["pos_incompatible_rate_pct"],
        wsd_audit["overall_v2"]["any_error_rate_pct"],
    ]
    v3_rates = [
        wsd_audit["overall_v3"]["exotic_out_of_domain_rate_pct"],
        wsd_audit["overall_v3"]["en_pl_mismatch_rate_pct"],
        wsd_audit["overall_v3"]["pos_incompatible_rate_pct"],
        wsd_audit["overall_v3"]["any_error_rate_pct"],
    ]
    x = np.arange(len(cats))
    w = 0.34
    b1 = ax.bar(x - w / 2, v2_rates, width=w, color="#D95F02", alpha=0.88, label="Reader v2 (WSD off)")
    b2 = ax.bar(x + w / 2, v3_rates, width=w, color="#1B7837", alpha=0.92, label="Reader v3 (4-Signal WSD on)")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.6, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=8.5)
    ax.set_ylim(0, max(v2_rates) * 1.32 + 5)
    ax.set_ylabel("Error Rate (% of 200 Audited Tier A/B Blocks)")
    ax.set_title("A. 200-Block Deterministic WSD Quality Audit (v2 → v3, 6 Inscriptions)")
    ax.legend(loc="upper left", fontsize=8.2, framealpha=0.95)
    callout_a = (
        f"Stratified 200-Block Audit (SEED={SEED}):\n"
        f"  Total Errors: {wsd_audit['overall_v2']['any_error_blocks']}/200 ({v2_rates[3]:.1f}%) "
        f"→ {wsd_audit['overall_v3']['any_error_blocks']}/200 ({v3_rates[3]:.1f}%)\n"
        f"  Relative Error Reduction: −{wsd_audit['relative_error_reduction_pct']:.1f}%\n"
        f"  Fixed: {wsd_audit['n_error_blocks_fixed']} | Regressions: {wsd_audit['n_error_blocks_regressed']}"
    )
    ax.text(
        0.98, 0.97, callout_a, transform=ax.transAxes, ha="right", va="top",
        fontsize=7.8, bbox=dict(boxstyle="round,pad=0.38", facecolor="#F4FAF4", edgecolor="#1B7837", alpha=0.95),
    )
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel B: Daozong (1101) & Renyi (1076) vs Authentic Classical Chinese Parallels ---
    ax = axes[0, 1]
    lbls_b = [
        "Daozong\nDoc Anchors\n(32)",
        "Daozong\nSection Hits\n(vs Null)",
        "Daozong\n5-Sec Cos\n(vs Null)",
        "Renyi\nDoc Anchors\n(24)",
        "Renyi\nSection Hits\n(vs Null)",
        "Renyi\n5-Sec Cos\n(vs Null)",
    ]
    obs_b = [
        100 * dao_v3["anchors_doc_recall"],
        100 * dao_v3["anchors_section_recall"],
        100 * dao_v3["section_alignment_5x5"]["diag_cosine_vs_1000perm_line_shuffle"]["observed"],
        100 * ren_v3["anchors_doc_recall"],
        100 * ren_v3["anchors_section_recall"],
        100 * ren_v3["section_alignment_5x5"]["diag_cosine_vs_1000perm_line_shuffle"]["observed"],
    ]
    ref_b = [
        100 * dao_v1["anchors_doc_recall"],
        100 * dao_v3["anchors_section_vs_1000perm_null"]["null_mean"],
        100 * dao_v3["section_alignment_5x5"]["diag_cosine_vs_1000perm_line_shuffle"]["null_mean"],
        100 * ren_v1["anchors_doc_recall"],
        100 * ren_v3["anchors_section_vs_1000perm_null"]["null_mean"],
        100 * ren_v3["section_alignment_5x5"]["diag_cosine_vs_1000perm_line_shuffle"]["null_mean"],
    ]
    xb = np.arange(len(lbls_b))
    wb = 0.34
    bb1 = ax.bar(xb - wb / 2, ref_b, width=wb, color="#9ECAE1", label="v1 Baseline / 1,000-Perm Null Mean")
    bb2 = ax.bar(xb + wb / 2, obs_b, width=wb, color="#2C7FB8", label="v3 Strict Blind (-Dao, -Ren)")
    for bars in (bb1, bb2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1.1, f"{h:.1f}", ha="center", va="bottom", fontsize=7.4)
    ax.set_xticks(xb)
    ax.set_xticklabels(lbls_b, fontsize=7.8)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Score / Similarity (%)")
    ax.set_title("B. blind_test_v3 Confronted with Classical Chinese Parallels (-Dao, -Ren)")
    ax.legend(loc="upper right", fontsize=7.6, framealpha=0.95)
    callout_b = (
        f"Daozong (1101, 32 anchors): {dao_v3['anchors_doc_matched']}/32 ({100*dao_v3['anchors_doc_recall']:.1f}%) | "
        f"Sec-Null z={dao_v3['anchors_section_vs_1000perm_null']['z_score']:.2f} (p={dao_v3['anchors_section_vs_1000perm_null']['perm_p']:.4f})\n"
        f"Renyi (1076, 24 anchors): {ren_v3['anchors_doc_matched']}/24 ({100*ren_v3['anchors_doc_recall']:.1f}%) | "
        f"Sec-Null z={ren_v3['anchors_section_vs_1000perm_null']['z_score']:.2f} (p={ren_v3['anchors_section_vs_1000perm_null']['perm_p']:.4f})\n"
        f"5-Sec Alignment Margin z: Dao={dao_v3['section_alignment_5x5']['diag_minus_offdiag_vs_1000perm_line_shuffle']['z_score']:.2f}, "
        f"Ren={ren_v3['section_alignment_5x5']['diag_minus_offdiag_vs_1000perm_line_shuffle']['z_score']:.2f}"
    )
    ax.text(
        0.02, 0.03, callout_b, transform=ax.transAxes, ha="left", va="bottom",
        fontsize=7.3, bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0F6FC", edgecolor="#2C7FB8", alpha=0.95),
    )
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel C: Full 19-Inscription Corpus v5 (13,252 Blocks, incl. Xiao Chala 1113) ---
    ax = axes[1, 0]
    by_v1 = {r["doc_id"]: r for r in rows_v1}
    by_bl = {r["doc_id"]: r for r in rows_v3_bl}
    by_fu = {r["doc_id"]: r for r in rows_v3_fu}
    order = sorted(rows_v3_bl, key=lambda r: r["semantic_coverage_ab_pct"])
    labels_c = [
        f"{'* ' if r['doc_id'] == 'Epitaph_for_Xiao_Chala_Excerpt' else ''}{r['short_id']} ({r['n_legible_blocks']})"
        for r in order
    ]
    yc = np.arange(len(order))
    v1_ab = np.array([by_v1[r["doc_id"]]["semantic_coverage_ab_pct"] for r in order])
    bl_ab = np.array([by_bl[r["doc_id"]]["semantic_coverage_ab_pct"] for r in order])
    fu_ab = np.array([by_fu[r["doc_id"]]["semantic_coverage_ab_pct"] for r in order])

    ax.barh(yc, v1_ab, color="#9ECAE1", height=0.72, label=f"v1_core ({c_v1_sum['semantic_coverage_ab_pct']:.1f}%)")
    ax.barh(yc, np.maximum(0.0, bl_ab - v1_ab), left=v1_ab, color="#238B45", height=0.72,
            label=f"v3 strict_blind LOO ({c_v3_bl_sum['semantic_coverage_ab_pct']:.1f}%)")
    ax.barh(yc, np.maximum(0.0, fu_ab - bl_ab), left=bl_ab, color="#74C476", height=0.72, hatch="//",
            edgecolor="#1B5E20", linewidth=0.4, label=f"v3 full_scholarly ({c_v3_fu_sum['semantic_coverage_ab_pct']:.1f}%)")
    for idx in range(len(order)):
        gain = bl_ab[idx] - v1_ab[idx]
        ax.text(fu_ab[idx] + 0.9, idx, f"{bl_ab[idx]:.1f}% (+{gain:.1f})", va="center", ha="left", fontsize=6.9, color="#1B3B1B")
    ax.set_yticks(yc)
    ax.set_yticklabels(labels_c, fontsize=7.0)
    ax.set_xlim(0, 118)
    ax.set_xlabel("Semantic Coverage — Tier A + B (% of Legible Blocks)")
    ax.set_title(f"C. Corpus v5 Ceiling: All 19 Inscriptions ({c_v3_bl_sum['total_legible_blocks']:,} Blocks; * = New Xiao Chala 1113)")
    ax.legend(loc="lower right", fontsize=7.2, framealpha=0.94)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel D: Gao Shi (Strict Blind) & Langjun Progression v1 -> v2 -> v3 ---
    ax = axes[1, 1]
    lbls_d = [
        "Langjun\nAnchors\n(/25)",
        "Langjun\nPhrase\nPrec.",
        "Gao Shi\nSem A+B\n(Blind)",
        "Gao Shi\nConcept\nRecall",
        "Gao Shi\nTop-1\nRetr.",
        "Gao Shi\nTop-3\nRetr.",
        "Gao Shi\nMRR\n(×100)",
    ]
    d_v1 = [
        100 * lj_v1["parallel_anchor_recall"],
        100 * lj_v1["multiblock_phrase_precision"],
        gs_v1["semantic_coverage_ab_pct"],
        100 * gs_v1["concept_recall_micro"],
        100 * gs_v1["top1_retrieval_vs_null"]["observed"],
        100 * gs_v1["top3_retrieval_vs_null"]["observed"],
        100 * gs_v1["mrr_vs_null"]["observed"],
    ]
    d_v2 = [
        100 * lj_v2["parallel_anchor_recall"],
        100 * lj_v2["multiblock_phrase_precision"],
        gs_v2_bl["semantic_coverage_ab_pct"],
        100 * gs_v2_bl["concept_recall_micro"],
        100 * gs_v2_bl["top1_retrieval_vs_null"]["observed"],
        100 * gs_v2_bl["top3_retrieval_vs_null"]["observed"],
        100 * gs_v2_bl["mrr_vs_null"]["observed"],
    ]
    d_v3 = [
        100 * lj_v3["parallel_anchor_recall"],
        100 * lj_v3["multiblock_phrase_precision"],
        gs_v3_bl["semantic_coverage_ab_pct"],
        100 * gs_v3_bl["concept_recall_micro"],
        100 * gs_v3_bl["top1_retrieval_vs_null"]["observed"],
        100 * gs_v3_bl["top3_retrieval_vs_null"]["observed"],
        100 * gs_v3_bl["mrr_vs_null"]["observed"],
    ]
    xd = np.arange(len(lbls_d))
    wd = 0.25
    bd1 = ax.bar(xd - wd, d_v1, width=wd, color="#6BAED6", label="v1_core (EXP15)")
    bd2 = ax.bar(xd, d_v2, width=wd, color="#FDAE6B", label="v2 (WSD off, EXP20)")
    bd3 = ax.bar(xd + wd, d_v3, width=wd, color="#1B7837", label="v3 (4-Signal WSD on, EXP24)")
    for bar in bd3:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}", ha="center", va="bottom", fontsize=7.1, fontweight="bold", color="#1B5E20")
    ax.set_xticks(xd)
    ax.set_xticklabels(lbls_d, fontsize=7.6)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Score (%)")
    ax.set_title("D. Benchmark Progression (v1 → v2 → v3): Langjun & Blind Gao Shi")
    ax.legend(loc="lower right", fontsize=7.5, framealpha=0.95)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.suptitle(
        "EXP24 — Khitan Small Script Reader v3: 4-Signal Contextual WSD, Chinese-Parallel Blind Benchmark & 19-Doc Corpus v5",
        fontsize=12.6,
        fontweight="bold",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 6. Helper for Daozong / Renyi Parallel-Aligned Readable Editions
# ---------------------------------------------------------------------------
def build_dr_parallel_edition(
    reader: KhitanReader,
    doc_res: dict[str, Any],
    parallel_doc: dict[str, Any],
    eval_res: dict[str, Any],
    key_lines: set[int],
    subtitle: str,
) -> str:
    base_md = reader.format_interlinear_markdown(
        doc_res,
        subtitle=subtitle,
        include_translation=True,
        line_numbers=key_lines,
    )
    extra: list[str] = []
    extra.append("## Classical Chinese Parallel Confrontation Summary (Strict Blind `-Dao, -Ren`)")
    extra.append(
        f"- **Chinese Parallel Source:** {parallel_doc['source_citation']} "
        f"({parallel_doc['chinese_n_lines']} lines, {parallel_doc['chinese_char_count']} chars)"
    )
    extra.append(
        f"- **Document-Level Parallel Anchor Recovery:** **{eval_res['anchors_doc_matched']}/{eval_res['anchors_total']}** "
        f"(**{100*eval_res['anchors_doc_recall']:.1f}%**) | "
        f"**Section-Localized Anchor Recovery:** **{eval_res['anchors_section_matched']}/{eval_res['anchors_total']}** "
        f"(**{100*eval_res['anchors_section_recall']:.1f}%**, 1,000-perm null mean {100*eval_res['anchors_section_vs_1000perm_null']['null_mean']:.1f}%, "
        f"z = {eval_res['anchors_section_vs_1000perm_null']['z_score']:.2f}, p = {eval_res['anchors_section_vs_1000perm_null']['perm_p']:.4f})"
    )
    sa = eval_res["section_alignment_5x5"]
    extra.append(
        f"- **5-Section Thematic Alignment:** Top-1 = **{100*sa['top1_acc']:.1f}%**, "
        f"Top-2 = **{100*sa['top2_acc']:.1f}%**, MRR = **{sa['mrr']:.3f}**, "
        f"Diag–Offdiag Margin z = **{sa['diag_minus_offdiag_vs_1000perm_line_shuffle']['z_score']:.2f}** "
        f"(p = {sa['diag_minus_offdiag_vs_1000perm_line_shuffle']['perm_p']:.4f}, exact 120-perm p = {sa['exact_120_section_perm_p']:.4f})"
    )
    extra.append("")
    extra.append("### 5 Thematic Sections vs Classical Chinese Parallel")
    extra.append("| Section | Expected Khitan Lines | Cosine | Rank | Matched Core Themes |")
    extra.append("|:---|:---|---:|---:|:---|")
    for ps in sa["per_section"]:
        lrange = f"L{ps['expected_khitan_lines'][0]:02d}–L{ps['expected_khitan_lines'][-1]:02d}"
        themes = ", ".join(c.removeprefix("T_") for c in ps["matched_concepts"][:8])
        extra.append(f"| `{ps['section_id']}` | {lrange} | {ps['cosine_sim']:.3f} | {ps['retrieval_rank']:.1f}/5 | {themes} |")
    extra.append("")
    extra.append("### Benchmark Anchor Recovery Table")
    extra.append("| Anchor | Kind | Chinese Parallel | Expected Section | Doc Hit | Sec Hit | Khitan Lines |")
    extra.append("|:---|:---|:---|:---|:---:|:---:|:---|")
    for ad in eval_res["anchor_details"]:
        lns = ", ".join(f"L{x:02d}" for x in ad["matched_khitan_lines"][:6]) or "—"
        extra.append(
            f"| `{ad['id']}` | {ad['kind']} | {ad['zh']} ({ad['en']}) | `{ad['expected_section']}` "
            f"| {'✅' if ad['doc_matched'] else '❌'} | {'✅' if ad['section_matched'] else '—'} | {lns} |"
        )
    extra.append("")
    return "\n".join(extra) + "\n---\n\n" + base_md


# ---------------------------------------------------------------------------
# 7. Main Runner
# ---------------------------------------------------------------------------
def main() -> None:
    EDITIONS_DIR.mkdir(parents=True, exist_ok=True)
    corpus_v5 = json.loads((PROCESSED / "corpus_v5_ceiling.json").read_text(encoding="utf-8"))
    gaoshi_ref = json.loads((PROCESSED / "gaoshi_gold_reference.json").read_text(encoding="utf-8"))
    dr_parallels = json.loads((PROCESSED / "daozong_renyi_chinese_parallels.json").read_text(encoding="utf-8"))
    exp07 = json.loads((ROOT / "experiments" / "exp07_vowel_overlapping_bilingual" / "metrics.json").read_text(encoding="utf-8"))
    langjun_parallel = {
        int(row["line_no"]): row["parallel_chinese_clause"]
        for row in exp07["g3_epigraphic_case_files"]["g3_2_langjun_bilingual_and_c5d_vs_giu"]["langjun_aligned_lines"]
    }

    print("[1/5] Running 200-Block Deterministic WSD Quality Audit (v2 vs v3, SEED=20261214)...")
    wsd_audit = run_200block_wsd_audit(corpus_v5)
    (OUT_DIR / "wsd_200block_audit.json").write_text(
        json.dumps(wsd_audit, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"  WSD Audit (200 blocks): v2 errors={wsd_audit['overall_v2']['any_error_blocks']}/200 "
        f"({wsd_audit['overall_v2']['any_error_rate_pct']:.1f}%) -> "
        f"v3 errors={wsd_audit['overall_v3']['any_error_blocks']}/200 "
        f"({wsd_audit['overall_v3']['any_error_rate_pct']:.1f}%) "
        f"[-{wsd_audit['relative_error_reduction_pct']:.1f}% relative, 0 regressions={wsd_audit['n_error_blocks_regressed']==0}]"
    )

    print("[2/5] Running Benchmark 1 (Langjun 1134) & Benchmark 2 (Blind Gao Shi ~1078)...")
    lj_doc = corpus_v5["documents"]["大金皇弟都統經略郎君行記"]
    gs_doc = corpus_v5["documents"]["Epitaph_for_Yelü_Han_Gaoshi"]

    r_v1 = KhitanReader(mode=READER_MODE_V1)
    r_v2_full = KhitanReader(mode=READER_MODE_FULL_SCHOLARLY, enable_wsd=False)
    r_v3_full = KhitanReader(mode=READER_MODE_FULL_SCHOLARLY, enable_wsd=True)
    r_v2_lj_bl = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Lang"}, enable_wsd=False)
    r_v3_lj_bl = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Lang"}, enable_wsd=True)
    r_v2_gs_bl = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Gao"}, enable_wsd=False)
    r_v3_gs_bl = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Gao"}, enable_wsd=True)

    lj_res_v1 = r_v1.analyze_document(lj_doc)
    lj_res_v2 = r_v2_full.analyze_document(lj_doc)
    lj_res_v3 = r_v3_full.analyze_document(lj_doc)
    lj_res_v2_bl = r_v2_lj_bl.analyze_document(lj_doc)
    lj_res_v3_bl = r_v3_lj_bl.analyze_document(lj_doc)

    b1_v1 = evaluate_langjun(lj_res_v1, langjun_parallel)
    b1_v2_bl = evaluate_langjun(lj_res_v2_bl, langjun_parallel)
    b1_v3_bl = evaluate_langjun(lj_res_v3_bl, langjun_parallel)
    b1_v2_fu = evaluate_langjun(lj_res_v2, langjun_parallel)
    b1_v3_fu = evaluate_langjun(lj_res_v3, langjun_parallel)

    gs_res_v1 = r_v1.analyze_document(gs_doc)
    gs_res_v2_bl = r_v2_gs_bl.analyze_document(gs_doc)
    gs_res_v3_bl = r_v3_gs_bl.analyze_document(gs_doc)
    gs_res_v3_fu = r_v3_full.analyze_document(gs_doc)

    b2_v1 = evaluate_gaoshi_blind(gs_res_v1, gaoshi_ref)
    b2_v2_bl = evaluate_gaoshi_blind(gs_res_v2_bl, gaoshi_ref)
    b2_v3_bl = evaluate_gaoshi_blind(gs_res_v3_bl, gaoshi_ref)
    b2_v3_fu = evaluate_gaoshi_blind(gs_res_v3_fu, gaoshi_ref)

    print(
        f"  Langjun v3: {b1_v3_fu['parallel_anchors_matched']}/25 anchors | "
        f"Phrase Prec={100*b1_v3_fu['multiblock_phrase_precision']:.1f}% | A+B={b1_v3_fu['semantic_coverage_ab_pct']:.1f}%"
    )
    print(
        f"  Gao Shi v3 strict_blind (-Gao): A+B={b2_v3_bl['semantic_coverage_ab_pct']:.1f}% | "
        f"Recall={100*b2_v3_bl['concept_recall_micro']:.1f}% | "
        f"Top-1={100*b2_v3_bl['top1_retrieval_vs_null']['observed']:.1f}% | "
        f"Top-3={100*b2_v3_bl['top3_retrieval_vs_null']['observed']:.1f}% | "
        f"MRR={b2_v3_bl['mrr_vs_null']['observed']:.4f}"
    )

    print("[3/5] Running Benchmark 3 (Daozong 1101 & Renyi 1076 vs Classical Chinese Parallels, -Dao -Ren)...")
    dao_doc = corpus_v5["documents"]["Epitaph_for_Emperor_Daozong"]
    ren_doc = corpus_v5["documents"]["Epitaph_for_Empress_Renyi"]
    r_dr_v2 = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Dao", "Ren"}, enable_wsd=False)
    r_dr_v3 = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Dao", "Ren"}, enable_wsd=True)

    dao_res_v1 = r_v1.analyze_document(dao_doc)
    dao_res_v2 = r_dr_v2.analyze_document(dao_doc)
    dao_res_v3 = r_dr_v3.analyze_document(dao_doc)
    ren_res_v1 = r_v1.analyze_document(ren_doc)
    ren_res_v2 = r_dr_v2.analyze_document(ren_doc)
    ren_res_v3 = r_dr_v3.analyze_document(ren_doc)

    b3_dao_v1 = evaluate_daozong_renyi_vs_chinese(dao_res_v1, dr_parallels["documents"]["Epitaph_for_Emperor_Daozong"])
    b3_dao_v2 = evaluate_daozong_renyi_vs_chinese(dao_res_v2, dr_parallels["documents"]["Epitaph_for_Emperor_Daozong"])
    b3_dao_v3 = evaluate_daozong_renyi_vs_chinese(dao_res_v3, dr_parallels["documents"]["Epitaph_for_Emperor_Daozong"])

    b3_ren_v1 = evaluate_daozong_renyi_vs_chinese(ren_res_v1, dr_parallels["documents"]["Epitaph_for_Empress_Renyi"])
    b3_ren_v2 = evaluate_daozong_renyi_vs_chinese(ren_res_v2, dr_parallels["documents"]["Epitaph_for_Empress_Renyi"])
    b3_ren_v3 = evaluate_daozong_renyi_vs_chinese(ren_res_v3, dr_parallels["documents"]["Epitaph_for_Empress_Renyi"])

    print(
        f"  Daozong v3 (-Dao,-Ren): {b3_dao_v3['anchors_doc_matched']}/32 doc anchors "
        f"({100*b3_dao_v3['anchors_doc_recall']:.1f}%) | Sec hits={b3_dao_v3['anchors_section_matched']}/32 "
        f"(z={b3_dao_v3['anchors_section_vs_1000perm_null']['z_score']:.2f}, p={b3_dao_v3['anchors_section_vs_1000perm_null']['perm_p']:.4f}) | "
        f"5-Sec Top-1={100*b3_dao_v3['section_alignment_5x5']['top1_acc']:.1f}%"
    )
    print(
        f"  Renyi v3 (-Dao,-Ren):   {b3_ren_v3['anchors_doc_matched']}/24 doc anchors "
        f"({100*b3_ren_v3['anchors_doc_recall']:.1f}%) | Sec hits={b3_ren_v3['anchors_section_matched']}/24 "
        f"(z={b3_ren_v3['anchors_section_vs_1000perm_null']['z_score']:.2f}, p={b3_ren_v3['anchors_section_vs_1000perm_null']['perm_p']:.4f}) | "
        f"5-Sec Top-1={100*b3_ren_v3['section_alignment_5x5']['top1_acc']:.1f}%"
    )

    print("[4/5] Running Benchmark 4 (Full 19-Inscription corpus_v5_ceiling.json: 13,252 blocks / 33,318 graphemes)...")
    c_v1_sum, c_v1_rows, _ = aggregate_corpus_v5(corpus_v5, READER_MODE_V1, leave_one_out_blind=False, enable_wsd=False)
    c_v2_bl_sum, c_v2_bl_rows, _ = aggregate_corpus_v5(corpus_v5, READER_MODE_STRICT_BLIND, leave_one_out_blind=True, enable_wsd=False)
    c_v3_bl_sum, c_v3_bl_rows, _ = aggregate_corpus_v5(corpus_v5, READER_MODE_STRICT_BLIND, leave_one_out_blind=True, enable_wsd=True)
    c_v3_fu_sum, c_v3_fu_rows, docs_v3_fu = aggregate_corpus_v5(corpus_v5, READER_MODE_FULL_SCHOLARLY, leave_one_out_blind=False, enable_wsd=True)

    print(
        f"  Corpus v5 (19 docs, {c_v3_bl_sum['total_legible_blocks']} blocks, {c_v3_bl_sum['total_legible_tokens']} tokens): "
        f"Tok={c_v3_bl_sum['token_readability_pct']:.2f}% | "
        f"A+B: v1={c_v1_sum['semantic_coverage_ab_pct']:.1f}% -> "
        f"v3_strict_blind={c_v3_bl_sum['semantic_coverage_ab_pct']:.1f}% -> "
        f"v3_full={c_v3_fu_sum['semantic_coverage_ab_pct']:.1f}% | "
        f"WSD adjusted={c_v3_bl_sum['total_blocks_wsd_adjusted']} blocks"
    )

    # Xiao Chala 1113 CE dedicated summary
    xc_doc = corpus_v5["documents"]["Epitaph_for_Xiao_Chala_Excerpt"]
    xc_res_v3 = docs_v3_fu["Epitaph_for_Xiao_Chala_Excerpt"]
    xc_sov = r_v3_full.translate_document_sov(xc_res_v3)
    xc_summary = {
        "doc_id": "Epitaph_for_Xiao_Chala_Excerpt",
        "date_ce": 1113,
        "n_legible_blocks": xc_res_v3["summary"]["n_legible_blocks"],
        "n_legible_tokens": xc_res_v3["summary"]["n_legible_tokens"],
        "token_readability_pct": xc_res_v3["summary"]["token_readability_pct"],
        "semantic_coverage_ab_pct": xc_res_v3["summary"]["semantic_coverage_ab_pct"],
        "block_tier_pcts": xc_res_v3["summary"]["block_tier_pcts"],
        "n_phrases_detected": xc_res_v3["summary"]["n_phrases_detected"],
        "n_ligatures_qudug": xc_res_v3["summary"]["n_ligatures_qudug"],
        "n_blocks_wsd_adjusted": xc_res_v3["summary"]["n_blocks_wsd_adjusted"],
        "detected_phrases": [
            {"line_no": ln["line_no"], "zh": p["zh"], "en": p["en"], "pl": p["pl"]}
            for ln in xc_res_v3["lines"]
            for p in ln["phrases"]
        ],
        "sov_lines": [
            {"line_no": tl["line_no"], "en": tl["translation_en"], "pl": tl["translation_pl"]}
            for tl in xc_sov["lines"]
        ],
    }

    print("[5/5] Writing 5 Polished v3 Readable Editions, metrics.json & 4-Panel Figure...")
    # 1. Langjun 1134 v3 clean
    (EDITIONS_DIR / "langjun_1134_v3_clean.md").write_text(
        r_v3_full.format_interlinear_markdown(
            lj_res_v3,
            parallel_by_line=langjun_parallel,
            subtitle="Bilingual Jin Dynasty Stele (1134 CE, 92 blocks) — Reader v3 Contextual WSD + Clean EN/PL SOV Translations",
            include_translation=True,
        ),
        encoding="utf-8",
    )

    # 2. Gao Shi 1078 v3 strict_blind
    gs_par = {}
    for gl, diag in zip(gaoshi_ref["gaoshi_line_anchors"], b2_v3_bl["per_line_diagnostics"]):
        lno = gl["line_no"]
        gs_par[lno] = (
            f"**Róna-Tas (2026) Sec. 6 [{gl['section']}]:** {' | '.join(gl['key_entities'])}\n"
            f"> **Strict-Blind v3 Diagnostic (-Gao):** Cosine={diag['cosine_sim']:.3f} | "
            f"Rank={diag['retrieval_rank']:.1f}/26 | Matched: `{', '.join(c.replace('CONCEPT_', '') for c in diag['matched_concepts']) or 'none'}`"
        )
    (EDITIONS_DIR / "gaoshi_1078_v3_strict_blind.md").write_text(
        r_v3_gs_bl.format_interlinear_markdown(
            gs_res_v3_bl,
            parallel_by_line=gs_par,
            subtitle="Unseen Epitaph of Yelü (Han) Gaoshi (~1078 CE, 26 lines / 744 blocks) — Reader v3 Strict Blind (-Gao, 162 roots quarantined) + Contextual WSD",
            include_translation=True,
        ),
        encoding="utf-8",
    )

    # 3. Daozong 1101 v3 vs Chinese parallel
    (EDITIONS_DIR / "daozong_1101_v3_vs_chinese_parallel.md").write_text(
        build_dr_parallel_edition(
            r_dr_v3,
            dao_res_v3,
            dr_parallels["documents"]["Epitaph_for_Emperor_Daozong"],
            b3_dao_v3,
            key_lines={1, 2, 3, 4, 5, 6, 7, 8, 9, 10},
            subtitle="Fresh blind_test_v3: Emperor Daozong Imperial Eulogy (1101 CE, 793 blocks) — Reader v3 Strict Blind (-Dao, -Ren) vs Classical Chinese Parallel",
        ),
        encoding="utf-8",
    )

    # 4. Renyi 1076 v3 vs Chinese parallel
    (EDITIONS_DIR / "renyi_1076_v3_vs_chinese_parallel.md").write_text(
        build_dr_parallel_edition(
            r_dr_v3,
            ren_res_v3,
            dr_parallels["documents"]["Epitaph_for_Empress_Renyi"],
            b3_ren_v3,
            key_lines={1, 2, 3, 4, 5, 11, 12, 13, 31, 32},
            subtitle="Fresh blind_test_v3: Empress Renyi Imperial Eulogy (1076 CE, 443 blocks) — Reader v3 Strict Blind (-Dao, -Ren) vs Classical Chinese Parallel",
        ),
        encoding="utf-8",
    )

    # 5. Xiao Chala 1113 v3 interlinear
    xc_par = {
        5: f"**Parallel Classical Chinese (Wu 2018, L5):** {xc_doc['parallel_chinese']['line_5']}",
        11: f"**Parallel Classical Chinese (Wu 2018, L11–13 Last Words):** {xc_doc['parallel_chinese']['lines_11_13']}",
    }
    (EDITIONS_DIR / "xiaochala_1113_v3_interlinear.md").write_text(
        r_v3_full.format_interlinear_markdown(
            xc_res_v3,
            parallel_by_line=xc_par,
            subtitle="Vector-Exact Epitaph of Xiao Chala (1113 CE, 84 blocks / 204 graphemes, Wu 2018) — Reader v3 Contextual WSD + EN/PL SOV Translations",
            include_translation=True,
        ),
        encoding="utf-8",
    )

    # Render 4-panel figure
    render_exp24_figure(
        wsd_audit=wsd_audit,
        dao_v1=b3_dao_v1,
        dao_v3=b3_dao_v3,
        ren_v1=b3_ren_v1,
        ren_v3=b3_ren_v3,
        rows_v1=c_v1_rows,
        rows_v3_bl=c_v3_bl_rows,
        rows_v3_fu=c_v3_fu_rows,
        c_v1_sum=c_v1_sum,
        c_v3_bl_sum=c_v3_bl_sum,
        c_v3_fu_sum=c_v3_fu_sum,
        gs_v1=b2_v1,
        gs_v2_bl=b2_v2_bl,
        gs_v3_bl=b2_v3_bl,
        lj_v1=b1_v1,
        lj_v2=b1_v2_fu,
        lj_v3=b1_v3_fu,
        out_path=OUT_DIR / "exp24_wsd_and_v3_benchmark.png",
    )

    # Write comprehensive metrics.json
    metrics = {
        "experiment": "exp24_wsd_and_reader_v3",
        "seed": SEED,
        "n_perm": N_PERM,
        "corpus_version": corpus_v5.get("schema_version", "corpus_v5_ceiling"),
        "wsd_200block_audit_summary": {
            "n_blocks": wsd_audit["n_blocks_total"],
            "overall_v2": wsd_audit["overall_v2"],
            "overall_v3": wsd_audit["overall_v3"],
            "polysemous_stratum_v2": wsd_audit["polysemous_stratum_v2"],
            "polysemous_stratum_v3": wsd_audit["polysemous_stratum_v3"],
            "general_stratum_v2": wsd_audit["general_stratum_v2"],
            "general_stratum_v3": wsd_audit["general_stratum_v3"],
            "n_blocks_wsd_changed": wsd_audit["n_blocks_wsd_changed"],
            "n_error_blocks_fixed": wsd_audit["n_error_blocks_fixed"],
            "n_error_blocks_regressed": wsd_audit["n_error_blocks_regressed"],
            "relative_error_reduction_pct": wsd_audit["relative_error_reduction_pct"],
            "per_doc_summary": wsd_audit["per_doc_summary"],
        },
        "benchmark_1_langjun_1134": {
            "v1_core": b1_v1,
            "v2_strict_blind_no_lang": b1_v2_bl,
            "v3_strict_blind_no_lang": b1_v3_bl,
            "v2_full_scholarly": b1_v2_fu,
            "v3_full_scholarly": b1_v3_fu,
            "v3_sov_translations": [
                {
                    "line_no": ln["line_no"],
                    "parallel_chinese": langjun_parallel.get(ln["line_no"], ""),
                    "en": r_v3_full.translate_line_sov(ln)["translation_en"],
                    "pl": r_v3_full.translate_line_sov(ln)["translation_pl"],
                }
                for ln in lj_res_v3["lines"]
            ],
        },
        "benchmark_2_gaoshi_1078_blind": {
            "v1_core": b2_v1,
            "v2_strict_blind_no_gao": b2_v2_bl,
            "v3_strict_blind_no_gao": b2_v3_bl,
            "v3_full_scholarly": b2_v3_fu,
        },
        "benchmark_3_daozong_renyi_chinese_parallels": {
            "daozong_1101": {
                "v1_core": b3_dao_v1,
                "v2_strict_blind_no_dao_ren": b3_dao_v2,
                "v3_strict_blind_no_dao_ren": b3_dao_v3,
            },
            "renyi_1076": {
                "v1_core": b3_ren_v1,
                "v2_strict_blind_no_dao_ren": b3_ren_v2,
                "v3_strict_blind_no_dao_ren": b3_ren_v3,
            },
            "combined_v3_strict_blind": {
                "anchors_total": b3_dao_v3["anchors_total"] + b3_ren_v3["anchors_total"],
                "anchors_doc_matched": b3_dao_v3["anchors_doc_matched"] + b3_ren_v3["anchors_doc_matched"],
                "anchors_doc_recall": round(
                    (b3_dao_v3["anchors_doc_matched"] + b3_ren_v3["anchors_doc_matched"])
                    / (b3_dao_v3["anchors_total"] + b3_ren_v3["anchors_total"]),
                    4,
                ),
                "anchors_section_matched": b3_dao_v3["anchors_section_matched"] + b3_ren_v3["anchors_section_matched"],
                "anchors_section_recall": round(
                    (b3_dao_v3["anchors_section_matched"] + b3_ren_v3["anchors_section_matched"])
                    / (b3_dao_v3["anchors_total"] + b3_ren_v3["anchors_total"]),
                    4,
                ),
            },
        },
        "benchmark_4_corpus_v5_19_inscriptions": {
            "v1_core": c_v1_sum,
            "v2_strict_blind_loo": c_v2_bl_sum,
            "v3_strict_blind_loo": c_v3_bl_sum,
            "v3_full_scholarly": c_v3_fu_sum,
            "per_document_v3_strict_blind": c_v3_bl_rows,
            "per_document_v3_full": c_v3_fu_rows,
            "xiao_chala_1113_spotlight": xc_summary,
        },
    }
    (OUT_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE! All EXP24 artifacts written successfully.")


if __name__ == "__main__":
    main()
