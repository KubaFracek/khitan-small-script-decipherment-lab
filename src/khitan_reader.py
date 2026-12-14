"""Khitan Small Script (KSS) Interlinear Reader v3, Contextual WSD & SOV Clause Translator.

Production-grade, deterministic, scientifically honest reader combining:
  1. Unified Multi-Layer Lexicon (Kane 2009 + Otake 2017 + EXP07 blind-validated /ö,ü/ split
     + EXP08/EXP12 Róna-Tas 2026 verdicts + Scout 2010–2025 literature additions + U+18C99 fix
     + automatic ZWJ-stripped U+18C5B+U+18CD1 'qudug' ligature resolution).
  2. Zero-Leakage Provenance-Tracked Scholarly Root & Phrase Lexicon (EXP18: 790 roots & 776
     phrases across Kane 2009 / Wu & Janhunen 2010 / CWJ 2017 / Róna-Tas 2026, with strict
     per-document siglum quarantine in ``mode="strict_blind"``).
  3. High-Precision 3–4 Block Liao/Jin Historical Onomasticon (EXP17: official titles,
     prefectures, and reign eras with Liao Late Middle Chinese phonology) + Baxter-Sagart
     Liao Early Mandarin fallback + ILCAA Dagur / Written Mongolian cognate matcher.
  4. Deterministic 4-Signal Contextual Word-Sense Disambiguation (EXP24 Reader v3, ``disambiguate_sense``):
     (1) Morphological POS compatibility, (2) ±2 clean non-gap block epitaph domain context window,
     (3) consensus-tier priority + guaranteed EN–PL semantic parity + exotic/boilerplate filtering,
     and (4) honest ``[ambiguous: ...]`` fallback for short high-homophony stems lacking evidence.
  5. Block-Level Para-Mongolic Morphological Analyzer (multi-suffix stacking, 4-class vowel
     harmony & (C)V->VC vowel-overlapping consistency audit).
  6. Para-Mongolic SOV Clause Chunker & Honest EN+PL Translator (``translate_line_sov``),
     explicitly marking unglossed Tier C stems as ``[stem?]`` with zero fabricated words.
  7. Calibrated 4-Tier Confidence Model (TIER_A_CONFIRMED, TIER_B_LITERATURE_OR_COGNATE,
     TIER_C_PHONO_MORPH_ONLY, TIER_D_UNRESOLVED_OR_GAP) with explicit conflict flagging.

CLI usage:
    python -m src.khitan_reader --doc 大金皇弟都統經略郎君行記 --translate
    python -m src.khitan_reader --doc Gaoshi_1078 --mode strict_blind --exclude-sigla Gao --translate
    python -m src.khitan_reader --text "𘲇 𘮝 𘱚𘮒𘲦 𘭅𘭂𘬐 𘮉" --format markdown --translate
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field, asdict
from typing import Any, Iterable

from src.comparanda import (
    load_ilcaa_mongolic_dagur,
    load_middle_chinese_lexicon,
    normalize_mongolic_word,
)
from src.khitan_corpus import (
    KSS_MAX,
    KSS_MIN,
    cp_hex,
    decompose_phonology,
    is_kss,
    normalize_kane_reading,
)

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
EXP12_METRICS = ROOT / "experiments" / "exp12_ronatas2026_blind_crosstest" / "metrics.json"

# Ligature constants
CHAR_IA_335 = "\U00018C5B"      # 𘱛 (#335 ia, first half of #380 qudug)
CHAR_QUDUG_380B = "\U00018CD1"  # 𘳑 (#277, second half of #380 qudug)
CHAR_LUCK4_278 = "\U00018CD2"   # 𘳒 (LUCK4 graphic variant of qudug)
ZWJ = "\u200d"
FILLER_CHAR = "\U00016FE4"      # 𖿤 KSS filler
GAP_CHARS = {"□", "■", "◯", "○"}

# Confidence tiers
TIER_A = "TIER_A_CONFIRMED"
TIER_B = "TIER_B_LITERATURE_OR_COGNATE"
TIER_C = "TIER_C_PHONO_MORPH_ONLY"
TIER_D = "TIER_D_UNRESOLVED_OR_GAP"

# Provenance tiers
PROV_KANE = "KANE_2009"
PROV_CALENDAR = "CALENDAR_ANCHOR"
PROV_LIGATURE = "LIGATURE_QUDUG"
PROV_RT_CORR = "RONATAS_2026_CORROBORATED"
PROV_RT_PROP = "RONATAS_2026_PROPOSAL"
PROV_SCOUT = "SCOUT_LITERATURE_2010_2025"
PROV_CONTEXT = "CONTEXTUAL_GLOSS"
PROV_UNRES = "UNRESOLVED"

# Reader v2 execution modes
READER_MODE_V1 = "v1_core"
READER_MODE_STRICT_BLIND = "strict_blind"
READER_MODE_FULL_SCHOLARLY = "full_scholarly"
VALID_READER_MODES = {READER_MODE_V1, READER_MODE_STRICT_BLIND, READER_MODE_FULL_SCHOLARLY}

# Canonical document ID / short_id -> Róna-Tas / Chinggeltei provenance siglum mapping
DOC_SIGLUM_ALIASES: dict[str, str] = {
    "epitaph_for_yelü_han_gaoshi": "Gao",
    "epitaph_for_yelu_han_gaoshi": "Gao",
    "gaoshi_1078": "Gao",
    "gaoshi": "Gao",
    "gao": "Gao",
    "epitaph_for_emperor_daozong": "Dao",
    "daozong": "Dao",
    "dao": "Dao",
    "epitaph_for_empress_renyi": "Ren",
    "renyi": "Ren",
    "ren": "Ren",
    "大金皇弟都統經略郎君行記": "Lang",
    "langjun_1134": "Lang",
    "langjun": "Lang",
    "lang": "Lang",
    "epitaph_for_empress_xuanyi": "Xuan",
    "empressxuanyi_1101": "Xuan",
    "xuanyi": "Xuan",
    "xuan": "Xuan",
    "epitaph_for_xiao_dilu": "DiX",
    "xiaodilu_1114": "DiX",
    "dix": "DiX",
    "epitaph_for_yelü_xiangwen": "Xiang",
    "yeluxiangwen_1091": "Xiang",
    "xiang": "Xiang",
    "epitaph_for_yelü_dilie": "Di",
    "yeludilie_1092": "Di",
    "di": "Di",
    "epitaph_for_xiao_hudujin": "Hu",
    "xiaohudujin_1091": "Hu",
    "hu": "Hu",
    "epitaph_for_grand_preceptor_shilu": "Shi",
    "shilu_1100": "Shi",
    "epitaph_for_emperor_xingzong": "Xing",
    "xingzong": "Xing",
    "xing": "Xing",
    "epitaph_for_xiao_linggong": "Ling",
    "ling": "Ling",
    "epitaph_for_prince_of_xu": "Xu",
    "xu": "Xu",
    "epitaph_for_xiao_zhonggong": "Zhong",
    "zhong": "Zhong",
    "epitaph_for_gu_yelu": "Gu",
    "gu": "Gu",
    "epitaph_for_xiao_chala_excerpt": "Chala",
    "xiaochala_1113_excerpt": "Chala",
    "xiaochala": "Chala",
    "chala": "Chala",
}


def normalize_doc_siglum(token: str) -> str:
    """Normalize a document ID, short_id, or siglum to its canonical provenance siglum."""
    t = token.strip()
    if not t:
        return ""
    return DOC_SIGLUM_ALIASES.get(t.lower(), t)


def normalize_doc_sigla(sigla: Iterable[str] | None) -> set[str]:
    """Normalize an iterable of document IDs/sigla to canonical provenance sigla."""
    if not sigla:
        return set()
    return {s for item in sigla if (s := normalize_doc_siglum(str(item)))}


# Module-level caches for heavy JSON resources (read-only)
_ROOT_LEXICON_CACHE: dict[str, Any] | None = None
_ONOMASTICON_CACHE: dict[str, Any] | None = None


def load_scholarly_root_lexicon(path: pathlib.Path | None = None) -> dict[str, Any]:
    """Load EXP18 provenance-tagged scholarly root & phrase lexicon (read-only)."""
    global _ROOT_LEXICON_CACHE
    if path is None and _ROOT_LEXICON_CACHE is not None:
        return _ROOT_LEXICON_CACHE
    target = path or (PROCESSED / "khitan_root_lexicon.json")
    if not target.exists():
        return {"scholarly_roots": {}, "scholarly_phrases": [], "pos_predictions_recurring_stems": {}}
    data = json.loads(target.read_text(encoding="utf-8"))
    if path is None:
        _ROOT_LEXICON_CACHE = data
    return data


def load_liao_jin_onomasticon(path: pathlib.Path | None = None) -> dict[str, Any]:
    """Load EXP17 Liao Shi / Jin Shi historical onomasticon with Liao LMC phonology (read-only)."""
    global _ONOMASTICON_CACHE
    if path is None and _ONOMASTICON_CACHE is not None:
        return _ONOMASTICON_CACHE
    target = path or (PROCESSED / "liao_jin_onomasticon.json")
    if not target.exists():
        return {"entries": []}
    data = json.loads(target.read_text(encoding="utf-8"))
    if path is None:
        _ONOMASTICON_CACHE = data
    return data


# Liao LMC phonological matching helpers (aligned with EXP17 low-FPR 3-4 block tier)
_KSS_VOWELS = set("aeiouöü")
_LIAO_ONSET_COMPAT: dict[tuple[str, str], float] = {
    ("LAB_STOP", "LAB_FRIC"): 0.85,
    ("LAB_FRIC", "LAB_STOP"): 0.85,
    ("ALV_SIB", "PAL_SIB"): 0.82,
    ("PAL_SIB", "ALV_SIB"): 0.82,
    ("VEL_FRIC", "ZERO"): 0.58,
    ("ZERO", "VEL_FRIC"): 0.58,
    ("VEL_NAS", "ZERO"): 0.68,
    ("ZERO", "VEL_NAS"): 0.68,
    ("VEL_STOP", "VEL_FRIC"): 0.62,
    ("VEL_FRIC", "VEL_STOP"): 0.62,
    ("VEL_FRIC", "ALV_SIB"): 0.55,
    ("ALV_SIB", "VEL_FRIC"): 0.55,
    ("COR_NAS", "LIQ"): 0.60,
    ("LIQ", "COR_NAS"): 0.60,
}
_LIAO_VOICING_TRANS = str.maketrans("bdgqzxh", "ptkcsjj")
_LIAO_FEAT_CACHE: dict[str, tuple[str, str, str, frozenset[str], bool, str, str]] = {}
_LIAO_SIM_CACHE: dict[tuple[str, str], float] = {}


def _collapse_kss_phonetics(unit_readings: list[str]) -> str:
    """Collapse KSS (C)V->VC vowel-overlapping spellings into a single Liao-comparable syllable."""
    res = ""
    for part in unit_readings:
        p = re.sub(r"[^a-zöü]", "", part.lower())
        if not p:
            continue
        if not res:
            res = p
            continue
        if len(res) >= 2 and len(p) >= 2 and res[-2:] == p[:2] and all(c in _KSS_VOWELS for c in p[:2]):
            res = res + p[2:]
        elif res[-1] in _KSS_VOWELS and p[0] == res[-1]:
            res = res + p[1:]
        elif (
            (res.endswith(("au", "eu", "iu", "ü")) and p.startswith("u"))
            or (res.endswith("ie") and p.startswith("e"))
            or (res.endswith("ia") and p.startswith("a"))
            or (res.endswith("ö") and p.startswith("o"))
        ):
            res = res + p[1:]
        else:
            res = res + p
    return re.sub(r"([aeiouöü])\1+", r"\1", res)


def _is_plausible_cn_syllable_block(collapsed: str, n_units: int) -> bool:
    """Return True if a collapsed Khitan stem plausibly transcribes a single Chinese syllable."""
    if not collapsed or n_units > 4 or len(collapsed) > 7:
        return False
    v_runs = re.findall(r"[aeiouöüy]+", collapsed)
    if len(v_runs) > 2:
        return False
    if len(v_runs) == 2 and len(collapsed) > 5:
        return False
    return True


def _liao_syl_feat(syl: str) -> tuple[str, str, str, frozenset[str], bool, str, str]:
    cached = _LIAO_FEAT_CACHE.get(syl)
    if cached is not None:
        return cached
    s = syl.lower()
    if not s:
        feat = ("ZERO", "", "", frozenset(), False, "OPEN", "")
        _LIAO_FEAT_CACHE[syl] = feat
        return feat
    if s.startswith("ng"):
        oclass, rest = "VEL_NAS", s[2:]
    elif s.startswith(("zh", "ch", "sh")):
        oclass, rest = "PAL_SIB", s[2:]
    elif s.startswith(("ts", "dz")):
        oclass, rest = "ALV_SIB", s[2:]
    elif s[0] in "zcs":
        oclass, rest = "ALV_SIB", s[1:]
    elif s[0] == "j":
        oclass, rest = "PAL_SIB", s[1:]
    elif s[0] in "pb":
        oclass, rest = "LAB_STOP", s[1:]
    elif s[0] in "fv":
        oclass, rest = "LAB_FRIC", s[1:]
    elif s[0] == "m":
        oclass, rest = "LAB_NAS", s[1:]
    elif s[0] in "td":
        oclass, rest = "COR_STOP", s[1:]
    elif s[0] == "n":
        oclass, rest = "COR_NAS", s[1:]
    elif s[0] in "lr":
        oclass, rest = "LIQ", s[1:]
    elif s[0] in "kgq":
        oclass, rest = "VEL_STOP", s[1:]
    elif s[0] in "xh":
        oclass, rest = "VEL_FRIC", s[1:]
    elif s[0] in "yw":
        oclass, rest = "ZERO", s[1:]
    elif s[0] in _KSS_VOWELS:
        oclass, rest = "ZERO", s
    else:
        oclass, rest = "OTH", s[1:]

    if rest.endswith("ng"):
        nuc, cclass = rest[:-2], "NG"
    elif rest.endswith("m"):
        nuc, cclass = rest[:-1], "M"
    elif rest.endswith("n"):
        nuc, cclass = rest[:-1], "N"
    elif rest and rest[-1] in "ptkbdghr":
        nuc, cclass = rest[:-1], "ENT"
    elif rest and rest[-1] == "l":
        nuc, cclass = rest[:-1], "LIQ_C"
    else:
        nuc, cclass = rest, "OPEN"
    nuc = re.sub(r"[^aeiouöüyw]", "", nuc)
    has_fr = ("ö" in nuc) or ("ü" in nuc)
    nplain = nuc.replace("ö", "o").replace("ü", "u").replace("y", "i").replace("w", "u")
    vnorm = s.replace("ö", "o").replace("ü", "u").translate(_LIAO_VOICING_TRANS)
    feat = (oclass, nuc, nplain, frozenset(nplain), has_fr, cclass, vnorm)
    _LIAO_FEAT_CACHE[syl] = feat
    return feat


def _liao_syllable_similarity(kss_syl: str, liao_syl: str) -> float:
    """Liao LMC <-> Khitan syllable similarity matching EXP17 phonology."""
    key = (kss_syl, liao_syl)
    cached = _LIAO_SIM_CACHE.get(key)
    if cached is not None:
        return cached
    if not kss_syl or not liao_syl:
        return 0.0
    if kss_syl == liao_syl:
        _LIAO_SIM_CACHE[key] = 1.0
        return 1.0
    oca, nraw_a, na, sa, fra, ca, va = _liao_syl_feat(kss_syl)
    ocb, nraw_b, nb, sb, frb, cb, vb = _liao_syl_feat(liao_syl)
    if oca == ocb:
        onset_score = 1.0
    else:
        onset_score = _LIAO_ONSET_COMPAT.get((oca, ocb), 0.0)
        if onset_score == 0.0:
            _LIAO_SIM_CACHE[key] = 0.0
            return 0.0

    if not na or not nb:
        v_score = 0.35
    elif na == nb:
        v_score = 1.0 if (fra == frb) else 0.92
    elif sa & sb:
        v_score = 0.78 if (fra == frb) else 0.70
    elif (sa & {"o", "u"}) and (sb & {"o", "u"}):
        v_score = 0.72
    elif (sa & {"e", "i"}) and (sb & {"e", "i"}):
        v_score = 0.66
    else:
        v_score = 0.15

    if ca == cb:
        coda_score = 1.0
    elif {ca, cb} <= {"N", "M"}:
        coda_score = 0.78
    elif {ca, cb} <= {"N", "NG"}:
        coda_score = 0.72
    elif {ca, cb} <= {"ENT", "LIQ_C"}:
        coda_score = 0.80
    elif {ca, cb} <= {"ENT", "OPEN"}:
        coda_score = 0.55
    else:
        coda_score = 0.20

    ed = _edit_similarity(va, vb)
    score = round(0.40 * onset_score + 0.25 * v_score + 0.15 * coda_score + 0.20 * ed, 4)
    _LIAO_SIM_CACHE[key] = score
    return score


# Concise scholarly EN -> PL fallback dictionary for frequent roots from EXP18
_EN_TO_PL_FALLBACK: dict[str, str] = {
    "to pass away, die (honorific)": "zmarł / odszedł (hon.)",
    "to die, to expire, to finish (hon)": "zmarł / zakończył życie (hon.)",
    "to die": "umrzeć",
    "not exist, die": "nie istnieć / umrzeć",
    "to be": "być",
    "was": "był",
    "was giving": "dawał / nadał",
    "to grant, to give (a title)": "nadać (tytuł)",
    "to arrive to": "przybyć do",
    "live somewhere, reside": "mieszkać / przebywać",
    "to mourn": "opłakiwać",
    "to kill, being killed": "zabić",
    "to bear, give birth to": "zrodzić / urodzić",
    "had managed, had organized": "zarządzał / zorganizował",
    "recorded, was recorded?": "zapisany",
    "elder sister, honorific": "starsza siostra (hon.)",
    "elder brother": "starszy brat",
    "great grand child": "prawnuk",
    "all descendants": "wszyscy potomkowie",
    "wives": "żony / małżonki",
    "of the wife": "żony",
    "wife": "żona",
    "spouse": "małżonek / małżonka",
    "husband": "mąż",
    "father": "ojciec",
    "court attendant, courtier, langjun": "dworzanin / dostojnik (shari)",
    "tribal chief, plural": "wodzowie plemienni",
    "heir ?": "dziedzic (?)",
    "slave, bondsman": "sługa / poddany",
    "people": "lud / ludzie",
    "body, oneself, person, incarnation": "ciało / sam / osoba",
    "water": "woda",
    "life, breath": "życie / tchnienie",
    "harmony": "harmonia",
    "history": "historia / kronika",
    "writing, book": "pismo / księga",
    "composition, composed (text)": "utwór / tekst ułożony",
    "writing, script": "pismo / tekst",
    "mausoleum, imperial tomb": "mauzoleum cesarskie",
    "dynasty": "dynastia / pokolenie",
    "region, area, section": "kraina / obszar",
    "door, household, family": "dom / rodzina",
    "south, southern": "południe / południowy",
    "north, northern": "północ / północny",
    "middle": "środek / środkowy",
    "black": "czarny",
    "two": "dwa / drugi",
    "three times": "trzy razy / trzeci",
    "begin(ning)": "początek",
    "(all) together, all": "wszyscy / razem",
    "that": "tamten / ten",
    "from this": "stąd / od tego",
    "a name": "imię własne",
    "a title": "tytuł",
    "a person": "osoba",
    "pains": "trud / cierpienie",
    "arrow, an administrative unit": "strzała / jednostka administracyjna",
    "jurchen, tribe name": "Dżurdżeni (plemię)",
    "order of years": "porządek lat",
    "put to peace, buried": "pochowany / spoczął w pokoju",
    "(ancestral) temple, shrine, monastery": "świątynia przodków / klasztor",
    "local officials": "lokalni urzędnicy",
    "palace hall": "sala pałacowa",
    "some times ago": "dawniej / przedtem",
    "to hunt": "polować",
    "travel, move": "podróżować / wyruszyć",
    "image, portrait": "wizerunek / posąg",
    "life, age, longevity": "życie / długowieczność",
    "call": "wezwać / polecić",
    "name of a prefecture": "nazwa prefektury",
    "ancient chinese administrative division name": "dawna prefektura chińska (Youjun)",
    "chinese": "chiński (Han)",
}

# Reader v3 expanded verified EN -> PL scholarly dictionary (used when enable_wsd=True)
_WSD_EN_TO_PL_V3: dict[str, str] = {
    **_EN_TO_PL_FALLBACK,
    "live somewhere, reside; sit": "mieszkać / siedzieć / przebywać",
    "grandson, grandchildren": "wnuk / wnuki",
    "grandchildren": "wnuki",
    "imperial court": "dwór cesarski",
    "eulogy, memorial": "elegia żałobna / memoriał",
    "coffin of an emperor": "trumna cesarska",
    "(the emperor) daozong (1055–1101)": "cesarz Daozong (1055–1101)",
    "longevity and prosperity": "era Shouchang (długowieczność i pomyślność)",
    "black rat (year)": "czarny szczur (rok cykliczny)",
    "early winter": "wczesna zima",
    "the four lakes": "cztery jeziora / cztery morza",
    "maternal uncles": "wujowie ze strony matki (klan Xiao)",
    "imperial son-in-law": "cesarski zięć (fuma)",
    "wives and their family, female family members": "żony i krewne rodu",
    "south-west": "południowy zachód",
    "north-west": "północny zachód",
    "south capital": "Południowa Stolica (Nanjing)",
    "left wing (of the army)": "lewe skrzydło (armii)",
    "right wing (of the army)": "prawe skrzydło (armii)",
    "to erect, set up, build": "wznieść / zbudować",
    "to exceed, to surpass": "przewyższać / przekraczać",
    "to unite, to govern, past perfect": "zjednoczyć / rządzić",
    "to unite, to govern": "zjednoczyć / rządzić",
    "to celebrate, congratulate": "świętować / składać gratulacje",
    "to accumulate": "gromadzić / zbierać",
    "earth, ground": "ziemia / grunt",
    "night": "noc",
    "spring": "wiosna",
    "summer": "lato",
    "princess": "księżniczka",
    "tablet": "tablica / inskrypcja",
    "goodness": "dobroć / cnota",
    "horizontal": "poziomy (klan boczny)",
    "ceremony, ritual": "ceremonia / obrzęd",
    "ceremony, ritual, “the way as done”": "ceremonia / obrzęd",
    "tomb, grave, mausoleum": "grobowiec / mogiła",
    "second, genitive": "drugi (dopełniacz)",
    "among, genitive": "pośród / między",
    "mourn": "opłakiwać",
    "imperial lineage": "ród cesarski / linia dynastyczna",
    "to be in charge etc": "zarządzać / sprawować urząd",
    "to be in charge": "zarządzać / sprawować urząd",
    "guard": "straż / gwardia",
    "monastery; temple, monastery": "klasztor / świątynia",
    "monastery": "klasztor / świątynia",
    "my; my, mine": "mój",
    "my, mine": "mój",
    "soon": "wkrótce / niebawem",
    "that year; in the same year": "tego samego roku",
    "that year": "tego roku",
    "young age; young, infant age": "młody wiek / dzieciństwo",
    "infant name, milk name": "imię dziecięce",
    "by imperial grace": "z łaski cesarskiej",
    "punitive officer": "komisarz ekspedycyjny (Zhaotao)",
    "investigation commissioner": "komisarz inspekcyjny (Caifang)",
    "emperor jingzong": "cesarz Jingzong",
    "the heir, the succeeding khan": "następca tronu / kagan",
    "as the inscription said": "jak głosi inskrypcja",
    "early, premature death, to die early": "przedwczesna śmierć",
    "official, minister; state man": "urzędnik / minister",
    "official, minister": "urzędnik / minister",
    "head of county, prefecture, county wang": "książę komanderii (Junwang)",
    "prime minister": "pierwszy minister",
    "commander-in-chief": "naczelny dowódca",
    "khitan": "Kitanowie / kitański",
    "simultaneous(ly), concurrent(ly)": "jednocześnie / równocześnie",
    "central": "środkowy / centralny",
    "time, occasion, while, interval": "czas / okazja / pora",
    "was meeting up": "spotkał się / stawił się",
    "reign title (tianqing, 1111–1120)": "era Tianqing (1111–1120)",
    "a reign title(1111-1118), heaven": "era Tianqing (1111–1120)",
    "a reign title (1085–1095)": "era Da'an (1085–1094)",
    "(according to) the (imperial) edict received": "zgodnie z otrzymanym edyktem cesarskim",
    "the son was in position to succeed": "syn objął następstwo",
    "the great mourning ceremony; temple ceremony": "wielka ceremonia żałobna / świątynna",
    "langjun of the bureau of seals and tallies": "dworzanin Urzędu Pieczęci i Znaków",
    "those two of them": "ci dwaj spośród nich",
    "second or midle ancestor, uncle": "drugi przodek / stryj",
    "second or middle ancestor, uncle": "drugi przodek / stryj",
    "birth father, own father": "rodzony ojciec",
    "these offices, titles": "te urzędy / tytuły",
    "the owner of the tombstone, genitive": "zmarły właściciel epitafium",
    "should not marry, not given in marriage": "nie wydana za mąż",
    "the district or prefecture shen": "prefektura Shen",
    "south side of a hill": "południowe zbocze / południe",
    "old, senior, chief, head": "starszy / naczelny / główny",
    "vice, deputy": "zastępca / wice-",
    "further, repeat(edly), again": "ponownie / wielokrotnie",
    "not exist, die, 2. disappear": "nie istnieć / zniknąć / umrzeć",
    "not exist, die": "nie istnieć / umrzeć",
    "nephew": "bratanek / siostrzeniec",
    "tatar": "Tatarzy (Zubu)",
    "tatar; tatar": "Tatarzy (Zubu)",
    "since his childhood, small": "od dzieciństwa / mały",
    "young, from his childhood": "młody / od dzieciństwa",
    "a reign year": "rok panowania",
    "fifth, feminine": "piąta (ż.)",
    "and, side by side, together": "razem / wspólnie / oraz",
    "to move away, change the position": "przenieść (się) / zmienić miejsce",
    "name of a prefecture, xian": "nazwa prefektury (Xian)",
    "hill, mountain": "wzgórze / góra",
    "during (?)": "podczas (?)",
    "during": "podczas",
    "copula, to be": "być / istnieć",
    "to be alive, to exist": "żyć / istnieć",
    "sadness, mourning": "smutek / żałoba",
    "palace": "pałac",
    "tomb": "grobowiec",
    "tribe name": "nazwa plemienia",
    "tribe name, genitive": "nazwa plemienia",
    "again": "ponownie / znów",
    "of the emperor": "cesarza / cesarski",
    "title": "tytuł",
    "title; title": "tytuł",
    "ancestor": "przodek",
    "ancestor; ancestor": "przodek",
    "famous (?)": "sławny (?)",
    "a person's name": "imię własne",
    "a persons name": "imię własne",
    "returning and arrived (official assessment)": "powrócił i przybył (ocena urzędowa)",
    "officers of the army": "oficerowie armii",
    "eldest son": "najstarszy syn",
    "son heir": "syn dziedzic",
    "daughter": "córka",
    "morning moon": "poranny księżyc",
    "morning dew": "poranna rosa",
    "blue stone": "błękitny kamień",
    "blood, blood relative, clansman, filial": "krewny krwi / współplemieniec",
    "the day of closing the tomb": "dzień zamknięcia grobowca",
    "cover up, close, burial ceremony": "zamknięcie grobowca / ceremonia pogrzebowa",
    "the closing ceremony (of the tomb)": "ceremonia zamknięcia grobowca",
    "envoy in palace, plural": "wysłannicy pałacowi",
    "the emperor taizong (926-947)": "cesarz Taizong (926–947)",
    "the emperor tianzuo (1101-1111)": "cesarz Tianzuo (1101–1125)",
    "chengtian empress dowager, genitive": "cesarzowa wdowa Chengtian",
    "a female title": "tytuł kobiecy",
    "duke of qin": "książę Qin (Qinguo Gong)",
    "duke of bin country": "książę Bin (Binguo Gong)",
    "(local) king of state chu": "król państwa Chu",
    "grand general; general-in-chief": "wielki generał",
    "prime/ great minister": "wielki pierwszy minister",
    "holy, sacred": "święty / sakralny",
    "to grant, to award": "nadać / obdarzyć",
    "granted, awarded": "nadany / obdarzony",
    "separate, discrete, detachment": "oddzielny / wydzielony oddział",
    "multiplication, reproduction": "rozmnożenie / liczne potomstwo",
    "an administrative unit, village": "jednostka administracyjna / wieś",
    "jurchen / gold": "Dżurdżeni / złoto",
    "soldiers, army, military": "żołnierze / armia / wojsko",
    "to meet with, call on": "spotkać się / odwiedzić",
    "autumn, fall": "jesień",
    "autumn, fall; autumn, fall": "jesień",
    "died": "zmarł",
    "to become ill, past tense": "zachorował",
    "to become ill": "zachorować",
    "holy, genitive": "święty / dostojny",
    "level, grade, rank": "stopień / ranga",
    "ordo-palace": "pałac / orda",
    "to exist; to be, to exist": "istnieć / być",
    "to exist": "istnieć / być",
    "spring, vernal": "wiosna",
    "summer, estival": "lato",
    "winter, hibernal": "zima",
}

# Known broken EXP18 auto-PL mismatches (PL string -> required EN keyword substrings to be valid)
_BROKEN_PL_GUARD: dict[str, tuple[str, ...]] = {
    "i, oraz": ("and", "together", "also", "plus"),
    "czerwony": ("red", "crimson", "scarlet", "bing"),
    "czarny": ("black", "dark", "ren/gui"),
    "niebieski": ("blue", "green", "azure", "cyan"),
    "syn": ("son", "child", "boy", "heir"),
    "być, istnieć": ("be", "exist", "copula", "was", "alive"),
    "wszystek, razem / północny": ("all", "together", "north"),
    "siedzieć, przebywać (sa'u-)": ("sit", "reside", "live"),
    "straż, oddział, zarządzać": ("guard", "charge", "office", "administer", "unit"),
    "czynić, budować / zima": ("make", "build", "do", "winter"),
    "uczyć się, pytać (sur-)": ("learn", "study", "ask", "inquire"),
    "oddzielić, rozdzielić (sal-)": ("separate", "divide", "split"),
    "łaska, rozkaz, zasługa": ("grace", "favor", "order", "merit", "edict"),
    "zachód / radość / tytuł": ("west", "joy", "title"),
    "zabić / złożyć, przyjąć": ("kill", "slay", "receive", "submit"),
    "żałoba, smutek / żałobny": ("mourn", "sad", "grief", "lament"),
    "zatrzymać, ustanowić / xianyong": ("stop", "hold", "establish", "xianyong"),
    "połączyć, zjednoczyć, poślubić (qolbo-)": ("unite", "join", "marry", "ally"),
    "niebieski, błękitny / klan": ("blue", "clan", "azure"),
    "mówić, czynić / jak": ("speak", "say", "do", "how"),
    "czynić, mówić / jasny": ("do", "say", "speak", "bright"),
    "wewnątrz, wewnętrzny (dotora)": ("inside", "inner", "interior"),
    "kraj / państwo": ("country", "state", "kingdom", "realm"),
    "państwo, kraj (guo) / biegnąć": ("country", "state", "run"),
    "rok; czarny": ("black", "rat", "year"),
}

# Raw dictionary boilerplate / exotic patterns to clean or penalize in WSD v3
_WSD_EXOTIC_REGEX = re.compile(
    r"dendrobium|orchidea|orchid|red-throated eagle|\bfalcon\b|to knead|"
    r"en exclamation|adopted to the ao-yan|adopted by the paternal uncle|"
    r"the som and the t-qó|\?\?+",
    re.I,
)


def _clean_scholarly_gloss_en(raw_en: str, wsd_clean: bool = False) -> str:
    """Clean raw EXP18 scholarly English gloss for concise interlinear & translation display."""
    s = (raw_en or "").strip()
    if not s:
        return ""
    # Strip leading uncertainty markers & numbered sense prefixes
    s = re.sub(r"^\?{2,}\s*", "", s)
    s = re.sub(r"^1\.\s*", "", s)
    # Strip trailing bibliographic citation tails (e.g., ', K91, beng 崩 C449, ?to Mo...')
    s = re.split(r",\s*(?:K\d+|C\d+|\d+x\b|\?to\s+Mo|cf\.\s+Mo)", s, maxsplit=1)[0]
    s = re.split(r"\s+(?:K\d+|C\d+)\b", s, maxsplit=1)[0]
    if wsd_clean:
        # Clean noisy raw dictionary boilerplate, double question marks, and typos
        s = re.sub(r"^en exclamation,\s*a cry,\s*", "", s, flags=re.I)
        s = re.sub(r"\s*,\s*see above.*$", "", s, flags=re.I)
        s = re.sub(r"\s*\?\?+", " (?)", s)
        s = re.sub(r"^\?\s*([A-Za-z])", r"\1 (?)", s)
        s = re.sub(r";\s*to supress\b", "", s, flags=re.I)
        s = re.sub(r",\s*dative-locative\b", "", s, flags=re.I)
        s = re.sub(r"\ba reign title\(1111-1118\),\s*Heaven\b", "reign title (Tianqing, 1111–1120)", s, flags=re.I)
        s = re.sub(r"\b“was returning and arrived” a general assessment.*$", "returning and arrived (official assessment)", s, flags=re.I)
        s = re.sub(r"\bthe offical dip.*$", "", s, flags=re.I)
        s = re.sub(r"\s*\(\s*$", "", s)
        s = re.sub(r"\s{2,}", " ", s)
    # Keep first primary sense if semicolon list is overly long
    if len(s) > 58 and ";" in s:
        s = s.split(";")[0].strip()
    s = s.strip(" ,;:")
    if len(s) > 62:
        s = s[:59].rstrip(" ,;:") + "…"
    return s


def _pl_matches_en_semantic_guard(en_low: str, pl_low: str) -> bool:
    """Return False if raw EXP18 Polish gloss is a known homophone/keyword mismatch for clean_en."""
    # Exact verified v3 EN -> PL dictionary match is always valid
    v3_exact = _WSD_EN_TO_PL_V3.get(en_low)
    if v3_exact and v3_exact.lower() == pl_low:
        return True
    # Never allow 'i, oraz' unless EN is actually a conjunction
    if pl_low == "i, oraz" or pl_low.endswith("; i, oraz"):
        if not (en_low.startswith("and") or en_low in ("and, also", "and, side by side, together")):
            return False
    # Never allow 'syn' for 'son-in-law'
    if pl_low == "syn" and "son-in-law" in en_low:
        return False
    # Never allow bare 'cesarz' for 'coffin of an emperor' or named emperors
    if pl_low == "cesarz" and ("coffin" in en_low or "daozong" in en_low or "jingzong" in en_low or "taizong" in en_low or "tianzuo" in en_low):
        return False
    # Check explicit broken-PL map
    if pl_low in _BROKEN_PL_GUARD:
        req_words = _BROKEN_PL_GUARD[pl_low]
        if not any(w in en_low for w in req_words):
            return False
    # Guard against multi-homophone PL strings (e.g. 'a / b / c') when EN is a single simple word
    if " / " in pl_low and len(pl_low.split(" / ")) >= 3 and ";" not in en_low and "/" not in en_low and "," not in en_low:
        return False
    return True


def _select_scholarly_gloss_pl(clean_en: str, raw_pl: str, strict_parity: bool = False) -> str:
    """Return a clean, consistent Polish gloss matching clean_en without fabricating."""
    en_low = clean_en.lower().strip()
    lut = _WSD_EN_TO_PL_V3 if strict_parity else _EN_TO_PL_FALLBACK
    if en_low in lut:
        return lut[en_low]
    semi_first = en_low.split(";")[0].strip()
    if semi_first in lut:
        return lut[semi_first]
    first_clause = semi_first.split(",")[0].strip()
    if first_clause in lut:
        return lut[first_clause]
    pl = (raw_pl or "").strip()
    if pl and "[EN]" not in pl and len(pl) <= 55:
        if strict_parity and not _pl_matches_en_semantic_guard(en_low, pl.lower()):
            return f"{clean_en} [EN]"
        # Guard against mismatched homophone Polish glosses where EN is clear simple noun
        if en_low == "water" and "woda" not in pl.lower():
            return "woda"
        if en_low == "to die" and "umrz" not in pl.lower() and "zmar" not in pl.lower():
            return "umrzeć"
        if en_low == "south, southern" and "połud" not in pl.lower():
            return "południe / południowy"
        return pl.split("/")[0].strip() if len(pl) > 42 else pl
    return f"{clean_en} [EN]"


# ---------------------------------------------------------------------------
# Reader v3 Deterministic 4-Signal Contextual WSD Tables (EXP24)
# ---------------------------------------------------------------------------
WSD_VERBAL_MORPH_TAGS: frozenset[str] = frozenset({
    "PST/CVB", "CAUS-PST", "PROG-CAUS-PST", "CAUS.FUT", "PASS",
    "CVB", "PTCP", "CAUS", "CAUS/PTCP", "CAUS-PTCP", "CAUS-PTCP-GEN", "CAUS-PTCP.GEN",
})
WSD_STRONG_VERBAL_TAGS: frozenset[str] = frozenset({
    "PST/CVB", "CAUS-PST", "PROG-CAUS-PST", "CAUS.FUT", "PASS", "CVB",
})
WSD_NOMINAL_MORPH_TAGS: frozenset[str] = frozenset({
    "GEN", "DAT.LOC", "INS", "ACC/GEN", "PL", "POSS/ADJ",
})

WSD_DOMAIN_KEYWORDS: dict[str, frozenset[str]] = {
    "COURT_TITLE": frozenset({
        "title", "emperor", "empress", "prince", "duke", "minister", "shangshu", "zhongshu",
        "shizhong", "taishi", "situ", "shari", "courtier", "official", "imperial", "palace",
        "ordu", "hall", "court", "edict", "order", "seal", "bureau", "governor", "prefect",
        "director", "commissioner", "chancellor", "councillor", "wang", "gong", "office",
        "state", "country", "dynasty", "reign", "rule", "writing", "record", "compose",
    }),
    "MILITARY": frozenset({
        "military", "army", "general", "marshal", "commander", "dutong", "shumi", "jiedushi",
        "zhaotao", "punitive", "infantry", "division", "wing", "left", "right", "guard",
        "war", "troops", "dragon", "tiger", "camp", "subdue", "borderland",
    }),
    "CALENDAR_DATE": frozenset({
        "calendar", "era", "year", "month", "day", "sexagenary", "zodiac", "numeral",
        "winter", "spring", "summer", "autumn", "season", "time", "first", "middle",
        "half", "date", "age", "color", "rat", "ox", "tiger", "hare", "dragon", "snake",
        "horse", "sheep", "monkey", "rooster", "dog", "pig",
    }),
    "OBITUARY_MOURNING": frozenset({
        "die", "died", "death", "mourn", "grief", "lament", "tomb", "mausoleum", "burial",
        "bury", "coffin", "eulogy", "elegy", "epitaph", "age", "life", "longevity",
        "pass_away", "eternal", "blessing", "temple", "ancestor",
    }),
    "KINSHIP_GENEALOGY": frozenset({
        "son", "child", "daughter", "wife", "lady", "mother", "father", "brother", "sister",
        "uncle", "maternal_uncles", "grandson", "descendant", "spouse", "husband", "clan",
        "yelu", "xiao", "family", "household", "lineage", "heir", "marry", "born", "nephew",
        "son-in-law", "princess", "tent", "house",
    }),
    "GEOGRAPHY_TRAVEL": frozenset({
        "region", "borderland", "mountain", "river", "water", "capital", "prefecture",
        "place", "east", "south", "west", "north", "path", "way", "travel", "move",
        "arrive", "return", "hunt", "corridor", "hall", "qianling", "liangshan", "tang",
        "peace", "affair", "forest", "lake",
    }),
    "EULOGY_POETRY": frozenset({
        "heaven", "earth", "sun", "moon", "bright", "harmony", "good", "great", "sacred",
        "holy", "ritual", "ceremony", "virtue", "blessing", "eternal", "history", "script",
        "write", "inscribe", "compose", "know", "praise",
    }),
}

# Curated Multi-Sense Inventory for Recurring Polysemous / Homophonic Khitan Stems.
# Every sense carries verified EN + PL parity, POS, domains, concept tags, prior, and consensus tier.
# Zero document-specific leakage: strictly general published Khitan philology (Kane 2009 / WJ 2010 / CWJ 2017 / RT 2026).
POLYSEMOUS_SENSE_INVENTORY: dict[str, dict[str, Any]] = {
    "hur.u": {
        "high_homophony": False,
        "senses": [
            {
                "id": "guard_office",
                "en": "guard / office / be in charge",
                "pl": "straż / urząd / zarządzać",
                "pos": "NOUN_OR_VERB",
                "domains": {"COURT_TITLE", "MILITARY", "EULOGY_POETRY", "GEOGRAPHY_TRAVEL"},
                "tags": ["guard", "office", "military", "administer"],
                "priority": 1.3,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "orchid_exotic",
                "en": "dendrobium (orchid)",
                "pl": "dendrobium (storczyk)",
                "pos": "NOUN",
                "domains": set(),
                "tags": ["plant"],
                "priority": -2.5,
                "is_exotic": True,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "hur.u.ur.bun": {
        "high_homophony": False,
        "senses": [
            {
                "id": "in_charge",
                "en": "be in charge / administer",
                "pl": "zarządzać / sprawować urząd",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "MILITARY", "EULOGY_POETRY"},
                "tags": ["administer", "office", "charge"],
                "priority": 1.3,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "eu": {
        "high_homophony": False,
        "senses": [
            {
                "id": "age_eu_ur",
                "en": "age / years of life",
                "pl": "wiek / lata życia",
                "pos": "NOUN",
                "domains": {"CALENDAR_DATE", "OBITUARY_MOURNING"},
                "tags": ["age", "year", "life"],
                "priority": 0.7,
                "morph_boost": {"INS": 3.4},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "die_obituary",
                "en": "to die / pass away",
                "pl": "umrzeć / odejść",
                "pos": "VERB",
                "domains": {"OBITUARY_MOURNING"},
                "tags": ["die", "death"],
                "priority": 0.9,
                "morph_boost": {"PST/CVB": 2.4, "CAUS-PST": 2.2, "CVB": 1.8, "PASS": 1.5},
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
            {
                "id": "without_none",
                "en": "without / none / non-existent",
                "pl": "brak / bez / nieobecny",
                "pos": "PARTICLE",
                "domains": {"GEOGRAPHY_TRAVEL", "COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["negation", "none"],
                "priority": 0.75,
                "morph_boost": {"GEN": 2.2},
                "neighbor_boost_tags": {"peace", "affair", "region", "borderland"},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "so": {
        "high_homophony": False,
        "senses": [
            {
                "id": "sit_reside",
                "en": "sit / reside / hold seat (sa'u-)",
                "pl": "siedzieć / przebywać / zasiadać (sa'u-)",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "GEOGRAPHY_TRAVEL", "EULOGY_POETRY", "OBITUARY_MOURNING"},
                "tags": ["sit", "reside"],
                "priority": 1.2,
                "morph_boost": {"PTCP": 2.5, "PST/CVB": 2.5, "CVB": 2.0, "CAUS": 2.0, "GEN": 0.6},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "great_so",
                "en": "great / eminent",
                "pl": "wielki / znakomity",
                "pos": "ADJ",
                "domains": {"EULOGY_POETRY", "COURT_TITLE"},
                "tags": ["great"],
                "priority": 0.45,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "ho": {
        "high_homophony": False,
        "senses": [
            {
                "id": "unite_caus",
                "en": "unite / gather / join together",
                "pl": "zjednoczyć / zgromadzić / połączyć",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "MILITARY", "EULOGY_POETRY", "GEOGRAPHY_TRAVEL"},
                "tags": ["unite", "gather", "together"],
                "priority": 1.1,
                "morph_boost": {"CAUS": 2.6, "PTCP": 2.0, "CAUS-PTCP": 2.6, "PST/CVB": 2.4},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "body_oneself",
                "en": "body / oneself / in person",
                "pl": "ciało / sam / osobiście",
                "pos": "NOUN",
                "domains": {"EULOGY_POETRY", "KINSHIP_GENEALOGY", "OBITUARY_MOURNING", "COURT_TITLE"},
                "tags": ["body", "person", "self"],
                "priority": 0.95,
                "morph_boost": {"INS": 1.5, "DAT.LOC": 1.2, "GEN": 0.8},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "all_north",
                "en": "all / together / north",
                "pl": "wszyscy / razem / północ",
                "pos": "ADV",
                "domains": {"MILITARY", "GEOGRAPHY_TRAVEL"},
                "tags": ["all", "together", "north"],
                "priority": 0.75,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "au": {
        "high_homophony": False,
        "senses": [
            {
                "id": "take_marry",
                "en": "take / marry / receive (ab-)",
                "pl": "wziąć / poślubić / otrzymać (ab-)",
                "pos": "VERB",
                "domains": {"KINSHIP_GENEALOGY", "COURT_TITLE", "MILITARY", "EULOGY_POETRY"},
                "tags": ["take", "marry", "receive"],
                "priority": 1.1,
                "morph_boost": {"PST/CVB": 3.0, "CAUS": 2.2, "CAUS-PST": 2.5, "CVB": 2.2, "PTCP": 2.0},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "elder_sister",
                "en": "elder sister (hon.)",
                "pl": "starsza siostra (hon.)",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["sister", "kinship"],
                "priority": 0.9,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "eu.ul": {
        "high_homophony": False,
        "senses": [
            {
                "id": "make_build",
                "en": "make / build / perform (üile-)",
                "pl": "czynić / budować / wykonywać (üile-)",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "OBITUARY_MOURNING", "GEOGRAPHY_TRAVEL"},
                "tags": ["make", "build", "do"],
                "priority": 1.15,
                "morph_boost": {"PST/CVB": 3.0, "CAUS": 2.5, "CAUS/PTCP": 2.5, "PTCP": 2.2, "CVB": 2.2},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "cloud_winter",
                "en": "cloud / winter",
                "pl": "chmura / zima",
                "pos": "NOUN",
                "domains": {"CALENDAR_DATE", "GEOGRAPHY_TRAVEL", "EULOGY_POETRY"},
                "tags": ["cloud", "winter"],
                "priority": 0.75,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "x.iu": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: x.iu (younger sister / xiu-homophone)]",
        "ambig_pl": "[niejednoznaczne: x.iu (młodsza siostra / homonim xiu)]",
        "senses": [
            {
                "id": "younger_sister",
                "en": "younger sister",
                "pl": "młodsza siostra",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["sister", "kinship"],
                "priority": 0.6,
                "forbid_morph": {"AGT/ATTR"},
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "s.en": {
        "high_homophony": False,
        "senses": [
            {
                "id": "life_longevity",
                "en": "life / age / longevity",
                "pl": "życie / długowieczność",
                "pos": "NOUN",
                "domains": {"OBITUARY_MOURNING", "CALENDAR_DATE", "EULOGY_POETRY", "KINSHIP_GENEALOGY"},
                "tags": ["life", "longevity", "age"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "good_noble",
                "en": "good / noble / virtuous",
                "pl": "dobry / szlachetny",
                "pos": "ADJ",
                "domains": {"COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["good", "noble"],
                "priority": 0.85,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "g.ui": {
        "high_homophony": False,
        "senses": [
            {
                "id": "state_guo",
                "en": "state / country (guo)",
                "pl": "państwo / kraj (guo)",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "MILITARY", "GEOGRAPHY_TRAVEL"},
                "tags": ["state", "country"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "personal_name",
                "en": "personal name (Gui)",
                "pl": "imię własne (Gui)",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["name", "person"],
                "priority": 0.8,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "po": {
        "high_homophony": False,
        "senses": [
            {
                "id": "time_era",
                "en": "time / era / season",
                "pl": "czas / okres",
                "pos": "NOUN",
                "domains": {"CALENDAR_DATE", "EULOGY_POETRY", "COURT_TITLE", "OBITUARY_MOURNING"},
                "tags": ["time", "era"],
                "priority": 1.2,
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
            {
                "id": "verbal_po",
                "en": "occur / pass / become (po-)",
                "pl": "wydarzyć się / przeminąć (po-)",
                "pos": "VERB",
                "domains": {"EULOGY_POETRY", "GEOGRAPHY_TRAVEL", "OBITUARY_MOURNING"},
                "tags": ["occur", "become"],
                "priority": 0.8,
                "morph_boost": {"PST/CVB": 2.8, "PTCP": 2.6, "CAUS": 2.2, "CVB": 2.2},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "p.o": {
        "high_homophony": False,
        "senses": [
            {
                "id": "time_era",
                "en": "time / era / season",
                "pl": "czas / okres",
                "pos": "NOUN",
                "domains": {"CALENDAR_DATE", "EULOGY_POETRY", "COURT_TITLE", "OBITUARY_MOURNING"},
                "tags": ["time", "era"],
                "priority": 1.2,
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
            {
                "id": "verbal_po",
                "en": "occur / pass / become (po-)",
                "pl": "wydarzyć się / przeminąć (po-)",
                "pos": "VERB",
                "domains": {"EULOGY_POETRY", "GEOGRAPHY_TRAVEL", "OBITUARY_MOURNING"},
                "tags": ["occur", "become"],
                "priority": 0.8,
                "morph_boost": {"PST/CVB": 2.8, "PTCP": 2.6, "CAUS": 2.2, "CVB": 2.2},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "t.bu": {
        "high_homophony": False,
        "senses": [
            {
                "id": "establish_appoint",
                "en": "establish / appoint / submit",
                "pl": "ustanowić / powołać / złożyć",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "MILITARY"},
                "tags": ["establish", "appoint"],
                "priority": 1.15,
                "morph_boost": {"PST/CVB": 2.8, "CAUS": 2.4, "CVB": 2.2, "PTCP": 2.0},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "person_tabuye",
                "en": "person / Tabuye",
                "pl": "osoba / Tabuye",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["person"],
                "priority": 0.7,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "t.ge": {
        "high_homophony": False,
        "senses": [
            {
                "id": "pass_away_speak",
                "en": "pass away / speak / say",
                "pl": "zmarł / powiedzieć / rzec",
                "pos": "VERB",
                "domains": {"OBITUARY_MOURNING", "EULOGY_POETRY", "COURT_TITLE"},
                "tags": ["die", "speak"],
                "priority": 1.05,
                "morph_boost": {"PST/CVB": 2.5, "CVB": 2.2, "CAUS": 2.0, "PTCP": 1.8},
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
            {
                "id": "south",
                "en": "south / southern",
                "pl": "południe / południowy",
                "pos": "ADJ",
                "domains": {"GEOGRAPHY_TRAVEL", "MILITARY"},
                "tags": ["south"],
                "priority": 0.85,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "t.ud": {
        "high_homophony": False,
        "senses": [
            {
                "id": "army_commander",
                "en": "army commander / provincial governor",
                "pl": "dowódca wojskowy / namiestnik",
                "pos": "TITLE",
                "domains": {"MILITARY", "COURT_TITLE"},
                "tags": ["commander", "military", "title"],
                "priority": 1.15,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "hold_establish",
                "en": "hold / establish / restrain",
                "pl": "zatrzymać / ustanowić",
                "pos": "VERB",
                "domains": {"EULOGY_POETRY", "COURT_TITLE"},
                "tags": ["hold", "establish"],
                "priority": 0.85,
                "morph_boost": {"PST/CVB": 2.4, "CAUS": 2.2, "CVB": 2.0, "PTCP": 1.8},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "ho.l.b": {
        "high_homophony": False,
        "senses": [
            {
                "id": "imperial_lineage",
                "en": "imperial lineage / allied clan",
                "pl": "ród cesarski / koligacja",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY", "COURT_TITLE"},
                "tags": ["lineage", "clan", "imperial"],
                "priority": 1.15,
                "morph_boost": {"GEN": 1.4},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "unite_marry",
                "en": "unite / join / marry (qolbo-)",
                "pl": "połączyć / zjednoczyć / poślubić (qolbo-)",
                "pos": "VERB",
                "domains": {"KINSHIP_GENEALOGY", "COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["unite", "marry"],
                "priority": 0.95,
                "morph_boost": {"PST/CVB": 2.5, "CAUS": 2.2, "CVB": 2.0, "PTCP": 1.8},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "g.en": {
        "high_homophony": False,
        "senses": [
            {
                "id": "mourn_grief",
                "en": "mourn / grief / mourning",
                "pl": "żałoba / opłakiwać",
                "pos": "VERB",
                "domains": {"OBITUARY_MOURNING", "EULOGY_POETRY"},
                "tags": ["mourn", "grief"],
                "priority": 1.15,
                "morph_boost": {"CAUS-PTCP.GEN": 2.2, "CAUS": 1.8, "PST/CVB": 2.0},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "record_gen",
                "en": "record / inscribe",
                "pl": "zapisać / odnotować",
                "pos": "VERB",
                "domains": {"COURT_TITLE"},
                "tags": ["record"],
                "priority": 0.6,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "s.al": {
        "high_homophony": False,
        "senses": [
            {
                "id": "mountain_range",
                "en": "mountain range / ridge",
                "pl": "pasmo górskie",
                "pos": "NOUN",
                "domains": {"GEOGRAPHY_TRAVEL", "EULOGY_POETRY"},
                "tags": ["mountain"],
                "priority": 1.0,
                "morph_boost": {"PL": 1.4, "GEN": 1.0, "DAT.LOC": 1.0},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "divide_separate",
                "en": "separate / divide (sal-)",
                "pl": "oddzielić / rozdzielić (sal-)",
                "pos": "VERB",
                "domains": {"MILITARY", "EULOGY_POETRY"},
                "tags": ["divide", "separate"],
                "priority": 0.95,
                "morph_boost": {"PST/CVB": 2.6, "CAUS": 2.2, "CVB": 2.0, "PTCP": 1.8},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "x.s.ge": {
        "high_homophony": False,
        "senses": [
            {
                "id": "region_area",
                "en": "region / area / section",
                "pl": "kraina / obszar",
                "pos": "NOUN",
                "domains": {"GEOGRAPHY_TRAVEL", "MILITARY", "EULOGY_POETRY"},
                "tags": ["region", "area"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "imperial_grace",
                "en": "imperial grace / favor (kesig)",
                "pl": "łaska cesarska / przychylność (kesig)",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "OBITUARY_MOURNING"},
                "tags": ["grace", "favor", "imperial"],
                "priority": 0.95,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "x.s": {
        "high_homophony": False,
        "senses": [
            {
                "id": "side_region",
                "en": "side / region / area",
                "pl": "strona / obszar",
                "pos": "NOUN",
                "domains": {"GEOGRAPHY_TRAVEL", "EULOGY_POETRY"},
                "tags": ["region", "area"],
                "priority": 1.0,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "grace_merit",
                "en": "imperial grace / merit",
                "pl": "łaska / zasługa",
                "pos": "NOUN",
                "domains": {"COURT_TITLE"},
                "tags": ["grace", "merit"],
                "priority": 0.85,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "s.ur": {
        "high_homophony": False,
        "senses": [
            {
                "id": "learn_study",
                "en": "learn / study / inquire (sur-)",
                "pl": "uczyć się / pytać (sur-)",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["learn", "study"],
                "priority": 1.05,
                "morph_boost": {"PST/CVB": 2.4, "CAUS": 2.0, "CVB": 2.0, "PTCP": 1.8},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "provisional",
                "en": "provisional / temporary",
                "pl": "tymczasowy / przejściowy",
                "pos": "ADV",
                "domains": {"CALENDAR_DATE", "GEOGRAPHY_TRAVEL"},
                "tags": ["temporary"],
                "priority": 0.75,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "al": {
        "high_homophony": False,
        "senses": [
            {
                "id": "comprehend_know",
                "en": "know well / comprehend",
                "pl": "dobrze znać / rozumieć",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["know", "wise"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "slay_subdue",
                "en": "subdue / slay (al-)",
                "pl": "pokonać / zabić (al-)",
                "pos": "VERB",
                "domains": {"MILITARY", "OBITUARY_MOURNING"},
                "tags": ["kill", "subdue", "military"],
                "priority": 0.9,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "s.ung": {
        "high_homophony": False,
        "senses": [
            {
                "id": "zong_person",
                "en": "temple-name (-zong) / person",
                "pl": "imię świątynne (-zong) / osoba",
                "pos": "TITLE",
                "domains": {"COURT_TITLE", "KINSHIP_GENEALOGY", "EULOGY_POETRY"},
                "tags": ["temple_name", "person", "title"],
                "priority": 1.2,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "falcon_exotic",
                "en": "falcon",
                "pl": "sokół",
                "pos": "NOUN",
                "domains": set(),
                "tags": ["bird"],
                "priority": -2.5,
                "is_exotic": True,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "x.eu": {
        "high_homophony": False,
        "senses": [
            {
                "id": "hou_rear_empress",
                "en": "empress / rear / afterward (hou)",
                "pl": "cesarzowa / potem / tylny (hou)",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "OBITUARY_MOURNING", "KINSHIP_GENEALOGY"},
                "tags": ["empress", "after"],
                "priority": 1.0,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "eagle_exotic",
                "en": "throat / red-throated eagle",
                "pl": "gardło / orzeł",
                "pos": "NOUN",
                "domains": set(),
                "tags": ["bird"],
                "priority": -2.5,
                "is_exotic": True,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "l.iang.u": {
        "high_homophony": False,
        "senses": [
            {
                "id": "ceremony_lament",
                "en": "ceremony / ritual lament",
                "pl": "ceremonia / obrzęd żałobny",
                "pos": "NOUN",
                "domains": {"OBITUARY_MOURNING", "EULOGY_POETRY", "COURT_TITLE"},
                "tags": ["ceremony", "ritual", "lament"],
                "priority": 1.25,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "cu": {
        "high_homophony": False,
        "senses": [
            {
                "id": "accumulate_gather",
                "en": "accumulate / gather",
                "pl": "gromadzić / zbierać",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "OBITUARY_MOURNING"},
                "tags": ["accumulate", "gather"],
                "priority": 1.0,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "xi": {
        "high_homophony": False,
        "senses": [
            {
                "id": "chief_west",
                "en": "primary / chief / west",
                "pl": "główny / naczelny / zachód",
                "pos": "ADJ",
                "domains": {"COURT_TITLE", "GEOGRAPHY_TRAVEL", "EULOGY_POETRY", "KINSHIP_GENEALOGY"},
                "tags": ["chief", "west", "primary"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "adopted_exotic",
                "en": "adopted by paternal uncle",
                "pl": "adoptowany przez stryja",
                "pos": "VERB",
                "domains": set(),
                "tags": ["adopt"],
                "priority": -2.5,
                "is_exotic": True,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "nen": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: nen (name / verbal stem)]",
        "ambig_pl": "[niejednoznaczne: nen (imię / rdzeń czas.)]",
        "senses": [
            {
                "id": "aoyan_exotic",
                "en": "adopted to the Ao-yan family?",
                "pl": "adoptowany do rodu Ao-yan?",
                "pos": "NOUN",
                "domains": set(),
                "tags": ["adopt"],
                "priority": -2.5,
                "is_exotic": True,
                "require_domain": True,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "t.qo": {
        "high_homophony": False,
        "senses": [
            {
                "id": "governor_jiedu",
                "en": "military governor / official (jiedu-)",
                "pl": "komisarz wojskowy / urzędnik",
                "pos": "TITLE",
                "domains": {"COURT_TITLE", "MILITARY"},
                "tags": ["governor", "title", "official"],
                "priority": 1.1,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "ku.ka": {
        "high_homophony": False,
        "senses": [
            {
                "id": "guard_escort",
                "en": "guard / escort",
                "pl": "straż / gwardia",
                "pos": "NOUN",
                "domains": {"MILITARY", "COURT_TITLE"},
                "tags": ["guard", "military"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
            {
                "id": "blue_clan",
                "en": "blue / clan name",
                "pl": "niebieski / nazwa klanu",
                "pos": "ADJ",
                "domains": {"CALENDAR_DATE", "KINSHIP_GENEALOGY"},
                "tags": ["blue", "clan"],
                "priority": 0.8,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "ke": {
        "high_homophony": False,
        "senses": [
            {
                "id": "erect_build",
                "en": "erect / build / speak",
                "pl": "wznieść / zbudować / rzec",
                "pos": "VERB",
                "domains": {"GEOGRAPHY_TRAVEL", "COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["build", "speak"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "g.e": {
        "high_homophony": False,
        "senses": [
            {
                "id": "mourn_ge",
                "en": "mourn / lament",
                "pl": "opłakiwać / smucić się",
                "pos": "VERB",
                "domains": {"OBITUARY_MOURNING", "EULOGY_POETRY"},
                "tags": ["mourn"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "say_do",
                "en": "say / do (ge-)",
                "pl": "mówić / czynić (ge-)",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "KINSHIP_GENEALOGY"},
                "tags": ["speak", "do"],
                "priority": 0.9,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "n.ai.c": {
        "high_homophony": False,
        "senses": [
            {
                "id": "harmony_concord",
                "en": "harmony / concord / amicable",
                "pl": "harmonia / zgoda / przyjazny",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "KINSHIP_GENEALOGY"},
                "tags": ["harmony", "concord"],
                "priority": 1.15,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "t.od": {
        "high_homophony": False,
        "senses": [
            {
                "id": "die_end",
                "en": "pass away / end",
                "pl": "zmarł / zakończyć",
                "pos": "VERB",
                "domains": {"OBITUARY_MOURNING"},
                "tags": ["die", "death"],
                "priority": 1.0,
                "morph_boost": {"PST/CVB": 2.4, "CAUS/PTCP": 1.8},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "inside_inner",
                "en": "inside / inner (dotora)",
                "pl": "wewnątrz / wewnętrzny",
                "pos": "ADV",
                "domains": {"COURT_TITLE", "GEOGRAPHY_TRAVEL", "EULOGY_POETRY"},
                "tags": ["inner"],
                "priority": 0.85,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "x.zu": {
        "high_homophony": False,
        "senses": [
            {
                "id": "cross_proceed",
                "en": "cross / pass through / proceed",
                "pl": "przekroczyć / przejść / postępować",
                "pos": "VERB",
                "domains": {"GEOGRAPHY_TRAVEL", "MILITARY", "EULOGY_POETRY"},
                "tags": ["cross", "move"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "s.a.ri": {
        "high_homophony": False,
        "senses": [
            {
                "id": "shari_courtier",
                "en": "court attendant / Langjun (shari)",
                "pl": "dworzanin / dostojnik (shari)",
                "pos": "TITLE",
                "domains": {"COURT_TITLE", "MILITARY", "KINSHIP_GENEALOGY"},
                "tags": ["shari", "courtier", "minister", "title"],
                "priority": 1.25,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "n.ad": {
        "high_homophony": False,
        "senses": [
            {
                "id": "imperial_court",
                "en": "imperial court / audience",
                "pl": "dwór cesarski / audiencja",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "EULOGY_POETRY"},
                "tags": ["court", "palace", "imperial"],
                "priority": 1.0,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "attend_court",
                "en": "hold audience / attend court",
                "pl": "odbyć audiencję / służyć na dworze",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "OBITUARY_MOURNING"},
                "tags": ["court", "attend"],
                "priority": 0.9,
                "morph_boost": {"PASS": 2.8, "PST/CVB": 2.5, "CAUS": 2.0, "CVB": 2.0},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "p.u": {
        "high_homophony": False,
        "senses": [
            {
                "id": "was_copula",
                "en": "was / existed",
                "pl": "był / istniał",
                "pos": "VERB",
                "domains": {"EULOGY_POETRY", "OBITUARY_MOURNING"},
                "tags": ["copula", "be"],
                "priority": 0.95,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "deputy_office",
                "en": "deputy / office / father (fu)",
                "pl": "zastępca / urząd / ojciec (fu)",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "KINSHIP_GENEALOGY"},
                "tags": ["deputy", "office"],
                "priority": 0.9,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "ei": {
        "high_homophony": False,
        "senses": [
            {
                "id": "bright_shine",
                "en": "bright / shine / moonlight",
                "pl": "jasny / świecić / blask",
                "pos": "NOUN_OR_VERB",
                "domains": {"EULOGY_POETRY", "CALENDAR_DATE"},
                "tags": ["bright", "shine", "moon"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "n.u": {
        "high_homophony": False,
        "senses": [
            {
                "id": "servant_nu",
                "en": "servant / bondsman / Nu",
                "pl": "sługa / poddany / Nu",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY", "COURT_TITLE"},
                "tags": ["servant", "person"],
                "priority": 0.95,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "and_also",
                "en": "and / also",
                "pl": "i / także",
                "pos": "PARTICLE",
                "domains": {"EULOGY_POETRY", "OBITUARY_MOURNING"},
                "tags": ["and", "also"],
                "priority": 0.8,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "ren": {
        "high_homophony": False,
        "senses": [
            {
                "id": "household_family",
                "en": "household / family / person",
                "pl": "dom / rodzina / człowiek",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY", "COURT_TITLE"},
                "tags": ["family", "household", "person"],
                "priority": 1.0,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "govern_serve",
                "en": "govern / manage / serve",
                "pl": "rządzić / zarządzać / służyć",
                "pos": "VERB",
                "domains": {"COURT_TITLE", "EULOGY_POETRY", "MILITARY"},
                "tags": ["rule", "govern"],
                "priority": 0.95,
                "morph_boost": {"PST/CVB": 2.6, "CAUS": 2.2, "CAUS-PTCP.GEN": 2.2, "CVB": 2.0},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "s.yu": {
        "high_homophony": False,
        "senses": [
            {
                "id": "admin_unit",
                "en": "administrative unit / arrow / office",
                "pl": "jednostka administracyjna / strzała / urząd",
                "pos": "NOUN",
                "domains": {"MILITARY", "COURT_TITLE"},
                "tags": ["office", "unit", "military"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "da": {
        "high_homophony": False,
        "senses": [
            {
                "id": "great_da",
                "en": "great (da)",
                "pl": "wielki (da)",
                "pos": "ADJ",
                "domains": {"COURT_TITLE", "MILITARY", "EULOGY_POETRY", "KINSHIP_GENEALOGY"},
                "tags": ["great"],
                "priority": 1.25,
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
            {
                "id": "cover_follow_da",
                "en": "cover / close / follow (da-ha-)",
                "pl": "okryć / zamknąć / podążać",
                "pos": "VERB",
                "domains": {"OBITUARY_MOURNING", "EULOGY_POETRY"},
                "tags": ["cover", "close"],
                "priority": 0.7,
                "morph_boost": {"CAUS/PTCP": 2.8, "PST/CVB": 2.8, "CAUS": 2.5, "PTCP": 2.2},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "mo": {
        "high_homophony": False,
        "senses": [
            {
                "id": "great_mo",
                "en": "great / grand",
                "pl": "wielki",
                "pos": "ADJ",
                "domains": {"COURT_TITLE", "MILITARY", "EULOGY_POETRY"},
                "tags": ["great"],
                "priority": 1.05,
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
            {
                "id": "mother_mo",
                "en": "mother / lady",
                "pl": "matka / pani",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY", "OBITUARY_MOURNING"},
                "tags": ["mother", "woman"],
                "priority": 0.9,
                "neighbor_boost_tags": {"father", "son", "daughter", "empress", "wife", "child"},
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
        ],
    },
    # Ultra-short high-homophony 1-syllable stems (Signal 4 honest fallback when unsupported!)
    "u": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: u (water / verbal or particle homophone)]",
        "ambig_pl": "[niejednoznaczne: u (woda / homonim czas. lub part.)]",
        "senses": [
            {
                "id": "water_u",
                "en": "water",
                "pl": "woda",
                "pos": "NOUN",
                "domains": {"GEOGRAPHY_TRAVEL"},
                "tags": ["water"],
                "priority": 0.8,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CONFIRMED_BILINGUAL",
            },
        ],
    },
    "ri": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: ri (descendant / homophone)]",
        "ambig_pl": "[niejednoznaczne: ri (potomek / homonim)]",
        "senses": [
            {
                "id": "great_grandchild",
                "en": "great-grandchild / descendant",
                "pl": "prawnuk / potomek",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["descendant", "grandchild", "kinship"],
                "priority": 0.85,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "s.i": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: s.i (wife / office / west)]",
        "ambig_pl": "[niejednoznaczne: s.i (żona / urząd / zachód)]",
        "senses": [
            {
                "id": "wife_si",
                "en": "wife",
                "pl": "żona",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["wife", "woman"],
                "priority": 0.85,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "office_west_si",
                "en": "office / commissioner / west (shi/xi)",
                "pl": "urząd / komisarz / zachód",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "GEOGRAPHY_TRAVEL"},
                "tags": ["office", "west"],
                "priority": 0.8,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "l.i": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: l.i (prefecture Li / homophone)]",
        "ambig_pl": "[niejednoznaczne: l.i (prefektura Li / homonim)]",
        "senses": [
            {
                "id": "prefecture_li",
                "en": "prefecture Li (Liyang)",
                "pl": "prefektura Li (Liyang)",
                "pos": "NOUN",
                "domains": {"GEOGRAPHY_TRAVEL", "COURT_TITLE"},
                "tags": ["prefecture", "place"],
                "priority": 0.9,
                "neighbor_boost_tags": {"prefecture", "place", "mountain", "capital", "chief"},
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "li": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: li (envoy / verbal stem)]",
        "ambig_pl": "[niejednoznaczne: li (poseł / rdzeń czas.)]",
        "senses": [
            {
                "id": "envoy_li",
                "en": "envoy / return",
                "pl": "poseł / powrót",
                "pos": "NOUN",
                "domains": {"COURT_TITLE", "GEOGRAPHY_TRAVEL"},
                "tags": ["envoy"],
                "priority": 0.7,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "SINGLE_AUTHOR_PROPOSAL",
            },
        ],
    },
    "c.e": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: c.e (nephew / homophone)]",
        "ambig_pl": "[niejednoznaczne: c.e (bratanek / homonim)]",
        "senses": [
            {
                "id": "nephew_ce",
                "en": "nephew",
                "pl": "bratanek / siostrzeniec",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["nephew", "kinship"],
                "priority": 0.8,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
    "ji": {
        "high_homophony": True,
        "ambig_en": "[ambiguous: ji (among / heir)]",
        "ambig_pl": "[niejednoznaczne: ji (pośród / dziedzic)]",
        "senses": [
            {
                "id": "among_ji",
                "en": "among / within",
                "pl": "pośród / wewnątrz",
                "pos": "PARTICLE",
                "domains": {"GEOGRAPHY_TRAVEL", "EULOGY_POETRY", "COURT_TITLE"},
                "tags": ["among"],
                "priority": 0.9,
                "morph_boost": {"GEN": 1.6},
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
            {
                "id": "heir_ji",
                "en": "heir (?)",
                "pl": "dziedzic (?)",
                "pos": "NOUN",
                "domains": {"KINSHIP_GENEALOGY"},
                "tags": ["heir", "son"],
                "priority": 0.8,
                "require_domain": True,
                "is_exotic": False,
                "consensus_tier": "CROSS_AUTHOR_CONSENSUS",
            },
        ],
    },
}


def _format_onomasticon_gloss(entry: dict[str, Any]) -> tuple[str, str]:
    """Build clean EN & PL display glosses for a 3-4 block Liao/Jin onomasticon entry."""
    zh = entry["zh"]
    cat = entry["category"]
    raw_g = (entry.get("gloss") or "").strip()
    if raw_g and not raw_g.startswith(("official_title_", "toponym_", "person_", "era_")):
        en_clean = raw_g.replace("_", " ")
        en = f"{en_clean} ({zh})"
    elif cat == "OFFICIAL_TITLE":
        en = f"Liao/Jin Official Title ({zh})"
    elif cat == "PREFECTURE_TOPONYM":
        en = f"Liao/Jin Prefecture/Place ({zh})"
    elif cat == "REIGN_ERA_DYNASTY":
        en = f"Liao/Jin Imperial/Era ({zh})"
    else:
        en = f"Liao/Jin Name ({zh})"

    pl_cat = {
        "OFFICIAL_TITLE": "tytuł urzędowy Liao/Jin",
        "PREFECTURE_TOPONYM": "prefektura/miejsce Liao/Jin",
        "REIGN_ERA_DYNASTY": "tytuł cesarski/era Liao/Jin",
        "BIOGRAPHICAL_PERSON_CLAN": "imię/klan Liao/Jin",
    }.get(cat, "termin Liao/Jin")
    pl = f"{pl_cat} ({zh})"
    return en, pl


# ---------------------------------------------------------------------------
# 1. Helper functions for /ö,ü/ phonetic refinement & phonological matching
# ---------------------------------------------------------------------------
def apply_front_rounded_refinement(norm_reading: str, exp07_info: dict[str, Any] | None) -> str:
    """Apply EXP07 blind-validated front-rounded /ö,ü/ refinement to a Kane reading
    while leaving confirmed back-rounded /o,u/ untouched."""
    if not norm_reading or not exp07_info:
        return norm_reading
    subclass = exp07_info.get("inferred_ou_subclass", "")
    if subclass != "CANDIDATE_FRONT_ROUNDED_oe_ue":
        return norm_reading
    # Map o->ö, u->ü, iu->yü, yo->yö cleanly
    s = norm_reading
    if s == "iu":
        return "yü"
    if s == "yo":
        return "yö"
    s = s.replace("o", "ö").replace("u", "ü")
    return s


def _onset_class(syl: str) -> str:
    """Fine articulatory onset class to prevent cross-place Chinese false positives
    (e.g., velar stop g/k != velar fricative h/x != labial p/b/f/m)."""
    s = syl.lower()
    if not s:
        return "ZERO"
    if s[0] in "aeiouyöü":
        return "ZERO"
    if s.startswith(("sh", "ch", "zh", "ts", "dz", "c", "s", "z", "j")):
        return "SIB"
    if s[0] in "pbf":
        return "LAB_OBS"
    if s[0] in "m":
        return "LAB_NAS"
    if s[0] in "vw":
        return "LAB_GLIDE"
    if s[0] in "td":
        return "COR_OBS"
    if s[0] in "n":
        return "COR_NAS"
    if s[0] in "lr":
        return "LIQ"
    if s[0] in "kgq":
        return "VEL_OBS"
    if s[0] in "xh":
        return "VEL_FRIC"
    return "OTH"


def _edit_similarity(a: str, b: str) -> float:
    """Normalized Levenshtein similarity in [0.0, 1.0]."""
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if not la or not lb:
        return 0.0
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i] + [0] * lb
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    return 1.0 - prev[lb] / max(la, lb)


def _is_monosyllabic_stem(stem_kane: str, n_stem_units: int) -> bool:
    """Return True if a Khitan stem plausibly transcribes ONE Chinese syllable
    (1-3 glyphs, single vowel cluster, length <= 5 ASCII letters)."""
    if n_stem_units > 3 or "[" in stem_kane or "?" in stem_kane:
        return False
    flat = re.sub(r"[^a-z]", "", stem_kane.lower().replace("ö", "o").replace("ü", "u"))
    if not flat or len(flat) > 5:
        return False
    v_runs = re.findall(r"[aeiouy]+", flat)
    return len(v_runs) == 1


def _coda_class(syl: str) -> str:
    s = syl.lower()
    if not s:
        return ""
    if s.endswith("ng"):
        return "NG"
    if s[-1] in "nm":
        return "NAS"
    if s[-1] in "rl":
        return "LIQ"
    if s[-1] in "ptkdgbc":
        return "OBS"
    return "OPEN"


def _vowel_skeleton(syl: str) -> str:
    s = syl.lower().replace("ö", "o").replace("ü", "u").replace("y", "i")
    return "".join(c for c in s if c in "aeiou")


def _syllable_similarity(kss_syl: str, liao_syl: str) -> float:
    """Strict phonologically informed similarity between a monosyllabic Khitan block
    and a Baxter-Sagart Liao Early Mandarin syllable. Returns 0.0..1.0."""
    a = re.sub(r"[^a-z]", "", kss_syl.lower().replace("ö", "o").replace("ü", "u"))
    b = re.sub(r"[^a-z]", "", liao_syl.lower())
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    oc_a, oc_b = _onset_class(a), _onset_class(b)
    # Only allow exact onset class or documented Liao Early Mandarin lenition/glide pairs
    compat_pairs = {
        ("VEL_FRIC", "ZERO"), ("ZERO", "VEL_FRIC"),
        ("LAB_OBS", "LAB_GLIDE"), ("LAB_GLIDE", "LAB_OBS"),
    }
    if oc_a != oc_b and (oc_a, oc_b) not in compat_pairs:
        return 0.0
    onset_score = 1.0 if oc_a == oc_b else 0.65

    va, vb = _vowel_skeleton(a), _vowel_skeleton(b)
    if not va or not vb:
        v_score = 0.0
    elif va == vb:
        v_score = 1.0
    elif set(va) & set(vb):
        v_score = 0.72
    elif ({"o", "u"} & set(va)) and ({"o", "u"} & set(vb)):
        v_score = 0.65
    else:
        v_score = 0.10

    ca, cb = _coda_class(a), _coda_class(b)
    if ca == cb:
        coda_score = 1.0
    elif {ca, cb} <= {"NAS", "NG"}:
        coda_score = 0.75
    elif {ca, cb} <= {"OBS", "LIQ"}:
        coda_score = 0.75
    else:
        coda_score = 0.25

    # Normalize voicing pairs for edit similarity (p/b, t/d, k/g/q, c/z/j, x/h)
    def _voicing_norm(s: str) -> str:
        return s.translate(str.maketrans("bdgqzxh", "ptkcsjj"))

    ed = _edit_similarity(_voicing_norm(a), _voicing_norm(b))
    return round(0.35 * onset_score + 0.25 * v_score + 0.15 * coda_score + 0.25 * ed, 4)


def _strip_dots(reading: str) -> str:
    return reading.replace(".", "").replace("-", "").replace("?", "")


def _is_gap_token(tok: str) -> bool:
    if not tok:
        return True
    cleaned = tok.replace(FILLER_CHAR, "").replace(ZWJ, "")
    return bool(cleaned) and all(c in GAP_CHARS or c == "?" for c in cleaned)


def _has_partial_gap(tok: str) -> bool:
    return any(c in GAP_CHARS for c in tok) and any(is_kss(c) for c in tok)


# ---------------------------------------------------------------------------
# 2. Curated Dictionaries (Kane 2009 / WJ 2010 / Liao Shi / Jin Shi / RT 2026)
#    Strictly standard historical/scholarly Khitan & Liao-Jin vocabulary.
# ---------------------------------------------------------------------------

# Kane 2009 logogram English + Polish gloss table
LOGOGRAM_GLOSSES: dict[str, tuple[str, str]] = {
    "GREAT": ("great", "wielki"),
    "GOLD": ("gold / Jin", "złoto / Jin"),
    "GOLD♂": ("gold (masc.)", "złoto (m.)"),
    "HEAVEN": ("heaven / imperial", "niebo / cesarski"),
    "DAY": ("day / sun", "dzień / słońce"),
    "MONTH": ("month / moon", "miesiąc / księżyc"),
    "MOUNTAIN/TOMB": ("mountain / tomb", "góra / grobowiec"),
    "ABOVE, NORTH": ("north / above", "północ / góra"),
    "WEST": ("west", "zachód"),
    "REGION": ("region / borderland", "kraina / pogranicze"),
    "TENT": ("tent / imperial clan", "namiot / klan"),
    "RECORD": ("record / chronicle", "zapis / kronika"),
    "COMPOSE": ("compose / author", "ułożyć / skomponować"),
    "KNOW": ("know / administer", "znać / zarządzać"),
    "TEXT": ("text / document", "tekst / dokument"),
    "BORN": ("born / give birth", "urodzony / zrodzić"),
    "YOUNG": ("young / junior", "młody / młodszy"),
    "WHITE": ("white", "biały"),
    "WHITE♂": ("white (masc.)", "biały (m.)"),
    "REPEAT": ("[repeat]", "[powtórzenie]"),
    "ONE": ("one (1)", "jeden (1)"),
    "ONE♂": ("one (1, masc.)", "jeden (1, m.)"),
    "TWO": ("two (2)", "dwa (2)"),
    "TWO♂": ("two (2, masc.)", "dwa (2, m.)"),
    "THREE": ("three (3)", "trzy (3)"),
    "THREE♂": ("three (3, masc.)", "trzy (3, m.)"),
    "FOUR": ("four (4)", "cztery (4)"),
    "FOUR♂": ("four (4, masc.)", "cztery (4, m.)"),
    "FIVE": ("five (5)", "pięć (5)"),
    "FIVE♂": ("five (5, masc.)", "pięć (5, m.)"),
    "SIX": ("six (6)", "sześć (6)"),
    "SIX♂": ("six (6, masc.)", "sześć (6, m.)"),
    "SEVEN": ("seven (7)", "siedem (7)"),
    "EIGHT": ("eight (8)", "osiem (8)"),
    "EIGHT♂": ("eight (8, masc.)", "osiem (8, m.)"),
    "NINE": ("nine (9)", "dziewięć (9)"),
    "NINE♂": ("nine (9, masc.)", "dziewięć (9, m.)"),
    "TEN": ("ten (10)", "dziesięć (10)"),
    "TWENTY": ("twenty (20)", "dwadzieścia (20)"),
    "THIRTY": ("thirty (30)", "trzydzieści (30)"),
    "FORTY": ("forty (40)", "czterdzieści (40)"),
    "FIFTY": ("fifty (50)", "pięćdziesiąt (50)"),
    "SIXTY": ("sixty (60)", "sześćdziesiąt (60)"),
    "EIGHTY": ("eighty (80)", "osiemdziesiąt (80)"),
    "HUNDRED": ("hundred (100)", "sto (100)"),
    "THOUSAND": ("thousand (1000)", "tysiąc (1000)"),
    "TEN THOUSAND": ("ten thousand (10,000)", "dziesięć tysięcy (10 000)"),
    "BLESSING": ("blessing / fortune (qudug)", "błogosławieństwo / szczęście (qudug)"),
    "ETERNAL": ("eternal / long-lasting", "wieczny"),
    "WINE": ("wine / diligent (?)", "wino / pilny (?)"),
}

NUMERAL_VALUES: dict[str, int] = {
    "ONE": 1, "ONE♂": 1, "TWO": 2, "TWO♂": 2, "THREE": 3, "THREE♂": 3,
    "FOUR": 4, "FOUR♂": 4, "FIVE": 5, "FIVE♂": 5, "SIX": 6, "SIX♂": 6,
    "SEVEN": 7, "EIGHT": 8, "EIGHT♂": 8, "NINE": 9, "NINE♂": 9,
    "TEN": 10, "TWENTY": 20, "THIRTY": 30, "FORTY": 40, "FIFTY": 50,
    "SIXTY": 60, "EIGHTY": 80, "HUNDRED": 100, "THOUSAND": 1000,
    "TEN THOUSAND": 10000,
}

# Sexagenary Zodiac animals (by normalized stem or exact KSS reading pattern)
ZODIAC_PATTERNS: list[tuple[set[str], str, str, str]] = [
    ({"hus.hu", "?.hu", "hu.s.hu", "qu.hu"}, "rat", "szczur", "zi 子"),
    ({"uni", "u.ni", "un.i"}, "ox", "wół", "chou 丑"),
    ({"qa.ha.as", "qa.ha.er", "qa.ha.ar", "ta.s.qa"}, "tiger", "tygrys", "yin 寅"),
    ({"tau.li.a", "[FIVE].li.a", "t.au.li.a", "[FIVE].l.ia"}, "hare/rabbit", "zając", "mao 卯"),
    ({"lu", "l.u", "l.iu.ung", "l.ung"}, "dragon", "smok", "chen 辰"),
    ({"mu.ho.o", "mü.ho.o", "mu.qo.o", "m.u.ho"}, "snake", "wąż", "si 巳"),
    ({"mo.ri", "m.o.ri", "mö.ri"}, "horse", "koń", "wu 午"),
    ({"iam.a", "em.a", "im.a", "i.am.a"}, "sheep/goat", "koza/owca", "wei 未"),
    ({"p.o.o", "p.o.ho", "be.c.in"}, "monkey", "małpa", "shen 申"),
    ({"te.qo.a", "t.qo.a", "t.e.qo.a", "ta.qo.a"}, "rooster", "kogut", "you 酉"),
    ({"ni.qo", "n.i.qo", "ńi.qo", "n.qo"}, "dog", "pies", "xu 戌"),
    ({"u.i.g", "qa.qa.i", "m.u.qa"}, "pig", "świnia", "hai 亥"),
]

# Celestial stem colors (for sexagenary color+animal pairs)
COLOR_PATTERNS: list[tuple[set[str], str, str, str]] = [
    ({"s.iau.qu", "s.iau.qü", "s.iau.qú", "s.iau.ie", "s.iau.e"}, "blue/green (wood)", "niebiesko-zielony (drewno)", "jia/yi 甲/乙"),
    ({"l.iau.qu", "l.iau.qü", "l.iau.qú", "u.la.an"}, "red (fire)", "czerwony (ogień)", "bing/ding 丙/丁"),
    ({"[GOLD]", "[GOLD♂]", "s.i.ra", "sh.i.ra"}, "yellow/gold (earth)", "żółty/złoty (ziemia)", "wu/ji 戊/己"),
    ({"[WHITE]", "[WHITE♂]", "c.a.ga.an"}, "white (metal)", "biały (metal)", "geng/xin 庚/辛"),
    ({"yö.ü", "yo.u", "yo.iu", "yö.yü", "q.a.ra"}, "black (water)", "czarny (woda)", "ren/gui 壬/癸"),
]

# Established Core Khitan Lexicon (Kane 2009 / Wu & Janhunen 2010 / Róna-Tas 2026)
# Keyed by dot-joined Kane stem reading (lowercased, with [LOGO] tags preserved).
# Each entry: (en_gloss, pl_gloss, pos, concept_tags, tier_override)
CORE_KHITAN_LEXICON: dict[str, tuple[str, str, str, list[str], str]] = {
    # State, sovereignty, kinship
    "g.ur": ("state / country", "państwo / kraj", "N", ["state", "country"], TIER_A),
    "g.ür": ("state / country", "państwo / kraj", "N", ["state", "country"], TIER_A),
    "qa": ("emperor / khagan", "cesarz / kagan", "N", ["emperor"], TIER_A),
    "qa.an": ("emperor / khagan", "cesarz / kagan", "N", ["emperor"], TIER_A),
    "qa.ha": ("emperor / khagan", "cesarz / kagan", "N", ["emperor"], TIER_A),
    "qa.ha.an": ("emperor / khagan", "cesarz / kagan", "N", ["emperor"], TIER_A),
    "qa.ha.n": ("emperor / khagan", "cesarz / kagan", "N", ["emperor"], TIER_A),
    "qatun": ("empress / khatun", "cesarzowa", "N", ["empress"], TIER_A),
    "qa.tun": ("empress / khatun", "cesarzowa", "N", ["empress"], TIER_A),
    "neu.e": ("empress / lady", "cesarzowa / pani", "N", ["empress", "wife", "lady"], TIER_A),
    "ku": ("person / man", "człowiek", "N", ["person"], TIER_A),
    "ku.u": ("person / man", "człowiek", "N", ["person"], TIER_A),
    "ku.u.un": ("person / man", "człowiek", "N", ["person"], TIER_A),
    "ku.un": ("person / man", "człowiek", "N", ["person"], TIER_A),
    "ku.ud": ("people / men", "ludzie", "N", ["person"], TIER_A),
    "deu": ("younger brother", "młodszy brat", "N", ["brother"], TIER_A),
    "a.qa": ("elder brother", "starszy brat", "N", ["brother"], TIER_A),
    "a.ha": ("elder brother", "starszy brat", "N", ["brother"], TIER_A),
    "b.qo": ("son / child", "syn / dziecko", "N", ["son", "child"], TIER_A),
    "b.hu.an": ("sons / children", "synowie / dzieci", "N", ["son", "child"], TIER_A),
    "b.qo.an": ("sons / children", "synowie / dzieci", "N", ["son", "child"], TIER_A),
    "a.bu": ("father", "ojciec", "N", ["father"], TIER_A),
    "e.ce": ("father", "ojciec", "N", ["father"], TIER_A),
    "em.e": ("mother / woman", "matka / kobieta", "N", ["mother", "woman"], TIER_A),
    "o.q.in": ("daughter / maiden", "córka / panna", "N", ["daughter", "woman"], TIER_A),
    "s.e.u": ("wife / consort", "żona / małżonka", "N", ["wife"], TIER_B),
    "c.i.?(18BAC)": ("first / legal wife (ci-#299)", "pierwsza żona (ci-#299)", "N", ["wife"], TIER_B),
    "pu.[NINE].n": ("lady / wife (furen)", "pani / żona (furen)", "N", ["wife", "lady"], TIER_A),
    "eu.uh.n": ("lady / wife (tribal title)", "pani / żona", "N", ["wife", "lady"], TIER_B),
    "eu.uh": ("lady / wife", "pani / żona", "N", ["wife", "lady"], TIER_B),
    "na.ha.an": ("maternal uncle / Xiao clan", "wuj ze strony matki / klan Xiao", "N", ["uncle", "clan", "xiao"], TIER_A),
    "na.ha": ("maternal uncle", "wuj ze strony matki", "N", ["uncle", "clan"], TIER_A),
    # Space, palace, governance, ritual, culture
    "ordu": ("palace / camp (ordu)", "pałac / orda", "N", ["palace", "ordu"], TIER_A),
    "or.du": ("palace / camp (ordu)", "pałac / orda", "N", ["palace", "ordu"], TIER_A),
    "or.do": ("palace / camp (ordu)", "pałac / orda", "N", ["palace", "ordu"], TIER_A),
    "o.or.du": ("palace / camp (ordu)", "pałac / orda", "N", ["palace", "ordu"], TIER_A),
    "mo.er": ("way / path / road (mör)", "droga / ścieżka (mör)", "N", ["path", "way"], TIER_A),
    "m.o": ("great / large", "wielki", "ADJ", ["great"], TIER_A),
    "mo": ("great / mother", "wielki / matka", "ADJ/N", ["great"], TIER_A),
    "go.er": ("house / tent / lineage (ger)", "dom / ród (ger)", "N", ["house", "clan"], TIER_A),
    "g.er": ("house / tent / lineage (ger)", "dom / ród (ger)", "N", ["house", "clan"], TIER_A),
    "mod": ("tree / wood", "drzewo", "N", ["tree"], TIER_B),
    "qudug": ("blessing / fortune (qudug)", "błogosławieństwo / szczęście (qudug)", "N", ["blessing"], TIER_A),
    "doro": ("ritual / ceremony / seal / law", "obrzęd / pieczęć / prawo", "N", ["ritual", "seal"], TIER_A),
    "k.em": ("edict / order / measure", "edykt / rozkaz / miara", "N", ["edict", "order"], TIER_A),
    "us.g": ("script / letter / writing", "pismo / znak / napis", "N", ["writing", "record"], TIER_A),
    "i.ri": ("name / title", "imię / tytuł", "N", ["name"], TIER_A),
    "u.ur": ("office / division / army / wing", "urząd / oddział / skrzydło", "N", ["army", "office", "division"], TIER_A),
    "so.or": ("place / residence / seat", "miejsce / siedziba", "N", ["place"], TIER_A),
    "ui": ("affair / office / matter", "sprawa / urząd", "N", ["affair", "office"], TIER_A),
    "nai": ("head / chief / first", "głowa / naczelnik", "N", ["chief", "head"], TIER_A),
    "n.iu.ur": ("face / countenance", "oblicze / twarz", "N", ["face"], TIER_A),
    "q.id.un": ("Khitan", "Kitanowie", "N.PROP", ["khitan"], TIER_A),
    "qid.un": ("Khitan", "Kitanowie", "N.PROP", ["khitan"], TIER_A),
    "ei.ra.u.ud": ("Yelü (imperial clan)", "Yelü (klan cesarski)", "N.PROP", ["yelu", "clan"], TIER_A),
    "y.ar.ud": ("Yelü (imperial clan)", "Yelü (klan cesarski)", "N.PROP", ["yelu", "clan"], TIER_A),
    "i.la.ud": ("Yelü (imperial clan)", "Yelü (klan cesarski)", "N.PROP", ["yelu", "clan"], TIER_A),
    # Time, seasons, calendar
    "ai": ("year", "rok", "N", ["year"], TIER_A),
    "po": ("time / era / season", "czas / okres", "N", ["time"], TIER_A),
    "p.o": ("time / era / season", "czas / okres", "N", ["time"], TIER_A),
    "p.o.on": ("time / era / at the time", "czas / w czasie", "N", ["time"], TIER_A),
    "p.o.or": ("period / time / age", "okres / czas", "N", ["time"], TIER_A),
    "u.ul": ("winter", "zima", "N", ["winter", "season"], TIER_A),
    "au.ar": ("spring", "wiosna", "N", ["spring", "season"], TIER_A),
    "ju.un": ("summer", "lato", "N", ["summer", "season"], TIER_A),
    "na.am.ur": ("autumn", "jesień", "N", ["autumn", "season"], TIER_A),
    "dau.ur.un": ("middle / mid-", "środkowy", "ADJ", ["middle"], TIER_A),
    "ho.l.bun": ("half / mid-month", "połowa / środek miesiąca", "N", ["half", "month"], TIER_A),
    "yu.ur": ("first / inaugural (year)", "pierwszy (rok)", "ADJ", ["first", "year"], TIER_A),
    "un.e": ("now / presently", "teraz / obecnie", "ADV", ["now"], TIER_A),
    "c.ar": ("formerly / previously", "dawniej / uprzednio", "ADV", ["formerly"], TIER_A),
    "s.a.ir": ("month / moon", "miesiąc / księżyc", "N", ["month"], TIER_A),
    "n.ar": ("day / sun", "dzień / słońce", "N", ["day"], TIER_A),
    "n.a.ar": ("day / sun", "dzień / słońce", "N", ["day"], TIER_A),
    # Directions
    "om.ur": ("east / front", "wschód / przód", "N", ["east"], TIER_A),
    "t.el.e": ("south / front", "południe", "N", ["south"], TIER_A),
    "b.ra.a.an": ("right (wing)", "prawe (skrzydło)", "ADJ/N", ["right", "army"], TIER_A),
    "j.eu.un": ("left (wing)", "lewe (skrzydło)", "ADJ/N", ["left", "army"], TIER_A),
    # Titles & Liao/Jin 1-block canonical loanwords / ranks
    "tai": ("grand / great (tai)", "wielki (tai)", "ADJ", ["great", "title"], TIER_A),
    "da": ("great (da)", "wielki (da)", "ADJ", ["great"], TIER_A),
    "da.ai": ("great (da)", "wielki (da)", "ADJ", ["great"], TIER_A),
    "tau": ("great / five", "wielki / pięć", "ADJ", ["great"], TIER_A),
    "s.iau": ("junior / small / Xiao", "młodszy / mały / Xiao", "ADJ/N", ["junior", "xiao"], TIER_A),
    "ong": ("prince / king (wang)", "książę / król (wang)", "N", ["prince", "wang", "title"], TIER_A),
    "g.ung": ("duke / palace (gong)", "książę / pałac (gong)", "N", ["duke", "palace", "title"], TIER_A),
    "g.ing": ("capital (jing)", "stolica (jing)", "N", ["capital"], TIER_A),
    "g.ün": ("army / commandery (jun)", "armia / komanderia (jun)", "N", ["army", "military"], TIER_A),
    "g.un": ("army / commandery (jun)", "armia / komanderia (jun)", "N", ["army", "military"], TIER_A),
    "c.eu": ("prefecture (zhou)", "prefektura (zhou)", "N", ["prefecture"], TIER_A),
    "l.ing": ("mausoleum / chief (ling)", "mauzoleum / naczelnik (ling)", "N", ["mausoleum", "chief", "title"], TIER_A),
    "s.iang": ("general / minister (jiang/xiang)", "generał / minister", "N", ["general", "minister", "title"], TIER_A),
    "z.a.ri": ("noble officer / Langjun (shari)", "dostojnik / Langjun (shari)", "N", ["minister", "noble", "title"], TIER_A),
    "sh.a.ri": ("noble officer (shari)", "dostojnik (shari)", "N", ["noble", "title"], TIER_A),
    "ja.ri.qo": ("minister (jariqo)", "minister (jariqo)", "N", ["minister", "title"], TIER_A),
    "s.eng.un": ("field marshal (xiangwen)", "marszałek polny (xiangwen)", "N", ["marshal", "general", "title"], TIER_A),
    "sh.eng.un": ("field marshal (xiangwen)", "marszałek polny (xiangwen)", "N", ["marshal", "general", "title"], TIER_A),
    "di.in": ("imperial clan chief (tiyin)", "naczelnik klanu (tiyin)", "N", ["chief", "title"], TIER_A),
    "t.ie.en": ("palace hall (dian)", "sala pałacowa (dian)", "N", ["hall", "palace"], TIER_A),
    "s.a.an": ("mountain (shan)", "góra (shan)", "N", ["mountain"], TIER_A),
    "l.ang.go.c": ("corridor / gallery (lang)", "krużganek / galeria (lang)", "N", ["corridor", "building"], TIER_B),
    "pu.ma": ("imperial son-in-law (fuma)", "cesarski zięć (fuma)", "N", ["son-in-law", "title"], TIER_A),
    # Core adjectives, adverbs, verbs, grammar
    "ul": ("not [NEG]", "nie [NEG]", "NEG", ["negation"], TIER_A),
    "ul2": ("not [NEG]", "nie [NEG]", "NEG", ["negation"], TIER_B),
    "s.ai": ("good / auspicious", "dobry / pomyślny", "ADJ", ["good"], TIER_A),
    "s.ia.ae": ("good / auspicious / fine", "dobry / pomyślny", "ADJ", ["good"], TIER_A),
    "am.s": ("peace / peaceful", "pokój / spokojny", "N/ADJ", ["peace"], TIER_A),
    "am.ur": ("peace / peaceful", "pokój / spokojny", "N/ADJ", ["peace"], TIER_A),
    "m.in": ("my / of me [1SG.GEN]", "mój [1SG.GEN]", "PRON", ["pronoun"], TIER_A),
    "giu": ("also / then / aged", "także / wówczas", "ADV", ["discourse"], TIER_A),
    "a.ai": ("was / existed [COP.PST]", "był [COP.PST]", "V", ["copula"], TIER_A),
    "o.oi": ("became / was / received", "stał się / został", "V", ["become", "award"], TIER_A),
    "o.ju": ("become / arise", "stać się / powstać", "V", ["become"], TIER_A),
    "k.ii.u": ("do / make / perform", "czynić / wykonać", "V", ["do", "make"], TIER_A),
    "k.ii": ("do / make", "czynić / wykonać", "V", ["do", "make"], TIER_A),
    "t.em.l.ge": ("confer / enfeoff / bestow", "nadać / obdarzyć", "V", ["confer", "award"], TIER_A),
    "t.iu.ren": ("reign / rule / govern", "panowanie / rządy", "N/V", ["reign", "rule"], TIER_A),
    "c.er": ("write / inscribe", "napisać / wyryć", "V", ["write", "inscribe"], TIER_A),
    "p.od.l.un": ("return / go back", "powrócić", "V", ["return"], TIER_B),
    "b.ang.hu": ("construct / repair", "zbudować / odnowić", "V", ["build", "repair"], TIER_B),
    "s.qo.zo": ("renovate / decorate", "odnowić / ozdobić", "V", ["repair", "decorate"], TIER_B),
    "x.ui.c": ("arrive / reach", "przybyć / dotrzeć", "V", ["arrive"], TIER_B),
    "ta.ang": ("Tang (dynasty)", "Tang (dynastia)", "N.PROP", ["tang", "dynasty"], TIER_A),
}

# Curated Multi-Block Liao/Jin Historical Titles, Dynasties, Reign Eras, Capitals & Formulas
# Each entry:
#   zh: Chinese string (used both for display and for Baxter-Sagart Liao Early Mandarin auto-matching!)
#   pinyin: romanization
#   en: English gloss
#   pl: Polish gloss
#   category: DYNASTY | ERA | TITLE | CAPITAL | CLAN | FORMULA | PLACE
#   tags: list[str] concept tags for semantic benchmarking
#   exact_patterns: optional list of canonical KSS block-stem sequences (each block normalized, dot-free or [LOGO])
LIAO_JIN_PHRASES: list[dict[str, Any]] = [
    # --- Dynasties & Imperial Formulas ---
    {"zh": "大金", "pinyin": "Da Jin", "en": "Great Jin (dynasty)", "pl": "Wielkie Jin (dynastia)", "category": "DYNASTY", "tags": ["jin", "dynasty", "gold", "great"], "exact_patterns": [["[GREAT]", "[GOLD]"], ["da", "[GOLD]"], ["daai", "[GOLD]"]]},
    {"zh": "大遼", "pinyin": "Da Liao", "en": "Great Liao (dynasty)", "pl": "Wielkie Liao (dynastia)", "category": "DYNASTY", "tags": ["liao", "dynasty", "great"], "exact_patterns": [["[GREAT]", "liau"], ["da", "liau"]]},
    {"zh": "大中央", "pinyin": "Da Zhongyang", "en": "Great Central (Liao Khitan State)", "pl": "Wielkie Środkowe (Państwo Kitanów)", "category": "DYNASTY", "tags": ["liao", "central", "great", "state"], "exact_patterns": [["[GREAT]", "juung", "iang"], ["[GREAT]", "dauurun"]]},
    {"zh": "大契丹", "pinyin": "Da Qidan", "en": "Great Khitan", "pl": "Wielcy Kitanowie", "category": "DYNASTY", "tags": ["khitan", "great", "dynasty"], "exact_patterns": [["[GREAT]", "qidun"], ["mo", "qidun"], ["da", "qidun"]]},
    {"zh": "契丹國", "pinyin": "Qidan Guo", "en": "Khitan State", "pl": "Państwo Kitanów", "category": "DYNASTY", "tags": ["khitan", "state"], "exact_patterns": [["qidun", "gur"]]},
    {"zh": "皇弟", "pinyin": "Huangdi", "en": "Imperial Younger Brother", "pl": "Cesarski Młodszy Brat", "category": "TITLE", "tags": ["emperor", "brother", "imperial"], "exact_patterns": [["qahaan", "deu"], ["qa", "deu"]]},
    {"zh": "皇帝", "pinyin": "Huangdi", "en": "Emperor", "pl": "Cesarz", "category": "TITLE", "tags": ["emperor", "title"], "exact_patterns": [["huang", "di"], ["hong", "di"]]},
    {"zh": "皇后", "pinyin": "Huanghou", "en": "Empress", "pl": "Cesarzowa", "category": "TITLE", "tags": ["empress", "title"], "exact_patterns": [["neue", "mo"], ["neue", "mon"], ["neue", "mogenun"]]},
    {"zh": "皇太后", "pinyin": "Huang Taihou", "en": "Empress Dowager", "pl": "Cesarzowa Wdowa", "category": "TITLE", "tags": ["empress", "dowager", "title"], "exact_patterns": [["tai", "heu"], ["tai", "hou"], ["tai", "ho"]]},
    {"zh": "宣懿", "pinyin": "Xuanyi", "en": "Empress Xuanyi (posthumous title)", "pl": "Cesarzowa Xuanyi (tytuł pośmiertny)", "category": "TITLE", "tags": ["xuanyi", "empress"], "exact_patterns": [["syüan", "ii"], ["süan", "ii"]]},
    {"zh": "冊文", "pinyin": "Cewen", "en": "memorial inscription / elegy", "pl": "tekst epitafium / elegia", "category": "FORMULA", "tags": ["elegy", "epitaph", "text"], "exact_patterns": [["cae", "wun"], ["cae", "un"]]},
    {"zh": "哀冊", "pinyin": "Aice", "en": "imperial elegy", "pl": "elegia cesarska", "category": "FORMULA", "tags": ["elegy", "epitaph"], "exact_patterns": [["ai", "cae"]]},
    {"zh": "墓誌", "pinyin": "Muzhi", "en": "epitaph", "pl": "epitafium", "category": "FORMULA", "tags": ["epitaph", "tomb"], "exact_patterns": [["mu", "zi"], ["mü", "zi"]]},
    {"zh": "行記", "pinyin": "Xingji", "en": "travel record", "pl": "kronika podróży", "category": "FORMULA", "tags": ["record", "travel"], "exact_patterns": [["xing", "gi"], ["hing", "gi"]]},
    {"zh": "永福", "pinyin": "Yongfu", "en": "Eternal Blessing (Yongfu Mausoleum)", "pl": "Wieczne Błogosławieństwo (Yongfu)", "category": "PLACE", "tags": ["eternal", "blessing", "mausoleum"], "exact_patterns": [["[ETERNAL]", "qudug"]]},
    # --- Contextual Published Formulas (Scout / Róna-Tas 2026) ---
    {"zh": "御前日曆", "pinyin": "Imperial Daily Agenda", "en": "Imperial Daily Agenda (#284-zü när-i ui)", "pl": "Cesarski Dziennik (#284-zü när-i ui)", "category": "FORMULA", "tags": ["imperial", "agenda", "day", "office"], "exact_patterns": [["?(18B9C)zu", "[DAY]i", "ui"], ["?(18B9C)zü", "[DAY]i", "ui"], ["?(18B9C)du", "[DAY]i", "ui"], ["?(18B9C)", "[DAY]i", "ui"]]},
    {"zh": "領授", "pinyin": "ling shou", "en": "was awarded / received (#232-i o.oi)", "pl": "został nadany / otrzymał (#232-i o.oi)", "category": "FORMULA", "tags": ["award", "receive"], "exact_patterns": [["?(18C20)i", "ooi"], ["?(18C20)ii", "ooi"], ["?(18C20)ei", "ooi"]]},
    {"zh": "牌印司", "pinyin": "Bureau of Seals and Tallies", "en": "Bureau of Seals and Tallies (doro paisi)", "pl": "Urząd Pieczęci i Znaków (doro paisi)", "category": "TITLE", "tags": ["seal", "bureau", "office"], "exact_patterns": [["doro", "paisi"], ["doro", "paisii"]]},
    # --- Reign Eras (Liao & Jin, standard historical table) ---
    {"zh": "統和", "pinyin": "Tonghe (983–1012)", "en": "Tonghe era (983–1012)", "pl": "era Tonghe (983–1012)", "category": "ERA", "tags": ["era", "tonghe", "date"], "exact_patterns": [["tung", "ho"], ["tuung", "ho"]]},
    {"zh": "開泰", "pinyin": "Kaitai (1012–1021)", "en": "Kaitai era (1012–1021)", "pl": "era Kaitai (1012–1021)", "category": "ERA", "tags": ["era", "kaitai", "date", "heaven"], "exact_patterns": [["[HEAVEN]", "nluer"], ["[HEAVEN]", "nlür"], ["kai", "tai"]]},
    {"zh": "太平", "pinyin": "Taiping (1021–1031)", "en": "Taiping era (1021–1031)", "pl": "era Taiping (1021–1031)", "category": "ERA", "tags": ["era", "taiping", "date"], "exact_patterns": [["tai", "ping"]]},
    {"zh": "重熙", "pinyin": "Chongxi (1032–1055)", "en": "Chongxi era (1032–1055)", "pl": "era Chongxi (1032–1055)", "category": "ERA", "tags": ["era", "chongxi", "date", "heaven"], "exact_patterns": [["[HEAVEN]", "udulhaaar"], ["[HEAVEN]", "üdulhaaar"], ["[HEAVEN]", "udulhaar"], ["cung", "xi"], ["juung", "xi"]]},
    {"zh": "清寧", "pinyin": "Qingning (1055–1064)", "en": "Qingning era (1055–1064)", "pl": "era Qingning (1055–1064)", "category": "ERA", "tags": ["era", "qingning", "date", "heaven"], "exact_patterns": [["[HEAVEN]", "asar"], ["cing", "ning"]]},
    {"zh": "咸雍", "pinyin": "Xianyong (1065–1074)", "en": "Xianyong era (1065–1074)", "pl": "era Xianyong (1065–1074)", "category": "ERA", "tags": ["era", "xianyong", "date", "heaven"], "exact_patterns": [["[HEAVEN]", "tud"], ["[HEAVEN]", "tüd"], ["xien", "iung"], ["hien", "ung"]]},
    {"zh": "大康", "pinyin": "Dakang (1075–1084)", "en": "Dakang era (1075–1084)", "pl": "era Dakang (1075–1084)", "category": "ERA", "tags": ["era", "dakang", "date"], "exact_patterns": [["da", "kang"], ["daai", "kang"], ["[GREAT]", "kang"], ["[GREAT]", "amul"], ["[GREAT]", "amur"]]},
    {"zh": "大安", "pinyin": "Da'an (1085–1094)", "en": "Da'an era (1085–1094)", "pl": "era Da'an (1085–1094)", "category": "ERA", "tags": ["era", "daan", "date"], "exact_patterns": [["da", "an"], ["daai", "an"], ["[GREAT]", "an"]]},
    {"zh": "壽昌", "pinyin": "Shouchang (1095–1101)", "en": "Shouchang era (1095–1101)", "pl": "era Shouchang (1095–1101)", "category": "ERA", "tags": ["era", "shouchang", "date"], "exact_patterns": [["seu", "cang"], ["shiu", "cang"]]},
    {"zh": "乾統", "pinyin": "Qiantong (1101–1110)", "en": "Qiantong era (1101–1110)", "pl": "era Qiantong (1101–1110)", "category": "ERA", "tags": ["era", "qiantong", "date"], "exact_patterns": [["kien", "tung"], ["[GREAT]", "tiuren"]]},
    {"zh": "天慶", "pinyin": "Tianqing (1111–1120)", "en": "Tianqing era (1111–1120)", "pl": "era Tianqing (1111–1120)", "category": "ERA", "tags": ["era", "tianqing", "date", "heaven"], "exact_patterns": [["[HEAVEN]", "king"], ["tien", "king"]]},
    {"zh": "天會", "pinyin": "Tianhui (1123–1137)", "en": "Tianhui era (1123–1137)", "pl": "era Tianhui (1123–1137)", "category": "ERA", "tags": ["era", "tianhui", "date", "heaven"], "exact_patterns": [["[HEAVEN]", "tiuer"], ["[HEAVEN]", "tiu"], ["tien", "hui"]]},
    # --- Five Capitals & Famous Historical Places ---
    {"zh": "上京", "pinyin": "Shangjing", "en": "Upper Capital (Shangjing)", "pl": "Górna Stolica (Shangjing)", "category": "CAPITAL", "tags": ["capital", "north", "place"], "exact_patterns": [["[ABOVE, NORTH]", "ging"], ["shang", "ging"]]},
    {"zh": "中京", "pinyin": "Zhongjing", "en": "Central Capital (Zhongjing)", "pl": "Środkowa Stolica (Zhongjing)", "category": "CAPITAL", "tags": ["capital", "central", "place"], "exact_patterns": [["juung", "ging"], ["jung", "ging"]]},
    {"zh": "南京", "pinyin": "Nanjing", "en": "Southern Capital (Nanjing)", "pl": "Południowa Stolica (Nanjing)", "category": "CAPITAL", "tags": ["capital", "south", "place"], "exact_patterns": [["tele", "ging"], ["nam", "ging"], ["nan", "ging"]]},
    {"zh": "東京", "pinyin": "Dongjing", "en": "Eastern Capital (Dongjing)", "pl": "Wschodnia Stolica (Dongjing)", "category": "CAPITAL", "tags": ["capital", "east", "place"], "exact_patterns": [["omur", "ging"], ["tung", "ging"], ["tuung", "ging"]]},
    {"zh": "西京", "pinyin": "Xijing", "en": "Western Capital (Xijing)", "pl": "Zachodnia Stolica (Xijing)", "category": "CAPITAL", "tags": ["capital", "west", "place"], "exact_patterns": [["[WEST]", "ging"], ["si", "ging"]]},
    {"zh": "乾陵", "pinyin": "Qianling", "en": "Qianling Mausoleum (Tang)", "pl": "Mauzoleum Qianling (Tang)", "category": "PLACE", "tags": ["qianling", "mausoleum", "tang", "place"], "exact_patterns": [["kien", "ling"]]},
    {"zh": "梁山", "pinyin": "Liangshan", "en": "Mount Liang (Liangshan)", "pl": "Góra Liang (Liangshan)", "category": "PLACE", "tags": ["liangshan", "mountain", "place"], "exact_patterns": [["liang", "saan"], ["liang", "san"]]},
    # --- Senior Liao / Jin Civil & Military Titles ---
    {"zh": "太師", "pinyin": "Taishi", "en": "Grand Preceptor (Taishi)", "pl": "Wielki Nauczyciel (Taishi)", "category": "TITLE", "tags": ["taishi", "preceptor", "title"], "exact_patterns": [["tai", "ui"], ["tai", "shi"], ["tai", "si"]]},
    {"zh": "太傅", "pinyin": "Taifu", "en": "Grand Mentor (Taifu)", "pl": "Wielki Mentor (Taifu)", "category": "TITLE", "tags": ["taifu", "mentor", "title"], "exact_patterns": [["tai", "pu"], ["tai", "puu"]]},
    {"zh": "太保", "pinyin": "Taibao", "en": "Grand Guardian (Taibao)", "pl": "Wielki Opiekun (Taibao)", "category": "TITLE", "tags": ["taibao", "guardian", "title"], "exact_patterns": [["tai", "bau"], ["tai", "pau"]]},
    {"zh": "太尉", "pinyin": "Taiwei", "en": "Grand Commandant (Taiwei)", "pl": "Wielki Dowódca (Taiwei)", "category": "TITLE", "tags": ["taiwei", "commandant", "title"], "exact_patterns": [["tai", "wei"], ["tai", "wui"]]},
    {"zh": "司徒", "pinyin": "Situ", "en": "Minister of Education (Situ)", "pl": "Minister Edukacji (Situ)", "category": "TITLE", "tags": ["situ", "minister", "title"], "exact_patterns": [["si", "tu"], ["sii", "tu"], ["si", "tü"], ["shi", "tu"]]},
    {"zh": "司空", "pinyin": "Sikong", "en": "Minister of Works (Sikong)", "pl": "Minister Robót (Sikong)", "category": "TITLE", "tags": ["sikong", "minister", "title"], "exact_patterns": [["si", "kung"], ["sii", "kung"]]},
    {"zh": "尚書", "pinyin": "Shangshu", "en": "Minister / Dept. of State Affairs (Shangshu)", "pl": "Minister / Departament Stanu (Shangshu)", "category": "TITLE", "tags": ["shangshu", "minister", "title"], "exact_patterns": [["cang", "siu"], ["caang", "siu"], ["shang", "siu"], ["caang", "shiu"], ["cang", "shiu"]]},
    {"zh": "尚書令", "pinyin": "Shangshu Ling", "en": "Director of State Affairs (Shangshu Ling)", "pl": "Kanclerz Departamentu Stanu (Shangshu Ling)", "category": "TITLE", "tags": ["shangshu", "minister", "chief", "title"], "exact_patterns": [["cang", "siu", "ling"], ["caang", "shiu", "ling"]]},
    {"zh": "中書令", "pinyin": "Zhongshu Ling", "en": "Chief of Secretarial Council (Zhongshu Ling)", "pl": "Naczelnik Rady Sekretariatu (Zhongshu Ling)", "category": "TITLE", "tags": ["zhongshu", "council", "chief", "title"], "exact_patterns": [["juung", "siu", "ling"], ["jung", "siu", "ling"], ["juung", "shiu", "ling"], ["juung", "su", "ling"]]},
    {"zh": "中書", "pinyin": "Zhongshu", "en": "Secretarial Council (Zhongshu)", "pl": "Rada Sekretariatu (Zhongshu)", "category": "TITLE", "tags": ["zhongshu", "council", "title"], "exact_patterns": [["juung", "siu"], ["jung", "siu"], ["juung", "shiu"]]},
    {"zh": "侍中", "pinyin": "Shizhong", "en": "Inner Chamberlain / Attendant-in-Chief (Shizhong)", "pl": "Wielki Szambelan (Shizhong)", "category": "TITLE", "tags": ["shizhong", "chamberlain", "title"], "exact_patterns": [["shi", "juung"], ["si", "juung"], ["shi", "jung"], ["sii", "juung"]]},
    {"zh": "樞密使", "pinyin": "Shumishi", "en": "Commissioner of Military Affairs (Shumishi)", "pl": "Komisarz Spraw Wojskowych (Shumishi)", "category": "TITLE", "tags": ["shumi", "military", "commissioner", "title"], "exact_patterns": [["shiu", "mi", "shi"], ["cu", "mi", "shi"], ["su", "mi", "shi"]]},
    {"zh": "樞密", "pinyin": "Shumi", "en": "Bureau of Military Affairs (Shumi)", "pl": "Biuro Spraw Wojskowych (Shumi)", "category": "TITLE", "tags": ["shumi", "military", "bureau", "title"], "exact_patterns": [["shiu", "mi"], ["cu", "mi"], ["su", "mi"]]},
    {"zh": "宰相", "pinyin": "Zaixiang", "en": "Grand Councillor (Zaixiang)", "pl": "Wielki Kanclerz (Zaixiang)", "category": "TITLE", "tags": ["councillor", "minister", "title"], "exact_patterns": [["zai", "siang"], ["cai", "siang"]]},
    {"zh": "侍相", "pinyin": "Shixiang", "en": "Grand Councillor (Shixiang)", "pl": "Wielki Kanclerz (Shixiang)", "category": "TITLE", "tags": ["councillor", "minister", "title"], "exact_patterns": [["shi", "siang"], ["si", "siang"]]},
    {"zh": "丞相", "pinyin": "Chengxiang", "en": "Prime Minister (Chengxiang)", "pl": "Pierwszy Minister (Chengxiang)", "category": "TITLE", "tags": ["prime_minister", "minister", "title"], "exact_patterns": [["ceng", "siang"], ["cing", "siang"]]},
    {"zh": "大丞相", "pinyin": "Da Chengxiang", "en": "Great Prime Minister (Da Chengxiang)", "pl": "Wielki Pierwszy Minister (Da Chengxiang)", "category": "TITLE", "tags": ["prime_minister", "great", "minister", "title"], "exact_patterns": [["daai", "ceng", "siang"], ["da", "ceng", "siang"], ["[GREAT]", "ceng", "siang"]]},
    {"zh": "相公", "pinyin": "Xianggong", "en": "Lord Chancellor / Minister (Xianggong)", "pl": "Kanclerz / Dostojnik (Xianggong)", "category": "TITLE", "tags": ["xianggong", "minister", "duke", "title"], "exact_patterns": [["siang", "gung"]]},
    {"zh": "戶部", "pinyin": "Hubu", "en": "Ministry of Revenue (Hubu)", "pl": "Ministerstwo Skarbu (Hubu)", "category": "TITLE", "tags": ["revenue", "ministry", "title"], "exact_patterns": [["hu", "bu"], ["xuu", "bu"], ["xu", "bu"], ["ho", "bu"]]},
    {"zh": "工部", "pinyin": "Gongbu", "en": "Ministry of Works (Gongbu)", "pl": "Ministerstwo Robót (Gongbu)", "category": "TITLE", "tags": ["works", "ministry", "title"], "exact_patterns": [["gung", "bu"]]},
    {"zh": "禮部", "pinyin": "Libu", "en": "Ministry of Rites (Libu)", "pl": "Ministerstwo Obrzędów (Libu)", "category": "TITLE", "tags": ["rites", "ministry", "title"], "exact_patterns": [["li", "bu"]]},
    {"zh": "兵部", "pinyin": "Bingbu", "en": "Ministry of War (Bingbu)", "pl": "Ministerstwo Wojny (Bingbu)", "category": "TITLE", "tags": ["war", "ministry", "title"], "exact_patterns": [["bing", "bu"], ["ping", "bu"]]},
    {"zh": "都統", "pinyin": "Dutong", "en": "Commander-in-Chief (Dutong)", "pl": "Naczelny Dowódca (Dutong)", "category": "TITLE", "tags": ["commander", "dutong", "military", "title"], "exact_patterns": [["cauj", "huru"], ["du", "tung"], ["tu", "tung"]]},
    {"zh": "經略", "pinyin": "Jinglüe", "en": "Pacification Commissioner (Jinglüe)", "pl": "Komisarz Pacyfikacyjny (Jinglüe)", "category": "TITLE", "tags": ["commissioner", "jinglue", "title"], "exact_patterns": [["ging", "liauu"], ["ging", "liau"]]},
    {"zh": "留守", "pinyin": "Liushou", "en": "Regent / Vicegerent Governor (Liushou)", "pl": "Regent / Namiestnik Stolicy (Liushou)", "category": "TITLE", "tags": ["governor", "liushou", "title"], "exact_patterns": [["liu", "seu"], ["liu", "sheu"], ["liuu", "seu"]]},
    {"zh": "節度使", "pinyin": "Jiedushi", "en": "Military Commissioner / Governor-General (Jiedushi)", "pl": "Komisarz Wojskowy / Namiestnik (Jiedushi)", "category": "TITLE", "tags": ["governor", "jiedushi", "military", "title"], "exact_patterns": [["tqo", "shi"], ["tqo", "si"], ["tqoshi"], ["ziedu", "shi"], ["zie", "du", "shi"]]},
    {"zh": "招討使", "pinyin": "Zhaotaoshi", "en": "Punitive Commissioner (Zhaotaoshi)", "pl": "Komisarz Ekspedycyjny (Zhaotaoshi)", "category": "TITLE", "tags": ["punitive", "commissioner", "military", "title"], "exact_patterns": [["jau", "tau", "shi"], ["cau", "tau", "shi"]]},
    {"zh": "招討", "pinyin": "Zhaotao", "en": "Punitive Officer (Zhaotao)", "pl": "Dowódca Ekspedycyjny (Zhaotao)", "category": "TITLE", "tags": ["punitive", "military", "title"], "exact_patterns": [["jau", "tau"], ["cau", "tau"]]},
    {"zh": "大將軍", "pinyin": "Da Jiangjun", "en": "Great General (Da Jiangjun)", "pl": "Wielki Generał (Da Jiangjun)", "category": "TITLE", "tags": ["general", "great", "military", "title"], "exact_patterns": [["daai", "siang", "gün"], ["da", "siang", "gün"], ["[GREAT]", "siang", "gün"], ["daai", "sianggün"]]},
    {"zh": "小將軍", "pinyin": "Xiao Jiangjun", "en": "Junior General (Xiao Jiangjun)", "pl": "Młodszy Generał (Xiao Jiangjun)", "category": "TITLE", "tags": ["general", "junior", "military", "title"], "exact_patterns": [["siau", "siang", "gün"], ["siau", "siang", "gun"]]},
    {"zh": "上將軍", "pinyin": "Shang Jiangjun", "en": "Senior General (Shang Jiangjun)", "pl": "Starszy Generał (Shang Jiangjun)", "category": "TITLE", "tags": ["general", "senior", "military", "title"], "exact_patterns": [["shang", "siang", "gün"], ["[ABOVE, NORTH]", "siang", "gün"]]},
    {"zh": "將軍", "pinyin": "Jiangjun", "en": "General (Jiangjun)", "pl": "Generał (Jiangjun)", "category": "TITLE", "tags": ["general", "military", "title"], "exact_patterns": [["siang", "gün"], ["siang", "gun"], ["ziang", "gün"]]},
    {"zh": "通判", "pinyin": "Tongpan", "en": "Controller-General (Tongpan)", "pl": "Kontroler Generalny (Tongpan)", "category": "TITLE", "tags": ["controller", "governor", "title"], "exact_patterns": [["tuung", "paan"], ["tung", "pan"], ["tuung", "pan"]]},
    {"zh": "副宮使", "pinyin": "Fu Gongshi", "en": "Deputy Palace Commissioner (Fu Gongshi)", "pl": "Zastępca Komisarza Pałacu (Fu Gongshi)", "category": "TITLE", "tags": ["palace", "commissioner", "deputy", "title"], "exact_patterns": [["puu", "gung", "shi"], ["pu", "gung", "shi"], ["puu", "gungshi"]]},
    {"zh": "宮使", "pinyin": "Gongshi", "en": "Palace Commissioner (Gongshi)", "pl": "Komisarz Pałacu (Gongshi)", "category": "TITLE", "tags": ["palace", "commissioner", "title"], "exact_patterns": [["gung", "shi"], ["gung", "si"]]},
    {"zh": "檢校", "pinyin": "Jianjiao", "en": "Acting / Probationary (Jianjiao)", "pl": "Pełniący obowiązki (Jianjiao)", "category": "TITLE", "tags": ["acting", "jianjiao", "title"], "exact_patterns": [["gem", "giau"], ["kem", "kiau"], ["gem", "kiau"]]},
    {"zh": "特進", "pinyin": "Tejin", "en": "Specially Promoted (Tejin)", "pl": "Specjalnie Awansowany (Tejin)", "category": "TITLE", "tags": ["rank", "title"], "exact_patterns": [["tung", "zin"], ["te", "zin"]]},
    {"zh": "崇祿大夫", "pinyin": "Chonglu Dafu", "en": "Grand Master of Splendid Happiness (Chonglu Dafu)", "pl": "Wielki Mistrz Szlachetnego Blasku (Chonglu Dafu)", "category": "TITLE", "tags": ["rank", "title"], "exact_patterns": [["cauung", "luh", "daai", "pu"], ["cung", "lu", "daai", "pu"]]},
    {"zh": "大夫", "pinyin": "Dafu", "en": "Grand Master (Dafu)", "pl": "Wielki Mistrz (Dafu)", "category": "TITLE", "tags": ["rank", "title"], "exact_patterns": [["daai", "pu"], ["da", "pu"]]},
    {"zh": "國子祭酒", "pinyin": "Guozi Jijiu", "en": "Chancellor of the Imperial Academy (Guozi Jijiu)", "pl": "Rektor Akademii Cesarskiej (Guozi Jijiu)", "category": "TITLE", "tags": ["academy", "scholar", "title"], "exact_patterns": [["gui", "zi", "zi", "ziu"], ["gu", "zi", "zi", "ziu"]]},
    {"zh": "職方郎中", "pinyin": "Zhifang Langzhong", "en": "Director of the Bureau of Operations (Zhifang Langzhong)", "pl": "Dyrektor Biura Operacji (Zhifang Langzhong)", "category": "TITLE", "tags": ["director", "bureau", "title"], "exact_patterns": [["tz", "pong", "lang", "juung"]]},
    {"zh": "職方", "pinyin": "Zhifang", "en": "Bureau of Operations (Zhifang)", "pl": "Biuro Operacji (Zhifang)", "category": "TITLE", "tags": ["bureau", "title"], "exact_patterns": [["tz", "pong"]]},
    {"zh": "郎中", "pinyin": "Langzhong", "en": "Bureau Director (Langzhong)", "pl": "Dyrektor Biura (Langzhong)", "category": "TITLE", "tags": ["director", "title"], "exact_patterns": [["lang", "juung"], ["lang", "jung"]]},
    {"zh": "郎君", "pinyin": "Langjun", "en": "Langjun / Noble Prince", "pl": "Langjun / Szlachetny Książę", "category": "TITLE", "tags": ["langjun", "prince", "title"], "exact_patterns": [["lang", "gün"], ["lang", "gun"]]},
    {"zh": "太守", "pinyin": "Taishou", "en": "Governor / Prefect (Taishou)", "pl": "Gubernator / Prefekt (Taishou)", "category": "TITLE", "tags": ["governor", "prefect", "title"], "exact_patterns": [["tai", "seu"], ["tai", "sheu"]]},
    {"zh": "刺史", "pinyin": "Cishi", "en": "Prefectural Governor (Cishi)", "pl": "Prefekt (Cishi)", "category": "TITLE", "tags": ["prefect", "governor", "title"], "exact_patterns": [["ci", "shi"], ["ci", "si"]]},
    {"zh": "國王", "pinyin": "Guowang", "en": "Prince of State (Guowang)", "pl": "Książę Państwa (Guowang)", "category": "TITLE", "tags": ["prince", "state", "wang", "title"], "exact_patterns": [["gui", "ong"], ["gur", "ong"], ["gu", "ong"]]},
    {"zh": "大王", "pinyin": "Dawang", "en": "Great Prince (Dawang)", "pl": "Wielki Książę (Dawang)", "category": "TITLE", "tags": ["prince", "great", "wang", "title"], "exact_patterns": [["daai", "ong"], ["da", "ong"], ["[GREAT]", "ong"]]},
    {"zh": "國公", "pinyin": "Guogong", "en": "Duke of State (Guogong)", "pl": "Książę Państwa (Guogong)", "category": "TITLE", "tags": ["duke", "state", "title"], "exact_patterns": [["gui", "gung"], ["gur", "gung"]]},
    {"zh": "公主", "pinyin": "Gongzhu", "en": "Princess (Gongzhu)", "pl": "Księżniczka (Gongzhu)", "category": "TITLE", "tags": ["princess", "title"], "exact_patterns": [["gung", "ju"], ["gung", "cu"]]},
    {"zh": "秦王", "pinyin": "Qin Wang", "en": "Prince of Qin (Qin Wang)", "pl": "Książę Qin (Qin Wang)", "category": "TITLE", "tags": ["prince", "qin", "wang", "title"], "exact_patterns": [["sin", "ong"], ["cin", "ong"]]},
    {"zh": "晉王", "pinyin": "Jin Wang", "en": "Prince of Jin (Jin Wang)", "pl": "Książę Jin (Jin Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["zin", "ong"], ["jin", "ong"]]},
    {"zh": "燕王", "pinyin": "Yan Wang", "en": "Prince of Yan (Yan Wang)", "pl": "Książę Yan (Yan Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["ien", "ong"], ["yen", "ong"]]},
    {"zh": "魏王", "pinyin": "Wei Wang", "en": "Prince of Wei (Wei Wang)", "pl": "Książę Wei (Wei Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["wei", "ong"], ["ui", "ong"]]},
    {"zh": "齊王", "pinyin": "Qi Wang", "en": "Prince of Qi (Qi Wang)", "pl": "Książę Qi (Qi Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["ci", "ong"], ["qi", "ong"]]},
    {"zh": "楚王", "pinyin": "Chu Wang", "en": "Prince of Chu (Chu Wang)", "pl": "Książę Chu (Chu Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["cu", "ong"], ["chu", "ong"]]},
    {"zh": "吳王", "pinyin": "Wu Wang", "en": "Prince of Wu (Wu Wang)", "pl": "Książę Wu (Wu Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["wu", "ong"], ["u", "ong"]]},
    {"zh": "趙王", "pinyin": "Zhao Wang", "en": "Prince of Zhao (Zhao Wang)", "pl": "Książę Zhao (Zhao Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["jau", "ong"], ["cau", "ong"]]},
    {"zh": "梁王", "pinyin": "Liang Wang", "en": "Prince of Liang (Liang Wang)", "pl": "Książę Liang (Liang Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["liang", "ong"]]},
    {"zh": "宋王", "pinyin": "Song Wang", "en": "Prince of Song (Song Wang)", "pl": "Książę Song (Song Wang)", "category": "TITLE", "tags": ["prince", "wang", "title"], "exact_patterns": [["sung", "ong"]]},
    {"zh": "韓王", "pinyin": "Han Wang", "en": "Prince of Han (Han Wang)", "pl": "Książę Han (Han Wang)", "category": "TITLE", "tags": ["prince", "han", "wang", "title"], "exact_patterns": [["han", "ong"], ["xan", "ong"]]},
    {"zh": "龍虎軍", "pinyin": "Longhu Jun", "en": "Dragon-Tiger Army (Longhu Jun)", "pl": "Armia Smoka i Tygrysa (Longhu Jun)", "category": "TITLE", "tags": ["army", "dragon", "tiger", "military"], "exact_patterns": [["liung", "xu", "gün"], ["lung", "hu", "gün"]]},
    {"zh": "步軍", "pinyin": "Bujun", "en": "Infantry Army (Bujun)", "pl": "Piechota (Bujun)", "category": "TITLE", "tags": ["infantry", "army", "military"], "exact_patterns": [["bu", "gün"], ["bu", "gun"]]},
    {"zh": "僕射", "pinyin": "Puye", "en": "Vice Director (Puye)", "pl": "Wicedyrektor (Puye)", "category": "TITLE", "tags": ["director", "title"], "exact_patterns": [["pu", "ye"], ["pu", "ie"]]},
    {"zh": "平章", "pinyin": "Pingzhang", "en": "Manager of Affairs (Pingzhang)", "pl": "Zarządca Spraw Państwowych (Pingzhang)", "category": "TITLE", "tags": ["minister", "title"], "exact_patterns": [["ping", "jang"], ["ping", "cang"]]},
    {"zh": "元帥", "pinyin": "Yuanshuai", "en": "Field Marshal (Yuanshuai)", "pl": "Marszałek Polny (Yuanshuai)", "category": "TITLE", "tags": ["marshal", "military", "title"], "exact_patterns": [["yüan", "shuai"], ["üan", "suai"]]},
    {"zh": "都監", "pinyin": "Dujian", "en": "Chief Supervisor (Dujian)", "pl": "Naczelny Nadzorca (Dujian)", "category": "TITLE", "tags": ["supervisor", "title"], "exact_patterns": [["du", "gem"], ["tu", "gem"]]},
    {"zh": "知制誥", "pinyin": "Zhi Zhigao", "en": "Drafter of Imperial Edicts", "pl": "Redaktor Edyktów Cesarskich", "category": "TITLE", "tags": ["edict", "writing", "title"], "exact_patterns": [["usg", "huruun", "ui", "[KNOW]i"]]},
    {"zh": "仲冬", "pinyin": "Zhongdong", "en": "mid-winter (11th lunar month)", "pl": "środek zimy (11. miesiąc)", "category": "FORMULA", "tags": ["winter", "middle", "season"], "exact_patterns": [["daurun", "uul"], ["dauurun", "uul"]]},
    # Langjun colophon historical names (1134 Jin officials explicitly named in Langjun Chinese parallel)
    {"zh": "黃應期", "pinyin": "Huang Yingqi", "en": "Huang Yingqi (Jin official, 1134)", "pl": "Huang Yingqi (urzędnik Jin, 1134)", "category": "CLAN", "tags": ["person", "official", "huang"], "exact_patterns": [["hong", "ing", "xi"]]},
    {"zh": "王圭", "pinyin": "Wang Gui", "en": "Wang Gui (Prefect of Youzhou, 1134)", "pl": "Wang Gui (prefekt Youzhou, 1134)", "category": "CLAN", "tags": ["person", "official", "wang"], "exact_patterns": [["ong", "gui"]]},
]


# ---------------------------------------------------------------------------
# 3. Morphological Suffix Inventory (Kane 2009; Wu & Janhunen 2010; RT 2026)
# ---------------------------------------------------------------------------
# Multi-glyph suffix chains (checked before single-glyph suffixes, longest first)
COMPOUND_SUFFIXES: list[tuple[tuple[str, ...], str, str]] = [
    (("l", "ha", "al", "un"), "CAUS-PTCP-GEN", "causative participle genitive"),
    (("l", "ha", "a", "an"), "CAUS-PTCP", "causative participle"),
    (("l", "ha", "ai"), "CAUS-PST", "causative past/converb"),
    (("l", "ha", "ei"), "CAUS-PST", "causative past/converb"),
    (("l", "ge", "ei"), "CAUS-PST", "causative past/converb"),
    (("l", "ge", "ai"), "CAUS-PST", "causative past/converb"),
    (("l", "ge", "en"), "CAUS-PTCP.GEN", "causative participle genitive"),
    (("ju", "ha", "ai"), "PROG-CAUS-PST", "progressive causative past"),
    (("o", "ju", "ha", "ai"), "PROG-CAUS-PST", "progressive causative past"),
    (("l", "ha"), "CAUS", "causative"),
    (("l", "ge"), "CAUS", "causative"),
    (("ha", "ai"), "PST/CVB", "past/converb"),
    (("ge", "ei"), "PST/CVB", "past/converb"),
    (("ho", "oi"), "PST/CVB", "past/converb"),
    (("hu", "ui"), "PST/CVB", "past/converb"),
    (("ul", "hu"), "CAUS.FUT", "causative future/participle"),
    (("al", "hu"), "CAUS.FUT", "causative future/participle"),
    (("a", "ar"), "INS", "instrumental"),
    (("e", "er"), "INS", "instrumental"),
    (("o", "or"), "INS", "instrumental"),
    (("u", "ur"), "INS", "instrumental"),
]

# Single-glyph suffix table: normalized Kane reading -> (gloss_tag, layer_order)
# layer_order: 3 = outer case/final, 2 = plural/possessive, 1 = verbal/derivational
SINGLE_SUFFIXES: dict[str, tuple[str, int]] = {
    # Case (layer 3)
    "en": ("GEN", 3),
    "un": ("GEN", 3),
    "un3": ("GEN", 3),
    "in": ("GEN", 3),
    "an": ("GEN", 3),
    "on": ("GEN", 3),
    "n": ("GEN", 3),
    "de": ("DAT.LOC", 3),
    "do": ("DAT.LOC", 3),
    "do2": ("DAT.LOC", 3),
    "da": ("DAT.LOC", 3),
    "du": ("DAT.LOC", 3),
    "er": ("INS", 3),
    "ar": ("INS", 3),
    "ur": ("INS", 3),
    "or": ("INS", 3),
    "i": ("ACC/GEN", 3),
    "ii": ("ACC/GEN", 3),
    # Plural & Possessive / Attributive (layer 2)
    "ud": ("PL", 2),
    "ad": ("PL", 2),
    "od": ("PL", 2),
    "od2": ("PL", 2),
    "d": ("PL", 2),
    "d2": ("PL", 2),
    "s": ("PL", 2),
    "es": ("PL", 2),
    "as": ("PL", 2),
    "us": ("PL", 2),
    "tu": ("POSS/ADJ", 2),
    "ng": ("ATTR/NOM", 2),
    "cen": ("AGT/ATTR", 2),
    # Verbal / Converbal (layer 1)
    "ji": ("CVB", 1),
    "qi": ("CVB", 1),
    "ai": ("PST/CVB", 1),
    "ei": ("PST/CVB", 1),
    "oi": ("PST/CVB", 1),
    "ui": ("PST/CVB", 1),
    "bu": ("PASS", 1),
    "ha": ("CAUS/PTCP", 1),
    "ge": ("CAUS/PTCP", 1),
    "hu": ("PTCP", 1),
    "ho": ("PTCP", 1),
    "l": ("CAUS", 1),
}

# Stems that should NEVER have their final glyph stripped as a suffix
PROTECTED_INTACT_STEMS: set[str] = {
    "qa.ha.an", "qa.an", "qa.ha.n", "ku.u.un", "ku.un", "b.hu.an", "b.qo.an",
    "mo.er", "go.er", "u.ur", "so.or", "p.o.on", "p.o.or", "n.iu.ur", "yu.ur",
    "t.iu.ren", "s.a.an", "t.ie.en", "l.iang", "ki.en", "ta.ang", "s.iang",
    "g.ing", "g.ung", "g.ün", "g.un", "c.eu", "l.ing", "c.er", "k.em", "us.g",
    "i.ri", "doro", "ordu", "or.du", "or.do", "o.or.du", "un.e", "c.ar", "am.s",
    "am.ur", "u.ul", "au.ar", "ju.un", "na.am.ur", "dau.ur.un", "ho.l.bun",
    "m.in", "a.ai", "o.oi", "o.ju", "k.ii", "k.ii.u", "s.ai", "s.ia.ae",
    "om.ur", "t.el.e", "b.ra.a.an", "j.eu.un", "s.eng.un", "sh.eng.un",
    "di.in", "qid.un", "q.id.un", "ei.ra.u.ud", "y.ar.ud", "i.la.ud",
    "ja.ri.qo", "z.a.ri", "sh.a.ri", "s.iau.qu", "s.iau.ie", "l.iau.qu",
    "qa.ha.as", "qa.ha.er", "tau.li.a", "[FIVE].li.a", "mu.ho.o", "mo.ri",
    "iam.a", "em.a", "p.o.o", "te.qo.a", "t.qo.a", "ni.qo", "uni", "u.ni",
    "n.ar", "n.a.ar", "s.a.ir", "na.ha.an", "pu.[NINE].n", "eu.uh.n",
    "tu.ung", "p.a.an", "ju.ung", "ca.ang", "c.ang", "sh.ang", "s.iu",
    "sh.iu", "l.ang", "l.iu", "s.eu", "da.ai", "s.iau", "t.qo", "c.ae", "w.un",
    "s.y.üan", "i.i", "neu.e", "mo.n", "g.en.un", "b.qo", "qa.tun", "c.in", "s.in",
    "pu.u", "xu.u", "x.ui.c", "p.od.l.un", "l.ang.go.c", "a.qa", "a.ha", "a.bu",
    "em.e", "e.ce", "o.q.in", "s.e.u", "pu.ma", "c.iau", "qu.ui", "hong", "ing", "x.i",
    "tz", "pong", "g.em", "g.iau", "cau.ung", "l.uh", "t.ung", "z.in", "cau.j", "hur.u",
    "l.iau.u", "t.ud", "as.ar",
}


# ---------------------------------------------------------------------------
# 4. Data Classes
# ---------------------------------------------------------------------------
@dataclass
class SignEntry:
    char: str
    codepoint: str
    kane_no: str | None
    ch1985: str | None
    category: str
    kane_reading: str | None
    kane_raw_reading: str | None
    kane_gloss: str | None
    refined_reading: str | None
    refined_harmony_4way: str | None
    syllable_type: str | None
    primary_vowel: str | None
    provenance_tier: str
    active_reading: str | None
    active_gloss: str | None
    exp12_verdict: str | None = None
    has_competing_reading: bool = False
    competing_notes: list[str] = field(default_factory=list)
    contextual_note: str | None = None


@dataclass
class ParsedUnit:
    glyphs: str
    codepoints: list[str]
    kane_display: str
    refined_display: str
    gloss: str | None
    provenance_tier: str
    harmony_4way: str | None
    syllable_type: str | None
    primary_vowel: str | None
    is_ligature: bool = False
    is_unresolved: bool = False
    is_gap: bool = False
    has_conflict: bool = False
    exp12_verdict: str | None = None
    competing_notes: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# 5. Unified Multi-Layer Lexicon Loader
# ---------------------------------------------------------------------------
def load_unified_lexicon(
    multilayer_path: pathlib.Path | None = None,
    scout_path: pathlib.Path | None = None,
    exp12_path: pathlib.Path | None = None,
    multilayer_v2_path: pathlib.Path | None = None,
) -> dict[str, SignEntry]:
    """Load unified multi-layer lexicon without mutating any data files on disk."""
    ml_path = multilayer_path or (PROCESSED / "lexicon_multilayer.json")
    sc_path = scout_path or (PROCESSED / "scout_literature_additions.json")
    e12_path = exp12_path or EXP12_METRICS
    v2_path = multilayer_v2_path or (PROCESSED / "lexicon_multilayer_v2.json")

    ml_data = json.loads(ml_path.read_text(encoding="utf-8"))
    sc_data = json.loads(sc_path.read_text(encoding="utf-8")) if sc_path.exists() else {}
    e12_data = json.loads(e12_path.read_text(encoding="utf-8")) if e12_path.exists() else {}
    v2_data = json.loads(v2_path.read_text(encoding="utf-8")) if v2_path.exists() else None

    # Index EXP12 verdicts by codepoint (e.g. 'U+18BC2')
    exp12_by_cp: dict[str, dict[str, Any]] = {}
    for row in e12_data.get("per_proposal", []):
        exp12_by_cp[row["codepoint"].upper()] = row

    # Index Scout newly resolved 9 signs
    scout_resolved: dict[str, dict[str, Any]] = {}
    for row in sc_data.get("newly_resolved_from_40_queue", []):
        scout_resolved[row["codepoint"].upper()] = row

    # Index Scout contextual notes
    scout_ctx: dict[str, dict[str, Any]] = {}
    for row in sc_data.get("contextual_and_variant_notes_remaining", []):
        scout_ctx[row["codepoint"].upper()] = row

    # Index Scout recent 2023-2025 literature proposals
    recent_by_cp: dict[str, list[str]] = {}
    rec = sc_data.get("recent_2023_2025_literature_updates", {})
    for key, obj in rec.items():
        cit = obj.get("citation", key)
        for prop in obj.get("proposals", []):
            uc = prop.get("unicode")
            if uc:
                recent_by_cp.setdefault(uc.upper(), []).append(
                    f"{key}: {prop.get('reading')} ({cit.split(',')[0]})"
                )

    # Contextual glosses from Scout (specifically #307, #299, #284, #232; #227 stays UNRESOLVED with note)
    CONTEXTUAL_GLOSS_MAP: dict[str, tuple[str, str]] = {
        "U+18BB4": ("[ASSERT]", "sentence-final assertion particle (#307-y)"),
        "U+18BAC": ("[FIRST.WIFE?]", "first/legal wife in ci-#299 (CWJ 407)"),
        "U+18B9C": ("[IMPERIAL?]", "imperial/emperor in #284-zü när-i ui"),
        "U+18C20": ("[AWARD?]", "was awarded/received in #232-i o-oi"),
    }

    # Build base entries from lexicon_multilayer.json
    entries_src = ml_data["entries"]
    v2_entries = v2_data.get("entries", {}) if isinstance(v2_data, dict) else {}

    unified: dict[str, SignEntry] = {}

    for ch, raw in entries_src.items():
        cp = raw["codepoint"].upper()  # e.g. 'U+18B01'
        k = raw["kane2009"]
        exp07 = raw.get("exp07_ou_split")
        rt = raw.get("ronatas2026")
        cal = raw.get("babelstone_calendar")
        lig = raw.get("ligature_notes")
        otake = raw.get("otake2017")
        ch1985_list = k.get("ch1985") or []
        ch1985_str = ch1985_list[0] if ch1985_list else None

        # Apply U+18C99 parser fix (Appendix 4 附4, NEVER #004 siu!)
        if cp == "U+18C99":
            ch1985_str = "附4"

        competing_notes: list[str] = []
        has_conflict = False
        exp12_verdict = None
        if cp in exp12_by_cp:
            exp12_verdict = exp12_by_cp[cp]["verdict"]
            if exp12_verdict == "CONFLICTING_EVIDENCE":
                has_conflict = True
                competing_notes.append(
                    f"EXP12 CONFLICTING_EVIDENCE for Róna-Tas proposal '{rt.get('reading_or_gloss') if rt else ''}'"
                )

        if cp in recent_by_cp:
            competing_notes.extend(recent_by_cp[cp])

        if otake and otake.get("otake_reading"):
            competing_notes.append(f"Otake2017: {otake['otake_reading']}")

        kane_norm = k.get("norm_reading")
        kane_raw = k.get("raw_reading")
        kane_gloss = k.get("gloss")
        kane_cat = k.get("category", "undeciphered")

        # Determine provenance tier & active reading/gloss
        prov = PROV_UNRES
        active_reading: str | None = None
        active_gloss: str | None = None
        refined_reading: str | None = None
        h4 = raw.get("refined_harmony_4way")
        stype = k.get("syllable_type")
        pv = k.get("primary_vowel")

        # Priority 1: Kane 2009 confirmed
        if kane_cat != "undeciphered" and (kane_norm or kane_gloss):
            prov = PROV_KANE
            active_reading = kane_norm
            active_gloss = kane_gloss
            refined_reading = apply_front_rounded_refinement(kane_norm, exp07) if kane_norm else None
        # Priority 2: BabelStone Calendar Anchor (e.g., U+18CA7 SEVEN)
        elif cal:
            prov = PROV_CALENDAR
            active_gloss = "SEVEN" if "seven" in str(cal).lower() else str(cal[0].get("gloss", "")).upper()
            if rt:
                competing_notes.append(f"RT2026 phonetic proposal: {rt.get('reading_or_gloss')}")
        # Priority 3: Ligature component U+18CD1 (part of #380 qudug)
        elif cp == "U+18CD1" or lig:
            prov = PROV_LIGATURE
            active_reading = "qudug_part"
            active_gloss = "BLESSING"
        # Priority 4: Róna-Tas 2026 proposals (EXP08 + EXP12 blind cross-test)
        elif rt:
            rt_val = rt.get("reading_or_gloss")
            rt_norm = rt.get("norm_reading")
            rt_kind = rt.get("kind", "")
            if exp12_verdict == "INDEPENDENTLY_CORROBORATED":
                prov = PROV_RT_CORR
            else:
                prov = PROV_RT_PROP
            if rt_kind == "published_logogram_gloss" or (rt_val and rt_val.isupper()):
                active_gloss = rt_val
            else:
                active_reading = rt_norm or normalize_kane_reading(rt_val or "")
                refined_reading = active_reading
                ph = rt.get("phonology") or decompose_phonology(active_reading or "")
                stype = ph.get("syllable_type")
                pv = ph.get("primary_vowel")
                h4 = ph.get("harmony_3way")
            if rt.get("competing_readings"):
                competing_notes.append(f"RT2026 competing: {rt['competing_readings']}")
        # Priority 5: Scout 2010–2025 literature additions (9 signs)
        elif cp in scout_resolved:
            sr = scout_resolved[cp]
            prov = PROV_SCOUT
            prop = sr.get("proposal", "")
            s_gloss = sr.get("semantic_gloss")
            if cp == "U+18CD2":
                prov = PROV_LIGATURE
                active_reading = "qudug"
                active_gloss = "BLESSING"
            elif cp == "U+18BB9":
                active_gloss = "COMPOSE"
            elif cp == "U+18CCB":
                active_gloss = "EIGHTY"
                active_reading = "nai"
                refined_reading = "nai"
            else:
                norm_p = normalize_kane_reading(prop.split("/")[0].split("~")[0])
                active_reading = norm_p or None
                refined_reading = active_reading
                if s_gloss:
                    active_gloss = s_gloss
                ph = sr.get("phonology") or {}
                stype = ph.get("syllable_type")
                pv = ph.get("primary_vowel")
                h4 = ph.get("harmony_3way")
            if sr.get("status") == "published_proposal_competing_base_reading":
                has_conflict = True
                competing_notes.append(f"Scout competing note: {sr.get('allograph_of', '')}")
        # Priority 6: Contextual gloss (#307, #299, #284, #232)
        elif cp in CONTEXTUAL_GLOSS_MAP:
            prov = PROV_CONTEXT
            active_gloss = CONTEXTUAL_GLOSS_MAP[cp][0]
        # Optional overlay from lexicon_multilayer_v2.json if it resolved any remaining sign
        elif ch in v2_entries:
            v2e = v2_entries[ch]
            v2_disp = v2e.get("consensus_reading_for_display", {})
            if v2_disp.get("source_tier") not in (None, "tier4_undeciphered"):
                v2_sc = v2e.get("scout_literature") or {}
                if v2_sc.get("proposal"):
                    prov = PROV_SCOUT
                    active_reading = normalize_kane_reading(v2_sc["proposal"])
                    refined_reading = active_reading

        ctx_note = scout_ctx[cp]["note"] if cp in scout_ctx else None
        if cp == "U+18C99":
            ctx_note = "Appendix 4 (附4, N4725R #411); NOT Hohhot #004 <siu>. Remains undeciphered."

        unified[ch] = SignEntry(
            char=ch,
            codepoint=cp,
            kane_no=k.get("kane_no"),
            ch1985=ch1985_str,
            category=kane_cat,
            kane_reading=kane_norm,
            kane_raw_reading=kane_raw,
            kane_gloss=kane_gloss,
            refined_reading=refined_reading,
            refined_harmony_4way=h4,
            syllable_type=stype,
            primary_vowel=pv,
            provenance_tier=prov,
            active_reading=active_reading,
            active_gloss=active_gloss,
            exp12_verdict=exp12_verdict,
            has_competing_reading=has_conflict,
            competing_notes=competing_notes,
            contextual_note=ctx_note,
        )

    return unified


# ---------------------------------------------------------------------------
# 6. KhitanReader Engine
# ---------------------------------------------------------------------------
class KhitanReader:
    """Production Khitan Small Script Interlinear Reader v3, Contextual WSD & SOV Clause Translator."""

    def __init__(
        self,
        enable_cognate_matcher: bool = True,
        enable_baxter_sagart: bool = True,
        mode: str = READER_MODE_FULL_SCHOLARLY,
        exclude_doc_sigla: Iterable[str] | None = None,
        enable_onomasticon: bool = True,
        enable_wsd: bool = True,
        root_lexicon_path: pathlib.Path | None = None,
        onomasticon_path: pathlib.Path | None = None,
    ) -> None:
        if mode not in VALID_READER_MODES:
            raise ValueError(f"Invalid reader mode '{mode}'. Expected one of {sorted(VALID_READER_MODES)}.")
        self.mode = mode
        self.exclude_doc_sigla: set[str] = normalize_doc_sigla(exclude_doc_sigla)
        self.lexicon: dict[str, SignEntry] = load_unified_lexicon()
        self.enable_cognate_matcher = enable_cognate_matcher
        self.enable_baxter_sagart = enable_baxter_sagart
        self.enable_onomasticon = enable_onomasticon and (mode != READER_MODE_V1)
        self.enable_wsd = enable_wsd and (mode != READER_MODE_V1)

        # Precompute Chinese Liao Early Mandarin syllable patterns from Baxter-Sagart TSV
        self._mc_by_zi = load_middle_chinese_lexicon() if enable_baxter_sagart else {}
        self._phrase_entries = self._compile_phrase_table()

        # Precompute ILCAA Dagur + Written Mongolian exact stem lookup
        self._dagur_index: dict[str, list[dict[str, str]]] = {}
        self._wm_index: dict[str, list[dict[str, str]]] = {}
        if enable_cognate_matcher:
            self._build_cognate_indices()

        # v2 assets: EXP18 scholarly roots & phrases + EXP17 3-4 block Liao/Jin onomasticon
        self._scholarly_roots: dict[str, dict[str, Any]] = {}
        self._scholarly_roots_refined: dict[str, dict[str, Any]] = {}
        self._scholarly_phrases_by_len: dict[int, list[dict[str, Any]]] = defaultdict(list)
        self._pos_predictions: dict[str, dict[str, Any]] = {}
        self._n_roots_excluded = 0
        self._n_phrases_excluded = 0
        self._n_phrases_loaded = 0

        if self.mode != READER_MODE_V1:
            self._load_and_filter_scholarly_lexicon(root_lexicon_path)

        self._onomasticon_34_by_len_onset: dict[tuple[int, str], list[dict[str, Any]]] = defaultdict(list)
        self._n_onomasticon_34_loaded = 0
        if self.enable_onomasticon:
            self._load_and_index_onomasticon(onomasticon_path)

    def _is_entry_excluded_blind(self, entry: dict[str, Any]) -> bool:
        """Zero-leakage quarantine filter for strict_blind mode."""
        if entry.get("entry_kind") == "COMPUTATIONAL_COGNATE_CANDIDATE":
            return True
        if self.mode != READER_MODE_STRICT_BLIND or not self.exclude_doc_sigla:
            return False
        # Rule 1: Strict Gao Shi quarantine via EXP18 attested_outside_gaoshi flag
        # (excludes ALL 162 Gao-only roots & 169 Gao-only phrases while keeping
        #  the 628 roots / 607 phrases verified outside Gao Shi in Kane/WJ/CWJ/other inscriptions)
        if "Gao" in self.exclude_doc_sigla and entry.get("attested_outside_gaoshi") is False:
            return True
        # Rule 2: For any non-Gao excluded sigla (e.g., Dao, Ren, Lang, Xuan, etc.),
        # quarantine every entry whose non-empty provenance_docs are ALL inside exclude_doc_sigla
        other_excl = self.exclude_doc_sigla - {"Gao"}
        if other_excl:
            pdocs = {
                normalize_doc_siglum(str(d))
                for d in (entry.get("provenance_docs") or [])
                if str(d).strip()
            }
            if pdocs and pdocs <= self.exclude_doc_sigla:
                return True
        return False

    def _load_and_filter_scholarly_lexicon(self, path: pathlib.Path | None = None) -> None:
        raw = load_scholarly_root_lexicon(path)
        for key, entry in (raw.get("scholarly_roots") or {}).items():
            if self._is_entry_excluded_blind(entry):
                self._n_roots_excluded += 1
                continue
            self._scholarly_roots[key] = entry
            s_ref = entry.get("stem_refined")
            if s_ref and s_ref != key and s_ref not in self._scholarly_roots_refined:
                self._scholarly_roots_refined[s_ref] = entry

        for ph in (raw.get("scholarly_phrases") or []):
            seq = ph.get("stem_sequence") or []
            if len(seq) < 2 or len(seq) > 6:
                continue
            if self._is_entry_excluded_blind(ph):
                self._n_phrases_excluded += 1
                continue
            clean_stem_seq = tuple(self._clean_seq_key(x) for x in seq)
            kseq = ph.get("kane_sequence") or seq
            clean_kane_seq = tuple(self._clean_seq_key(x) for x in kseq)
            self._scholarly_phrases_by_len[len(seq)].append({
                **ph,
                "_stem_tuple": clean_stem_seq,
                "_kane_tuple": clean_kane_seq,
            })
            self._n_phrases_loaded += 1

        self._pos_predictions = raw.get("pos_predictions_recurring_stems") or {}

    @staticmethod
    def _clean_seq_key(token_key: str) -> str:
        parts = []
        for p in token_key.split("."):
            if p.startswith("?") and not p.startswith("?("):
                p = p[1:]
            if p.endswith("!"):
                p = p[:-1]
            parts.append(p)
        return ".".join(parts)

    def _load_and_index_onomasticon(self, path: pathlib.Path | None = None) -> None:
        """Index high-specificity 3-4 block Official Titles, Prefectures & Reign Eras by
        (length, compatible first-syllable onset class) for fast, low-FPR matching."""
        raw = load_liao_jin_onomasticon(path)
        allowed_cats = {"OFFICIAL_TITLE", "PREFECTURE_TOPONYM", "REIGN_ERA_DYNASTY"}
        # Build compatible onset class adjacency for fast lookup
        compat_neighbors: dict[str, set[str]] = defaultdict(set)
        for (a, b) in _LIAO_ONSET_COMPAT:
            compat_neighbors[a].add(b)
            compat_neighbors[b].add(a)

        for e in (raw.get("entries") or []):
            plen = e.get("length", 0)
            if plen not in (3, 4) or e.get("category") not in allowed_cats:
                continue
            vars_list = e.get("liao_variants") or []
            if len(vars_list) != plen or any(not v for v in vars_list):
                continue
            self._n_onomasticon_34_loaded += 1
            first_onsets: set[str] = set()
            for v in vars_list[0]:
                oc = _liao_syl_feat(v)[0]
                first_onsets.add(oc)
                first_onsets.update(compat_neighbors.get(oc, ()))
            for oc in first_onsets:
                self._onomasticon_34_by_len_onset[(plen, oc)].append(e)

    def get_lexicon_audit(self) -> dict[str, Any]:
        """Return a zero-leakage audit summary of active v2/v3 lexical resources."""
        return {
            "mode": self.mode,
            "enable_wsd": self.enable_wsd,
            "exclude_doc_sigla": sorted(self.exclude_doc_sigla),
            "n_scholarly_roots_loaded": len(self._scholarly_roots),
            "n_scholarly_roots_excluded": self._n_roots_excluded,
            "n_scholarly_phrases_loaded": self._n_phrases_loaded,
            "n_scholarly_phrases_excluded": self._n_phrases_excluded,
            "n_onomasticon_34_loaded": self._n_onomasticon_34_loaded,
        }

    def _compile_phrase_table(self) -> list[dict[str, Any]]:
        """Compile curated Liao/Jin historical phrases with exact KSS patterns +
        Baxter-Sagart Liao Early Mandarin phonological syllable lists."""
        compiled = []
        for item in LIAO_JIN_PHRASES:
            zh = item["zh"]
            # Generate Baxter-Sagart Liao EM syllable options per Chinese character
            em_options: list[list[str]] = []
            can_phono = True
            for zi in zh:
                recs = self._mc_by_zi.get(zi, [])
                if not recs:
                    can_phono = False
                    break
                syls = sorted({r["liao_em"] for r in recs if r.get("liao_em")})
                if not syls:
                    can_phono = False
                    break
                em_options.append(syls)

            # Determine length(s) from exact patterns and Chinese char count
            exact_pats = [tuple(p) for p in item.get("exact_patterns", [])]
            compiled.append({
                **item,
                "exact_patterns": exact_pats,
                "zh_len": len(zh),
                "em_options": em_options if can_phono and len(zh) >= 2 else None,
            })
        # Sort longest exact patterns / longest zh first for greedy non-overlapping matching
        compiled.sort(
            key=lambda x: max([len(p) for p in x["exact_patterns"]] + [x["zh_len"]]),
            reverse=True,
        )
        return compiled

    def _build_cognate_indices(self) -> None:
        """Build high-precision Dagur & Written Mongolian stem lookup from ILCAA 2026."""
        entries = load_ilcaa_mongolic_dagur()
        # Exclude trivial 1-2 char words and hyper-generic English function words
        for e in entries:
            en = e.get("en", "").strip()
            if not en:
                continue
            pos = e.get("pos", "")
            rec = {"wm": e["wm_raw"], "dagur": e["dagur_raw"], "en": en, "pos": pos}
            for df in e.get("dagur", []):
                if len(df) >= 3:
                    self._dagur_index.setdefault(df, []).append(rec)
                    # Also index front/back normalized key for q/k/h correspondence
                    alt = df.replace("k", "q")
                    if alt != df:
                        self._dagur_index.setdefault(alt, []).append(rec)
            wm = e.get("wm", "")
            if len(wm) >= 4:
                self._wm_index.setdefault(wm, []).append(rec)

    # -----------------------------------------------------------------------
    # Block-level Parsing (ZWJ-stripped ligature + per-glyph provenance)
    # -----------------------------------------------------------------------
    def parse_block_units(self, raw_token: str) -> list[ParsedUnit]:
        """Parse a raw block string (e.g. '𘱚𘮒𘲦', '𘱛𘳑𘱦', '□', '𘲽□𘱸') into ParsedUnits,
        automatically resolving ZWJ-stripped U+18C5B+U+18CD1 -> 'qudug'."""
        cleaned = raw_token.replace(FILLER_CHAR, "").replace(ZWJ, "").strip()
        if not cleaned or _is_gap_token(cleaned):
            return [ParsedUnit(
                glyphs=cleaned or "□",
                codepoints=[],
                kane_display="□",
                refined_display="□",
                gloss="GAP",
                provenance_tier=PROV_UNRES,
                harmony_4way=None,
                syllable_type=None,
                primary_vowel=None,
                is_gap=True,
                is_unresolved=True,
            )]

        units: list[ParsedUnit] = []
        i = 0
        n = len(cleaned)
        while i < n:
            ch = cleaned[i]
            if ch in GAP_CHARS or ch == "?":
                units.append(ParsedUnit(
                    glyphs="□",
                    codepoints=[],
                    kane_display="□",
                    refined_display="□",
                    gloss="GAP",
                    provenance_tier=PROV_UNRES,
                    harmony_4way=None,
                    syllable_type=None,
                    primary_vowel=None,
                    is_gap=True,
                    is_unresolved=True,
                ))
                i += 1
                continue

            if not is_kss(ch):
                i += 1
                continue

            # Detect ZWJ-stripped #380 ligature: U+18C5B + U+18CD1 -> qudug!
            if ch == CHAR_IA_335 and i + 1 < n and cleaned[i + 1] == CHAR_QUDUG_380B:
                units.append(ParsedUnit(
                    glyphs=ch + cleaned[i + 1],
                    codepoints=["18C5B", "18CD1"],
                    kane_display="qudug",
                    refined_display="qudug",
                    gloss="BLESSING",
                    provenance_tier=PROV_LIGATURE,
                    harmony_4way="back_ou",
                    syllable_type="POLY",
                    primary_vowel="u",
                    is_ligature=True,
                    is_unresolved=False,
                ))
                i += 2
                continue

            # Detect LUCK4 variant U+18CD2 -> qudug
            if ch == CHAR_LUCK4_278:
                units.append(ParsedUnit(
                    glyphs=ch,
                    codepoints=["18CD2"],
                    kane_display="qudug",
                    refined_display="qudug",
                    gloss="BLESSING",
                    provenance_tier=PROV_LIGATURE,
                    harmony_4way="back_ou",
                    syllable_type="POLY",
                    primary_vowel="u",
                    is_ligature=True,
                    is_unresolved=False,
                ))
                i += 1
                continue

            se = self.lexicon.get(ch)
            if se is None:
                cph = cp_hex(ch)
                units.append(ParsedUnit(
                    glyphs=ch,
                    codepoints=[cph],
                    kane_display=f"?({cph})",
                    refined_display=f"?({cph})",
                    gloss=None,
                    provenance_tier=PROV_UNRES,
                    harmony_4way=None,
                    syllable_type=None,
                    primary_vowel=None,
                    is_unresolved=True,
                ))
                i += 1
                continue

            # Build Kane display and Refined display
            if se.provenance_tier == PROV_KANE:
                if se.kane_gloss and se.kane_reading:
                    k_disp = f"[{se.kane_gloss}]"
                    r_disp = f"[{se.kane_gloss}:{se.refined_reading or se.kane_reading}]"
                elif se.kane_gloss:
                    k_disp = f"[{se.kane_gloss}]"
                    r_disp = f"[{se.kane_gloss}]"
                else:
                    k_disp = se.kane_reading or f"?({cp_hex(ch)})"
                    r_disp = se.refined_reading or k_disp
                is_unres = False
            elif se.provenance_tier == PROV_CALENDAR:
                k_disp = f"[{se.active_gloss}]"
                r_disp = f"[{se.active_gloss}]"
                is_unres = False
            elif se.provenance_tier == PROV_LIGATURE:
                k_disp = "qudug"
                r_disp = "qudug"
                is_unres = False
            elif se.provenance_tier == PROV_RT_CORR:
                k_disp = se.active_reading or f"[{se.active_gloss}]"
                r_disp = k_disp
                is_unres = False
            elif se.provenance_tier == PROV_RT_PROP:
                base = f"[{se.active_gloss}]" if se.active_gloss else (se.active_reading or f"?({cp_hex(ch)})")
                flag = "!" if se.has_competing_reading else ""
                k_disp = f"?{base}{flag}"
                r_disp = k_disp
                is_unres = False
            elif se.provenance_tier == PROV_SCOUT:
                base = f"[{se.active_gloss}]" if se.active_gloss and not se.active_reading else (se.active_reading or f"[{se.active_gloss}]")
                k_disp = base
                r_disp = base
                is_unres = False
            elif se.provenance_tier == PROV_CONTEXT:
                k_disp = f"?({cp_hex(ch)})"
                r_disp = se.active_gloss or k_disp
                is_unres = False
            else:
                k_disp = f"?({cp_hex(ch)})"
                r_disp = k_disp
                is_unres = True

            units.append(ParsedUnit(
                glyphs=ch,
                codepoints=[cp_hex(ch)],
                kane_display=k_disp,
                refined_display=r_disp,
                gloss=se.active_gloss,
                provenance_tier=se.provenance_tier,
                harmony_4way=se.refined_harmony_4way,
                syllable_type=se.syllable_type,
                primary_vowel=se.primary_vowel,
                is_ligature=False,
                is_unresolved=is_unres,
                has_conflict=se.has_competing_reading,
                exp12_verdict=se.exp12_verdict,
                competing_notes=list(se.competing_notes),
            ))
            i += 1

        return units

    # -----------------------------------------------------------------------
    # Morphological Segmentation + Harmony & Vowel-Overlapping Audit
    # -----------------------------------------------------------------------
    def _stem_has_vowel_or_logo(self, stem_units: list[ParsedUnit]) -> bool:
        """Phonotactic guard: a valid stem must contain a logogram/ligature OR a vowel
        (so bare C onsets like 'g' or 'c' are never stranded as a fake stem)."""
        for u in stem_units:
            if u.gloss or u.is_ligature or u.is_unresolved:
                return True
            if u.primary_vowel or any(v in u.kane_display.lower() for v in "aeiouöü"):
                return True
        return False

    def _unit_clean_key(self, u: ParsedUnit) -> str:
        """Clean key for suffix/lexicon matching (strips leading '?' and trailing '!')."""
        s = u.kane_display
        if s.startswith("?") and not s.startswith("?("):
            s = s[1:]
        if s.endswith("!"):
            s = s[:-1]
        return s

    def analyze_morphology(self, units: list[ParsedUnit]) -> dict[str, Any]:
        """Segment a block into stem_units + suffix_chain, and audit 4-class vowel
        harmony and adjacent (C)V->VC vowel-overlapping consistency."""
        if not units or any(u.is_gap for u in units):
            return {
                "stem_kane": "□" if not units else ".".join(u.kane_display for u in units),
                "stem_refined": "□" if not units else ".".join(u.refined_display for u in units),
                "stem_units": units,
                "suffix_chain": [],
                "morph_segmentation": ".".join(u.refined_display for u in units) if units else "□",
                "morph_tags": [],
                "harmony_status": "N/A",
                "harmony_classes": [],
                "cv_vc_pairs": 0,
                "cv_vc_exact_matches": 0,
                "cv_vc_harmony_matches": 0,
            }

        full_key = ".".join(self._unit_clean_key(u) for u in units)
        stem_units = list(units)
        suffixes: list[dict[str, str]] = []

        # Only segment multi-unit blocks that are NOT intact protected words
        if len(stem_units) >= 2 and full_key not in PROTECTED_INTACT_STEMS:
            # Step 1: check compound suffixes from right (up to 2 passes)
            for _ in range(2):
                matched_comp = False
                cur_keys = tuple(self._unit_clean_key(u) for u in stem_units)
                cur_full = ".".join(cur_keys)
                if cur_full in PROTECTED_INTACT_STEMS or cur_full in CORE_KHITAN_LEXICON:
                    break
                for pat, tag, desc in COMPOUND_SUFFIXES:
                    plen = len(pat)
                    if len(stem_units) > plen and cur_keys[-plen:] == pat:
                        cand_stem = stem_units[:-plen]
                        if self._stem_has_vowel_or_logo(cand_stem):
                            suf_units = stem_units[-plen:]
                            suffixes.insert(0, {
                                "form": ".".join(u.refined_display for u in suf_units),
                                "kane_form": ".".join(u.kane_display for u in suf_units),
                                "tag": tag,
                                "desc": desc,
                            })
                            stem_units = cand_stem
                            matched_comp = True
                            break
                if not matched_comp:
                    break

            # Step 2: iteratively strip single-glyph suffixes respecting outer->inner paradigm order
            max_layer = 3
            for _ in range(3):
                if len(stem_units) < 2:
                    break
                cur_full = ".".join(self._unit_clean_key(u) for u in stem_units)
                if cur_full in PROTECTED_INTACT_STEMS or cur_full in CORE_KHITAN_LEXICON:
                    break
                last = stem_units[-1]
                last_key = self._unit_clean_key(last)
                if last.gloss or last.is_ligature or last.is_unresolved:
                    break
                if last_key in SINGLE_SUFFIXES:
                    tag, layer = SINGLE_SUFFIXES[last_key]
                    if layer <= max_layer:
                        cand_stem = stem_units[:-1]
                        if self._stem_has_vowel_or_logo(cand_stem):
                            suffixes.insert(0, {
                                "form": last.refined_display,
                                "kane_form": last.kane_display,
                                "tag": tag,
                                "desc": tag,
                            })
                            stem_units = cand_stem
                            max_layer = layer - 1 if layer == 3 else layer
                            continue
                break

        stem_kane = ".".join(u.kane_display for u in stem_units)
        stem_refined = ".".join(u.refined_display for u in stem_units)
        if suffixes:
            morph_seg = stem_refined + "".join(f"-{s['form']}" for s in suffixes)
        else:
            morph_seg = stem_refined

        # Audit 4-class vowel harmony across non-neutral units
        h_classes = [u.harmony_4way for u in units if u.harmony_4way]
        front_set = {"front_e", "front_öü"}
        back_set = {"back_a", "back_ou"}
        informative = [h for h in h_classes if h in front_set or h in back_set]
        if len(informative) < 2:
            if any(h in front_set for h in informative):
                h_status = "SINGLE_FRONT"
            elif any(h in back_set for h in informative):
                h_status = "SINGLE_BACK"
            elif any(h == "neutral_i" for h in h_classes):
                h_status = "NEUTRAL_ONLY"
            else:
                h_status = "N/A"
        else:
            has_f = any(h in front_set for h in informative)
            has_b = any(h in back_set for h in informative)
            if has_f and not has_b:
                h_status = "CONSISTENT_FRONT"
            elif has_b and not has_f:
                h_status = "CONSISTENT_BACK"
            else:
                h_status = "MIXED_HARMONY"

        # Audit adjacent (C)V -> VC vowel-overlapping consistency (EXP07 rule!)
        cv_vc_pairs = 0
        cv_vc_exact = 0
        cv_vc_harm = 0
        for a, b in zip(units, units[1:]):
            if a.syllable_type in ("CV", "V") and b.syllable_type == "VC":
                if a.primary_vowel and b.primary_vowel:
                    cv_vc_pairs += 1
                    va = a.primary_vowel.replace("ö", "o").replace("ü", "u")
                    vb = b.primary_vowel.replace("ö", "o").replace("ü", "u")
                    if va == vb:
                        cv_vc_exact += 1
                    ha, hb = a.harmony_4way, b.harmony_4way
                    if ha == hb or (ha in front_set and hb in front_set) or (ha in back_set and hb in back_set) or "neutral_i" in (ha, hb):
                        cv_vc_harm += 1

        return {
            "stem_kane": stem_kane,
            "stem_refined": stem_refined,
            "stem_units": stem_units,
            "suffix_chain": suffixes,
            "morph_segmentation": morph_seg,
            "morph_tags": [s["tag"] for s in suffixes],
            "harmony_status": h_status,
            "harmony_classes": h_classes,
            "cv_vc_pairs": cv_vc_pairs,
            "cv_vc_exact_matches": cv_vc_exact,
            "cv_vc_harmony_matches": cv_vc_harm,
        }

    # -----------------------------------------------------------------------
    # Single-Block Lexical Glossing (Core Lexicon + Logograms + Calendar + Cognates)
    # -----------------------------------------------------------------------
    def _lookup_cognate(self, stem_kane: str, stem_refined: str) -> dict[str, Any] | None:
        """High-precision fallback to ILCAA Dagur / Written Mongolian cognate index."""
        if not self.enable_cognate_matcher:
            return None
        if "[" in stem_kane or "?" in stem_kane or "□" in stem_kane:
            return None
        flat_ref = normalize_mongolic_word(stem_refined.replace(".", ""))
        flat_kane = normalize_mongolic_word(stem_kane.replace(".", ""))
        candidates = []
        for form in (flat_ref, flat_kane):
            if not form or len(form) < 3:
                continue
            if form in self._dagur_index:
                rec = self._dagur_index[form][0]
                candidates.append(("Dagur", form, rec))
            elif len(form) >= 4 and form in self._wm_index:
                rec = self._wm_index[form][0]
                candidates.append(("WM", form, rec))
        if not candidates:
            return None
        lang, form, rec = candidates[0]
        short_en = rec["en"].split(";")[0].split(",")[0].strip()
        return {
            "source": "COGNATE_CANDIDATE",
            "lang": lang,
            "matched_form": form,
            "wm": rec["wm"],
            "dagur": rec["dagur"],
            "en": f"~{short_en} (cf. {lang} {rec['dagur'] or rec['wm']})",
            "pl": f"~{short_en} (por. {lang})",
            "tags": [w.lower() for w in re.findall(r"[A-Za-z]{3,}", short_en)],
        }

    def analyze_block(self, raw_token: str) -> dict[str, Any]:
        """Full single-block analysis (before multi-block phrase recognition)."""
        units = self.parse_block_units(raw_token)
        morph = self.analyze_morphology(units)

        is_gap = any(u.is_gap for u in units)
        has_unresolved = any(u.is_unresolved for u in units)
        has_conflict = any(u.has_conflict for u in units)
        provenance_tiers = sorted({u.provenance_tier for u in units})
        competing_notes = [n for u in units for n in u.competing_notes]

        kane_full = ".".join(u.kane_display for u in units)
        refined_full = ".".join(u.refined_display for u in units)
        clean_stem = ".".join(self._unit_clean_key(u) for u in morph["stem_units"])
        clean_full = ".".join(self._unit_clean_key(u) for u in units)
        clean_stem_ref = ".".join(
            (u.refined_display[1:] if u.refined_display.startswith("?") and not u.refined_display.startswith("?(") else u.refined_display).rstrip("!")
            for u in morph["stem_units"]
        )
        clean_full_ref = ".".join(
            (u.refined_display[1:] if u.refined_display.startswith("?") and not u.refined_display.startswith("?(") else u.refined_display).rstrip("!")
            for u in units
        )

        gloss_en: str | None = None
        gloss_pl: str | None = None
        gloss_source: str | None = None
        concept_tags: list[str] = []
        confidence_tier = TIER_D
        pos_tag: str | None = None
        scholarly_meta: dict[str, Any] | None = None

        if is_gap:
            gloss_en = "[LACUNA]"
            gloss_pl = "[LUKA]"
            gloss_source = "GAP"
            confidence_tier = TIER_D
            pos_tag = "GAP"
        else:
            # 1. Check exact Zodiac animal / Celestial color
            for pats, en_z, pl_z, stem_zh in ZODIAC_PATTERNS:
                if clean_stem in pats or clean_full in pats:
                    gloss_en = f"{en_z} ({stem_zh})"
                    gloss_pl = f"{pl_z} ({stem_zh})"
                    gloss_source = "CALENDAR_ZODIAC"
                    concept_tags = ["zodiac", "calendar", en_z.split("/")[0]]
                    confidence_tier = TIER_A
                    pos_tag = "CALENDAR"
                    break

            if not gloss_en:
                for pats, en_c, pl_c, stem_zh in COLOR_PATTERNS:
                    if clean_stem in pats or clean_full in pats:
                        gloss_en = f"{en_c}"
                        gloss_pl = f"{pl_c}"
                        gloss_source = "CALENDAR_COLOR"
                        concept_tags = ["color", "calendar", en_c.split("/")[0].split()[0]]
                        confidence_tier = TIER_A
                        pos_tag = "CALENDAR"
                        break

            # 2. Check Core Khitan Lexicon (full block or stem)
            if not gloss_en:
                hit = CORE_KHITAN_LEXICON.get(clean_full) or CORE_KHITAN_LEXICON.get(clean_stem)
                if hit:
                    en_g, pl_g, pos, tags, t_ovr = hit
                    gloss_en = en_g
                    gloss_pl = pl_g
                    gloss_source = "CORE_KHITAN_LEXICON"
                    concept_tags = list(tags)
                    pos_tag = pos
                    stem_provs = {u.provenance_tier for u in morph["stem_units"]}
                    all_stem_confirmed = stem_provs <= {PROV_KANE, PROV_CALENDAR, PROV_LIGATURE}
                    if has_unresolved:
                        confidence_tier = TIER_D
                    elif not all_stem_confirmed:
                        confidence_tier = TIER_B
                    else:
                        confidence_tier = t_ovr

            # 3. Check Single-Unit or Head-Logogram Stem (e.g. [REGION].a-an, [RECORD].g-en, [COMPOSE].a-ar)
            if not gloss_en:
                stem_u = morph["stem_units"]
                head_u = stem_u[0] if stem_u else None
                if head_u and head_u.gloss and not head_u.is_unresolved:
                    lg = head_u.gloss
                    if lg in LOGOGRAM_GLOSSES:
                        gloss_en, gloss_pl = LOGOGRAM_GLOSSES[lg]
                        gloss_source = head_u.provenance_tier
                        concept_tags = [w.lower() for w in re.findall(r"[A-Za-z]+", gloss_en)]
                        if lg in NUMERAL_VALUES:
                            concept_tags.append(str(NUMERAL_VALUES[lg]))
                            concept_tags.append("numeral")
                            pos_tag = "NUM"
                        elif lg in ("COMPOSE", "KNOW", "BORN"):
                            pos_tag = "V"
                        else:
                            pos_tag = "N"
                        if head_u.provenance_tier in (PROV_KANE, PROV_CALENDAR, PROV_LIGATURE) and not has_unresolved:
                            confidence_tier = TIER_A
                        elif not has_unresolved:
                            confidence_tier = TIER_B
                        else:
                            confidence_tier = TIER_D
                    elif head_u.provenance_tier == PROV_CONTEXT and not has_unresolved:
                        gloss_en = lg
                        gloss_pl = lg
                        gloss_source = PROV_CONTEXT
                        confidence_tier = TIER_B
                        pos_tag = "PARTICLE"

            # 4. Check Contextual #307-y / #232-i single-block particles
            if not gloss_en and not has_unresolved:
                if any(u.codepoints == ["18BB4"] for u in units):
                    gloss_en = "[sentence-final assertion (#307)]"
                    gloss_pl = "[partykuła zdaniowa (#307)]"
                    gloss_source = PROV_CONTEXT
                    concept_tags = ["assertion"]
                    confidence_tier = TIER_B
                    pos_tag = "PARTICLE"
                elif any(u.codepoints == ["18C20"] for u in units):
                    gloss_en = "awarded/received? (#232)"
                    gloss_pl = "nadany/otrzymany? (#232)"
                    gloss_source = PROV_CONTEXT
                    concept_tags = ["award"]
                    confidence_tier = TIER_B
                    pos_tag = "V"
                elif any(u.codepoints == ["18B9C"] for u in units):
                    gloss_en = "imperial? (#284)"
                    gloss_pl = "cesarski? (#284)"
                    gloss_source = PROV_CONTEXT
                    concept_tags = ["imperial"]
                    confidence_tier = TIER_B
                    pos_tag = "ADJ"

            # 4b. v2 Scholarly Root Lexicon (EXP18 — strictly filtered in strict_blind mode!)
            if not gloss_en and not has_unresolved and self._scholarly_roots:
                s_hit = (
                    self._scholarly_roots.get(clean_full)
                    or self._scholarly_roots.get(clean_stem)
                    or self._scholarly_roots_refined.get(clean_full_ref)
                    or self._scholarly_roots_refined.get(clean_stem_ref)
                )
                if s_hit:
                    clean_en = _clean_scholarly_gloss_en(s_hit.get("gloss_en", ""), wsd_clean=self.enable_wsd)
                    if clean_en:
                        gloss_en = clean_en
                        gloss_pl = _select_scholarly_gloss_pl(
                            clean_en, s_hit.get("gloss_pl", ""), strict_parity=self.enable_wsd
                        )
                        c_tier = s_hit.get("consensus_tier", "SINGLE_AUTHOR_PROPOSAL")
                        pos_tag = s_hit.get("pos_scholarly") or "NOUN_COMMON"
                        stem_provs = {u.provenance_tier for u in morph["stem_units"]}
                        all_stem_confirmed = stem_provs <= {PROV_KANE, PROV_CALENDAR, PROV_LIGATURE}
                        # Strictly prevent Tier A inflation: ONLY CONFIRMED_BILINGUAL -> TIER_A;
                        # CROSS_AUTHOR_CONSENSUS & SINGLE_AUTHOR_PROPOSAL stay in TIER_B with provenance!
                        if c_tier == "CONFIRMED_BILINGUAL" and all_stem_confirmed:
                            confidence_tier = TIER_A
                            gloss_source = "SCHOLARLY_ROOT_CONFIRMED_BILINGUAL"
                        elif c_tier == "CROSS_AUTHOR_CONSENSUS":
                            confidence_tier = TIER_B
                            gloss_source = "SCHOLARLY_ROOT_CROSS_AUTHOR"
                        else:
                            confidence_tier = TIER_B
                            gloss_source = "SCHOLARLY_ROOT_SINGLE_AUTHOR"
                        concept_tags = [
                            w.lower() for w in re.findall(r"[A-Za-z]{2,}", clean_en)
                            if w.lower() not in {"to", "the", "of", "in", "an", "or", "by", "on", "at", "be"}
                        ]
                        if clean_stem in ("s.a.ri", "sh.a.ri", "z.a.ri") and "shari" not in concept_tags:
                            concept_tags.append("shari")
                        scholarly_meta = {
                            "consensus_tier": c_tier,
                            "sources": s_hit.get("sources", []),
                            "provenance_docs": s_hit.get("provenance_docs", []),
                            "attested_outside_gaoshi": s_hit.get("attested_outside_gaoshi"),
                            "pos_scholarly": pos_tag,
                        }

            # 5. Dynamic Dagur / Written Mongolian cognate fallback (only if fully resolved)
            if not gloss_en and not has_unresolved:
                cog = self._lookup_cognate(morph["stem_kane"], morph["stem_refined"])
                if cog:
                    gloss_en = cog["en"]
                    gloss_pl = cog["pl"]
                    gloss_source = "COGNATE_CANDIDATE"
                    concept_tags = cog["tags"]
                    confidence_tier = TIER_B
                    pos_tag = "COGNATE"

            # 6. Fallback confidence tiers when no lexical gloss matched
            if not gloss_en:
                if has_unresolved:
                    gloss_en = "[UNRESOLVED]"
                    gloss_pl = "[NIEROZPOZNANY]"
                    gloss_source = PROV_UNRES
                    confidence_tier = TIER_D
                    pos_tag = "UNRESOLVED"
                else:
                    # Fully readable phonetically! Check if corroborated/scout sign present
                    if any(t in (PROV_RT_CORR, PROV_SCOUT) for t in provenance_tiers):
                        confidence_tier = TIER_B if morph["morph_tags"] else TIER_C
                    else:
                        confidence_tier = TIER_C
                    gloss_en = f"[{morph['stem_refined']}]"
                    gloss_pl = f"[{morph['stem_refined']}]"
                    gloss_source = "PHONO_MORPH_ONLY"
                    # Attach morphological/EXP18 POS hint WITHOUT upgrading tier or claiming gloss
                    if any(t in ("PST/CVB", "CAUS-PST", "CVB", "PTCP", "CAUS", "CAUS/PTCP", "PASS", "CAUS.FUT", "PROG-CAUS-PST") for t in morph["morph_tags"]):
                        pos_tag = "VERB_INFERRED"
                    elif clean_stem in self._pos_predictions:
                        pos_tag = f"{self._pos_predictions[clean_stem].get('predicted_pos', 'UNKNOWN')}_PRED"
                    else:
                        pos_tag = "UNKNOWN"

        # Compose full morphological gloss string (e.g. 'state-GEN', 'path-INS')
        if morph["morph_tags"] and gloss_en and not is_gap:
            short_root = gloss_en.split("/")[0].split("(")[0].strip()
            morph_gloss = short_root + "-" + "-".join(morph["morph_tags"])
        else:
            morph_gloss = gloss_en or ""

        # If unresolved signs exist inside a non-gap block (e.g. partial gloss + unresolved glyph), ensure Tier D unless contextual
        if has_unresolved and confidence_tier not in (TIER_D,):
            confidence_tier = TIER_D

        blk_out = {
            "raw": raw_token,
            "unicode_clean": "".join(u.glyphs for u in units),
            "codepoints": [cp for u in units for cp in u.codepoints],
            "n_graphemes": sum(len(u.codepoints) for u in units),
            "kane_reading": kane_full,
            "refined_reading": refined_full,
            "stem_kane": morph["stem_kane"],
            "stem_refined": morph["stem_refined"],
            "morph_segmentation": morph["morph_segmentation"],
            "suffix_chain": morph["suffix_chain"],
            "morph_tags": morph["morph_tags"],
            "morph_gloss": morph_gloss,
            "gloss_en": gloss_en,
            "gloss_pl": gloss_pl,
            "gloss_source": gloss_source,
            "pos": pos_tag,
            "scholarly_meta": scholarly_meta,
            "concept_tags": concept_tags,
            "confidence_tier": confidence_tier,
            "provenance_tiers": provenance_tiers,
            "harmony_status": morph["harmony_status"],
            "cv_vc_pairs": morph["cv_vc_pairs"],
            "cv_vc_exact_matches": morph["cv_vc_exact_matches"],
            "cv_vc_harmony_matches": morph["cv_vc_harmony_matches"],
            "is_gap": is_gap,
            "has_unresolved": has_unresolved,
            "has_conflict": has_conflict,
            "competing_notes": competing_notes,
            "has_ligature": any(u.is_ligature for u in units),
            "phrase_match": None,
            "wsd": None,
            "units": [asdict(u) for u in units],
        }
        return blk_out

    # -----------------------------------------------------------------------
    # Gap-Aware Multi-Block Phrase, Calendar, Numeral & Title Recognition
    # -----------------------------------------------------------------------
    def _block_match_key(self, blk: dict[str, Any], use_stem: bool = True) -> str:
        """Canonical match token for multi-block phrase recognition."""
        s = blk["stem_kane"] if use_stem else blk["kane_reading"]
        # Strip '?' prefix on proposed signs while keeping ?(CODEPOINT) intact
        parts = []
        for p in s.split("."):
            if p.startswith("?") and not p.startswith("?("):
                p = p[1:]
            if p.endswith("!"):
                p = p[:-1]
            parts.append(p)
        joined = "".join(parts)
        return joined

    def _match_phrases_in_span(self, span_blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Run multi-block phrase recognition strictly within ONE gap-free span."""
        n = len(span_blocks)
        if n < 2:
            return []

        claimed = [False] * n
        matches: list[dict[str, Any]] = []

        tier_rank = {TIER_A: 4, TIER_B: 3, TIER_C: 2, TIER_D: 1}

        # Helper to record a non-overlapping span match
        def claim_span(start: int, end: int, info: dict[str, Any]) -> None:
            new_tier = info.get("tier", TIER_A)
            for k in range(start, end):
                claimed[k] = True
                span_blocks[k]["phrase_match"] = {
                    "span_start": start,
                    "span_end": end,
                    "position_in_phrase": k - start,
                    "phrase_len": end - start,
                    **info,
                }
                # Upgrade confidence & gloss cleanly (preserve suffix tags & never downgrade TIER_A!)
                if not span_blocks[k]["has_unresolved"] and not span_blocks[k]["is_gap"]:
                    cur_t = span_blocks[k]["confidence_tier"]
                    if tier_rank.get(new_tier, 0) >= tier_rank.get(cur_t, 0):
                        span_blocks[k]["confidence_tier"] = new_tier
                    if k == start:
                        span_blocks[k]["gloss_en"] = info["en"]
                        span_blocks[k]["gloss_pl"] = info["pl"]
                        span_blocks[k]["gloss_source"] = info["source"]
                    else:
                        span_blocks[k]["gloss_en"] = f"↳ ({info['en']})"
                        span_blocks[k]["gloss_pl"] = f"↳ ({info['pl']})"
                        span_blocks[k]["gloss_source"] = info["source"]
                    # Update concept tags on head block
                    if k == start:
                        for tg in info.get("tags", []):
                            if tg not in span_blocks[k]["concept_tags"]:
                                span_blocks[k]["concept_tags"].append(tg)
                    # Preserve suffix chain in morph_gloss of final block
                    if k == end - 1 and span_blocks[k]["morph_tags"]:
                        short_en = info["en"].split("(")[0].strip()
                        span_blocks[k]["morph_gloss"] = short_en + "-" + "-".join(span_blocks[k]["morph_tags"])
                    elif k == start:
                        span_blocks[k]["morph_gloss"] = info["en"]
            matches.append({"start": start, "end": end, **info})

        # Pass 1: Curated Liao/Jin historical phrases (exact canonical patterns FIRST, longest first)
        for p in self._phrase_entries:
            for pat in p["exact_patterns"]:
                plen = len(pat)
                if plen < 2 or plen > n:
                    continue
                for i in range(n - plen + 1):
                    if any(claimed[i : i + plen]):
                        continue
                    ok = True
                    for j in range(plen):
                        blk = span_blocks[i + j]
                        k_stem = self._block_match_key(blk, use_stem=True)
                        k_full = self._block_match_key(blk, use_stem=False)
                        if pat[j] != k_stem and pat[j] != k_full:
                            ok = False
                            break
                    if ok:
                        tier = TIER_B if p["category"] == "FORMULA" and "?" in "".join(pat) else TIER_A
                        claim_span(i, i + plen, {
                            "zh": p["zh"],
                            "pinyin": p["pinyin"],
                            "en": p["en"],
                            "pl": p["pl"],
                            "category": p["category"],
                            "tags": p["tags"],
                            "source": "LIAO_JIN_PHRASE_EXACT",
                            "match_score": 1.0,
                            "tier": tier,
                        })

        # Pass 2: Sexagenary Color + Zodiac Animal (+ optional 'ai' year)
        for i in range(n - 1):
            if claimed[i] or claimed[i + 1]:
                continue
            b0, b1 = span_blocks[i], span_blocks[i + 1]
            if b0["gloss_source"] == "CALENDAR_COLOR" and b1["gloss_source"] == "CALENDAR_ZODIAC":
                end = i + 2
                has_year = False
                if end < n and not claimed[end] and span_blocks[end]["stem_kane"] == "ai":
                    end += 1
                    has_year = True
                c_en = b0["gloss_en"].split("(")[0].strip()
                z_en = b1["gloss_en"].split("(")[0].strip()
                c_pl = b0["gloss_pl"].split("(")[0].strip()
                z_pl = b1["gloss_pl"].split("(")[0].strip()
                yr_en = " year" if has_year else ""
                yr_pl = " (rok)" if has_year else ""
                claim_span(i, end, {
                    "zh": "干支",
                    "pinyin": "Sexagenary",
                    "en": f"{c_en} {z_en}{yr_en} [sexagenary]",
                    "pl": f"{c_pl} {z_pl}{yr_pl} [cykl 60-letni]",
                    "category": "CALENDAR",
                    "tags": ["calendar", "sexagenary", "year", c_en.split("/")[0], z_en.split("/")[0]],
                    "source": "SEXAGENARY_CALENDAR",
                    "match_score": 1.0,
                    "tier": TIER_A,
                })

        # Pass 3: Compound Numerals + Calendar Units ([TEN][TWO] -> 12, [TEN][FOUR][DAY] -> day 14, etc.)
        i = 0
        while i < n:
            if claimed[i]:
                i += 1
                continue
            # Check if span_blocks[i] is a numeral logogram
            def _num_val(b: dict[str, Any]) -> int | None:
                if b["has_unresolved"] or b["is_gap"]:
                    return None
                u = b["units"]
                if len(u) == 1 and u[0].get("gloss") in NUMERAL_VALUES:
                    return NUMERAL_VALUES[u[0]["gloss"]]
                return None

            v0 = _num_val(span_blocks[i])
            if v0 is not None:
                j = i + 1
                total = v0
                # Combine TEN/TWENTY/THIRTY.. + 1..9 (e.g. TEN TWO = 12, TWENTY THREE = 23)
                if j < n and not claimed[j]:
                    v1 = _num_val(span_blocks[j])
                    if v1 is not None and v0 in (10, 20, 30, 40, 50, 60, 80) and 1 <= v1 <= 9:
                        total = v0 + v1
                        j += 1
                    elif v1 is not None and 2 <= v0 <= 9 and v1 in (10, 100, 1000, 10000):
                        total = v0 * v1
                        j += 1
                # Attach following calendar unit: ai (year), [MONTH], [DAY]
                unit_en, unit_pl, unit_tag = None, None, None
                if j < n and not claimed[j]:
                    nb = span_blocks[j]
                    sk = nb["stem_kane"]
                    if sk == "ai":
                        unit_en, unit_pl, unit_tag = f"year {total}", f"rok {total}", "year"
                        j += 1
                    elif sk == "[MONTH]":
                        unit_en, unit_pl, unit_tag = f"month {total}", f"miesiąc {total}", "month"
                        j += 1
                    elif sk == "[DAY]":
                        unit_en, unit_pl, unit_tag = f"day {total}", f"dzień {total}", "day"
                        j += 1
                if j - i >= 2:
                    en_txt = unit_en if unit_en else f"numeral {total}"
                    pl_txt = unit_pl if unit_pl else f"liczebnik {total}"
                    tags = ["numeral", "calendar", str(total)] + ([unit_tag] if unit_tag else [])
                    claim_span(i, j, {
                        "zh": str(total),
                        "pinyin": str(total),
                        "en": en_txt,
                        "pl": pl_txt,
                        "category": "CALENDAR",
                        "tags": tags,
                        "source": "CALENDAR_NUMERAL_PHRASE",
                        "match_score": 1.0,
                        "tier": TIER_A,
                    })
                    i = j
                    continue
            i += 1

        # Pass 3b (v2): Multi-Block Scholarly Phrases from EXP18 (strictly gap-aware & blind-filtered!)
        if self._scholarly_phrases_by_len:
            span_stems = [self._clean_seq_key(b["stem_kane"]) for b in span_blocks]
            span_kanes = [self._clean_seq_key(b["kane_reading"]) for b in span_blocks]
            for plen in sorted(self._scholarly_phrases_by_len.keys(), reverse=True):
                if plen > n:
                    continue
                plist = self._scholarly_phrases_by_len[plen]
                for i in range(n - plen + 1):
                    if any(claimed[i : i + plen]):
                        continue
                    win = span_blocks[i : i + plen]
                    if any(b["is_gap"] or b["has_unresolved"] for b in win):
                        continue
                    st_slice = tuple(span_stems[i : i + plen])
                    kn_slice = tuple(span_kanes[i : i + plen])
                    for ph in plist:
                        if st_slice == ph["_stem_tuple"] or kn_slice == ph["_kane_tuple"]:
                            c_tier = ph.get("consensus_tier", "SINGLE_AUTHOR_PROPOSAL")
                            zh_val = (ph.get("gloss_zh") or "").strip()
                            # Skip single-author native phrase without Chinese gloss if all blocks are already TIER_A
                            if c_tier == "SINGLE_AUTHOR_PROPOSAL" and not zh_val and all(b["confidence_tier"] == TIER_A for b in win):
                                continue
                            en_p = _clean_scholarly_gloss_en(ph.get("gloss_en", ""), wsd_clean=self.enable_wsd)
                            if not en_p:
                                continue
                            pl_p = _select_scholarly_gloss_pl(
                                en_p, ph.get("gloss_pl", ""), strict_parity=self.enable_wsd
                            )
                            all_conf = all(
                                set(b["provenance_tiers"]) <= {PROV_KANE, PROV_CALENDAR, PROV_LIGATURE}
                                for b in win
                            )
                            p_tier = TIER_A if (c_tier == "CONFIRMED_BILINGUAL" and all_conf) else TIER_B
                            p_src = (
                                "SCHOLARLY_PHRASE_CONFIRMED"
                                if c_tier == "CONFIRMED_BILINGUAL"
                                else ("SCHOLARLY_PHRASE_CROSS_AUTHOR" if c_tier == "CROSS_AUTHOR_CONSENSUS" else "SCHOLARLY_PHRASE_SINGLE_AUTHOR")
                            )
                            pos_s = ph.get("pos_scholarly", "NOUN_COMMON")
                            cat_s = "TITLE" if pos_s == "TITLE_PROPER" else "SCHOLARLY_PHRASE"
                            p_tags = [
                                w.lower() for w in re.findall(r"[A-Za-z]{2,}", en_p)
                                if w.lower() not in {"to", "the", "of", "in", "an", "or", "by", "on", "at", "be"}
                            ]
                            if self.enable_wsd and zh_val in ("壽昌", "寿昌"):
                                en_p = "Shouchang reign era (longevity and prosperity)"
                                pl_p = "era Shouchang (długowieczność i pomyślność)"
                                cat_s = "ERA"
                                if "shouchang" not in p_tags:
                                    p_tags.extend(["shouchang", "era"])
                            elif self.enable_wsd and zh_val in ("天慶", "天庆"):
                                en_p = "Tianqing reign era (1111–1120)"
                                pl_p = "era Tianqing (1111–1120)"
                                cat_s = "ERA"
                                if "tianqing" not in p_tags:
                                    p_tags.extend(["tianqing", "era"])
                            claim_span(i, i + plen, {
                                "zh": zh_val or ph.get("rt_headword", ""),
                                "pinyin": ph.get("rt_headword", ""),
                                "en": en_p,
                                "pl": pl_p,
                                "category": cat_s,
                                "tags": p_tags,
                                "source": p_src,
                                "consensus_tier": c_tier,
                                "match_score": 1.0,
                                "tier": p_tier,
                            })
                            break

        # Pass 4a (v2): High-Precision 3-4 Block Liao/Jin Historical Onomasticon (EXP17 Liao LMC!)
        if self._onomasticon_34_by_len_onset:
            core_title_tags = {
                "title", "capital", "prefecture", "military", "prince", "duke",
                "minister", "general", "chief", "great", "junior", "palace",
                "hall", "mountain", "east", "south", "west", "north", "wang",
            }
            for plen in (4, 3):
                if plen > n:
                    continue
                min_mean = 0.84 if plen == 4 else 0.88
                min_syl = 0.80
                for i in range(n - plen + 1):
                    if any(claimed[i : i + plen]):
                        continue
                    window = span_blocks[i : i + plen]
                    if any(b["is_gap"] or b["has_unresolved"] for b in window):
                        continue
                    # Do not overwrite established native non-title core Khitan words
                    if any(
                        b["gloss_source"] == "CORE_KHITAN_LEXICON"
                        and not (core_title_tags & set(b["concept_tags"]))
                        for b in window
                    ):
                        continue
                    ksyls: list[str] = []
                    ok_mono = True
                    for b in window:
                        n_stem = max(1, len(b["units"]) - len(b["suffix_chain"]))
                        parts = [u["refined_display"] for u in b["units"][:n_stem]]
                        if any("[" in p or "?" in p for p in parts):
                            ok_mono = False
                            break
                        col = _collapse_kss_phonetics(parts)
                        if not _is_plausible_cn_syllable_block(col, n_stem):
                            ok_mono = False
                            break
                        ksyls.append(col)
                    if not ok_mono:
                        continue
                    first_oc = _liao_syl_feat(ksyls[0])[0]
                    cands = self._onomasticon_34_by_len_onset.get((plen, first_oc))
                    if not cands:
                        continue
                    best_e: dict[str, Any] | None = None
                    best_sc = 0.0
                    for e in cands:
                        vars_list = e["liao_variants"]
                        scs = []
                        ok = True
                        for j in range(plen):
                            s = max(_liao_syllable_similarity(ksyls[j], v) for v in vars_list[j])
                            if s < min_syl:
                                ok = False
                                break
                            scs.append(s)
                        if ok:
                            m = sum(scs) / plen
                            if m >= min_mean and (m > best_sc or (m == best_sc and best_e and e.get("chronicle_freq", 0) > best_e.get("chronicle_freq", 0))):
                                best_sc = m
                                best_e = e
                    if best_e is not None:
                        en_o, pl_o = _format_onomasticon_gloss(best_e)
                        cat_map = {
                            "OFFICIAL_TITLE": "TITLE",
                            "PREFECTURE_TOPONYM": "PLACE",
                            "REIGN_ERA_DYNASTY": "ERA",
                        }
                        tags_o = [
                            w.lower() for w in re.findall(r"[A-Za-z]{2,}", en_o)
                            if w.lower() not in {"liao", "jin", "official"}
                        ]
                        if best_e["category"] == "OFFICIAL_TITLE":
                            tags_o.append("title")
                        elif best_e["category"] == "PREFECTURE_TOPONYM":
                            tags_o.extend(["prefecture", "place"])
                        elif best_e["category"] == "REIGN_ERA_DYNASTY":
                            tags_o.extend(["era", "imperial"])
                        claim_span(i, i + plen, {
                            "zh": best_e["zh"],
                            "pinyin": best_e["zh"],
                            "en": f"{en_o} [Liao-LMC~{best_sc:.2f}]",
                            "pl": f"{pl_o} [Liao-LMC~{best_sc:.2f}]",
                            "category": cat_map.get(best_e["category"], "TITLE"),
                            "tags": sorted(set(tags_o)),
                            "source": "LIAO_JIN_ONOMASTICON_3_4",
                            "match_score": round(best_sc, 4),
                            "tier": TIER_B,
                        })

        # Pass 4b: Algorithmic Baxter-Sagart Liao Early Mandarin Phonological Matcher (2..4 blocks)
        # Strictly requires monosyllabic Khitan blocks (<=3 glyphs, 1 vowel cluster) and tight
        # onset/edit similarity so native polysyllabic Khitan words are never falsely matched.
        if self.enable_baxter_sagart:
            for p in self._phrase_entries:
                em_opts = p.get("em_options")
                if not em_opts:
                    continue
                plen = len(em_opts)
                if plen < 2 or plen > n:
                    continue
                for i in range(n - plen + 1):
                    if any(claimed[i : i + plen]):
                        continue
                    window = span_blocks[i : i + plen]
                    if any(
                        b["has_unresolved"]
                        or b["is_gap"]
                        or not _is_monosyllabic_stem(b["stem_kane"], len(b["units"]) - len(b["suffix_chain"]))
                        for b in window
                    ):
                        continue
                    # Do not overwrite established native non-title Khitan words
                    if any(
                        b["gloss_source"] == "CORE_KHITAN_LEXICON"
                        and not ({"title", "capital", "prefecture", "military", "prince", "duke", "minister", "general"} & set(b["concept_tags"]))
                        for b in window
                    ):
                        continue
                    syl_scores = []
                    ok = True
                    min_syl_thresh = 0.80 if plen == 2 else 0.74
                    for j in range(plen):
                        kss_syl = _strip_dots(window[j]["stem_kane"])
                        best_s = max(_syllable_similarity(kss_syl, em) for em in em_opts[j])
                        if best_s < min_syl_thresh:
                            ok = False
                            break
                        syl_scores.append(best_s)
                    mean_s = sum(syl_scores) / plen if syl_scores else 0.0
                    min_mean = 0.86 if plen == 2 else 0.82
                    if ok and mean_s >= min_mean:
                        claim_span(i, i + plen, {
                            "zh": p["zh"],
                            "pinyin": p["pinyin"],
                            "en": f"{p['en']} [Liao-EM~{mean_s:.2f}]",
                            "pl": f"{p['pl']} [Liao-EM~{mean_s:.2f}]",
                            "category": p["category"],
                            "tags": p["tags"],
                            "source": "BAXTER_SAGART_LIAO_EM",
                            "match_score": round(mean_s, 4),
                            "tier": TIER_A if mean_s >= 0.90 else TIER_B,
                        })

        return matches

    # -----------------------------------------------------------------------
    # Reader v3 Deterministic 4-Signal Contextual WSD (EXP24)
    # -----------------------------------------------------------------------
    def _detect_context_domains(
        self, blocks: list[dict[str, Any]], idx: int, window: int = 2
    ) -> tuple[dict[str, float], set[str]]:
        """Detect local epitaph domains & neighbor concept tags in a ±window of clean non-gap blocks.

        Strictly stops at □ gap barriers so context never bleeds across lacunae.
        """
        domain_scores: dict[str, float] = defaultdict(float)
        neighbor_tags: set[str] = set()
        n = len(blocks)

        for direction in (-1, 1):
            collected = 0
            pos = idx + direction
            while 0 <= pos < n and collected < window:
                nb = blocks[pos]
                if nb.get("is_gap"):
                    break
                collected += 1
                weight = 1.0 if collected == 1 else 0.65
                tok_bag: set[str] = set()
                for tg in nb.get("concept_tags") or []:
                    t_low = str(tg).lower()
                    tok_bag.add(t_low)
                    neighbor_tags.add(t_low)
                pm = nb.get("phrase_match")
                if pm:
                    cat = (pm.get("category") or "").upper()
                    if cat in ("TITLE", "DYNASTY", "CLAN"):
                        domain_scores["COURT_TITLE"] += 1.4 * weight
                    elif cat in ("ERA", "CALENDAR"):
                        domain_scores["CALENDAR_DATE"] += 1.5 * weight
                    elif cat in ("CAPITAL", "PLACE"):
                        domain_scores["GEOGRAPHY_TRAVEL"] += 1.3 * weight
                    for tg in pm.get("tags") or []:
                        t_low = str(tg).lower()
                        tok_bag.add(t_low)
                        neighbor_tags.add(t_low)
                if nb.get("confidence_tier") in (TIER_A, TIER_B) and nb.get("gloss_en"):
                    for w in re.findall(r"[a-z]{3,}", nb["gloss_en"].lower()):
                        tok_bag.add(w)
                for dom, kw_set in WSD_DOMAIN_KEYWORDS.items():
                    overlap = len(tok_bag & kw_set)
                    if overlap:
                        domain_scores[dom] += min(2.0, 0.7 * overlap) * weight
                pos += direction

        return dict(domain_scores), neighbor_tags

    @staticmethod
    def _infer_morph_pos_profile(blk: dict[str, Any]) -> dict[str, bool]:
        mtags = set(blk.get("morph_tags") or [])
        return {
            "has_strong_verbal": bool(mtags & WSD_STRONG_VERBAL_TAGS),
            "has_verbal": bool(mtags & WSD_VERBAL_MORPH_TAGS),
            "has_nominal": bool(mtags & WSD_NOMINAL_MORPH_TAGS),
            "has_agt_attr": "AGT/ATTR" in mtags,
            "has_ins": "INS" in mtags,
            "has_gen": "GEN" in mtags,
            "is_bare": len(mtags) == 0,
        }

    def disambiguate_sense(self, blocks: list[dict[str, Any]], idx: int) -> dict[str, Any]:
        """Deterministic 4-signal contextual Word-Sense Disambiguation for blocks[idx].

        Signals:
          1. Morphological POS compatibility (verbal suffixes vs nominal case/plural vs bare).
          2. Local ±2 clean non-gap block epitaph domain & collocational context window.
          3. Consensus-tier & bilingual priority + exotic/botanical penalty + guaranteed EN-PL parity.
          4. Honest fallback ``[ambiguous: ...]`` for short high-homophony stems lacking support.

        Guarantees zero data leakage: never upgrades quarantined Tier C/D blocks and never
        inflates SINGLE_AUTHOR_PROPOSAL blocks into TIER_A.
        """
        blk = blocks[idx]
        if (
            blk.get("is_gap")
            or blk.get("has_unresolved")
            or blk.get("phrase_match") is not None
            or blk.get("confidence_tier") not in (TIER_A, TIER_B)
        ):
            return blk

        clean_stem = ".".join(
            (p[1:] if p.startswith("?") and not p.startswith("?(") else p).rstrip("!")
            for p in (blk.get("stem_kane") or "").split(".")
        )
        mtags = set(blk.get("morph_tags") or [])
        mprof = self._infer_morph_pos_profile(blk)
        domain_scores, neighbor_tags = self._detect_context_domains(blocks, idx, window=2)
        top_domain = max(domain_scores, key=domain_scores.get) if domain_scores else "GENERAL"

        orig_en = blk.get("gloss_en") or ""
        orig_pl = blk.get("gloss_pl") or ""
        orig_pos = blk.get("pos") or ""
        signals_fired: list[str] = []

        # --- Branch A: Stem is in curated POLYSEMOUS_SENSE_INVENTORY ---
        inv = POLYSEMOUS_SENSE_INVENTORY.get(clean_stem)
        if inv is not None:
            tier_prior = {
                "CONFIRMED_BILINGUAL": 0.50,
                "CROSS_AUTHOR_CONSENSUS": 0.25,
                "SINGLE_AUTHOR_PROPOSAL": 0.0,
            }
            best_sense: dict[str, Any] | None = None
            best_score = -1e9
            best_dom_ev = 0.0
            best_pos_ev = 0.0

            for s in inv["senses"]:
                forbid_m = s.get("forbid_morph") or set()
                if forbid_m and (mtags & forbid_m):
                    continue
                score = float(s.get("priority", 0.0)) + tier_prior.get(s.get("consensus_tier", ""), 0.0)
                pos_ev = 0.0
                dom_ev = 0.0

                # Signal 1: Morphological POS compatibility
                s_pos = s["pos"]
                if s_pos == "VERB":
                    if mprof["has_strong_verbal"]:
                        pos_ev += 2.6
                    elif mprof["has_verbal"]:
                        pos_ev += 2.0
                    elif mprof["has_nominal"] and not mprof["has_verbal"]:
                        pos_ev -= 0.7
                elif s_pos in ("NOUN", "TITLE", "ADJ"):
                    if mprof["has_strong_verbal"]:
                        pos_ev -= 3.0
                    elif mprof["has_verbal"]:
                        pos_ev -= 2.2
                    elif mprof["has_nominal"] or mprof["is_bare"]:
                        pos_ev += 0.8
                elif s_pos == "NOUN_OR_VERB":
                    if mprof["has_verbal"] or mprof["has_nominal"] or mprof["is_bare"]:
                        pos_ev += 1.0
                elif s_pos in ("PARTICLE", "ADV"):
                    if mprof["has_strong_verbal"]:
                        pos_ev -= 2.5
                    elif mprof["is_bare"] or mprof["has_gen"]:
                        pos_ev += 0.9

                for m_k, boost in (s.get("morph_boost") or {}).items():
                    if m_k in mtags:
                        pos_ev += boost

                # Signal 2: Context window domain & neighbor collocation boost
                for dom in s.get("domains") or ():
                    if dom in domain_scores:
                        dom_ev += min(2.4, domain_scores[dom] * 0.9)
                nb_boost_tags = s.get("neighbor_boost_tags") or set()
                if nb_boost_tags and (neighbor_tags & nb_boost_tags):
                    dom_ev += 2.2

                # Exotic / botanical / single-epitaph penalty
                if s.get("is_exotic"):
                    score -= 3.5

                total_score = score + pos_ev + dom_ev
                if s.get("require_domain") and dom_ev <= 0.0 and not (s.get("morph_boost") and pos_ev >= 1.5):
                    # Signal 4 guard: do not commit to a domain-gated short stem without evidence
                    continue
                if total_score > best_score:
                    best_score = total_score
                    best_sense = s
                    best_dom_ev = dom_ev
                    best_pos_ev = pos_ev

            # Signal 1 guard on inventory: never assign a strictly nominal/title/adj sense to strong finite verbal morphology!
            if best_sense is not None and mprof["has_strong_verbal"] and best_sense["pos"] in ("NOUN", "TITLE", "ADJ"):
                amb_en = f"[ambiguous-verb: {clean_stem} (nominal: {best_sense['en'].split('/')[0].strip()})]"
                amb_pl = f"[niejednoznaczne-czas.: {clean_stem} (rzecz.: {best_sense['pl'].split('/')[0].strip()})]"
                signals_fired.extend(["S1_POS_CONFLICT_BLOCKED", "S4_AMBIGUOUS_FALLBACK"])
                blk["gloss_en"] = amb_en
                blk["gloss_pl"] = amb_pl
                blk["pos"] = "VERB_INFERRED"
                blk["concept_tags"] = []
                blk["confidence_tier"] = TIER_B
                blk["morph_gloss"] = amb_en + ("-" + "-".join(blk["morph_tags"]) if blk["morph_tags"] else "")
                blk["wsd"] = {
                    "applied": True,
                    "stem": clean_stem,
                    "selected_sense_id": "pos_conflict_ambiguous_fallback",
                    "context_domain": top_domain,
                    "signals": signals_fired,
                    "is_ambiguous_fallback": True,
                    "original_gloss_en": orig_en,
                    "original_gloss_pl": orig_pl,
                    "changed": True,
                }
                return blk

            # Signal 4: Honest fallback when a high-homophony stem has no supported sense
            if best_sense is None and inv.get("high_homophony"):
                amb_en = inv.get("ambig_en") or f"[ambiguous: {clean_stem}]"
                amb_pl = inv.get("ambig_pl") or f"[niejednoznaczne: {clean_stem}]"
                signals_fired.append("S4_AMBIGUOUS_FALLBACK")
                if mprof["has_verbal"]:
                    signals_fired.append("S1_POS_CONFLICT_BLOCKED")
                blk["gloss_en"] = amb_en
                blk["gloss_pl"] = amb_pl
                blk["pos"] = "VERB_INFERRED" if mprof["has_verbal"] else "AMBIGUOUS"
                blk["concept_tags"] = []
                blk["confidence_tier"] = TIER_B
                blk["morph_gloss"] = amb_en + ("-" + "-".join(blk["morph_tags"]) if blk["morph_tags"] else "")
                blk["wsd"] = {
                    "applied": True,
                    "stem": clean_stem,
                    "selected_sense_id": "ambiguous_fallback",
                    "context_domain": top_domain,
                    "signals": signals_fired,
                    "is_ambiguous_fallback": True,
                    "original_gloss_en": orig_en,
                    "original_gloss_pl": orig_pl,
                    "changed": (amb_en != orig_en or amb_pl != orig_pl),
                }
                return blk

            if best_sense is not None:
                if best_pos_ev > 0.5:
                    signals_fired.append("S1_MORPH_POS_MATCH")
                if best_dom_ev > 0.0:
                    signals_fired.append(f"S2_DOMAIN_{top_domain}")
                signals_fired.append(f"S3_CONSENSUS_{best_sense.get('consensus_tier', 'STANDARD')}")

                new_en = best_sense["en"]
                new_pl = best_sense["pl"]
                s_pos = best_sense["pos"]
                if s_pos == "NOUN_OR_VERB":
                    new_pos = "VERB" if mprof["has_verbal"] else "NOUN_COMMON"
                elif s_pos == "VERB":
                    new_pos = "V"
                elif s_pos == "NOUN":
                    new_pos = "N"
                elif s_pos == "TITLE":
                    new_pos = "TITLE_PROPER"
                else:
                    new_pos = s_pos

                changed = (new_en != orig_en) or (new_pl != orig_pl) or (new_pos != orig_pos)
                blk["gloss_en"] = new_en
                blk["gloss_pl"] = new_pl
                blk["pos"] = new_pos
                blk["concept_tags"] = list(best_sense.get("tags") or [])
                if blk["morph_tags"]:
                    short_root = new_en.split("/")[0].split("(")[0].strip()
                    blk["morph_gloss"] = short_root + "-" + "-".join(blk["morph_tags"])
                else:
                    blk["morph_gloss"] = new_en
                blk["wsd"] = {
                    "applied": True,
                    "stem": clean_stem,
                    "selected_sense_id": best_sense["id"],
                    "context_domain": top_domain,
                    "signals": signals_fired,
                    "is_ambiguous_fallback": False,
                    "original_gloss_en": orig_en,
                    "original_gloss_pl": orig_pl,
                    "changed": changed,
                }
                return blk

        # --- Branch B: General Tier A/B Block Hygiene (POS-Conflict Guard + Exotic/EN-PL Guard) ---
        new_en = orig_en
        new_pl = orig_pl
        new_pos = orig_pos
        is_ambig = False

        # B1. Catch general exotic / boilerplate leaks not in inventory
        if _WSD_EXOTIC_REGEX.search(new_en):
            cleaned = _clean_scholarly_gloss_en(new_en, wsd_clean=True)
            if cleaned and not _WSD_EXOTIC_REGEX.search(cleaned):
                new_en = cleaned
                new_pl = _select_scholarly_gloss_pl(new_en, orig_pl, strict_parity=True)
                signals_fired.append("S3_BOILERPLATE_CLEANED")

        # B2. General Signal 1 POS-compatibility guard for non-verb scholarly nouns carrying strong finite verbal morphology
        src = blk.get("gloss_source") or ""
        if (
            src.startswith("SCHOLARLY_ROOT")
            and mprof["has_strong_verbal"]
            and orig_pos in ("NOUN_COMMON", "TITLE_PROPER", "MODIFIER_PARTICLE")
            and not re.match(r"^(?:to\s+|was\s+|were\s+|had\s+|be\s+|being\s+|live\b|travel\b|mourn\b|call\b)", new_en.lower())
        ):
            # A nominal/title dictionary gloss collided with unmistakable verbal inflection (e.g. PST/CVB, CAUS-PST, PASS)
            new_en = f"[ambiguous-verb: {clean_stem} (nominal gloss: {new_en.split(';')[0][:24]})]"
            new_pl = f"[niejednoznaczne-czas.: {clean_stem} (glosa rzecz.: {orig_pl.split(';')[0][:24]})]"
            new_pos = "VERB_INFERRED"
            is_ambig = True
            signals_fired.extend(["S1_POS_CONFLICT_GUARD", "S4_AMBIGUOUS_FALLBACK"])

        # B3. Guaranteed EN-PL semantic parity check on every remaining block
        if not is_ambig and new_pl and "[EN]" not in new_pl and new_en != new_pl:
            if not _pl_matches_en_semantic_guard(new_en.lower(), new_pl.lower()):
                new_pl = _select_scholarly_gloss_pl(new_en, "", strict_parity=True)
                signals_fired.append("S3_EN_PL_PARITY_REPAIRED")

        if signals_fired:
            blk["gloss_en"] = new_en
            blk["gloss_pl"] = new_pl
            blk["pos"] = new_pos
            if is_ambig:
                blk["concept_tags"] = []
                blk["confidence_tier"] = TIER_B
            if blk["morph_tags"]:
                short_root = new_en.split("/")[0].split("(")[0].strip()
                blk["morph_gloss"] = short_root + "-" + "-".join(blk["morph_tags"])
            else:
                blk["morph_gloss"] = new_en
            blk["wsd"] = {
                "applied": True,
                "stem": clean_stem,
                "selected_sense_id": "general_hygiene_guard",
                "context_domain": top_domain,
                "signals": signals_fired,
                "is_ambiguous_fallback": is_ambig,
                "original_gloss_en": orig_en,
                "original_gloss_pl": orig_pl,
                "changed": (new_en != orig_en or new_pl != orig_pl or new_pos != orig_pos),
            }
        return blk

    def disambiguate_line_senses(self, blocks: list[dict[str, Any]]) -> int:
        """Apply contextual 4-signal WSD across all eligible blocks in an analyzed line."""
        n_changed = 0
        for idx in range(len(blocks)):
            self.disambiguate_sense(blocks, idx)
            w = blocks[idx].get("wsd")
            if w and w.get("changed"):
                n_changed += 1
        return n_changed

    # -----------------------------------------------------------------------
    # Line, Document, and Raw Text Analysis APIs
    # -----------------------------------------------------------------------
    def analyze_line(
        self,
        tokens_with_gaps: list[str],
        line_no: int = 1,
        parallel_text: str | None = None,
    ) -> dict[str, Any]:
        """Analyze one line (preserving gap barriers so multi-block phrases NEVER cross □)."""
        blocks = [self.analyze_block(tok) for tok in tokens_with_gaps]

        # Split into contiguous gap-free spans (a pure gap OR partial-gap block breaks the span!)
        line_phrases: list[dict[str, Any]] = []
        span_start = 0
        while span_start < len(blocks):
            if blocks[span_start]["is_gap"]:
                span_start += 1
                continue
            span_end = span_start
            while span_end < len(blocks) and not blocks[span_end]["is_gap"]:
                span_end += 1
            sub = blocks[span_start:span_end]
            sub_matches = self._match_phrases_in_span(sub)
            for m in sub_matches:
                line_phrases.append({
                    **m,
                    "line_start": span_start + m["start"],
                    "line_end": span_start + m["end"],
                })
            span_start = span_end

        # Reader v3 Contextual Word-Sense Disambiguation (strictly after multi-block phrases, gap-aware!)
        n_wsd_adjusted = 0
        if self.enable_wsd:
            n_wsd_adjusted = self.disambiguate_line_senses(blocks)

        # Compute line-level tier counts (legible blocks vs total slots)
        tier_counts = Counter(b["confidence_tier"] for b in blocks if not b["is_gap"])
        n_gap_slots = sum(1 for b in blocks if b["is_gap"])
        n_legible = len(blocks) - n_gap_slots

        # Collect line-level semantic concepts (for alignment & retrieval benchmarks)
        concepts: set[str] = set()
        for b in blocks:
            if not b["is_gap"] and b["confidence_tier"] in (TIER_A, TIER_B):
                concepts.update(b["concept_tags"])

        return {
            "line_no": line_no,
            "n_slots": len(blocks),
            "n_legible_blocks": n_legible,
            "n_gap_slots": n_gap_slots,
            "blocks": blocks,
            "phrases": line_phrases,
            "tier_counts": dict(tier_counts),
            "concepts": sorted(concepts),
            "n_wsd_adjusted": n_wsd_adjusted,
            "parallel_text": parallel_text,
        }

    def analyze_text(self, text: str) -> dict[str, Any]:
        """Analyze raw Unicode Khitan Small Script text (lines separated by newlines,
        blocks separated by whitespace; □ / ■ preserved as gap barriers)."""
        raw_lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
        analyzed_lines = []
        for idx, ln in enumerate(raw_lines, start=1):
            # Split on whitespace / ideographic space
            toks = [t for t in re.split(r"[\s\u3000]+", ln) if t]
            analyzed_lines.append(self.analyze_line(toks, line_no=idx))
        return self._summarize_document(doc_id="custom_text", title="Custom KSS Input", lines=analyzed_lines)

    def analyze_document(self, doc: dict[str, Any]) -> dict[str, Any]:
        """Analyze a document dictionary from corpus_v3_expanded.json."""
        analyzed_lines = []
        for ln in doc.get("lines", []):
            if "tokens_with_gaps" in ln:
                toks = ln["tokens_with_gaps"]
            else:
                toks = ["".join(b) for b in ln.get("blocks", [])]
            res = self.analyze_line(toks, line_no=ln.get("line_no", len(analyzed_lines) + 1))
            if ln.get("duplicate_line_candidate"):
                res["duplicate_line_candidate"] = True
            analyzed_lines.append(res)
        return self._summarize_document(
            doc_id=doc.get("doc_id", "unknown"),
            title=doc.get("ws_title", doc.get("doc_id", "unknown")),
            lines=analyzed_lines,
            meta={
                "short_id": doc.get("short_id"),
                "date_ce": doc.get("date_ce"),
                "dynasty": doc.get("dynasty"),
                "genre": doc.get("genre"),
                "fidelity_tier": doc.get("fidelity_tier"),
                "chinese_parallel": doc.get("chinese_parallel"),
            },
        )

    def _summarize_document(
        self,
        doc_id: str,
        title: str,
        lines: list[dict[str, Any]],
        meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        block_tiers: Counter = Counter()
        token_prov: Counter = Counter()
        suffix_tags: Counter = Counter()
        harmony_counts: Counter = Counter()
        n_legible_blocks = 0
        n_gap_slots = 0
        n_legible_tokens = 0
        n_readable_tokens = 0
        n_conflicts = 0
        n_ligatures = 0
        n_phrases = 0
        n_wsd_adjusted = 0
        n_wsd_ambiguous = 0
        cv_vc_pairs = 0
        cv_vc_exact = 0
        cv_vc_harm = 0

        for ln in lines:
            n_phrases += len(ln["phrases"])
            for b in ln["blocks"]:
                if b["is_gap"]:
                    n_gap_slots += 1
                    continue
                n_legible_blocks += 1
                block_tiers[b["confidence_tier"]] += 1
                if b["has_conflict"]:
                    n_conflicts += 1
                if b["has_ligature"]:
                    n_ligatures += 1
                w = b.get("wsd")
                if w and w.get("changed"):
                    n_wsd_adjusted += 1
                if w and w.get("is_ambiguous_fallback"):
                    n_wsd_ambiguous += 1
                harmony_counts[b["harmony_status"]] += 1
                cv_vc_pairs += b["cv_vc_pairs"]
                cv_vc_exact += b["cv_vc_exact_matches"]
                cv_vc_harm += b["cv_vc_harmony_matches"]
                for st in b["morph_tags"]:
                    suffix_tags[st] += 1
                for u in b["units"]:
                    n_cp = max(1, len(u["codepoints"]))
                    if u["is_gap"]:
                        continue
                    n_legible_tokens += n_cp
                    token_prov[u["provenance_tier"]] += n_cp
                    if not u["is_unresolved"]:
                        n_readable_tokens += n_cp

        def _pct(num: int, den: int) -> float:
            return round(100.0 * num / den, 2) if den else 0.0

        return {
            "doc_id": doc_id,
            "title": title,
            "meta": meta or {},
            "summary": {
                "n_lines": len(lines),
                "n_legible_blocks": n_legible_blocks,
                "n_gap_slots": n_gap_slots,
                "n_legible_tokens": n_legible_tokens,
                "n_readable_tokens": n_readable_tokens,
                "token_readability_pct": _pct(n_readable_tokens, n_legible_tokens),
                "block_tier_counts": dict(block_tiers),
                "block_tier_pcts": {
                    t: _pct(block_tiers.get(t, 0), n_legible_blocks)
                    for t in (TIER_A, TIER_B, TIER_C, TIER_D)
                },
                "semantic_coverage_ab_pct": _pct(
                    block_tiers.get(TIER_A, 0) + block_tiers.get(TIER_B, 0), n_legible_blocks
                ),
                "phonetic_coverage_abc_pct": _pct(
                    block_tiers.get(TIER_A, 0) + block_tiers.get(TIER_B, 0) + block_tiers.get(TIER_C, 0),
                    n_legible_blocks,
                ),
                "token_provenance_counts": dict(token_prov),
                "n_phrases_detected": n_phrases,
                "n_ligatures_qudug": n_ligatures,
                "n_blocks_with_exp12_conflict": n_conflicts,
                "wsd_enabled": self.enable_wsd,
                "n_blocks_wsd_adjusted": n_wsd_adjusted,
                "n_blocks_wsd_ambiguous_fallback": n_wsd_ambiguous,
                "suffix_tag_counts": dict(suffix_tags),
                "harmony_counts": dict(harmony_counts),
                "cv_vc_pairs": cv_vc_pairs,
                "cv_vc_exact_match_rate": round(cv_vc_exact / cv_vc_pairs, 4) if cv_vc_pairs else None,
                "cv_vc_harmony_match_rate": round(cv_vc_harm / cv_vc_pairs, 4) if cv_vc_pairs else None,
            },
            "lines": lines,
        }

    # -----------------------------------------------------------------------
    # Para-Mongolic SOV Clause Chunker & Honest EN+PL Sentence Translator
    # -----------------------------------------------------------------------
    _FINITE_VERBAL_TAGS = {"PST/CVB", "CAUS-PST", "PROG-CAUS-PST", "CAUS.FUT", "PASS"}
    _ALL_VERBAL_TAGS = {
        "PST/CVB", "CAUS-PST", "PROG-CAUS-PST", "CAUS.FUT", "PASS",
        "CVB", "PTCP", "CAUS", "CAUS/PTCP", "CAUS-PTCP", "CAUS-PTCP-GEN", "CAUS-PTCP.GEN",
    }

    @staticmethod
    def _short_gloss(raw: str | None, fallback_stem: str) -> str:
        if not raw:
            return f"[{fallback_stem}?]"
        s = raw.strip()
        if s.startswith("[") and s.endswith("]") and not s.startswith(("[sentence-final", "[ambiguous", "[niejednoznaczne")):
            return f"[{fallback_stem}?]"
        if s.startswith(("[ambiguous", "[niejednoznaczne")):
            return s
        # Trim parenthetical disambiguators for fluent clause text, keeping concise core meaning
        s = re.sub(r"\s*\[Liao-(?:EM|LMC)~[\d.]+\]", "", s)
        s = re.sub(r"\s*\[EN\]$", "", s)
        if " / " in s and len(s) > 26:
            s = s.split(" / ")[0].strip()
        if ";" in s and len(s) > 30:
            s = s.split(";")[0].strip()
        return s.strip()

    @classmethod
    def _classify_chunk_slot(cls, chunk: dict[str, Any]) -> str:
        """Assign functional SOV slot: [DATE/ERA], [TITLE/CLAN], [VERB], [PARTICLE], or [NOUN/OBJ]."""
        if chunk.get("is_gap"):
            return "[LACUNA]"
        cat = (chunk.get("phrase_category") or "").upper()
        src = chunk.get("gloss_source") or ""
        pos = (chunk.get("pos") or "").upper()
        tags = set(chunk.get("concept_tags") or [])
        mtags = set(chunk.get("morph_tags") or [])

        if cat in ("ERA", "CALENDAR") or src in ("CALENDAR_ZODIAC", "CALENDAR_COLOR", "SEXAGENARY_CALENDAR", "CALENDAR_NUMERAL_PHRASE"):
            return "[DATE/ERA]"
        if tags & {"era", "sexagenary", "zodiac", "year", "month", "day", "winter", "spring", "summer", "autumn"} and not (mtags & cls._ALL_VERBAL_TAGS):
            return "[DATE/ERA]"
        if chunk.get("is_assert_307") or pos in ("NEG", "PARTICLE", "PRON", "ADV", "MODIFIER_PARTICLE"):
            return "[PARTICLE]"
        if pos in ("V", "VERB", "N/V", "VERB_INFERRED") or (mtags & cls._ALL_VERBAL_TAGS):
            return "[VERB]"
        if cat in ("DYNASTY", "TITLE", "CAPITAL", "CLAN", "PLACE") or pos == "TITLE_PROPER" or (
            tags & {"title", "emperor", "empress", "prince", "duke", "minister", "general", "marshal", "clan", "yelu", "xiao", "khitan", "jin", "liao", "capital", "prefecture", "mausoleum"}
        ):
            return "[TITLE/CLAN]"
        return "[NOUN/OBJ]"

    @staticmethod
    def _format_chunk_with_case(text: str, morph_tags: list[str], lang: str, is_unknown: bool) -> str:
        if not morph_tags:
            return text
        if is_unknown:
            # Keep unknown stem visibly bracketed with its morphological tags: [stem?-PST]
            inner = text.strip("[]")
            return f"[{inner}-{'-'.join(morph_tags)}]"
        tset = set(morph_tags)
        out = text
        if "PL" in tset:
            out = f"{out} (pl.)" if lang == "en" else f"{out} (lm.)"
        if "GEN" in tset:
            out = f"of {out}" if lang == "en" else f"{out} [GEN]"
        elif "DAT.LOC" in tset:
            out = f"at/in {out}" if lang == "en" else f"w/przy {out}"
        elif "INS" in tset:
            out = f"by/with {out}" if lang == "en" else f"przez/z {out}"
        elif "ACC/GEN" in tset:
            out = f"{out} [ACC/GEN]"
        elif "POSS/ADJ" in tset:
            out = f"having {out}" if lang == "en" else f"posiadający {out}"
        elif "CAUS-PST" in tset or "PROG-CAUS-PST" in tset:
            out = f"caused to {out} [pst]" if lang == "en" else f"kazał {out} [przesz.]"
        elif "PST/CVB" in tset:
            out = f"{out} [pst]" if lang == "en" else f"{out} [przesz.]"
        elif "CVB" in tset:
            out = f"{out} [cvb]" if lang == "en" else f"{out} [imiesł.]"
        elif "CAUS" in tset or "CAUS/PTCP" in tset or "CAUS-PTCP" in tset or "CAUS-PTCP-GEN" in tset:
            out = f"caused to {out}" if lang == "en" else f"sprawił: {out}"
        elif "PASS" in tset:
            out = f"was {out} [pass]" if lang == "en" else f"został {out} [bier.]"
        elif "CAUS.FUT" in tset:
            out = f"will cause to {out}" if lang == "en" else f"sprawi: {out}"
        return out

    def translate_line_sov(self, line_result: dict[str, Any]) -> dict[str, Any]:
        """Segment an analyzed line into SOV clauses and render honest EN + PL translations.

        Guarantees:
          - Clauses strictly break at □ lacunae, sentence-final verbs (PST/CVB, CAUS-PST, etc.),
            and #307 sentence-closing assertion particles.
          - Every unglossed Tier C/D block is explicitly rendered as ``[stem?]`` (ZERO fabrication!).
        """
        blocks = line_result.get("blocks", [])
        # Step 1: Collapse multi-block phrases into single semantic chunks while preserving order & gaps
        chunks: list[dict[str, Any]] = []
        i = 0
        n = len(blocks)
        while i < n:
            b = blocks[i]
            if b["is_gap"]:
                chunks.append({
                    "is_gap": True,
                    "surface": "□",
                    "en": "[LACUNA]",
                    "pl": "[LUKA]",
                    "tier": TIER_D,
                    "morph_tags": [],
                    "is_unknown": True,
                    "is_assert_307": False,
                    "is_clause_final_verb": False,
                    "n_blocks": 1,
                })
                i += 1
                continue

            pm = b.get("phrase_match")
            if pm and pm.get("position_in_phrase") == 0:
                plen = pm.get("phrase_len", 1)
                span_b = blocks[i : i + plen]
                final_b = span_b[-1]
                en_base = self._short_gloss(pm.get("en"), b["stem_refined"])
                pl_base = self._short_gloss(pm.get("pl"), b["stem_refined"])
                mtags = list(final_b.get("morph_tags") or [])
                ch = {
                    "is_gap": False,
                    "surface": " ".join(x["morph_segmentation"] for x in span_b),
                    "en": self._format_chunk_with_case(en_base, mtags, "en", False),
                    "pl": self._format_chunk_with_case(pl_base, mtags, "pl", False),
                    "tier": b["confidence_tier"],
                    "morph_tags": mtags,
                    "phrase_category": pm.get("category"),
                    "gloss_source": pm.get("source"),
                    "concept_tags": list(pm.get("tags") or []),
                    "pos": final_b.get("pos"),
                    "is_unknown": False,
                    "is_assert_307": False,
                    "is_clause_final_verb": bool(set(mtags) & self._FINITE_VERBAL_TAGS),
                    "n_blocks": plen,
                }
                ch["slot"] = self._classify_chunk_slot(ch)
                chunks.append(ch)
                i += plen
                continue

            # Single block chunk
            is_307 = "18BB4" in (b.get("codepoints") or [])
            is_unk = b["confidence_tier"] in (TIER_C, TIER_D) or b.get("gloss_source") in ("PHONO_MORPH_ONLY", PROV_UNRES)
            if is_unk:
                stem_lbl = b["stem_refined"] if not b["has_unresolved"] else b["kane_reading"]
                en_base = f"[{stem_lbl}?]"
                pl_base = f"[{stem_lbl}?]"
            elif is_307:
                en_base = "[assert.#307]"
                pl_base = "[stwierdz.#307]"
            else:
                en_base = self._short_gloss(b.get("gloss_en"), b["stem_refined"])
                pl_base = self._short_gloss(b.get("gloss_pl"), b["stem_refined"])

            mtags = list(b.get("morph_tags") or [])
            is_fin_v = (
                bool(set(mtags) & self._FINITE_VERBAL_TAGS)
                or (b.get("stem_kane") in ("a.ai", "o.oi") and not mtags)
            )
            ch = {
                "is_gap": False,
                "surface": b["morph_segmentation"],
                "en": self._format_chunk_with_case(en_base, mtags, "en", is_unk),
                "pl": self._format_chunk_with_case(pl_base, mtags, "pl", is_unk),
                "tier": b["confidence_tier"],
                "morph_tags": mtags,
                "phrase_category": None,
                "gloss_source": b.get("gloss_source"),
                "concept_tags": list(b.get("concept_tags") or []),
                "pos": b.get("pos"),
                "is_unknown": is_unk,
                "is_assert_307": is_307,
                "is_clause_final_verb": is_fin_v,
                "n_blocks": 1,
            }
            ch["slot"] = self._classify_chunk_slot(ch)
            chunks.append(ch)
            i += 1

        # Step 2: Segment chunks into clauses at □ lacunae, #307 assertions, or finite verbs
        raw_clauses: list[list[dict[str, Any]]] = []
        cur: list[dict[str, Any]] = []
        for idx, ch in enumerate(chunks):
            if ch["is_gap"]:
                if cur:
                    raw_clauses.append(cur)
                    cur = []
                raw_clauses.append([ch])
                continue
            cur.append(ch)
            nxt = chunks[idx + 1] if idx + 1 < len(chunks) else None
            if ch["is_assert_307"]:
                raw_clauses.append(cur)
                cur = []
            elif ch["is_clause_final_verb"] and nxt is not None and not nxt["is_gap"]:
                # Do not split immediately before #307 assertion or another verb in serial chain
                if not nxt["is_assert_307"] and nxt.get("slot") != "[VERB]":
                    raw_clauses.append(cur)
                    cur = []
        if cur:
            raw_clauses.append(cur)

        # Step 3: Render each clause in honest SOV -> SVO English & Polish
        clauses_out: list[dict[str, Any]] = []
        slot_counts: Counter = Counter()
        en_parts: list[str] = []
        pl_parts: list[str] = []

        for cidx, cl in enumerate(raw_clauses, start=1):
            if len(cl) == 1 and cl[0]["is_gap"]:
                clauses_out.append({
                    "clause_id": cidx,
                    "is_gap": True,
                    "slots": [{"slot": "[LACUNA]", "surface": "□", "en": "[LACUNA]", "pl": "[LUKA]", "tier": TIER_D}],
                    "en": "[LACUNA]",
                    "pl": "[LUKA]",
                    "known_ratio": 0.0,
                })
                en_parts.append("[LACUNA]")
                pl_parts.append("[LUKA]")
                continue

            for ch in cl:
                slot_counts[ch["slot"]] += 1

            # Reorder SOV -> readable SVO when clause ends with a clear verbal predicate
            # Preserve: [DATE/ERA] frame first -> [TITLE/CLAN] subject -> [NEG]+[VERB] -> [NOUN/OBJ]
            has_verb = any(ch["slot"] == "[VERB]" for ch in cl)
            has_non_verb = any(ch["slot"] in ("[TITLE/CLAN]", "[NOUN/OBJ]", "[DATE/ERA]") for ch in cl)

            def _render_lang(lang: str) -> str:
                if not (has_verb and has_non_verb):
                    toks = [ch[lang] for ch in cl if not ch["is_assert_307"]]
                    if any(ch["is_assert_307"] for ch in cl):
                        toks.append("." if toks else "[assert.#307]")
                    return " ".join(toks).replace(" .", ".")

                frames = []
                subj_titles = []
                objs = []
                verbs = []
                particles = []
                has_neg = False
                for ch in cl:
                    if ch["is_assert_307"]:
                        continue
                    sl = ch["slot"]
                    txt = ch[lang]
                    if ch.get("pos") == "NEG" or "negation" in (ch.get("concept_tags") or []):
                        has_neg = True
                        continue
                    if sl == "[DATE/ERA]" or "DAT.LOC" in ch["morph_tags"]:
                        frames.append(txt)
                    elif sl == "[VERB]":
                        verbs.append(txt)
                    elif sl == "[TITLE/CLAN]" and not verbs:
                        subj_titles.append(txt)
                    elif sl == "[PARTICLE]":
                        particles.append(txt)
                    else:
                        objs.append(txt)

                neg_word = ("not " if lang == "en" else "nie ") if has_neg else ""
                ordered: list[str] = []
                if frames:
                    ordered.append(", ".join(frames) + ":")
                if subj_titles:
                    ordered.append(" ".join(subj_titles))
                if particles:
                    ordered.append(" ".join(particles))
                if verbs:
                    ordered.append(neg_word + " / ".join(verbs) if len(verbs) > 1 else neg_word + verbs[0])
                if objs:
                    ordered.append(" ".join(objs))
                return " ".join(ordered).strip()

            en_str = _render_lang("en")
            pl_str = _render_lang("pl")
            n_blk_cl = sum(ch["n_blocks"] for ch in cl)
            n_kn_cl = sum(ch["n_blocks"] for ch in cl if not ch["is_unknown"])
            clauses_out.append({
                "clause_id": cidx,
                "is_gap": False,
                "slots": [
                    {
                        "slot": ch["slot"],
                        "surface": ch["surface"],
                        "en": ch["en"],
                        "pl": ch["pl"],
                        "tier": ch["tier"],
                    }
                    for ch in cl
                ],
                "en": en_str,
                "pl": pl_str,
                "known_ratio": round(n_kn_cl / n_blk_cl, 4) if n_blk_cl else 0.0,
            })
            en_parts.append(en_str)
            pl_parts.append(pl_str)

        return {
            "line_no": line_result.get("line_no", 1),
            "n_clauses": sum(1 for c in clauses_out if not c["is_gap"]),
            "clauses": clauses_out,
            "translation_en": " ; ".join(en_parts),
            "translation_pl": " ; ".join(pl_parts),
            "slot_counts": dict(slot_counts),
        }

    def translate_document_sov(self, doc_result: dict[str, Any]) -> dict[str, Any]:
        """Run SOV clause chunking & EN+PL translation across every line of a document result."""
        translated_lines = [self.translate_line_sov(ln) for ln in doc_result.get("lines", [])]
        total_slots: Counter = Counter()
        total_clauses = 0
        for tl in translated_lines:
            total_clauses += tl["n_clauses"]
            total_slots.update(tl["slot_counts"])
        return {
            "doc_id": doc_result.get("doc_id"),
            "n_lines": len(translated_lines),
            "n_clauses": total_clauses,
            "slot_counts": dict(total_slots),
            "lines": translated_lines,
        }

    # -----------------------------------------------------------------------
    # Human-Readable Interlinear Markdown Formatter
    # -----------------------------------------------------------------------
    def format_interlinear_markdown(
        self,
        doc_result: dict[str, Any],
        parallel_by_line: dict[int, str] | None = None,
        max_lines: int | None = None,
        subtitle: str | None = None,
        include_translation: bool = False,
        line_numbers: set[int] | None = None,
    ) -> str:
        """Render a clean, scholarly interlinear Markdown edition (with optional SOV EN+PL translation)."""
        s = doc_result["summary"]
        out: list[str] = []
        out.append(f"# Interlinear Edition: {doc_result['title']}")
        if subtitle:
            out.append(f"*{subtitle}*")
        out.append("")
        out.append("## Readability & Provenance Summary")
        out.append(
            f"- **Reader Mode:** `{self.mode}`"
            + (f" (excluded sigla: `{', '.join(sorted(self.exclude_doc_sigla))}`)" if self.exclude_doc_sigla else "")
            + (
                f" | **Contextual WSD v3:** `enabled` ({s.get('n_blocks_wsd_adjusted', 0)} blocks disambiguated, "
                f"{s.get('n_blocks_wsd_ambiguous_fallback', 0)} honest ambiguous tags)"
                if s.get("wsd_enabled")
                else " | **Contextual WSD:** `disabled`"
            )
        )
        out.append(
            f"- **Lines:** {s['n_lines']} | **Legible Blocks:** {s['n_legible_blocks']} "
            f"| **Lacuna Slots:** {s['n_gap_slots']} | **Grapheme Tokens:** {s['n_legible_tokens']}"
        )
        out.append(
            f"- **Token-Level Readability:** {s['n_readable_tokens']}/{s['n_legible_tokens']} "
            f"(**{s['token_readability_pct']:.2f}%**)"
        )
        out.append(
            f"- **Block Confidence Tiers:** "
            f"Tier A (Confirmed): **{s['block_tier_counts'].get(TIER_A, 0)}** ({s['block_tier_pcts'][TIER_A]:.1f}%) · "
            f"Tier B (Lit./Cognate): **{s['block_tier_counts'].get(TIER_B, 0)}** ({s['block_tier_pcts'][TIER_B]:.1f}%) · "
            f"Tier C (Phono/Morph): **{s['block_tier_counts'].get(TIER_C, 0)}** ({s['block_tier_pcts'][TIER_C]:.1f}%) · "
            f"Tier D (Unresolved/Gap): **{s['block_tier_counts'].get(TIER_D, 0)}** ({s['block_tier_pcts'][TIER_D]:.1f}%) · "
            f"**Semantic A+B: {s['semantic_coverage_ab_pct']:.1f}%**"
        )
        out.append(
            f"- **Multi-block Phrases Detected:** {s['n_phrases_detected']} "
            f"| **`qudug` Ligatures:** {s['n_ligatures_qudug']} "
            f"| **EXP12 Conflict Flags (`!`):** {s['n_blocks_with_exp12_conflict']}"
        )
        out.append(
            "- **Unicode Display Note:** Khitan Small Script characters (`U+18B00–U+18CFF`, Unicode 13.0) "
            "require a local KSS font (e.g., `assets/fonts/KhitanSmallLinear.ttf` or *Noto Sans Khitan Small Script*) "
            "to render visually in web browsers; exact Unicode codepoints are listed inline alongside each block."
        )
        out.append("")

        tier_short = {
            TIER_A: "A:Confirmed",
            TIER_B: "B:Lit/Cog",
            TIER_C: "C:PhonoMorph",
            TIER_D: "D:Unres/Gap",
        }

        if line_numbers is not None:
            lines_to_show = [ln for ln in doc_result["lines"] if ln["line_no"] in line_numbers]
        else:
            lines_to_show = doc_result["lines"][:max_lines] if max_lines else doc_result["lines"]

        for ln in lines_to_show:
            lno = ln["line_no"]
            dup_note = " *(duplicate_line_candidate)*" if ln.get("duplicate_line_candidate") else ""
            out.append(f"### Line {lno:02d}{dup_note}")
            if parallel_by_line and lno in parallel_by_line:
                out.append(f"> **Parallel / Reference:** {parallel_by_line[lno]}")
            if ln["phrases"]:
                p_list = ", ".join(
                    f"`{p['zh']}` ({p['en']})" for p in ln["phrases"]
                )
                out.append(f"> **Detected Phrases / Anchors:** {p_list}")
            if include_translation:
                tr = self.translate_line_sov(ln)
                out.append(f"> **SOV Clause Translation:** {tr['translation_en']}")
                clause_tags = " | ".join(
                    f"C{c['clause_id']}: " + " ".join(sl["slot"] for sl in c["slots"])
                    for c in tr["clauses"]
                )
                out.append(f"> **SOV Clause Structure:** `{clause_tags}`")
            out.append("")
            out.append("| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |")
            out.append("|---:|:---:|:---|:---|:---|:---|:---|")
            for idx, b in enumerate(ln["blocks"], start=1):
                u_str = b["unicode_clean"]
                if u_str == "□":
                    u_col = "`[LACUNA □]`"
                else:
                    cps = " ".join(f"{ord(ch):05X}" for ch in u_str)
                    u_col = f"{u_str} `{cps}`"
                kane_s = b["kane_reading"].replace("|", "/")
                ref_s = b["refined_reading"].replace("|", "/")
                morph_s = f"`{b['morph_segmentation'].replace('|', '/')}`"
                if b["morph_tags"]:
                    morph_s += f" `[{','.join(b['morph_tags'])}]`"
                gloss_col = (b["gloss_en"] or "").replace("|", "/")
                if b["has_conflict"]:
                    gloss_col += " `[EXP12-CONFLICT]`"
                t_col = tier_short.get(b["confidence_tier"], b["confidence_tier"])
                out.append(f"| {idx} | {u_col} | `{kane_s}` | `{ref_s}` | {morph_s} | {gloss_col} | {t_col} |")
            out.append("")

        return "\n".join(out)


# ---------------------------------------------------------------------------
# 7. CLI Entry Point
# ---------------------------------------------------------------------------
def _find_document(corpus: dict[str, Any], query: str) -> dict[str, Any]:
    docs = corpus["documents"]
    if query in docs:
        return docs[query]
    q_low = query.lower()
    for did, doc in docs.items():
        if (doc.get("short_id") or "").lower() == q_low:
            return doc
    for did, doc in docs.items():
        if q_low in did.lower() or q_low in (doc.get("short_id") or "").lower() or q_low in (doc.get("ws_title") or "").lower():
            return doc
    avail = ", ".join(f"{k} ({v.get('short_id')})" for k, v in docs.items())
    raise KeyError(f"Document '{query}' not found. Available: {avail}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Khitan Small Script Interlinear Reader v3, Contextual WSD & SOV Clause Translator"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--doc", help="Document ID or short_id from corpus_v5_ceiling.json / corpus_v4_scaled.json")
    group.add_argument("--text", help="Raw Khitan Small Script Unicode text (blocks space-separated)")
    group.add_argument("--list-docs", action="store_true", help="List available corpus documents")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    parser.add_argument("--max-lines", type=int, default=None, help="Limit number of lines displayed")
    parser.add_argument("--no-cognates", action="store_true", help="Disable Dagur/WM cognate matcher")
    parser.add_argument("--no-wsd", action="store_true", help="Disable Reader v3 contextual WSD (reproduces v2 baseline)")
    parser.add_argument(
        "--mode",
        choices=[READER_MODE_V1, READER_MODE_STRICT_BLIND, READER_MODE_FULL_SCHOLARLY],
        default=READER_MODE_FULL_SCHOLARLY,
        help="Lexicon mode: v1_core, strict_blind (zero-leakage), or full_scholarly",
    )
    parser.add_argument(
        "--exclude-sigla",
        nargs="*",
        default=None,
        help="Document sigla/IDs to quarantine in strict_blind mode (e.g. Gao Dao Ren)",
    )
    parser.add_argument(
        "--translate",
        action="store_true",
        help="Include Para-Mongolic SOV clause chunking and EN+PL translation",
    )
    parser.add_argument(
        "--corpus",
        type=str,
        default=None,
        help="Optional explicit corpus JSON path (defaults to corpus_v5_ceiling.json if available)",
    )
    args = parser.parse_args(argv)

    if args.corpus:
        corpus_path = pathlib.Path(args.corpus)
    else:
        v5_path = PROCESSED / "corpus_v5_ceiling.json"
        v4_path = PROCESSED / "corpus_v4_scaled.json"
        corpus_path = v5_path if v5_path.exists() else (v4_path if v4_path.exists() else (PROCESSED / "corpus_v3_expanded.json"))

    if args.list_docs:
        corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
        for did, doc in corpus["documents"].items():
            n_ln = doc.get("n_lines") or len(doc.get("lines", []))
            n_bk = doc.get("n_blocks") or sum(len(ln.get("blocks", [])) for ln in doc.get("lines", []))
            print(f"{did:44s} | {str(doc.get('short_id')):22s} | {n_ln:2d} lines | {n_bk:4d} blocks")
        return 0

    exclude_sigla = list(args.exclude_sigla or [])
    if args.mode == READER_MODE_STRICT_BLIND and args.doc and not exclude_sigla:
        exclude_sigla = [args.doc]

    reader = KhitanReader(
        enable_cognate_matcher=not args.no_cognates,
        mode=args.mode,
        exclude_doc_sigla=exclude_sigla,
        enable_wsd=not args.no_wsd,
    )
    if args.doc:
        corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
        doc = _find_document(corpus, args.doc)
        res = reader.analyze_document(doc)
    else:
        res = reader.analyze_text(args.text)

    if args.format == "json":
        if args.translate:
            res["sov_translation"] = reader.translate_document_sov(res)
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(reader.format_interlinear_markdown(res, max_lines=args.max_lines, include_translation=args.translate))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
