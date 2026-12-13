"""
Academic monograph plates (black ink on pure white paper, Times New Roman serif
typography) for the Khitan Small Script using Andrew West's BabelStone Khitan
Small Linear font (Unicode U+18B00..U+18CFF).

Outputs:
  1. assets/khitan_script_primer_blocks.png
  2. assets/khitan_glyph_atlas_discoveries.png
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_KSS = ASSETS / "fonts" / "KhitanSmallLinear.ttf"

F_REG = Path(r"C:\Windows\Fonts\times.ttf")
F_BOLD = Path(r"C:\Windows\Fonts\timesbd.ttf")
F_ITAL = Path(r"C:\Windows\Fonts\timesi.ttf")
F_CJK = Path(r"C:\Windows\Fonts\simsun.ttc")

INK = "#000000"
MUTED = "#333333"
LIGHT = "#555555"
RULE = "#111111"
HAIR = "#B0B0B0"
TINT = "#F5F5F5"
RUBRIC = "#8B1E1E"


def f_kss(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_KSS), size)


def f_ser(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    if bold:
        return ImageFont.truetype(str(F_BOLD), size)
    if italic:
        return ImageFont.truetype(str(F_ITAL), size)
    return ImageFont.truetype(str(F_REG), size)


def f_cjk(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(F_CJK), size)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill=INK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


def draw_mixed_centered(draw: ImageDraw.ImageDraw, cx: float, y: float, left_latin: str, cjk: str, right_latin: str, size: int, bold: bool = False, fill=INK):
    """Render Latin serif + scholarly Songti CJK cleanly aligned on the same baseline."""
    fl = f_ser(size, bold=bold)
    fc = f_cjk(size)
    parts = [(left_latin, fl), (cjk, fc), (right_latin, fl)]
    widths = [draw.textbbox((0, 0), s, font=fn)[2] - draw.textbbox((0, 0), s, font=fn)[0] if s else 0 for s, fn in parts]
    total = sum(widths)
    x = cx - total / 2
    for (s, fn), w in zip(parts, widths):
        if s:
            dy = 1 if fn is fc else 0
            draw.text((x, y + dy), s, font=fn, fill=fill)
            x += w


def draw_kss_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, ch: str, size: int, fill=INK):
    font = f_kss(size)
    bbox = draw.textbbox((0, 0), ch, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), ch, font=font, fill=fill)


def draw_stacked_block(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    chars: list[str],
    fill="#FFFFFF",
    outline=RULE,
    glyph_color=INK,
    show_order: bool = False,
):
    draw.rectangle((x, y, x + w, y + h), fill=fill, outline=outline, width=1)
    n = len(chars)
    cx = x + w / 2
    cy = y + h / 2
    if n == 1:
        draw_kss_glyph(draw, cx, cy, chars[0], int(min(w, h) * 0.64), fill=glyph_color)
    elif n == 2:
        gsize = int(min(w * 0.42, h * 0.62))
        draw_kss_glyph(draw, x + w * 0.28, cy, chars[0], gsize, fill=glyph_color)
        draw_kss_glyph(draw, x + w * 0.72, cy, chars[1], gsize, fill=glyph_color)
        if show_order:
            for idx, (ox, oy) in enumerate([(x + 6, y + 4), (x + w * 0.52, y + 4)], 1):
                draw.text((ox, oy), str(idx), font=f_ser(14, italic=True), fill=RUBRIC)
    elif n == 3:
        gsize = int(min(w * 0.38, h * 0.40))
        coords = [(x + w * 0.29, y + h * 0.28), (x + w * 0.71, y + h * 0.28), (cx, y + h * 0.73)]
        for idx, (px, py) in enumerate(coords):
            draw_kss_glyph(draw, px, py, chars[idx], gsize, fill=glyph_color)
            if show_order:
                draw.text((px - gsize * 0.68, py - gsize * 0.62), str(idx + 1), font=f_ser(14, bold=True), fill=RUBRIC)
    elif n == 4:
        gsize = int(min(w * 0.36, h * 0.38))
        coords = [
            (x + w * 0.29, y + h * 0.28),
            (x + w * 0.71, y + h * 0.28),
            (x + w * 0.29, y + h * 0.73),
            (x + w * 0.71, y + h * 0.73),
        ]
        for idx, (px, py) in enumerate(coords):
            draw_kss_glyph(draw, px, py, chars[idx], gsize, fill=glyph_color)
            if show_order:
                draw.text((px - gsize * 0.68, py - gsize * 0.62), str(idx + 1), font=f_ser(14, bold=True), fill=RUBRIC)


def draw_section_rule(draw: ImageDraw.ImageDraw, W: int, y: int, title: str, subtitle: str):
    draw.line((64, y, W - 64, y), fill=RULE, width=2)
    draw.text((64, y + 12), title, font=f_ser(22, bold=True), fill=INK)
    draw.text((64, y + 42), subtitle, font=f_ser(16, italic=True), fill=MUTED)


# ===========================================================================
# PLATE I: Academic Script Primer — Block Structure, Bilingual Readings, U+18CD1
# ===========================================================================
def build_primer_plate() -> None:
    W, H = 1900, 1480
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Monograph Plate Header (pure black on white, double top/bottom rules)
    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(draw, W / 2, 54, "PLATE I.  THE KHITAN SMALL SCRIPT: BLOCK ARCHITECTURE, BILINGUAL READINGS & LIGATURE PROOF", f_ser(27, bold=True), INK)
    center_text(draw, W / 2, 92, "Liao and Jin Dynasties (925–1234 CE)  ·  Para-Mongolic Language  ·  Typeset in BabelStone Khitan Small Linear (Unicode U+18B00–U+18CFF)", f_ser(17, italic=True), MUTED)
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    # ---------------- SECTION 1 ----------------
    s1_y = 148
    draw_section_rule(
        draw, W, s1_y,
        "1.  Block Architecture: Single-Sign Logograms vs. Stacked Phonetic Word Blocks",
        "Khitan word blocks stack 1 to 7 graphemes in two columns read left-to-right, top-to-bottom (order indicated in red numerals).",
    )

    ex_y = s1_y + 76
    # 1A: Logograms
    draw.rectangle((64, ex_y, 540, ex_y + 236), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 302, ex_y + 10, "(a) Single-Sign Logograms (1 glyph = 1 word)", f_ser(16, bold=True), INK)
    logos = [
        ("\U00018C87", "GREAT (", "大", ")", "U+18C87 · standalone", "#FFFFFF"),
        ("\U00018B9D", "GOLD (", "金", ")", "U+18B9D · standalone", "#FFFFFF"),
        ("\U00018CA7", "SEVEN (", "七", ")", "U+18CA7 · blind hit", TINT),
    ]
    for i, (g, l1, cjk, l2, sub, bg) in enumerate(logos):
        bx = 88 + i * 150
        draw_stacked_block(draw, bx, ex_y + 44, 128, 118, [g], fill=bg, outline=RULE)
        draw_mixed_centered(draw, bx + 64, ex_y + 170, l1, cjk, l2, 16, bold=True)
        center_text(draw, bx + 64, ex_y + 196, sub, f_ser(13, italic=True), MUTED)

    # 1B: 3-glyph phonetic block qa.ha.an
    draw.rectangle((566, ex_y, 1236, ex_y + 236), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 901, ex_y + 10, "(b) 3-Sign Phonetic Block:  qa + ha + an  =  Qaghan (‘Emperor’)", f_ser(16, bold=True), INK)
    draw_stacked_block(draw, 594, ex_y + 44, 148, 152, ["\U00018B45", "\U00018B42", "\U00018B10"], fill="#FFFFFF", outline=RULE, show_order=True)
    center_text(draw, 774, ex_y + 102, "=", f_ser(30, bold=True), INK)
    parts_b = [("\U00018B45", "1. qa", "CV (a)", "#FFFFFF"), ("\U00018B42", "2. ha", "CV (a)", TINT), ("\U00018B10", "3. an", "VC (a)", TINT)]
    for i, (g, rd, sh, bg) in enumerate(parts_b):
        ux = 808 + i * 138
        draw.rectangle((ux, ex_y + 44, ux + 114, ex_y + 184), fill=bg, outline=RULE, width=1)
        draw_kss_glyph(draw, ux + 57, ex_y + 90, g, 58)
        center_text(draw, ux + 57, ex_y + 132, rd, f_ser(16, bold=True), INK)
        center_text(draw, ux + 57, ex_y + 156, sh, f_ser(14, italic=True), RUBRIC if i > 0 else MUTED)
        if i < 2:
            center_text(draw, ux + 126, ex_y + 92, "+", f_ser(20), MUTED)
    center_text(draw, 998, ex_y + 198, "Vowel-Overlapping Law (exp07):  ha (CV) → an (VC) share exact vowel ‘a’.", f_ser(14, italic=True), RUBRIC)

    # 1C: 4-glyph inflected verb block U+18C52
    draw.rectangle((1262, ex_y, W - 64, ex_y + 236), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1549, ex_y + 10, "(c) 4-Sign Inflected Block:  [?] + l + ha + ai  (Causative Verb)", f_ser(16, bold=True), INK)
    draw_stacked_block(draw, 1284, ex_y + 44, 142, 152, ["\U00018C52", "\U00018C44", "\U00018B42", "\U00018C90"], fill="#FFFFFF", outline=RULE, show_order=True)
    center_text(draw, 1454, ex_y + 102, "=", f_ser(28, bold=True), INK)
    parts_c = [("\U00018C52", "1. [?]", "unread root"), ("\U00018C44", "2. -l-", "causative"), ("\U00018B42", "3. -ha-", "causative"), ("\U00018C90", "4. -ai", "past")]
    for i, (g, rd, sh) in enumerate(parts_c):
        ux = 1482 + i * 86
        draw.rectangle((ux, ex_y + 48, ux + 78, ex_y + 184), fill=TINT if i == 0 else "#FFFFFF", outline=RUBRIC if i == 0 else RULE, width=1)
        draw_kss_glyph(draw, ux + 39, ex_y + 88, g, 46, fill=RUBRIC if i == 0 else INK)
        center_text(draw, ux + 39, ex_y + 128, rd, f_ser(15, bold=True), INK)
        center_text(draw, ux + 39, ex_y + 152, sh, f_ser(12, italic=True), MUTED)
    center_text(draw, 1650, ex_y + 198, "Blind-validated in Empress Xuanyi (exp06): U+18C52 is a verbal root.", f_ser(13, italic=True), MUTED)

    # ---------------- SECTION 2: Bilingual Langjun 1134 CE ----------------
    s2_y = 482
    draw_section_rule(
        draw, W, s2_y,
        "2.  Bilingual Inscription Specimen — Opening of the 1134 CE Langjun Xingji Stele",
        "Line 1 word blocks paired with Kane (2009) transcriptions, English glosses, and the parallel Classical Chinese carved on the same stele.",
    )
    langjun = [
        (["\U00018C87"], "GREAT", "大", "Great", "Logogram"),
        (["\U00018B9D"], "GOLD / JIN", "金", "Jin (Dynasty)", "Logogram"),
        (["\U00018C5A", "\U00018B92", "\U00018CA6"], "g.ur.en", "國", "State / Realm", "MMo. gürün"),
        (["\U00018B45", "\U00018B42", "\U00018B10"], "qa.ha.an", "皇", "Emperor (Qaghan)", "MMo. qa’an"),
        (["\U00018B89"], "deu", "弟", "Younger Brother", "MMo. de’ü"),
        (["\U00018B1E", "\U00018C5E"], "cau.j", "都統", "Military Commander", "Official title"),
        (["\U00018B13", "\U00018C2B"], "hur.u", "經略", "Pacifier / Marshal", "Official title"),
    ]
    bw, bh, gap, start_x = 152, 128, 108, 92
    by = s2_y + 80
    for idx, (chs, rd, zh, en, note) in enumerate(langjun):
        bx = start_x + idx * (bw + gap)
        draw_stacked_block(draw, bx, by, bw, bh, chs, fill="#FFFFFF", outline=RULE)
        draw_mixed_centered(draw, bx + bw / 2, by + bh + 10, f"{rd}  (", zh, ")", 17, bold=True)
        center_text(draw, bx + bw / 2, by + bh + 38, en, f_ser(15), INK)
        center_text(draw, bx + bw / 2, by + bh + 60, note, f_ser(14, italic=True), LIGHT)
        if idx < len(langjun) - 1:
            center_text(draw, bx + bw + gap / 2, by + bh / 2 - 14, "→", f_ser(24), LIGHT)

    # ---------------- SECTION 3: Blind Holdout Empress Xuanyi 1101 CE ----------------
    s3_y = 796
    draw_section_rule(
        draw, W, s3_y,
        "3.  Blind-Holdout Epitaph Specimen — Opening Title of Empress Xuanyi’s Elegy (1101 CE)",
        "Held out unseen until exp06; demonstrates 1:1 Chinese character-to-Khitan block loan transcription alongside native Para-Mongolic morphology.",
    )
    xuanyi = [
        (["\U00018C37", "\U00018B68", "\U00018BD0"], "s.y.üan", "宣", "Xuān- (Chinese loan)"),
        (["\U00018C64", "\U00018C64"], "i.i", "懿", "-yì (Empress title)"),
        (["\U00018C57", "\U00018C6E"], "neu.e", "皇后?", "Empress / Noble"),
        (["\U00018B1D", "\U00018C2D"], "mö.n", "", "Native (*mö, exp07)"),
        (["\U00018C5A", "\U00018CA6", "\U00018CAB"], "g.en.un", "", "Native genitive (-un)"),
        (["\U00018CBD", "\U00018C04"], "c.ae", "冊", "Elegy / Tablet"),
        (["\U00018B58", "\U00018CD5"], "w.un", "文", "Text / Inscription"),
    ]
    by3 = s3_y + 80
    for idx, (chs, rd, zh, en) in enumerate(xuanyi):
        bx = start_x + idx * (bw + gap)
        draw_stacked_block(draw, bx, by3, bw, 122, chs, fill="#FFFFFF", outline=RULE)
        if zh:
            draw_mixed_centered(draw, bx + bw / 2, by3 + 132, f"{rd}  (", zh, ")", 17, bold=True)
        else:
            center_text(draw, bx + bw / 2, by3 + 132, rd, f_ser(17, bold=True), INK)
        center_text(draw, bx + bw / 2, by3 + 158, en, f_ser(14, italic=True), MUTED)

    # ---------------- SECTION 4: U+18CD1 ZWJ Ligature Resolution ----------------
    s4_y = 1094
    draw_section_rule(
        draw, W, s4_y,
        "4.  Epigraphic Case Study Resolved in exp07 — The U+18CD1 (#277) ZWJ-Stripping Artifact",
        "In 10/10 occurrences, ‘unread’ U+18CD1 follows U+18C5B (#335) because digital corpora stripped U+200D ZWJ from Kane’s compound ligature #380 (qudug).",
    )
    cy4 = s4_y + 82
    # Left box: Broken sequence
    draw.rectangle((64, cy4, 710, cy4 + 214), fill="#FFFFFF", outline=RULE, width=1)
    center_text(draw, 387, cy4 + 12, "(a) Artifact Seen When ZWJ Is Stripped (Wikisource / Frostbyrne 2026)", f_ser(15, bold=True), RUBRIC)
    draw_stacked_block(draw, 94, cy4 + 48, 114, 108, ["\U00018C5B"], fill="#FFFFFF", outline=RULE)
    center_text(draw, 151, cy4 + 164, "U+18C5B (#335 ‘ia’)", f_ser(14), INK)
    center_text(draw, 232, cy4 + 86, "+", f_ser(24), MUTED)
    draw_stacked_block(draw, 256, cy4 + 48, 114, 108, ["\U00018CD1"], fill=TINT, outline=RUBRIC, glyph_color=RUBRIC)
    center_text(draw, 313, cy4 + 164, "U+18CD1 (#277 ‘?’)", f_ser(14, bold=True), RUBRIC)
    center_text(draw, 398, cy4 + 86, "→", f_ser(24), RUBRIC)
    draw.rectangle((426, cy4 + 48, 686, cy4 + 178), fill=TINT, outline=RUBRIC, width=1)
    center_text(draw, 556, cy4 + 62, "SPURIOUS READING:", f_ser(14, bold=True), RUBRIC)
    center_text(draw, 556, cy4 + 88, "ia + [ra] = ‘iara’", f_ser(18, bold=True), INK)
    center_text(draw, 556, cy4 + 122, "(false match to Mongolic", f_ser(14, italic=True), MUTED)
    center_text(draw, 556, cy4 + 144, "yar_a ‘ulcer’)", f_ser(14, italic=True), MUTED)

    # Right box: True Epigraphic Resolution
    draw.rectangle((740, cy4, W - 64, cy4 + 214), fill="#FFFFFF", outline=RULE, width=1)
    draw_mixed_centered(draw, 1288, cy4 + 12, "(b) Epigraphic Reality: Kane #380 Ligature + Bilingual Name ", "萧胡睹堇", " (Xiao Hudujin, 1091 CE)", 15, bold=True)
    draw_stacked_block(draw, 772, cy4 + 48, 138, 128, ["\U00018C5B", "\U00018CD1", "\U00018C15"], fill="#FFFFFF", outline=RULE)
    center_text(draw, 841, cy4 + 182, "Epitaph block (3×)", f_ser(13, italic=True), MUTED)
    center_text(draw, 938, cy4 + 98, "=", f_ser(28, bold=True), INK)

    draw.rectangle((966, cy4 + 48, 1252, cy4 + 182), fill=TINT, outline=RULE, width=1)
    draw_kss_glyph(draw, 1042, cy4 + 96, "\U00018C5B", 58)
    center_text(draw, 1109, cy4 + 82, "+", f_ser(22, bold=True), MUTED)
    draw_kss_glyph(draw, 1176, cy4 + 96, "\U00018CD1", 58)
    center_text(draw, 1109, cy4 + 134, "Ligature #380 = qudug", f_ser(15, bold=True), INK)
    center_text(draw, 1109, cy4 + 156, "(‘blessing’, MMo. qutuq)", f_ser(13, italic=True), MUTED)

    center_text(draw, 1278, cy4 + 98, "+", f_ser(26), MUTED)
    draw.rectangle((1302, cy4 + 48, 1418, cy4 + 182), fill="#FFFFFF", outline=RULE, width=1)
    draw_kss_glyph(draw, 1360, cy4 + 96, "\U00018C15", 58)
    center_text(draw, 1360, cy4 + 134, "-in / -n", f_ser(15, bold=True), INK)
    center_text(draw, 1360, cy4 + 156, "U+18C15", f_ser(13, italic=True), MUTED)

    center_text(draw, 1446, cy4 + 98, "=", f_ser(28, bold=True), INK)
    draw.rectangle((1474, cy4 + 48, W - 88, cy4 + 182), fill="#FFFFFF", outline=RULE, width=1)
    center_text(draw, 1643, cy4 + 58, "qudug-in  =  Hudujin", f_ser(19, bold=True), INK)
    draw_mixed_centered(draw, 1643, cy4 + 92, "Chinese: ", "萧胡睹堇", "", 20, bold=True)
    center_text(draw, 1643, cy4 + 128, "Middle Chinese *hu-tu-kin", f_ser(14, italic=True), MUTED)
    center_text(draw, 1643, cy4 + 152, "Confirmed in 10/10 corpus tokens.", f_ser(14, bold=True), INK)

    # Bottom monograph rule & source line
    draw.line((64, H - 52, W - 64, H - 52), fill=RULE, width=1)
    center_text(draw, W / 2, H - 38, "Khitan Small Script Computational Decipherment Lab  ·  Reproducible via src/render_visual_guides.py  ·  Typography: BabelStone Khitan Small Linear & Times New Roman", f_ser(14, italic=True), LIGHT)

    out = ASSETS / "khitan_script_primer_blocks.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


# ===========================================================================
# PLATE II: Academic Glyph Atlas of Verified Discoveries (exp01-exp07)
# ===========================================================================
def build_atlas_plate() -> None:
    W, H = 1900, 1560
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(draw, W / 2, 54, "PLATE II.  CATALOGUE OF KEY KHITAN SMALL SCRIPT DISCOVERIES (EXP01–EXP07)", f_ser(27, bold=True), INK)
    center_text(draw, W / 2, 92, "Blind-Replicated /ö, ü/ vs. /o, u/ Split, Unsupervised Para-Mongolic Suffixes, and Blind-Validated Unread Graphemes", f_ser(17, italic=True), MUTED)
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    def draw_cell(x: int, y: int, w: int, h: int, ch: str, title: str, s1: str, s2: str, tag: str | None = None, tint: bool = False, rubric: bool = False):
        draw.rectangle((x, y, x + w, y + h), fill=TINT if tint else "#FFFFFF", outline=RUBRIC if rubric else RULE, width=1)
        if tag:
            draw.line((x, y + 26, x + w, y + 26), fill=HAIR, width=1)
            center_text(draw, x + w / 2, y + 5, tag, f_ser(12, bold=True), RUBRIC if rubric else MUTED)
            draw_kss_glyph(draw, x + w / 2, y + 72, ch, 58, fill=RUBRIC if rubric else INK)
            ty = y + 114
        else:
            draw_kss_glyph(draw, x + w / 2, y + 56, ch, 64, fill=INK)
            ty = y + 104
        center_text(draw, x + w / 2, ty, title, f_ser(16, bold=True), INK)
        center_text(draw, x + w / 2, ty + 23, s1, f_ser(14), MUTED)
        center_text(draw, x + w / 2, ty + 43, s2, f_ser(13, italic=True), RUBRIC if rubric else LIGHT)

    # ---------------- BAND 1 ----------------
    b1_y = 144
    draw_section_rule(
        draw, W, b1_y,
        "1.  Blind Discovery of Front-Rounded (/ö, ü/) vs. Back-Rounded (/o, u/) Inside Kane (2009)  [exp07]",
        "Trained solely on explore_train; replicates on 3 unseen epitaphs (Spearman ρ = 0.854, p = 0.001, 90.5% sign agreement) and vs. Ōtake (2017) Table 7 (AUC = 0.857, p = 0.008).",
    )

    draw.text((64, b1_y + 74), "(a) Reclassified Front-Rounded (/ö, ü/) — co-occur with front ‘e’ stems and suffixes across train and blind holdout:", font=f_ser(15, bold=True), fill=INK)
    front_ou = [
        ("\U00018B71", "#089  zu → *zü", "Train +4.34 (37e, 0a)", "Blind +2.96", "FRONT /ü, ö/", False, False),
        ("\U00018B54", "#066  tu → *tü", "Train +3.38 (14e, 0a)", "Blind +1.11", "FRONT /ü, ö/", False, False),
        ("\U00018B1B", "#019  iu → *yü", "Train +3.15 (11e, 0a)", "Blind +2.96", "FRONT /ü/", False, False),
        ("\U00018B1D", "#021  mo → *mö", "Train +2.94 (27e, 1a)", "Blind +2.73 (mör)", "FRONT /ö/", False, False),
        ("\U00018C17", "#224  mu → *mü", "Train +2.85 (8e, 0a)", "Blind +2.73", "FRONT /ü/", False, False),
        ("\U00018BC6", "#319  go → *gö", "Train +2.54 (18e, 1a)", "Blind +1.11 (ger)", "FRONT /ö/", False, False),
        ("\U00018C86", "#372  u → *ü", "Train +1.37 (28e, 7a)", "Blind +0.78", "MINIMAL PAIR (FRONT)", True, True),
    ]
    cw, ch_h, cgap, sx = 240, 184, 15, 64
    for i, (ch, t, s1, s2, tag, tint, rub) in enumerate(front_ou):
        draw_cell(sx + i * (cw + cgap), b1_y + 100, cw, ch_h, ch, t, s1, s2, tag=tag, tint=tint, rubric=rub)

    draw.text((64, b1_y + 298), "(b) Confirmed Back-Rounded (/o, u, ʊ/) — co-occur with back ‘a’ stems and suffixes across train and blind holdout:", font=f_ser(15, bold=True), fill=INK)
    back_ou = [
        ("\U00018CB0", "#149  ju (back)", "Train −2.13 (3e, 30a)", "Blind −2.55", "BACK /u/", False, False),
        ("\U00018BF6", "#186  o (Ōtake oo)", "Train −1.39 (9e, 39a)", "Blind −2.17", "BACK /o/", False, False),
        ("\U00018C3B", "#249  du (back)", "Train −1.44 (1e, 6a)", "Blind −2.18", "BACK /u/", False, False),
        ("\U00018B84", "#118  qu (uvular)", "Train −2.69 (0e, 7a)", "Blind −0.48", "BACK /u/", False, False),
        ("\U00018CB2", "#151  hu (back)", "Train −0.98 (28e, 78a)", "Blind −1.02", "BACK /u/", False, False),
        ("\U00018C75", "#355  ordu (camp)", "Train −2.69 (0e, 7a)", "MMo. ordo", "BACK /o, u/", False, False),
        ("\U00018C2B", "#245  u (Ōtake ʊʊ)", "Train −1.71 (1e, 8a)", "Blind −2.18", "MINIMAL PAIR (BACK)", True, True),
    ]
    for i, (ch, t, s1, s2, tag, tint, rub) in enumerate(back_ou):
        draw_cell(sx + i * (cw + cgap), b1_y + 324, cw, ch_h, ch, t, s1, s2, tag=tag, tint=tint, rubric=rub)

    # ---------------- BAND 2 ----------------
    b2_y = 674
    draw_section_rule(
        draw, W, b2_y,
        "2.  Unsupervised Grammatical Suffix Discovery — Top-8 Para-Mongolic Suffixes  [exp01]",
        "Identified with zero Kane labels via block-final rate and asymmetric stem entropy (H_L − H_R); Top-10 precision = 10/10 (100%).",
    )
    suffs = [
        ("\U00018C66", "-er  (U+18C66)", "Instrumental", "final 92% · n = 195"),
        ("\U00018CA6", "-en  (U+18CA6)", "Genitive (front)", "final 89% · n = 203"),
        ("\U00018C0D", "-de  (U+18C0D)", "Dative-Locative", "final 82% · n = 100"),
        ("\U00018C78", "-en₂ (U+18C78)", "Genitive (front)", "final 88% · n = 93"),
        ("\U00018C64", "-i   (U+18C64)", "Acc. / Genitive", "final 71% · n = 236"),
        ("\U00018CD5", "-un  (U+18CD5)", "Genitive (back)", "final 95% · n = 62"),
        ("\U00018B62", "-ii  (U+18B62)", "Adj. / Nominal", "final 81% · n = 62"),
        ("\U00018BE8", "-ud  (U+18BE8)", "Plural (-ud)", "final 80% · n = 20"),
    ]
    sw, sh, sgap = 208, 178, 15
    for i, (ch, t, s1, s2) in enumerate(suffs):
        draw_cell(sx + i * (sw + sgap), b2_y + 76, sw, sh, ch, t, s1, s2)

    # ---------------- BAND 3 ----------------
    b3_y = 954
    draw_section_rule(
        draw, W, b3_y,
        "3.  Blind-Validated Unread Logograms, Lexical Roots & Feature-Constrained Phonograms  [exp05–exp07]",
        "8/9 (88.9%) pre-registered unread logograms passed strict blind validation on unseen epitaphs (p_init = 1.000); U+18CD1 resolved as ligature #380.",
    )
    row1 = [
        ("\U00018CA7", "U+18CA7 (#141)", "CONFIRMED: SEVEN", "Positive control (n = 9)", "BLIND LOGOGRAM [PASS]", True, False),
        ("\U00018C5D", "U+18C5D (#336)", "9/9 standalone particle", "Langjun L2 (≠ giu)", "BLIND LOGOGRAM [PASS]", False, False),
        ("\U00018C1B", "U+18C1B (#227)", "Langjun L3 root (n = 16)", "Governs k.em & caus.", "LEXICAL ROOT (n = 16)", False, False),
        ("\U00018C52", "U+18C52 (#326)", "Causative verb root", "6/9 take -l.ha- (n = 9)", "BLIND LOGOGRAM [PASS]", False, False),
        ("\U00018BB4", "U+18BB4 (#306)", "Front status root", "3/3 X-s-ii + ku.u.un", "BLIND LOGOGRAM [PASS]", False, False),
        ("\U00018B9C", "U+18B9C (#284)", "Calendar comp. X-zu", "3/6 before DAY.i ui", "BLIND LOGOGRAM [PASS]", False, False),
        ("\U00018CD1", "U+18CD1 (#277)", "Ligature #380 qudug", "10/10 after U+18C5B", "SOLVED (NOT ‘ra’)", True, True),
    ]
    for i, (ch, t, s1, s2, tag, tint, rub) in enumerate(row1):
        draw_cell(sx + i * (cw + cgap), b3_y + 76, cw, 184, ch, t, s1, s2, tag=tag, tint=tint, rubric=rub)

    draw.text((64, b3_y + 274), "Feature-constrained phonograms and refuted prior proposals (exp05–exp07):", font=f_ser(15, bold=True), fill=INK)
    row2 = [
        ("\U00018B50", "U+18B50 (#063)", "Back V/VC phonogram", "Blind n = 7 (‘bai’ falsif.)", "BLIND FEATURES [PASS]", False, False),
        ("\U00018C20", "U+18C20 (#232)", "Back CV phonogram", "Takes -un (‘qid’ falsif.)", "BLIND FEATURES [PASS]", False, False),
        ("\U00018B47", "U+18B47 (#055)", "Front ‘e’ phonogram", "Blind s-?-ei-en (not ho)", "DIR. VOWEL = e [PASS]", False, False),
        ("\U00018C70", "U+18C70 (#350)", "Dir. vowel ‘o’ (0.74)", "Alternates w/ t in mo.t", "PROV. ALLOGRAPH", False, False),
        ("\U00018BC4", "U+18BC4 (#318)", "Front ‘e’ CV (0.66)", "Top-2: de / ke (n = 3)", "FEATURE CONSTR.", False, False),
        ("\U00018BC2", "U+18BC2 (#316)", "Standalone logogram", "Refutes Frostbyrne ‘ho’", "BLIND LOGOGRAM [PASS]", False, False),
        ("\U00018B9F", "U+18B9F (#287)", "6/6 block-initial root", "Refutes Frostbyrne ‘a’", "BLIND LOGOGRAM [PASS]", False, False),
    ]
    for i, (ch, t, s1, s2, tag, tint, rub) in enumerate(row2):
        draw_cell(sx + i * (cw + cgap), b3_y + 300, cw, 184, ch, t, s1, s2, tag=tag, tint=tint, rubric=rub)

    # Bottom monograph rule & source line
    draw.line((64, H - 56, W - 64, H - 56), fill=RULE, width=1)
    center_text(draw, W / 2, H - 40, "Khitan Small Script Computational Decipherment Lab  ·  Blind Protocol: 5 train inscriptions → 3 locked epitaphs + Ōtake (2017) external check  ·  src/render_visual_guides.py", f_ser(14, italic=True), LIGHT)

    out = ASSETS / "khitan_glyph_atlas_discoveries.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_primer_plate()
    build_atlas_plate()
