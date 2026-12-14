"""Unit tests for src/khitan_reader.py (Phase 5 Interlinear Reader & Morphological Glossing Engine).

Tests cover:
  - Unified multi-layer lexicon integrity (U+18C99 fix, EXP07 /ö,ü/ split, EXP12 conflict flags, Scout additions)
  - Automatic ZWJ-stripped ligature U+18C5B+U+18CD1 -> qudug (standalone & inflected)
  - Strict gap-barrier & line-boundary enforcement (phrases NEVER cross □ or newlines)
  - Multi-suffix stacking & phonotactic stem guard
  - 2+ block Chinese title, reign era, and sexagenary calendar recognition
  - CLI & API determinism
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from src.khitan_reader import (
    KhitanReader,
    PROV_CALENDAR,
    PROV_KANE,
    PROV_LIGATURE,
    PROV_RT_CORR,
    PROV_SCOUT,
    PROV_UNRES,
    TIER_A,
    TIER_B,
    TIER_C,
    TIER_D,
    load_unified_lexicon,
)

ROOT = Path(__file__).resolve().parents[1]


class TestUnifiedLexicon(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lex = load_unified_lexicon()

    def test_u18c99_appendix4_bug_fixed(self) -> None:
        entry = self.lex["\U00018C99"]
        self.assertEqual(entry.ch1985, "附4")
        self.assertEqual(entry.provenance_tier, PROV_UNRES)
        self.assertIsNone(entry.active_reading)

    def test_exp07_front_vs_back_rounded_phonology(self) -> None:
        # Front-rounded blind-validated signs (#089 zü, #021 mö, #319 gö, #372 ü, #066 tü, #019 yü, #224 mü, #344 üd)
        self.assertEqual(self.lex["\U00018B71"].refined_reading, "zü")
        self.assertEqual(self.lex["\U00018B71"].kane_reading, "zu")
        self.assertEqual(self.lex["\U00018B1D"].refined_reading, "mö")
        self.assertEqual(self.lex["\U00018BC6"].refined_reading, "gö")
        self.assertEqual(self.lex["\U00018C86"].refined_reading, "ü")
        self.assertEqual(self.lex["\U00018B54"].refined_reading, "tü")
        self.assertEqual(self.lex["\U00018B1B"].refined_reading, "yü")
        self.assertEqual(self.lex["\U00018C17"].refined_reading, "mü")
        self.assertEqual(self.lex["\U00018C6A"].refined_reading, "üd")
        # Confirmed back-rounded signs remain o/u (#245 u, #186 o, #149 ju, #118 qu)
        self.assertEqual(self.lex["\U00018C2B"].refined_reading, "u")
        self.assertEqual(self.lex["\U00018BF6"].refined_reading, "o")
        self.assertEqual(self.lex["\U00018CB0"].refined_reading, "ju")
        self.assertEqual(self.lex["\U00018B84"].refined_reading, "qu")

    def test_exp12_verdicts_and_conflicts_flagged(self) -> None:
        # 8 corroborated proposals
        corroborated_cps = ["18BC2", "18CC1", "18B9F", "18BB7", "18CB9", "18C8F", "18C70", "18C8E"]
        for cp in corroborated_cps:
            ch = chr(int(cp, 16))
            self.assertEqual(self.lex[ch].provenance_tier, PROV_RT_CORR, cp)
            self.assertEqual(self.lex[ch].exp12_verdict, "INDEPENDENTLY_CORROBORATED", cp)
        # 5 conflicting proposals explicitly flagged
        conflict_cps = ["18B50", "18CA7", "18BC4", "18C0C", "18C7D"]
        for cp in conflict_cps:
            ch = chr(int(cp, 16))
            self.assertEqual(self.lex[ch].exp12_verdict, "CONFLICTING_EVIDENCE", cp)
            self.assertTrue(self.lex[ch].has_competing_reading, cp)
        # U+18CA7 remains CALENDAR_ANCHOR (SEVEN) despite conflicting RT phonetic proposal
        self.assertEqual(self.lex["\U00018CA7"].provenance_tier, PROV_CALENDAR)
        self.assertEqual(self.lex["\U00018CA7"].active_gloss, "SEVEN")

    def test_scout_literature_additions_loaded(self) -> None:
        self.assertEqual(self.lex["\U00018BD8"].provenance_tier, PROV_SCOUT)
        self.assertEqual(self.lex["\U00018BD8"].active_reading, "gu")
        self.assertEqual(self.lex["\U00018CCB"].provenance_tier, PROV_SCOUT)
        self.assertEqual(self.lex["\U00018CCB"].active_gloss, "EIGHTY")
        self.assertEqual(self.lex["\U00018CD2"].provenance_tier, PROV_LIGATURE)


class TestKhitanReaderCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reader = KhitanReader()

    def test_qudug_ligature_zwj_and_stripped_and_inflected(self) -> None:
        # Stripped form: U+18C5B + U+18CD1
        b1 = self.reader.analyze_block("\U00018C5B\U00018CD1")
        self.assertTrue(b1["has_ligature"])
        self.assertEqual(b1["refined_reading"], "qudug")
        self.assertEqual(b1["confidence_tier"], TIER_A)
        self.assertIn("blessing", b1["gloss_en"].lower())

        # With explicit ZWJ: U+18C5B + ZWJ + U+18CD1
        b2 = self.reader.analyze_block("\U00018C5B\u200d\U00018CD1")
        self.assertTrue(b2["has_ligature"])
        self.assertEqual(b2["refined_reading"], "qudug")
        self.assertEqual(b2["confidence_tier"], TIER_A)

        # Inflected form from Empress Xuanyi L12: qudug-er (INS)
        b3 = self.reader.analyze_block("\U00018C5B\U00018CD1\U00018C66")
        self.assertTrue(b3["has_ligature"])
        self.assertEqual(b3["morph_segmentation"], "qudug-er")
        self.assertEqual(b3["morph_tags"], ["INS"])
        self.assertEqual(b3["confidence_tier"], TIER_A)

        # Possessive form: qudug-tu (POSS/ADJ)
        b4 = self.reader.analyze_block("\U00018C5B\U00018CD1\U00018C0A")
        self.assertEqual(b4["morph_segmentation"], "qudug-tu")
        self.assertEqual(b4["morph_tags"], ["POSS/ADJ"])

    def test_morphology_suffix_stacking_and_phonotactic_guard(self) -> None:
        # g.ur.en -> g.ür-en [GEN] (does NOT strip 'ur' leaving bare 'g'!)
        b_guren = self.reader.analyze_block("𘱚𘮒𘲦")
        self.assertEqual(b_guren["kane_reading"], "g.ur.en")
        self.assertEqual(b_guren["refined_reading"], "g.ür.en")
        self.assertEqual(b_guren["morph_segmentation"], "g.ür-en")
        self.assertEqual(b_guren["morph_tags"], ["GEN"])
        self.assertEqual(b_guren["confidence_tier"], TIER_A)
        self.assertIn("state", b_guren["gloss_en"].lower())

        # Multi-suffix compound: s.qo.zo.l.ha.al.un (Langjun L03) -> CAUS-PTCP-GEN
        b_caus = self.reader.analyze_block("𘰷𘯜𘯹𘱄𘭂𘮅𘲫")
        self.assertIn("CAUS-PTCP-GEN", b_caus["morph_tags"])

        # Multi-suffix verbal: t.em.l.ge.ei (Xuanyi/corpus) -> CAUS-PST
        b_tem = self.reader.analyze_block("𘰺𘱀𘱄𘱯𘬜")
        self.assertEqual(b_tem["morph_tags"], ["CAUS-PST"])

        # Bare consonant stem guard: c.er (𘲽𘱦) must NOT strip 'er' leaving bare 'c'
        b_cer = self.reader.analyze_block("𘲽𘱦")
        self.assertEqual(b_cer["morph_tags"], [])
        self.assertEqual(b_cer["stem_kane"], "c.er")

    def test_gap_barrier_and_line_boundary_enforcement(self) -> None:
        # Clean adjacent [GREAT] [GOLD] -> matches 大金
        clean_line = self.reader.analyze_line(["𘲇", "𘮝"], line_no=1)
        self.assertEqual(len(clean_line["phrases"]), 1)
        self.assertEqual(clean_line["phrases"][0]["zh"], "大金")

        # Gap barrier □ between [GREAT] and [GOLD] -> MUST NOT match 大金!
        gapped_line = self.reader.analyze_line(["𘲇", "□", "𘮝"], line_no=1)
        self.assertEqual(len(gapped_line["phrases"]), 0)
        self.assertTrue(gapped_line["blocks"][1]["is_gap"])
        self.assertEqual(gapped_line["blocks"][1]["confidence_tier"], TIER_D)

        # Partial-lacuna block breaks span -> MUST NOT match across it!
        partial_line = self.reader.analyze_line(["𘲇", "𘲽□𘱸", "𘮝"], line_no=1)
        self.assertEqual(len(partial_line["phrases"]), 0)
        self.assertTrue(partial_line["blocks"][1]["is_gap"])

        # Line break between [GREAT] and [GOLD] -> MUST NOT match across lines!
        cross_line = self.reader.analyze_text("𘲇\n𘮝")
        self.assertEqual(cross_line["summary"]["n_phrases_detected"], 0)

    def test_chinese_titles_and_calendar_phrases(self) -> None:
        # Langjun L01 opening: 大金 g.ur.en 皇弟 都統 經略
        res = self.reader.analyze_text("𘲇 𘮝 𘱚𘮒𘲦 𘭅𘭂𘬐 𘮉 𘬞𘱞 𘬓𘰫 𘱚𘮰 𘱄𘱹𘲚")
        zhs = [p["zh"] for p in res["lines"][0]["phrases"]]
        self.assertEqual(zhs, ["大金", "皇弟", "都統", "經略"])

        # Inflected 2-block Chinese place: 乾陵-DAT.LOC (ki.en l.ing.de)
        q_line = self.reader.analyze_line(["𘲾𘭛", "𘱄𘮰𘰍"], line_no=1)
        self.assertEqual(len(q_line["phrases"]), 1)
        self.assertEqual(q_line["phrases"][0]["zh"], "乾陵")
        self.assertEqual(q_line["blocks"][1]["morph_tags"], ["DAT.LOC"])

        # Sexagenary + mid-winter + day 14 (Langjun L05)
        l5 = self.reader.analyze_line(
            ["𘰷𘱹𘱓", "𘭅𘭂𘱦", "𘲐", "𘲌𘮒𘲫", "𘲚𘲀", "𘰯", "𘲂", "𘲺"],
            line_no=5,
        )
        p_cats = {(p["zh"], p["category"]) for p in l5["phrases"]}
        self.assertIn(("干支", "CALENDAR"), p_cats)
        self.assertIn(("仲冬", "FORMULA"), p_cats)
        self.assertIn(("14", "CALENDAR"), p_cats)

    def test_determinism_and_cli(self) -> None:
        sample = "𘲇 𘮝 𘱚𘮒𘲦 𘭅𘭂𘬐 𘮉 □ 𘱛𘳑𘱦"
        r1 = self.reader.analyze_text(sample)
        r2 = self.reader.analyze_text(sample)
        self.assertEqual(json.dumps(r1, sort_keys=True), json.dumps(r2, sort_keys=True))

        # Test CLI with --text and --format json
        proc = subprocess.run(
            [sys.executable, "-m", "src.khitan_reader", "--text", sample, "--format", "json"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertEqual(parsed["summary"]["n_legible_blocks"], 6)
        self.assertEqual(parsed["summary"]["n_gap_slots"], 1)
        self.assertEqual(parsed["summary"]["n_ligatures_qudug"], 1)


if __name__ == "__main__":
    unittest.main()
