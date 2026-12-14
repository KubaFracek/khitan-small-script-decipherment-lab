"""Unit tests for Khitan Reader v3 Deterministic 4-Signal Contextual WSD (EXP24).

Verifies:
  - Contextual disambiguation of high-polysemy stems (hur.u, eu.n/eu.ur/eu.ui, so.n/so.ho,
    ho.l.hu/ho.er, au.ui, eu.ul.ge.ei, x.iu.cen, nen.un, s.ung, l.iang.u, n.ad.bu)
  - Morphological POS-compatibility gating (Signal 1)
  - ±2 clean non-gap context window domain detection & gap-barrier isolation (Signal 2)
  - Guaranteed EN-PL semantic parity & exotic/botanical/boilerplate removal (Signal 3)
  - Honest [ambiguous: ...] fallback for short high-homophony stems lacking support (Signal 4)
  - Strict zero-leakage compliance in strict_blind mode on corpus_v5_ceiling.json (19 docs)
  - Backward compatibility of enable_wsd=False (v2 baseline), v1_core mode, and CLI --no-wsd
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from src.khitan_reader import (
    KhitanReader,
    READER_MODE_FULL_SCHOLARLY,
    READER_MODE_STRICT_BLIND,
    READER_MODE_V1,
    TIER_A,
    TIER_B,
    TIER_C,
)

ROOT = Path(__file__).resolve().parents[1]
CORPUS_V5 = ROOT / "data" / "processed" / "corpus_v5_ceiling.json"


class TestReaderV3WSD(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.corpus_v5 = json.loads(CORPUS_V5.read_text(encoding="utf-8"))
        cls.r_v2 = KhitanReader(mode=READER_MODE_FULL_SCHOLARLY, enable_wsd=False)
        cls.r_v3 = KhitanReader(mode=READER_MODE_FULL_SCHOLARLY, enable_wsd=True)
        cls.r_dr_v2 = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Dao", "Ren"}, enable_wsd=False)
        cls.r_dr_v3 = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Dao", "Ren"}, enable_wsd=True)
        cls.r_gao_v3 = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Gao"}, enable_wsd=True)
        cls.r_v1 = KhitanReader(mode=READER_MODE_V1)

    def test_huru_eliminates_botanical_orchid_in_court_and_military(self) -> None:
        # Daozong L02 block 20: hur.u.un (in 'us.g hur.u.un ui' court/document context)
        dao_l2 = self.corpus_v5["documents"]["Epitaph_for_Emperor_Daozong"]["lines"][1]["tokens_with_gaps"]
        res_v2 = self.r_dr_v2.analyze_line(dao_l2, line_no=2)
        res_v3 = self.r_dr_v3.analyze_line(dao_l2, line_no=2)
        b_v2 = res_v2["blocks"][19]
        b_v3 = res_v3["blocks"][19]
        self.assertEqual(b_v2["stem_kane"], "hur.u")
        self.assertIn("dendrobium", b_v2["gloss_en"].lower())
        self.assertNotIn("dendrobium", b_v3["gloss_en"].lower())
        self.assertNotIn("orchid", b_v3["gloss_en"].lower())
        self.assertIn("guard", b_v3["gloss_en"].lower())
        self.assertIn("straż", b_v3["gloss_pl"].lower())
        self.assertTrue(b_v3["wsd"]["applied"])

        # Xiao Dilu L45 block 1: hur.u.ui [PST/CVB] -> verbal sense!
        xd_l45 = self.corpus_v5["documents"]["Epitaph_for_Xiao_Dilu"]["lines"][44]["tokens_with_gaps"]
        xd_v3 = self.r_v3.analyze_line(xd_l45, line_no=45)
        b_xd = xd_v3["blocks"][0]
        self.assertEqual(b_xd["stem_kane"], "hur.u")
        self.assertIn("charge", b_xd["gloss_en"].lower())
        self.assertEqual(b_xd["pos"], "VERB")

        # Langjun L01: cau.j hur.u still matches Dutong (都統) phrase intact
        lj_l1 = self.corpus_v5["documents"]["大金皇弟都統經略郎君行記"]["lines"][0]["tokens_with_gaps"]
        lj_v3 = self.r_v3.analyze_line(lj_l1, line_no=1)
        self.assertIn("都統", {p["zh"] for p in lj_v3["phrases"]})

    def test_eu_contextual_split_langjun_vs_age_vs_obituary(self) -> None:
        # 1. Langjun L01 block 15: am.s [REGION].a-an ui eu-n -> NOT 'to die', must be 'without / none'!
        lj_l1 = self.corpus_v5["documents"]["大金皇弟都統經略郎君行記"]["lines"][0]["tokens_with_gaps"]
        lj_v2 = self.r_v2.analyze_line(lj_l1, line_no=1)
        lj_v3 = self.r_v3.analyze_line(lj_l1, line_no=1)
        self.assertEqual(lj_v2["blocks"][14]["gloss_en"], "to die")
        self.assertNotIn("die", lj_v3["blocks"][14]["gloss_en"].lower())
        self.assertIn("without", lj_v3["blocks"][14]["gloss_en"].lower())
        self.assertIn("brak", lj_v3["blocks"][14]["gloss_pl"].lower())

        # 2. Xiao Chala L11 block 81 (0-idx 61 in L11): eu.ur before [SIXTY] [ONE] -> 'age / years of life'!
        xc_l11 = self.corpus_v5["documents"]["Epitaph_for_Xiao_Chala_Excerpt"]["lines"][1]["tokens_with_gaps"]
        xc_v3 = self.r_v3.analyze_line(xc_l11, line_no=11)
        eu_ur_blocks = [b for b in xc_v3["blocks"] if b["stem_kane"] == "eu" and "INS" in b["morph_tags"]]
        self.assertTrue(eu_ur_blocks)
        for b in eu_ur_blocks:
            self.assertIn("age", b["gloss_en"].lower())
            self.assertIn("wiek", b["gloss_pl"].lower())

        # 3. Synthetic obituary verbal context: [MOUNTAIN/TOMB] + eu.ui [PST/CVB] -> 'to die / pass away'!
        ob_line = self.r_v3.analyze_line(["\U00018B0A", "\U00018B55\U00018C46"], line_no=1)
        self.assertIn("die", ob_line["blocks"][1]["gloss_en"].lower())
        self.assertIn("umrzeć", ob_line["blocks"][1]["gloss_pl"].lower())

    def test_pos_gating_on_verbal_stems_so_au_euul_ho_nad(self) -> None:
        # so.ho [PTCP] in Daozong L06 -> verbal 'sit / reside (sa'u-)', NOT adjective 'great'
        dao_l6 = self.corpus_v5["documents"]["Epitaph_for_Emperor_Daozong"]["lines"][5]["tokens_with_gaps"]
        d6_v3 = self.r_dr_v3.analyze_line(dao_l6, line_no=6)
        b_so = d6_v3["blocks"][10]
        self.assertEqual(b_so["stem_kane"], "so")
        self.assertIn("sit", b_so["gloss_en"].lower())
        self.assertIn("siedzieć", b_so["gloss_pl"].lower())
        self.assertEqual(b_so["pos"], "V")

        # au.ui [PST/CVB] in Gao Shi L05 -> verbal 'take / marry / receive (ab-)', NOT 'elder sister'
        gao_l5 = self.corpus_v5["documents"]["Epitaph_for_Yelü_Han_Gaoshi"]["lines"][4]["tokens_with_gaps"]
        g5_v3 = self.r_gao_v3.analyze_line(gao_l5, line_no=5)
        au_blocks = [b for b in g5_v3["blocks"] if b["stem_kane"] == "au" and "PST/CVB" in b["morph_tags"]]
        self.assertTrue(au_blocks)
        for b in au_blocks:
            self.assertNotIn("sister", b["gloss_en"].lower())
            self.assertIn("marry", b["gloss_en"].lower())
            self.assertEqual(b["pos"], "V")

        # eu.ul.ge.ei [PST/CVB] in Daozong L07 -> verbal 'make / build / perform', NOT 'cloud'
        dao_l7 = self.corpus_v5["documents"]["Epitaph_for_Emperor_Daozong"]["lines"][6]["tokens_with_gaps"]
        d7_v3 = self.r_dr_v3.analyze_line(dao_l7, line_no=7)
        b_euul = d7_v3["blocks"][34]
        self.assertEqual(b_euul["stem_kane"], "eu.ul")
        self.assertNotIn("cloud", b_euul["gloss_en"].lower())
        self.assertIn("make", b_euul["gloss_en"].lower())
        self.assertIn("czynić", b_euul["gloss_pl"].lower())

        # ho.l.hu.er [CAUS,PTCP,INS] in Langjun L03 -> verbal 'unite / gather', NOT 'body' vs PL 'wszystek'
        lj_l3 = self.corpus_v5["documents"]["大金皇弟都統經略郎君行記"]["lines"][2]["tokens_with_gaps"]
        l3_v3 = self.r_v3.analyze_line(lj_l3, line_no=3)
        b_ho = l3_v3["blocks"][0]
        self.assertEqual(b_ho["stem_kane"], "ho")
        self.assertIn("unite", b_ho["gloss_en"].lower())
        self.assertIn("zjednoczyć", b_ho["gloss_pl"].lower())

    def test_honest_ambiguous_fallback_and_exotic_cleanup(self) -> None:
        # Langjun L02 block 11: x.iu.cen after Tang Qianling palace hall -> NOT 'younger sister'!
        lj_l2 = self.corpus_v5["documents"]["大金皇弟都統經略郎君行記"]["lines"][1]["tokens_with_gaps"]
        l2_v3 = self.r_v3.analyze_line(lj_l2, line_no=2)
        b_xiu = l2_v3["blocks"][10]
        self.assertEqual(b_xiu["stem_kane"], "x.iu")
        self.assertTrue(b_xiu["gloss_en"].startswith("[ambiguous:"))
        self.assertTrue(b_xiu["wsd"]["is_ambiguous_fallback"])

        # Langjun L04 block 5: nen.un -> NOT 'adopted to the Ao-yan family?'!
        lj_l4 = self.corpus_v5["documents"]["大金皇弟都統經略郎君行記"]["lines"][3]["tokens_with_gaps"]
        l4_v3 = self.r_v3.analyze_line(lj_l4, line_no=4)
        b_nen = l4_v3["blocks"][4]
        self.assertEqual(b_nen["stem_kane"], "nen")
        self.assertNotIn("ao-yan", b_nen["gloss_en"].lower())
        self.assertTrue(b_nen["gloss_en"].startswith("[ambiguous:"))

        # Xiao Chala L05: s.ung -> NOT 'falcon'!
        xc_l5 = self.corpus_v5["documents"]["Epitaph_for_Xiao_Chala_Excerpt"]["lines"][0]["tokens_with_gaps"]
        x5_v3 = self.r_v3.analyze_line(xc_l5, line_no=5)
        sung_blocks = [b for b in x5_v3["blocks"] if b["stem_kane"] == "s.ung"]
        self.assertTrue(sung_blocks)
        self.assertNotIn("falcon", sung_blocks[0]["gloss_en"].lower())
        self.assertIn("zong", sung_blocks[0]["gloss_en"].lower())

        # Xiao Dilu L46: l.iang.u -> NOT 'en exclamation, a cry'!
        xd_l46 = self.corpus_v5["documents"]["Epitaph_for_Xiao_Dilu"]["lines"][45]["tokens_with_gaps"]
        x46_v3 = self.r_v3.analyze_line(xd_l46, line_no=46)
        self.assertNotIn("exclamation", x46_v3["blocks"][0]["gloss_en"].lower())
        self.assertIn("ceremony", x46_v3["blocks"][0]["gloss_en"].lower())

    def test_en_pl_parity_and_zero_exotic_leaks_across_key_editions(self) -> None:
        forbidden_en = ("dendrobium", "orchidea", "red-throated eagle", "falcon", "to knead", "en exclamation", "ao-yan")
        for doc_id, rdr in (
            ("大金皇弟都統經略郎君行記", self.r_v3),
            ("Epitaph_for_Emperor_Daozong", self.r_dr_v3),
            ("Epitaph_for_Xiao_Chala_Excerpt", self.r_v3),
        ):
            res = rdr.analyze_document(self.corpus_v5["documents"][doc_id])
            for ln in res["lines"]:
                for b in ln["blocks"]:
                    if b["is_gap"]:
                        continue
                    en_l = (b["gloss_en"] or "").lower()
                    pl_l = (b["gloss_pl"] or "").lower()
                    for bad in forbidden_en:
                        self.assertNotIn(bad, en_l, f"Exotic leak '{bad}' in {doc_id} L{ln['line_no']}: {b['gloss_en']}")
                    if pl_l == "i, oraz":
                        self.assertTrue(en_l.startswith("and"), f"Broken PL 'i, oraz' for EN={b['gloss_en']!r}")

    def test_zero_leakage_strict_blind_v5_and_v1_invariance(self) -> None:
        # Corpus v5 must contain 19 inscriptions including Xiao Chala (84 blocks)
        self.assertEqual(len(self.corpus_v5["documents"]), 19)
        self.assertIn("Epitaph_for_Xiao_Chala_Excerpt", self.corpus_v5["documents"])

        # Quarantined Gao-only root ei.ie stays Tier C even with WSD enabled!
        gao_l5 = self.corpus_v5["documents"]["Epitaph_for_Yelü_Han_Gaoshi"]["lines"][4]["tokens_with_gaps"]
        res_gb = self.r_gao_v3.analyze_line(gao_l5, line_no=5)
        self.assertEqual(res_gb["blocks"][1]["stem_kane"], "ei.ie")
        self.assertEqual(res_gb["blocks"][1]["confidence_tier"], TIER_C)
        self.assertIsNone(res_gb["blocks"][1]["wsd"])

        # v1_core automatically disables WSD
        self.assertFalse(self.r_v1.enable_wsd)
        self.assertFalse(self.r_v1.get_lexicon_audit()["enable_wsd"])

        # CLI --no-wsd flag works cleanly
        proc = subprocess.run(
            [sys.executable, "-m", "src.khitan_reader", "--text", "𘬓𘰫𘳕", "--no-wsd", "--format", "json"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertFalse(parsed["summary"]["wsd_enabled"])


if __name__ == "__main__":
    unittest.main()
