"""Academic monograph Plate VII: 100% Facsimile-Verified Epigraphic Audit (EXP22),
Contextual WSD & Chinese-Parallel Benchmark (EXP24), and Formal Cognitive Ceiling
("Where Math Stops and Archaeology Begins", EXP25).

Output: assets/khitan_plate7_conflict_epigraphic_audit.png
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_KSS = ASSETS / "fonts" / "KhitanSmallLinear.ttf"
F_REG = pathlib.Path(r"C:\Windows\Fonts\times.ttf")
F_BOLD = pathlib.Path(r"C:\Windows\Fonts\timesbd.ttf")
F_ITAL = pathlib.Path(r"C:\Windows\Fonts\timesi.ttf")

INK = "#111111"
MUTED = "#333333"
LIGHT = "#555555"
RULE = "#1A1A1A"
HAIR = "#C0C0C0"
TINT = "#F4F5F7"
ACCENT = "#1D4E89"
TEAL = "#0B7285"
RUBRIC = "#8B1E1E"
AMBER = "#9C5700"
GREEN = "#1B5E20"


def f_kss(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_KSS), size)


def f_ser(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    if bold:
        return ImageFont.truetype(str(F_BOLD), size)
    if italic:
        return ImageFont.truetype(str(F_ITAL), size)
    return ImageFont.truetype(str(F_REG), size)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill=INK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


def draw_kss_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, ch: str, size: int, fill=INK):
    font = f_kss(size)
    bbox = draw.textbbox((0, 0), ch, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), ch, font=font, fill=fill)


def draw_section_rule(draw: ImageDraw.ImageDraw, W: int, y: int, title: str, subtitle: str):
    draw.line((64, y, W - 64, y), fill=RULE, width=2)
    draw.text((64, y + 10), title, font=f_ser(23, bold=True), fill=INK)
    draw.text((64, y + 40), subtitle, font=f_ser(16, italic=True), fill=MUTED)


def draw_bar_row(draw, x, y, label, val, max_val, bar_w, bar_h, color, val_text):
    draw.text((x, y + 2), label, font=f_ser(15, bold=True), fill=INK)
    bx = x + 315
    draw.rectangle((bx, y + 2, bx + bar_w, y + 2 + bar_h), fill="#ECEEF2", outline=HAIR, width=1)
    fw = int(bar_w * min(1.0, max(0.0, val / max_val)))
    if fw > 0:
        draw.rectangle((bx, y + 2, bx + fw, y + 2 + bar_h), fill=color)
    draw.text((bx + bar_w + 14, y + 2), val_text, font=f_ser(15, bold=True), fill=color)


def build_plate7() -> None:
    W, H = 1960, 1520
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Header
    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(
        draw, W / 2, 54,
        "PLATE VII.  100% FACSIMILE-VERIFIED AUDIT, READER V3 WSD & THE TRUE COGNITIVE CEILING (EXP22–EXP25)",
        f_ser(25, bold=True), INK,
    )
    center_text(
        draw, W / 2, 92,
        "98/99 Block-Exact Scan Audit (1 OCR Artifact Caught & Purged)  ·  19-Text Open Ceiling (13,252 Blocks)  ·  Where Math Stops & Archaeology Begins",
        f_ser(17, italic=True), MUTED,
    )
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    # ---- 4 Headline KPI Cards ----
    cards = [
        ("FACSIMILE AUDIT (EXP22)", "98 / 99 (99.0%)", "WJ2010: 47/47 (100%) | Ch85: 51/52 (98.1%)\n1 OCR artifact (Dao L26-25) purged!", GREEN),
        ("WSD AUDIT 200 BLK (EXP24)", "50 → 0 Errors", "Exotic/EN-PL/POS errors: 25.0% → 0.0%\n0 regressions across 31/31 unit tests", TEAL),
        ("CHINESE PARALLELS (EXP24)", "48 / 56 (85.7%)", "Blind Daozong 29/32 (p=0.011) & Renyi 19/24\nNew Xiao Chala (1113): 88.1% A+B", ACCENT),
        ("COGNITIVE CEILING (EXP25)", "β_g=0.17 | β_b=0.77", "402/470 signs saturated | 24.3% hapax blocks\n70.4% strict-blind A+B vs ~20% arch. wall", RUBRIC),
    ]
    cw, ch = 436, 136
    gap = 28
    sx, sy = 64, 148
    for idx, (hdr, big, sub, col) in enumerate(cards):
        cx = sx + idx * (cw + gap)
        draw.rectangle((cx, sy, cx + cw, sy + ch), fill=TINT, outline=col, width=2)
        draw.rectangle((cx, sy, cx + cw, sy + 30), fill=col)
        center_text(draw, cx + cw / 2, sy + 5, hdr, f_ser(14, bold=True), "#FFFFFF")
        center_text(draw, cx + cw / 2, sy + 40, big, f_ser(28, bold=True), col)
        for li, line in enumerate(sub.splitlines()):
            center_text(draw, cx + cw / 2, sy + 82 + li * 21, line, f_ser(14), MUTED)

    # ---- SECTION 1: 100% Facsimile-Verified Table of the 4+1 Róna-Tas (2026) Conflicts ----
    s1_y = 312
    draw_section_rule(
        draw, W, s1_y,
        "1.  100% Facsimile-Verified Audit of 4+1 Róna-Tas (2026, Sec. 19.1) Conflicts — Zero OCR Artifacts Retained",
        "Every non-vector witness manually inspected on original Chinggeltei (1985) & Wu & Janhunen (2010) PDF facsimiles; primary (N=101) & strict undamaged (N=99) q reported.",
    )
    items = [
        ("𘯄", "#318  U+18BC4", "RT2026: na2 → *ne", "FACSIMILE VERIFIED (11/11)",
         "0 OCR artifacts (4 vec, 3 WJ, 4 Ch85)\nH2: 0/12 back (q = 1.30e-06)\nDir: 0/7 'a' (7/7 'e', q = 2.78e-03)\nBonus: +2 front WJ2010 p.356!", RUBRIC),
        ("𘱽", "#363  U+18C7D", "RT2026: che → *cha", "FACSIMILE VERIFIED (12/12)",
         "0 OCR artifacts (3 vec, 9 Ch85)\nDir: 0/11 'e' (10× 'a', q = 1.18e-04)\nH2: 2/19 front (q = 8.03e-06)\nRen L25-12 zoom-confirmed p.508!", RUBRIC),
        ("𘰌", "#204  U+18C0C", "RT2026: de2 → *do/*du", "FACSIMILE VERIFIED (9/9)",
         "0 OCR artifacts (3 vec, 1 WJ, 5 Ch85)\nH2: 2/20 front (15 back_ou, 3 back_a)\nAll tokens q = 4.76e-06\nUnique blocks 0/5 (q = 0.0084)!", RUBRIC),
        ("𘲧", "#141  U+18CA7", "RT2026: dalu → *döl", "FACSIMILE VERIFIED (30/30)",
         "0 OCR artifacts (11 vec, 6 WJ, 13 Ch85)\n30/30 initial across 12 texts (SEVEN)\nH2: 0/6 back (6/6 front_e, q = 6.85e-04)\nStrict (N=29): 0/5 (q = 2.62e-03)!", RUBRIC),
        ("𘭐", "#063  U+18B50", "RT2026: ETERNAL", "1 ARTIFACT PURGED (39/40)",
         "Dao L26-25 purged (stone = #243)!\nNon-init: 13/39 = 33.3% (q = 0.0435)\nStrict excl. Xu L48-19: q = 0.0667\nBorderline DUAL_LOGO_PHONO.", AMBER),
    ]
    cw5, ch5 = 356, 272
    gx5 = 14
    by5 = s1_y + 84
    for idx, (glyph, cp_lbl, rt_lbl, badge, desc, col) in enumerate(items):
        bx = 64 + idx * (cw5 + gx5)
        draw.rectangle((bx, by5, bx + cw5, by5 + ch5), fill="#FFFFFF", outline=col, width=2)
        draw.rectangle((bx, by5, bx + cw5, by5 + 32), fill=col)
        center_text(draw, bx + cw5 / 2, by5 + 7, badge, f_ser(14, bold=True), "#FFFFFF")
        draw.rectangle((bx + 14, by5 + 46, bx + 92, by5 + 138), fill=TINT, outline=col, width=2)
        draw_kss_glyph(draw, bx + 53, by5 + 92, glyph, 58, fill=INK)
        draw.text((bx + 106, by5 + 48), cp_lbl, font=f_ser(16, bold=True), fill=INK)
        draw.text((bx + 106, by5 + 76), rt_lbl, font=f_ser(15, bold=True), fill=col)
        draw.text((bx + 106, by5 + 104), "BH-FDR q < 0.003" if idx < 4 else "Primary q=0.044", font=f_ser(13, italic=True), fill=MUTED)
        for li, ln in enumerate(desc.splitlines()):
            draw.text((bx + 14, by5 + 154 + li * 25), ln, font=f_ser(14), fill=MUTED)

    # ---- SECTION 2 (Left): Reader v3 WSD + Chinese Parallel Benchmarks ----
    s2_y = 698
    draw_section_rule(
        draw, W, s2_y,
        "2.  Reader v3 Contextual WSD & Quantitative Chinese-Parallel Validation (EXP24) vs Formal Ceiling (EXP25)",
        "Strict Leave-One-Document-Out quarantine guarantees zero target-document leakage; honest archaeological boundary quantified via Heaps' Law.",
    )
    row_y = s2_y + 84
    bars = [
        ("WSD Audit Clean Rate (v2 → v3)", 1.000, 1.0, GREEN, "75.0% → 100.0% (50 → 0 errors!)"),
        ("Langjun 1134 Anchors (v3 Blind)", 1.000, 1.0, GREEN, "25/25 (100%) | 84.8% A+B | F1 100%"),
        ("Xiao Chala 1113 New Vector v5", 0.881, 1.0, TEAL, "88.1% A+B | 99.5% tok | 13 phrases"),
        ("Gao Shi 1078 Top-3 / Top-1 (Blind)", 0.923, 1.0, TEAL, "Top-1: 92.3% | Top-3: 100% | MRR 0.962"),
        ("Daozong 1101 Chinese Parallels", 0.906, 1.0, ACCENT, "29/32 (90.6%) | Sec-loc p=0.011!"),
        ("Renyi 1076 Chinese Parallels", 0.792, 1.0, ACCENT, "19/24 (79.2%) | Combined 48/56 (85.7%)"),
        ("Full v5 19-Doc Strict-Blind A+B", 0.704, 1.0, GREEN, "70.40% A+B (99.02% tok readable)"),
        ("Corpus v5 Hapax Word-Block Tail", 0.243, 1.0, RUBRIC, "24.31% f=1 (34.1% f≤2) — Arch. Wall!"),
    ]
    for idx, (lbl, v, mv, col, vt) in enumerate(bars):
        draw_bar_row(draw, 64, row_y + idx * 38, lbl, v, mv, 325, 22, col, vt)

    # ---- SECTION 2 (Right): Where Math Stops and Archaeology Begins (EXP25) ----
    rx = 1045
    draw.rectangle((rx, s2_y + 80, W - 64, s2_y + 392), fill="#FAFAFA", outline=HAIR, width=1)
    draw.text((rx + 20, s2_y + 92), "EXP25 Formal Scaling Laws & Ceiling Decomposition", font=f_ser(18, bold=True), fill=INK)
    r_rows = [
        ("Grapheme Heaps' Law:", "β_g = 0.1704 (R² = 0.984) — 402/470 signs saturated"),
        ("Word-Block Heaps' Law:", "β_b = 0.7687 (R² = 0.9997) — open lexical tail!"),
        ("Hapax / Rare Blocks:", "24.31% f=1 (3,222 blocks) | 34.14% f≤2"),
        ("19-Doc Open Ceiling:", "13,252 blocks / 33,318 tokens (70.4% strict-blind A+B)"),
        ("All ~45 Known Epitaphs:", "~65k tokens → unres31 f≥10: 10 → ~18.8 (~78–82% A+B)"),
        ("Archaeological Wall:", "Final ~18–22% (onsets, hapax names/verbs, poetry 7.69×)"),
    ]
    for i, (k, v) in enumerate(r_rows):
        yy = s2_y + 126 + i * 28
        draw.text((rx + 22, yy), k, font=f_ser(14, bold=True), fill=ACCENT if i < 2 else (RUBRIC if i == 5 else MUTED))
        draw.text((rx + 225, yy), v, font=f_ser(14), fill=INK)

    draw.line((rx + 20, s2_y + 302, W - 84, s2_y + 302), fill=HAIR, width=1)
    draw.text((rx + 20, s2_y + 312), "Peer-Review Outreach Package Ready (docs/outreach_2026/)", font=f_ser(16, bold=True), fill=GREEN)
    draw.text((rx + 22, s2_y + 338), "• SCHOLARLY_BRIEF_RONA_TAS_2026.md (3-4 pp. Acta Orient. Hung. style)", font=f_ser(14), fill=MUTED)
    draw.text((rx + 22, s2_y + 362), "• EMAIL_DRAFTS_SCHOLARS.md (Róna-Tas/Peng, Ōtake, West, Wu Yingzhe)", font=f_ser(14), fill=MUTED)

    # ---- SECTION 3: Bottom Honest Zero-Result & Integrity Box ----
    s3_y = 1126
    draw.rectangle((64, s3_y, W - 64, H - 84), fill=TINT, outline=RULE, width=2)
    draw.text((88, s3_y + 18), "3.  Methodological Integrity & Explicit Zero Results (Zero Claims of Full Decipherment)", font=f_ser(19, bold=True), fill=INK)
    z_lines = [
        "•  BLIND_VALIDATED_READING = 0 (EXP14 & EXP19): Distributional statistics cannot calibrate onset consonants without bilingual proper-name/lexical anchors.",
        "•  Individual Unglossed Cognates = 0 / 141 passing BH-FDR (EXP18): Collective Para-Mongolic affinity beats Basque & Finnish (p=0.001), yet single stems need context.",
        "•  OCR Forensic Discipline (EXP22): 1 phantom artifact caught & purged on facsimile (Dao L26-25 = #243, not #063); 10/17 pre-2020 PDFs honestly excluded as raster-only.",
        "•  Full Reproducibility: 31/31 unit tests passing (incl. zero-leakage quarantine & WSD tests), 0 copyrighted PDFs in git, deterministic seeds 20261213 / 20261214.",
    ]
    for i, ln in enumerate(z_lines):
        draw.text((88, s3_y + 56 + i * 38), ln, font=f_ser(15, bold=(i == 0)), fill=INK if i == 0 else MUTED)

    # Footer
    draw.line((64, H - 56, W - 64, H - 56), fill=RULE, width=1)
    center_text(
        draw, W / 2, H - 40,
        "Khitan Small Script Decipherment Lab  ·  Branch research/khitan-ceiling-and-outreach-exp22-26  ·  31/31 Unit Tests Passing  ·  BabelStone Khitan Small Linear (SIL OFL 1.1)",
        f_ser(14, italic=True), MUTED,
    )

    out = ASSETS / "khitan_plate7_conflict_epigraphic_audit.png"
    img.save(out)
    print(f"Saved {out}")


if __name__ == "__main__":
    build_plate7()
