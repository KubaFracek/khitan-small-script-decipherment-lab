"""Lossless Khitan Small Script (KSS) Unicode corpus parser, Kane 2009 ground-truth lexicon,
and scholarly concordance loader (Chinggeltei 1985/2002/2010, Kane 2009, Wu & Janhunen 2010)."""
from __future__ import annotations

import html
import json
import pathlib
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, asdict
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT_KHITAN = ROOT / "data" / "external" / "khitan"
PROCESSED = ROOT / "data" / "processed"

KSS_MIN = 0x18B00
KSS_MAX = 0x18CFF


def is_kss(ch: str) -> bool:
    return len(ch) == 1 and KSS_MIN <= ord(ch) <= KSS_MAX


def cp_hex(ch: str) -> str:
    return f"{ord(ch):05X}"


# ---------------------------------------------------------------------------
# 1. Phonological parser for Kane 2009 IPA / transliteration values
# ---------------------------------------------------------------------------
VOWEL_CHARS = set("aeiouyäöüəɨɛɔɪʊ")


def normalize_kane_reading(raw: str) -> str:
    """Clean a Kane 2009 IPA/transliteration string to canonical ASCII-ish phonetic key.
    Properly strips all Unicode combining diacritics (including U+0309 hook above used in
    Kane 2009 to distinguish homographs like sỏ, iủ, ẻr) while preserving ö and ü."""
    s = raw.strip()
    s = re.sub(r"[?()\[\]‹›<>]", "", s).strip()
    s = re.split(r"[,;/]", s)[0].strip()
    # First normalize NFD, protect ö/ü with placeholders, then strip all combining marks!
    s = unicodedata.normalize("NFD", s)
    s = s.replace("o\u0308", "§O§").replace("O\u0308", "§O§")
    s = s.replace("u\u0308", "§U§").replace("U\u0308", "§U§")
    s = s.replace("u\u030b", "§U§")  # ű -> ü
    # Protect palatal/special consonants before stripping diacritics
    s = s.replace("s\u030c", "sh").replace("c\u030c", "ch").replace("z\u030c", "zh")
    s = s.replace("t\u0301", "t").replace("ts\u0301", "c").replace("tś", "c")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.replace("§O§", "ö").replace("§U§", "ü")

    repl = {
        "ŋ": "ng", "ǰ": "j", "š": "sh", "č": "ch", "ž": "zh",
        "γ": "g", "ɣ": "g", "χ": "h", "β": "b",
        "dʒ": "j", "tʃ": "ch", "ts": "c", "dz": "z",
        "’": "", "'": "", "ə": "e", "ä": "e", "ı": "i", "ł": "l",
    }
    for k, v in repl.items():
        s = s.replace(k, v)
    s = re.sub(r"[^a-zöü]", "", s.lower())
    return s


def decompose_phonology(norm_reading: str) -> dict[str, Any]:
    """Decompose a normalized Khitan phonetic reading into onset, nucleus, coda,
    syllable shape (V/CV/VC/CVC/C/POLY), and Para-Mongolic vowel harmony class.

    Khitan / Para-Mongolic vowel harmony (Kane 2009; Wu & Janhunen 2010; Shimunek 2017):
      - back_unrounded (masculine/velar unrounded): a (and diphthongs ai, au, ia, ua)
      - back_rounded (masculine/labial): o, u (and oi, ou, ui, io, iu)
      - front (feminine/palatal): e, ö, ü (and ei, eu, ie, ue)
      - neutral: i (and y)
    We also provide a 2-way coarse harmony (back={a,o,u} vs front={e,ö,ü} vs neutral={i})
    and 3-way harmony (back_a vs back_ou vs front_e vs neutral_i).
    """
    if not norm_reading:
        return {
            "syllable_type": None,
            "onset": None,
            "nucleus": None,
            "coda": None,
            "primary_vowel": None,
            "harmony_3way": None,
            "harmony_2way": None,
        }

    # Segment into consonant (C) and vowel (V) runs
    runs: list[tuple[str, str]] = []
    for ch in norm_reading:
        kind = "V" if ch in VOWEL_CHARS else "C"
        if runs and runs[-1][0] == kind:
            runs[-1] = (kind, runs[-1][1] + ch)
        else:
            runs.append((kind, ch))

    pattern = "".join(k for k, _ in runs)
    onset = ""
    nucleus = ""
    coda = ""

    if pattern == "C":
        stype = "C"
        onset = runs[0][1]
    elif pattern == "V":
        stype = "V"
        nucleus = runs[0][1]
    elif pattern == "CV":
        stype = "CV"
        onset, nucleus = runs[0][1], runs[1][1]
    elif pattern == "VC":
        stype = "VC"
        nucleus, coda = runs[0][1], runs[1][1]
    elif pattern == "CVC":
        stype = "CVC"
        onset, nucleus, coda = runs[0][1], runs[1][1], runs[2][1]
    else:
        stype = "POLY"
        # Extract first onset, dominant vowel, final coda
        if runs[0][0] == "C":
            onset = runs[0][1]
        v_runs = [val for k, val in runs if k == "V"]
        nucleus = v_runs[0] if v_runs else ""
        if runs[-1][0] == "C":
            coda = runs[-1][1]

    # Determine primary vowel & harmony class from all vowels in the reading
    all_v = "".join(val for k, val in runs if k == "V")
    primary_v = None
    h3 = None
    h2 = None
    if all_v:
        # Non-neutral vowels dominate harmony over neutral 'i'/'y' (standard Mongolic/Khitan rule!)
        non_i = [c for c in all_v if c not in ("i", "y")]
        if not non_i:
            primary_v = "i"
            h3 = "neutral_i"
            h2 = "neutral"
        else:
            # Check back vs front dominance
            # Diphthongs: eu/ei/ö/ü/e -> front; a -> back_unrounded; o/u -> back_rounded
            if any(c in ("ö", "ü") for c in non_i):
                primary_v = next(c for c in non_i if c in ("ö", "ü"))
                h3 = "front_e"
                h2 = "front"
            elif "e" in non_i and "a" not in non_i and "o" not in non_i:
                # e.g. e, ei, eu, deu, ge, te, en, er
                primary_v = "e"
                h3 = "front_e"
                h2 = "front"
            elif "a" in non_i:
                primary_v = "a"
                h3 = "back_a"
                h2 = "back"
            elif "o" in non_i:
                primary_v = "o"
                h3 = "back_ou"
                h2 = "back"
            elif "u" in non_i:
                primary_v = "u"
                h3 = "back_ou"
                h2 = "back"
            else:
                primary_v = non_i[0]
                h3 = "other"
                h2 = "other"

    return {
        "syllable_type": stype,
        "onset": onset or None,
        "nucleus": nucleus or None,
        "coda": coda or None,
        "primary_vowel": primary_v,
        "harmony_3way": h3,
        "harmony_2way": h2,
    }


# ---------------------------------------------------------------------------
# 2. Parse BabelStone Kane 2009 HTML + Frostbyrne 472-glyph scholarly mappings
# ---------------------------------------------------------------------------
def parse_kane2009_lexicon() -> dict[str, dict[str, Any]]:
    """Parse BabelStone's transcription of Kane 2009 (pp. 301-305) + N4725R mappings.
    Returns dict keyed by Unicode KSS character."""
    html_path = EXT_KHITAN / "babelstone_kane2009.html"
    map_path = EXT_KHITAN / "frostbyrne_data_kss_mappings.json"

    raw_html = html_path.read_text(encoding="utf-8")
    # Extract all <tr> rows inside <tbody>
    tbody = raw_html.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    rows = re.findall(r"<tr>(.*?)</tr>", tbody, flags=re.S)

    lexicon: dict[str, dict[str, Any]] = {}
    kane_by_no: dict[str, dict[str, Any]] = {}

    for row in rows:
        tds = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)
        if len(tds) < 4:
            continue
        kane_no = re.sub(r"<[^>]+>", "", tds[0]).strip()
        glyph_txt = html.unescape(re.sub(r"<[^>]+>", "", tds[1])).strip()
        kss_chars = [c for c in glyph_txt if is_kss(c)]
        if not kss_chars:
            continue
        if len(kss_chars) > 1:
            # Multi-character ZWJ ligature (specifically Kane #380: U+18C5B + ZWJ + U+18CD1 = qudug).
            # Never overwrite the single-character entry (e.g. Kane #335 U+18C5B = ia)!
            lig_seq = "".join(kss_chars)
            lig_info = {
                "kane_no": kane_no,
                "sequence": lig_seq,
                "codepoints": [cp_hex(c) for c in kss_chars],
                "raw_reading": html.unescape(re.sub(r"<[^>]+>", "", tds[2])).strip(),
                "notes": html.unescape(re.sub(r"<[^>]+>", "", tds[3])).strip() or None,
            }
            for c_lig in kss_chars:
                if c_lig in lexicon:
                    lexicon[c_lig].setdefault("member_of_ligatures", []).append(lig_info)
            kane_by_no[kane_no] = lig_info
            continue
        ch = kss_chars[0]
        def_html = tds[2].strip()
        notes_txt = html.unescape(re.sub(r"<[^>]+>", "", tds[3])).strip()

        monos = [html.unescape(re.sub(r"<[^>]+>", "", m)).strip() for m in re.findall(r'<span class="mono">(.*?)</span>', def_html, flags=re.S)]
        ipas = [html.unescape(re.sub(r"<[^>]+>", "", m)).strip() for m in re.findall(r'<span class="ipa12">(.*?)</span>', def_html, flags=re.S)]
        lig_kss = [c for c in html.unescape(re.sub(r"<[^>]+>", "", def_html)) if is_kss(c)]

        gloss = "; ".join(m for m in monos if m) if monos else None
        raw_reading = "; ".join(p for p in ipas if p) if ipas else None
        is_dotted_masc = bool(gloss and "♂" in gloss) or ("dotted" in notes_txt.lower()) or ("masculine" in notes_txt.lower())
        is_uncertain = bool(raw_reading and "?" in raw_reading) or bool(gloss and "?" in gloss)

        if gloss and raw_reading:
            category = "dual_logo_phono"
        elif gloss:
            category = "logogram"
        elif raw_reading:
            category = "phonogram"
        elif lig_kss:
            category = "composite_ligature"
        else:
            category = "undeciphered"

        norm_r = normalize_kane_reading(raw_reading) if raw_reading else ""
        phono = decompose_phonology(norm_r)

        entry = {
            "char": ch,
            "codepoint": cp_hex(ch),
            "kane_no": kane_no,
            "category": category,
            "gloss": gloss,
            "raw_reading": raw_reading,
            "norm_reading": norm_r or None,
            "ligature_components": lig_kss if lig_kss else None,
            "is_dotted_masc": is_dotted_masc,
            "is_uncertain": is_uncertain,
            "notes": notes_txt or None,
            **phono,
        }
        lexicon[ch] = entry
        kane_by_no[kane_no] = entry

    # Merge scholarly concordance (all 472 Unicode codepoints, including graphs outside Kane 2009's 380)
    if map_path.exists():
        mappings = json.loads(map_path.read_text(encoding="utf-8"))
        for m in mappings:
            cp = m["cp"].upper()
            ch = chr(int(cp, 16))
            if not is_kss(ch):
                continue
            if ch not in lexicon:
                kane_ref = m.get("Kane2009", [])
                lexicon[ch] = {
                    "char": ch,
                    "codepoint": cp,
                    "kane_no": kane_ref[0] if kane_ref else None,
                    "category": "undeciphered",
                    "gloss": None,
                    "raw_reading": None,
                    "norm_reading": None,
                    "ligature_components": None,
                    "is_dotted_masc": False,
                    "is_uncertain": False,
                    "notes": "Outside Kane 2009 index (N4725R Unicode supplement)",
                    **decompose_phonology(""),
                }
            lexicon[ch]["ch1985"] = m.get("Ch1985")
            lexicon[ch]["wj2010"] = m.get("WuJanhunen2010")
            lexicon[ch]["takeuchi2012"] = m.get("Takeuchi2012")
            lexicon[ch]["liukang2014"] = m.get("LiuKang2014")

    return lexicon


# ---------------------------------------------------------------------------
# 3. Parse Khitan Small Script Corpus (Wikisource raw + Frostbyrne verified)
# ---------------------------------------------------------------------------
DOC_METADATA = {
    "Epitaph_for_Yelü_Dilie": {
        "ws_title": "Epitaph for Yelü Dilie",
        "date_ce": 1092,
        "dynasty": "Liao",
        "genre": "epitaph",
        "short_id": "YeluDilie_1092",
    },
    "Epitaph_for_Xiao_Hudujin": {
        "ws_title": "Epitaph for Xiao Hudujin",
        "date_ce": 1091,
        "dynasty": "Liao",
        "genre": "epitaph",
        "short_id": "XiaoHudujin_1091",
    },
    "Epitaph_for_Empress_Xuanyi": {
        "ws_title": "Epitaph for Empress Xuanyi",
        "date_ce": 1101,
        "dynasty": "Liao",
        "genre": "imperial_elegy",
        "short_id": "EmpressXuanyi_1101",
    },
    "Epitaph_for_Grand_Preceptor_Shilu": {
        "ws_title": "Epitaph for Grand Preceptor Shilu",
        "date_ce": 1100,
        "dynasty": "Liao",
        "genre": "epitaph",
        "short_id": "Shilu_1100",
    },
    "大金皇弟都統經略郎君行記": {
        "ws_title": "大金皇弟都統經略郎君行記",
        "date_ce": 1134,
        "dynasty": "Jin",
        "genre": "bilingual_stele",
        "short_id": "Langjun_1134",
    },
    "Kaesong_mirror_inscription": {
        "ws_title": "Kaesong mirror inscription",
        "date_ce": 1100,
        "dynasty": "Liao",
        "genre": "bronze_mirror",
        "short_id": "KaesongMirror",
    },
    "Khitan_inscription_A_on_the_White_Pagoda": {
        "ws_title": "Khitan inscription A on the White Pagoda at Hohhot",
        "date_ce": 1100,
        "dynasty": "Liao",
        "genre": "pagoda_graffiti",
        "short_id": "WhitePagodaA",
    },
    "Khitan_inscription_B_on_the_White_Pagoda": {
        "ws_title": "Khitan inscription B on the White Pagoda at Hohhot",
        "date_ce": 1100,
        "dynasty": "Liao",
        "genre": "pagoda_graffiti",
        "short_id": "WhitePagodaB",
    },
}


def parse_wikisource_lines(wikitext: str) -> list[dict[str, Any]]:
    """Extract ordered lines/columns and Khitan word blocks (1-7 graphemes) directly
    from Wikisource wikitext, excluding the {{header ...}} metadata block!"""
    # Strip {{header ... }} block (handling nested braces inside header notes!)
    body = wikitext
    if "{{header" in body:
        start = body.index("{{header")
        depth = 0
        i = start
        while i < len(body) - 1:
            if body[i:i+2] == "{{":
                depth += 1
                i += 2
            elif body[i:i+2] == "}}":
                depth -= 1
                i += 2
                if depth == 0:
                    body = body[i:]
                    break
            else:
                i += 1
    # Remove HTML comments
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    # Remove wikisource templates like {{Vertical rtl}}, {{KhitanSmall|...}} -> keep inner text
    body = re.sub(r"\{\{KhitanSmall\|([^}]*)\}\}", r"\1", body)
    body = re.sub(r"\{\{[^}]*\}\}", "", body)
    # Remove HTML tags
    body = re.sub(r"<[^>]+>", " ", body)
    # Remove U+16FE4 (KHITAN SMALL SCRIPT FILLER) INSIDE blocks so stacked blocks never split!
    body = body.replace("\U00016FE4", "")

    lines_out = []
    line_idx = 0
    for raw_line in body.splitlines():
        # Find contiguous runs of KSS characters (word blocks), optionally noting lacunae □
        kss_runs = re.findall(r"[\U00018B00-\U00018CFF]+", raw_line)
        if not kss_runs:
            continue
        line_idx += 1
        blocks = [list(run) for run in kss_runs]
        n_lacunae = raw_line.count("□") + raw_line.count("⬚") + raw_line.count("〇")
        lines_out.append({
            "line_no": line_idx,
            "blocks": blocks,
            "n_blocks": len(blocks),
            "n_graphemes": sum(len(b) for b in blocks),
            "n_lacunae": n_lacunae,
            "raw_excerpt": raw_line.strip()[:120],
        })
    return lines_out


def extract_langjun_chinese_parallel(wikitext: str) -> str:
    """Extract the Chinese parallel inscription from the bilingual Langjun stele (1134 CE)."""
    # Keep lines with CJK characters after header
    body = wikitext.split("}}", 1)[-1]
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"\{\{[^}]*\}\}", "", body)
    cjk_lines = []
    for ln in body.splitlines():
        s = ln.strip()
        if any("\u4e00" <= c <= "\u9fff" for c in s) and not any(is_kss(c) for c in s):
            cjk_lines.append(s)
    return "\n".join(cjk_lines)


def load_full_corpus() -> dict[str, Any]:
    """Build lossless master corpus from raw Wikisource (preserving line structure)
    and cross-verify block counts against Frostbyrne kss_corpus.json."""
    ws_raw = json.loads((EXT_KHITAN / "wikisource_8_texts_raw.json").read_text(encoding="utf-8"))
    fb_raw = json.loads((EXT_KHITAN / "frostbyrne_data_kss_corpus.json").read_text(encoding="utf-8"))

    documents = {}
    audit_comparison = {}

    for doc_key, meta in DOC_METADATA.items():
        ws_txt = ws_raw[meta["ws_title"]]
        lines = parse_wikisource_lines(ws_txt)
        ws_blocks = [b for ln in lines for b in ln["blocks"]]
        fb_blocks = fb_raw[doc_key]["words"]

        # Exact comparison between our Wikisource parser and Frostbyrne's word list
        ws_graphemes = sum(len(b) for b in ws_blocks)
        fb_graphemes = sum(len(b) for b in fb_blocks)
        exact_match = (ws_blocks == fb_blocks)

        audit_comparison[doc_key] = {
            "ws_lines": len(lines),
            "ws_blocks": len(ws_blocks),
            "ws_graphemes": ws_graphemes,
            "fb_blocks": len(fb_blocks),
            "fb_graphemes": fb_graphemes,
            "exact_block_match": exact_match,
            "diff_blocks": len(ws_blocks) - len(fb_blocks),
            "diff_graphemes": ws_graphemes - fb_graphemes,
        }

        doc_obj = {
            "doc_id": doc_key,
            **meta,
            "lines": lines,
            "blocks": ws_blocks,
            "n_lines": len(lines),
            "n_blocks": len(ws_blocks),
            "n_graphemes": ws_graphemes,
        }
        if doc_key == "大金皇弟都統經略郎君行記":
            doc_obj["chinese_parallel"] = extract_langjun_chinese_parallel(ws_txt)
        documents[doc_key] = doc_obj

    return {"documents": documents, "audit_vs_frostbyrne": audit_comparison}


def parse_babelstone_calendar_anchors() -> dict[str, Any]:
    """Extract official Khitan Small Script calendar blocks (12 zodiacal animals,
    5 colors/stems, 12 months) from BabelStone calendar.js."""
    js = (EXT_KHITAN / "babelstone_calendar.js").read_text(encoding="utf-8", errors="ignore")

    def grab_array(var_name: str) -> list[str]:
        m = re.search(rf"var\s+{var_name}\s*=\s*new\s+Array\((.*?)\);", js, flags=re.S)
        if not m:
            return []
        return re.findall(r'"([^"]*)"', m.group(1))

    animals_kss = grab_array("KhitanSmallAnimals")
    animals_x = grab_array("KhitanSmallAnimalsX")
    months_kss = grab_array("KhitanSmallMonths")
    months_x = grab_array("KhitanSmallMonthsX")
    colours_x = grab_array("KhitanSmallColoursX")
    m_col = re.search(r"var\s+KhitanSmallColours\s*=\s*new\s+Array\((.*?)\);", js, flags=re.S)
    colours_kss = re.findall(r'"([^"]*)"', m_col.group(1)) if m_col else []

    return {
        "animals": [{"kss": k, "blocks": list(k), "gloss": g} for k, g in zip(animals_kss, animals_x)],
        "colours_raw": [{"kss": k, "blocks": list(k), "gloss": g} for k, g in zip(colours_kss, colours_x)],
        "months_raw": [{"kss": k, "blocks": list(k), "gloss": g} for k, g in zip(months_kss, months_x)],
    }
