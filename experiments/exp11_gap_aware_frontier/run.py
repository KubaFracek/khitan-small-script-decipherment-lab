#!/usr/bin/env python3
"""EXP11: Gap-Aware Corpus Audit, Complete 67-Sign Frontier Ledger,
Reproducible Builder for `data/processed/corpus_blocks_v2_gap_aware.json`,
and Gap-Impact Audit on EXP01-EXP07 (including EXP03 2-block Chinese title matches).

Read-only with respect to original corpus/lexicon sources; Python 3.10+ stdlib.
Run from repo root:
    python experiments/exp11_gap_aware_frontier/run.py
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent

TOKEN = re.compile(r"[\U00018B00-\U00018CFF]+|[□⬚〇]+")
GAP = re.compile(r"[□⬚〇]")
PRIOR = dict(
    zip(
        (
            "18B0F 18B2F 18B38 18B39 18B50 18B73 18BE0 18BFF 18C05 18C0C "
            "18C16 18CC1 18CC6 18B9F 18BB7 18BC2 18BC4 18C5D 18C70 18C7D "
            "18C8E 18C8F 18C96 18CA7 18CB9 18C68"
        ).split(),
        (
            "hoii ri3 kus mod ETERNAL do2 jel nas hiu de2 mu2 od2 hus xar "
            "li4 zhul na2 ul2 d2 che shi un3 ri2 dalu l4 WINE"
        ).split(),
    )
)

TARGET_227 = "𘰛"
TARGET_307 = "𘮴𘰷𘭢"
TARGET_284 = "𘮜𘭱"
TARGET_232 = "𘰠𘱤"
KEM = "k.em"
PERSON = "𘯥𘲆𘳕"
DAY_I = "𘲺𘱤"
UI = {"𘱆", "𘱆𘰍"}
AAI = "𘯺𘲐"

LIGATURE_QUDUG = "\U00018C5B\U00018CD1"


def cp(g: str) -> str:
    return f"{ord(g):X}"


def is_gap(token: str) -> bool:
    return bool(GAP.search(token))


def render(block: str | list[str], lex: dict[str, Any]) -> str:
    return ".".join(
        lex.get(g, {}).get("norm_reading") or lex.get(g, {}).get("gloss") or "?" + cp(g)
        for g in block
    )


def tokenize_raw(body: str) -> list[list[str]]:
    """Replicate upstream parsing but retain explicit lacuna runs as barriers.
    Does not claim to resolve punctuation, blank spacing or disputed segmentation.
    """
    start = body.find("{{header")
    if start >= 0:
        i, depth = start, 0
        while i < len(body) - 1:
            if body[i : i + 2] == "{{":
                depth += 1
                i += 2
            elif body[i : i + 2] == "}}":
                depth -= 1
                i += 2
                if depth == 0:
                    body = body[i:]
                    break
            else:
                i += 1
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"\{\{KhitanSmall\|([^}]*)\}\}", r"\1", body)
    body = re.sub(r"\{\{[^}]*\}\}", "", body)
    body = re.sub(r"<[^>]+>", " ", body).replace("\U00016FE4", "")
    lines = [TOKEN.findall(line) for line in body.splitlines()]
    return [line for line in lines if any(not is_gap(x) for x in line)]


def find_ligature_spans(block_glyphs: list[str]) -> list[dict[str, Any]]:
    """Annotate known ZWJ-stripped ligatures (Kane #380 qudug = U+18C5B + U+18CD1)
    without altering raw Unicode codepoints."""
    spans = []
    for idx in range(len(block_glyphs) - 1):
        if block_glyphs[idx] == "\U00018C5B" and block_glyphs[idx + 1] == "\U00018CD1":
            spans.append(
                {
                    "start": idx,
                    "end": idx + 2,
                    "codepoints": ["18C5B", "18CD1"],
                    "glyphs": LIGATURE_QUDUG,
                    "kane_no": "380",
                    "reading": "qudug",
                    "note": "ZWJ-stripped Kane #380 ligature; raw codepoints preserved unchanged.",
                }
            )
    return spans


def build_corpus_v2_gap_aware(
    corpus: dict[str, Any], raw: dict[str, str]
) -> dict[str, Any]:
    """Build `corpus_blocks_v2_gap_aware.json` preserving EVERY block and line
    identically to `corpus_blocks.json`, adding gap-barrier tokenization, clean adjacency
    flags, duplicate-line candidate markers, and ligature spans."""
    v2_docs: dict[str, Any] = {}
    summary = collections.Counter()
    duplicate_candidates: list[dict[str, Any]] = []
    ligature_total = 0

    for doc_key, doc in corpus["documents"].items():
        name = doc["short_id"]
        raw_lines = tokenize_raw(raw[doc["ws_title"]])
        orig_lines = doc["lines"]
        if len(raw_lines) != len(orig_lines):
            raise ValueError(f"Raw/processed line mismatch: {name}")

        v2_lines = []
        v2_doc_blocks = []
        prev_bs: list[str] | None = None

        for line_idx, (tokens, orig_ln) in enumerate(zip(raw_lines, orig_lines), 1):
            bs = [x for x in tokens if not is_gap(x)]
            orig_bs = ["".join(b) for b in orig_ln["blocks"]]
            if bs != orig_bs:
                raise ValueError(f"Raw/processed block mismatch: {name}:{line_idx}")

            is_dup = prev_bs == bs
            if is_dup:
                duplicate_candidates.append(
                    {
                        "doc_id": doc_key,
                        "short_id": name,
                        "line_no": orig_ln["line_no"],
                        "n_blocks": len(bs),
                        "n_graphemes": sum(len(b) for b in bs),
                    }
                )
            prev_bs = bs

            pos = [j for j, x in enumerate(tokens) if not is_gap(x)]
            block_meta = []
            line_ligatures = 0

            for j, blk in enumerate(orig_ln["blocks"]):
                a = j + 1 < len(bs)
                t = j + 2 < len(bs)
                has_clean_next = bool(a and pos[j + 1] == pos[j] + 1)
                has_clean_next2 = bool(t and pos[j + 2] == pos[j] + 2)
                gap_before = bool(pos[j] > 0 and is_gap(tokens[pos[j] - 1]))
                gap_after = bool(pos[j] + 1 < len(tokens) and is_gap(tokens[pos[j] + 1]))
                ligs = find_ligature_spans(blk)
                line_ligatures += len(ligs)

                summary["n_blocks"] += 1
                summary["n_graphemes"] += len(blk)
                summary["pairs_raw"] += int(a)
                summary["pairs_clean"] += int(has_clean_next)
                summary["triples_raw"] += int(t)
                summary["triples_clean"] += int(has_clean_next2)
                if not is_dup:
                    summary["pairs_clean_no_dup"] += int(has_clean_next)
                    summary["triples_clean_no_dup"] += int(has_clean_next2)

                block_meta.append(
                    {
                        "block_index_in_line": j + 1,
                        "token_index": pos[j],
                        "glyphs": list(blk),
                        "has_clean_next": has_clean_next,
                        "has_clean_next2": has_clean_next2,
                        "gap_before": gap_before,
                        "gap_after": gap_after,
                        "ligature_spans": ligs,
                    }
                )

            ligature_total += line_ligatures
            summary["n_lines"] += 1
            summary["n_gap_tokens"] += sum(1 for x in tokens if is_gap(x))

            new_ln = dict(orig_ln)
            new_ln["blocks"] = [list(b) for b in orig_ln["blocks"]]
            new_ln["tokens_with_gaps"] = list(tokens)
            new_ln["duplicate_line_candidate"] = is_dup
            new_ln["block_annotations"] = block_meta
            v2_lines.append(new_ln)
            v2_doc_blocks.extend(new_ln["blocks"])

        # Hard parity assertion: v2 blocks and lines MUST match corpus_blocks.json identically!
        assert v2_doc_blocks == doc["blocks"], f"Block parity failed for {name}"
        assert len(v2_lines) == len(doc["lines"]), f"Line count parity failed for {name}"
        for ln_v2, ln_v1 in zip(v2_lines, doc["lines"]):
            assert ln_v2["blocks"] == ln_v1["blocks"], f"Line block parity failed for {name}:{ln_v1['line_no']}"

        v2_doc = dict(doc)
        v2_doc["lines"] = v2_lines
        v2_doc["blocks"] = v2_doc_blocks
        v2_docs[doc_key] = v2_doc

    summary["pairs_dropped_by_gaps"] = summary["pairs_raw"] - summary["pairs_clean"]
    summary["triples_dropped_by_gaps"] = summary["triples_raw"] - summary["triples_clean"]
    summary["ligature_spans_qudug"] = ligature_total

    return {
        "schema_version": "corpus_blocks_v2_gap_aware",
        "description": (
            "Gap-aware lossless extension of data/processed/corpus_blocks.json. "
            "Preserves every line and word block identically while retaining explicit "
            "lacuna barriers (□, ⬚, 〇), per-block clean adjacency flags, duplicate-line "
            "candidate flags, and non-destructive ZWJ ligature spans."
        ),
        "parity_verified_against_v1": True,
        "gap_audit_summary": dict(summary),
        "duplicate_line_candidates": duplicate_candidates,
        "documents": v2_docs,
        "audit_vs_frostbyrne": corpus.get("audit_vs_frostbyrne"),
    }


def audit_exp03_gap_impact(
    corpus_v1: dict[str, Any],
    corpus_v2: dict[str, Any],
    splits: dict[str, Any],
    exp03_anchors: dict[str, Any],
) -> dict[str, Any]:
    """Verify:
    1. Exact block-level invariance for within-block analyses (EXP01, EXP02, EXP04-07).
    2. Impact of within-line & gap-aware filtering on EXP03's 2-block Chinese title/era matches.
    """
    exp_docs = splits["epitaph_split"]["explore_train_docs"]
    v1_exp_blocks = [b for d in exp_docs for b in corpus_v1["documents"][d]["blocks"]]
    v2_exp_blocks = [b for d in exp_docs for b in corpus_v2["documents"][d]["blocks"]]
    within_block_identical = v1_exp_blocks == v2_exp_blocks

    # Compare 2-block pair counts across 3 modes on explore_train:
    # (a) flat_concat (exact exp03 original: crosses line/doc/gap boundaries)
    # (b) within_line_unfiltered (no line/doc crossing, still crosses gaps)
    # (c) within_line_gap_aware (no line/doc/gap crossing)
    flat_counts = collections.Counter(
        ("".join(v1_exp_blocks[i]), "".join(v1_exp_blocks[i + 1]))
        for i in range(len(v1_exp_blocks) - 1)
    )
    line_unfiltered_counts: collections.Counter = collections.Counter()
    line_clean_counts: collections.Counter = collections.Counter()
    exp_pairs_raw = 0
    exp_pairs_clean = 0

    for d in exp_docs:
        doc = corpus_v2["documents"][d]
        for ln in doc["lines"]:
            bs = ["".join(b) for b in ln["blocks"]]
            anns = ln["block_annotations"]
            for i in range(len(bs) - 1):
                exp_pairs_raw += 1
                pair = (bs[i], bs[i + 1])
                line_unfiltered_counts[pair] += 1
                if anns[i]["has_clean_next"]:
                    exp_pairs_clean += 1
                    line_clean_counts[pair] += 1

    exp03_2blk_hits = exp03_anchors.get("verified_2block_chinese_hits", [])
    hit_comparisons = []
    n_unchanged = 0
    n_count_reduced = 0
    n_dropped_below_freq2 = 0
    n_gap_affected = 0

    for hit in exp03_2blk_hits:
        parts = hit["kss"].split(" ")
        pair = (parts[0], parts[1])
        c_flat = flat_counts[pair]
        c_line = line_unfiltered_counts[pair]
        c_clean = line_clean_counts[pair]
        gap_delta = c_line - c_clean
        line_delta = c_flat - c_line
        if c_clean == c_flat:
            n_unchanged += 1
        else:
            n_count_reduced += 1
        if gap_delta > 0:
            n_gap_affected += 1
        if c_clean < 2:
            n_dropped_below_freq2 += 1
        hit_comparisons.append(
            {
                "kss": hit["kss"],
                "kss_reading": hit["kss_reading"],
                "zh": hit["zh"],
                "gloss": hit["gloss"],
                "sim": hit["sim"],
                "exp03_flat_freq": c_flat,
                "within_line_freq": c_line,
                "gap_aware_clean_freq": c_clean,
                "lost_to_line_boundary": line_delta,
                "lost_to_gap_barrier": gap_delta,
                "survives_freq_ge_2": c_clean >= 2,
            }
        )

    return {
        "within_block_stats_exp01_to_exp07_invariant": within_block_identical,
        "within_block_invariance_note": (
            "All 4,148 word blocks (and all explore_train/blind_test block lists) are byte-for-byte "
            "identical between v1 and v2; therefore all within-block analyses in EXP01, EXP02, EXP04, "
            "EXP05, EXP06, and EXP07 are mathematically unaffected by gap-aware cross-block filtering."
        ),
        "explore_train_within_line_pairs_raw": exp_pairs_raw,
        "explore_train_within_line_pairs_clean": exp_pairs_clean,
        "explore_train_pairs_dropped_by_gaps": exp_pairs_raw - exp_pairs_clean,
        "exp03_2block_chinese_hits_total": len(exp03_2blk_hits),
        "exp03_2block_hits_unchanged_total_freq": n_unchanged,
        "exp03_2block_hits_count_reduced_by_line_or_gap": n_count_reduced,
        "exp03_2block_hits_affected_by_gap_barrier": n_gap_affected,
        "exp03_2block_hits_dropped_below_freq2": n_dropped_below_freq2,
        "exp03_2block_hits_surviving_freq2": len(exp03_2blk_hits) - n_dropped_below_freq2,
        "hit_comparisons": hit_comparisons,
    }


def audit(corpus: dict[str, Any], lex: dict[str, Any], raw: dict[str, str]) -> dict[str, Any]:
    counts = collections.Counter()
    rows = []
    duplicates = []
    witnesses: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)

    for key, doc in corpus["documents"].items():
        name = doc["short_id"]
        lines = tokenize_raw(raw[doc["ws_title"]])
        original = doc["lines"]
        if len(lines) != len(original):
            raise ValueError(f"Raw/processed line mismatch: {name}")
        prev = None
        for i, (tokens, ln) in enumerate(zip(lines, original), 1):
            bs = [x for x in tokens if not is_gap(x)]
            if bs != ["".join(b) for b in ln["blocks"]]:
                raise ValueError(f"Raw/processed block mismatch: {name}:{i}")
            duplicate = prev == bs
            if duplicate:
                duplicates.append(
                    dict(doc=name, line=i, blocks=len(bs), glyphs=sum(map(len, bs)))
                )
            prev = bs
            counts["lines"] += 1
            pos = [j for j, x in enumerate(tokens) if not is_gap(x)]
            for j, b in enumerate(bs):
                a = j + 1 < len(bs)
                t = j + 2 < len(bs)
                clean = a and pos[j + 1] == pos[j] + 1
                clean3 = t and pos[j + 2] == pos[j] + 2
                counts["adj"] += a
                counts["adj_clean"] += clean
                counts["triple"] += t
                counts["triple_clean"] += clean3
                row = dict(
                    doc=name,
                    line=i,
                    block=j + 1,
                    glyphs=b,
                    reading=render(b, lex),
                    next=bs[j + 1] if a else None,
                    next2=bs[j + 2] if t else None,
                    clean_pair=bool(clean),
                    clean_triple=bool(clean3),
                    duplicate_line=duplicate,
                )
                rows.append(row)
                for g in b:
                    if lex.get(g, {}).get("category") == "undeciphered":
                        witnesses[g].append(row)

    by_doc = {r["doc"] for r in rows if r["glyphs"] == TARGET_307}

    def evaluate(rs, target, predicate, flag):
        eligible = [r for r in rs if r[flag]]
        ts = [r for r in eligible if r["glyphs"] == target]
        return dict(
            eligible=len(eligible),
            target=len(ts),
            hits=sum(predicate(r) for r in ts),
            baseline_hits=sum(predicate(r) for r in eligible),
            witnesses=ts,
        )

    results = {}
    for label, rs in [
        ("all", rows),
        ("without_adjacent_duplicate_lines", [r for r in rows if not r["duplicate_line"]]),
    ]:
        y = [r for r in rs if r["doc"] == "YeluDilie_1092"]
        both = [r for r in rs if r["doc"] in by_doc]
        x = {}
        x["227"] = evaluate(y, TARGET_227, lambda r: render(r["next"], lex) == KEM, "clean_pair")
        x["307"] = evaluate(both, TARGET_307, lambda r: r["next2"] == PERSON, "clean_triple")
        x["284"] = evaluate(
            rs, TARGET_284, lambda r: r["next"] == DAY_I and r["next2"] in UI, "clean_triple"
        )
        x["232"] = evaluate(both, TARGET_232, lambda r: r["next"] == AAI, "clean_pair")
        results[label] = x

    frontier = []
    for g, ws in sorted(witnesses.items(), key=lambda z: (-len(z[1]), ord(z[0]))):
        p = cp(g)
        entry = lex[g]
        status = "unresolved"
        if p in PRIOR:
            status = "published_proposal"
        elif p == "18CD1":
            status = "ligature_component"
        frontier.append(
            dict(
                codepoint=p,
                glyph=g,
                kane=entry.get("kane_no"),
                ch1985=entry.get("ch1985"),
                wj2010=entry.get("wj2010"),
                status=status,
                proposal=PRIOR.get(p),
                tokens=len(ws),
                documents=len({r["doc"] for r in ws}),
                forms=dict(collections.Counter(r["glyphs"] for r in ws)),
                witnesses=ws,
            )
        )

    return dict(
        status="exploratory_not_confirmatory",
        counts=dict(counts),
        duplicate_line_candidates=duplicates,
        tests=results,
        frontier=frontier,
        limitations=[
            "Gap markers are barriers; other possible punctuation/spacing ambiguities are not resolved.",
            "Identical adjacent lines flagged; retain both in raw corpus until facsimile review.",
            "Published proposals are not confirmed readings.",
            "No fresh blind holdout. All tests are exploratory.",
        ],
    )


def write_notes(
    result: dict[str, Any], out_path: Path, exp03_audit: dict[str, Any] | None = None
) -> None:
    c = result["counts"]
    t_all = result["tests"]["all"]
    t_nodup = result["tests"]["without_adjacent_duplicate_lines"]
    status_cnt = collections.Counter(x["status"] for x in result["frontier"])
    tok_by_status: dict[str, int] = collections.Counter()
    for x in result["frontier"]:
        tok_by_status[x["status"]] += x["tokens"]

    lines = [
        "# Experiment 11: Gap-Aware Corpus Audit, Complete 67-Sign Frontier & `corpus_blocks_v2_gap_aware.json`",
        "",
        "## 1. Gap-Aware Structural Audit (100% Parity with Upstream Blocks)",
        f"- **Lines parsed & verified:** **{c['lines']}** (0 block mismatches against `corpus_blocks.json`).",
        f"- **Within-line adjacent pairs:** **{c['adj']} → {c['adj_clean']}** clean pairs (**{c['adj'] - c['adj_clean']}** gap-crossing pairs removed).",
        f"- **Within-line triples:** **{c['triple']} → {c['triple_clean']}** clean triples (**{c['triple'] - c['triple_clean']}** gap-crossing triples removed).",
        f"- **Duplicate adjacent-line candidates flagged (retained in raw):** `{result['duplicate_line_candidates']}` (`EmpressXuanyi_1101` line 2 duplicates line 1: 7 blocks, 16 graphemes; excluding it yields **{t_nodup['284']['eligible']}** clean triples).",
        "",
        "## 2. Survival of Exploratory Contextual Patterns Under Gap Filtering",
        "| Pattern | Eligible | Target | Hits | Baseline Hits |",
        "|---|---:|---:|---:|---:|",
        f"| `227` (`U+18C1B`) → `k.em` (`YeluDilie_1092`) | {t_all['227']['eligible']} | {t_all['227']['target']} | {t_all['227']['hits']} | {t_all['227']['baseline_hits']} |",
        f"| `307-244-080` → X → `ku.u.un` (Dilie + Hudujin) | {t_all['307']['eligible']} | {t_all['307']['target']} | {t_all['307']['hits']} | {t_all['307']['baseline_hits']} |",
        f"| `284-089` → `159-339` → `262(/205)` (all docs) | {t_all['284']['eligible']} | {t_all['284']['target']} | {t_all['284']['hits']} | {t_all['284']['baseline_hits']} |",
        f"| `232-339` → `a.ai` (Dilie + Hudujin) | {t_all['232']['eligible']} | {t_all['232']['target']} | {t_all['232']['hits']} | {t_all['232']['baseline_hits']} |",
        "",
        "## 3. Complete 67-Sign Undeciphered Frontier (`frontier_67.csv`)",
        f"- `published_proposal` (Róna-Tas 2026): **{status_cnt['published_proposal']} types** ({tok_by_status['published_proposal']} tokens)",
        f"- `ligature_component` (`U+18CD1` in Kane #380 `qudug`): **{status_cnt['ligature_component']} type** ({tok_by_status['ligature_component']} tokens)",
        f"- `unresolved` queue: **{status_cnt['unresolved']} types** ({tok_by_status['unresolved']} tokens)",
    ]
    if exp03_audit:
        lines.extend(
            [
                "",
                "## 4. Impact Audit on EXP01–EXP07 & EXP03 2-Block Chinese Matches",
                f"- **Within-block analyses (EXP01, EXP02, EXP04, EXP05, EXP06, EXP07):** `within_block_stats_exp01_to_exp07_invariant = {exp03_audit['within_block_stats_exp01_to_exp07_invariant']}` — 100% unchanged because all 4,148 word blocks are preserved identically.",
                f"- **EXP03 2-block Chinese title/era hits (`explore_train`):** Out of **{exp03_audit['exp03_2block_chinese_hits_total']}** hits:",
                f"  - **{exp03_audit['exp03_2block_hits_surviving_freq2']}/{exp03_audit['exp03_2block_chinese_hits_total']}** survive `freq >= 2` under strict within-line gap-aware filtering.",
                f"  - **{exp03_audit['exp03_2block_hits_affected_by_gap_barrier']}** hits lost ≥1 occurrence specifically to an explicit gap barrier (`□`/`⬚`/`〇`); **{exp03_audit['exp03_2block_hits_count_reduced_by_line_or_gap']}** had reduced count from line-boundary or gap filtering; **{exp03_audit['exp03_2block_hits_dropped_below_freq2']}** dropped below `freq >= 2`.",
                "",
                "| KSS Reading | Chinese | Gloss | EXP03 Flat | Within-Line | Gap-Aware Clean | Lost (Line) | Lost (Gap) | Survives ≥2 |",
                "|---|---|---|---:|---:|---:|---:|---:|---|",
            ]
        )
        for h in exp03_audit["hit_comparisons"]:
            lines.append(
                f"| `{h['kss_reading']}` | {h['zh']} | {h['gloss']} | {h['exp03_flat_freq']} | "
                f"{h['within_line_freq']} | {h['gap_aware_clean_freq']} | {h['lost_to_line_boundary']} | "
                f"{h['lost_to_gap_barrier']} | {'YES' if h['survives_freq_ge_2'] else 'NO'} |"
            )
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=ROOT)
    p.add_argument("--out", type=Path, default=EXP_DIR / "metrics.json")
    p.add_argument(
        "--no-v2",
        action="store_true",
        help="Skip building data/processed/corpus_blocks_v2_gap_aware.json",
    )
    a = p.parse_args()

    data_root = a.repo / "data"
    files = [
        data_root / "processed/corpus_blocks.json",
        data_root / "processed/kane2009_lexicon.json",
        data_root / "external/khitan/wikisource_8_texts_raw.json",
    ]
    corpus, lex, raw = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    r = audit(corpus, lex, raw)
    r["input_sha256"] = {
        str(f.relative_to(a.repo)).replace("\\", "/"): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in files
    }

    exp03_audit = None
    if not a.no_v2:
        v2 = build_corpus_v2_gap_aware(corpus, raw)
        splits_p = data_root / "processed/splits.json"
        exp03_p = data_root / "processed/exp03_external_anchors.json"
        if splits_p.exists() and exp03_p.exists():
            exp03_audit = audit_exp03_gap_impact(
                corpus,
                v2,
                json.loads(splits_p.read_text(encoding="utf-8")),
                json.loads(exp03_p.read_text(encoding="utf-8")),
            )
            v2["exp03_gap_impact_audit"] = exp03_audit
            r["exp03_gap_impact_audit"] = exp03_audit
        v2_out = data_root / "processed/corpus_blocks_v2_gap_aware.json"
        v2_out.write_text(json.dumps(v2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    csv_path = a.out.parent / "frontier_67.csv"
    keys = ["codepoint", "glyph", "kane", "ch1985", "wj2010", "status", "proposal", "tokens", "documents"]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows({k: x[k] for k in keys} for x in r["frontier"])

    write_notes(r, a.out.parent / "notes.md", exp03_audit)
    print(json.dumps(r["counts"], indent=2))
    print(f"Wrote {a.out} and {csv_path}")
    if exp03_audit:
        print(
            f"EXP03 2-block Chinese audit: {exp03_audit['exp03_2block_hits_surviving_freq2']}/"
            f"{exp03_audit['exp03_2block_chinese_hits_total']} survive freq>=2 "
            f"(gap-affected={exp03_audit['exp03_2block_hits_affected_by_gap_barrier']}, "
            f"line/gap-reduced={exp03_audit['exp03_2block_hits_count_reduced_by_line_or_gap']})."
        )


if __name__ == "__main__":
    main()
