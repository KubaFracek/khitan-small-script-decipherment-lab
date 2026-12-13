"""Load comparative linguistic corpora for Khitan Small Script decipherment:
1. Middle Mongolian: Secret History of the Mongols (1228 CE, Rachewiltz romanization)
2. ILCAA 2026 Comparative Basic Vocabulary of Mongolic Languages (Written Mongolian, Dagur, Khamnigan, Khalkha)
3. Baxter-Sagart Middle Chinese (with Liao-era Late Middle Chinese / Early Mandarin normalization)
4. Unrelated-language negative controls: Basque (UD-BDT, agglutinative non-harmonic) & Finnish (UD-TDT, agglutinative harmonic)."""
from __future__ import annotations

import html
import pathlib
import re
from collections import Counter
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXT_MN = ROOT / "data" / "external" / "mongolic"
EXT_ZH = ROOT / "data" / "external" / "chinese"


def normalize_mongolic_word(w: str) -> str:
    s = w.lower().strip("-.,;:!?()[]'\"0123456789 ")
    repl = {
        "č": "ch", "ǰ": "j", "š": "sh", "ž": "zh", "γ": "g", "ɣ": "g",
        "ŋ": "ng", "χ": "h", "β": "b", "ʧ": "ch", "ʤ": "j", "ʃ": "sh",
        "ʣ": "z", "ʨ": "ch", "ʥ": "j", "ʂ": "sh", "ɬ": "l", "ʁ": "g", "ɢ": "g",
        "ō": "o", "ū": "u", "ā": "a", "ē": "e", "ī": "i",
        "ɑ": "a", "ə": "e", "ɔ": "o", "ʊ": "u", "ɪ": "i", "ɛ": "e", "æ": "e",
        "ː": "", "ʲ": "i", "’": "", "'": "", "_": "",
    }
    for k, v in repl.items():
        s = s.replace(k, v)
    s = re.sub(r"[^a-zöü]", "", s)
    return s


def load_secret_history_mongols() -> dict[str, Any]:
    """Parse Middle Mongolian text from Secret History of the Mongols (Rachewiltz)."""
    p = EXT_MN / "secret_history_mongols_rachewiltz.txt"
    lines = p.read_text(encoding="utf-8").splitlines()
    tokens = []
    sentences = []
    # In mongoliancorpus.org dump, lines starting with 'Rachewiltz 1972 ' give clean full-section transliterations!
    for ln in lines:
        s = ln.strip()
        if s.startswith("Rachewiltz 1972 "):
            txt = s[len("Rachewiltz 1972 "):].strip()
            # Split words (keeping hyphenated compounds split into stems/suffixes too)
            raw_words = re.findall(r"[A-Za-zčǰšžγŋöüāēīōū'’-]+", txt)
            sent = []
            for rw in raw_words:
                # Split hyphenated suffix chains like 'qahan-nu' -> ['qahan', 'nu'] AND keep full form 'qahannu'
                full = normalize_mongolic_word(rw.replace("-", ""))
                if len(full) >= 2:
                    tokens.append(full)
                    sent.append(full)
                if "-" in rw:
                    parts = [normalize_mongolic_word(pt) for pt in rw.split("-")]
                    for pt in parts:
                        if len(pt) >= 2:
                            tokens.append(pt)
            if sent:
                sentences.append(sent)
    freq = Counter(tokens)
    return {
        "n_sentences": len(sentences),
        "n_tokens": len(tokens),
        "n_types": len(freq),
        "word_freq": freq,
        "sentences": sentences,
    }


def load_ilcaa_mongolic_dagur() -> list[dict[str, Any]]:
    """Parse ILCAA 2026 Comparative Basic Vocabulary of Mongolic Languages,
    extracting Written Mongolian, Dagur (closest living relative to Khitan!), Khamnigan, Khalkha, POS, English, Chinese."""
    p = EXT_MN / "ilcaa_mongolic_dagur_bv_2026.html"
    txt = p.read_text(encoding="utf-8", errors="ignore")
    entries = []
    for ln in txt.splitlines():
        if '<div id="mon">' not in ln:
            continue
        # Written Mongolian Latin headword: first <b>...</b> after <ul><li>
        m_wm = re.search(r"<ul><li>\s*<b>\s*(.*?)\s*</b>\s*\[\s*(.*?)\s*\]", ln)
        if not m_wm:
            continue
        wm_raw = html.unescape(m_wm.group(1)).strip()
        pos = html.unescape(m_wm.group(2)).strip()

        m_zh = re.search(r"<em>\s*Chi\.\s*</em>\s*<span[^>]*>\s*(.*?)\s*</span>", ln)
        m_en = re.search(r"<em>\s*Eng\.\s*</em>\s*(.*?)\s*</div>", ln)
        zh_gloss = html.unescape(m_zh.group(1)).strip() if m_zh else ""
        en_gloss = html.unescape(re.sub(r"<[^>]+>", "", m_en.group(1))).strip() if m_en else ""

        def grab_lang(tag: str) -> str:
            m = re.search(rf"<em>\s*{re.escape(tag)}\s*</em>\s*<b>\s*(.*?)\s*</b>", ln)
            if not m:
                return ""
            val = html.unescape(m.group(1)).strip()
            return "" if val in ("--", "---", "") else val

        dgr_raw = grab_lang("Dgr.")
        kham_raw = grab_lang("Kham.")
        ckhr_raw = grab_lang("Ckhr.")
        sh_ygr_raw = grab_lang("ShYgr.")

        # Expand comma-separated variants and clean parenthetical final -(n)
        wm_clean = normalize_mongolic_word(re.sub(r"\([^)]*\)", "", wm_raw))
        dgr_forms = [normalize_mongolic_word(x) for x in re.split(r"[,;/]", dgr_raw) if normalize_mongolic_word(x)]
        kham_forms = [normalize_mongolic_word(x) for x in re.split(r"[,;/]", kham_raw) if normalize_mongolic_word(x)]

        entries.append({
            "wm_raw": wm_raw,
            "wm": wm_clean,
            "dagur_raw": dgr_raw,
            "dagur": dgr_forms,
            "khamnigan": kham_forms,
            "chakhar_raw": ckhr_raw,
            "shira_yughur_raw": sh_ygr_raw,
            "pos": pos,
            "en": en_gloss,
            "zh": zh_gloss,
        })
    return entries


def mc_to_liao_early_mandarin(mc: str, pinyin: str) -> str:
    """Approximate 10th-12th c. Liao Northern Late Middle Chinese / Early Mandarin
    phonetic syllable from Baxter-Sagart Middle Chinese + Pinyin.
    Key Liao-era Northern Chinese features (Kane 2009; Pulleyblank 1984):
      - Final -p/-t/-k weakened or preserved as -r/-g/-d in Khitan transcriptions
      - Final -m still distinct from -n/-ng (retained in Early Mandarin!)
      - Velar initials before high front vowels NOT yet palatalized (j/q/x < k/kh/h!)
      - Voiced obstruents devoicing (aspirated in level tone, unaspirated in oblique)
    """
    s = mc.strip()
    # Strip tone markers H (departing) and X (rising)
    s = re.sub(r"[HX]$", "", s)
    # Replace Baxter ASCII notation into phonetic approximations comparable to Kane 2009
    repl = [
        ("tsyh", "ch"), ("tsy", "ch"), ("dzy", "ch"), ("sy", "sh"), ("zy", "sh"),
        ("ny", "n"), ("trh", "ch"), ("tr", "ch"), ("dr", "ch"), ("tsrh", "ch"), ("tsr", "ch"),
        ("tsh", "c"), ("ts", "c"), ("dz", "c"),
        ("kh", "k"), ("gh", "k"), ("ph", "p"), ("th", "t"), ("ng", "ng"),
        ("'", ""), ("æ", "a"), ("ɛ", "e"), ("ɨ", "i"), ("+", ""), ("j", "i"),
    ]
    for a, b in repl:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z]", "", s.lower())
    return s


def load_middle_chinese_lexicon() -> dict[str, list[dict[str, str]]]:
    """Load Baxter-Sagart Middle Chinese table indexed by Chinese character `zi`."""
    p = EXT_ZH / "baxter_sagart_mc_oc.tsv"
    by_zi: dict[str, list[dict[str, str]]] = {}
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines()):
        if i == 0:
            continue
        parts = ln.split("\t")
        if len(parts) < 6:
            continue
        zi, py, mc, _, oc, gloss = parts[:6]
        liao_em = mc_to_liao_early_mandarin(mc, py)
        by_zi.setdefault(zi, []).append({
            "zi": zi,
            "pinyin": py,
            "mc": mc,
            "liao_em": liao_em,
            "oc": oc.strip(),
            "gloss": gloss.strip(),
        })
    return by_zi


def load_conllu_control_lexicon(filename: str) -> Counter:
    """Load word-type frequency table from a Universal Dependencies CoNLL-U file
    (Basque or Finnish negative control)."""
    p = EXT_MN / filename
    freq = Counter()
    for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not ln or ln.startswith("#"):
            continue
        cols = ln.split("\t")
        if len(cols) >= 3 and "-" not in cols[0] and "." not in cols[0]:
            form = normalize_mongolic_word(cols[1])
            lemma = normalize_mongolic_word(cols[2])
            if len(form) >= 2:
                freq[form] += 1
            if len(lemma) >= 2 and lemma != form:
                freq[lemma] += 1
    return freq
