"""Unit tests for EXP11 gap-aware parser/audit, corpus_blocks_v2_gap_aware.json parity,
and lexicon_multilayer.json integrity."""
from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXP11_PATH = ROOT / "experiments" / "exp11_gap_aware_frontier" / "run.py"

_spec = importlib.util.spec_from_file_location("exp11", EXP11_PATH)
assert _spec and _spec.loader
exp11 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(exp11)


class TestExp11Synthetic(unittest.TestCase):
    """Original 3 synthetic unit tests from EXP11 gap-aware specification."""

    def test_header_gap_filler(self) -> None:
        text = "{{header|notes={{KhitanSmall|𘰛}}}}\n{{KhitanSmall|𘰛 □ 𘲺𖿤𘱤 𘱆|vertical}}"
        self.assertEqual(exp11.tokenize_raw(text), [["𘰛", "□", "𘲺𘱤", "𘱆"]])

    def test_gap_and_dup(self) -> None:
        raw = {"title": "𘮜𘭱 □ 𘲺𘱤 𘱆\n𘮜𘭱 □ 𘲺𘱤 𘱆"}
        blocks = [list("𘮜𘭱"), list("𘲺𘱤"), list("𘱆")]
        corpus = {
            "documents": {
                "x": {
                    "short_id": "test",
                    "ws_title": "title",
                    "lines": [{"blocks": blocks}, {"blocks": blocks}],
                }
            }
        }
        lex = {"𘮜": {"category": "undeciphered"}}
        r = exp11.audit(corpus, lex, raw)
        self.assertEqual(r["counts"]["adj"], 4)
        self.assertEqual(r["counts"]["adj_clean"], 2)
        self.assertEqual(r["counts"]["triple"], 2)
        self.assertEqual(r["counts"]["triple_clean"], 0)
        self.assertEqual(len(r["duplicate_line_candidates"]), 1)
        self.assertEqual(r["frontier"][0]["tokens"], 2)

    def test_mismatch_fails(self) -> None:
        with self.assertRaises(ValueError):
            exp11.audit(
                {"documents": {"x": {"short_id": "x", "ws_title": "t", "lines": []}}},
                {},
                {"t": "𘰛"},
            )


class TestCorpusV2GapAware(unittest.TestCase):
    """Verify exact block/line parity and gap-aware annotations in corpus_blocks_v2_gap_aware.json."""

    @classmethod
    def setUpClass(cls) -> None:
        proc = ROOT / "data" / "processed"
        cls.v1 = json.loads((proc / "corpus_blocks.json").read_text(encoding="utf-8"))
        cls.v2 = json.loads((proc / "corpus_blocks_v2_gap_aware.json").read_text(encoding="utf-8"))

    def test_exact_block_and_line_parity(self) -> None:
        self.assertTrue(self.v2["parity_verified_against_v1"])
        self.assertEqual(set(self.v1["documents"].keys()), set(self.v2["documents"].keys()))
        total_lines = 0
        total_blocks = 0
        total_graphemes = 0
        for doc_id, doc1 in self.v1["documents"].items():
            doc2 = self.v2["documents"][doc_id]
            self.assertEqual(doc2["blocks"], doc1["blocks"], f"Block parity failed: {doc_id}")
            self.assertEqual(len(doc2["lines"]), len(doc1["lines"]), f"Line count mismatch: {doc_id}")
            for ln1, ln2 in zip(doc1["lines"], doc2["lines"]):
                self.assertEqual(ln2["line_no"], ln1["line_no"])
                self.assertEqual(ln2["blocks"], ln1["blocks"])
                # Reconstruct non-gap tokens from tokens_with_gaps and verify exact identity
                reconstructed = [t for t in ln2["tokens_with_gaps"] if not exp11.is_gap(t)]
                self.assertEqual(reconstructed, ["".join(b) for b in ln1["blocks"]])
                self.assertEqual(len(ln2["block_annotations"]), len(ln1["blocks"]))
                total_lines += 1
                total_blocks += len(ln1["blocks"])
                total_graphemes += sum(len(b) for b in ln1["blocks"])
        self.assertEqual(total_lines, 145)
        self.assertEqual(total_blocks, 4148)
        self.assertEqual(total_graphemes, 10399)

    def test_gap_counts_and_duplicate_line_flag(self) -> None:
        s = self.v2["gap_audit_summary"]
        self.assertEqual(s["n_lines"], 145)
        self.assertEqual(s["pairs_raw"], 4003)
        self.assertEqual(s["pairs_clean"], 3905)
        self.assertEqual(s["pairs_dropped_by_gaps"], 98)
        self.assertEqual(s["triples_raw"], 3858)
        self.assertEqual(s["triples_clean"], 3685)
        self.assertEqual(s["triples_dropped_by_gaps"], 173)
        self.assertEqual(s["triples_clean_no_dup"], 3680)

        dups = self.v2["duplicate_line_candidates"]
        self.assertEqual(len(dups), 1)
        self.assertEqual(dups[0]["short_id"], "EmpressXuanyi_1101")
        self.assertEqual(dups[0]["line_no"], 2)
        xuanyi_l2 = self.v2["documents"]["Epitaph_for_Empress_Xuanyi"]["lines"][1]
        self.assertTrue(xuanyi_l2["duplicate_line_candidate"])
        # Line 2 is retained (not deleted)
        self.assertEqual(len(xuanyi_l2["blocks"]), 7)

    def test_qudug_ligature_annotations(self) -> None:
        s = self.v2["gap_audit_summary"]
        self.assertEqual(s["ligature_spans_qudug"], 10)
        found = 0
        for doc in self.v2["documents"].values():
            for ln in doc["lines"]:
                for ann in ln["block_annotations"]:
                    for sp in ann["ligature_spans"]:
                        self.assertEqual(sp["codepoints"], ["18C5B", "18CD1"])
                        self.assertEqual(sp["reading"], "qudug")
                        self.assertEqual(ann["glyphs"][sp["start"] : sp["end"]], ["\U00018C5B", "\U00018CD1"])
                        found += 1
        self.assertEqual(found, 10)

    def test_exp03_gap_impact_audit(self) -> None:
        aud = self.v2["exp03_gap_impact_audit"]
        self.assertTrue(aud["within_block_stats_exp01_to_exp07_invariant"])
        self.assertEqual(aud["exp03_2block_chinese_hits_total"], 5)
        self.assertEqual(aud["exp03_2block_hits_surviving_freq2"], 5)


class TestLexiconMultilayer(unittest.TestCase):
    """Verify non-destructive layering and schema integrity of lexicon_multilayer.json."""

    @classmethod
    def setUpClass(cls) -> None:
        proc = ROOT / "data" / "processed"
        cls.kane = json.loads((proc / "kane2009_lexicon.json").read_text(encoding="utf-8"))
        cls.ml = json.loads((proc / "lexicon_multilayer.json").read_text(encoding="utf-8"))

    def test_key_parity_and_kane_preservation(self) -> None:
        entries = self.ml["entries"]
        self.assertEqual(set(entries.keys()), set(self.kane.keys()))
        self.assertEqual(self.ml["summary"]["n_total_signs"], len(self.kane))
        for ch, k_rec in self.kane.items():
            e = entries[ch]
            self.assertEqual(e["kane2009"]["category"], k_rec["category"])
            self.assertEqual(e["kane2009"]["norm_reading"], k_rec["norm_reading"])
            self.assertEqual(e["kane2009"]["gloss"], k_rec["gloss"])
            self.assertEqual(e["kane2009"]["kane_no"], k_rec["kane_no"])

    def test_layer_counts_and_specific_entries(self) -> None:
        s = self.ml["summary"]
        self.assertEqual(s["n_otake2017_mapped"], 38)
        self.assertEqual(s["n_exp07_ou_split"], 43)
        self.assertEqual(s["n_ronatas2026_proposals"], 26)

        entries = self.ml["entries"]
        # U+18B50 and U+18C68 are semantic glosses in Róna-Tas 2026 (no phonetic phonology assigned)
        self.assertEqual(entries["\U00018B50"]["ronatas2026"]["kind"], "semantic_gloss")
        self.assertIsNone(entries["\U00018B50"]["ronatas2026"]["phonology"])
        self.assertEqual(entries["\U00018C68"]["ronatas2026"]["kind"], "semantic_gloss")
        self.assertIsNone(entries["\U00018C68"]["ronatas2026"]["phonology"])

        # Phonetic Róna-Tas 2026 proposal has decomposed phonology
        e_d2 = entries["\U00018C70"]["ronatas2026"]
        self.assertEqual(e_d2["reading_or_gloss"], "d2")
        self.assertEqual(e_d2["norm_reading"], "d")
        self.assertEqual(e_d2["phonology"]["syllable_type"], "C")

        # Conservative hierarchy: U+18CA7 gets BabelStone calendar SEVEN (tier 2) above RT2026 proposal
        self.assertEqual(
            entries["\U00018CA7"]["consensus_reading_for_display"]["source_tier"],
            "tier2_babelstone_calendar",
        )
        # U+18CD1 gets ligature component tier and explicit ligature_notes
        self.assertEqual(
            entries["\U00018CD1"]["consensus_reading_for_display"]["source_tier"],
            "tier2_ligature_component",
        )
        self.assertTrue(any(n["kane_no"] == "380" for n in entries["\U00018CD1"]["ligature_notes"]))

        # EXP07 o/u split layer preserves 4-way harmony
        e_zu = entries["\U00018B71"]["exp07_ou_split"]
        self.assertIsNotNone(e_zu)
        self.assertEqual(e_zu["harmony_4way"], "front_öü")


if __name__ == "__main__":
    unittest.main()
