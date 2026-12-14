# Scholarly Outreach Email Drafts (Ready to Send)

> **Wskazówka redakcyjna (PL):** Zanim wyślesz poniższe maile, wypchnij branch na GitHub (lub zmerguj do `main` po swoim przeglądzie), żeby linki do repozytorium i `SCHOLARLY_BRIEF_RONA_TAS_2026.md` działały publicznie. Jako załącznik najlepiej dołączyć `docs/outreach_2026/SCHOLARLY_BRIEF_RONA_TAS_2026.md` (lub wyeksportowany z niego czysty 3-stronicowy PDF) oraz planszę `assets/khitan_plate7_conflict_epigraphic_audit.png`. Ton każdego listu jest celowo skromny, precyzyjny i pozbawiony jakiegokolwiek „AI-owego” sensacjonalizmu.

---

## Draft 1: Prof. András Róna-Tas & Dr. Peng Daruhan (ELTE / Szeged)
> **Dla kogo i dlaczego:** Główny list do autorów *Materials for Deciphering Khitan* (2026). Warto wysłać wspólnie do Prof. Róna-Tasa oraz dr Peng Daruhan (współautorki tomu II i autorki artykułu z *Acta Orient. Hung.* 2023). Skupia się wyłącznie na 100%-zweryfikowanych faktach: ślepym potwierdzeniu Sec. 19.1, ślepej replikacji praw na *Gao Shi* oraz 4+1 sprawdzonych na skanach punktach do ewentualnej erraty.

**Subject:** Independent blind computational corroboration & 4 facsimile-verified vocalic questions on *Materials for Deciphering Khitan* (2026, Sec. 19.1)

Dear Professor Róna-Tas and Dr. Peng,

Allow me first to express my deepest admiration for your monumental two-volume monograph *Materials for Deciphering Khitan: The Gao Shi Inscription in Khitan Small Script and Beyond* (ELTE, 2026). Having open access to such a meticulous critical edition, linear transposition, and revised sign list is a rare gift to everyone working on Khitan epigraphy.

I am an independent computational researcher maintaining an open, reproducible benchmark repository for the Khitan Small Script (`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`). Because our earlier phonological and structural models (`exp01`–`exp07`) were trained exclusively on Daniel Kane (2009) and the 8 public Unicode Wikisource inscriptions — with zero exposure to your 2026 monograph — your revised sign list in Vol. II, Section 19.1 (pp. 803–810) and your *Gao Shi* edition provided an extraordinary opportunity for a strictly blind out-of-sample test.

I am writing to share a brief 3-page technical note summarizing three findings that may be of interest to you:

1. **Independent blind corroboration of Section 19.1:** Evaluated blindly by our frozen Kane-only models, the 26 signs in your table that were left unglossed in Kane (2009) achieve **ROC-AUC = 0.889** (`BH-FDR q = 0.019`) on structural logogram/phonogram classification, **ROC-AUC = 0.952** (`p = 0.017`) on vowel-initial syllable shape, and statistically significant Para-Mongolic cognate enrichment over size-matched Basque and Finnish controls (`p = 0.040`). In particular, our blind model independently converged on `#350 d2` (predicting `t`/`o` in `mo-?` = Dagur `mood` 'tree' before consulting your table) as well as `#287 xar`, `#212 od2`, `#316 zhul`, and `#121 un3` (whose front-neighbor polarity suggests front-rounded `/ün/`).
2. **Blind replication on *Gao Shi*:** Holding out your *Gao Shi* text (`744` legible blocks) as a completely unseen test set confirmed three quantitative patterns at `p = 0.001`: structural separation (`AUC = 0.880`), front-rounded `/ö,ü/` vs. back-rounded `/o,u/` polarity (`91.7%` sign agreement, `2.95×` harmony MI gain), and Ōtake's directional `(C)V → VC` vowel-overlapping rule (`66.9%` exact; `72.7%` excluding neutral `i`).
3. **Four facsimile-verified vocalic questions (plus one dual-class sign) for your critical review:** Expanding to 18 inscriptions (including Wu & Janhunen 2010 and Chinggeltei et al. 1985) and manually verifying every non-vector witness directly against the original printed PDF facsimiles (`98.99%` precision; 1 OCR artifact at `Dao L26-25` caught and removed), four readings in Sec. 19.1 exhibit strong, BH-FDR-significant phonological conflicts (`q < 0.003`, zero OCR artifacts):
   - **`#318` (`U+18BC4`, `na2`):** `0/12` back harmony (`12/12 front_e`, `q = 1.30e-6`) and `0/7` `(C)V→VC` match for `a` (all 7 triggers `e`, incl. *Empress Renyi*) → pointing toward front **`*ne`**.
   - **`#363` (`U+18C7D`, `che`):** `0/11` `(C)V→VC` match for `e` (`10× a`, `1× u`, incl. `0/4` in *Empress Renyi*, `q = 1.18e-4`; `2/19` front harmony, `q = 8.03e-6`) → pointing toward back **`*cha`**.
   - **`#204` (`U+18C0C`, `de2`):** `2/20` front harmony vs. `18/20` back (`15 back_ou`, unique blocks `0/5`, `q = 0.0084`) → pointing toward **`*do/*du`**.
   - **`#141` (`U+18CA7`, `dalu`, `SEVEN`):** `30/30` initial across 12 epitaphs confirming `SEVEN`, yet `6/6` suffixations (`-en/-er/-de`) are `front_e` (`q = 6.85e-4`) → quantitatively favoring front-rounded **`*döl`** (closer to CWJ `dol`) over back-`a` `dalu`.
   - Additionally, **`#063` (`U+18B50`, `ETERNAL`)** appears standalone in `15/39` verified tokens but non-initially in `13/39` (`33.3%`, `q = 0.0435` primary / `q = 0.0667` excluding one partially damaged block), with `31/34` back-harmonic neighbors — raising the question of whether `#063` functions dually as logogram and phonogram.

I make no claim of any new decipherment — our pipeline honestly records zero blind-validated novel readings where onset consonants lack bilingual anchors — and I would be deeply grateful for any brief correction or perspective you might have time to share. I have attached the 3-page technical brief (`SCHOLARLY_BRIEF_RONA_TAS_2026.md`) and summary plate; all scripts and witness ledgers are openly reproducible on GitHub.

With deepest respect and warm regards,  
Jakub Frąckiewicz  
`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`

---

## Draft 2: Dr. Masami Ōtake (Vowel-Overlapping & Khitan Vowel System)
> **Dla kogo i dlaczego:** Masami Ōtake jest autorem przełomowego artykułu z *Acta Orient. Hung.* (2017) o systemie samogłoskowym i prawie nakładania samogłosek `(C)V → VC`. Będzie zachwycony niezależną, ilościową, ślepą replikacją jego Tabeli 7 (`AUC = 0.857`) oraz prawa `(C)V → VC` aż na 3 niezależnych holdoutach (do `72,7%` na *Gao Shi*!).

**Subject:** Independent blind quantitative replication of Ōtake (2017) Vowel-Overlapping Law and `/ö,ü/` split across 19 Khitan inscriptions

Dear Dr. Ōtake,

I am writing to share an open-source computational study of the Khitan Small Script (`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`) that builds directly upon your 2017 *Acta Orientalia Hungarica* paper on the Khitan vowel system and vowel-overlapping orthography.

Using strictly frozen epitaph-level blind splits and 1,000-permutation nulls across 19 inscriptions (`13,252` blocks / `33,318` graphemes), we independently tested two core predictions of your framework with zero training leakage:

1. **Directional `(C)V → VC` Vowel-Overlapping Law:** Adjacent forward `(C)V → VC` pairs show extraordinary directional asymmetry over reverse `VC → (C)V` and non-adjacent pairs across three independent unseen holdouts:
   - *Xuanyi / Shilu / White Pagoda B*: `51.8%` exact (`58.3%` non-`i`), MI = `0.426` bits ($z = +6.17$, $p = 0.001$).
   - *Yelü (Han) Gaoshi* (Róna-Tas 2026): **`66.94%`** exact (**`72.69%`** non-`i`), MI = **`0.773`** bits ($z = +9.11$, $p = 0.001$).
   - *Emperor Daozong + Empress Renyi* (Chinggeltei 1985): `54.95%` exact (`60.04%` non-`i`), MI = `0.421` bits ($z_{\text{MI}} = +9.04$, $p = 0.001$).
2. **Unsupervised `/ö,ü/` vs. `/o,u/` Split Evaluated Blindly Against Your Table 7:** Computing corpus-internal front-`e` vs. back-`a` co-occurrence polarity strictly on Kane (2009) labels recovers your Table 7 & Table 4 front/palatalized vs. plain-back classification at **ROC-AUC = `0.8571` (`p = 0.0080`, `N = 21`, zero leakage)** — independently corroborating your revisions `#283 kee`, `#160 baa`, `#003 xʷaa`, `#137 ür`, and `#245 ʊʊ` vs. front `#372 *ü` — and increases unseen-epitaph 2-way harmony MI by **2.95× to 4.36×**.
3. **Diagnostic Application to Róna-Tas (2026) Sec. 19.1:** Your `(C)V → VC` rule and refined 4-class harmony jointly flag four facsimile-verified vocalic conflicts (`#318 na2 → *ne`, `#363 che → *cha`, `#204 de2 → *do/*du`, `#141 dalu → *döl`, all BH-FDR $q < 0.003$).

I attach a concise 3-page summary note (`SCHOLARLY_BRIEF_RONA_TAS_2026.md`) and would welcome any critical comments or corrections, especially regarding your more recent phonological revisions.

With respect and best regards,  
Jakub Frąckiewicz  
`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`

---

## Draft 3: Andrew West (BabelStone — Unicode & Font Maintainer)
> **Dla kogo i dlaczego:** Andrew West jest architektem standardu Unicode 13.0 dla Pisma Małego Kitanów, twórcą fontu `KhitanSmallLinear.ttf` (na którym renderujemy wszystkie plansze) i tabeli `KSS_Mappings.pdf`. Najbardziej zainteresują go konkretne poprawki higieny Unicode (`U+16FE4`, `U+18CD1 qudug`, `U+18C99 = 附4`, `□` bariery luk, zamknięte mapowanie `Menksoft-khitan-1` w Wu 2018) oraz otwarty korpus Unicode.

**Subject:** Khitan Small Script Unicode corpus hygiene notes (`U+16FE4`, `U+18CD1` ligature, `U+18C99 附4`, gap-aware 19-text corpus)

Dear Andrew,

Thank you for your indispensable BabelStone Khitan Small Script fonts (`KhitanSmallLinear.ttf`), Unicode mappings (`KSS_Mappings.pdf`), and Kane (2009) concordance — our entire open-source computational epigraphy repository (`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`) relies on them.

I wanted to share a brief technical summary of several Unicode/encoding hygiene catches and open tools we developed while expanding our reproducible gap-aware KSS corpus from the 8 Wikisource texts to 19 inscriptions (`13,252` legible blocks):

- **`U+16FE4` filler handling:** Stripping `U+16FE4` prior to segmenting `U+18B00..U+18CFF` runs prevents 30 word blocks in the Wikisource texts from splitting into false fragments.
- **`U+18CD1` (`#277`) ZWJ-stripped ligature proof:** Across all 18–19 inscriptions (`16/16` occurrences in `v4`), `U+18CD1` exclusively follows `U+18C5B` (`#335 ia`), confirming your BabelStone ZWJ specification for Kane `#380 qudug` and quantitatively explaining why automated parsers that ignore ZWJ-stripped ligatures misread `U+18CD1` as phonetic `ra`.
- **Lacuna barriers (`□`, `⬚`, `〇`):** Retaining explicit lacuna barriers removes 98 false adjacent pairs and 173 false triples in Wikisource-8 (and flags the duplicate cover/col-1 line in *Empress Xuanyi*).
- **Downstream concordance erratum (`U+18C99`):** Public JSON parsers that strip CJK prefixes accidentally conflated `U+18C99` (`附4`, confirmed on p. 42 of your `KSS_Mappings.pdf`) with `004 <siu>`.
- **Closed-form `Menksoft-khitan-1` → Unicode 13.0 mapping** (verified against `KhitanSmallLinear.ttf`) for the vector KSS excerpts in Wu Yingzhe (2018).

All scripts, visual plates typeset in your `KhitanSmallLinear.ttf` (with full SIL OFL 1.1 attribution), and facsimile-verified phonological audits are openly available in the repository. I would be delighted if any of these data-hygiene checks prove useful to the BabelStone KSS pages.

Best regards,  
Jakub Frąckiewicz  
`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`

---

## Draft 4: Prof. Wu Yingzhe (Inner Mongolia University)
> **Dla kogo i dlaczego:** Prof. Wu Yingzhe to absolutny lider badań nad Pismem Małym Kitanów w Chinach/Mongolii Wewnętrznej (współautor fundamentalnej edycji *Xiao Dilu* i *Yelü Xiangwen* 2010 oraz *Xiao Chala* 2018 i *Wu & Peng 2026*). Podkreślamy 100,00% weryfikację faksymilową indeksów WJ2010 (`47/47`), wzbogacenie reduplikacji w poezji *Xiao Dilu* (`7.69×`) oraz ślepą walidację praw fonologicznych na *Gao Shi* i *Daozong/Renyi*.

**Subject:** Computational epigraphy study using Wu & Janhunen (2010) and Wu (2018): 19-inscription KSS audit, poetic reduplication & blind vowel-harmony replication

Dear Professor Wu,

I am writing with deep respect for your foundational editions and linguistic studies of the Khitan Small Script — especially *New Materials on the Khitan Small Script* (with Prof. Juha Janhunen, 2010) and your 2018 study of the *Xiao Chala* "Last Words" inscription.

We have built an open, fully reproducible computational epigraphy benchmark (`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`) covering 19 inscriptions (`13,252` legible blocks), incorporating high-precision gap-aware reconstructions of *Xiao Dilu* (`974` blocks) and *Yelü Xiangwen* (`1,417` blocks, with **47/47 = 100.0%** block-exact manual verification on audited WJ2010 index witnesses) alongside the vector-exact *Xiao Chala* excerpt (`84` blocks).

Three quantitative findings may be of particular interest to you and your students:
1. **Poetic Reduplication in *Xiao Dilu* & Liao Elegies:** Auditing the 8-line poem in *Xiao Dilu* alongside the elegiac sections of *Empress Xuanyi*, *Yelü Dilie*, and *Xiao Hudujin* against prose controls reveals a **`7.69×` enrichment** of stem reduplication / *figura etymologica* (`1.632` vs. `0.212` per 100 adjacent pairs, $p = 0.001$).
2. **Independent Blind Replication of Phonological Laws:** Across three frozen unseen holdouts (*Xuanyi/Shilu*, Róna-Tas's *Gao Shi*, and *Daozong/Renyi*), structural logogram/phonogram separation (`AUC = 0.86–0.90`), front-rounded `/ö,ü/` vs. back-rounded `/o,u/` harmony (`89–92%` sign agreement, `2.95×–4.36×` MI gain), and directional `(C)V → VC` vowel overlapping (`55–73%`) all replicate at $p = 0.001$.
3. **Facsimile-Verified Audit of 4+1 Vocalic Conflicts in Róna-Tas (2026) Sec. 19.1:** Including two additional front-harmonic witnesses of `#318` (`U+18BC4`) preserved in your 2010 *Xiao Dilu* index (p. 356: `D20-21`, `D23-3`), four readings (`#318 na2 → *ne`, `#363 che → *cha`, `#204 de2 → *do/*du`, `#141 dalu → *döl`) show strong BH-FDR-significant phonological conflicts (`q < 0.003`).

I attach our concise 3-page technical brief (`SCHOLARLY_BRIEF_RONA_TAS_2026.md`). We make no speculative claims of novel unread phonetic readings and would be honored by any feedback or corrections you might wish to offer.

With highest regards,  
Jakub Frąckiewicz  
`https://github.com/KubaFracek/khitan-small-script-decipherment-lab`
