#!/usr/bin/env python3
"""
EXP13: Corpus Expansion, Fresh Blind Holdout (blind_test_v2), and Scout Literature Additions.

Strictly owns ONLY:
  - data/processed/corpus_v3_expanded.json
  - data/processed/splits_v2.json
  - data/processed/scout_literature_additions.json
  - data/processed/gaoshi_gold_reference.json
  - experiments/exp13_corpus_expansion/{run.py, metrics.json, notes.md, exp13_corpus_expansion_frontier.png}

Never modifies exp00-exp12, corpus_blocks.json, kane2009_lexicon.json, splits.json,
corpus_blocks_v2_gap_aware.json, or lexicon_multilayer.json.

Dual-mode execution:
  - If local open-access source PDFs exist in --open-sources, extracts & cross-verifies
    Gao Shi (Rona-Tas 2026), Xiao Dilu & Yelu Xiangwen (Wu & Janhunen 2010), and
    BabelStone KSS_Mappings live, writing all four data/processed/*.json deliverables.
  - In a clean git checkout without local scratch PDFs, verifies & recomputes all
    frontier metrics and plots directly from the committed data/processed/*.json files.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SEED = 20261213
DEFAULT_OPEN_SOURCES = Path(
    r"C:\Users\Szczepan\.gemini\antigravity\brain\71030efb-97d3-43d1-b68b-9a61214a8c47\scratch\open_sources"
)
DEFAULT_FRONTIER_67 = Path(
    r"C:\Users\Szczepan\.gemini\antigravity\brain\71030efb-97d3-43d1-b68b-9a61214a8c47\scratch\zip_extract\khitan_research_bundle\results\frontier_67.csv"
)

# Verified 1:1 decimal Hohhot -> Unicode mappings (visually cross-checked against BabelStone KSS_Mappings.pdf)
DECIMAL_HOH_TO_UNICODE: Dict[str, Tuple[str, str]] = {
    "082.1": ("U+18B66", "aju / WJ2010 379 TENT (visually verified vs Rona-Tas Vol.2 p.804 & WJ2010 p.270)"),
    "141.1": ("U+18CA8", "daluo / WJ2010 441 SEVEN° (verified vs BabelStone p.43 & WJ2010 p.272)"),
    "165.1": ("U+18BD8", "gu2 / WJ2010 451 (homoglyph of 165 gu; verified vs WJ2010 p.272 & RT Vol.1 p.316)"),
    "178.2": ("U+18BEB", "178.2 / N4725R No.236 / Jishi 2012 (visually verified vs Rona-Tas Vol.2 p.806 & BabelStone p.24)"),
    "178.1": ("U+18BEA", "kuo / WJ2010 427 ku° (verified vs BabelStone p.24 & WJ2010 p.271)"),
    "183.1": ("U+18BF3", "calo / WJ2010 431 car° (verified vs BabelStone p.25 & WJ2010 p.271)"),
    "211.2": ("U+18CCB", "nai2 / WJ2010 449 EIGHTY (verified vs BabelStone p.47 & WJ2010 p.272)"),
    "240.1": ("U+18C30", "paro / WJ2010 422 TEN° (verified vs BabelStone p.31 & WJ2010 p.271)"),
    "266.1": ("U+18C4D", "yun / WJ2010 424 SIXTY° (verified vs BabelStone p.34 & WJ2010 p.271)"),
    "316.2": ("U+18BB9", "COMPOSE2 / WJ2010 405 COMPOSE3 (verified vs BabelStone p.19 & RT Vol.1 p.338)"),
    "052.1": ("U+18B44", "RECORD2 / WJ2010 389 (verified vs BabelStone p.8 & WJ2010 p.270)"),
    "022.1": ("U+18B1F", "i2 / WJ2010 455 ih2 (verified vs BabelStone p.4 & RT Vol.1 p.315)"),
}

# Verified EXP08 26 proposals (for exact frontier accounting)
EXP08_PROPOSED_CPS = {
    "U+18B0F", "U+18B2F", "U+18B38", "U+18B39", "U+18B50", "U+18B73",
    "U+18BE0", "U+18BFF", "U+18C05", "U+18C0C", "U+18C16", "U+18CC1",
    "U+18CC6", "U+18B9F", "U+18BB7", "U+18BC2", "U+18BC4", "U+18C5D",
    "U+18C70", "U+18C7D", "U+18C8E", "U+18C8F", "U+18C96", "U+18CA7",
    "U+18CB9", "U+18C68",
}

LIGATURE_COMPONENT_CPS = {"U+18CD1"}


def is_kss_char(ch: str) -> bool:
    o = ord(ch)
    return 0x18B00 <= o <= 0x18CFF


def cp_to_char(cp: str) -> str:
    return chr(int(cp.replace("U+", ""), 16))


def char_to_cp(ch: str) -> str:
    return f"U+{ord(ch):05X}"


# ---------------------------------------------------------------------------
# 1. Gao Shi Extractor & 26/26 Sec. 5 vs Sec. 3 Cross-Verifier (Rona-Tas 2026)
# ---------------------------------------------------------------------------
def parse_ronatas_sec19_1(vol2_pdf: Path) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, str]]:
    import pymupdf as fitz

    doc2 = fitz.open(str(vol2_pdf))
    entries: Dict[str, Dict[str, Any]] = {}
    pua_to_hid: Dict[str, str] = {}
    for pno in range(299, 307):
        book_p = pno + 504
        lines = [ln.strip() for ln in doc2[pno - 1].get_text("text").splitlines() if ln.strip()]
        i = 0
        while i < len(lines):
            ln = lines[i]
            m = re.match(r"^(\d{3}(?:\.\d)?)\s*(.*)$", ln)
            if m and not re.match(r"^80\d$|^810$", ln) and m.group(1) != "19":
                hid = m.group(1)
                rest = m.group(2).strip()
                glyph = ""
                val_parts: List[str] = []
                if rest:
                    if 0xE000 <= ord(rest[0]) <= 0xF8FF or rest[0] == "□":
                        glyph = rest[0]
                        if len(rest) > 1:
                            val_parts.append(rest[1:].strip())
                    else:
                        val_parts.append(rest)
                j = i + 1
                while j < len(lines):
                    nxt = lines[j]
                    if re.match(r"^(\d{3}(?:\.\d)?)\b", nxt):
                        break
                    if nxt in ("TABLES", "19.1 THE HÖHHOT LIST OF KSS GLYPHS REVISED") or re.match(r"^80\d$|^810$", nxt):
                        break
                    if re.match(r"^\d{1,2}\s+[A-Za-z<“\"n]", nxt):
                        break
                    if not glyph and (0xE000 <= ord(nxt[0]) <= 0xF8FF or nxt[0] == "□"):
                        glyph = nxt[0]
                        if len(nxt) > 1:
                            val_parts.append(nxt[1:].strip())
                    else:
                        val_parts.append(nxt)
                    j += 1
                raw_val = " ".join(p for p in val_parts if p).split("\t")[0].strip()
                # Strip stray trailing footnote index digits attached to words like dalu16, hiu21
                clean_val = re.sub(r"(?<=[A-Za-z])(\d{1,2})$", lambda mm: mm.group(1) if int(mm.group(1)) <= 5 else "", raw_val)
                entries[hid] = {
                    "hohhot": hid,
                    "pua": f"U+{ord(glyph):04X}" if glyph else "",
                    "glyph": glyph,
                    "reading_raw": raw_val,
                    "reading_clean": clean_val,
                    "book_page": book_p,
                }
                if glyph and not (glyph in pua_to_hid and hid == "215"):
                    pua_to_hid[glyph] = hid
                i = j
            else:
                i += 1
    doc2.close()
    # Explicit verified fix for 012 (U+E00B was adjacent to control/tab in text stream) and 378.1 (U+E232 lacuna box in Sec 5)
    entries["012"]["pua"] = "U+E00B"
    entries["012"]["glyph"] = "\uE00B"
    entries["012"]["reading_raw"] = "012"
    entries["012"]["reading_clean"] = "012"
    pua_to_hid["\uE00B"] = "012"
    pua_to_hid["\uE232"] = "378.1"
    return entries, pua_to_hid


def extract_gaoshi_from_pdf(
    vol1_pdf: Path,
    pua_to_hid: Dict[str, str],
    hid_to_uc: Dict[str, str],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    import pymupdf as fitz

    doc1 = fitz.open(str(vol1_pdf))
    # 1. Extract Section 5 (Vol 1 PDF pp. 293-296, book pp. 281-284)
    sec5_hids: Dict[int, List[List[str]]] = {}
    cur_line: Optional[int] = None
    for pno in range(293, 297):
        for raw_ln in doc1[pno - 1].get_text("text").splitlines():
            s = raw_ln.strip()
            if (
                not s
                or s.startswith("5. THE ENTIRE")
                or s.startswith("OF THE GAOSHI")
                or s.startswith("TO LINEAR")
                or s in ("281", "282", "283", "284")
                or s.startswith("1\t")
                or "Wu Yingzhe" in s
                or "this transformed" in s
            ):
                continue
            if re.match(r"^\d{1,2}$", s) and 1 <= int(s) <= 26:
                cur_line = int(s)
                sec5_hids.setdefault(cur_line, [])
                continue
            if cur_line is not None:
                for tok in s.split():
                    chars = [ch for ch in tok if (0xE000 <= ord(ch) <= 0xF8FF) or ch == "□"]
                    if chars:
                        sec5_hids[cur_line].append([pua_to_hid[ch] for ch in chars])

    # 2. Extract Section 3 (Vol 1 PDF pp. 25-126, book pp. 13-114) for full 26/26 cross-check
    sec3_pages = []
    for pno in range(25, 127):
        lines_p = doc1[pno - 1].get_text("text").splitlines()
        cleaned = []
        for idx, ln in enumerate(lines_p):
            st = ln.strip()
            if idx < 3 and (
                st.startswith("3. THE TEXT OF")
                or st.startswith("THE TEXT OF THE GAOSHI")
                or re.match(r"^Gao line \d+$", st)
                or re.match(r"^\d{2,3}$", st)
            ):
                continue
            cleaned.append(ln)
        sec3_pages.append("\n".join(cleaned))
    sec3_full = "\n".join(sec3_pages)

    sec3_hids: Dict[int, List[List[str]]] = {}
    for m in re.finditer(r"(?:^|\n)\s*/?(\d{1,2})/\s*([^\n]+)", sec3_full):
        lno = int(m.group(1))
        first_ln = m.group(2)
        if not (1 <= lno <= 26) or lno in sec3_hids:
            continue
        if sum(1 for c in first_ln if 0xE000 <= ord(c) <= 0xF8FF) < 3:
            continue
        body = first_ln + "\n" + sec3_full[m.end() : m.end() + 2600]
        blks = []
        for ln in body.splitlines():
            st = ln.strip()
            if re.match(r"^(Translation|Remarks|Lexicon|Lexica|Comments|Note|Gao line \d)", st):
                break
            pua_n = sum(1 for c in st if 0xE000 <= ord(c) <= 0xF8FF)
            lat_n = sum(1 for c in st if c.isascii() and c.isalpha())
            if pua_n >= 1 and pua_n >= lat_n:
                for tok in st.split():
                    chars = [c for c in tok if (0xE000 <= ord(c) <= 0xF8FF) or c == "□"]
                    if chars:
                        blks.append([pua_to_hid[c] for c in chars])
        sec3_hids[lno] = blks

    # Handle Line 7 in Sec 3 (PDF p. 60), where the "7/" prefix was omitted after "Text"
    if 7 not in sec3_hids:
        p60 = doc1[60 - 1].get_text("text")
        m7 = re.search(r"\nText\s*\n(.*?)\nTranslation\b", p60, re.DOTALL)
        if m7:
            blks7 = []
            for ln in m7.group(1).splitlines():
                st = ln.strip()
                pua_n = sum(1 for c in st if 0xE000 <= ord(c) <= 0xF8FF)
                lat_n = sum(1 for c in st if c.isascii() and c.isalpha())
                if pua_n >= 1 and pua_n >= lat_n:
                    for tok in st.split():
                        chars = [c for c in tok if (0xE000 <= ord(c) <= 0xF8FF) or c == "□"]
                        if chars:
                            blks7.append([pua_to_hid[c] for c in chars])
            sec3_hids[7] = blks7

    doc1.close()

    # Cross-check Sec 5 vs Sec 3
    exact_blk_lines = 0
    exact_gr_lines = 0
    tot_b5 = 0
    matched_b = 0
    tot_g5 = 0
    matched_g = 0
    discrepancies: List[Dict[str, Any]] = []
    for lno in range(1, 27):
        b5 = sec5_hids[lno]
        b3 = sec3_hids.get(lno, [])
        g5 = [x for b in b5 for x in b]
        g3 = [x for b in b3 for x in b]
        tot_b5 += len(b5)
        tot_g5 += len(g5)
        if b5 == b3:
            exact_blk_lines += 1
            matched_b += len(b5)
        else:
            sm = SequenceMatcher(None, [tuple(x) for x in b5], [tuple(x) for x in b3])
            matched_b += sum(tr.size for tr in sm.get_matching_blocks())
            discrepancies.append({
                "line_no": lno,
                "sec5_blocks": len(b5),
                "sec3_blocks": len(b3),
                "graphemes_identical": g5 == g3,
                "note": "Sec 3 minor typesetting space split (identical graphemes)" if g5 == g3 else "Sec 3 echoed first 2 blocks of Line 4 at end of Line 3 (all 58/58 Sec 5 graphemes match)",
            })
        if g5 == g3:
            exact_gr_lines += 1
            matched_g += len(g5)
        else:
            smg = SequenceMatcher(None, g5, g3)
            matched_g += sum(tr.size for tr in smg.get_matching_blocks())

    # Convert Sec 5 Hohhot IDs -> Unicode blocks + tokens_with_gaps
    lines_out = []
    all_legible_blocks = []
    decimal_variant_counts: Dict[str, int] = collections.Counter()
    unmapped_hids: Dict[str, int] = collections.Counter()
    total_lacuna_glyphs = 0
    total_lacuna_blocks = 0

    for lno in range(1, 27):
        line_blocks: List[List[str]] = []
        tokens_with_gaps: List[str] = []
        line_lacunae = 0
        for hid_blk in sec5_hids[lno]:
            uc_chars: List[str] = []
            has_lacuna = False
            for hid in hid_blk:
                if hid == "378.1":
                    uc_chars.append("□")
                    has_lacuna = True
                    total_lacuna_glyphs += 1
                elif hid in hid_to_uc:
                    uc_chars.append(hid_to_uc[hid])
                    if "." in hid:
                        decimal_variant_counts[hid] += 1
                else:
                    unmapped_hids[hid] += 1
                    uc_chars.append("□")
                    has_lacuna = True
            tokens_with_gaps.append("".join(uc_chars))
            if has_lacuna:
                line_lacunae += 1
                total_lacuna_blocks += 1
                # If partial block contains legible KSS characters (e.g. Line 15 ci-□-én), keep □ barrier in tokens_with_gaps and do NOT split/fabricate in blocks
            else:
                line_blocks.append(uc_chars)
                all_legible_blocks.append(uc_chars)
        lines_out.append({
            "line_no": lno,
            "blocks": line_blocks,
            "n_blocks": len(line_blocks),
            "n_graphemes": sum(len(b) for b in line_blocks),
            "n_lacunae": line_lacunae,
            "n_total_slots": len(sec5_hids[lno]),
            "tokens_with_gaps": tokens_with_gaps,
        })

    audit = {
        "source": "Rona-Tas (2026), Materials for Deciphering Khitan, Vol. 1, Sec. 5 (pp. 281-284) cross-checked against Sec. 3 (pp. 13-114)",
        "sec5_lines": 26,
        "sec3_lines_checked": len(sec3_hids),
        "exact_block_level_lines": exact_blk_lines,
        "exact_grapheme_level_lines": exact_gr_lines,
        "sec5_total_slots": tot_b5,
        "sec5_legible_blocks": len(all_legible_blocks),
        "sec5_lacuna_blocks": total_lacuna_blocks,
        "sec5_total_grapheme_slots": tot_g5,
        "sec5_legible_graphemes": tot_g5 - total_lacuna_glyphs,
        "sec5_lacuna_graphemes": total_lacuna_glyphs,
        "sec5_vs_sec3_block_match": matched_b,
        "sec5_vs_sec3_block_match_rate": round(matched_b / max(1, tot_b5), 4),
        "sec5_vs_sec3_grapheme_match": matched_g,
        "sec5_vs_sec3_grapheme_match_rate": round(matched_g / max(1, tot_g5), 4),
        "decimal_variants_mapped": {
            k: {"count": v, "unicode": DECIMAL_HOH_TO_UNICODE[k][0], "note": DECIMAL_HOH_TO_UNICODE[k][1]}
            for k, v in sorted(decimal_variant_counts.items())
        },
        "unmapped_hohhot_ids": dict(unmapped_hids),
        "discrepancies": discrepancies,
    }

    doc_record = {
        "doc_id": "Epitaph_for_Yelü_Han_Gaoshi",
        "ws_title": "Yelü (Han) Gao Shi Ling Gong Muzhi (Rona-Tas 2026)",
        "siglum": "Gao",
        "cwj_no": 20,
        "date_ce": 1078,
        "date_note": "post-1076 CE (approx. 1078-1079 CE; Rona-Tas 2026 Vol. 1 p. 2)",
        "dynasty": "Liao",
        "genre": "epitaph",
        "short_id": "Gaoshi_1078",
        "fidelity_tier": "vector_exact",
        "source_group": "ronatas_2026",
        "lines": lines_out,
        "blocks": all_legible_blocks,
        "n_lines": len(lines_out),
        "n_blocks": len(all_legible_blocks),
        "n_total_slots": tot_b5,
        "n_lacuna_blocks": total_lacuna_blocks,
        "n_graphemes": sum(len(b) for b in all_legible_blocks),
        "n_total_grapheme_slots": tot_g5,
        "verification_audit": audit,
    }
    return doc_record, audit


# ---------------------------------------------------------------------------
# 2. Wu & Janhunen (2010) Structured Block Index Inverter (Xiao Dilu & Yelu Xiangwen)
# ---------------------------------------------------------------------------
def _find_h_rules(page, dpi: int = 100) -> List[float]:
    import pymupdf as fitz

    pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    scale = 72.0 / dpi
    x0 = int(42 / scale)
    x1 = min(pix.width, int(342 / scale))
    band = arr[:, x0:x1]
    dark_frac = (band < 160).mean(axis=1)
    ys = np.where(dark_frac > 0.65)[0]
    if len(ys) == 0:
        return []
    rules = []
    grp = [ys[0]]
    for y in ys[1:]:
        if y - grp[-1] <= 3:
            grp.append(y)
        else:
            rules.append(float(np.mean(grp)) * scale)
            grp = [y]
    rules.append(float(np.mean(grp)) * scale)
    return rules


def _extract_ids_from_word(w) -> List[str]:
    x0, _, x1, _, raw = w[0], w[1], w[2], w[3], w[4]
    t = raw.strip(".,;:|[]()'`\"")
    t = (
        t.replace("O", "0").replace("o", "0")
        .replace("l", "1").replace("I", "1").replace("i", "1").replace("!", "1")
        .replace("S", "5").replace("s", "5").replace("B", "8")
    )
    if re.match(r"^\d{3}$", t) and int(t) <= 459:
        return [t]
    if x0 < 44.0 and re.match(r"^1\d{3}$", t) and int(t[1:]) <= 459:
        return [t[1:]]
    if re.match(r"^\d{3}1$", t) and int(t[:3]) <= 459 and ((x0 < 50 and x1 > 63) or (x0 > 68 and x1 > 88)):
        return [t[:3]]
    if re.match(r"^1\d{3}1$", t) and int(t[1:4]) <= 459:
        return [t[1:4]]
    if x0 < 50.0 and x1 > 75.0:
        m8 = re.match(r"^1?(\d{3})1?(\d{3})1?$", t)
        if m8 and int(m8.group(1)) <= 459 and int(m8.group(2)) <= 459:
            return [m8.group(1), m8.group(2)]
    return []


def _parse_coords_strict(tokens: List[str]) -> List[Tuple[str, int, int]]:
    s = " ".join(tokens)
    s = re.sub(r"(?<=[DX0-9-])([Ili])(?=[0-9-])", "1", s)
    s = re.sub(r"(?<=[DX0-9-])([Ili])\b", "1", s)
    s = re.sub(r"\b([Ili])(?=\d*-)", "1", s)
    s = re.sub(r"(?<=[0-9-])O(?=[0-9-])", "0", s)
    s = re.sub(r"(?<=[0-9-])O\b", "0", s)
    s = re.sub(r"\bCl(?=\d)", "D", s)
    s = re.sub(r"\bDl(?=\d)", "D1", s)
    s = re.sub(r"\bDJ(?=\d)", "D1", s)
    s = re.sub(r"\b0(?=[1-9]\d?-)", "D", s)
    s = re.sub(r"(?<=\d)[.~=](?=\d)", "-", s)
    raw_toks = s.split()
    merged = []
    i = 0
    while i < len(raw_toks):
        tk = raw_toks[i].strip(".,;:|[]")
        if tk in ("D", "X", "0", "O", "I", "1", "2", "3", "4", "5") and i + 1 < len(raw_toks) and re.match(
            r"^\d{1,2}-\d{1,2}$", raw_toks[i + 1].strip(".,;:|[]")
        ):
            nxt = raw_toks[i + 1].strip(".,;:|[]")
            if tk in ("D", "X"):
                merged.append(tk + nxt)
            elif tk in ("0", "O"):
                merged.append("D" + nxt)
            else:
                merged.append(tk.replace("I", "1") + nxt)
            i += 2
            continue
        merged.append(tk)
        i += 1

    coords: List[Tuple[str, int, int]] = []
    cur_doc: Optional[str] = None
    for tk in merged:
        tk = tk.strip(".,;:|[]")
        tk = re.sub(r"[Ili]", "1", tk)
        tk = re.sub(r"O", "0", tk)
        tk = tk.replace("S", "5").replace("B", "8")
        sub: List[Tuple[str, int, int]] = []
        if tk.count("-") == 2:
            m_all = re.match(r"^([DX0]?)(\d{1,2})-(\d+)-(\d{1,2})$", tk)
            if m_all:
                pref, l1, mid, b2 = m_all.groups()
                cand_doc = "X" if pref == "X" else ("D" if pref in ("D", "0") else (cur_doc or "D"))
                max_l = 51 if cand_doc == "D" else 48
                max_b = 30 if cand_doc == "D" else 47
                for sp in range(1, len(mid)):
                    b1_i, l2_i = int(mid[:sp]), int(mid[sp:])
                    if 1 <= b1_i <= max_b and int(l1) <= l2_i <= max_l:
                        sub = [(pref, int(l1), b1_i), ("", l2_i, int(b2))]
                        break
        else:
            m0 = re.match(r"^0(\d{1,2})-(\d{1,2})$", tk)
            if m0:
                sub = [("D", int(m0.group(1)), int(m0.group(2)))]
            else:
                m = re.match(r"^([DX]?)(\d{1,2})-(\d{1,2})$", tk)
                if m:
                    sub = [(m.group(1), int(m.group(2)), int(m.group(3)))]
        for pref, ln, bk in sub:
            if pref in ("D", "X"):
                cur_doc = pref
            elif cur_doc is None:
                cur_doc = "D"
            if cur_doc == "D" and 1 <= ln <= 51 and 1 <= bk <= 31:
                coords.append(("D", ln, bk))
            elif cur_doc == "X" and 1 <= ln <= 48 and 1 <= bk <= 48:
                coords.append(("X", ln, bk))
    return coords


def _norm_rom_tok(s: str) -> str:
    s = s.strip(".,;:|[]()'`\"°*")
    if not s.isupper():
        s = s.lower()
    tr = str.maketrans({
        "á": "a", "à": "a", "ä": "a", "â": "a", "é": "e", "è": "e", "ë": "e", "ê": "e",
        "í": "i", "ì": "i", "ï": "i", "î": "i", "ó": "o", "ò": "o", "ö": "o", "ô": "o",
        "ú": "u", "ù": "u", "ü": "u", "û": "u", "ñ": "n", "ń": "n", "š": "s", "č": "c", "ž": "z",
    })
    return s.translate(tr)


def extract_wj2010_epitaphs(
    wj_pdf: Path,
    wj_to_uc: Dict[str, str],
) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    import pymupdf as fitz

    wj = fitz.open(str(wj_pdf))
    entries = []
    for pno in range(273, 373):
        pg = wj[pno - 1]
        rules = _find_h_rules(pg, dpi=100)
        if len(rules) < 2:
            continue
        words = pg.get_text("words")
        for k in range(len(rules) - 1):
            yt, yb = rules[k], rules[k + 1]
            if yb - yt < 10.0:
                continue
            row_words = [w for w in words if yt - 1.5 <= 0.5 * (w[1] + w[3]) <= yb + 1.5]
            if not row_words:
                continue
            id_words = [w for w in row_words if 32.0 <= w[0] < 95.0]
            id_words.sort(key=lambda w: (w[1], w[0]))
            id_lines = []
            for w in id_words:
                if not id_lines or abs(w[1] - id_lines[-1]["y"]) > 5.0:
                    id_lines.append({"y": w[1], "ws": [w]})
                else:
                    id_lines[-1]["ws"].append(w)
            seq = []
            for il in id_lines:
                for w in sorted(il["ws"], key=lambda z: z[0]):
                    seq.extend(_extract_ids_from_word(w))
            c4_ws = sorted([w for w in row_words if 130.0 <= w[0] < 237.0], key=lambda z: (round(z[1] / 5), z[0]))
            rom_raw = " ".join(w[4] for w in c4_ws).strip()
            rom_raw = re.sub(r"^[|I1]\s+", "", rom_raw)
            rom_joined = re.sub(r"\s+", "", rom_raw).replace(",", ".").replace(";", ".")
            rom_toks = [t for t in re.split(r"[.:]+", rom_joined) if t] if rom_joined else []
            c6_ws = sorted([w for w in row_words if w[0] >= 256.5], key=lambda z: (round(z[1] / 5), z[0]))
            coords = _parse_coords_strict([w[4] for w in c6_ws])
            entries.append({
                "page": pno,
                "ids": seq,
                "rom": rom_raw,
                "rom_toks": rom_toks,
                "coords": coords,
                "tier": "exact_id_rom" if (len(seq) == len(rom_toks) and len(seq) > 0) else "needs_check",
            })

    # Empirical token->ID map from exact_id_rom rows ONLY
    rom_to_id_cnt: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for e in entries:
        if e["tier"] == "exact_id_rom":
            for wid, rt in zip(e["ids"], e["rom_toks"]):
                nt = _norm_rom_tok(rt)
                if nt:
                    rom_to_id_cnt[nt][wid] += 1

    # Robust monotonic page-anchor bounds [lo, hi] for slot 0
    raw_anchors = [(i, int(e["ids"][0])) for i, e in enumerate(entries) if e["tier"] == "exact_id_rom"]
    clean_anchors = {}
    for idx_a, (i, val) in enumerate(raw_anchors):
        win = [raw_anchors[j][1] for j in range(max(0, idx_a - 3), min(len(raw_anchors), idx_a + 4))]
        med = sorted(win)[len(win) // 2]
        if abs(val - med) <= 25:
            clean_anchors[i] = val

    n_ent = len(entries)
    lo_arr = [0] * n_ent
    hi_arr = [459] * n_ent
    cur_lo = 0
    for i in range(n_ent):
        if i in clean_anchors and clean_anchors[i] >= cur_lo:
            cur_lo = clean_anchors[i]
        lo_arr[i] = cur_lo
    cur_hi = 459
    for i in range(n_ent - 1, -1, -1):
        if i in clean_anchors and clean_anchors[i] <= cur_hi:
            cur_hi = clean_anchors[i]
        hi_arr[i] = cur_hi

    # Zero-guessing unambiguous lock for non-exact rows
    rec_unique = 0
    for i, e in enumerate(entries):
        if e["tier"] == "exact_id_rom":
            continue
        rt = e["rom_toks"]
        if not rt or len(rt) > 8:
            continue
        lo, hi = lo_arr[i], hi_arr[i]
        if lo > hi:
            lo, hi = 0, 459
        cand = []
        ok = True
        for j, tok in enumerate(rt):
            nt = _norm_rom_tok(tok)
            if re.match(r"^\d{3}$", nt) and int(nt) <= 459:
                if j == 0 and not (lo <= int(nt) <= hi):
                    ok = False
                    break
                cand.append(nt)
                continue
            if nt in ("x", "0", "o") and ("[" in tok or "]" in tok):
                cand.append("000")
                continue
            cnts = rom_to_id_cnt.get(nt, collections.Counter())
            sub = {w: c for w, c in cnts.items() if lo <= int(w) <= hi} if j == 0 else dict(cnts)
            if not sub:
                ok = False
                break
            tot = sum(sub.values())
            best_w, best_c = max(sub.items(), key=lambda kv: kv[1])
            if len(sub) == 1 and (best_c >= 2 or (j == 0 and lo == hi)):
                cand.append(best_w)
            elif best_c / tot >= 0.95 and best_c >= 3:
                cand.append(best_w)
            else:
                ov = [w for w in sub if w in e["ids"]]
                if len(ov) == 1:
                    cand.append(ov[0])
                else:
                    ok = False
                    break
        if ok and len(cand) == len(rt):
            it = iter(cand)
            if all(x in it for x in e["ids"]):
                e["ids"] = cand
                e["tier"] = "rom_unique_locked"
                rec_unique += 1

    verified = [e for e in entries if e["tier"] != "needs_check"]
    grid: Dict[str, Dict[Tuple[int, int], Dict[str, Any]]] = {"D": {}, "X": {}}
    col_keys: Dict[str, set] = {"D": set(), "X": set()}
    for e in verified:
        for doc_id, ln, bk in e["coords"]:
            k = (ln, bk)
            if k in grid[doc_id]:
                if grid[doc_id][k]["ids"] != e["ids"]:
                    col_keys[doc_id].add(k)
            else:
                grid[doc_id][k] = e
    for d in ("D", "X"):
        for k in col_keys[d]:
            grid[d].pop(k, None)

    # Cross-check against Ch.2 & Ch.3 prose Romanizations
    ch2_low = re.sub(r"\s+", " ", "\n".join(wj[p - 1].get_text("text") for p in range(51, 127)).lower())
    ch3_low = re.sub(r"\s+", " ", "\n".join(wj[p - 1].get_text("text") for p in range(136, 221)).lower())
    wj.close()

    def _ch_check(doc_g, ch_low):
        chk, mat = 0, 0
        for v in doc_g.values():
            rm = _norm_rom_tok(re.sub(r"\s+", "", v["rom"]))
            if len(rm) >= 3:
                chk += 1
                if rm in ch_low or (len(rm) >= 5 and rm[:5] in ch_low):
                    mat += 1
        return mat, chk

    md, cd = _ch_check(grid["D"], ch2_low)
    mx, cx = _ch_check(grid["X"], ch3_low)

    def _assemble_doc(
        key: str,
        doc_id: str,
        ws_title: str,
        siglum: str,
        cwj_no: int,
        date_ce: int,
        short_id: str,
        n_lines_pub: int,
        pub_blocks: int,
        pub_chars: int,
        ch_match: int,
        ch_checked: int,
    ) -> Dict[str, Any]:
        dg = grid[key]
        lines_out = []
        all_legible_blocks = []
        total_gap_slots = 0
        total_partial_lacuna_blocks = 0
        # Determine per-line max block index from recovered coordinates (never fabricate beyond observed max per line)
        for lno in range(1, n_lines_pub + 1):
            bks_in_line = sorted(bk for (ln, bk) in dg if ln == lno)
            if not bks_in_line:
                lines_out.append({
                    "line_no": lno,
                    "blocks": [],
                    "n_blocks": 0,
                    "n_graphemes": 0,
                    "n_lacunae": 1,
                    "n_total_slots": 1,
                    "tokens_with_gaps": ["□"],
                })
                total_gap_slots += 1
                continue
            max_bk = max(bks_in_line)
            line_blocks = []
            tokens_with_gaps = []
            line_lac = 0
            for bk in range(1, max_bk + 1):
                rec = dg.get((lno, bk))
                if rec is None:
                    tokens_with_gaps.append("□")
                    line_lac += 1
                    total_gap_slots += 1
                    continue
                uc_chars = []
                has_lac = False
                for wid in rec["ids"]:
                    if wid == "000" or wid not in wj_to_uc:
                        uc_chars.append("□")
                        has_lac = True
                    else:
                        uc_chars.append(wj_to_uc[wid])
                tokens_with_gaps.append("".join(uc_chars))
                if has_lac:
                    line_lac += 1
                    total_partial_lacuna_blocks += 1
                else:
                    line_blocks.append(uc_chars)
                    all_legible_blocks.append(uc_chars)
            lines_out.append({
                "line_no": lno,
                "blocks": line_blocks,
                "n_blocks": len(line_blocks),
                "n_graphemes": sum(len(b) for b in line_blocks),
                "n_lacunae": line_lac,
                "n_total_slots": max_bk,
                "tokens_with_gaps": tokens_with_gaps,
            })

        return {
            "doc_id": doc_id,
            "ws_title": ws_title,
            "siglum": siglum,
            "cwj_no": cwj_no,
            "date_ce": date_ce,
            "dynasty": "Liao",
            "genre": "epitaph",
            "short_id": short_id,
            "fidelity_tier": "ocr_index_verified",
            "source_group": "wu_janhunen_2010",
            "lines": lines_out,
            "blocks": all_legible_blocks,
            "n_lines": len(lines_out),
            "n_blocks": len(all_legible_blocks),
            "n_verified_index_slots": len(dg),
            "n_published_blocks": pub_blocks,
            "n_published_characters": pub_chars,
            "n_gap_barrier_slots": total_gap_slots,
            "n_partial_lacuna_blocks": total_partial_lacuna_blocks,
            "n_graphemes": sum(len(b) for b in all_legible_blocks),
            "verification_audit": {
                "source": "Wu Yingzhe & Juha Janhunen (2010), New Materials on the Khitan Small Script, Index pp. 273-372",
                "verified_slots": len(dg),
                "legible_complete_blocks": len(all_legible_blocks),
                "published_blocks": pub_blocks,
                "slot_recovery_rate": round(len(dg) / pub_blocks, 4),
                "legible_block_recovery_rate": round(len(all_legible_blocks) / pub_blocks, 4),
                "collisions_removed_to_gap": len(col_keys[key]),
                "prose_romanization_cross_check": f"{ch_match}/{ch_checked}",
                "prose_romanization_match_rate": round(ch_match / max(1, ch_checked), 4),
                "gap_policy": "All unverified, colliding, or missing Index positions emitted as explicit '□' gap barriers; zero guessed blocks.",
            },
        }

    dix_doc = _assemble_doc(
        "D", "Epitaph_for_Xiao_Dilu", "Xiao Dilu Fushi Muzhiming (Wu & Janhunen 2010)",
        "DiX", 33, 1114, "XiaoDilu_1114", 51, 1109, 2906, md, cd,
    )
    xiang_doc = _assemble_doc(
        "X", "Epitaph_for_Yelü_Xiangwen", "Yelü Xiangwen Muzhi (Wu & Janhunen 2010)",
        "Xiang", 34, 1091, "YeluXiangwen_1091", 48, 1611, 4041, mx, cx,
    )
    wj_stats = {
        "total_index_rows": len(entries),
        "exact_id_rom_rows": sum(1 for e in entries if e["tier"] == "exact_id_rom"),
        "rom_unique_locked_rows": rec_unique,
        "total_verified_rows": len(verified),
        "row_verification_rate": round(len(verified) / max(1, len(entries)), 4),
        "DiX": dix_doc["verification_audit"],
        "Xiang": xiang_doc["verification_audit"],
    }
    return dix_doc, xiang_doc, wj_stats


# ---------------------------------------------------------------------------
# 3. Scout Literature Additions (9 resolved + U+18C99 fix + 8 notes + 2023-2026 updates + full 454-entry Sec 19.1 crosswalk)
# ---------------------------------------------------------------------------
def build_scout_literature_additions(
    rt19: Dict[str, Dict[str, Any]],
    bm: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    # Build reverse Ch1985 -> Unicode and WJ2010 -> Unicode maps
    ch85_to_cp: Dict[str, str] = {}
    wj10_to_cp: Dict[str, str] = {}
    for cp_hex, row in bm.items():
        c85 = row.get("ch1985", "").strip()
        if c85.isdigit():
            ch85_to_cp[c85.zfill(3)] = "U+" + cp_hex
        w10 = row.get("wj2010", "").strip()
        if w10.isdigit():
            wj10_to_cp[w10.zfill(3)] = "U+" + cp_hex

    # 9 newly resolved signs from the 40-sign unresolved queue in frontier_67.csv
    newly_resolved_from_40 = [
        {
            "codepoint": "U+18C69", "char": "𘱩", "tokens_wikisource8": 4,
            "ch1985": "343", "wj2010": "343", "ronatas2026_id": "343",
            "category": "phonogram_proposal_allograph",
            "proposal": "uid~ud",
            "allograph_of": "U+18C68 (342 WINE / *uid~ud) & 343.1",
            "semantic_gloss": "diligent, incorruptible (Confucian virtue 勤)",
            "phonology": {
                "syllable_type": "VC", "onset": None, "nucleus": "ui", "coda": "d",
                "primary_vowel": "u", "harmony_3way": "back_ou", "harmony_2way": "back",
            },
            "source": "Tamirilaga (2025), Mongolian Studies 49(622), pp. 92-106 (table p. 104); DOI: 10.22353/ms20254907",
            "status": "published_proposal_unvalidated",
        },
        {
            "codepoint": "U+18CB8", "char": "𘲸", "tokens_wikisource8": 2,
            "ch1985": "157", "wj2010": "157", "ronatas2026_id": "157",
            "category": "phonogram_proposal",
            "proposal": "l3",
            "allograph_of": "liquid series with 149 <l2> and 158 <l4>",
            "semantic_gloss": None,
            "phonology": {
                "syllable_type": "C", "onset": "l", "nucleus": None, "coda": None,
                "primary_vowel": None, "harmony_3way": None, "harmony_2way": None,
            },
            "source": "Rona-Tas (2026) Vol. 1, Sec. 10.9.9.1, p. 488 (note: left as '157, n.i.' in Vol. 2 Sec. 19.1 p. 806; 26x in CWJ)",
            "status": "published_proposal_unvalidated",
        },
        {
            "codepoint": "U+18C14", "char": "𘰔", "tokens_wikisource8": 1,
            "ch1985": "221", "wj2010": "221", "ronatas2026_id": "221",
            "category": "phonogram_allograph_undotted_pair",
            "proposal": "ñ",
            "allograph_of": "U+18C15 (222 <ñ>, dotted counterpart; 6x in CWJ)",
            "semantic_gloss": None,
            "phonology": {
                "syllable_type": "C", "onset": "ñ", "nucleus": None, "coda": None,
                "primary_vowel": None, "harmony_3way": None, "harmony_2way": None,
            },
            "source": "Rona-Tas (2026) Vol. 1, pp. 35, 48, 308, 336 (221-an-abu-as = ñ-an-abu-as; pu-shi-221)",
            "status": "published_proposal_unvalidated",
        },
        {
            "codepoint": "U+18CD2", "char": "𘳒", "tokens_wikisource8": 1,
            "ch1985": "278", "wj2010": "278", "ronatas2026_id": "278",
            "category": "logogram_ligature_variant",
            "proposal": "LUCK4",
            "allograph_of": "275 LUCK / U+18CD1 (277 qudug ligature family); NOT an independent phonetic sign",
            "semantic_gloss": "LUCK / qudug graphic variant",
            "phonology": {
                "syllable_type": None, "onset": None, "nucleus": None, "coda": None,
                "primary_vowel": None, "harmony_3way": None, "harmony_2way": None,
            },
            "source": "Rona-Tas (2026) Vol. 1, Sec. 8.8.11, p. 338 ('(278) LUCK4 = 275', 0x in CWJ Sec. 8.8.12 p. 342)",
            "status": "logograph_variant_not_independent_phonetic",
        },
        {
            "codepoint": "U+18BBA", "char": "𘮺", "tokens_wikisource8": 5,
            "ch1985": None, "wj2010": "406", "ch2010": "407", "ronatas2026_id": None,
            "category": "phonogram_proposal_undotted_pair",
            "proposal": "tumx",
            "allograph_of": "non-dotted counterpart of WJ2010 312 tum (caution: Rona-Tas 2026 reads 312 as lu3)",
            "semantic_gloss": "ten thousand? (per WJ2010 p. 47)",
            "phonology": {
                "syllable_type": "CVC", "onset": "t", "nucleus": "u", "coda": "m",
                "primary_vowel": "u", "harmony_3way": "back_ou", "harmony_2way": "back",
            },
            "source": "Wu & Janhunen (2010), pp. 47, 271; BabelStone KSS_Mappings p. 19 (unmatched in EXP08 because ch1985=None)",
            "status": "published_proposal_competing_base_reading",
        },
        {
            "codepoint": "U+18BB9", "char": "𘮹", "tokens_wikisource8": 2,
            "ch1985": None, "wj2010": "405", "ch2010": "406", "ronatas2026_id": "316.2",
            "category": "logogram_variant",
            "proposal": "COMPOSE3 / COMPOSE2",
            "allograph_of": "308 COMPOSE / WJ2010 310 (semantic logograph variant; do not assign phonetic reading)",
            "semantic_gloss": "COMPOSE",
            "phonology": {
                "syllable_type": None, "onset": None, "nucleus": None, "coda": None,
                "primary_vowel": None, "harmony_3way": None, "harmony_2way": None,
            },
            "source": "Wu & Janhunen (2010), pp. 47, 271; Rona-Tas (2026) Vol. 1 p. 338 ('(308) COMPOSE = 405 COMPOSE')",
            "status": "semantic_gloss_only",
        },
        {
            "codepoint": "U+18BD8", "char": "𘯘", "tokens_wikisource8": 2,
            "ch1985": None, "wj2010": "451", "ronatas2026_id": "165.1",
            "category": "phonogram_allograph",
            "proposal": "gu2",
            "allograph_of": "U+18BD6 (165 <gu>, confirmed homoglyph in both WJ2010 & CWJ/RT2026; 11x in CWJ)",
            "semantic_gloss": None,
            "phonology": {
                "syllable_type": "CV", "onset": "g", "nucleus": "u", "coda": None,
                "primary_vowel": "u", "harmony_3way": "back_ou", "harmony_2way": "back",
            },
            "source": "Wu & Janhunen (2010), pp. 47, 272; Rona-Tas (2026) Vol. 1 p. 316 & Vol. 2 p. 806 (165.1 gu2)",
            "status": "published_proposal_unvalidated",
        },
        {
            "codepoint": "U+18BF3", "char": "𘯳", "tokens_wikisource8": 2,
            "ch1985": None, "wj2010": "431", "ch2010": "432", "ronatas2026_id": "183.1",
            "category": "phonogram_dotted_masc_variant",
            "proposal": "car° / calo",
            "allograph_of": "dotted masculine counterpart of 183 (<car> in WJ2010/CWJ; <cal> in Kara 2021 / Rona-Tas 2026)",
            "semantic_gloss": None,
            "phonology": {
                "syllable_type": "CVC", "onset": "c", "nucleus": "a", "coda": "l",
                "primary_vowel": "a", "harmony_3way": "back_a", "harmony_2way": "back",
                "is_dotted_masc": True,
            },
            "source": "Wu & Janhunen (2010), pp. 46, 271 (car°); Rona-Tas (2026) Vol. 1 p. 317 & Vol. 2 p. 806 (183.1 calo)",
            "status": "published_proposal_unvalidated",
        },
        {
            "codepoint": "U+18CCB", "char": "𘳋", "tokens_wikisource8": 1,
            "ch1985": None, "wj2010": "449", "ch2010": "449", "ronatas2026_id": "211.2",
            "category": "logogram_numeral",
            "proposal": "EIGHTY / nai2",
            "allograph_of": "numeral 80 (Rona-Tas 211.2 <nai2> '?eighty?')",
            "semantic_gloss": "EIGHTY",
            "phonology": {
                "syllable_type": "CV", "onset": "n", "nucleus": "ai", "coda": None,
                "primary_vowel": "a", "harmony_3way": "back_a", "harmony_2way": "back",
            },
            "source": "Wu & Janhunen (2010), pp. 46, 272 (EIGHTY); Rona-Tas (2026) Vol. 1 p. 317 & Vol. 2 p. 807 fn. 23 (211.2 nai2)",
            "status": "semantic_numeral_and_proposal",
        },
    ]

    parser_bugs_identified = [
        {
            "codepoint": "U+18C99", "char": "𘲙", "tokens_wikisource8": 1,
            "bug_in": "data/processed/kane2009_lexicon.json",
            "erroneous_value": "ch1985=['4']",
            "verified_value": "ch1985='附4' (Appendix 4, N4725R No. 411)",
            "source": "BabelStone KSS_Mappings.pdf p. 42",
            "impact": "Do NOT conflate U+18C99 with Hohhot 004 <siu> (U+18B03)! U+18C99 remains undeciphered.",
        }
    ]

    contextual_and_variant_notes_remaining = [
        {
            "codepoint": "U+18C1B", "hohhot": "227", "cwj_freq": 215, "tokens_wikisource8": 16,
            "note": "Single most frequent undeciphered glyph in entire CWJ corpus (215x total; 155x standalone). Attested in Gao L26 (227 dai-ri5), Xiang 5-1, Wu 14-17, Zhong 10; no phonetic reading or CWJ gloss.",
            "source": "Rona-Tas (2026) Vol. 1 pp. 96, 110, 112, 279, 341, 343",
        },
        {
            "codepoint": "U+18BB4", "hohhot": "307", "cwj_freq": 110, "tokens_wikisource8": 12,
            "note": "307-y (62x in CWJ) appears to function as a sentence-closing assertion particle/predicate (also 307-hu, 307-y-hu). No phonetic value or Chinese gloss.",
            "source": "Rona-Tas (2026) Vol. 1 pp. 50, 54, 98, 280, 342-343; Vol. 2 p. 751",
        },
        {
            "codepoint": "U+18BAC", "hohhot": "299", "cwj_freq": 50, "tokens_wikisource8": 8,
            "note": "ci-299 (20x in CWJ, incl. Gao L19) glossed 'first, legal wife' (先配 xian pei, CWJ 407); personal name S-299 in Gao L12. Phonetic value unknown.",
            "source": "Rona-Tas (2026) Vol. 1 pp. 61-62, 87-88, 342",
        },
        {
            "codepoint": "U+18B9C", "hohhot": "284", "cwj_freq": 37, "tokens_wikisource8": 6,
            "note": "284-du3 in 284-du3 när-i ui = 'Imperial Daily Agenda' (Gao L2, Hu 13-1); likely refers to Emperor/imperial. Phonetic value unknown.",
            "source": "Rona-Tas (2026) Vol. 1 pp. 24, 28, 96, 342; Vol. 2 p. 757",
        },
        {
            "codepoint": "U+18C20", "hohhot": "232", "cwj_freq": 77, "tokens_wikisource8": 6,
            "note": "232-y o-oi2 (Gao L16, L21) glossed 'was awarded / received' (领授 ling shou); also 232-i. Phonetic value unknown.",
            "source": "Rona-Tas (2026) Vol. 1 pp. 77, 79, 93, 96, 279, 341; Vol. 2 pp. 633, 755",
        },
        {
            "codepoint": "U+18B47", "hohhot": "055", "cwj_freq": 25, "tokens_wikisource8": 6,
            "note": "Qiu Qinglian (2025) proves 055 is a distinct primitive glyph and NOT a graphic variant of 110 or 350 (whereas 110 and 350 ARE variants of each other).",
            "source": "Qiu Qinglian (2025), Mongolian Studies 49(622), pp. 136-152 (conclusion p. 150); DOI: 10.22353/ms20254911",
        },
        {
            "codepoint": "U+18B5F", "hohhot": "077", "cwj_freq": 77, "tokens_wikisource8": 2,
            "note": "Listed as <ii> in CI-syllable table (Vol. 1 p. 327) and queried as a possible dotted variant of 076 <or> (Vol. 2 p. 804 fn. 8; Vol. 1 p. 328). Earlier read ii in qi-ii-ñ (now te-li2-ñ).",
            "source": "Rona-Tas (2026) Vol. 1 pp. 259, 327-328; Vol. 2 p. 804 fn. 8",
        },
        {
            "codepoint": "U+18C9B", "hohhot": "132", "cwj_freq": 13, "tokens_wikisource8": 2,
            "note": "Grouped as a rare graphic counterpart of 133 <m> (1,205x in CWJ), still without confirmed reading in Sec. 19.1.",
            "source": "Rona-Tas (2026) Vol. 1 pp. 312, 336, 340",
        },
    ]

    recent_2023_2025_literature_updates = {
        "peng_daruhan_2023": {
            "citation": "Peng Daruhan (2023), On Some Glyphs of Khitan Small Script, Acta Orientalia Hung. 76(4), 647-663",
            "proposals": [
                {"hohhot": "066", "unicode": ch85_to_cp.get("066"), "reading": "e", "page": 659},
                {"hohhot": "160", "unicode": ch85_to_cp.get("160"), "reading": "pæt/pa", "page": 659},
                {"hohhot": "164", "unicode": ch85_to_cp.get("164"), "reading": "yos", "page": 659},
                {"hohhot": "198", "unicode": ch85_to_cp.get("198"), "reading": "hiu", "page": 660},
                {"hohhot": "198.1", "unicode": None, "reading": "hiu", "page": 660},
                {"hohhot": "282", "unicode": ch85_to_cp.get("282"), "reading": "ku", "page": 660},
                {"hohhot": "320", "unicode": ch85_to_cp.get("320"), "reading": "bul (Rona-Tas 2026: pu2)", "page": 660},
                {"hohhot": "336.1", "unicode": None, "reading": "po/pau", "page": 660},
                {"hohhot": "339.1", "unicode": None, "reading": "k~ek", "page": 660},
            ],
        },
        "bai_yuanming_2025": {
            "citation": "Bai Yuanming (2025), A Study on Newly Identified Glyphs and Phonetic Values in Khitan Small Script, Mongolian Studies 49(622), 64-72 (DOI: 10.22353/ms20254905)",
            "proposals": [
                {"hohhot": "024", "unicode": ch85_to_cp.get("024"), "reading": "du", "page": 69, "note": "33x in CWJ; alternates with 237 <du> in Jiedushi & Dujian in Lin (Yelu Yugulin Taishi)"},
                {"hohhot": "188", "unicode": ch85_to_cp.get("188"), "reading": "tʃʰ~tʃ", "page": 70, "note": "Phonetic value of logograph SMALL (188-qó = tʃegu/tʃugu, cf. Mong. jiyaxan/jiyal)"},
            ],
        },
        "tamirilaga_2025": {
            "citation": "Tamirilaga (2025), A Study of the Form and Phonetic Reconstruction of Khitan Small Script Glyph No. 342, Mongolian Studies 49(622), 92-106 (DOI: 10.22353/ms20254907)",
            "proposals": [
                {"hohhot": "342", "unicode": ch85_to_cp.get("342"), "reading": "uid~ud", "page": 104, "note": "Competing phonetic reading for WINE; allograph with 343 & 343.1; meaning 'diligent/incorruptible' (勤)"},
                {"hohhot": "343", "unicode": ch85_to_cp.get("343"), "reading": "uid~ud", "page": 104, "note": "Allograph of 342"},
                {"hohhot": "343.1", "unicode": None, "reading": "uid~ud", "page": 104, "note": "Allograph of 342"},
                {"hohhot": "335", "unicode": ch85_to_cp.get("335"), "reading": "ah~ha, ak~ka", "page": 104, "note": "Re-analysis of 335 (Rona-Tas: ia)"},
            ],
        },
        "qiu_qinglian_2025": {
            "citation": "Qiu Qinglian (2025), Differentiation of Several Glyph Forms in Khitan Small Script and Related Studies, Mongolian Studies 49(622), 136-152 (DOI: 10.22353/ms20254911)",
            "findings": [
                {"hohhot_group": ["055", "110", "350"], "page": 150, "note": "055 is distinct primitive glyph; 110 and 350 (d2) are graphic variants of each other; 350-u-ji / 350-bir / 350-b-ir2 function as attributive verbs after negation es."},
            ],
        },
    }

    # Complete 454-entry Rona-Tas Sec. 19.1 <-> Unicode crosswalk
    sec19_1_crosswalk = []
    for hid, rec in sorted(rt19.items()):
        uc = ch85_to_cp.get(hid)
        if uc is None and hid in DECIMAL_HOH_TO_UNICODE:
            uc = DECIMAL_HOH_TO_UNICODE[hid][0]
        sec19_1_crosswalk.append({
            "hohhot_id": hid,
            "unicode": uc,
            "pua_ronatas": rec["pua"],
            "reading_raw": rec["reading_raw"],
            "reading_clean": rec["reading_clean"],
            "book_page": rec["book_page"],
        })

    return {
        "schema_version": "1.0",
        "description": "Scout Phase 3 literature additions: 9 newly resolved signs from the 40-sign unresolved queue, U+18C99 parser fix, contextual/variant notes, 2023-2025 journal updates, and complete Rona-Tas (2026) Sec. 19.1 <-> Unicode crosswalk.",
        "summary": {
            "newly_resolved_from_40_queue": len(newly_resolved_from_40),
            "newly_resolved_tokens_wikisource8": sum(x["tokens_wikisource8"] for x in newly_resolved_from_40),
            "remaining_unresolved_of_40_queue": 40 - len(newly_resolved_from_40),
            "parser_bugs_identified": len(parser_bugs_identified),
            "contextual_notes_remaining": len(contextual_and_variant_notes_remaining),
            "ronatas_sec19_1_total_entries": len(sec19_1_crosswalk),
            "ronatas_sec19_1_unicode_mapped": sum(1 for x in sec19_1_crosswalk if x["unicode"]),
        },
        "newly_resolved_from_40_queue": newly_resolved_from_40,
        "parser_bugs_identified": parser_bugs_identified,
        "contextual_and_variant_notes_remaining": contextual_and_variant_notes_remaining,
        "recent_2023_2025_literature_updates": recent_2023_2025_literature_updates,
        "ronatas_2026_sec19_1_crosswalk": sec19_1_crosswalk,
    }


# ---------------------------------------------------------------------------
# 4. Gao Shi Gold Reference (Structured Anchors ONLY — for Phase 5 Reader Validation)
# ---------------------------------------------------------------------------
def build_gaoshi_gold_reference() -> Dict[str, Any]:
    """Structured scholarly anchor table (NO verbatim copyrighted book dump) from
    Rona-Tas (2026) Vol. 1 Sec. 6 (pp. 291-295) & Vol. 2 Sec. 20 (pp. 831-850)."""
    lines_anchors = [
        {"line_no": 1, "section": "opening_title", "key_entities": ["Great Liao Central Khitan State", "Sin (Qin) wang Tent", "Chief of Secretarial Council (zhong shu ling)", "Country Duke of Hai (hai guo gong wang)"], "date_ce": None},
        {"line_no": 2, "section": "author_colophon", "key_entities": ["P-ul-uh-ñ Grand Preceptor (taishi)", "Imperial Horizontal Junior Tent", "Bureau of Seals and Tallies (dor p-ai-sï)", "Y-ar-ud G-u-uh", "Imperial Daily Agenda (284-du3 när-i ui)"], "date_ce": None},
        {"line_no": 3, "section": "genealogy_ancestors", "key_entities": ["Han Zhigu (T-ir-uh-úr Bu Jel Ling)", "Han Kuangsi (Sin/Qin wang, 917-982)", "wife Eu-uh-ñ-i Mo Sa", "wife Eu-uh-ñ-i Nas-en-eñ"], "date_ce": None},
        {"line_no": 4, "section": "genealogy_8_sons_1", "key_entities": ["eight children (8 sons of Han Kuangsi)", "1st son Han Deyuan (Y-ie-ên-ñ S-ó-su-hu, s-iang g-ung, d.978)", "three wives (Cau Ge, Eu-uh-ñ-i Oh-o, L-an-288 of Maternal Uncles)"], "date_ce": None},
        {"line_no": 5, "section": "genealogy_8_sons_2_3_4", "key_entities": ["2nd son Han Deqing (Cu-ung-ung, si tu)", "3rd son Han Dezhang (Pu-ie-ên, si tu)", "4th son Han Derang/Dechang/Yelü Longyun (H-ing-iñ Yau Ge)"], "date_ce": None},
        {"line_no": 6, "section": "genealogy_8_sons_4_5", "key_entities": ["Great Prime Minister (dai chengxiang) Great Wang (dai wang)", "adopted heir Ar-l-o (sh-a-ri)", "5th son Han Dewei (Pu-ul-ñ, zhao tao of Great Han clan, 942-996)"], "date_ce": None},
        {"line_no": 7, "section": "genealogy_8_sons_5_6_7", "key_entities": ["6th son Han Dechong (Qa-a Hu-a, hu bu Minister of Revenues)", "7th son Han Dening/Deyong (Sa-am-ñ D-ing G-e, s-iang g-ung)", "wife Ar-l of Maternal Uncles"], "date_ce": None},
        {"line_no": 8, "section": "genealogy_7_ancestors_summary", "key_entities": ["S-un-ñ T-il-uh Minister (ja-ri-qó) adopted heir", "seven clan ancestors' deeds recorded (us-g p-a-ad ci-ci 307-y)"], "date_ce": None},
        {"line_no": 9, "section": "genealogy_8th_son_dechang", "key_entities": ["8th son Han Dechang (Pu-G-e, si tu, d.983)", "wife Eu-uh-ñ-i Iu-uh-ñ", "1st son Guosan (Go S-a-am, l-iu-ñ Vicegerent, ja-ri-qó Minister)", "two wives (Xe-l-ñ of Maternal Uncles Junior Father-in-law)"], "date_ce": None},
        {"line_no": 10, "section": "genealogy_guosan_children_1_2", "key_entities": ["T-il-én imperial son-in-law (pu-ma)", "four children", "1st Pu-ung H-ia Nu (s-iang g-ung)", "wife Ar-l (daughter of T-en2-un3 princess)", "T-ang-ur2 Grand Preceptor", "2nd Ci-am-qó general (s-iang g-ün)"], "date_ce": None},
        {"line_no": 11, "section": "genealogy_guosan_children_2_3", "key_entities": ["wife 178.2-ol-qú lady", "Maternal Uncles Ñ-ar-qó-ñ general", "adopted heir Ong Hia N-u", "3rd son T-ad-ar general", "wife Ñ-mú-qó-ñ of Ilbici Tent"], "date_ce": None},
        {"line_no": 12, "section": "genealogy_guosan_children_4_summary", "key_entities": ["S-299 Grand Preceptor", "4th Eu-úr-bun (sh-a-rí)", "2nd wife G-ui Ge p-üe-z-iú (daughter of Har-hu s-iang g-ung)", "four women, two Ling princes"], "date_ce": None},
        {"line_no": 13, "section": "gaoshi_birth_1015", "key_entities": ["Kaitai (HEAVEN ñ-l-û-er) year 4, Blue Hare year, month 6 day 2 (= 1015-06-02)", "childhood name G-au Sh-ib (Gaoshi 高十)", "Zhongxi (HEAVEN ú-dû-l-ha-a-ar) year 8 (1039), Yellow Hare year"], "date_ce": 1015},
        {"line_no": 14, "section": "career_1039_1044", "key_entities": ["age 24 (1039)", "Bureau of Seals and Tallies (dor p-ai-sï-en sh-a-rí)", "Zhongxi year 10 (1041)", "year 11 (1042) head of Night & Day guards + Junior General (s-iau s-iang g-ün)", "year 13 (1044)"], "date_ce": 1039},
        {"line_no": 15, "section": "career_1044", "key_entities": ["deputy Palace Commander (pu-u gongshi) of S-i-hing Ordu", "L-i-in g-ui-ñ Ordu army", "A-ha-al Ordu", "Great General (da3-ai s-iang-g-ün)"], "date_ce": 1044},
        {"line_no": 16, "section": "career_1049_1051", "key_entities": ["Zhongxi year 17 (1049) H-i-ing sh-ng Ordu commander", "year 18 (1050) Commander (hu2-u) of townships (em2-s-en m-ri-g-s)", "returned to Ku-ung-úr (1051)"], "date_ce": 1049},
        {"line_no": 17, "section": "career_1051_uprising", "key_entities": ["Field Marshal (s-eng-un) of Four Tribal Groups", "crushed uprising of western cities", "Right Wing Marshal (b-ra-a-an u-ur)"], "date_ce": 1051},
        {"line_no": 18, "section": "career_1054_1055", "key_entities": ["South Capital infantry commander", "Zhongxi year 22 (1054) Governor General (t-qó sh-i) of Haibei (Xe-ri-pu2)", "Qingning (HEAVEN as-ar) year 1 (1055)"], "date_ce": 1054},
        {"line_no": 19, "section": "career_1055_1059", "key_entities": ["Emperor Xingzong burial (1055)", "Qingning year 1 Blue Goat year (1055) Emperor Daozong enthronement", "Haibei t-qó sh-i re-conferred", "year 4 (1059)"], "date_ce": 1055},
        {"line_no": 20, "section": "career_1059_1063", "key_entities": ["South Capital infantry (tele g-ing b-u g-ün)", "Qingning year 6 (1061) Lu region t-qó-shi", "year 7 (1062) U-g-ul T-il-t tribes s-eng-un", "year 8 (1063) Grand General + SW Punitive Officer (jau tau shi)"], "date_ce": 1061},
        {"line_no": 21, "section": "career_1063_1065", "key_entities": ["Five Divisions (tau-un u-ur)", "Minister of Works (g-ung b-u ca-ang sh-iú)", "U-hu-ul D-il-t tribes", "year 10 (1065) Minggad (Ming-eu-ud) Ao-yan tribal union"], "date_ce": 1065},
        {"line_no": 22, "section": "career_1065_1066", "key_entities": ["fought hostile T-ul û-én Ar-b", "Minister of Revenue (xu-u b-u ca-ang sh-iú)", "Xianyong (HEAVEN t-ud) year 1 Yellow Snake year (1066)", "Shenzhou t-qó sh-i"], "date_ce": 1066},
        {"line_no": 23, "section": "career_1066_1067", "key_entities": ["Secretarial Council commander", "Ling t-qó sh-i", "Xianyong year 2 (1067) Dragon-Tiger Army (l-iúng xu g-ün sh-ang s-iang g-ün)", "East Capital Controller General (om-ur g-ing tu-ung p-a-an)", "SW Punitive Officer"], "date_ce": 1067},
        {"line_no": 24, "section": "career_1069_1072", "key_entities": ["Xianyong year 4 (1069) Bureau of Military Affairs + Grand Councillor (shi xiang)", "South Capital Army Commander", "year 5 (1070) joint office management", "year 7 (1072)"], "date_ce": 1069},
        {"line_no": 25, "section": "career_1072_1076", "key_entities": ["East Capital Controller General (om-ur g-ing-en tu-ung p-a-an)", "Dakang year 1 Blue Hare year (1075) Minister (ja-ri-qó) of South Palace", "double merit diplomas", "Dakang year 2 (1076) winter"], "date_ce": 1075},
        {"line_no": 26, "section": "career_1076_end", "key_entities": ["Imperial order (k-em2)", "ministerial appointment (ja-ri-qó-on i-ri-de-i-hu)", "Inner Chamberlain (shï ju-ung)", "Prefecture of Fengsheng (p-ung sh-ng); text ends abruptly"], "date_ce": 1076},
    ]

    han_dechang_genealogy = {
        "source": "Peng Daruhan in Rona-Tas (2026) Vol. 2, Sec. 20 (pp. 831-850)",
        "inscription_title": "Epitaph of Han Dechang (韓德昌墓誌銘)",
        "date_ce": 983,
        "length": "27 lines, ~645 Chinese characters (~62 damaged)",
        "relationship_to_gaoshi": "Genealogically related Chinese epitaph of Han Dechang (Gaoshi's grandfather, 8th son of Han Kuangsi) — NOT a literal bilingual translation, but independent Chinese confirmation of Han clan lineage, names, and titles.",
        "verified_person_anchors": [
            {"chinese_name": "韓知古 Han Zhigu", "role": "Grandfather of Dechang / Great-great-grandfather of Gaoshi", "khitan_gaoshi_ref": "T-ir-uh-úr Bu Jel Ling (L3)", "titles_chinese": "Zhangwujun Jiedushi, Taishi, Zhengshiling"},
            {"chinese_name": "韓匡嗣 Han Kuangsi", "role": "Father of Dechang / Great-grandfather of Gaoshi (917-982)", "khitan_gaoshi_ref": "Sin/Qin wang (L3)", "titles_chinese": "Jinchangjun Jiedushi, Zhengshiling, Shangfu, Qinwang"},
            {"chinese_name": "韓德源 Han Deyuan", "role": "1st son of Kuangsi (d. 978)", "khitan_gaoshi_ref": "Y-ie-ên-ñ S-ó-su-hu (L4)", "titles_chinese": "Liaozhou Taiwei"},
            {"chinese_name": "韓德讓 Han Derang (Yelü Longyun)", "role": "4th son of Kuangsi (940-1011)", "khitan_gaoshi_ref": "H-ing-iñ Yau Ge (L5-6)", "titles_chinese": "Shumishi, Taishi, Shizhong"},
            {"chinese_name": "韓德威 Han Dewei", "role": "5th son of Kuangsi (942-996)", "khitan_gaoshi_ref": "Pu-ul-ñ (L6)", "titles_chinese": "Zhaotao Taishi"},
            {"chinese_name": "韓德崇 Han Dechong", "role": "6th son of Kuangsi", "khitan_gaoshi_ref": "Qa-a Hu-a (L7)", "titles_chinese": "Hubu Taiwei"},
            {"chinese_name": "韓德昌 Han Dechang", "role": "8th son of Kuangsi (d. 983 at age 29)", "khitan_gaoshi_ref": "Pu-G-e si tu (L9)", "titles_chinese": "Lulongjun Jieyuanshi, Sikong, Yushi Dafu"},
            {"chinese_name": "郭三 Guo San", "role": "1st son of Dechang / Father of Gaoshi", "khitan_gaoshi_ref": "Go S-a-am l-iu-ñ ja-ri-qó (L9)", "titles_chinese": "Son of Dechang & Lady Xiao of Lanling"},
        ],
    }

    return {
        "schema_version": "1.0",
        "description": "Structured scholarly reference anchors for blind_test_v2 (Epitaph of Yelü Han Gaoshi, ~1078 CE) and related Chinese epitaph of Han Dechang (983 CE), strictly for Phase 5 Reader validation.",
        "source_gaoshi": "Rona-Tas (2026) Vol. 1, Sec. 6 (pp. 291-295)",
        "gaoshi_line_anchors": lines_anchors,
        "han_dechang_chinese_genealogy": han_dechang_genealogy,
    }


# ---------------------------------------------------------------------------
# 5. Frontier Analysis & Publication Plot
# ---------------------------------------------------------------------------
def run_frontier_analysis_and_plot(
    corpus_v3: Dict[str, Any],
    splits_v2: Dict[str, Any],
    scout_additions: Dict[str, Any],
    kane_lex: Dict[str, Any],
    out_dir: Path,
) -> Dict[str, Any]:
    docs = corpus_v3["documents"]
    ws8_ids = splits_v2["explore_v2_vector"]["docs"]
    exp_full_ids = splits_v2["explore_v2_full"]["docs"]
    blind_v2_ids = splits_v2["blind_test_v2"]["docs"]
    all_ids = list(docs.keys())

    def count_in_docs(doc_list: List[str]) -> collections.Counter:
        c: collections.Counter = collections.Counter()
        for did in doc_list:
            for blk in docs[did]["blocks"]:
                c.update(blk)
        return c

    c_ws8 = count_in_docs(ws8_ids)
    c_exp_full = count_in_docs(exp_full_ids)
    c_blind_v2 = count_in_docs(blind_v2_ids)
    c_all = count_in_docs(all_ids)

    # Identify the exact 67 Kane-undeciphered signs observed in ws8
    kane_undec_ws8 = sorted(
        [g for g, cnt in c_ws8.items() if kane_lex.get(g, {}).get("category") == "undeciphered"],
        key=lambda g: (-c_ws8[g], ord(g)),
    )
    scout_resolved_cps = {x["codepoint"] for x in scout_additions["newly_resolved_from_40_queue"]}

    rows = []
    for g in kane_undec_ws8:
        cp = char_to_cp(g)
        if cp in EXP08_PROPOSED_CPS:
            tier = "exp08_proposal"
        elif cp in LIGATURE_COMPONENT_CPS:
            tier = "ligature_component"
        elif cp in scout_resolved_cps:
            tier = "scout_phase3_resolved"
        else:
            tier = "still_unresolved_31"
        rows.append({
            "codepoint": cp,
            "char": g,
            "tier": tier,
            "kane_no": kane_lex.get(g, {}).get("kane_no"),
            "ch1985": kane_lex.get(g, {}).get("ch1985"),
            "wj2010": kane_lex.get(g, {}).get("wj2010"),
            "tokens_ws8": c_ws8[g],
            "tokens_explore_v2_full": c_exp_full[g],
            "tokens_blind_v2_gaoshi": c_blind_v2[g],
            "tokens_total_v3": c_all[g],
        })

    # Also find any NEW Kane-undeciphered signs appearing in explore_v2_full or blind_v2 not in ws8
    new_undec_outside_ws8 = sorted(
        [
            {
                "codepoint": char_to_cp(g),
                "char": g,
                "tokens_explore_v2_full": c_exp_full[g],
                "tokens_blind_v2_gaoshi": c_blind_v2[g],
                "tokens_total_v3": c_all[g],
            }
            for g in c_all
            if g not in c_ws8 and kane_lex.get(g, {}).get("category", "undeciphered") == "undeciphered"
        ],
        key=lambda x: -x["tokens_total_v3"],
    )

    def wall_stats(subset_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "n_signs": len(subset_rows),
            "ws8_ge5": sum(1 for r in subset_rows if r["tokens_ws8"] >= 5),
            "ws8_ge10": sum(1 for r in subset_rows if r["tokens_ws8"] >= 10),
            "explore_v2_full_ge5": sum(1 for r in subset_rows if r["tokens_explore_v2_full"] >= 5),
            "explore_v2_full_ge10": sum(1 for r in subset_rows if r["tokens_explore_v2_full"] >= 10),
            "total_v3_ge5": sum(1 for r in subset_rows if r["tokens_total_v3"] >= 5),
            "total_v3_ge10": sum(1 for r in subset_rows if r["tokens_total_v3"] >= 10),
            "blind_v2_attested": sum(1 for r in subset_rows if r["tokens_blind_v2_gaoshi"] >= 1),
            "tokens_ws8": sum(r["tokens_ws8"] for r in subset_rows),
            "tokens_explore_v2_full": sum(r["tokens_explore_v2_full"] for r in subset_rows),
            "tokens_blind_v2_gaoshi": sum(r["tokens_blind_v2_gaoshi"] for r in subset_rows),
            "tokens_total_v3": sum(r["tokens_total_v3"] for r in subset_rows),
            "crossed_ge5_in_explore_v2_full": [
                r["codepoint"] for r in subset_rows if r["tokens_ws8"] < 5 <= r["tokens_explore_v2_full"]
            ],
            "crossed_ge10_in_explore_v2_full": [
                r["codepoint"] for r in subset_rows if r["tokens_ws8"] < 10 <= r["tokens_explore_v2_full"]
            ],
        }

    still_31 = [r for r in rows if r["tier"] == "still_unresolved_31"]
    frontier_67_stats = wall_stats(rows)
    still_31_stats = wall_stats(still_31)

    # --- Plot: exp13_corpus_expansion_frontier.png ---
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.6), dpi=160)

    # Panel A: Corpus Scale Expansion (Blocks & Graphemes)
    ax = axes[0]
    labels = ["Wikisource 8\n(explore_v2_vector)", "Blind Test v2\n(Gao Shi, vector)", "+ Xiao Dilu &\nYelü Xiangwen\n(explore_v2_full)", "Total v3\nExpanded"]
    blk_counts = [
        splits_v2["explore_v2_vector"]["n_blocks"],
        splits_v2["blind_test_v2"]["n_blocks"],
        splits_v2["explore_v2_full"]["n_blocks"],
        sum(d["n_blocks"] for d in docs.values()),
    ]
    gr_counts = [
        splits_v2["explore_v2_vector"]["n_graphemes"],
        splits_v2["blind_test_v2"]["n_graphemes"],
        splits_v2["explore_v2_full"]["n_graphemes"],
        sum(d["n_graphemes"] for d in docs.values()),
    ]
    x = np.arange(len(labels))
    w = 0.36
    b1 = ax.bar(x - w / 2, blk_counts, w, label="Legible Blocks", color="#2B6CB0")
    b2 = ax.bar(x + w / 2, gr_counts, w, label="Legible Graphemes", color="#DD6B20")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("Count")
    ax.set_title("A. Corpus Expansion (Blocks & Graphemes)", fontweight="bold", fontsize=10.5)
    ax.legend(fontsize=8.5)
    ax.grid(axis="y", alpha=0.25)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax.annotate(f"{int(h):,}", (bar.get_x() + bar.get_width() / 2, h), ha="center", va="bottom", fontsize=7.5)

    # Panel B: 67 Original Unread Signs & 31 Still-Unresolved Crossing Decodability Walls
    ax = axes[1]
    cats = ["All 67 Unread\n(f >= 5)", "All 67 Unread\n(f >= 10)", "31 Still Unres.\n(f >= 5)", "31 Still Unres.\n(f >= 10)"]
    ws8_vals = [frontier_67_stats["ws8_ge5"], frontier_67_stats["ws8_ge10"], still_31_stats["ws8_ge5"], still_31_stats["ws8_ge10"]]
    exp_vals = [frontier_67_stats["explore_v2_full_ge5"], frontier_67_stats["explore_v2_full_ge10"], still_31_stats["explore_v2_full_ge5"], still_31_stats["explore_v2_full_ge10"]]
    tot_vals = [frontier_67_stats["total_v3_ge5"], frontier_67_stats["total_v3_ge10"], still_31_stats["total_v3_ge5"], still_31_stats["total_v3_ge10"]]
    x2 = np.arange(len(cats))
    w2 = 0.25
    r1 = ax.bar(x2 - w2, ws8_vals, w2, label="Wikisource 8", color="#718096")
    r2 = ax.bar(x2, exp_vals, w2, label="explore_v2_full", color="#2F855A")
    r3 = ax.bar(x2 + w2, tot_vals, w2, label="Total v3 (+Gao)", color="#805AD5")
    ax.set_xticks(x2)
    ax.set_xticklabels(cats, fontsize=8.5)
    ax.set_ylabel("Number of Signs Above Threshold")
    ax.set_title("B. Decodability Wall Crossings (f >= 5, f >= 10)", fontweight="bold", fontsize=10.5)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    for bar in list(r1) + list(r2) + list(r3):
        h = bar.get_height()
        ax.annotate(f"{int(h)}", (bar.get_x() + bar.get_width() / 2, h), ha="center", va="bottom", fontsize=7.5)

    # Panel C: Top 15 Still-Unresolved Signs (ws8 vs explore_v2_full + blind_test_v2)
    ax = axes[2]
    top15 = sorted(still_31, key=lambda r: (-r["tokens_explore_v2_full"], -r["tokens_ws8"]))[:15]
    y_pos = np.arange(len(top15))
    ws_t = [r["tokens_ws8"] for r in top15]
    add_exp = [r["tokens_explore_v2_full"] - r["tokens_ws8"] for r in top15]
    gao_t = [r["tokens_blind_v2_gaoshi"] for r in top15]
    ylabels = [f"{r['codepoint']} (#{r['kane_no'] or 'WJ'})" for r in top15]
    ax.barh(y_pos, ws_t, label="Wikisource 8", color="#4A5568")
    ax.barh(y_pos, add_exp, left=ws_t, label="+ DiX & Xiang", color="#38A169")
    ax.barh(y_pos, gao_t, left=[a + b for a, b in zip(ws_t, add_exp)], label="+ Gao Shi (blind_v2)", color="#D69E2E")
    ax.axvline(5, color="#E53E3E", linestyle="--", linewidth=1.0, label="f = 5 wall")
    ax.axvline(10, color="#9B2C2C", linestyle=":", linewidth=1.2, label="f = 10 wall")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(ylabels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Token Occurrences")
    ax.set_title("C. Top 15 Still-Unresolved Signs After Expansion", fontweight="bold", fontsize=10.5)
    ax.legend(fontsize=7.5, loc="lower right")
    ax.grid(axis="x", alpha=0.25)

    plt.tight_layout()
    plot_path = out_dir / "exp13_corpus_expansion_frontier.png"
    plt.savefig(plot_path, dpi=180)
    plt.close(fig)

    return {
        "frontier_67_wall_stats": frontier_67_stats,
        "still_unresolved_31_wall_stats": still_31_stats,
        "frontier_67_sign_table": rows,
        "new_undeciphered_outside_ws8_count": len(new_undec_outside_ws8),
        "new_undeciphered_outside_ws8_top15": new_undec_outside_ws8[:15],
        "plot_path": str(plot_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="EXP13 Corpus Expansion & Scout Additions")
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--open-sources", type=Path, default=DEFAULT_OPEN_SOURCES)
    parser.add_argument("--verify-only", action="store_true", help="Skip PDF extraction and verify cached data/processed JSONs")
    args = parser.parse_args()

    repo = args.repo.resolve()
    proc_dir = repo / "data" / "processed"
    exp_dir = repo / "experiments" / "exp13_corpus_expansion"
    exp_dir.mkdir(parents=True, exist_ok=True)

    kane_lex = json.loads((proc_dir / "kane2009_lexicon.json").read_text(encoding="utf-8"))
    legacy_splits = json.loads((proc_dir / "splits.json").read_text(encoding="utf-8"))
    v2_gap_corpus = json.loads((proc_dir / "corpus_blocks_v2_gap_aware.json").read_text(encoding="utf-8"))

    vol1_pdf = args.open_sources / "Rona-Tas_2026_Gaoshi_VOL-1.pdf"
    vol2_pdf = args.open_sources / "Rona-Tas_2026_Gaoshi_VOL-2.pdf"
    wj_pdf = args.open_sources / "Wu_Janhunen_2010_New_Materials_KSS.pdf"
    bm_json = args.open_sources / "babelstone_kss_mappings_parsed.json"

    has_sources = (not args.verify_only) and vol1_pdf.exists() and vol2_pdf.exists() and wj_pdf.exists() and bm_json.exists()

    corpus_v3_path = proc_dir / "corpus_v3_expanded.json"
    splits_v2_path = proc_dir / "splits_v2.json"
    scout_path = proc_dir / "scout_literature_additions.json"
    gold_path = proc_dir / "gaoshi_gold_reference.json"

    if has_sources:
        mode = "live_pdf_extraction"
        bm = json.loads(bm_json.read_text(encoding="utf-8"))
        rt19, pua_to_hid = parse_ronatas_sec19_1(vol2_pdf)

        # Build Hohhot -> Unicode and WJ2010 -> Unicode maps
        hid_to_uc: Dict[str, str] = {}
        wj_to_uc: Dict[str, str] = {}
        for cp_hex, row in bm.items():
            c85 = row.get("ch1985", "").strip()
            if c85.isdigit():
                hid_to_uc[c85.zfill(3)] = chr(int(cp_hex, 16))
            w10 = row.get("wj2010", "").strip()
            if w10.isdigit():
                wj_to_uc[w10.zfill(3)] = chr(int(cp_hex, 16))
        for dec_id, (uc_cp, _) in DECIMAL_HOH_TO_UNICODE.items():
            hid_to_uc[dec_id] = cp_to_char(uc_cp)
        for k, v in hid_to_uc.items():
            if len(k) == 3 and k not in wj_to_uc:
                wj_to_uc[k] = v

        gaoshi_doc, gaoshi_audit = extract_gaoshi_from_pdf(vol1_pdf, pua_to_hid, hid_to_uc)
        dix_doc, xiang_doc, wj_stats = extract_wj2010_epitaphs(wj_pdf, wj_to_uc)

        # Assemble corpus_v3_expanded.json preserving all 8 Wikisource docs (gap-aware schema) + 3 new epitaphs
        docs_v3: Dict[str, Any] = {}
        for did, doc in v2_gap_corpus["documents"].items():
            d_copy = dict(doc)
            d_copy["fidelity_tier"] = "vector_exact"
            d_copy["source_group"] = "wikisource_8"
            docs_v3[did] = d_copy
        docs_v3[gaoshi_doc["doc_id"]] = gaoshi_doc
        docs_v3[dix_doc["doc_id"]] = dix_doc
        docs_v3[xiang_doc["doc_id"]] = xiang_doc

        corpus_v3 = {
            "schema_version": "3.0",
            "description": "Expanded Khitan Small Script corpus (11 inscriptions): 8 Wikisource texts (vector_exact) + Gao Shi (Rona-Tas 2026, vector_exact) + Xiao Dilu & Yelu Xiangwen (Wu & Janhunen 2010, ocr_index_verified with explicit □ gap barriers on unverified slots).",
            "seed": SEED,
            "summary": {
                "n_documents": len(docs_v3),
                "n_vector_exact_docs": sum(1 for d in docs_v3.values() if d["fidelity_tier"] == "vector_exact"),
                "n_ocr_index_verified_docs": sum(1 for d in docs_v3.values() if d["fidelity_tier"] == "ocr_index_verified"),
                "total_legible_blocks": sum(d["n_blocks"] for d in docs_v3.values()),
                "total_legible_graphemes": sum(d["n_graphemes"] for d in docs_v3.values()),
                "vector_exact_blocks": sum(d["n_blocks"] for d in docs_v3.values() if d["fidelity_tier"] == "vector_exact"),
                "vector_exact_graphemes": sum(d["n_graphemes"] for d in docs_v3.values() if d["fidelity_tier"] == "vector_exact"),
            },
            "extraction_audits": {
                "gaoshi_ronatas_2026": gaoshi_audit,
                "wu_janhunen_2010": wj_stats,
            },
            "documents": docs_v3,
        }
        corpus_v3_path.write_text(json.dumps(corpus_v3, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        # Freeze splits_v2.json
        ws8_docs = list(v2_gap_corpus["documents"].keys())
        blind_v2_docs = ["Epitaph_for_Yelü_Han_Gaoshi"]
        exp_v2_full_docs = ws8_docs + ["Epitaph_for_Xiao_Dilu", "Epitaph_for_Yelü_Xiangwen"]

        def _split_meta(doc_ids: List[str], desc: str) -> Dict[str, Any]:
            uniq = {g for did in doc_ids for b in docs_v3[did]["blocks"] for g in b}
            return {
                "description": desc,
                "docs": doc_ids,
                "n_docs": len(doc_ids),
                "n_blocks": sum(docs_v3[did]["n_blocks"] for did in doc_ids),
                "n_graphemes": sum(docs_v3[did]["n_graphemes"] for did in doc_ids),
                "n_unique_graphemes": len(uniq),
            }

        splits_v2 = {
            "schema_version": "2.0",
            "seed": SEED,
            "blind_test_v2": _split_meta(
                blind_v2_docs,
                "Fresh 100% vector-exact blind holdout (Epitaph of Yelu Han Gaoshi, ~1078 CE, Rona-Tas 2026); strictly untouched by exp00-exp12 and excluded from explore_v2_vector / explore_v2_full.",
            ),
            "explore_v2_vector": _split_meta(
                ws8_docs,
                "Original 8 Wikisource Unicode KSS texts (100% vector-exact).",
            ),
            "explore_v2_full": _split_meta(
                exp_v2_full_docs,
                "Expanded exploration set: 8 Wikisource texts (vector_exact) + Xiao Dilu (1114) & Yelu Xiangwen (1091) (ocr_index_verified with □ gap barriers). Strictly excludes blind_test_v2 (Gao Shi).",
            ),
            "legacy_exp00_split": legacy_splits,
        }
        splits_v2_path.write_text(json.dumps(splits_v2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        scout_additions = build_scout_literature_additions(rt19, bm)
        scout_path.write_text(json.dumps(scout_additions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        gold_ref = build_gaoshi_gold_reference()
        gold_path.write_text(json.dumps(gold_ref, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        mode = "cached_json_verification"
        for req in (corpus_v3_path, splits_v2_path, scout_path, gold_path):
            if not req.exists():
                raise FileNotFoundError(f"Missing required cached artifact in verify-only mode: {req}")
        corpus_v3 = json.loads(corpus_v3_path.read_text(encoding="utf-8"))
        splits_v2 = json.loads(splits_v2_path.read_text(encoding="utf-8"))
        scout_additions = json.loads(scout_path.read_text(encoding="utf-8"))

    # Run Frontier Analysis & Plot
    frontier = run_frontier_analysis_and_plot(corpus_v3, splits_v2, scout_additions, kane_lex, exp_dir)

    # Hard integrity assertions (fail loudly if any leakage or corruption)
    assert "Epitaph_for_Yelü_Han_Gaoshi" not in splits_v2["explore_v2_full"]["docs"], "LEAKAGE: Gao Shi in explore_v2_full!"
    assert "Epitaph_for_Yelü_Han_Gaoshi" not in splits_v2["explore_v2_vector"]["docs"], "LEAKAGE: Gao Shi in explore_v2_vector!"
    assert splits_v2["blind_test_v2"]["docs"] == ["Epitaph_for_Yelü_Han_Gaoshi"]
    for did, doc in corpus_v3["documents"].items():
        for blk in doc["blocks"]:
            assert all(is_kss_char(c) for c in blk), f"Non-KSS char leaked into blocks of {did}: {blk}"

    metrics = {
        "experiment": "exp13_corpus_expansion",
        "mode": mode,
        "seed": SEED,
        "corpus_summary": corpus_v3["summary"],
        "splits_v2_summary": {
            k: {sk: sv for sk, sv in splits_v2[k].items() if sk != "description"}
            for k in ("blind_test_v2", "explore_v2_vector", "explore_v2_full")
        },
        "extraction_audits": corpus_v3["extraction_audits"],
        "scout_additions_summary": scout_additions["summary"],
        "frontier_67_wall_stats": frontier["frontier_67_wall_stats"],
        "still_unresolved_31_wall_stats": frontier["still_unresolved_31_wall_stats"],
        "new_undeciphered_outside_ws8_count": frontier["new_undeciphered_outside_ws8_count"],
        "new_undeciphered_outside_ws8_top15": frontier["new_undeciphered_outside_ws8_top15"],
        "frontier_67_sign_table": frontier["frontier_67_sign_table"],
    }
    (exp_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[EXP13 OK] mode={mode}")
    print(f"  Corpus v3: {corpus_v3['summary']}")
    print(f"  blind_test_v2 (Gao Shi): {splits_v2['blind_test_v2']['n_blocks']} legible blocks ({corpus_v3['documents']['Epitaph_for_Yelü_Han_Gaoshi']['n_total_slots']} total slots), {splits_v2['blind_test_v2']['n_graphemes']} graphemes")
    print(f"  explore_v2_full: {splits_v2['explore_v2_full']['n_blocks']} blocks, {splits_v2['explore_v2_full']['n_graphemes']} graphemes")
    print(f"  Gao Shi Sec5 vs Sec3: grapheme_match={corpus_v3['extraction_audits']['gaoshi_ronatas_2026']['sec5_vs_sec3_grapheme_match_rate']:.4f}, block_match={corpus_v3['extraction_audits']['gaoshi_ronatas_2026']['sec5_vs_sec3_block_match_rate']:.4f}")
    print(f"  WJ2010 DiX slot_recovery={corpus_v3['extraction_audits']['wu_janhunen_2010']['DiX']['slot_recovery_rate']:.4f}, Xiang slot_recovery={corpus_v3['extraction_audits']['wu_janhunen_2010']['Xiang']['slot_recovery_rate']:.4f}")
    print(f"  Frontier 67 walls: ws8(>=5:{frontier['frontier_67_wall_stats']['ws8_ge5']}, >=10:{frontier['frontier_67_wall_stats']['ws8_ge10']}) -> explore_v2_full(>=5:{frontier['frontier_67_wall_stats']['explore_v2_full_ge5']}, >=10:{frontier['frontier_67_wall_stats']['explore_v2_full_ge10']})")
    print(f"  Still-Unresolved 31 walls: ws8(>=5:{frontier['still_unresolved_31_wall_stats']['ws8_ge5']}, >=10:{frontier['still_unresolved_31_wall_stats']['ws8_ge10']}) -> explore_v2_full(>=5:{frontier['still_unresolved_31_wall_stats']['explore_v2_full_ge5']}, >=10:{frontier['still_unresolved_31_wall_stats']['explore_v2_full_ge10']})")


if __name__ == "__main__":
    main()
