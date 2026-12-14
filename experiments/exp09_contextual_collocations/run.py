#!/usr/bin/env python3
"""EXP09: Exploratory Contextual Collocation Audit for KSS 227 (U+18C1B) and 307 (U+18BB4).

No new exact phonetic or semantic readings are asserted; p-values are descriptive and post hoc.
Run from repo root:
    python experiments/exp09_contextual_collocations/run.py
or:
    python experiments/exp09_contextual_collocations/run.py --repo . --out experiments/exp09_contextual_collocations/metrics.json
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent

G227 = "𘰛"
G307 = "𘮴"
FORM307 = "𘮴𘰷𘭢"
II = "𘭢"
PEOPLE = "𘯥𘲆𘳕"


def hyper_tail(N: int, K: int, n: int, k: int) -> float:
    return (
        sum(
            math.comb(K, i) * math.comb(N - K, n - i)
            for i in range(max(k, 0, n - (N - K)), min(K, n) + 1)
        )
        / math.comb(N, n)
    )


def audit(corpus: dict[str, Any], lex: dict[str, Any]) -> dict[str, Any]:
    def render(b: list[str]) -> str:
        return ".".join(
            lex.get(g, {}).get("norm_reading")
            or lex.get(g, {}).get("gloss")
            or "#" + str(lex.get(g, {}).get("kane_no") or g)
            for g in b
        )

    rows = []
    for d in corpus["documents"].values():
        for ln in d["lines"]:
            bs = ln["blocks"]
            for i, b in enumerate(bs):
                rows.append(
                    dict(
                        doc=d["short_id"],
                        line=ln["line_no"],
                        block=i + 1,
                        g="".join(b),
                        r=render(b),
                        next=render(bs[i + 1]) if i + 1 < len(bs) else None,
                        next2="".join(bs[i + 2]) if i + 2 < len(bs) else None,
                        context=[render(x) for x in bs[max(0, i - 2) : i + 3]],
                    )
                )

    d227 = [r for r in rows if r["doc"] == "YeluDilie_1092" and r["next"] is not None]
    t227 = [r for r in d227 if r["g"] == G227]
    N, K, n, k = (
        len(d227),
        sum(r["next"] == "k.em" for r in d227),
        len(t227),
        sum(r["next"] == "k.em" for r in t227),
    )
    m227 = dict(
        N=N,
        K=K,
        n=n,
        k=k,
        enrichment=(k / n) / (K / N) if n and K else None,
        nominal_p=hyper_tail(N, K, n, k) if N else None,
    )

    docs = sorted({r["doc"] for r in rows if r["g"] == FORM307 and r["next2"] is not None})
    base = [r for r in rows if r["doc"] in docs and r["next2"] is not None]
    matched = [r for r in base if r["g"].endswith(II)]
    strata = []
    for doc in docs:
        pool = [r for r in matched if r["doc"] == doc]
        cases = [r for r in pool if r["g"] == FORM307]
        N, K, n, k = (
            len(pool),
            sum(r["next2"] == PEOPLE for r in pool),
            len(cases),
            sum(r["next2"] == PEOPLE for r in cases),
        )
        strata.append(dict(doc=doc, N=N, K=K, n=n, k=k, nominal_p=hyper_tail(N, K, n, k)))

    cases = [r for r in matched if r["g"] == FORM307]
    others = [r for r in matched if r["g"] != FORM307]
    m307 = dict(
        cases=len(cases),
        hits=sum(r["next2"] == PEOPLE for r in cases),
        controls=len(others),
        control_hits=sum(r["next2"] == PEOPLE for r in others),
        baseline=len(base),
        baseline_hits=sum(r["next2"] == PEOPLE for r in base),
        strata=strata,
        nominal_p_all_success=(
            math.prod(s["nominal_p"] for s in strata)
            if strata and all(s["k"] == s["n"] for s in strata)
            else None
        ),
    )

    return dict(
        status="exploratory_not_confirmatory",
        warnings=[
            "Post hoc hypotheses; p-values are descriptive and uncorrected.",
            "No cross-line or lacuna reconstruction; possible transcription errors.",
            "No exact phonetic or semantic reading inferred.",
        ],
        graph227=m227,
        graph307=m307,
        forms227=dict(Counter(r["g"] for r in rows if G227 in r["g"])),
        forms307=dict(Counter(r["g"] for r in rows if G307 in r["g"])),
        witnesses227=[r for r in rows if G227 in r["g"]],
        witnesses307=[r for r in rows if G307 in r["g"]],
    )


def write_notes(result: dict[str, Any], out_path: Path) -> None:
    g227 = result["graph227"]
    g307 = result["graph307"]
    lines = [
        "# Experiment 09: Exploratory Contextual Collocations (`U+18C1B` / #227 & `U+18BB4` / #307)",
        "",
        "> **Status:** Exploratory, post hoc. Nominal hypergeometric p-values are descriptive and uncorrected; no exact phonetic or semantic reading is asserted.",
        "",
        "## 1. `U+18C1B` (Höhhot #227)",
        f"- Total corpus forms: `{result['forms227']}` ({sum(result['forms227'].values())} tokens).",
        f"- In `YeluDilie_1092`, standalone `U+18C1B` immediately precedes `k.em` in **{g227['k']}/{g227['n']}** eligible pairs vs baseline **{g227['K']}/{g227['N']}** (enrichment = {g227['enrichment']:.2f}×, nominal hypergeometric `p = {g227['nominal_p']:.6g}`).",
        "- Concentrated in a single epitaph; see EXP11 for the gap-aware check (`3/8` vs `15/1568`).",
        "",
        "## 2. `U+18BB4` (Höhhot #307 / Kane #306)",
        f"- Total corpus forms: `{result['forms307']}` ({sum(result['forms307'].values())} tokens).",
        f"- The 3-grapheme form `307-244-080` (`𘮴𘰷𘭢`) precedes `178-372-273` (`ku.u.un`, 'people/person') at offset +2 in **{g307['hits']}/{g307['cases']}** eligible triples across `YeluDilie_1092` and `XiaoHudujin_1091`, vs **{g307['control_hits']}/{g307['controls']}** same-suffix controls (`-080`) and **{g307['baseline_hits']}/{g307['baseline']}** overall triples in those documents (stratified exact `p = {g307['nominal_p_all_success']:.6g}`).",
        "- Survives EXP11 gap-aware filtering identically (`3/3` vs `14/2881`).",
        "",
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=ROOT)
    p.add_argument("--out", type=Path, default=EXP_DIR / "metrics.json")
    a = p.parse_args()

    root = a.repo / "data" / "processed"
    corpus = json.loads((root / "corpus_blocks.json").read_text(encoding="utf-8"))
    lex = json.loads((root / "kane2009_lexicon.json").read_text(encoding="utf-8"))
    result = audit(corpus, lex)

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_notes(result, a.out.parent / "notes.md")
    print(json.dumps({k: result[k] for k in ("graph227", "graph307")}, indent=2))


if __name__ == "__main__":
    main()
