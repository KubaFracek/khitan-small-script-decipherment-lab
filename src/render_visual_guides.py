"""Render museum-grade, layperson-friendly visual guides with authentic Khitan Small Script glyphs
using BabelStone KhitanSmallLinear.ttf (no tofu boxes on GitHub or systems lacking KSS fonts).

Generates:
  1. assets/khitan_script_primer_blocks.png
     - Visual primer showing how Khitan Small Script word blocks stack (L->R, T->B),
       a real 1134 CE bilingual phrase (Langjun Xingji), an unseen blind-holdout title
       (Empress Xuanyi 1101 CE), the Vowel-Overlapping spelling rule, and the U+18CD1
       ZWJ-ligature proof (Xiao Hudujin 萧胡睹堇).
  2. assets/khitan_glyph_atlas_discoveries.png
     - Visual glyph atlas of our main exp01-exp07 discoveries: blind-separated /ö,ü/ vs /o,u/
       minimal pairs inside Kane (2009), unsupervised Top-8 Para-Mongolic suffixes, and
       blind-validated unread logograms & roots.
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
KSS_FONT_PATH = ASSETS / "fonts" / "KhitanSmallLinear.ttf"

# Windows / fallback sans & CJK fonts
SANS_REG = "C:/Windows/Fonts/segoeui.ttf"
SANS_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
CJK_REG = "C:/Windows/Fonts/msyh.ttc"
CJK_BOLD = "C:/Windows/Fonts/msyhbd.ttc"


def f_kss(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(KSS_FONT_PATH), size)


def f_sans(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(SANS_BOLD if bold else SANS_REG, size)


def f_cjk(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(CJK_BOLD if bold else CJK_REG, size)


def rounded_box(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], fill, outline=None, radius=14, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill="#111827"):
    bb = draw.textbbox((0, 0), text, font=font)
    w = bb[2] - bb[0]
    draw.text((cx - w / 2 - bb[0], y - bb[1]), text, font=font, fill=fill)


def draw_kss_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, ch: str, size: int, fill="#111827"):
    font = f_kss(size)
    bb = draw.textbbox((0, 0), ch, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - w / 2 - bb[0], cy - h / 2 - bb[1]), ch, font=font, fill=fill)


def draw_stacked_block(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    chars: list[str],
    fill="#FFFFFF",
    outline="#CBD5E1",
    glyph_color="#0F172A",
    show_order: bool = False,
):
    """Draw an authentic Khitan Small Script stacked word block (left-to-right, top-to-bottom)."""
    rounded_box(draw, (x, y, x + w, y + h), fill=fill, outline=outline, radius=12, width=2)
    n = len(chars)
    cx = x + w / 2
    cy = y + h / 2
    f_num = f_sans(13, bold=True)

    if n == 1:
        draw_kss_glyph(draw, cx, cy, chars[0], min(w, h) - 24, fill=glyph_color)
        if show_order:
            draw.ellipse((x + 6, y + 6, x + 24, y + 24), fill="#0EA5E9")
            center_text(draw, x + 15, y + 7, "1", f_num, fill="white")
    elif n == 2:
        gsize = int(min(w * 0.44, h * 0.56))
        pos = [(x + w * 0.28, cy), (x + w * 0.72, cy)]
        for i, (px, py) in enumerate(pos):
            draw_kss_glyph(draw, px, py, chars[i], gsize, fill=glyph_color)
            if show_order:
                draw.ellipse((px - 24, py - gsize * 0.58, px - 6, py - gsize * 0.58 + 18), fill="#0EA5E9")
                center_text(draw, px - 15, py - gsize * 0.58 + 1, str(i + 1), f_num, fill="white")
    elif n == 3:
        gsize = int(min(w * 0.40, h * 0.39))
        pos = [(x + w * 0.29, y + h * 0.30), (x + w * 0.71, y + h * 0.30), (cx, y + h * 0.73)]
        for i, (px, py) in enumerate(pos):
            draw_kss_glyph(draw, px, py, chars[i], gsize, fill=glyph_color)
            if show_order:
                bx, by = px - gsize * 0.58, py - gsize * 0.55
                draw.ellipse((bx, by, bx + 18, by + 18), fill="#0EA5E9")
                center_text(draw, bx + 9, by + 1, str(i + 1), f_num, fill="white")
    elif n == 4:
        gsize = int(min(w * 0.38, h * 0.38))
        pos = [
            (x + w * 0.29, y + h * 0.30), (x + w * 0.71, y + h * 0.30),
            (x + w * 0.29, y + h * 0.72), (x + w * 0.71, y + h * 0.72),
        ]
        for i, (px, py) in enumerate(pos):
            draw_kss_glyph(draw, px, py, chars[i], gsize, fill=glyph_color)
            if show_order:
                bx, by = px - gsize * 0.56, py - gsize * 0.52
                draw.ellipse((bx, by, bx + 18, by + 18), fill="#0EA5E9")
                center_text(draw, bx + 9, by + 1, str(i + 1), f_num, fill="white")
    else:
        # 5-6 glyphs in 2 columns x 3 rows
        rows = (n + 1) // 2
        gsize = int(min(w * 0.34, (h * 0.85) / rows))
        for i, ch in enumerate(chars):
            r, c = divmod(i, 2)
            px = cx if (i == n - 1 and n % 2 == 1) else (x + w * (0.29 if c == 0 else 0.71))
            py = y + h * ((r + 0.55) / rows)
            draw_kss_glyph(draw, px, py, ch, gsize, fill=glyph_color)


# ===========================================================================
# PLATE 1: Layperson Visual Primer — How Khitan Small Script Works
# ===========================================================================
def build_primer_plate() -> None:
    W, H = 1900, 1480
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Top banner
    draw.rectangle((0, 0, W, 118), fill="#0F172A")
    center_text(draw, W / 2, 20, "HOW KHITAN SMALL SCRIPT WORKS — A VISUAL PRIMER", f_sans(34, True), fill="#FFFFFF")
    center_text(
        draw, W / 2, 70,
        "Liao & Jin Dynasties (925–1234 CE)  •  Para-Mongolic Language  •  Real Unicode Glyphs Rendered with BabelStone Khitan Small Script Font",
        f_sans(19, False), fill="#CBD5E1",
    )

    # ---------------- SECTION 1: How a Word Block Is Built ----------------
    s1_y = 142
    rounded_box(draw, (36, s1_y, W - 36, s1_y + 324), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s1_y, 50, s1_y + 324), fill="#0284C7")
    draw.text((70, s1_y + 16), "1. BLOCK ARCHITECTURE: Logograms (1 sign = 1 whole word) vs. Stacked Phonetic Blocks (2–7 signs read Left→Right, Top→Bottom)", font=f_sans(21, True), fill="#0F172A")

    # Example 1A: Logograms
    ex_y = s1_y + 60
    rounded_box(draw, (70, ex_y, 520, ex_y + 240), fill="#F0F9FF", outline="#BAE6FD", radius=14, width=2)
    center_text(draw, 295, ex_y + 12, "A. Single-Sign Logograms (1 glyph = 1 concept)", f_sans(16, True), fill="#0369A1")
    draw_stacked_block(draw, 108, ex_y + 48, 110, 110, ["\U00018C87"], fill="#FFFFFF", outline="#0284C7", show_order=False)
    center_text(draw, 163, ex_y + 170, "GREAT (大)", f_cjk(16, True), fill="#0F172A")
    center_text(draw, 163, ex_y + 198, "U+18C87 • standalone", f_sans(13), fill="#475569")

    draw_stacked_block(draw, 244, ex_y + 48, 110, 110, ["\U00018B9D"], fill="#FFFFFF", outline="#0284C7", show_order=False)
    center_text(draw, 299, ex_y + 170, "GOLD / JIN (金)", f_cjk(16, True), fill="#0F172A")
    center_text(draw, 299, ex_y + 198, "U+18B9D • standalone", f_sans(13), fill="#475569")

    draw_stacked_block(draw, 380, ex_y + 48, 110, 110, ["\U00018CA7"], fill="#FEF3C7", outline="#D97706", show_order=False)
    center_text(draw, 435, ex_y + 170, "SEVEN (七)", f_cjk(16, True), fill="#92400E")
    center_text(draw, 435, ex_y + 198, "U+18CA7 • blind hit", f_sans(13), fill="#92400E")

    # Example 1B: 3-glyph Phonetic Block with Reading Order + Vowel Overlap
    rounded_box(draw, (548, ex_y, 1215, ex_y + 240), fill="#F0FDF4", outline="#BBF7D0", radius=14, width=2)
    center_text(draw, 881, ex_y + 12, "B. 3-Glyph Stacked Phonetic Block:  qa + ha + an  =  Qaghan ('Emperor')", f_sans(16, True), fill="#166534")
    draw_stacked_block(draw, 580, ex_y + 46, 150, 154, ["\U00018B45", "\U00018B42", "\U00018B10"], fill="#FFFFFF", outline="#16A34A", show_order=True)
    center_text(draw, 770, ex_y + 106, "=", f_sans(36, True), fill="#166534")
    # Linear unpacked cards
    unpacked = [("\U00018B45", "1. qa", "CV (a)"), ("\U00018B42", "2. ha", "CV (a)"), ("\U00018B10", "3. an", "VC (a)")]
    for i, (ch, rd, sh) in enumerate(unpacked):
        ux = 808 + i * 130
        rounded_box(draw, (ux, ex_y + 48, ux + 108, ex_y + 188), fill="#DCFCE7" if i > 0 else "#FFFFFF", outline="#16A34A" if i > 0 else "#86EFAC", radius=10, width=2)
        draw_kss_glyph(draw, ux + 54, ex_y + 92, ch, 58)
        center_text(draw, ux + 54, ex_y + 132, rd, f_sans(16, True), fill="#0F172A")
        center_text(draw, ux + 54, ex_y + 158, sh, f_sans(13), fill="#15803D")
        if i < 2:
            center_text(draw, ux + 119, ex_y + 92, "+", f_sans(22, True), fill="#16A34A")
    center_text(draw, 995, ex_y + 204, "Notice Vowel-Overlapping (exp07):  ha (CV) → an (VC) share exact vowel 'a'!", f_sans(13, True), fill="#166534")

    # Example 1C: 4-glyph Unread Verbal Root Block (U+18C52)
    rounded_box(draw, (1242, ex_y, W - 64, ex_y + 240), fill="#FFF7ED", outline="#FED7AA", radius=14, width=2)
    center_text(draw, 1540, ex_y + 12, "C. 4-Glyph Inflected Block:  [?] + l + ha + ai  (Causative Verb)", f_sans(16, True), fill="#9A3412")
    draw_stacked_block(draw, 1270, ex_y + 46, 146, 154, ["\U00018C52", "\U00018C44", "\U00018B42", "\U00018C90"], fill="#FFFFFF", outline="#EA580C", show_order=True)
    center_text(draw, 1450, ex_y + 106, "=", f_sans(34, True), fill="#9A3412")
    u4 = [("\U00018C52", "1. [?]", "unread root"), ("\U00018C44", "2. -l-", "causative"), ("\U00018B42", "3. -ha-", "causative"), ("\U00018C90", "4. -ai", "past")]
    for i, (ch, rd, sh) in enumerate(u4):
        ux = 1482 + i * 88
        col = "#FEF3C7" if i == 0 else "#FFFFFF"
        rounded_box(draw, (ux, ex_y + 52, ux + 78, ex_y + 186), fill=col, outline="#FDBA74", radius=8, width=2)
        draw_kss_glyph(draw, ux + 39, ex_y + 92, ch, 46, fill="#9A3412" if i == 0 else "#0F172A")
        center_text(draw, ux + 39, ex_y + 130, rd, f_sans(14, True), fill="#0F172A")
        center_text(draw, ux + 39, ex_y + 154, sh, f_sans(11), fill="#9A3412")
    center_text(draw, 1650, ex_y + 204, "Blind-validated in Empress Xuanyi (exp06): U+18C52 is a verbal root!", f_sans(12, True), fill="#9A3412")

    # ---------------- SECTION 2: Real 1134 CE Bilingual Inscription ----------------
    s2_y = 488
    rounded_box(draw, (36, s2_y, W - 36, s2_y + 300), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s2_y, 50, s2_y + 300), fill="#0D9488")
    draw.text((70, s2_y + 16), "2. REAL BILINGUAL INSCRIPTION — Opening of the 1134 CE Langjun Xingji Stele (大金皇弟都統經略郎君行記)", font=f_cjk(21, True), fill="#0F172A")
    draw.text((70, s2_y + 48), "Actual stacked word blocks from Line 1 alongside Kane (2009) readings, English meaning, and parallel Classical Chinese carved on the same stone:", font=f_sans(15), fill="#475569")

    langjun_blocks = [
        (["\U00018C87"], "GREAT", "大", "Great", "Logogram"),
        (["\U00018B9D"], "GOLD / JIN", "金", "Jin (Dynasty)", "Logogram"),
        (["\U00018C5A", "\U00018B92", "\U00018CA6"], "g.ur.en", "(國)", "State / Realm", "MMo. gürün"),
        (["\U00018B45", "\U00018B42", "\U00018B10"], "qa.ha.an", "皇", "Emperor (Qaghan)", "MMo. qa'an"),
        (["\U00018B89"], "deu", "弟", "Younger Brother", "MMo. de'ü"),
        (["\U00018B1E", "\U00018C5E"], "cau.j", "都統", "Military Commander", "Title"),
        (["\U00018B13", "\U00018C2B"], "hur.u", "經略", "Pacifier / Marshal", "Title"),
    ]
    bw, bh = 152, 132
    gap = 104
    start_x = 86
    by = s2_y + 82
    for idx, (chs, rd, zh, en, note) in enumerate(langjun_blocks):
        bx = start_x + idx * (bw + gap)
        draw_stacked_block(draw, bx, by, bw, bh, chs, fill="#F8FAFC", outline="#0D9488")
        center_text(draw, bx + bw / 2, by + bh + 8, f"{rd}   ({zh})", f_cjk(16, True), fill="#0F172A")
        center_text(draw, bx + bw / 2, by + bh + 34, en, f_sans(14, True), fill="#0F766E")
        center_text(draw, bx + bw / 2, by + bh + 56, note, f_sans(12), fill="#64748B")
        if idx < len(langjun_blocks) - 1:
            center_text(draw, bx + bw + gap / 2, by + bh / 2 - 12, "→", f_sans(28, True), fill="#94A3B8")

    # ---------------- SECTION 3: Unseen Blind-Holdout Epitaph (Empress Xuanyi 1101) ----------------
    s3_y = 810
    rounded_box(draw, (36, s3_y, W - 36, s3_y + 286), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s3_y, 50, s3_y + 286), fill="#7C3AED")
    draw.text((70, s3_y + 16), "3. UNSEEN BLIND-HOLDOUT EPITAPH — Opening Title of Empress Xuanyi's Elegy (1101 CE, Locked Until exp06)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s3_y + 48), "Notice how Khitan Small Script transcribes Chinese imperial titles syllable-by-syllable (1 Chinese character = 1 Khitan word block, proven in exp03):", font=f_sans(15), fill="#475569")

    xuanyi_blocks = [
        (["\U00018C37", "\U00018B68", "\U00018BD0"], "s.y.üan", "宣", "Xuān- (loan)"),
        (["\U00018C64", "\U00018C64"], "i.i", "懿", "-yì (Empress name)"),
        (["\U00018C57", "\U00018C6E"], "neu.e", "皇后?", "Empress / Noble"),
        (["\U00018B1D", "\U00018C2D"], "mö.n", "native", "(*mö from exp07!)"),
        (["\U00018C5A", "\U00018CA6", "\U00018CAB"], "g.en.un", "native", "Genitive (-un)"),
        (["\U00018CBD", "\U00018C04"], "c.ae", "冊", "Elegy / Tablet"),
        (["\U00018B58", "\U00018CD5"], "w.un", "文", "Text / Inscription"),
    ]
    by3 = s3_y + 82
    for idx, (chs, rd, zh, en) in enumerate(xuanyi_blocks):
        bx = start_x + idx * (bw + gap)
        draw_stacked_block(draw, bx, by3, bw, 126, chs, fill="#FAF5FF", outline="#8B5CF6")
        center_text(draw, bx + bw / 2, by3 + 134, f"{rd}   ({zh})", f_cjk(16, True), fill="#0F172A")
        center_text(draw, bx + bw / 2, by3 + 160, en, f_sans(13, True), fill="#6D28D9")

    # ---------------- SECTION 4: The U+18CD1 Ligature Mystery Solved (Visual Proof) ----------------
    s4_y = 1118
    rounded_box(draw, (36, s4_y, W - 36, s4_y + 324), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s4_y, 50, s4_y + 324), fill="#DC2626")
    draw.text((70, s4_y + 16), "4. CASE STUDY SOLVED IN EXP07 — Why U+18CD1 Fooled Automated Solvers Into Predicting 'ra' (ZWJ-Stripping Artifact)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s4_y + 48), "In 10/10 occurrences, 'unread' U+18CD1 (#277) is actually the right half of Kane's compound ligature #380 (qudug 'blessing'), proven by the 1091 CE bilingual name Xiao Hudujin:", font=f_sans(15), fill="#475569")

    cy4 = s4_y + 90
    # Left box: Broken Unicode sequence
    rounded_box(draw, (70, cy4, 710, cy4 + 206), fill="#FEF2F2", outline="#FCA5A5", radius=14, width=2)
    center_text(draw, 390, cy4 + 10, "WHAT WIKISOURCE / FROSTBYRNE (2026) SEE (ZWJ Stripped)", f_sans(15, True), fill="#991B1B")
    draw_stacked_block(draw, 108, cy4 + 44, 118, 106, ["\U00018C5B"], fill="#FFFFFF", outline="#EF4444")
    center_text(draw, 167, cy4 + 158, "U+18C5B (#335 'ia')", f_sans(13, True), fill="#0F172A")
    center_text(draw, 252, cy4 + 86, "+", f_sans(30, True), fill="#991B1B")
    draw_stacked_block(draw, 280, cy4 + 44, 118, 106, ["\U00018CD1"], fill="#FEE2E2", outline="#DC2626")
    center_text(draw, 339, cy4 + 158, "U+18CD1 (#277 '?')", f_sans(13, True), fill="#991B1B")
    center_text(draw, 434, cy4 + 86, "→", f_sans(32, True), fill="#DC2626")
    rounded_box(draw, (466, cy4 + 48, 686, cy4 + 168), fill="#FFFFFF", outline="#DC2626", radius=10, width=2)
    center_text(draw, 576, cy4 + 62, "FALSE READING:", f_sans(14, True), fill="#DC2626")
    center_text(draw, 576, cy4 + 88, "ia + [ra] = 'iara'", f_sans(18, True), fill="#991B1B")
    center_text(draw, 576, cy4 + 120, "(spurious match to", f_sans(13), fill="#475569")
    center_text(draw, 576, cy4 + 140, "Mongolic yar_a 'ulcer'!)", f_sans(13), fill="#475569")

    # Right box: True Epigraphic Resolution
    rounded_box(draw, (746, cy4, W - 64, cy4 + 206), fill="#ECFDF5", outline="#6EE7B7", radius=14, width=2)
    center_text(draw, 1290, cy4 + 10, "TRUE EPIGRAPHIC REALITY (Kane #380 Ligature + Bilingual Name 萧胡睹堇 = Xiao Hudujin, 1091 CE)", f_cjk(15, True), fill="#065F46")
    # Stacked ligature block 𘱛𘳑𘰕
    draw_stacked_block(draw, 782, cy4 + 42, 146, 134, ["\U00018C5B", "\U00018CD1", "\U00018C15"], fill="#FFFFFF", outline="#059669")
    center_text(draw, 855, cy4 + 180, "Epitaph block (3×)", f_sans(12, True), fill="#065F46")
    center_text(draw, 958, cy4 + 98, "=", f_sans(32, True), fill="#059669")

    # Ligature box (U+18C5B + ZWJ + U+18CD1)
    rounded_box(draw, (992, cy4 + 46, 1266, cy4 + 174), fill="#D1FAE5", outline="#059669", radius=12, width=2)
    draw_kss_glyph(draw, 1068, cy4 + 94, "\U00018C5B", 58, fill="#064E3B")
    center_text(draw, 1129, cy4 + 80, "+", f_sans(22, True), fill="#059669")
    draw_kss_glyph(draw, 1190, cy4 + 94, "\U00018CD1", 58, fill="#064E3B")
    center_text(draw, 1129, cy4 + 132, "Ligature #380 = qudug", f_sans(15, True), fill="#064E3B")
    center_text(draw, 1129, cy4 + 152, "('blessing', MMo. qutuq)", f_sans(12), fill="#047857")

    center_text(draw, 1292, cy4 + 98, "+", f_sans(28, True), fill="#059669")
    rounded_box(draw, (1318, cy4 + 46, 1430, cy4 + 174), fill="#FFFFFF", outline="#059669", radius=12, width=2)
    draw_kss_glyph(draw, 1374, cy4 + 94, "\U00018C15", 58)
    center_text(draw, 1374, cy4 + 132, "-in / -n", f_sans(15, True), fill="#0F172A")
    center_text(draw, 1374, cy4 + 152, "U+18C15", f_sans(12), fill="#475569")

    center_text(draw, 1460, cy4 + 98, "=", f_sans(32, True), fill="#059669")
    rounded_box(draw, (1490, cy4 + 46, W - 88, cy4 + 174), fill="#FFFFFF", outline="#059669", radius=12, width=2)
    center_text(draw, 1650, cy4 + 58, "qudug-in  =  Hudujin", f_sans(19, True), fill="#065F46")
    center_text(draw, 1650, cy4 + 92, "Chinese: 萧胡睹堇", f_cjk(22, True), fill="#0F172A")
    center_text(draw, 1650, cy4 + 130, "Middle Chinese *hu-tu-kin", f_sans(14), fill="#334155")
    center_text(draw, 1650, cy4 + 150, "10/10 corpus hits confirmed!", f_sans(13, True), fill="#059669")

    out = ASSETS / "khitan_script_primer_blocks.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


# ===========================================================================
# PLATE 2: Visual Glyph Atlas of Key Decipherment Discoveries (exp01-exp07)
# ===========================================================================
def build_atlas_plate() -> None:
    W, H = 1900, 1560
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Banner
    draw.rectangle((0, 0, W, 114), fill="#0F172A")
    center_text(draw, W / 2, 18, "VISUAL GLYPH ATLAS OF KEY DECIPHERMENT DISCOVERIES (EXP01–EXP07)", f_sans(33, True), fill="#FFFFFF")
    center_text(
        draw, W / 2, 68,
        "Every Key Sign Analyzed in This Study Rendered in Authentic Khitan Small Script Typography (No Missing-Font Boxes)",
        f_sans(18), fill="#CBD5E1",
    )

    def draw_glyph_card(x: int, y: int, w: int, h: int, ch: str, title: str, sub1: str, sub2: str, bg="#FFFFFF", border="#CBD5E1", title_col="#0F172A", badge=None, badge_col="#0284C7"):
        rounded_box(draw, (x, y, x + w, y + h), fill=bg, outline=border, radius=12, width=2)
        if badge:
            rounded_box(draw, (x + 8, y + 8, x + w - 8, y + 30), fill=badge_col, outline=None, radius=6, width=0)
            center_text(draw, x + w / 2, y + 11, badge, f_sans(12, True), fill="#FFFFFF")
            draw_kss_glyph(draw, x + w / 2, y + 73, ch, 58, fill="#0F172A")
            ty = y + 113
        else:
            draw_kss_glyph(draw, x + w / 2, y + 58, ch, 66, fill="#0F172A")
            ty = y + 106
        center_text(draw, x + w / 2, ty, title, f_sans(16, True), fill=title_col)
        center_text(draw, x + w / 2, ty + 23, sub1, f_sans(13), fill="#334155")
        center_text(draw, x + w / 2, ty + 43, sub2, f_sans(12), fill="#475569")

    # ---------------- BAND 1: Blind /ö, ü/ vs /o, u/ Split inside Kane (2009) (exp07) ----------------
    b1_y = 136
    rounded_box(draw, (36, b1_y, W - 36, b1_y + 522), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b1_y, 50, b1_y + 522), fill="#0D9488")
    draw.text((70, b1_y + 14), "BAND 1 (EXP07): Blind Discovery of Front-Rounded (/ö, ü/) vs. Back-Rounded (/o, u/) Inside Kane (2009)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b1_y + 44), "Trained strictly on explore_train, replicated on 3 unseen epitaphs at Spearman ρ = 0.854 (p = 0.001, 90.5% sign agreement) & vs. Ōtake (2017) at AUC = 0.857 (p = 0.008):", font=f_sans(15), fill="#475569")

    # Row 1A: Front-Rounded (/ö, ü/)
    draw.text((70, b1_y + 76), "RECLASSIFIED FRONT-ROUNDED (/ö, ü/) — co-occur with front 'e' stems/suffixes in BOTH train & blind epitaphs:", font=f_sans(15, True), fill="#0F766E")
    front_ou = [
        ("\U00018B71", "#089  zu → *zü", "Train +4.34 (37e,0a)", "Blind +2.96", "FRONT /ü, ö/"),
        ("\U00018B54", "#066  tu → *tü", "Train +3.38 (14e,0a)", "Blind +1.11", "FRONT /ü, ö/"),
        ("\U00018B1B", "#019  iu → *yü", "Train +3.15 (11e,0a)", "Blind +2.96", "FRONT /ü/"),
        ("\U00018B1D", "#021  mo → *mö", "Train +2.94 (27e,1a)", "Blind +2.73 (mör)", "FRONT /ö/"),
        ("\U00018C17", "#224  mu → *mü", "Train +2.85 (8e,0a)", "Blind +2.73", "FRONT /ü/"),
        ("\U00018BC6", "#319  go → *gö", "Train +2.54 (18e,1a)", "Blind +1.11 (ger)", "FRONT /ö/"),
        ("\U00018C86", "#372  u → *ü", "Train +1.37 (28e,7a)", "Blind +0.78", "MINIMAL PAIR (FRONT)"),
    ]
    cw, ch_h = 236, 184
    cgap = 20
    sx = 70
    for i, (ch, t, s1, s2, bdg) in enumerate(front_ou):
        col_b = "#0F766E" if "PAIR" not in bdg else "#7C3AED"
        bg_c = "#F0FDFA" if "PAIR" not in bdg else "#F5F3FF"
        draw_glyph_card(sx + i * (cw + cgap), b1_y + 104, cw, ch_h, ch, t, s1, s2, bg=bg_c, border=col_b, title_col="#0F766E" if "PAIR" not in bdg else "#5B21B6", badge=bdg, badge_col=col_b)

    # Row 1B: Back-Rounded (/o, u, ʊ/)
    draw.text((70, b1_y + 302), "CONFIRMED TRUE BACK-ROUNDED (/o, u, ʊ/) — co-occur with back 'a' stems/suffixes in BOTH train & blind epitaphs:", font=f_sans(15, True), fill="#B91C1C")
    back_ou = [
        ("\U00018CB0", "#149  ju (back)", "Train -2.13 (3e,30a)", "Blind -2.55", "BACK /u/"),
        ("\U00018BF6", "#186  o (Ōtake oo)", "Train -1.39 (9e,39a)", "Blind -2.17", "BACK /o/"),
        ("\U00018C3B", "#249  du (back)", "Train -1.44 (1e,6a)", "Blind -2.18", "BACK /u/"),
        ("\U00018B84", "#118  qu (uvular)", "Train -2.69 (0e,7a)", "Blind -0.48", "BACK /u/"),
        ("\U00018CB2", "#151  hu (back)", "Train -0.98 (28e,78a)", "Blind -1.02", "BACK /u/"),
        ("\U00018C75", "#355  ordu (camp)", "Train -2.69 (0e,7a)", "MMo. ordo", "BACK /o, u/"),
        ("\U00018C2B", "#245  u (Ōtake ʊʊ)", "Train -1.71 (1e,8a)", "Blind -2.18", "MINIMAL PAIR (BACK)"),
    ]
    for i, (ch, t, s1, s2, bdg) in enumerate(back_ou):
        col_b = "#DC2626" if "PAIR" not in bdg else "#7C3AED"
        bg_c = "#FEF2F2" if "PAIR" not in bdg else "#F5F3FF"
        draw_glyph_card(sx + i * (cw + cgap), b1_y + 328, cw, ch_h, ch, t, s1, s2, bg=bg_c, border=col_b, title_col="#991B1B" if "PAIR" not in bdg else "#5B21B6", badge=bdg, badge_col=col_b)

    # ---------------- BAND 2: Unsupervised Top-8 Grammatical Suffixes (exp01) ----------------
    b2_y = 678
    rounded_box(draw, (36, b2_y, W - 36, b2_y + 276), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b2_y, 50, b2_y + 276), fill="#0284C7")
    draw.text((70, b2_y + 14), "BAND 2 (EXP01): Unsupervised Suffix Discovery — Top-8 Grammatical Suffixes (10/10 = 100% Precision at Top-10)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b2_y + 44), "Discovered automatically with zero Kane labels via block-final frequency and asymmetric stem entropy (H_L - H_R):", font=f_sans(15), fill="#475569")

    suffs = [
        ("\U00018C66", "-er  (U+18C66)", "Instrumental", "final 92% · n=195"),
        ("\U00018CA6", "-en  (U+18CA6)", "Genitive (front)", "final 89% · n=203"),
        ("\U00018C0D", "-de  (U+18C0D)", "Dative-Locative", "final 82% · n=100"),
        ("\U00018C78", "-en₂ (U+18C78)", "Genitive (front)", "final 88% · n=93"),
        ("\U00018C64", "-i   (U+18C64)", "Acc / Genitive", "final 71% · n=236"),
        ("\U00018CD5", "-un  (U+18CD5)", "Genitive (back)", "final 95% · n=62"),
        ("\U00018B62", "-ii  (U+18B62)", "Adj / Nominal", "final 81% · n=62"),
        ("\U00018BE8", "-ud  (U+18BE8)", "Plural (-ud)", "final 80% · n=20"),
    ]
    sw, sh = 204, 178
    sgap = 20
    for i, (ch, t, s1, s2) in enumerate(suffs):
        draw_glyph_card(sx + i * (sw + sgap), b2_y + 78, sw, sh, ch, t, s1, s2, bg="#F0F9FF", border="#38BDF8", title_col="#0369A1")

    # ---------------- BAND 3: Blind-Validated Unread Logograms, Roots & Epigraphic Solutions (exp06-07) ----------------
    b3_y = 974
    rounded_box(draw, (36, b3_y, W - 36, b3_y + 520), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b3_y, 50, b3_y + 520), fill="#D97706")
    draw.text((70, b3_y + 14), "BAND 3 (EXP06–EXP07): Blind-Validated Unread Logograms, Lexical Roots & Feature-Constrained Phonograms", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b3_y + 44), "8/9 (88.9%) pre-registered unread logograms passed strict blind validation on unseen epitaphs (p_init = 1.000); U+18CD1 resolved as ligature #380:", font=f_sans(15), fill="#475569")

    unread_row1 = [
        ("\U00018CA7", "U+18CA7 (#141)", "CONFIRMED: SEVEN", "Positive control (n=9)", "BLIND LOGOGRAM [PASS]", "#059669"),
        ("\U00018C5D", "U+18C5D (#336)", "9/9 standalone particle", "Langjun L2 ~ giu", "BLIND LOGOGRAM [PASS]", "#059669"),
        ("\U00018C1B", "U+18C1B (#227)", "Langjun L3 root (n=16)", "Governs k.em & caus.", "LOGOGRAM (n=16)", "#D97706"),
        ("\U00018C52", "U+18C52 (#326)", "Causative verb root", "6/9 take -l.ha- (n=9)", "BLIND LOGOGRAM [PASS]", "#059669"),
        ("\U00018BB4", "U+18BB4 (#306)", "Front status root", "3/3 X-s-ii + ku.u.un", "BLIND LOGOGRAM [PASS]", "#059669"),
        ("\U00018B9C", "U+18B9C (#284)", "Calendar comp. X-zu", "3/6 before DAY.i ui", "BLIND LOGOGRAM [PASS]", "#059669"),
        ("\U00018CD1", "U+18CD1 (#277)", "Ligature #380 qudug", "10/10 after U+18C5B", "SOLVED (NOT 'ra')", "#DC2626"),
    ]
    for i, (ch, t, s1, s2, bdg, col) in enumerate(unread_row1):
        draw_glyph_card(sx + i * (cw + cgap), b3_y + 82, cw, 184, ch, t, s1, s2, bg="#FFFBEB" if col != "#DC2626" else "#FEF2F2", border=col, title_col="#0F172A", badge=bdg, badge_col=col)

    # Row 3B: Feature-constrained phonograms + refutations
    draw.text((70, b3_y + 286), "BLIND FEATURE-VALIDATED PHONOGRAMS & REFUTED PRIOR PROPOSALS (exp05–exp07):", font=f_sans(14, True), fill="#92400E")
    unread_row2 = [
        ("\U00018B50", "U+18B50 (#063)", "Back V/VC phonogram", "Blind n=7 ('bai' falsified)", "BLIND FEATURES [PASS]", "#0284C7"),
        ("\U00018C20", "U+18C20 (#232)", "Back CV phonogram", "Takes -un ('qid' falsif.)", "BLIND FEATURES [PASS]", "#0284C7"),
        ("\U00018B47", "U+18B47 (#055)", "Front 'e' phonogram", "Blind s-?-ei-en (not ho)", "DIR VOWEL = e [PASS]", "#0284C7"),
        ("\U00018C70", "U+18C70 (#350)", "Dir. vowel 'o' (0.74)", "Alternates w/ t in mo.t", "PROV. ALLOGRAPH", "#6366F1"),
        ("\U00018BC4", "U+18BC4 (#318)", "Front 'e' CV (0.66)", "Top-2: de / ke (n=3)", "FEATURE CONSTR.", "#6366F1"),
        ("\U00018BC2", "U+18BC2 (#316)", "Standalone logogram", "Refutes Frostbyrne 'ho'", "BLIND LOGOGRAM [PASS]", "#059669"),
        ("\U00018B9F", "U+18B9F (#287)", "6/6 block-initial root", "Refutes Frostbyrne 'a'", "BLIND LOGOGRAM [PASS]", "#059669"),
    ]
    for i, (ch, t, s1, s2, bdg, col) in enumerate(unread_row2):
        draw_glyph_card(sx + i * (cw + cgap), b3_y + 314, cw, 184, ch, t, s1, s2, bg="#F8FAFC", border=col, title_col="#0F172A", badge=bdg, badge_col=col)

    # Bottom plain-English caption bar
    center_text(
        draw, W / 2, H - 42,
        "Typography: BabelStone Khitan Small Linear (Unicode U+18B00–U+18CFF)  •  Blind Holdout Protocol (exp06–exp07): 25 train inscriptions → 3 locked epitaphs + Ōtake (2017) external check",
        f_sans(15), fill="#475569",
    )

    out = ASSETS / "khitan_glyph_atlas_discoveries.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_primer_plate()
    build_atlas_plate()
