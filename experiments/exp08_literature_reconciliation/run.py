#!/usr/bin/env python3
"""EXP08: Read-only Literature Reconciliation Crosswalk (Róna-Tas 2026) &
Multi-Layer Lexicon Builder (data/processed/lexicon_multilayer.json).

Run from repo root:
    python experiments/exp08_literature_reconciliation/run.py
or with explicit paths:
    python experiments/exp08_literature_reconciliation/run.py --repo . --out experiments/exp08_literature_reconciliation/metrics.json

No change to the original Kane (2009) lexicon (`data/processed/kane2009_lexicon.json`).
Róna-Tas (2026) entries are source-attested proposals, not ground-truth labels.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.khitan_corpus import decompose_phonology, normalize_kane_reading

SOURCE = (
    "https://altaica.c4.starlingdb.org/LIBRARY/khitan/"
    "Rona-Tas%20Materials%20for%20deciphering%20khitan%202026%20vol%202.pdf"
)

# Róna-Tas (2026), vol. II, section 19.1, pp. 803-810.
# Unicode-to-Hohhot IDs cross-checked against the project lexicon and BabelStone.
# Subscripts represented as digits; not part of the phonetic string.
ROWS: list[tuple[str, int, str, int]] = [
    ("18B0F", 10, "hoii", 803),
    ("18B2F", 38, "ri3", 804),
    ("18B38", 42, "kus", 804),
    ("18B39", 43, "mod", 804),
    ("18B50", 63, "ETERNAL", 804),
    ("18B73", 91, "do2", 805),
    ("18BE0", 173, "jel", 806),
    ("18BFF", 193, "nas", 806),
    ("18C05", 198, "hiu", 806),
    ("18C0C", 204, "de2", 807),
    ("18C16", 223, "mu2", 807),
    ("18CC1", 212, "od2", 807),
    ("18CC6", 216, "hus", 807),
    ("18B9F", 287, "xar", 808),
    ("18BB7", 310, "li4", 808),
    ("18BC2", 316, "zhul", 809),
    ("18BC4", 318, "na2", 809),
    ("18C5D", 336, "ul2", 809),
    ("18C70", 350, "d2", 809),
    ("18C7D", 363, "che", 810),
    ("18C8E", 120, "shi", 805),
    ("18C8F", 121, "un3", 805),
    ("18C96", 128, "ri2", 805),
    ("18CA7", 141, "dalu", 805),
    ("18CB9", 158, "l4", 806),
    ("18C68", 342, "WINE", 809),
]

NOTES: dict[int, str] = {
    336: "Preverbal negation. Older gi reading; keep both hypotheses.",
    342: (
        "Semantic gloss only, not a phonetic value. Competing uid~ud proposal: "
        "https://journal.num.edu.mn/ms/article/view/10331"
    ),
    63: "Semantic gloss only. Do not assign phonetic value.",
    121: "Source marks n.i.; preserve this qualification.",
    128: "Source differs from alternative zhi2 transcription in BabelStone.",
    310: "BabelStone labels COMPOSE2; do not conflate transcription systems.",
    141: "Seven; source gives dalu and CWJ dol. Keep competing readings.",
    316: "Do not conflate with 316.1 or 316.2 (COMPOSE variants).",
}

COMPETING_READINGS: dict[int, list[str]] = {
    336: ["gi (older proposal)"],
    342: ["uid~ud (Tamirilaga 2025, unconfirmed)"],
    128: ["zhi2 (BabelStone alternative)"],
    310: ["COMPOSE2 (BabelStone label)"],
    141: ["dol (CWJ / Wu & Janhunen)", "SEVEN (BabelStone calendar)"],
}

# External ground truth from Masami Otake (2017), Acta Orient. Hung. 70(2): 189-208, Table 7 & Table 4
# Mirrors experiments/exp07_vowel_overlapping_bilingual/run.py OTAKE_2017_VOWEL_CLASSES (38 signs).
OTAKE_2017_VOWEL_CLASSES: dict[str, tuple[str, str]] = {
    "189": ("aa", "back_plain"),
    "160": ("baa", "back_plain"),
    "229": ("taa", "back_plain"),
    "214": ("daa", "back_plain"),
    "139": ("naa", "back_plain"),
    "375": ("caa", "back_plain"),
    "150": ("jaa", "back_plain"),
    "053": ("xaa", "back_plain"),
    "003": ("xwaa", "back_plain"),
    "335": ("ää", "front_palatal"),
    "130": ("xää", "front_palatal"),
    "348": ("ee", "front_palatal"),
    "283": ("kee", "front_palatal"),
    "327": ("ëë", "front_palatal"),
    "186": ("oo", "back_rounded"),
    "017": ("doo", "back_rounded"),
    "057": ("xoo", "back_rounded"),
    "213": ("too", "back_rounded"),
    "298": ("soo", "back_rounded"),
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
    "082": ("öö", "front_rounded"),
    "226": ("ɵ̈ɵ̈", "front_rounded"),
    "125": ("ɵ", "front_rounded"),
    "289": ("üü", "front_rounded"),
    "137": ("ür", "front_rounded"),
    "282": ("ügw", "front_rounded"),
    "138": ("ewgw", "front_rounded"),
}


def strip_subscript_digits(value: str) -> str:
    """Strip trailing/embedded homograph-index digits (e.g. 'od2' -> 'od', 'l4' -> 'l')."""
    return re.sub(r"[0-9]+", "", value).strip()


def audit(corpus: dict[str, Any], lexicon: dict[str, Any]) -> dict[str, Any]:
    occurrences = collections.Counter()
    witnesses: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    per_doc: dict[str, dict[str, int]] = {}

    def render(block: list[str]) -> str:
        return ".".join(
            lexicon.get(g, {}).get("norm_reading")
            or lexicon.get(g, {}).get("gloss")
            or "?" + f"{ord(g):X}"
            for g in block
        )

    for key, doc in corpus["documents"].items():
        name = doc.get("short_id", key)
        stats = collections.Counter()
        for line in doc["lines"]:
            blocks = line["blocks"]
            for i, block in enumerate(blocks):
                occurrences.update(block)
                for g in set(block):
                    if lexicon.get(g, {}).get("category") == "undeciphered":
                        witnesses[g].append(
                            {
                                "document": name,
                                "line": line["line_no"],
                                "block_index": i + 1,
                                "block": "".join(block),
                                "context": [render(b) for b in blocks[max(i - 2, 0) : i + 3]],
                            }
                        )
                if i + 1 < len(blocks):
                    stats["pairs"] += 1
                    target = "".join(block) == "𘰛"
                    kem = render(blocks[i + 1]) == "k.em"
                    stats["target"] += target
                    stats["kem"] += kem
                    stats["joint"] += target and kem
        per_doc[name] = dict(stats)

    unknown = {
        g: n for g, n in occurrences.items() if lexicon.get(g, {}).get("category") == "undeciphered"
    }
    records = []
    for cp, number, value, page in ROWS:
        g = chr(int(cp, 16))
        entry = lexicon.get(g, {})
        ids = {str(i).lstrip("0") for i in entry.get("ch1985") or []}
        eligible = g in unknown and str(number) in ids
        kind = "semantic_gloss" if value.isupper() else "published_transcription"
        norm_val = None if kind == "semantic_gloss" else normalize_kane_reading(strip_subscript_digits(value))
        phono = decompose_phonology(norm_val or "")
        records.append(
            {
                "unicode": "U+" + cp,
                "glyph": g,
                "hohhot_id": number,
                "kane_no": entry.get("kane_no"),
                "reading_or_gloss": value,
                "norm_phonetic": norm_val,
                "phonology": phono if kind == "published_transcription" else None,
                "kind": kind,
                "occurrences": occurrences[g],
                "eligible_for_review": eligible,
                "status": "published_proposal_not_validated",
                "source": SOURCE,
                "page": page,
                "notes": NOTES.get(number, ""),
                "competing_readings": COMPETING_READINGS.get(number, []),
            }
        )

    matched = [r for r in records if r["eligible_for_review"]]
    accounted = sum(r["occurrences"] for r in matched)
    return {
        "method": "Read-only literature crosswalk; source-attested proposals, not validated readings",
        "source": SOURCE,
        "total_tokens": sum(occurrences.values()),
        "observed_types": len(occurrences),
        "unknown_types": len(unknown),
        "unknown_tokens": sum(unknown.values()),
        "source_attested_types": len(matched),
        "source_attested_tokens": accounted,
        "unmatched_types": len(unknown) - len(matched),
        "unmatched_tokens": sum(unknown.values()) - accounted,
        "records": records,
        "227_collocation_by_document": per_doc,
        "227_witnesses": witnesses["𘰛"],
        "307_witnesses": witnesses["𘮴"],
        "limitations": [
            "Source table is not consensus; retain disagreements and uncertainties.",
            "No claim of a new exact reading. Do not relabel an already exposed holdout as blind.",
            "Do not merge or split blocks without inspecting the original witness.",
            "The 227-k.em association is exploratory and concentrated in a single document.",
        ],
    }


def _build_ch_lookup(lexicon: dict[str, dict[str, Any]]) -> dict[str, str]:
    """Map canonical 3-digit Kane/Chinggeltei number ('186', '082', ...) to Unicode char."""
    by_kane: dict[str, str] = {}
    by_ch: dict[str, str] = {}
    for ch, info in lexicon.items():
        kn = info.get("kane_no")
        if kn:
            kn_clean = re.sub(r"[^0-9]", "", str(kn))
            if kn_clean:
                by_kane[kn_clean.zfill(3)] = ch
        for cnum in info.get("ch1985") or []:
            cc = re.sub(r"[^0-9]", "", str(cnum))
            if cc and cc != "1985":
                by_ch[cc.zfill(3)] = ch
    merged = dict(by_ch)
    merged.update(by_kane)
    return merged


def build_lexicon_multilayer(
    lexicon: dict[str, dict[str, Any]],
    exp07_metrics: dict[str, Any],
    calendar_anchors: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build non-destructive multi-layer lexicon keyed by Unicode KSS character (U+18B00..U+18CFF).

    Preserves distinct layers:
      - kane2009
      - otake2017 (38 signs mapped via Kane/Ch1985 numbers)
      - exp07_ou_split (all 43 scored o/u signs from exp07 with H_fb, 95% CI, blind counts, 4-way harmony)
      - ronatas2026 (all 26 EXP08 proposals with normalized phonology via decompose_phonology)
      - babelstone_calendar (single-glyph calendar anchors such as SEVEN = U+18CA7, zodiac anchors)
      - ligature_notes (e.g. U+18C5B + U+18CD1 = Kane #380 qudug)
      - consensus_reading_for_display (conservative hierarchy with explicit source_tier)
    """
    ch_lookup = _build_ch_lookup(lexicon)

    # Map Otake (2017) 38 signs -> Unicode char
    otake_by_char: dict[str, dict[str, Any]] = {}
    for cnum, (val, grp) in OTAKE_2017_VOWEL_CLASSES.items():
        ch = ch_lookup.get(cnum)
        if ch:
            otake_by_char[ch] = {
                "ch_no": cnum,
                "reading": val,
                "vowel_group": grp,
                "source": "Otake (2017), Acta Orient. Hung. 70(2): 189-208, Tables 4 & 7",
            }

    # Map exp07 blind-validated o/u split profiles
    ou_by_char: dict[str, dict[str, Any]] = {}
    for prof in exp07_metrics.get("g2_ou_front_back_split", {}).get("all_ou_profiles", []):
        ch = prof["char"]
        sub = prof.get("inferred_ou_subclass")
        if sub in ("CANDIDATE_FRONT_ROUNDED_oe_ue", "LEAN_FRONT_ROUNDED"):
            h4 = "front_öü"
        elif sub in ("CONFIRMED_BACK_ROUNDED_o_u", "LEAN_BACK_ROUNDED"):
            h4 = "back_ou"
        else:
            h4 = "ambiguous_ou"
        ou_by_char[ch] = {
            "H_fb_train": prof.get("H_fb_train"),
            "H_fb_ci95": prof.get("H_fb_ci95"),
            "p_binom_vs_base": prof.get("p_binom_vs_base"),
            "train_freq": prof.get("train_freq"),
            "train_n_front_e": prof.get("train_n_front_e"),
            "train_n_back_a": prof.get("train_n_back_a"),
            "train_n_fb": prof.get("train_n_fb"),
            "blind_freq": prof.get("blind_freq"),
            "blind_n_front_e": prof.get("blind_n_front_e"),
            "blind_n_back_a": prof.get("blind_n_back_a"),
            "blind_n_fb": prof.get("blind_n_fb"),
            "H_fb_blind": prof.get("H_fb_blind"),
            "inferred_ou_subclass": sub,
            "harmony_4way": h4,
        }

    # Map Róna-Tas (2026) 26 proposals
    rt_by_char: dict[str, dict[str, Any]] = {}
    for cp, number, value, page in ROWS:
        ch = chr(int(cp, 16))
        kind = "semantic_gloss" if value.isupper() else "published_transcription"
        base_phon = None if kind == "semantic_gloss" else strip_subscript_digits(value)
        norm_phon = normalize_kane_reading(base_phon) if base_phon else None
        phono = decompose_phonology(norm_phon) if norm_phon else decompose_phonology("")
        rt_by_char[ch] = {
            "hohhot_id": number,
            "reading_or_gloss": value,
            "base_phonetic": base_phon,
            "norm_reading": norm_phon,
            "kind": kind,
            "page": page,
            "source": SOURCE,
            "status": "published_proposal_not_validated",
            "notes": NOTES.get(number, ""),
            "competing_readings": COMPETING_READINGS.get(number, []),
            "phonology": phono if kind == "published_transcription" else None,
        }

    # Map BabelStone calendar single-glyph and multi-glyph anchors
    cal_by_char: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    if calendar_anchors:
        for m in calendar_anchors.get("months_raw", []):
            kss = m.get("kss", "")
            if len(kss) == 1:
                cal_by_char[kss].append({"type": "month_numeral", "kss": kss, "gloss": m["gloss"]})
        for a in calendar_anchors.get("animals", []):
            kss = a.get("kss", "")
            for ch in kss:
                if lexicon.get(ch, {}).get("category") == "undeciphered":
                    cal_by_char[ch].append(
                        {"type": "zodiac_animal_component", "kss": kss, "gloss": a["gloss"]}
                    )

    # Ligature notes (explicitly documenting Kane #380 qudug without modifying raw codepoints)
    lig_notes_by_char: dict[str, list[dict[str, Any]]] = {
        "\U00018C5B": [
            {
                "kane_no": "380",
                "sequence_codepoints": ["18C5B", "18CD1"],
                "sequence_glyphs": "\U00018C5B\U00018CD1",
                "role": "first_component_of_zwj_ligature",
                "ligature_reading": "qudug",
                "ligature_gloss": "blessing, fortune (cf. Middle Mongolian qutug)",
                "notes": "Standalone U+18C5B is Kane #335 'ia'; when followed by U+18CD1 (ZWJ stripped in Wikisource) forms Kane #380 'qudug'.",
            }
        ],
        "\U00018CD1": [
            {
                "kane_no": "380",
                "sequence_codepoints": ["18C5B", "18CD1"],
                "sequence_glyphs": "\U00018C5B\U00018CD1",
                "role": "second_component_of_zwj_ligature",
                "ligature_reading": "qudug",
                "ligature_gloss": "blessing, fortune (cf. Middle Mongolian qutug)",
                "notes": "10/10 occurrences in the 8-inscription corpus appear immediately after U+18C5B as Kane #380 'qudug'. Do not assign standalone phonetic value.",
            }
        ],
    }

    entries: dict[str, dict[str, Any]] = {}
    tier_counts = collections.Counter()

    for ch in sorted(lexicon.keys(), key=ord):
        k = lexicon[ch]
        kane_layer = {
            "codepoint": k.get("codepoint", f"{ord(ch):05X}"),
            "kane_no": k.get("kane_no"),
            "ch1985": k.get("ch1985"),
            "wj2010": k.get("wj2010"),
            "takeuchi2012": k.get("takeuchi2012"),
            "liukang2014": k.get("liukang2014"),
            "category": k.get("category"),
            "raw_reading": k.get("raw_reading"),
            "norm_reading": k.get("norm_reading"),
            "gloss": k.get("gloss"),
            "syllable_type": k.get("syllable_type"),
            "onset": k.get("onset"),
            "nucleus": k.get("nucleus"),
            "coda": k.get("coda"),
            "primary_vowel": k.get("primary_vowel"),
            "harmony_3way": k.get("harmony_3way"),
            "harmony_2way": k.get("harmony_2way"),
            "is_dotted_masc": k.get("is_dotted_masc", False),
            "is_uncertain": k.get("is_uncertain", False),
            "notes": k.get("notes"),
        }

        otake_layer = otake_by_char.get(ch)
        ou_layer = ou_by_char.get(ch)
        rt_layer = rt_by_char.get(ch)
        cal_layer = cal_by_char.get(ch) or None

        # Merge any Kane member_of_ligatures with explicit ligature notes
        lig_notes = list(lig_notes_by_char.get(ch, []))
        if k.get("member_of_ligatures") and not lig_notes:
            lig_notes.extend(k["member_of_ligatures"])

        # Conservative consensus_reading_for_display hierarchy:
        #   1. Kane 2009 (phonogram / dual_logo_phono / logogram / composite_ligature)
        #   2. BabelStone calendar exact single-glyph anchor (e.g., U+18CA7 = SEVEN)
        #   3. Róna-Tas 2026 published proposal (clearly flagged as unvalidated proposal)
        #   4. Ligature component note (U+18CD1)
        #   5. Undeciphered
        if k.get("category") != "undeciphered":
            disp_val = k.get("norm_reading") or k.get("gloss") or f"LIG({k.get('kane_no')})"
            consensus = {
                "display": disp_val,
                "source_tier": "tier1_kane2009",
                "kane_category": k.get("category"),
                "validated": True,
            }
        elif cal_layer and any(x["type"] == "month_numeral" for x in cal_layer):
            m_gl = next(x["gloss"] for x in cal_layer if x["type"] == "month_numeral")
            consensus = {
                "display": f"{m_gl} (BabelStone calendar)",
                "source_tier": "tier2_babelstone_calendar",
                "calendar_gloss": m_gl,
                "ronatas2026_proposal": rt_layer["reading_or_gloss"] if rt_layer else None,
                "validated": True,
            }
        elif rt_layer is not None:
            consensus = {
                "display": f"?{rt_layer['reading_or_gloss']} [RT2026]",
                "source_tier": "tier3_ronatas2026_proposal",
                "proposal_kind": rt_layer["kind"],
                "validated": False,
            }
        elif ch == "\U00018CD1":
            consensus = {
                "display": "[ligature_part:qudug#380]",
                "source_tier": "tier2_ligature_component",
                "validated": True,
            }
        else:
            consensus = {
                "display": f"?U+{ord(ch):05X}",
                "source_tier": "tier4_undeciphered",
                "validated": False,
            }
        tier_counts[consensus["source_tier"]] += 1

        # Refined 4-way harmony summary (non-destructive helper field)
        if ou_layer is not None:
            refined_h4 = ou_layer["harmony_4way"]
        else:
            refined_h4 = k.get("harmony_3way")

        entries[ch] = {
            "char": ch,
            "codepoint": f"U+{ord(ch):05X}",
            "kane2009": kane_layer,
            "otake2017": otake_layer,
            "exp07_ou_split": ou_layer,
            "ronatas2026": rt_layer,
            "babelstone_calendar": cal_layer,
            "ligature_notes": lig_notes or None,
            "refined_harmony_4way": refined_h4,
            "consensus_reading_for_display": consensus,
        }

    return {
        "schema_version": "lexicon_multilayer_v1",
        "description": (
            "Non-destructive multi-layer Khitan Small Script lexicon preserving Kane (2009), "
            "Otake (2017), EXP07 blind-validated /ö,ü/ vs /o,u/ split, Róna-Tas (2026) proposals, "
            "BabelStone calendar anchors, and ZWJ ligature notes without altering kane2009_lexicon.json."
        ),
        "summary": {
            "n_total_signs": len(entries),
            "n_otake2017_mapped": len(otake_by_char),
            "n_exp07_ou_split": len(ou_by_char),
            "n_ronatas2026_proposals": len(rt_by_char),
            "n_with_ligature_notes": sum(1 for e in entries.values() if e["ligature_notes"]),
            "consensus_tier_counts": dict(tier_counts),
        },
        "entries": entries,
    }


def write_notes(result: dict[str, Any], out_path: Path, ml_summary: dict[str, Any] | None = None) -> None:
    lines = [
        "# Experiment 08: Literature Reconciliation Crosswalk (Róna-Tas 2026) & Multi-Layer Lexicon",
        "",
        "## Summary",
        f"- **Corpus totals:** {result['total_tokens']:,} grapheme tokens across {result['observed_types']} observed types.",
        f"- **Kane (2009) undeciphered frontier:** {result['unknown_types']} types ({result['unknown_tokens']} tokens).",
        f"- **Róna-Tas (2026, vol. II, pp. 803–810) matched proposals:** **{result['source_attested_types']} types** ({result['source_attested_tokens']} tokens) — including 24 phonetic transcriptions and 2 semantic glosses (`U+18B50 ETERNAL`, `U+18C68 WINE`).",
        f"- **Remaining unmatched after EXP08:** {result['unmatched_types']} types ({result['unmatched_tokens']} tokens; includes 10 tokens of the `U+18CD1` `qudug` ligature component audited in EXP10/EXP11).",
        "",
        "## Non-Destructive Layering Principle",
        "- `data/processed/kane2009_lexicon.json` is **never modified**.",
        "- All published proposals are stored in a dedicated `ronatas2026` layer inside `data/processed/lexicon_multilayer.json` alongside `kane2009`, `otake2017`, `exp07_ou_split`, `babelstone_calendar`, and `ligature_notes`.",
    ]
    if ml_summary:
        lines.extend(
            [
                "",
                "## Multi-Layer Lexicon Summary (`data/processed/lexicon_multilayer.json`)",
                f"- Total KSS signs indexed: **{ml_summary['n_total_signs']}**",
                f"- Otake (2017) vowel-class annotations: **{ml_summary['n_otake2017_mapped']}**",
                f"- EXP07 blind-validated `/ö,ü/` vs `/o,u/` split profiles: **{ml_summary['n_exp07_ou_split']}**",
                f"- Róna-Tas (2026) proposals: **{ml_summary['n_ronatas2026_proposals']}**",
                f"- Consensus display tiers: `{ml_summary['consensus_tier_counts']}`",
            ]
        )
    lines.extend(
        [
            "",
            "## Matched Róna-Tas (2026) Proposals",
            "| Unicode | Glyph | Hohhot ID | Kane No. | Proposal | Kind | Tokens | Page | Notes |",
            "|---|---|---:|---|---|---|---:|---:|---|",
        ]
    )
    for r in sorted(result["records"], key=lambda x: (-x["occurrences"], x["unicode"])):
        lines.append(
            f"| {r['unicode']} | {r['glyph']} | {r['hohhot_id']} | {r['kane_no'] or '-'} | "
            f"`{r['reading_or_gloss']}` | {r['kind']} | {r['occurrences']} | {r['page']} | {r['notes']} |"
        )
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=ROOT)
    p.add_argument("--out", type=Path, default=EXP_DIR / "metrics.json")
    p.add_argument("--no-multilayer", action="store_true", help="Skip building data/processed/lexicon_multilayer.json")
    a = p.parse_args()

    proc = a.repo / "data" / "processed"
    corpus = json.loads((proc / "corpus_blocks.json").read_text(encoding="utf-8"))
    lexicon = json.loads((proc / "kane2009_lexicon.json").read_text(encoding="utf-8"))

    result = audit(corpus, lexicon)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ml_summary = None
    exp07_path = a.repo / "experiments" / "exp07_vowel_overlapping_bilingual" / "metrics.json"
    cal_path = proc / "calendar_anchors.json"
    if not a.no_multilayer and exp07_path.exists():
        exp07_metrics = json.loads(exp07_path.read_text(encoding="utf-8"))
        cal_anchors = json.loads(cal_path.read_text(encoding="utf-8")) if cal_path.exists() else None
        ml = build_lexicon_multilayer(lexicon, exp07_metrics, cal_anchors)
        ml_out = proc / "lexicon_multilayer.json"
        ml_out.write_text(json.dumps(ml, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        ml_summary = ml["summary"]

    write_notes(result, a.out.parent / "notes.md", ml_summary)
    print(
        f"EXP08 complete: {result['source_attested_types']}/{result['unknown_types']} types "
        f"({result['source_attested_tokens']}/{result['unknown_tokens']} tokens) matched."
    )
    if ml_summary:
        print(f"Built data/processed/lexicon_multilayer.json: {ml_summary}")


if __name__ == "__main__":
    main()
