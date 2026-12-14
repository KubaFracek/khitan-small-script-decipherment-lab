## Classical Chinese Parallel Confrontation Summary (Strict Blind `-Dao, -Ren`)
- **Chinese Parallel Source:** Chinggeltei et al. (1985) pp. 532-538 (Chinese cover p. 532-533, text pp. 533-538, 36 lines) (36 lines, 1140 chars)
- **Document-Level Parallel Anchor Recovery:** **29/32** (**90.6%**) | **Section-Localized Anchor Recovery:** **24/32** (**75.0%**, 1,000-perm null mean 56.6%, z = 2.35, p = 0.0110)
- **5-Section Thematic Alignment:** Top-1 = **20.0%**, Top-2 = **80.0%**, MRR = **0.567**, Diag–Offdiag Margin z = **1.77** (p = 0.0410, exact 120-perm p = 0.0583)

### 5 Thematic Sections vs Classical Chinese Parallel
| Section | Expected Khitan Lines | Cosine | Rank | Matched Core Themes |
|:---|:---|---:|---:|:---|
| `opening_title_and_composer` | L01–L04 | 0.427 | 2.0/5 | EMPEROR, EULOGY_TABLET, HIGH_OFFICE_TITLE, LAMENT_MOURNING, NUM_CALENDAR_AGE |
| `death_and_burial_dates` | L05–L11 | 0.647 | 2.0/5 | BENEVOLENCE_HARMONY, CARDINAL_DIRECTIONS, DEATH_PASSING, EMPEROR, ETERNAL_MYRIAD, EULOGY_TABLET, HEAVEN_COSMOS, HUNT_TRAVEL_MOVEMENT |
| `dynastic_lineage_and_reign` | L12–L21 | 0.532 | 3.0/5 | BENEVOLENCE_HARMONY, CLAN_KINSHIP, EMPEROR, EMPRESS_DOWAGER, ETERNAL_MYRIAD, EULOGY_TABLET, HEAVEN_COSMOS, LAMENT_MOURNING |
| `military_culture_and_succession` | L22–L29 | 0.745 | 1.0/5 | CARDINAL_DIRECTIONS, DEATH_PASSING, HEAVEN_COSMOS, HUNT_TRAVEL_MOVEMENT, LAMENT_MOURNING, MILITARY_ARMY_GENERAL, NUM_CALENDAR_AGE, PRINCE_WANG |
| `lament_funeral_and_eulogy_close` | L30–L37 | 0.607 | 2.0/5 | BENEVOLENCE_HARMONY, DEATH_PASSING, EMPEROR, ETERNAL_MYRIAD, HEAVEN_COSMOS, HUNT_TRAVEL_MOVEMENT, LAMENT_MOURNING, PALACE_HALL_ORDU |

### Benchmark Anchor Recovery Table
| Anchor | Kind | Chinese Parallel | Expected Section | Doc Hit | Sec Hit | Khitan Lines |
|:---|:---|:---|:---|:---:|:---:|:---|
| `dao_liao_khitan` | dynasty | 大中央契丹國/皇遼 (Great Central Khitan / Liao State) | `opening_title_and_composer` | ✅ | ✅ | L02, L07, L10, L11, L12, L13 |
| `dao_temple_name` | temple_name | 道宗 (Emperor Daozong) | `opening_title_and_composer` | ✅ | — | L05 |
| `dao_emperor` | title | 皇帝 (Emperor / Khagan) | `opening_title_and_composer` | ✅ | ✅ | L01, L05, L07, L10, L14, L15 |
| `dao_aice` | genre | 哀冊 (Imperial Eulogy Tablet) | `opening_title_and_composer` | ✅ | ✅ | L01, L02, L08, L10, L14, L17 |
| `dao_ren_sheng_xiao_wen` | title | 仁聖大孝文 (Benevolent Sage Great Filial Literary) | `opening_title_and_composer` | ✅ | ✅ | L02, L04, L05, L14, L15, L16 |
| `dao_yelu_clan` | clan | 耶律 (Yelü imperial clan) | `opening_title_and_composer` | ❌ | — | — |
| `dao_high_office_shangshu_shumi` | title | 尚書/中書/樞密/崇祿/檢校 (Senior Court Ministry / Grand Secretariat / Military Affairs) | `opening_title_and_composer` | ✅ | ✅ | L02, L36 |
| `dao_duke_state` | title | 國公/上柱國 (Duke of State / Pillar of State) | `opening_title_and_composer` | ✅ | ✅ | L02, L07, L10, L11, L12, L13 |
| `dao_era_shouchang` | reign_era | 壽昌 (Shouchang reign era (1095-1101)) | `death_and_burial_dates` | ✅ | — | L04 |
| `dao_year_7` | calendar | 七年 (Year 7 (1101 CE)) | `death_and_burial_dates` | ✅ | ✅ | L04, L05, L06, L10, L14, L16 |
| `dao_xinsi_snake` | sexagenary | 辛巳 (Xinsi / White Snake year (1101 CE)) | `death_and_burial_dates` | ✅ | ✅ | L04, L06 |
| `dao_month_1` | calendar | 正月 (1st month) | `death_and_burial_dates` | ✅ | ✅ | L04, L05, L06, L10, L11, L13 |
| `dao_day_13` | calendar | 十三日 (Day 13) | `death_and_burial_dates` | ✅ | ✅ | L11, L36 |
| `dao_death_die` | event | 崩/終 (Imperial passing / died) | `death_and_burial_dates` | ✅ | ✅ | L11, L17, L22, L24, L30, L31 |
| `dao_palace_hall` | place | 行在所/僊遊殿 (Traveling Palace / Xianyou Hall) | `death_and_burial_dates` | ✅ | ✅ | L06 |
| `dao_west_direction` | direction | 西階 (West steps) | `death_and_burial_dates` | ✅ | ✅ | L05, L11, L26 |
| `dao_encoffin_burial` | ritual | 徙殯/遷座/大葬 (Transferred for encoffining / burial) | `death_and_burial_dates` | ✅ | ✅ | L06, L07, L26, L31, L32, L35 |
| `dao_era_qiantong` | reign_era | 乾統 (Qiantong reign era (1101-1110)) | `death_and_burial_dates` | ❌ | — | — |
| `dao_month_6_day_23` | calendar | 六月二十三日 (Month 6 day 23) | `death_and_burial_dates` | ✅ | ✅ | L04, L05, L06, L11, L13, L14 |
| `dao_yongfuling_qingling` | place | 永福陵/慶陵 (Yongfuling / Qingling imperial mausoleum) | `death_and_burial_dates` | ✅ | ✅ | L06, L07, L26, L31, L32, L35 |
| `dao_heir_grandson_tianzuo` | person | 孝孫嗣皇帝延禧/燕國 (Grandson succeeding Emperor Yanxi (Prince of Yan / Tianzuo)) | `death_and_burial_dates` | ✅ | ✅ | L07, L11, L24, L25, L29, L31 |
| `dao_heaven` | concept | 天/昊天/天佑 (Heaven) | `death_and_burial_dates` | ✅ | ✅ | L05, L07, L10 |
| `dao_era_qingning` | reign_era | 清寧 (Qingning reign era (1055-1064)) | `dynastic_lineage_and_reign` | ❌ | — | — |
| `dao_ancestors_xingzong_shengzong` | temple_name | 聖元/先廟/興宗 (Ancestral Emperors (Shengzong / Xingzong)) | `dynastic_lineage_and_reign` | ✅ | ✅ | L10, L12, L26, L32 |
| `dao_eight_generations` | numeral | 八葉 (Eight generations) | `dynastic_lineage_and_reign` | ✅ | ✅ | L17, L33 |
| `dao_sun_moon_earth` | concept | 日月/宇宙 (Sun and moon / cosmos) | `dynastic_lineage_and_reign` | ✅ | ✅ | L04, L05, L06, L09, L10, L11 |
| `dao_military_general` | military | 上將/神兵/師徒 (Generals and armies) | `military_culture_and_succession` | ✅ | ✅ | L02, L10, L11, L12, L15, L20 |
| `dao_four_directions` | direction | 東/北/西/南 (East, North, West, South) | `military_culture_and_succession` | ✅ | ✅ | L05, L08, L11, L16, L24, L26 |
| `dao_twenty_years` | numeral | 二十載 (Twenty years) | `military_culture_and_succession` | ✅ | — | L06 |
| `dao_spring_summer` | season | 春/夏 (Spring and summer) | `lament_funeral_and_eulogy_close` | ✅ | — | L20, L24 |
| `dao_eternal_infinite` | concept | 無窮/萬祀/永 (Eternal / infinite generations) | `lament_funeral_and_eulogy_close` | ✅ | ✅ | L26, L33, L36, L37 |
| `dao_age_70_liaoshi` | calendar | 年七十 (Age 70 sui (Liao Shi Vol. 26)) | `military_culture_and_succession` | ✅ | — | L04, L17, L21, L34, L35 |

---

# Interlinear Edition: Epitaph_for_Emperor_Daozong
*Fresh blind_test_v3: Emperor Daozong Imperial Eulogy (1101 CE, 793 blocks) — Reader v3 Strict Blind (-Dao, -Ren) vs Classical Chinese Parallel*

## Readability & Provenance Summary
- **Reader Mode:** `strict_blind` (excluded sigla: `Dao, Ren`) | **Contextual WSD v3:** `enabled` (107 blocks disambiguated, 19 honest ambiguous tags)
- **Lines:** 37 | **Legible Blocks:** 793 | **Lacuna Slots:** 319 | **Grapheme Tokens:** 2162
- **Token-Level Readability:** 2142/2162 (**99.07%**)
- **Block Confidence Tiers:** Tier A (Confirmed): **239** (30.1%) · Tier B (Lit./Cognate): **277** (34.9%) · Tier C (Phono/Morph): **257** (32.4%) · Tier D (Unresolved/Gap): **20** (2.5%) · **Semantic A+B: 65.1%**
- **Multi-block Phrases Detected:** 25 | **`qudug` Ligatures:** 3 | **EXP12 Conflict Flags (`!`):** 9

### Line 01
> **Detected Phrases / Anchors:** `皇帝` (Emperor), `哀册` (eulogy, memorial)
> **SOV Translation (EN):** be in charge / administer ; [LACUNA] ; [LACUNA] ; [c.i.[NINE].d.bun?] [w.un?] of Emperor eulogy, memorial [w.un?]
> **Tłumaczenie SOV (PL):** zarządzać ; [LUKA] ; [LUKA] ; [c.i.[NINE].d.bun?] [w.un?] Cesarz [GEN] elegia żałobna / memoriał [w.un?]
> **SOV Clause Structure:** `C1: [VERB] | C2: [LACUNA] | C3: [LACUNA] | C4: [NOUN/OBJ] [NOUN/OBJ] [TITLE/CLAN] [TITLE/CLAN] [NOUN/OBJ]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘬓𘰫𘰥𘮠 | `hur.u.ur.bun` | `hur.u.ür.bun` | `hur.u.ür.bun` | be in charge / administer / *zarządzać / sprawować urząd* | B:Lit/Cog |
| 2 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 3 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 4 | 𘲽𘱤𘬪𘰴𘮠 | `c.i.[NINE].d.bun` | `c.i.[NINE].d.bun` | `c.i.[NINE].d.bun` | [c.i.[NINE].d.bun] | C:PhonoMorph |
| 5 | 𘭘𘳕 | `w.un` | `w.un` | `w.un` | [w.un] | C:PhonoMorph |
| 6 | 𘭝 | `hong` | `hong` | `hong` | Emperor / *Cesarz* | A:Confirmed |
| 7 | 𘬮𘲦 | `di.en` | `di.en` | `di-en` `[GEN]` | ↳ (Emperor) / *↳ (Cesarz)* | A:Confirmed |
| 8 | 𘱚𘲦𘲫 | `g.en.un` | `g.en.un` | `g.en.un` | eulogy, memorial / *elegia żałobna / memoriał* | B:Lit/Cog |
| 9 | 𘲽𘰹 | `c.qu` | `c.qu` | `c.qu` | ↳ (eulogy, memorial) / *↳ (elegia żałobna / memoriał)* | B:Lit/Cog |
| 10 | 𘭘𘳕 | `w.un` | `w.un` | `w.un` | [w.un] | C:PhonoMorph |

### Line 02
> **Detected Phrases / Anchors:** `左院` (left wing (of the army)), `崇祿大夫` (Grand Master of Splendid Happiness (Chonglu Dafu)), `檢校` (Acting / Probationary (Jianjiao))
> **SOV Translation (EN):** left wing (of the army) [ng.iu?] [y?-GEN] ; [LACUNA] ; [z.in?] ; [LACUNA] ; [s.ing?] Grand Master of Splendid Happiness (Chonglu Dafu) Acting state / country (guo) ; [LACUNA] ; [LACUNA] ; writing, book script / letter / writing of guard affair / office / matter ; [LACUNA] ; [w.ü?] [g.i?] affair / office / matter [ACC/GEN] official, minister; state man
> **Tłumaczenie SOV (PL):** lewe skrzydło (armii) [ng.iu?] [y?-GEN] ; [LUKA] ; [z.in?] ; [LUKA] ; [s.ing?] Wielki Mistrz Szlachetnego Blasku (Chonglu Dafu) Pełniący obowiązki (Jianjiao) państwo / kraj (guo) ; [LUKA] ; [LUKA] ; pismo / księga pismo / znak / napis straż / urząd / zarządzać [GEN] sprawa / urząd ; [LUKA] ; [w.ü?] [g.i?] sprawa / urząd [ACC/GEN] urzędnik / minister
> **SOV Clause Structure:** `C1: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] | C2: [LACUNA] | C3: [NOUN/OBJ] | C4: [LACUNA] | C5: [NOUN/OBJ] [TITLE/CLAN] [TITLE/CLAN] [NOUN/OBJ] | C6: [LACUNA] | C7: [LACUNA] | C8: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] | C9: [LACUNA] | C10: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [TITLE/CLAN]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘲽𘱚𘲦 | `c.g.en` | `c.g.en` | `c.g.en` | left wing (of the army) / *lewe skrzydło (armii)* | B:Lit/Cog |
| 2 | 𘲚𘰥 | `u.ur` | `ü.ür` | `ü.ür` | ↳ (left wing (of the army)) / *↳ (lewe skrzydło (armii))* | A:Confirmed |
| 3 | 𘱊𘮡 | `ng.iu` | `ng.iu` | `ng.iu` | [ng.iu] | C:PhonoMorph |
| 4 | 𘭨𘭛 | `y.en` | `y.en` | `y-en` `[GEN]` | [y] | C:PhonoMorph |
| 5 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 6 | 𘱁𘬚 | `z.in` | `z.in` | `z.in` | [z.in] | C:PhonoMorph |
| 7 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 8 | 𘰷𘮰 | `s.ing` | `s.ing` | `s.ing` | [s.ing] | C:PhonoMorph |
| 9 | 𘬞𘱶 | `cau.ung` | `cau.ung` | `cau.ung` | Grand Master of Splendid Happiness (Chonglu Dafu) / *Wielki Mistrz Szlachetnego Blasku (Chonglu Dafu)* | A:Confirmed |
| 10 | 𘱄𘯟 | `l.uh` | `l.uh` | `l.uh` | ↳ (Grand Master of Splendid Happiness (Chonglu Dafu)) / *↳ (Wielki Mistrz Szlachetnego Blasku (Chonglu Dafu))* | A:Confirmed |
| 11 | 𘳊𘲐 | `da.ai` | `da.ai` | `da.ai` | ↳ (Grand Master of Splendid Happiness (Chonglu Dafu)) / *↳ (Wielki Mistrz Szlachetnego Blasku (Chonglu Dafu))* | A:Confirmed |
| 12 | 𘰩 | `pu` | `pu` | `pu` | ↳ (Grand Master of Splendid Happiness (Chonglu Dafu)) / *↳ (Wielki Mistrz Szlachetnego Blasku (Chonglu Dafu))* | A:Confirmed |
| 13 | 𘱚𘱑 | `g.em` | `g.em` | `g.em` | Acting / Probationary (Jianjiao) / *Pełniący obowiązki (Jianjiao)* | A:Confirmed |
| 14 | 𘱚𘱹 | `g.iau` | `g.iau` | `g.iau` | ↳ (Acting / Probationary (Jianjiao)) / *↳ (Pełniący obowiązki (Jianjiao))* | A:Confirmed |
| 15 | 𘱚𘱆 | `g.ui` | `g.ui` | `g.ui` | state / country (guo) / *państwo / kraj (guo)* | B:Lit/Cog |
| 16 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 17 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 18 | 𘰷𘬛 | `s.iu` | `s.yü` | `s.yü` | writing, book / *pismo / księga* | B:Lit/Cog |
| 19 | 𘭖𘱚 | `us.g` | `us.g` | `us.g` | script / letter / writing / *pismo / znak / napis* | A:Confirmed |
| 20 | 𘬓𘰫𘳕 | `hur.u.un` | `hur.u.un` | `hur.u-un` `[GEN]` | guard / office / be in charge / *straż / urząd / zarządzać* | B:Lit/Cog |
| 21 | 𘱆 | `ui` | `ui` | `ui` | affair / office / matter / *sprawa / urząd* | A:Confirmed |
| 22 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 23 | 𘭘𘲚 | `w.u` | `w.ü` | `w.ü` | [w.ü] | C:PhonoMorph |
| 24 | 𘱚𘱲 | `g.i` | `g.i` | `g.i` | [g.i] | C:PhonoMorph |
| 25 | 𘱇𘱤 | `ui.i` | `ui.i` | `ui-i` `[ACC/GEN]` | affair / office / matter / *sprawa / urząd* | A:Confirmed |
| 26 | 𘮪𘲚𘯥 | `pu.u.ku` | `pu.ü.ku` | `pu.ü.ku` | official, minister; state man / *urzędnik / minister* | B:Lit/Cog |

### Line 03
> **SOV Translation (EN):** [LACUNA] ; of sit by/with compose / author
> **Tłumaczenie SOV (PL):** [LUKA] ; siedzieć [GEN] przez/z ułożyć / skomponować
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [VERB] [VERB]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 2 | 𘬘𘰭 | `so.n` | `so.n` | `so-n` `[GEN]` | sit / reside / hold seat (sa'u-) / *siedzieć / przebywać / zasiadać (sa'u-)* | B:Lit/Cog |
| 3 | 𘮵𘯺𘲑 | `[COMPOSE].a.ar` | `[COMPOSE].a.ar` | `[COMPOSE]-a.ar` `[INS]` | compose / author / *ułożyć / skomponować* | A:Confirmed |

### Line 04
> **Detected Phrases / Anchors:** `寿昌` (Shouchang reign era (longevity and prosperity)), `干支` (white snake [sexagenary])
> **SOV Translation (EN):** Shouchang reign era (longevity and prosperity) seven (7) ; [LACUNA] ; of year [s.l.b?] white snake [sexagenary] head / chief / first month / moon black (water) ; [LACUNA] ; half / mid-month ; [LACUNA] ; three (3)
> **Tłumaczenie SOV (PL):** era Shouchang (długowieczność i pomyślność) siedem (7) ; [LUKA] ; rok [GEN] [s.l.b?] biały wąż [cykl 60-letni] głowa / naczelnik miesiąc / księżyc czarny (woda) ; [LUKA] ; połowa / środek miesiąca ; [LUKA] ; trzy (3)
> **SOV Clause Structure:** `C1: [DATE/ERA] [NOUN/OBJ] | C2: [LACUNA] | C3: [DATE/ERA] [NOUN/OBJ] [DATE/ERA] [NOUN/OBJ] [DATE/ERA] [DATE/ERA] | C4: [LACUNA] | C5: [DATE/ERA] | C6: [LACUNA] | C7: [NOUN/OBJ]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘲇 | `[GREAT]` | `[GREAT]` | `[GREAT]` | Shouchang reign era (longevity and prosperity) / *era Shouchang (długowieczność i pomyślność)* | A:Confirmed |
| 2 | 𘰷𘲦 | `s.en` | `s.en` | `s.en` | ↳ (Shouchang reign era (longevity and prosperity)) / *↳ (era Shouchang (długowieczność i pomyślność))* | B:Lit/Cog |
| 3 | 𘲧 | `[SEVEN]` | `[SEVEN]` | `[SEVEN]` | seven (7) / *siedem (7)* `[EXP12-CONFLICT]` | A:Confirmed |
| 4 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 5 | 𘲐𘲦 | `ai.en` | `ai.en` | `ai-en` `[GEN]` | year / *rok* | A:Confirmed |
| 6 | 𘰷𘱄𘮽 | `s.l.b` | `s.l.b` | `s.l.b` | [s.l.b] | C:PhonoMorph |
| 7 | 𘬈 | `[WHITE]` | `[WHITE]` | `[WHITE]` | white snake [sexagenary] / *biały wąż [cykl 60-letni]* | A:Confirmed |
| 8 | 𘰗𘭞𘯶 | `mu.ho.o` | `mü.ho.o` | `mü.ho.o` | ↳ (white snake [sexagenary]) / *↳ (biały wąż [cykl 60-letni])* | A:Confirmed |
| 9 | 𘱘 | `nai` | `nai` | `nai` | head / chief / first / *głowa / naczelnik* | A:Confirmed |
| 10 | 𘭧 | `[MONTH]` | `[MONTH]` | `[MONTH]` | month / moon / *miesiąc / księżyc* | A:Confirmed |
| 11 | 𘯍𘲚 | `yo.u` | `yo.ü` | `yo.ü` | black (water) / *czarny (woda)* | A:Confirmed |
| 12 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 13 | 𘭞𘱄𘮠 | `ho.l.bun` | `ho.l.bun` | `ho.l.bun` | half / mid-month / *połowa / środek miesiąca* | A:Confirmed |
| 14 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 15 | 𘯙 | `[THREE]` | `[THREE]` | `[THREE]` | three (3) / *trzy (3)* | A:Confirmed |

### Line 05
> **Detected Phrases / Anchors:** `道宗` ((the Emperor) Daozong (1055–1101)), `皇帝` (Emperor), `南四` (south-west), `4` (month 4)
> **SOV Translation (EN):** (the Emperor) Daozong (1055–1101) be in charge / administer ; [LACUNA] ; [LACUNA] ; [c.i.[NINE].d.bun?] [w.un?] Emperor north / above ; [LACUNA] ; at/in great / grand: reign / rule / govern [a.ar?-GEN] ; [LACUNA] ; two (2) ; [LACUNA] ; arrive / reach of travel, move ; [LACUNA] ; live somewhere, reside; sit [pst] ; [LACUNA] ; by/with to move away, change the position ; was hold audience [pass] [x.b.t.en?] ; south-west ; [LACUNA] ; provisional / temporary ; [LACUNA] ; first / inaugural (year), year, month 4: to unite, to govern, past perfect heaven / imperial
> **Tłumaczenie SOV (PL):** cesarz Daozong (1055–1101) zarządzać ; [LUKA] ; [LUKA] ; [c.i.[NINE].d.bun?] [w.un?] Cesarz północ / góra ; [LUKA] ; w/przy wielki: panowanie / rządy [a.ar?-GEN] ; [LUKA] ; dwa (2) ; [LUKA] ; przybyć / dotrzeć podróżować / wyruszyć [GEN] ; [LUKA] ; mieszkać [przesz.] ; [LUKA] ; przez/z przenieść (się) ; został odbyć audiencję [bier.] [x.b.t.en?] ; południowy zachód ; [LUKA] ; tymczasowy / przejściowy ; [LUKA] ; pierwszy (rok), rok, miesiąc 4: zjednoczyć / rządzić niebo / cesarski
> **SOV Clause Structure:** `C1: [TITLE/CLAN] [VERB] | C2: [LACUNA] | C3: [LACUNA] | C4: [NOUN/OBJ] [NOUN/OBJ] [TITLE/CLAN] [NOUN/OBJ] | C5: [LACUNA] | C6: [NOUN/OBJ] [NOUN/OBJ] [VERB] | C7: [LACUNA] | C8: [NOUN/OBJ] | C9: [LACUNA] | C10: [VERB] [NOUN/OBJ] | C11: [LACUNA] | C12: [VERB] | C13: [LACUNA] | C14: [VERB] | C15: [NOUN/OBJ] [VERB] | C16: [NOUN/OBJ] | C17: [LACUNA] | C18: [PARTICLE] | C19: [LACUNA] | C20: [NOUN/OBJ] [VERB] [DATE/ERA] [DATE/ERA] [DATE/ERA]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘲌𘲚 | `dau.u` | `dau.ü` | `dau.ü` | (the Emperor) Daozong (1055–1101) / *cesarz Daozong (1055–1101)* | B:Lit/Cog |
| 2 | 𘰷𘱶 | `s.ung` | `s.ung` | `s.ung` | ↳ ((the Emperor) Daozong (1055–1101)) / *↳ (cesarz Daozong (1055–1101))* | B:Lit/Cog |
| 3 | 𘬓𘰫𘰥𘮠 | `hur.u.ur.bun` | `hur.u.ür.bun` | `hur.u.ür.bun` | be in charge / administer / *zarządzać / sprawować urząd* | B:Lit/Cog |
| 4 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 5 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 6 | 𘲽𘱤𘬪𘰴𘮠 | `c.i.[NINE].d.bun` | `c.i.[NINE].d.bun` | `c.i.[NINE].d.bun` | [c.i.[NINE].d.bun] | C:PhonoMorph |
| 7 | 𘭘𘳕 | `w.un` | `w.un` | `w.un` | [w.un] | C:PhonoMorph |
| 8 | 𘭝 | `hong` | `hong` | `hong` | Emperor / *Cesarz* | A:Confirmed |
| 9 | 𘬮 | `di` | `di` | `di` | ↳ (Emperor) / *↳ (Cesarz)* | A:Confirmed |
| 10 | 𘬁 | `[ABOVE, NORTH]` | `[ABOVE, NORTH]` | `[ABOVE, NORTH]` | north / above / *północ / góra* | A:Confirmed |
| 11 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 12 | 𘬝𘰍 | `mo.de` | `mö.de` | `mö-de` `[DAT.LOC]` | great / grand / *wielki* | A:Confirmed |
| 13 | 𘯺𘲑𘲫 | `a.ar.un` | `a.ar.un` | `a.ar-un` `[GEN]` | [a.ar] | C:PhonoMorph |
| 14 | 𘰺𘬛𘲢 | `t.iu.ren` | `t.yü.ren` | `t.yü.ren` | reign / rule / govern / *panowanie / rządy* | A:Confirmed |
| 15 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 16 | 𘲝 | `[TWO]` | `[TWO]` | `[TWO]` | two (2) / *dwa (2)* | A:Confirmed |
| 17 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 18 | 𘱥𘱆𘲽 | `x.ui.c` | `x.ui.c` | `x.ui.c` | arrive / reach / *przybyć / dotrzeć* | B:Lit/Cog |
| 19 | 𘰷𘰗𘱸 | `s.mu.en` | `s.mü.en` | `s.mü-en` `[GEN]` | travel, move / *podróżować / wyruszyć* | B:Lit/Cog |
| 20 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 21 | 𘰷𘯺𘲐 | `s.a.ai` | `s.a.ai` | `s.a-ai` `[PST/CVB]` | live somewhere, reside; sit / *mieszkać / siedzieć / przebywać* | B:Lit/Cog |
| 22 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 23 | 𘬜𘭕𘰥𘭽𘬜 | `ei.eu.ur.ge.ei` | `ei.eu.ür.ge.ei` | `ei.eu-ür-ge.ei` `[INS,PST/CVB]` | to move away, change the position / *przenieść (się) / zmienić miejsce* | B:Lit/Cog |
| 24 | 𘱥𘮽𘰺𘲦 | `x.b.t.en` | `x.b.t.en` | `x.b.t.en` | [x.b.t.en] | C:PhonoMorph |
| 25 | 𘰭𘮇𘯣 | `n.ad.bu` | `n.ad.bu` | `n.ad-bu` `[PASS]` | hold audience / attend court / *odbyć audiencję / służyć na dworze* | B:Lit/Cog |
| 26 | 𘮦 | `sio` | `sio` | `sio` | south-west / *południowy zachód* | B:Lit/Cog |
| 27 | 𘬶 | `[WEST]` | `[WEST]` | `[WEST]` | ↳ (south-west) / *↳ (południowy zachód)* | A:Confirmed |
| 28 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 29 | 𘬥𘮒 | `s.ur` | `s.ür` | `s.ür` | provisional / temporary / *tymczasowy / przejściowy* | B:Lit/Cog |
| 30 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 31 | 𘰲 | `[HEAVEN]` | `[HEAVEN]` | `[HEAVEN]` | heaven / imperial / *niebo / cesarski* | A:Confirmed |
| 32 | 𘲑𘭲𘯶𘭞 | `ar.o.o.ho` | `ar.o.o.ho` | `ar.o.o-ho` `[PTCP]` | to unite, to govern, past perfect / *zjednoczyć / rządzić* | B:Lit/Cog |
| 33 | 𘭴𘮒 | `yu.ur` | `yu.ür` | `yu.ür` | first / inaugural (year) / *pierwszy (rok)* | A:Confirmed |
| 34 | 𘲐 | `ai` | `ai` | `ai` | year / *rok* | A:Confirmed |
| 35 | 𘲂 | `[FOUR]` | `[FOUR]` | `[FOUR]` | month 4 / *miesiąc 4* | A:Confirmed |
| 36 | 𘭧 | `[MONTH]` | `[MONTH]` | `[MONTH]` | ↳ (month 4) / *↳ (miesiąc 4)* | A:Confirmed |

### Line 06
> **Detected Phrases / Anchors:** `6` (month 6), `23` (numeral 23), `壬子` (black rat (year))
> **SOV Translation (EN):** [LACUNA] ; [LACUNA] ; white (metal): [{?.HU} = RAT]?-PTCP] ; [LACUNA] ; [hu.üan.[NINE]?-CAUS-PST] ; cloud / winter ; [LACUNA] ; at/in palace hall (dian): sit / to arrive to [pst] of mountain / tomb younger brother of name of a prefecture, Xian [ei.yü.ü?] ; [LACUNA] ; [LACUNA] ; year, month 6, numeral 23: black rat (year) ; [LACUNA] ; blessing / fortune (qudug) ; [LACUNA] ; [LACUNA] ; [o.ju.ha.a?-GEN] ; [LACUNA] ; [LACUNA] ; [LACUNA] ; [t.mü?-PASS] palace ; [LACUNA] ; [ho.üd?-CAUS-PTCP]
> **Tłumaczenie SOV (PL):** [LUKA] ; [LUKA] ; biały (metal): [{?.HU} = RAT]?-PTCP] ; [LUKA] ; [hu.üan.[NINE]?-CAUS-PST] ; chmura / zima ; [LUKA] ; w/przy sala pałacowa (dian): siedzieć / przybyć do [przesz.] góra / grobowiec [GEN] młodszy brat nazwa prefektury (Xian) [GEN] [ei.yü.ü?] ; [LUKA] ; [LUKA] ; rok, miesiąc 6, liczebnik 23: czarny szczur (rok cykliczny) ; [LUKA] ; błogosławieństwo ; [LUKA] ; [LUKA] ; [o.ju.ha.a?-GEN] ; [LUKA] ; [LUKA] ; [LUKA] ; [t.mü?-PASS] pałac ; [LUKA] ; [ho.üd?-CAUS-PTCP]
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [LACUNA] | C3: [DATE/ERA] [VERB] | C4: [LACUNA] | C5: [VERB] | C6: [DATE/ERA] | C7: [LACUNA] | C8: [NOUN/OBJ] [NOUN/OBJ] [VERB] [TITLE/CLAN] [NOUN/OBJ] [NOUN/OBJ] [VERB] | C9: [LACUNA] | C10: [LACUNA] | C11: [DATE/ERA] [DATE/ERA] [DATE/ERA] [VERB] | C12: [LACUNA] | C13: [NOUN/OBJ] | C14: [LACUNA] | C15: [LACUNA] | C16: [NOUN/OBJ] | C17: [LACUNA] | C18: [LACUNA] | C19: [LACUNA] | C20: [NOUN/OBJ] [VERB] | C21: [LACUNA] | C22: [VERB]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 2 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 3 | 𘬈 | `[WHITE]` | `[WHITE]` | `[WHITE]` | white (metal) / *biały (metal)* | A:Confirmed |
| 4 | 𘳆𘲲 | `[{?.HU} = RAT].hu` | `[{?.HU} = RAT].hu` | `[{?.HU} = RAT]-hu` `[PTCP]` | [[{?.HU} = RAT]] | C:PhonoMorph |
| 5 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 6 | 𘲲𘯐𘬪𘱄𘭂𘲐 | `hu.üan.[NINE].l.ha.ai` | `hu.üan.[NINE].l.ha.ai` | `hu.üan.[NINE]-l.ha.ai` `[CAUS-PST]` | [hu.üan.[NINE]] | C:PhonoMorph |
| 7 | 𘭕𘲀 | `eu.ul` | `eu.ul` | `eu.ul` | cloud / winter / *chmura / zima* | B:Lit/Cog |
| 8 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 9 | 𘬊𘲦 | `[MOUNTAIN/TOMB].en` | `[MOUNTAIN/TOMB].en` | `[MOUNTAIN/TOMB]-en` `[GEN]` | mountain / tomb / *góra / grobowiec* | A:Confirmed |
| 10 | 𘭚 | `deu` | `deu` | `deu` | younger brother / *młodszy brat* | A:Confirmed |
| 11 | 𘬘𘭞 | `so.ho` | `so.ho` | `so-ho` `[PTCP]` | sit / reside / hold seat (sa'u-) / *siedzieć / przebywać / zasiadać (sa'u-)* | B:Lit/Cog |
| 12 | 𘰷𘱓𘭛 | `s.ie.en` | `s.ie.en` | `s.ie-en` `[GEN]` | name of a prefecture, Xian / *nazwa prefektury (Xian)* | B:Lit/Cog |
| 13 | 𘬜𘬛𘲚 | `ei.iu.u` | `ei.yü.ü` | `ei.yü.ü` | [ei.yü.ü] | C:PhonoMorph |
| 14 | 𘰺𘱓𘭛𘰍 | `t.ie.en.de` | `t.ie.en.de` | `t.ie.en-de` `[DAT.LOC]` | palace hall (dian) / *sala pałacowa (dian)* | A:Confirmed |
| 15 | 𘱥𘱆𘰣𘭽𘬜 | `x.ui.ri.ge.ei` | `x.ui.ri.ge.ei` | `x.ui.ri-ge.ei` `[PST/CVB]` | to arrive to / *przybyć do* | B:Lit/Cog |
| 16 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 17 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 18 | 𘲐 | `ai` | `ai` | `ai` | year / *rok* | A:Confirmed |
| 19 | 𘭬 | `[SIX]` | `[SIX]` | `[SIX]` | month 6 / *miesiąc 6* | A:Confirmed |
| 20 | 𘭧 | `[MONTH]` | `[MONTH]` | `[MONTH]` | ↳ (month 6) / *↳ (miesiąc 6)* | A:Confirmed |
| 21 | 𘬂 | `[TWENTY]` | `[TWENTY]` | `[TWENTY]` | numeral 23 / *liczebnik 23* | A:Confirmed |
| 22 | 𘯙 | `[THREE]` | `[THREE]` | `[THREE]` | ↳ (numeral 23) / *↳ (liczebnik 23)* | A:Confirmed |
| 23 | 𘯍𘲚 | `yo.u` | `yo.ü` | `yo.ü` | black rat (year) / *czarny szczur (rok cykliczny)* | A:Confirmed |
| 24 | 𘳆𘲲 | `[{?.HU} = RAT].hu` | `[{?.HU} = RAT].hu` | `[{?.HU} = RAT]-hu` `[PTCP]` | ↳ (black rat (year)) / *↳ (czarny szczur (rok cykliczny))* | B:Lit/Cog |
| 25 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 26 | 𘱛𘳑 | `qudug` | `qudug` | `qudug` | blessing / fortune (qudug) / *błogosławieństwo / szczęście (qudug)* | A:Confirmed |
| 27 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 28 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 29 | 𘯶𘲰𘭂𘯺𘮢 | `o.ju.ha.a.an` | `o.ju.ha.a.an` | `o.ju.ha.a-an` `[GEN]` | [o.ju.ha.a] | C:PhonoMorph |
| 30 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 31 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 32 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 33 | 𘱚𘬛𘱫 | `g.iu.ung` | `g.yü.ung` | `g.yü.ung` | palace / *pałac* | B:Lit/Cog |
| 34 | 𘰺𘰗𘳔 | `t.mu.bu` | `t.mü.bu` | `t.mü-bu` `[PASS]` | [t.mü] | C:PhonoMorph |
| 35 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 36 | 𘭞𘱪𘱄𘲲 | `ho.ud.l.hu` | `ho.üd.l.hu` | `ho.üd-l-hu` `[CAUS,PTCP]` | [ho.üd] | C:PhonoMorph |

### Line 07
> **Detected Phrases / Anchors:** `子` (the son was in position to succeed)
> **SOV Translation (EN):** coffin of an emperor ; [LACUNA] ; dragon (chen 辰): prefecture (zhou) mourn state / country [a.?(18BA3)?] empress / lady [t.un.b?-PL-GEN] [x.iu.am?-GEN] ; [LACUNA] ; [LACUNA] ; of unite / make heaven / imperial empress ; [LACUNA] ; to exceed, to surpass [?(18CB7).cen?-AGT/ATTR] [?(18CB7).cen?-AGT/ATTR] ; [LACUNA] ; tomb, grave, mausoleum tomb, grave, mausoleum the son was in position to succeed [u.?(18B79)?] son / child [ACC/GEN] emperor / khagan ; [LACUNA] ; [a.al?-PST/CVB] ; [LACUNA] ; [LACUNA] ; make [pst] / to be by/with five (5)
> **Tłumaczenie SOV (PL):** trumna cesarska ; [LUKA] ; smok (chen 辰): prefektura (zhou) opłakiwać państwo / kraj [a.?(18BA3)?] cesarzowa / pani [t.un.b?-PL-GEN] [x.iu.am?-GEN] ; [LUKA] ; [LUKA] ; zjednoczyć [GEN] / czynić niebo / cesarski cesarzowa ; [LUKA] ; przewyższać / przekraczać [?(18CB7).cen?-AGT/ATTR] [?(18CB7).cen?-AGT/ATTR] ; [LUKA] ; grobowiec / mogiła grobowiec / mogiła syn objął następstwo [u.?(18B79)?] syn / dziecko [ACC/GEN] cesarz / kagan ; [LUKA] ; [a.al?-PST/CVB] ; [LUKA] ; [LUKA] ; czynić [przesz.] / być przez/z pięć (5)
> **SOV Clause Structure:** `C1: [TITLE/CLAN] | C2: [LACUNA] | C3: [TITLE/CLAN] [NOUN/OBJ] [VERB] [NOUN/OBJ] [TITLE/CLAN] [NOUN/OBJ] [NOUN/OBJ] [DATE/ERA] | C4: [LACUNA] | C5: [LACUNA] | C6: [NOUN/OBJ] [VERB] [TITLE/CLAN] [VERB] | C7: [LACUNA] | C8: [NOUN/OBJ] [NOUN/OBJ] [VERB] | C9: [LACUNA] | C10: [TITLE/CLAN] [TITLE/CLAN] [NOUN/OBJ] [NOUN/OBJ] [VERB] [TITLE/CLAN] | C11: [LACUNA] | C12: [VERB] | C13: [LACUNA] | C14: [LACUNA] | C15: [NOUN/OBJ] [VERB] [VERB]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘭊𘰓 | `xo.mu` | `xo.mu` | `xo.mu` | coffin of an emperor / *trumna cesarska* | B:Lit/Cog |
| 2 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 3 | 𘲽𘭕 | `c.eu` | `c.eu` | `c.eu` | prefecture (zhou) / *prefektura (zhou)* | A:Confirmed |
| 4 | 𘱚𘮒 | `g.ur` | `g.ür` | `g.ür` | state / country / *państwo / kraj* | A:Confirmed |
| 5 | 𘱚𘲦𘱄𘱚 | `g.en.l.g` | `g.en.l.g` | `g.en.l.g` | mourn / *opłakiwać* | B:Lit/Cog |
| 6 | 𘯺𘮣 | `a.?(18BA3)` | `a.?(18BA3)` | `a.?(18BA3)` | [UNRESOLVED] / *[NIEROZPOZNANY]* | D:Unres/Gap |
| 7 | 𘱗𘭺 | `neu.e` | `neu.e` | `neu.e` | empress / lady / *cesarzowa / pani* | A:Confirmed |
| 8 | 𘰺𘲫𘮽𘰷𘲫 | `t.un.b.s.un` | `t.un.b.s.un` | `t.un.b-s-un` `[PL,GEN]` | [t.un.b] | C:PhonoMorph |
| 9 | 𘱥𘮡𘯴𘲫 | `x.iu.am.un` | `x.iu.am.un` | `x.iu.am-un` `[GEN]` | [x.iu.am] | C:PhonoMorph |
| 10 | 𘰐 | `lu` | `lu` | `lu` | dragon (chen 辰) / *smok (chen 辰)* | A:Confirmed |
| 11 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 12 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 13 | 𘰲 | `[HEAVEN]` | `[HEAVEN]` | `[HEAVEN]` | heaven / imperial / *niebo / cesarski* | A:Confirmed |
| 14 | 𘭞𘱄𘰕 | `ho.l.n` | `ho.l.n` | `ho-l-n` `[CAUS,GEN]` | unite / gather / join together / *zjednoczyć / zgromadzić / połączyć* | B:Lit/Cog |
| 15 | 𘱥𘭕 | `x.eu` | `x.eu` | `x.eu` | empress / rear / afterward (hou) / *cesarzowa / potem / tylny (hou)* | B:Lit/Cog |
| 16 | 𘭕𘲀 | `eu.ul` | `eu.ul` | `eu.ul` | make / build / perform (üile-) / *czynić / budować / wykonywać (üile-)* | B:Lit/Cog |
| 17 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 18 | 𘲷𘰱 | `?(18CB7).cen` | `?(18CB7).cen` | `?(18CB7)-cen` `[AGT/ATTR]` | [UNRESOLVED] / *[NIEROZPOZNANY]* | D:Unres/Gap |
| 19 | 𘲷𘰱 | `?(18CB7).cen` | `?(18CB7).cen` | `?(18CB7)-cen` `[AGT/ATTR]` | [UNRESOLVED] / *[NIEROZPOZNANY]* | D:Unres/Gap |
| 20 | 𘮧𘲀𘲚 | `p.ul.u` | `p.ul.ü` | `p.ul.ü` | to exceed, to surpass / *przewyższać / przekraczać* | B:Lit/Cog |
| 21 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 22 | 𘯽 | `mu` | `mu` | `mu` | tomb, grave, mausoleum / *grobowiec / mogiła* | B:Lit/Cog |
| 23 | 𘯽 | `mu` | `mu` | `mu` | tomb, grave, mausoleum / *grobowiec / mogiła* | B:Lit/Cog |
| 24 | 𘲚𘭹 | `u.?(18B79)` | `ü.?(18B79)` | `ü.?(18B79)` | [UNRESOLVED] / *[NIEROZPOZNANY]* | D:Unres/Gap |
| 25 | 𘮽𘯛𘱤 | `b.qo.i` | `b.qo.i` | `b.qo-i` `[ACC/GEN]` | son / child / *syn / dziecko* | A:Confirmed |
| 26 | 𘮽𘯛 | `b.qo` | `b.qo` | `b.qo` | the son was in position to succeed / *syn objął następstwo* | A:Confirmed |
| 27 | 𘲜𘬚 | `m.in` | `m.in` | `m.in` | ↳ (the son was in position to succeed) / *↳ (syn objął następstwo)* | A:Confirmed |
| 28 | 𘰷𘰂𘯶𘭞 | `s.bu.o.ho` | `s.bu.o.ho` | `s.bu.o-ho` `[PTCP]` | ↳ (the son was in position to succeed) / *↳ (syn objął następstwo)* | B:Lit/Cog |
| 29 | 𘭅 | `qa` | `qa` | `qa` | emperor / khagan / *cesarz / kagan* | A:Confirmed |
| 30 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 31 | 𘯺𘮅𘭂𘲐 | `a.al.ha.ai` | `a.al.ha.ai` | `a.al-ha.ai` `[PST/CVB]` | [a.al] | C:PhonoMorph |
| 32 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 33 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 34 | 𘬦𘬷𘭲𘮒 | `[FIVE].ka.o.ur` | `[FIVE].ka.o.ür` | `[FIVE].ka.o-ür` `[INS]` | five (5) / *pięć (5)* | A:Confirmed |
| 35 | 𘭕𘲀𘭽𘬜 | `eu.ul.ge.ei` | `eu.ul.ge.ei` | `eu.ul-ge.ei` `[PST/CVB]` | make / build / perform (üile-) / *czynić / budować / wykonywać (üile-)* | B:Lit/Cog |
| 36 | 𘯻 | `a` | `a` | `a` | to be / *być* | B:Lit/Cog |

### Line 08
> **SOV Translation (EN):** accumulate / gather ; [LACUNA] ; [bun?-CAUS-PTCP.GEN] by/with ten thousand (10,000) [ho.a?] [m.ge.c.l.g?] ; [LACUNA] ; of compose / author record / chronicle (pl.) [ACC/GEN] text / document by/with south side of a hill good / noble / virtuous ; [LACUNA] ; text / document
> **Tłumaczenie SOV (PL):** gromadzić / zbierać ; [LUKA] ; [bun?-CAUS-PTCP.GEN] przez/z dziesięć tysięcy (10 000) [ho.a?] [m.ge.c.l.g?] ; [LUKA] ; ułożyć / skomponować [GEN] zapis / kronika (lm.) [ACC/GEN] tekst / dokument przez/z południowe zbocze dobry / szlachetny ; [LUKA] ; tekst / dokument
> **SOV Clause Structure:** `C1: [VERB] | C2: [LACUNA] | C3: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [VERB] | C4: [LACUNA] | C5: [NOUN/OBJ] [NOUN/OBJ] [VERB] [NOUN/OBJ] [NOUN/OBJ] | C6: [LACUNA] | C7: [NOUN/OBJ]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘮊 | `cu` | `cu` | `cu` | accumulate / gather / *gromadzić / zbierać* | B:Lit/Cog |
| 2 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 3 | 𘮾𘮒 | `[TEN THOUSAND].ur` | `[TEN THOUSAND].ür` | `[TEN THOUSAND]-ür` `[INS]` | ten thousand (10,000) / *dziesięć tysięcy (10 000)* | A:Confirmed |
| 4 | 𘭞𘯺 | `ho.a` | `ho.a` | `ho.a` | [ho.a] | C:PhonoMorph |
| 5 | 𘲜𘭽𘲽𘱄𘱚 | `m.ge.c.l.g` | `m.ge.c.l.g` | `m.ge.c.l.g` | [m.ge.c.l.g] | C:PhonoMorph |
| 6 | 𘮠𘱄𘭽𘮈 | `bun.l.ge.en` | `bun.l.ge.en` | `bun-l.ge.en` `[CAUS-PTCP.GEN]` | [bun] | C:PhonoMorph |
| 7 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 8 | 𘭃𘱚𘰷𘭢 | `[RECORD].g.s.ii` | `[RECORD].g.s.ii` | `[RECORD].g-s-ii` `[PL,ACC/GEN]` | record / chronicle / *zapis / kronika* | A:Confirmed |
| 9 | 𘯃𘰫 | `[TEXT].u` | `[TEXT].u` | `[TEXT].u` | text / document / *tekst / dokument* | A:Confirmed |
| 10 | 𘮵𘲚𘲴𘲦 | `[COMPOSE].u.ji.en` | `[COMPOSE].ü.ji.en` | `[COMPOSE].ü-ji-en` `[CVB,GEN]` | compose / author / *ułożyć / skomponować* | A:Confirmed |
| 11 | 𘲱𘲑 | `ja.ar` | `ja.ar` | `ja-ar` `[INS]` | south side of a hill / *południowe zbocze / południe* | B:Lit/Cog |
| 12 | 𘬥𘭛 | `s.en` | `s.en` | `s.en` | good / noble / virtuous / *dobry / szlachetny* | B:Lit/Cog |
| 13 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 14 | 𘯃𘰫 | `[TEXT].u` | `[TEXT].u` | `[TEXT].u` | text / document / *tekst / dokument* | A:Confirmed |

### Line 09
> **SOV Translation (EN):** mourn / lament mourn / lament ; [LACUNA] ; of black ; [LACUNA] ; [hu.a.al.u?] ; [LACUNA] ; not [NEG] way / path / road (mör) ; [LACUNA] ; reign / rule / govern ; [LACUNA] ; [hu.am?] ; [LACUNA] ; bright / shine / moonlight (pl.) / bright / shine / moonlight (pl.) hundred (100) language ; [LACUNA] ; [LACUNA] ; [g.ie.?(18C36).iu?] ; [LACUNA] ; [g.n.ü?-GEN] ; [LACUNA] ; [s.ul.g?-PL] ; [LACUNA] ; was / existed [COP.PST] ; begin(ning) [ACC/GEN] [zü.ge.l.g?]
> **Tłumaczenie SOV (PL):** opłakiwać / smucić się opłakiwać / smucić się ; [LUKA] ; czarny [GEN] ; [LUKA] ; [hu.a.al.u?] ; [LUKA] ; nie [NEG] droga / ścieżka (mör) ; [LUKA] ; panowanie / rządy ; [LUKA] ; [hu.am?] ; [LUKA] ; jasny / świecić / blask (lm.) / jasny / świecić / blask (lm.) sto (100) language ; [LUKA] ; [LUKA] ; [g.ie.?(18C36).iu?] ; [LUKA] ; [g.n.ü?-GEN] ; [LUKA] ; [s.ul.g?-PL] ; [LUKA] ; był [COP.PST] ; początek [ACC/GEN] [zü.ge.l.g?]
> **SOV Clause Structure:** `C1: [VERB] [VERB] | C2: [LACUNA] | C3: [PARTICLE] | C4: [LACUNA] | C5: [NOUN/OBJ] | C6: [LACUNA] | C7: [PARTICLE] [NOUN/OBJ] | C8: [LACUNA] | C9: [VERB] | C10: [LACUNA] | C11: [NOUN/OBJ] | C12: [LACUNA] | C13: [NOUN/OBJ] [NOUN/OBJ] [VERB] [VERB] | C14: [LACUNA] | C15: [LACUNA] | C16: [NOUN/OBJ] | C17: [LACUNA] | C18: [NOUN/OBJ] | C19: [LACUNA] | C20: [NOUN/OBJ] | C21: [LACUNA] | C22: [VERB] | C23: [NOUN/OBJ] [NOUN/OBJ]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘱚𘭺𘰱 | `g.e.cen` | `g.e.cen` | `g.e-cen` `[AGT/ATTR]` | mourn / lament / *opłakiwać / smucić się* | B:Lit/Cog |
| 2 | 𘱚𘭺𘰱 | `g.e.cen` | `g.e.cen` | `g.e-cen` `[AGT/ATTR]` | mourn / lament / *opłakiwać / smucić się* | B:Lit/Cog |
| 3 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 4 | 𘯌𘲫 | `yo.un` | `yö.un` | `yö-un` `[GEN]` | black / *czarny* | B:Lit/Cog |
| 5 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 6 | 𘲲𘯺𘮅𘰫 | `hu.a.al.u` | `hu.a.al.u` | `hu.a.al.u` | [hu.a.al.u] | C:PhonoMorph |
| 7 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 8 | 𘲀 | `ul` | `ul` | `ul` | not [NEG] / *nie [NEG]* | A:Confirmed |
| 9 | 𘬝𘱦 | `mo.er` | `mö.er` | `mö.er` | way / path / road (mör) / *droga / ścieżka (mör)* | A:Confirmed |
| 10 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 11 | 𘰺𘬛𘲢 | `t.iu.ren` | `t.yü.ren` | `t.yü.ren` | reign / rule / govern / *panowanie / rządy* | A:Confirmed |
| 12 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 13 | 𘲲𘯴 | `hu.am` | `hu.am` | `hu.am` | [hu.am] | C:PhonoMorph |
| 14 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 15 | 𘬕𘱞 | `[HUNDRED].j` | `[HUNDRED:jau].j` | `[HUNDRED:jau].j` | hundred (100) / *sto (100)* | A:Confirmed |
| 16 | 𘱥𘱄 | `x.l` | `x.l` | `x.l` | language / *language [EN]* | B:Lit/Cog |
| 17 | 𘬜𘭞𘰷 | `ei.ho.s` | `ei.ho.s` | `ei-ho-s` `[PTCP,PL]` | bright / shine / moonlight / *jasny / świecić / blask* | B:Lit/Cog |
| 18 | 𘬜𘭞𘰷 | `ei.ho.s` | `ei.ho.s` | `ei-ho-s` `[PTCP,PL]` | bright / shine / moonlight / *jasny / świecić / blask* | B:Lit/Cog |
| 19 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 20 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 21 | 𘱚𘱓𘰶𘮡 | `g.ie.?(18C36).iu` | `g.ie.?(18C36).iu` | `g.ie.?(18C36).iu` | [UNRESOLVED] / *[NIEROZPOZNANY]* | D:Unres/Gap |
| 22 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 23 | 𘱚𘰭𘲆𘱸 | `g.n.u.en` | `g.n.ü.en` | `g.n.ü-en` `[GEN]` | [g.n.ü] | C:PhonoMorph |
| 24 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 25 | 𘬥𘲀𘱚𘰷 | `s.ul.g.s` | `s.ul.g.s` | `s.ul.g-s` `[PL]` | [s.ul.g] | C:PhonoMorph |
| 26 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 27 | 𘯺𘲐 | `a.ai` | `a.ai` | `a.ai` | was / existed [COP.PST] / *był [COP.PST]* | A:Confirmed |
| 28 | 𘭔𘭢 | `tu.ii` | `tü.ii` | `tü-ii` `[ACC/GEN]` | begin(ning) / *początek* | B:Lit/Cog |
| 29 | 𘭱𘭽𘱄𘱚 | `zu.ge.l.g` | `zü.ge.l.g` | `zü.ge.l.g` | [zü.ge.l.g] | C:PhonoMorph |

### Line 10
> **Detected Phrases / Anchors:** `先祖` (ancestor; ancestor)
> **SOV Translation (EN):** heaven / imperial ; [LACUNA] ; reign / rule / govern / [mö.o.o?-PTCP] / erect / build / speak by/with ten thousand (10,000) pains (pl.) ; [LACUNA] ; my / of me [1SG.GEN] was hold audience [pass] ; [t.e.b?] [t.ju?-INS] to earth, ground ten thousand (10,000) state / country (pl.) guard emperor / khagan ; [LACUNA] ; [LACUNA] ; ancestor; ancestor script / letter / writing ; [LACUNA] ; [li.ü.ul.b?-GEN] f (?)amous of imperial lineage [s.ge?-GEN] first / inaugural (year) ; [LACUNA] ; a name
> **Tłumaczenie SOV (PL):** niebo / cesarski ; [LUKA] ; panowanie / rządy / [mö.o.o?-PTCP] / wznieść / zbudować / rzec przez/z dziesięć tysięcy (10 000) trud / cierpienie (lm.) ; [LUKA] ; mój [1SG.GEN] został odbyć audiencję [bier.] ; [t.e.b?] [t.ju?-INS] to ziemia / grunt dziesięć tysięcy (10 000) państwo / kraj (lm.) straż / urząd / zarządzać cesarz / kagan ; [LUKA] ; [LUKA] ; przodek pismo / znak / napis ; [LUKA] ; [li.ü.ul.b?-GEN] f (?)amous ród cesarski / koligacja [GEN] [s.ge?-GEN] pierwszy (rok) ; [LUKA] ; imię własne
> **SOV Clause Structure:** `C1: [NOUN/OBJ] | C2: [LACUNA] | C3: [VERB] [VERB] [NOUN/OBJ] [VERB] [NOUN/OBJ] | C4: [LACUNA] | C5: [PARTICLE] [VERB] | C6: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [TITLE/CLAN] | C7: [LACUNA] | C8: [LACUNA] | C9: [NOUN/OBJ] [NOUN/OBJ] | C10: [LACUNA] | C11: [NOUN/OBJ] [NOUN/OBJ] [TITLE/CLAN] [NOUN/OBJ] [DATE/ERA] | C12: [LACUNA] | C13: [VERB]`

| # | Unicode | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss (EN / PL) | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘰲 | `[HEAVEN]` | `[HEAVEN]` | `[HEAVEN]` | heaven / imperial / *niebo / cesarski* | A:Confirmed |
| 2 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 3 | 𘰺𘬛𘲢 | `t.iu.ren` | `t.yü.ren` | `t.yü.ren` | reign / rule / govern / *panowanie / rządy* | A:Confirmed |
| 4 | 𘬝𘭲𘯶𘭞 | `mo.o.o.ho` | `mö.o.o.ho` | `mö.o.o-ho` `[PTCP]` | [mö.o.o] | C:PhonoMorph |
| 5 | 𘮾𘮒 | `[TEN THOUSAND].ur` | `[TEN THOUSAND].ür` | `[TEN THOUSAND]-ür` `[INS]` | ten thousand (10,000) / *dziesięć tysięcy (10 000)* | A:Confirmed |
| 6 | 𘭎 | `ke` | `ke` | `ke` | erect / build / speak / *wznieść / zbudować / rzec* | B:Lit/Cog |
| 7 | 𘲲𘯢 | `hu.as` | `hu.as` | `hu-as` `[PL]` | pains / *trud / cierpienie* | B:Lit/Cog |
| 8 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 9 | 𘲜𘬚 | `m.in` | `m.in` | `m.in` | my / of me [1SG.GEN] / *mój [1SG.GEN]* | A:Confirmed |
| 10 | 𘰭𘮇𘯣 | `n.ad.bu` | `n.ad.bu` | `n.ad-bu` `[PASS]` | hold audience / attend court / *odbyć audiencję / służyć na dworze* | B:Lit/Cog |
| 11 | 𘰺𘭺𘮽 | `t.e.b` | `t.e.b` | `t.e.b` | [t.e.b] | C:PhonoMorph |
| 12 | 𘰺𘲰𘯺𘲑 | `t.ju.a.ar` | `t.ju.a.ar` | `t.ju-a.ar` `[INS]` | [t.ju] | C:PhonoMorph |
| 13 | 𘱥𘲽 | `x.c` | `x.c` | `x.c` | to; to arrive, to reach, best, perfect, apex, extremity / *to; to arrive, to reach, best, perfect, apex, extremity [EN]* | B:Lit/Cog |
| 14 | 𘰨 | `ba` | `ba` | `ba` | earth, ground / *ziemia / grunt* | B:Lit/Cog |
| 15 | 𘯸 | `[TEN THOUSAND]` | `[TEN THOUSAND]` | `[TEN THOUSAND]` | ten thousand (10,000) / *dziesięć tysięcy (10 000)* | A:Confirmed |
| 16 | 𘱚𘮒𘰷 | `g.ur.s` | `g.ür.s` | `g.ür-s` `[PL]` | state / country / *państwo / kraj* | A:Confirmed |
| 17 | 𘬓𘰫 | `hur.u` | `hur.u` | `hur.u` | guard / office / be in charge / *straż / urząd / zarządzać* | B:Lit/Cog |
| 18 | 𘭅 | `qa` | `qa` | `qa` | emperor / khagan / *cesarz / kagan* | A:Confirmed |
| 19 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 20 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 21 | 𘲚𘰥 | `u.ur` | `ü.ür` | `ü.ür` | ancestor; ancestor / *przodek* | A:Confirmed |
| 22 | 𘲐 | `ai` | `ai` | `ai` | ↳ (ancestor; ancestor) / *↳ (przodek)* | A:Confirmed |
| 23 | 𘭖𘱚 | `us.g` | `us.g` | `us.g` | script / letter / writing / *pismo / znak / napis* | A:Confirmed |
| 24 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 25 | 𘭁𘲚𘲀𘮽𘰕 | `li.u.ul.b.n` | `li.ü.ul.b.n` | `li.ü.ul.b-n` `[GEN]` | [li.ü.ul.b] | C:PhonoMorph |
| 26 | 𘮧𘲀𘯟 | `p.ul.uh` | `p.ul.uh` | `p.ul.uh` | f (?)amous / *f (?)amous [EN]* | B:Lit/Cog |
| 27 | 𘮶𘱄𘮽𘰕 | `ho.l.b.n` | `hö.l.b.n` | `hö.l.b-n` `[GEN]` | imperial lineage / allied clan / *ród cesarski / koligacja* | B:Lit/Cog |
| 28 | 𘬥𘭽𘮈 | `s.ge.en` | `s.ge.en` | `s.ge-en` `[GEN]` | [s.ge] | C:PhonoMorph |
| 29 | 𘭴𘮒 | `yu.ur` | `yu.ür` | `yu.ür` | first / inaugural (year) / *pierwszy (rok)* | A:Confirmed |
| 30 | □ | `□` | `□` | `□` | [LACUNA] / *[LUKA]* | D:Unres/Gap |
| 31 | 𘰷𘰂𘯶𘭞 | `s.bu.o.ho` | `s.bu.o.ho` | `s.bu.o-ho` `[PTCP]` | a name / *imię własne* | B:Lit/Cog |
