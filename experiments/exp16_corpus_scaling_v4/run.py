"""EXP16 — Corpus Scaling v4 (18 Inscriptions, +217% over Wikisource-8) & Frozen blind_test_v3.

Combines:
  - All 9 vector_exact inscriptions from corpus_v3_expanded.json (8 Wikisource + Gao Shi 1078)
  - Upgraded Wu & Janhunen (2010) Xiao Dilu (DiX, 974/1,109 slots = 87.8%) and Yelü Xiangwen
    (Xiang, 1,417/1,611 slots = 88.0%) from template-verified index inversion (98.98% held-out
    row precision on pp. 331-372), tagging Xiao Dilu's 8-line poem (Base lines 44-51).
  - 7 newly digitized major Liao/Jin epitaphs from Chinggeltei et al. (1985) Qidan Xiaozi Yanjiu
    (verified at 93.6%-95.5% grapheme precision against Wikisource-8 Empress Xuanyi & Langjun):
      1. Emperor Daozong Eulogy (1101 CE, 793 blocks)   -> FROZEN blind_test_v3
      2. Empress Renyi Eulogy (1076 CE, 443 blocks)     -> FROZEN blind_test_v3
      3. Emperor Xingzong Eulogy (1055 CE, 583 blocks)  -> explore_v3_full
      4. Xiao Linggong Epitaph (1057 CE, 413 blocks)    -> explore_v3_full
      5. Prince of Xu Epitaph (1105 CE, 1,459 blocks)   -> explore_v3_full
      6. Xiao Zhonggong Epitaph (1150 CE, 1,688 blocks) -> explore_v3_full
      7. Gu Yelü Epitaph (1115 CE, 506 blocks)          -> explore_v3_full

Supports --verify-only for clean-checkout verification without scratch caches.
Deterministic SEED = 20261213.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
from collections import Counter
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
OUT_DIR = pathlib.Path(__file__).resolve().parent
SCRATCH_R2 = pathlib.Path(
    r"C:\Users\Szczepan\.gemini\antigravity\brain\71030efb-97d3-43d1-b68b-9a61214a8c47\scratch\open_sources\round2"
)
SEED = 20261213

BLIND_V2_DOCS = ["Epitaph_for_Yelü_Han_Gaoshi"]
BLIND_V3_DOCS = ["Epitaph_for_Emperor_Daozong", "Epitaph_for_Empress_Renyi"]
CONFLICT_CPS = ["18BC4", "18CA7", "18B50", "18C0C", "18C7D"]


def sha256_file(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build_wj_upgraded_doc(
    base_doc: dict[str, Any],
    grid: dict[str, dict[str, Any]],
    total_lines: int,
    max_slots_per_line: dict[int, int] | None = None,
    poetry_lines: set[int] | None = None,
) -> dict[str, Any]:
    """Rebuild DiX or Xiang from upgraded WJ2010 v3 grid with explicit □ gap barriers."""
    by_line: dict[int, dict[int, dict[str, Any]]] = {}
    for coord, rec in grid.items():
        if "-" not in coord:
            continue
        a, b = coord.split("-", 1)
        if not (a.isdigit() and b.isdigit()):
            continue
        ln, slot = int(a), int(b)
        by_line.setdefault(ln, {})[slot] = rec

    # Preserve existing line max-slot bounds from base_doc where larger
    base_max: dict[int, int] = {}
    for ln_obj in base_doc.get("lines", []):
        lno = int(ln_obj["line_no"])
        base_max[lno] = len(ln_obj.get("tokens_with_gaps", ln_obj.get("blocks", [])))

    lines_out = []
    all_blocks: list[list[str]] = []
    total_graphemes = 0
    total_gaps = 0
    tier_counts = Counter()

    for lno in range(1, total_lines + 1):
        slot_map = by_line.get(lno, {})
        max_s = max([0, base_max.get(lno, 0)] + list(slot_map.keys()))
        if max_slots_per_line and lno in max_slots_per_line:
            max_s = max(max_s, max_slots_per_line[lno])
        tokens_with_gaps: list[str] = []
        blocks: list[list[str]] = []
        n_gaps_line = 0
        for s in range(1, max_s + 1):
            rec = slot_map.get(s)
            if rec and rec.get("block"):
                blk_str = rec["block"]
                chars = list(blk_str)
                blocks.append(chars)
                all_blocks.append(chars)
                tokens_with_gaps.append(blk_str)
                total_graphemes += len(chars)
                tier_counts[rec.get("tier", "verified")] += 1
            else:
                tokens_with_gaps.append("□")
                n_gaps_line += 1
                total_gaps += 1
        ln_rec: dict[str, Any] = {
            "line_no": lno,
            "blocks": blocks,
            "n_blocks": len(blocks),
            "n_graphemes": sum(len(b) for b in blocks),
            "n_lacunae": n_gaps_line,
            "tokens_with_gaps": tokens_with_gaps,
        }
        if poetry_lines and lno in poetry_lines:
            ln_rec["section_type"] = "poetry"
        lines_out.append(ln_rec)

    out = dict(base_doc)
    out["fidelity_tier"] = "ocr_index_verified_v3"
    out["lines"] = lines_out
    out["blocks"] = all_blocks
    out["n_lines"] = len(lines_out)
    out["n_blocks"] = len(all_blocks)
    out["n_graphemes"] = total_graphemes
    out["n_lacuna_slots"] = total_gaps
    out["upgrade_tier_counts"] = dict(tier_counts)
    out["provenance_note"] = (
        "Upgraded WJ2010 Structured Block Index (pp. 273-372) via bitmap template + "
        "Ch.2/Ch.3 Romanization verification (98.98% held-out row precision on pp. 331-372); "
        "every unverified coordinate emitted as explicit □ gap barrier."
    )
    return out


def normalize_ch85_doc(ep: dict[str, Any]) -> dict[str, Any]:
    """Convert a ch85_clean_epitaphs_v4 entry into corpus_v4_scaled document schema."""
    lines_out = []
    all_blocks: list[list[str]] = []
    for ln in ep["lines"]:
        blocks = [list(b) if isinstance(b, str) else list(b) for b in ln["blocks"]]
        all_blocks.extend(blocks)
        lines_out.append({
            "line_no": int(ln["line_no"]),
            "blocks": blocks,
            "n_blocks": len(blocks),
            "n_graphemes": sum(len(b) for b in blocks),
            "n_lacunae": int(ln.get("n_lacunae", 0)),
            "tokens_with_gaps": list(ln["tokens_with_gaps"]),
        })
    return {
        "doc_id": ep["doc_id"],
        "short_id": ep["short_id"],
        "date_ce": ep.get("date_ce"),
        "dynasty": ep.get("dynasty", "Liao"),
        "genre": ep.get("genre", "epitaph"),
        "zh_title": ep.get("zh_title", ""),
        "has_parallel_chinese": bool(ep.get("has_parallel_chinese", False)),
        "fidelity_tier": "ch85_template_verified",
        "source": f"Chinggeltei et al. (1985) Qidan Xiaozi Yanjiu, pp. {ep.get('ch85_pages', '')}",
        "siglum": ep.get("siglum", ""),
        "n_lines": len(lines_out),
        "n_blocks": len(all_blocks),
        "n_graphemes": sum(len(b) for b in all_blocks),
        "n_lacuna_slots": int(ep.get("n_lacuna_slots", 0)),
        "coverage_pct": float(ep.get("coverage_pct", 0.0)),
        "collisions_dropped": int(ep.get("collisions_dropped", 0)),
        "lines": lines_out,
        "blocks": all_blocks,
    }


def compute_corpus_counts(corp: dict[str, Any]) -> dict[str, Any]:
    docs = corp["documents"]
    tier_blocks = Counter()
    tier_toks = Counter()
    tier_docs = Counter()
    doc_rows = []
    for did, d in docs.items():
        ft = d.get("fidelity_tier", "vector_exact")
        nb = sum(len(ln["blocks"]) for ln in d["lines"])
        ng = sum(len(b) for ln in d["lines"] for b in ln["blocks"])
        nl = sum(ln.get("n_lacunae", 0) for ln in d["lines"])
        tier_docs[ft] += 1
        tier_blocks[ft] += nb
        tier_toks[ft] += ng
        doc_rows.append({
            "doc_id": did,
            "short_id": d.get("short_id", did),
            "date_ce": d.get("date_ce"),
            "fidelity_tier": ft,
            "has_parallel_chinese": bool(d.get("has_parallel_chinese", False)),
            "n_lines": len(d["lines"]),
            "n_blocks": nb,
            "n_graphemes": ng,
            "n_lacuna_slots": nl,
        })
    return {
        "n_documents": len(docs),
        "total_legible_blocks": sum(r["n_blocks"] for r in doc_rows),
        "total_legible_graphemes": sum(r["n_graphemes"] for r in doc_rows),
        "total_lacuna_slots": sum(r["n_lacuna_slots"] for r in doc_rows),
        "by_fidelity_tier": {
            t: {"docs": tier_docs[t], "blocks": tier_blocks[t], "graphemes": tier_toks[t]}
            for t in sorted(tier_docs)
        },
        "documents": doc_rows,
    }


def count_graphemes_in_docs(corp: dict[str, Any], doc_ids: set[str]) -> Counter:
    c = Counter()
    for did in doc_ids:
        if did not in corp["documents"]:
            continue
        for ln in corp["documents"][did]["lines"]:
            for b in ln["blocks"]:
                c.update(b)
    return c


def plot_frontier(metrics: dict[str, Any], out_png: pathlib.Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel A: Corpus Scaling (ws8 -> v3 -> v4)
    ax = axes[0]
    stages = ["EXP00\n(WS-8)", "EXP13\n(v3, 11 docs)", "EXP16\n(v4, 18 docs)"]
    blocks = [
        metrics["scale_progression"]["ws8_blocks"],
        metrics["scale_progression"]["v3_blocks"],
        metrics["scale_progression"]["v4_blocks"],
    ]
    colors = ["#4C6EF5", "#0B7285", "#1B5E20"]
    bars = ax.bar(stages, blocks, color=colors, edgecolor="#111111", width=0.58)
    for b, v in zip(bars, blocks):
        ax.text(b.get_x() + b.get_width() / 2, v + 220, f"{v:,}", ha="center", va="bottom", fontweight="bold", fontsize=10)
    ax.set_ylabel("Legible Word Blocks")
    ax.set_title("A. Corpus Scaling (+217% vs WS-8)", fontweight="bold")
    ax.set_ylim(0, max(blocks) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel B: Frontier Wall Crossing (f>=5 and f>=10)
    ax = axes[1]
    x = np.arange(3)
    w = 0.34
    f67_5 = [metrics["frontier_progression"]["orig67_ge5"][k] for k in ("ws8", "v3_total", "v4_total")]
    f67_10 = [metrics["frontier_progression"]["orig67_ge10"][k] for k in ("ws8", "v3_total", "v4_total")]
    f31_5 = [metrics["frontier_progression"]["unres31_ge5"][k] for k in ("ws8", "v3_total", "v4_total")]
    f31_10 = [metrics["frontier_progression"]["unres31_ge10"][k] for k in ("ws8", "v3_total", "v4_total")]
    ax.plot(x, f67_5, "o-", color="#1D4E89", lw=2.2, label="Orig 67: f ≥ 5")
    ax.plot(x, f67_10, "s--", color="#1D4E89", lw=1.8, label="Orig 67: f ≥ 10")
    ax.plot(x, f31_5, "o-", color="#C92A2A", lw=2.2, label="Unresolved 31: f ≥ 5")
    ax.plot(x, f31_10, "s--", color="#C92A2A", lw=1.8, label="Unresolved 31: f ≥ 10")
    for xi in range(3):
        ax.annotate(str(f67_5[xi]), (xi, f67_5[xi]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8.5, color="#1D4E89", fontweight="bold")
        ax.annotate(str(f31_5[xi]), (xi, f31_5[xi]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8.5, color="#C92A2A", fontweight="bold")
        ax.annotate(str(f31_10[xi]), (xi, f31_10[xi]), textcoords="offset points", xytext=(0, -12), ha="center", fontsize=8.5, color="#C92A2A")
    ax.set_xticks(x)
    ax.set_xticklabels(["WS-8", "v3 (11)", "v4 (18)"])
    ax.set_ylabel("Sign Types Above Frequency Threshold")
    ax.set_title("B. Breaking the Decodability Wall", fontweight="bold")
    ax.legend(fontsize=8, frameon=True, loc="upper left")
    ax.grid(True, linestyle="--", alpha=0.35)

    # Panel C: Frequency Growth of 5 EXP12/14 Conflict Signs
    ax = axes[2]
    conf = metrics["conflict_5_growth"]
    labels = [f"{r['codepoint']}\n({r['rt_proposal']})" for r in conf]
    c_ws8 = [r["ws8"] for r in conf]
    c_v3 = [r["v3_total"] for r in conf]
    c_v4 = [r["v4_total"] for r in conf]
    cx = np.arange(len(labels))
    bw = 0.26
    ax.bar(cx - bw, c_ws8, bw, label="WS-8", color="#ADB5BD", edgecolor="#222")
    ax.bar(cx, c_v3, bw, label="v3 (11)", color="#339AF0", edgecolor="#222")
    ax.bar(cx + bw, c_v4, bw, label="v4 (18)", color="#D9480F", edgecolor="#222")
    for xi, val in enumerate(c_v4):
        ax.text(xi + bw, val + 1.0, str(val), ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#D9480F")
    ax.set_xticks(cx)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("Observed Token Count")
    ax.set_title("C. 5 EXP12/14 Conflicts in Corpus v4", fontweight="bold")
    ax.legend(fontsize=8)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    plt.tight_layout()
    fig.savefig(out_png, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify-only", action="store_true", help="Verify existing corpus_v4_scaled.json without scratch caches")
    args = ap.parse_args()

    corp_v3 = json.loads((PROCESSED / "corpus_v3_expanded.json").read_text(encoding="utf-8"))
    splits_v2 = json.loads((PROCESSED / "splits_v2.json").read_text(encoding="utf-8"))
    lex_v2 = json.loads((PROCESSED / "lexicon_multilayer_v2.json").read_text(encoding="utf-8"))
    scout_add = json.loads((PROCESSED / "scout_literature_additions.json").read_text(encoding="utf-8"))
    kane_lex = json.loads((PROCESSED / "kane2009_lexicon.json").read_text(encoding="utf-8"))

    v4_path = PROCESSED / "corpus_v4_scaled.json"
    splits_v3_path = PROCESSED / "splits_v3.json"

    wj_cache_path = SCRATCH_R2 / "wj2010_upgraded_v3_cache.json"
    ch85_cache_path = SCRATCH_R2 / "ch85_clean_epitaphs_v4.json"

    benchmarks_meta: dict[str, Any] = {}
    mode = "cached_json_verification"

    if not args.verify_only and wj_cache_path.exists() and ch85_cache_path.exists():
        mode = "live_build_from_verified_caches"
        wj_cache = json.loads(wj_cache_path.read_text(encoding="utf-8"))
        ch85_cache = json.loads(ch85_cache_path.read_text(encoding="utf-8"))
        benchmarks_meta["wj2010_heldout_pp331_372"] = wj_cache["validation_heldout_pp331_372"]
        benchmarks_meta["ch85_vs_wikisource8"] = ch85_cache["benchmarks_vs_wikisource8"]

        docs_v4: dict[str, Any] = {}
        for did, doc in corp_v3["documents"].items():
            if did == "Epitaph_for_Xiao_Dilu":
                # Xiao Dilu Base has 8-line poem on lines 44..51 (51 total lines: 25 cover + 26 base)
                docs_v4[did] = build_wj_upgraded_doc(
                    doc, wj_cache["grids"]["D"], total_lines=51, poetry_lines=set(range(44, 52))
                )
            elif did == "Epitaph_for_Yelü_Xiangwen":
                docs_v4[did] = build_wj_upgraded_doc(doc, wj_cache["grids"]["X"], total_lines=48)
            else:
                docs_v4[did] = doc

        for ep_id, ep in ch85_cache["epitaphs"].items():
            docs_v4[ep_id] = normalize_ch85_doc(ep)

        corp_v4 = {
            "schema_version": "corpus_v4_scaled",
            "seed": SEED,
            "description": (
                "18-inscription gap-aware Khitan Small Script corpus combining 9 vector_exact texts "
                "(8 Wikisource + Róna-Tas 2026 Gao Shi), 2 upgraded Wu & Janhunen (2010) epitaphs "
                "(Xiao Dilu, Yelü Xiangwen), and 7 Chinggeltei (1985) template-verified epitaphs."
            ),
            "validation_benchmarks": benchmarks_meta,
            "documents": docs_v4,
        }
        v4_path.write_text(json.dumps(corp_v4, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        ws8_docs = list(splits_v2["explore_v2_vector"]["docs"])
        all_docs = list(docs_v4.keys())
        explore_v3_full = [d for d in all_docs if d not in set(BLIND_V2_DOCS) and d not in set(BLIND_V3_DOCS)]
        splits_v3 = {
            "schema_version": "splits_v3",
            "seed": SEED,
            "blind_test_v3": BLIND_V3_DOCS,
            "blind_test_v2": BLIND_V2_DOCS,
            "explore_v3_vector": ws8_docs,
            "explore_v3_full": explore_v3_full,
            "legacy_splits_v2": splits_v2,
            "frozen_rationale": (
                "Emperor Daozong (1101 CE, 793 blocks) and Empress Renyi (1076 CE, 443 blocks) are "
                "frozen strictly as blind_test_v3 prior to EXP19/EXP20 modeling; both have published "
                "parallel Chinese imperial eulogies and were never seen in EXP00-EXP15."
            ),
        }
        splits_v3_path.write_text(json.dumps(splits_v3, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        if not v4_path.exists() or not splits_v3_path.exists():
            raise FileNotFoundError("corpus_v4_scaled.json / splits_v3.json missing and scratch caches unavailable.")
        corp_v4 = json.loads(v4_path.read_text(encoding="utf-8"))
        splits_v3 = json.loads(splits_v3_path.read_text(encoding="utf-8"))
        benchmarks_meta = corp_v4.get("validation_benchmarks", {})

    # Integrity checks
    assert set(splits_v3["blind_test_v3"]).isdisjoint(set(splits_v3["explore_v3_full"]))
    assert set(splits_v3["blind_test_v2"]).isdisjoint(set(splits_v3["explore_v3_full"]))
    assert set(splits_v3["blind_test_v2"]).isdisjoint(set(splits_v3["blind_test_v3"]))

    summary_v4 = compute_corpus_counts(corp_v4)
    summary_v3 = compute_corpus_counts(corp_v3)
    ws8_set = set(splits_v3["explore_v3_vector"])
    v3_all_set = set(corp_v3["documents"].keys())
    v4_all_set = set(corp_v4["documents"].keys())
    v4_exp_set = set(splits_v3["explore_v3_full"])
    b2_set = set(splits_v3["blind_test_v2"])
    b3_set = set(splits_v3["blind_test_v3"])

    c_ws8 = count_graphemes_in_docs(corp_v4, ws8_set)
    c_v3 = count_graphemes_in_docs(corp_v3, v3_all_set)
    c_v4_exp = count_graphemes_in_docs(corp_v4, v4_exp_set)
    c_v4_b2 = count_graphemes_in_docs(corp_v4, b2_set)
    c_v4_b3 = count_graphemes_in_docs(corp_v4, b3_set)
    c_v4 = count_graphemes_in_docs(corp_v4, v4_all_set)

    # Identify original 67 unread signs in ws8, and 31 still-unresolved after EXP08 + Scout 9
    orig67 = sorted(
        [g for g in c_ws8 if kane_lex.get(g, {}).get("category") == "undeciphered"],
        key=lambda g: (-c_ws8[g], ord(g)),
    )
    resolved_cps = set()
    for g, ent in lex_v2["entries"].items():
        if ent.get("exp08_26_proposals") or ent.get("scout_9_additions") or f"{ord(g):05X}" == "18CD1":
            resolved_cps.add(f"{ord(g):05X}")
    unres31 = [g for g in orig67 if f"{ord(g):05X}" not in resolved_cps]
    all_kane_unread_v4 = sorted(
        [g for g in c_v4 if kane_lex.get(g, {}).get("category") == "undeciphered"],
        key=lambda g: (-c_v4[g], ord(g)),
    )
    new_unread_outside_ws8 = [g for g in all_kane_unread_v4 if g not in set(orig67)]

    def wall_stats(signs: list[str], thr: int) -> dict[str, int]:
        return {
            "ws8": sum(1 for g in signs if c_ws8[g] >= thr),
            "v3_total": sum(1 for g in signs if c_v3[g] >= thr),
            "v4_explore": sum(1 for g in signs if c_v4_exp[g] >= thr),
            "v4_total": sum(1 for g in signs if c_v4[g] >= thr),
        }

    rt_prop_map = {
        f"{ord(g):05X}": (ent.get("exp08_26_proposals") or {}).get("reading_or_gloss", "")
        for g, ent in lex_v2["entries"].items()
    }
    conflict_rows = []
    for cp in CONFLICT_CPS:
        g = chr(int(cp, 16))
        conflict_rows.append({
            "codepoint": f"U+{cp}",
            "glyph": g,
            "rt_proposal": rt_prop_map.get(cp, ""),
            "ws8": c_ws8[g],
            "v3_total": c_v3[g],
            "v4_explore": c_v4_exp[g],
            "v4_blind_v2_gao": c_v4_b2[g],
            "v4_blind_v3_daorenyi": c_v4_b3[g],
            "v4_total": c_v4[g],
        })

    top_unres31_rows = []
    for g in sorted(unres31, key=lambda x: (-c_v4[x], ord(x))):
        top_unres31_rows.append({
            "codepoint": f"U+{ord(g):05X}",
            "glyph": g,
            "ws8": c_ws8[g],
            "v3_total": c_v3[g],
            "v4_explore": c_v4_exp[g],
            "v4_blind_v2_gao": c_v4_b2[g],
            "v4_blind_v3_daorenyi": c_v4_b3[g],
            "v4_total": c_v4[g],
        })

    ws8_blocks = sum(r["n_blocks"] for r in summary_v4["documents"] if r["doc_id"] in ws8_set)
    ws8_toks = sum(r["n_graphemes"] for r in summary_v4["documents"] if r["doc_id"] in ws8_set)
    b3_blocks = sum(r["n_blocks"] for r in summary_v4["documents"] if r["doc_id"] in b3_set)
    b3_toks = sum(r["n_graphemes"] for r in summary_v4["documents"] if r["doc_id"] in b3_set)
    exp_blocks = sum(r["n_blocks"] for r in summary_v4["documents"] if r["doc_id"] in v4_exp_set)
    exp_toks = sum(r["n_graphemes"] for r in summary_v4["documents"] if r["doc_id"] in v4_exp_set)

    metrics = {
        "experiment": "exp16_corpus_scaling_v4",
        "seed": SEED,
        "mode": mode,
        "corpus_v4_sha256": sha256_file(v4_path),
        "splits_v3_sha256": sha256_file(splits_v3_path),
        "validation_benchmarks": benchmarks_meta,
        "scale_progression": {
            "ws8_docs": 8,
            "ws8_blocks": ws8_blocks,
            "ws8_graphemes": ws8_toks,
            "v3_docs": summary_v3["n_documents"],
            "v3_blocks": summary_v3["total_legible_blocks"],
            "v3_graphemes": summary_v3["total_legible_graphemes"],
            "v4_docs": summary_v4["n_documents"],
            "v4_blocks": summary_v4["total_legible_blocks"],
            "v4_graphemes": summary_v4["total_legible_graphemes"],
            "v4_gain_vs_ws8_blocks_pct": round(100.0 * (summary_v4["total_legible_blocks"] - ws8_blocks) / ws8_blocks, 2),
            "v4_gain_vs_v3_blocks_pct": round(100.0 * (summary_v4["total_legible_blocks"] - summary_v3["total_legible_blocks"]) / summary_v3["total_legible_blocks"], 2),
            "v4_unique_graphemes": len(c_v4),
        },
        "splits_v3_summary": {
            "explore_v3_full_docs": len(v4_exp_set),
            "explore_v3_full_blocks": exp_blocks,
            "explore_v3_full_graphemes": exp_toks,
            "blind_test_v2_docs": BLIND_V2_DOCS,
            "blind_test_v2_blocks": sum(r["n_blocks"] for r in summary_v4["documents"] if r["doc_id"] in b2_set),
            "blind_test_v2_graphemes": sum(r["n_graphemes"] for r in summary_v4["documents"] if r["doc_id"] in b2_set),
            "blind_test_v3_docs": BLIND_V3_DOCS,
            "blind_test_v3_blocks": b3_blocks,
            "blind_test_v3_graphemes": b3_toks,
        },
        "corpus_v4_summary": summary_v4,
        "frontier_progression": {
            "n_orig67": len(orig67),
            "n_unres31": len(unres31),
            "n_new_kane_unread_outside_ws8": len(new_unread_outside_ws8),
            "orig67_ge5": wall_stats(orig67, 5),
            "orig67_ge10": wall_stats(orig67, 10),
            "unres31_ge5": wall_stats(unres31, 5),
            "unres31_ge10": wall_stats(unres31, 10),
            "unres31_tokens": {
                "ws8": sum(c_ws8[g] for g in unres31),
                "v3_total": sum(c_v3[g] for g in unres31),
                "v4_explore": sum(c_v4_exp[g] for g in unres31),
                "v4_total": sum(c_v4[g] for g in unres31),
            },
        },
        "conflict_5_growth": conflict_rows,
        "unresolved_31_growth": top_unres31_rows,
    }

    (OUT_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    plot_frontier(metrics, OUT_DIR / "exp16_corpus_scaling_frontier.png")

    # Write concise notes.md
    lines_md = [
        "# Experiment 16: Corpus Scaling v4 (18 Inscriptions) & Frozen `blind_test_v3`",
        "",
        f"**Mode:** `{mode}` · **Seed:** `{SEED}`",
        f"- **Corpus v4 Total:** **{summary_v4['n_documents']} inscriptions**, **{summary_v4['total_legible_blocks']:,} legible blocks** (`+{metrics['scale_progression']['v4_gain_vs_ws8_blocks_pct']}%` vs WS-8 `4,148`; `+{metrics['scale_progression']['v4_gain_vs_v3_blocks_pct']}%` vs v3 `7,108`), **{summary_v4['total_legible_graphemes']:,} legible graphemes**, **{len(c_v4)} unique types**.",
        f"- **Upgraded Wu & Janhunen (2010) (`98.98%` held-out row precision on pp. 331–372):** *Xiao Dilu* (`DiX`) **974/1,109 (87.8%)** blocks (Base lines 44–51 tagged `poetry`); *Yelü Xiangwen* (`Xiang`) **1,417/1,611 (88.0%)** blocks.",
        f"- **7 Newly Digitized Chinggeltei (1985) Epitaphs (`93.6%`–`95.5%` grapheme precision vs Wikisource-8 *Xuanyi* & *Langjun*):** *Daozong* (793B), *Empress Renyi* (443B), *Xingzong* (583B), *Xiao Linggong* (413B), *Prince of Xu* (1,459B), *Xiao Zhonggong* (1,688B), *Gu Yelü* (506B) = **+5,885 blocks / +14,975 graphemes**.",
        f"- **Fresh Frozen `blind_test_v3`:** `Epitaph_for_Emperor_Daozong` (1101 CE) + `Epitaph_for_Empress_Renyi` (1076 CE) = **{b3_blocks:,} legible blocks / {b3_toks:,} graphemes** (both have parallel Chinese imperial eulogies; strictly isolated from `explore_v3_full` = {exp_blocks:,} blocks and `blind_test_v2` = *Gao Shi* 744 blocks).",
        "",
        "## Decodability Wall Shift (`ws8 → v3 → v4`)",
        f"- **Original 67 Kane unread:** `f ≥ 5`: **{metrics['frontier_progression']['orig67_ge5']['ws8']} → {metrics['frontier_progression']['orig67_ge5']['v3_total']} → {metrics['frontier_progression']['orig67_ge5']['v4_total']}**; `f ≥ 10`: **{metrics['frontier_progression']['orig67_ge10']['ws8']} → {metrics['frontier_progression']['orig67_ge10']['v3_total']} → {metrics['frontier_progression']['orig67_ge10']['v4_total']}**.",
        f"- **31 Still-Unresolved WS-8 signs:** `f ≥ 5`: **{metrics['frontier_progression']['unres31_ge5']['ws8']} → {metrics['frontier_progression']['unres31_ge5']['v3_total']} → {metrics['frontier_progression']['unres31_ge5']['v4_total']}**; `f ≥ 10`: **{metrics['frontier_progression']['unres31_ge10']['ws8']} → {metrics['frontier_progression']['unres31_ge10']['v3_total']} → {metrics['frontier_progression']['unres31_ge10']['v4_total']}** (`{metrics['frontier_progression']['unres31_tokens']['ws8']} → {metrics['frontier_progression']['unres31_tokens']['v4_total']}` tokens!).",
        "",
        "## 5 `EXP12/14` Conflict Signs Growth",
        "| Codepoint | RT2026 | WS-8 | v3 | v4 Explore | Blind v2 (Gao) | Blind v3 (Dao+Renyi) | v4 Total |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in conflict_rows:
        lines_md.append(
            f"| `{r['codepoint']}` | `{r['rt_proposal']}` | {r['ws8']} | {r['v3_total']} | {r['v4_explore']} | {r['v4_blind_v2_gao']} | {r['v4_blind_v3_daorenyi']} | **{r['v4_total']}** |"
        )
    lines_md.append("")
    lines_md.append("![Experiment 16 Corpus Scaling & Frontier Shift](exp16_corpus_scaling_frontier.png)")
    (OUT_DIR / "notes.md").write_text("\n".join(lines_md) + "\n", encoding="utf-8")

    print(f"[EXP16 OK] mode={mode}")
    print(f"  v4: {summary_v4['n_documents']} docs | {summary_v4['total_legible_blocks']:,} blocks (+{metrics['scale_progression']['v4_gain_vs_ws8_blocks_pct']}% vs ws8) | {summary_v4['total_legible_graphemes']:,} graphemes")
    print(f"  explore_v3_full: {exp_blocks:,}B | blind_v2 (Gao): 744B | blind_v3 (Dao+Renyi): {b3_blocks:,}B")
    print(f"  Unres31 walls: f>=5 ({metrics['frontier_progression']['unres31_ge5']['ws8']}->{metrics['frontier_progression']['unres31_ge5']['v4_total']}), f>=10 ({metrics['frontier_progression']['unres31_ge10']['ws8']}->{metrics['frontier_progression']['unres31_ge10']['v4_total']})")
    for r in conflict_rows:
        print(f"  Conflict {r['codepoint']} ({r['rt_proposal']}): ws8={r['ws8']} -> v3={r['v3_total']} -> v4={r['v4_total']} (b2={r['v4_blind_v2_gao']}, b3={r['v4_blind_v3_daorenyi']})")


if __name__ == "__main__":
    main()
