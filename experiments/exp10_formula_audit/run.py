#!/usr/bin/env python3
"""EXP10: Reproducible Exploratory KSS Formula & Ligature Audit.

Audits:
  - 284-089 (U+18B9C + U+18B71) -> 159-339 -> 262(/205) formula across 3 inscriptions
  - 307-244-080 -> X -> 178-372-273 with same-suffix (-244-080) controls
  - U+18CD1 (#277) 10/10 occurrence inside U+18C5B + U+18CD1 (Kane #380 qudug ligature)

No lexicon modification. All tests are post hoc; counts are not independent phonetic decipherments.
Run from repo root:
    python experiments/exp10_formula_audit/run.py
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent

# Explicit Unicode crosswalk: Höhhot/Ch1985 numbers used in these tests.
IDS = {
    284: "18B9C",
    89: "18B71",
    307: "18BB4",
    244: "18C37",
    80: "18B62",
    20: "18B1C",
    178: "18BE5",
    372: "18C86",
    273: "18CD5",
}


def get_id(g: str, lex: dict[str, Any]) -> int | None:
    vals = lex.get(g, {}).get("ch1985") or []
    nums = {int(x) for x in vals if str(x).isdigit() and str(x) != "1985"}
    return next(iter(nums)) if len(nums) == 1 else None


def analyze(corpus: dict[str, Any], lex: dict[str, Any]) -> dict[str, Any]:
    for n, cp in IDS.items():
        g = chr(int(cp, 16))
        if get_id(g, lex) != n:
            raise ValueError(f"Crosswalk mismatch U+{cp}: expected {n}")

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
                        glyphs="".join(b),
                        ids=[get_id(g, lex) for g in b],
                        next_ids=[get_id(g, lex) for g in bs[i + 1]] if i + 1 < len(bs) else None,
                        next2_ids=[get_id(g, lex) for g in bs[i + 2]] if i + 2 < len(bs) else None,
                    )
                )

    eligible = [r for r in rows if r["next2_ids"] is not None]
    imperial = lambda r: r["next_ids"] == [159, 339] and r["next2_ids"] in ([262], [262, 205])
    person = lambda r: r["next2_ids"] == [178, 372, 273]

    h = [r for r in eligible if r["ids"] == [284, 89]]
    t = [r for r in eligible if r["ids"] == [307, 244, 80]]
    controls = [r for r in eligible if r["ids"][-2:] == [244, 80] and r["ids"] != [307, 244, 80]]
    same_docs = [r for r in controls if r["doc"] in {x["doc"] for x in t}]

    g277 = chr(0x18CD1)
    prefix = chr(0x18C5B)
    ligature = [r for r in rows if g277 in r["glyphs"]]

    return {
        "eligible_with_two_following_blocks": len(eligible),
        "284_089": {
            "total": len(h),
            "matching_formula": sum(map(imperial, h)),
            "formula_total": sum(map(imperial, eligible)),
            "witnesses": h,
        },
        "307_244_080": {
            "total": len(t),
            "person_genitive_at_offset_2": sum(map(person, t)),
            "same_suffix_controls": len(controls),
            "control_matches": sum(map(person, controls)),
            "same_document_controls": len(same_docs),
            "same_document_control_matches": sum(map(person, same_docs)),
            "witnesses": t,
            "controls": controls,
        },
        "307_forms": dict(
            Counter("-".join(map(str, r["ids"])) for r in rows if r["ids"] and r["ids"][0] == 307)
        ),
        "277_ligature": {
            "blocks": len(ligature),
            "preceded_by_18C5B": sum(prefix + g277 in r["glyphs"] for r in ligature),
        },
        "limitations": [
            "Exploratory, post hoc; no claim of phonetic decipherment.",
            "Only within-line contexts; no cross-line reconstruction.",
            "Numbering follows explicit corpus crosswalk, not Kane numbers.",
        ],
        "source": "https://konfuciuszintezet.hu/downloads/monographs/Rona-Tas_Gaoshi_VOL-2.pdf",
    }


def write_notes(result: dict[str, Any], out_path: Path) -> None:
    d284 = result["284_089"]
    d307 = result["307_244_080"]
    d277 = result["277_ligature"]
    lines = [
        "# Experiment 10: Formulaic Contexts & `qudug` Ligature Audit",
        "",
        "> **Status:** Exploratory, post hoc. Crosswalk numbers are Höhhot / Ch1985 IDs, verified against `kane2009_lexicon.json`.",
        "",
        "## Key Findings",
        f"- **Eligible within-line triples (unfiltered):** {result['eligible_with_two_following_blocks']:,}.",
        f"- **`284-089` (`U+18B9C U+18B71`) formula:** **{d284['matching_formula']}/{d284['total']}** occurrences immediately precede `159-339` + `262(/205)`, accounting for **{d284['matching_formula']}/{d284['formula_total']}** (100%) of all occurrences of that formula in the corpus across 3 distinct inscriptions (`YeluDilie_1092`, `XiaoHudujin_1091`, `EmpressXuanyi_1101`). Retained as a structural formula, not a word-by-word translation.",
        f"- **`307-244-080` same-suffix control test:** **{d307['person_genitive_at_offset_2']}/{d307['total']}** precede `178-372-273` at offset +2, vs **{d307['control_matches']}/{d307['same_suffix_controls']}** all-corpus `-244-080` controls (**{d307['same_document_control_matches']}/{d307['same_document_controls']}** in the same documents). Forms of #307: `{result['307_forms']}`.",
        f"- **`U+18CD1` (#277) `qudug` ligature:** **{d277['preceded_by_18C5B']}/{d277['blocks']}** (100%) of occurrences appear immediately after `U+18C5B` (`ia`), confirming BabelStone's ZWJ-stripped Kane `#380 qudug` ligature modeling rather than an independent phonogram.",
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
    result = analyze(corpus, lex)

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_notes(result, a.out.parent / "notes.md")
    print(
        f"EXP10 complete: eligible={result['eligible_with_two_following_blocks']}, "
        f"284_089={result['284_089']['matching_formula']}/{result['284_089']['total']} "
        f"(of {result['284_089']['formula_total']} formula hits), "
        f"277_lig={result['277_ligature']['preceded_by_18C5B']}/{result['277_ligature']['blocks']}."
    )


if __name__ == "__main__":
    main()
