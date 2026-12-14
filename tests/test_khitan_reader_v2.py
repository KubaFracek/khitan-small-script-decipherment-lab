"""Unit tests for src/khitan_reader.py v2 (Zero-Leakage Strict Blind Mode,
Scholarly Root/Phrase Integration, 3-4 Block Liao/Jin Onomasticon, and SOV Clause Translator).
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
    TIER_D,
    load_scholarly_root_lexicon,
)

ROOT = Path(__file__).resolve().parents[1]
CORPUS_V4 = ROOT / "data" / "processed" / "corpus_v4_scaled.json"


class TestReaderV2ZeroLeakage(unittest.TestCase):
    """Prove mathematically that strict_blind mode has ZERO data leakage."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_lex = load_scholarly_root_lexicon()
        cls.r_gao_blind = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Gao"})
        cls.r_dr_blind = KhitanReader(mode=READER_MODE_STRICT_BLIND, exclude_doc_sigla={"Dao", "Ren"})
        cls.r_full = KhitanReader(mode=READER_MODE_FULL_SCHOLARLY)
        cls.r_v1 = KhitanReader(mode=READER_MODE_V1)

    def test_gaoshi_strict_blind_quarantines_all_162_roots_and_169_phrases(self) -> None:
        audit = self.r_gao_blind.get_lexicon_audit()
        self.assertEqual(audit["mode"], READER_MODE_STRICT_BLIND)
        self.assertEqual(audit["exclude_doc_sigla"], ["Gao"])
        self.assertEqual(audit["n_scholarly_roots_loaded"], 628)
        self.assertEqual(audit["n_scholarly_roots_excluded"], 162)

        # Verify ZERO roots with attested_outside_gaoshi == False remain active,
        # and every retained root with provenance_docs=['Gao'] has explicit outside_gaoshi_evidence (Kane/WJ/CWJ)!
        for k, entry in self.r_gao_blind._scholarly_roots.items():
            self.assertTrue(entry.get("attested_outside_gaoshi"), f"Leaked Gao-only root: {k}")
            pdocs = set(entry.get("provenance_docs") or [])
            if pdocs and pdocs <= {"Gao"}:
                self.assertTrue(
                    bool(entry.get("outside_gaoshi_evidence")),
                    f"Root {k} has provenance_docs=['Gao'] without outside_gaoshi_evidence!",
                )

        # Verify ZERO phrases with attested_outside_gaoshi == False remain active
        for plen, plist in self.r_gao_blind._scholarly_phrases_by_len.items():
            for ph in plist:
                self.assertTrue(ph.get("attested_outside_gaoshi"), f"Leaked Gao-only phrase: {ph.get('rt_headword')}")

        # Concrete block check: ei.ie (Gao-only SINGLE_AUTHOR_PROPOSAL) stays Tier C in strict_blind!
        corpus = json.loads(CORPUS_V4.read_text(encoding="utf-8"))
        l5_toks = corpus["documents"]["Epitaph_for_Yelü_Han_Gaoshi"]["lines"][4]["tokens_with_gaps"]
        ei_ie_tok = l5_toks[1]  # ei.ie
        b_blind = self.r_gao_blind.analyze_block(ei_ie_tok)
        b_full = self.r_full.analyze_block(ei_ie_tok)
        self.assertEqual(b_blind["confidence_tier"], TIER_C)
        self.assertEqual(b_blind["gloss_source"], "PHONO_MORPH_ONLY")
        self.assertEqual(b_full["confidence_tier"], TIER_B)
        self.assertEqual(b_full["gloss_source"], "SCHOLARLY_ROOT_SINGLE_AUTHOR")

    def test_daozong_renyi_strict_blind_quarantine(self) -> None:
        # All Dao-only & Ren-only roots must be excluded!
        for forbidden in ("b.ang.hu.al.hu.iu", "m.c.ge", "ju.ra", "n.ai.ri", "w.un", "s.l.b", "li.un"):
            self.assertNotIn(forbidden, self.r_dr_blind._scholarly_roots, f"Leaked Dao/Ren root: {forbidden}")
            self.assertIn(forbidden, self.r_full._scholarly_roots)

        # All Dao-only & Ren-only phrases must be excluded!
        for plist in self.r_dr_blind._scholarly_phrases_by_len.values():
            for ph in plist:
                pdocs = set(ph.get("provenance_docs") or [])
                if pdocs:
                    self.assertFalse(pdocs <= {"Dao", "Ren"}, f"Leaked Dao/Ren phrase: {ph.get('rt_headword')}")

        # Verify alias normalization works for full doc_ids too
        r_alias = KhitanReader(
            mode=READER_MODE_STRICT_BLIND,
            exclude_doc_sigla={"Epitaph_for_Emperor_Daozong", "Epitaph_for_Empress_Renyi"},
        )
        self.assertEqual(r_alias.exclude_doc_sigla, {"Dao", "Ren"})
        self.assertEqual(
            r_alias.get_lexicon_audit()["n_scholarly_roots_excluded"],
            self.r_dr_blind.get_lexicon_audit()["n_scholarly_roots_excluded"],
        )

    def test_single_author_proposals_never_inflate_tier_a(self) -> None:
        # Check a known SINGLE_AUTHOR_PROPOSAL root (mo.t = "wives", attested outside Gao Shi)
        corpus = json.loads(CORPUS_V4.read_text(encoding="utf-8"))
        l12_toks = corpus["documents"]["Epitaph_for_Yelü_Han_Gaoshi"]["lines"][11]["tokens_with_gaps"]
        mot_tok = l12_toks[27]  # mo.t
        b = self.r_gao_blind.analyze_block(mot_tok)
        self.assertEqual(b["stem_kane"], "mo.t")
        self.assertEqual(b["confidence_tier"], TIER_B)
        self.assertEqual(b["gloss_source"], "SCHOLARLY_ROOT_SINGLE_AUTHOR")

    def test_v1_core_mode_disables_v2_assets(self) -> None:
        audit = self.r_v1.get_lexicon_audit()
        self.assertEqual(audit["mode"], READER_MODE_V1)
        self.assertEqual(audit["n_scholarly_roots_loaded"], 0)
        self.assertEqual(audit["n_scholarly_phrases_loaded"], 0)
        self.assertEqual(audit["n_onomasticon_34_loaded"], 0)


class TestReaderV2OnomasticonAndSOV(unittest.TestCase):
    """Test 3-4 block Liao/Jin onomasticon gap safety, SOV translator, and v2 CLI."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.corpus = json.loads(CORPUS_V4.read_text(encoding="utf-8"))
        cls.reader = KhitanReader(mode=READER_MODE_FULL_SCHOLARLY)

    def test_onomasticon_3_4_block_match_and_gap_barrier(self) -> None:
        # Empress Renyi L11 opens with 皇太后 (Empress Dowager) — 3-block Liao LMC match!
        ren_l11 = self.corpus["documents"]["Epitaph_for_Empress_Renyi"]["lines"][10]["tokens_with_gaps"]
        res_clean = self.reader.analyze_line(ren_l11[:5], line_no=11)
        ono_hits = [p for p in res_clean["phrases"] if p["source"] == "LIAO_JIN_ONOMASTICON_3_4"]
        self.assertTrue(any(p["zh"] == "皇太后" for p in ono_hits), f"Expected 皇太后 in {res_clean['phrases']}")
        self.assertEqual(res_clean["blocks"][0]["confidence_tier"], TIER_B)

        # Insert □ gap barrier inside the 3-block title -> MUST NOT match across □!
        gapped = [ren_l11[0], "□", ren_l11[1], ren_l11[2]]
        res_gap = self.reader.analyze_line(gapped, line_no=11)
        self.assertFalse(any(p["zh"] == "皇太后" for p in res_gap["phrases"]))

        # Insert line break -> MUST NOT match across newlines!
        res_nl = self.reader.analyze_text(f"{ren_l11[0]} {ren_l11[1]}\n{ren_l11[2]}")
        self.assertEqual(res_nl["summary"]["n_phrases_detected"], 0)

    def test_sov_clause_chunker_and_honest_translation(self) -> None:
        # Langjun L01 + artificial □ lacuna + L05 calendar
        lj_doc = self.corpus["documents"]["大金皇弟都統經略郎君行記"]
        res = self.reader.analyze_document(lj_doc)
        tr1 = self.reader.translate_line_sov(res["lines"][0])
        self.assertGreaterEqual(tr1["n_clauses"], 1)
        self.assertIn("Great Jin", tr1["translation_en"])
        self.assertIn("Wielkie Jin", tr1["translation_pl"])
        # Unglossed Tier C block l.iang must be explicitly marked as [l.iang?] — zero fabrication!
        self.assertIn("[l.iang?]", tr1["translation_en"])
        self.assertIn("[l.iang?]", tr1["translation_pl"])

        # L05 must preserve full 'blue/green' (not truncated at slash!)
        tr5 = self.reader.translate_line_sov(res["lines"][4])
        self.assertIn("blue/green", tr5["translation_en"])
        self.assertIn("day 14", tr5["translation_en"])
        self.assertIn("dzień 14", tr5["translation_pl"])

        # Explicit □ gap splits clauses cleanly into separate clauses with [LACUNA] / [LUKA]
        ln_gap = self.reader.analyze_line(["𘲇", "𘮝", "□", "𘱚𘮒𘲦"], line_no=1)
        tr_gap = self.reader.translate_line_sov(ln_gap)
        self.assertEqual(tr_gap["n_clauses"], 2)
        self.assertIn("[LACUNA]", tr_gap["translation_en"])
        self.assertIn("[LUKA]", tr_gap["translation_pl"])

    def test_cli_v2_mode_and_translate_flags(self) -> None:
        sample = "𘲇 𘮝 𘱚𘮒𘲦 𘭅𘭂𘬐 𘮉 □ 𘱛𘳑𘱦"
        proc = subprocess.run(
            [
                sys.executable, "-m", "src.khitan_reader",
                "--text", sample,
                "--mode", "strict_blind",
                "--exclude-sigla", "Gao",
                "--translate",
                "--format", "json",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertIn("sov_translation", parsed)
        self.assertEqual(parsed["sov_translation"]["n_lines"], 1)
        self.assertIn("Great Jin", parsed["sov_translation"]["lines"][0]["translation_en"])
        self.assertIn("[LACUNA]", parsed["sov_translation"]["lines"][0]["translation_en"])


if __name__ == "__main__":
    unittest.main()
