## Classical Chinese Parallel Confrontation Summary (Strict Blind `-Dao, -Ren`)
- **Chinese Parallel Source:** Chinggeltei et al. (1985) pp. 510-515 (Chinese cover p. 510, text pp. 510-515, 33 lines) (33 lines, 757 chars)
- **Document-Level Parallel Anchor Recovery:** **19/24** (**79.2%**) | **Section-Localized Anchor Recovery:** **13/24** (**54.2%**, 1,000-perm null mean 48.7%, z = 0.71, p = 0.3467)
- **5-Section Thematic Alignment:** Top-1 = **40.0%**, Top-2 = **60.0%**, MRR = **0.617**, Diag–Offdiag Margin z = **1.71** (p = 0.0609, exact 120-perm p = 0.1250)

### 5 Thematic Sections vs Classical Chinese Parallel
| Section | Expected Khitan Lines | Cosine | Rank | Matched Core Themes |
|:---|:---|---:|---:|:---|
| `death_and_burial_dates` | L01–L07 | 0.526 | 2.0/5 | EMPEROR, EMPRESS_DOWAGER, EULOGY_TABLET, HIGH_OFFICE_TITLE, LAMENT_MOURNING, NUM_CALENDAR_AGE, PALACE_HALL_ORDU, SEASONS_SPRING_SUMMER_AUTUMN |
| `dynastic_lineage_and_clan` | L08–L12 | 0.360 | 4.0/5 | DYNASTY_LIAO_KHITAN, EMPEROR, EMPRESS_DOWAGER, HEAVEN_COSMOS, NUM_CALENDAR_AGE |
| `palace_virtues_and_reign` | L13–L22 | 0.556 | 3.0/5 | ANCESTOR_TEMPLE, CLAN_KINSHIP, EMPRESS_DOWAGER, ETERNAL_MYRIAD, LAMENT_MOURNING, NUM_CALENDAR_AGE, SEASONS_SPRING_SUMMER_AUTUMN, TOMB_MAUSOLEUM_BURIAL |
| `lament_and_funeral` | L23–L30 | 0.533 | 1.0/5 | BENEVOLENCE_HARMONY, DEATH_PASSING, ETERNAL_MYRIAD, HEAVEN_COSMOS, HUNT_TRAVEL_MOVEMENT, SEASONS_SPRING_SUMMER_AUTUMN |
| `colophon` | L31–L32 | 0.664 | 1.0/5 | EULOGY_TABLET, HIGH_OFFICE_TITLE, MILITARY_ARMY_GENERAL |

### Benchmark Anchor Recovery Table
| Anchor | Kind | Chinese Parallel | Expected Section | Doc Hit | Sec Hit | Khitan Lines |
|:---|:---|:---|:---|:---:|:---:|:---|
| `ren_liao_state` | dynasty | 皇遼/大中央契丹國 (Imperial Liao / Khitan State) | `dynastic_lineage_and_clan` | ✅ | ✅ | L08, L11, L19, L25, L32 |
| `ren_temple_name` | temple_name | 仁懿 (Empress Renyi) | `death_and_burial_dates` | ❌ | — | — |
| `ren_empress_dowager` | title | 皇太后/皇后 (Empress Dowager / Empress) | `death_and_burial_dates` | ✅ | ✅ | L04, L05, L08, L10, L11, L16 |
| `ren_emperor_daozong` | title | 皇帝 (Emperor (son Daozong / Hongji)) | `death_and_burial_dates` | ✅ | ✅ | L03, L05, L07, L08, L14, L16 |
| `ren_aice` | genre | 哀冊/寶冊 (Imperial Eulogy Tablet) | `colophon` | ✅ | ✅ | L03, L22, L30, L32 |
| `ren_era_dakang` | reign_era | 大康 (Dakang reign era (1075-1084)) | `death_and_burial_dates` | ❌ | — | — |
| `ren_year_2` | calendar | 二年 (Year 2 (1076 CE)) | `death_and_burial_dates` | ✅ | ✅ | L06, L11, L12, L14, L16, L20 |
| `ren_bingchen_dragon` | sexagenary | 丙辰 (Bingchen / Red Dragon year (1076 CE)) | `death_and_burial_dates` | ✅ | — | L11 |
| `ren_month_3_day_6` | calendar | 三月六日 (Month 3 day 6) | `death_and_burial_dates` | ✅ | ✅ | L05, L09, L10, L11, L14, L16 |
| `ren_death_die` | event | 崩 (Imperial passing / died) | `death_and_burial_dates` | ✅ | — | L28 |
| `ren_qingzhou_north_west` | place | 慶州/北別殿/西階 (Qingzhou / North Annex Hall / West Steps) | `death_and_burial_dates` | ✅ | — | L11, L13, L17, L18, L25 |
| `ren_summer_month_6_day_10` | calendar | 夏六月十日 (Summer month 6 day 10) | `death_and_burial_dates` | ✅ | ✅ | L05, L09, L10, L11, L14, L16 |
| `ren_xingling_mausoleum` | place | 興陵/祖陵 (Xingling / Ancestral Mausoleum) | `death_and_burial_dates` | ✅ | ✅ | L03, L12, L15, L16, L17, L18 |
| `ren_son_child` | kinship | 哀子/子育 (Mourning son / child) | `death_and_burial_dates` | ✅ | ✅ | L07, L08, L24, L28 |
| `ren_era_qingning` | reign_era | 清寧 (Qingning reign era (1055-1064, Kane Renyi L5)) | `dynastic_lineage_and_clan` | ✅ | — | L07 |
| `ren_heaven` | concept | 天/高穹 (Heaven) | `dynastic_lineage_and_clan` | ✅ | — | L05, L07, L15, L23, L24 |
| `ren_xiao_maternal_uncles` | clan | 后妃/戚里/蕭氏 (Empress Consort Xiao clan (Maternal Uncles)) | `dynastic_lineage_and_clan` | ✅ | — | L04, L19, L20 |
| `ren_prince_wang` | title | 王侯 (Princes and marquises) | `dynastic_lineage_and_clan` | ❌ | — | — |
| `ren_age_62_khitan` | calendar | 六十二歲 (Age 62 (Khitan Renyi L12, Kane p. 118)) | `dynastic_lineage_and_clan` | ✅ | ✅ | L06, L09, L11, L12, L16, L20 |
| `ren_six_palaces_central` | place | 六宮/中宮 (Six Palaces / Central Palace) | `palace_virtues_and_reign` | ✅ | ✅ | L11, L14, L16, L20, L27 |
| `ren_fifty_years` | numeral | 五十霜 (Fifty years) | `palace_virtues_and_reign` | ❌ | — | — |
| `ren_ancestral_temple` | place | 先廟 (Ancestral Temple) | `palace_virtues_and_reign` | ✅ | ✅ | L03, L05, L16 |
| `ren_autumn_season` | season | 秋 (Autumn) | `lament_and_funeral` | ❌ | — | — |
| `ren_composer_minister_edict` | colophon | 宰臣/奉敕撰 (Minister / composed by imperial command) | `colophon` | ✅ | ✅ | L14, L22, L32 |

---

# Interlinear Edition: Epitaph_for_Empress_Renyi
*Fresh blind_test_v3: Empress Renyi Imperial Eulogy (1076 CE, 443 blocks) — Reader v3 Strict Blind (-Dao, -Ren) vs Classical Chinese Parallel*

## Readability & Provenance Summary
- **Reader Mode:** `strict_blind` (excluded sigla: `Dao, Ren`) | **Contextual WSD v3:** `enabled` (37 blocks disambiguated, 5 honest ambiguous tags)
- **Lines:** 32 | **Legible Blocks:** 443 | **Lacuna Slots:** 122 | **Grapheme Tokens:** 1093
- **Token-Level Readability:** 1071/1093 (**97.99%**)
- **Block Confidence Tiers:** Tier A (Confirmed): **145** (32.7%) · Tier B (Lit./Cognate): **123** (27.8%) · Tier C (Phono/Morph): **153** (34.5%) · Tier D (Unresolved/Gap): **22** (5.0%) · **Semantic A+B: 60.5%**
- **Multi-block Phrases Detected:** 20 | **`qudug` Ligatures:** 3 | **EXP12 Conflict Flags (`!`):** 6
- **Unicode Display Note:** Khitan Small Script characters (`U+18B00–U+18CFF`, Unicode 13.0) require a local KSS font (e.g., `assets/fonts/KhitanSmallLinear.ttf` or *Noto Sans Khitan Small Script*) to render visually in web browsers; exact Unicode codepoints are listed inline alongside each block.

### Line 01
> **SOV Clause Translation:** [LACUNA] ; [LACUNA] ; [hong?]
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [LACUNA] | C3: [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 3 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | [hong] | C:PhonoMorph |

### Line 02
> **SOV Clause Translation:** [LACUNA] ; sadness, mourning text / document
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [NOUN/OBJ] [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | 𘱚𘲦𘲫 `18C5A 18CA6 18CAB` | `g.en.un` | `g.en.un` | `g.en.un` | sadness, mourning | B:Lit/Cog |
| 3 | 𘯃𘰫 `18BC3 18C2B` | `[TEXT].u` | `[TEXT].u` | `[TEXT].u` | text / document | A:Confirmed |

### Line 03
> **Detected Phrases / Anchors:** `皇帝` (Emperor)
> **SOV Clause Translation:** [x.i.ing?] temple-name (-zong) of Emperor ; [LACUNA] ; [LACUNA] ; [hong?] ; [LACUNA] ; of mountain / tomb [g.yü?-PL-PL] ; [LACUNA] ; [LACUNA] ; the title of the taishi of Chalaán (pl.) of record / chronicle text / document ; [LACUNA] ; temple-name (-zong)
> **SOV Clause Structure:** `C1: [NOUN/OBJ] [TITLE/CLAN] [TITLE/CLAN] | C2: [LACUNA] | C3: [LACUNA] | C4: [NOUN/OBJ] | C5: [LACUNA] | C6: [NOUN/OBJ] [NOUN/OBJ] | C7: [LACUNA] | C8: [LACUNA] | C9: [TITLE/CLAN] [NOUN/OBJ] [NOUN/OBJ] | C10: [LACUNA] | C11: [TITLE/CLAN]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘱥𘱤𘮰 `18C65 18C64 18BB0` | `x.i.ing` | `x.i.ing` | `x.i.ing` | [x.i.ing] | C:PhonoMorph |
| 2 | 𘰷𘱶 `18C37 18C76` | `s.ung` | `s.ung` | `s.ung` | temple-name (-zong) / person | B:Lit/Cog |
| 3 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | Emperor | A:Confirmed |
| 4 | 𘬮𘲦 `18B2E 18CA6` | `di.en` | `di.en` | `di-en` `[GEN]` | ↳ (Emperor) | A:Confirmed |
| 5 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 6 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 7 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | [hong] | C:PhonoMorph |
| 8 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 9 | 𘬊𘲦 `18B0A 18CA6` | `[MOUNTAIN/TOMB].en` | `[MOUNTAIN/TOMB].en` | `[MOUNTAIN/TOMB]-en` `[GEN]` | mountain / tomb | A:Confirmed |
| 10 | 𘱚𘬛𘱪𘯨 `18C5A 18B1B 18C6A 18BE8` | `g.iu.ud.ud` | `g.yü.üd.ud` | `g.yü-üd-ud` `[PL,PL]` | [g.yü] | C:PhonoMorph |
| 11 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 12 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 13 | 𘯲𘯺𘱪 `18BF2 18BFA 18C6A` | `car.a.ud` | `car.a.üd` | `car.a-üd` `[PL]` | the title of the taishi of Chalaán | B:Lit/Cog |
| 14 | 𘭃𘱚𘱸 `18B43 18C5A 18C78` | `[RECORD].g.en` | `[RECORD].g.en` | `[RECORD].g-en` `[GEN]` | record / chronicle | A:Confirmed |
| 15 | 𘯃𘰫 `18BC3 18C2B` | `[TEXT].u` | `[TEXT].u` | `[TEXT].u` | text / document | A:Confirmed |
| 16 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 17 | 𘰷𘱶 `18C37 18C76` | `s.ung` | `s.ung` | `s.ung` | temple-name (-zong) / person | B:Lit/Cog |

### Line 04
> **Detected Phrases / Anchors:** `皇太后` (Empress Dowager)
> **SOV Clause Translation:** [LACUNA] ; [LACUNA] ; Empress Dowager Yelü (imperial clan) [ACC/GEN] of hold audience [hong?] ; [?(18C07).ka.i?-ACC/GEN]
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [LACUNA] | C3: [NOUN/OBJ] [TITLE/CLAN] [TITLE/CLAN] [VERB] | C4: [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 3 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | [hong] | C:PhonoMorph |
| 4 | 𘲈 `18C88` | `tai` | `tai` | `tai` | Empress Dowager | A:Confirmed |
| 5 | 𘰬 `18C2C` | `heu` | `heu` | `heu` | ↳ (Empress Dowager) | A:Confirmed |
| 6 | 𘬜𘭪𘲚𘱪𘱤 `18B1C 18B6A 18C9A 18C6A 18C64` | `ei.ra.u.ud.i` | `ei.ra.ü.üd.i` | `ei.ra.ü.üd-i` `[ACC/GEN]` | Yelü (imperial clan) | A:Confirmed |
| 7 | 𘰭𘮇𘯣𘲦 `18C2D 18B87 18BE3 18CA6` | `n.ad.bu.en` | `n.ad.bu.en` | `n.ad-bu-en` `[PASS,GEN]` | hold audience / attend court | B:Lit/Cog |
| 8 | 𘰇𘬷𘱤 `18C07 18B37 18C64` | `?(18C07).ka.i` | `?(18C07).ka.i` | `?(18C07).ka-i` `[ACC/GEN]` | [UNRESOLVED] | D:Unres/Gap |

### Line 05
> **Detected Phrases / Anchors:** `皇帝` (Emperor), `皇帝` (Emperor)
> **SOV Clause Translation:** [LACUNA] ; [LACUNA] ; temple-name (-zong) by/with title; title heaven / imperial of Emperor empress / khatun of people; people ; [LACUNA] ; [LACUNA] ; of month / moon: of Emperor [s.ge?-CAUS-PTCP] a person [a.ha.an?-INS] [zo.bai?] [?(18B0E)?] of vice, deputy [ja.ri?-PL] of army / commandery (jun) [s.nai?] [m.ren?] ; [LACUNA] ; [LACUNA] ; [c.l.uh?] separate, discrete, detachment [ia.qudug.n.[ABOVE, NORTH]?]
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [LACUNA] | C3: [TITLE/CLAN] [NOUN/OBJ] [VERB] [TITLE/CLAN] [TITLE/CLAN] [NOUN/OBJ] | C4: [LACUNA] | C5: [LACUNA] | C6: [NOUN/OBJ] [TITLE/CLAN] [VERB] [NOUN/OBJ] [NOUN/OBJ] [DATE/ERA] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] | C7: [LACUNA] | C8: [LACUNA] | C9: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 3 | 𘰷𘱶 `18C37 18C76` | `s.ung` | `s.ung` | `s.ung` | temple-name (-zong) / person | B:Lit/Cog |
| 4 | 𘰲 `18C32` | `[HEAVEN]` | `[HEAVEN]` | `[HEAVEN]` | heaven / imperial | A:Confirmed |
| 5 | 𘰫𘱮𘱄𘭂𘯺𘲑 `18C2B 18C6E 18C44 18B42 18BFA 18C91` | `u.e.l.ha.a.ar` | `u.e.l.ha.a.ar` | `u.e-l.ha-a.ar` `[CAUS,INS]` | title; title | B:Lit/Cog |
| 6 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | Emperor | A:Confirmed |
| 7 | 𘬮𘲦 `18B2E 18CA6` | `di.en` | `di.en` | `di-en` `[GEN]` | ↳ (Emperor) | A:Confirmed |
| 8 | 𘱙 `18C59` | `qatun` | `qatun` | `qatun` | empress / khatun | A:Confirmed |
| 9 | 𘲫𘰭 `18CAB 18C2D` | `un.n` | `un.n` | `un-n` `[GEN]` | people; people | B:Lit/Cog |
| 10 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 11 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 12 | 𘯢𘲑 `18BE2 18C91` | `as.ar` | `as.ar` | `as.ar` | a person | A:Confirmed |
| 13 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | Emperor | A:Confirmed |
| 14 | 𘬮𘲦 `18B2E 18CA6` | `di.en` | `di.en` | `di-en` `[GEN]` | ↳ (Emperor) | A:Confirmed |
| 15 | 𘰷𘱯𘱄𘭂𘯺𘮢 `18C37 18C6F 18C44 18B42 18BFA 18BA2` | `s.ge.l.ha.a.an` | `s.ge.l.ha.a.an` | `s.ge-l.ha.a.an` `[CAUS-PTCP]` | [s.ge] | C:PhonoMorph |
| 16 | 𘯺𘭂𘮢𘱦 `18BFA 18B42 18BA2 18C66` | `a.ha.an.er` | `a.ha.an.er` | `a.ha.an-er` `[INS]` | [a.ha.an] | C:PhonoMorph |
| 17 | 𘯹𘯝 `18BF9 18BDD` | `zo.bai` | `zo.bai` | `zo.bai` | [zo.bai] | C:PhonoMorph |
| 18 | 𘭧𘲦 `18B67 18CA6` | `[MONTH].en` | `[MONTH].en` | `[MONTH]-en` `[GEN]` | month / moon | A:Confirmed |
| 19 | 𘬎 `18B0E` | `?(18B0E)` | `?(18B0E)` | `?(18B0E)` | [UNRESOLVED] | D:Unres/Gap |
| 20 | 𘰩𘳕 `18C29 18CD5` | `pu.un` | `pu.un` | `pu-un` `[GEN]` | vice, deputy | B:Lit/Cog |
| 21 | 𘲱𘰣𘱪 `18CB1 18C23 18C6A` | `ja.ri.ud` | `ja.ri.üd` | `ja.ri-üd` `[PL]` | [ja.ri] | C:PhonoMorph |
| 22 | 𘱚𘳕𘲦 `18C5A 18CD5 18CA6` | `g.un.en` | `g.un.en` | `g.un-en` `[GEN]` | army / commandery (jun) | A:Confirmed |
| 23 | 𘬥𘱘 `18B25 18C58` | `s.nai` | `s.nai` | `s.nai` | [s.nai] | C:PhonoMorph |
| 24 | 𘲜𘲢 `18C9C 18CA2` | `m.ren` | `m.ren` | `m.ren` | [m.ren] | C:PhonoMorph |
| 25 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 26 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 27 | 𘲽𘱄𘯟 `18CBD 18C44 18BDF` | `c.l.uh` | `c.l.uh` | `c.l.uh` | [c.l.uh] | C:PhonoMorph |
| 28 | 𘰷𘮾 `18C37 18BBE` | `s.[TEN THOUSAND]` | `s.[TEN THOUSAND]` | `s.[TEN THOUSAND]` | separate, discrete, detachment | B:Lit/Cog |
| 29 | 𘱛𘳒𘰕𘬁 `18C5B 18CD2 18C15 18B01` | `ia.qudug.n.[ABOVE, NORTH]` | `ia.qudug.n.[ABOVE, NORTH]` | `ia.qudug.n.[ABOVE, NORTH]` | [ia.qudug.n.[ABOVE, NORTH]] | C:PhonoMorph |

### Line 11
> **Detected Phrases / Anchors:** `皇太后` (Empress Dowager (皇太后) [Liao-LMC~0.94]), `3` (month 3), `干支` (white rooster [sexagenary]), `春捺钵` (spring camp, spring nabo)
> **SOV Clause Translation:** Empress Dowager (皇太后) ; [LACUNA] ; [t.?(18B90).ri.de?-DAT.LOC] ; [LACUNA] ; [c.?(18C9B).ul.u.ji?-CVB] [p.o.ju.ha.al?-GEN] ; [LACUNA] ; reign / rule / govern two (2) ; [LACUNA] ; [?(18C11)?] year month 3 [l.ung.y?] dragon (chen 辰) half / mid-month six (6) ; [LACUNA] ; white rooster [sexagenary]: was spring camp, spring nabo [pass] ordo-palace ; [g.eu?] [m.uh?-PL]
> **SOV Clause Structure:** `C1: [DATE/ERA] | C2: [LACUNA] | C3: [NOUN/OBJ] | C4: [LACUNA] | C5: [VERB] [NOUN/OBJ] | C6: [LACUNA] | C7: [VERB] [NOUN/OBJ] | C8: [LACUNA] | C9: [NOUN/OBJ] [DATE/ERA] [DATE/ERA] [NOUN/OBJ] [DATE/ERA] [DATE/ERA] [NOUN/OBJ] | C10: [LACUNA] | C11: [DATE/ERA] [NOUN/OBJ] [VERB] | C12: [NOUN/OBJ] [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘭝 `18B5D` | `hong` | `hong` | `hong` | Empress Dowager (皇太后) [Liao-LMC~0.94] | B:Lit/Cog |
| 2 | 𘲈 `18C88` | `tai` | `tai` | `tai` | ↳ (Empress Dowager (皇太后) [Liao-LMC~0.94]) | A:Confirmed |
| 3 | 𘱥𘳕 `18C65 18CD5` | `x.un` | `x.un` | `x.un` | ↳ (Empress Dowager (皇太后) [Liao-LMC~0.94]) | B:Lit/Cog |
| 4 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 5 | 𘰺𘮐𘭗𘰍 `18C3A 18B90 18B57 18C0D` | `t.?(18B90).ri.de` | `t.?(18B90).ri.de` | `t.?(18B90).ri-de` `[DAT.LOC]` | [UNRESOLVED] | D:Unres/Gap |
| 6 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 7 | 𘲽𘲛𘲀𘲆𘲳 `18CBD 18C9B 18C80 18C86 18CB3` | `c.?(18C9B).ul.u.ji` | `c.?(18C9B).ul.ü.ji` | `c.?(18C9B).ul.ü-ji` `[CVB]` | [UNRESOLVED] | D:Unres/Gap |
| 8 | 𘮧𘯶𘲰𘭂𘮅𘲫 `18BA7 18BF6 18CB0 18B42 18B85 18CAB` | `p.o.ju.ha.al.un` | `p.o.ju.ha.al.un` | `p.o.ju.ha.al-un` `[GEN]` | [p.o.ju.ha.al] | C:PhonoMorph |
| 9 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 10 | 𘰺𘬛𘲢 `18C3A 18B1B 18CA2` | `t.iu.ren` | `t.yü.ren` | `t.yü.ren` | reign / rule / govern | A:Confirmed |
| 11 | 𘲝 `18C9D` | `[TWO]` | `[TWO]` | `[TWO]` | two (2) | A:Confirmed |
| 12 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 13 | 𘰑 `18C11` | `?(18C11)` | `?(18C11)` | `?(18C11)` | [UNRESOLVED] | D:Unres/Gap |
| 14 | 𘲐 `18C90` | `ai` | `ai` | `ai` | year | A:Confirmed |
| 15 | 𘯙 `18BD9` | `[THREE]` | `[THREE]` | `[THREE]` | month 3 | A:Confirmed |
| 16 | 𘭧 `18B67` | `[MONTH]` | `[MONTH]` | `[MONTH]` | ↳ (month 3) | A:Confirmed |
| 17 | 𘱄𘱶𘭨 `18C44 18C76 18B68` | `l.ung.y` | `l.ung.y` | `l.ung.y` | [l.ung.y] | C:PhonoMorph |
| 18 | 𘰐 `18C10` | `lu` | `lu` | `lu` | dragon (chen 辰) | A:Confirmed |
| 19 | 𘭞𘱄𘮠 `18B5E 18C44 18BA0` | `ho.l.bun` | `ho.l.bun` | `ho.l.bun` | half / mid-month | A:Confirmed |
| 20 | 𘭬 `18B6C` | `[SIX]` | `[SIX]` | `[SIX]` | six (6) | A:Confirmed |
| 21 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 22 | 𘬈 `18B08` | `[WHITE]` | `[WHITE]` | `[WHITE]` | white rooster [sexagenary] | A:Confirmed |
| 23 | 𘰺𘯛𘯺 `18C3A 18BDB 18BFA` | `t.qo.a` | `t.qo.a` | `t.qo.a` | ↳ (white rooster [sexagenary]) | A:Confirmed |
| 24 | 𘱵𘲚 `18C75 18C9A` | `ordu.u` | `ordu.ü` | `ordu.ü` | ordo-palace | B:Lit/Cog |
| 25 | 𘰬𘮒 `18C2C 18B92` | `heu.ur` | `heu.ür` | `heu-ür` `[INS]` | spring camp, spring nabo | B:Lit/Cog |
| 26 | 𘰭𘮇𘯣 `18C2D 18B87 18BE3` | `n.ad.bu` | `n.ad.bu` | `n.ad-bu` `[PASS]` | ↳ (spring camp, spring nabo) | B:Lit/Cog |
| 27 | 𘱚𘭕 `18C5A 18B55` | `g.eu` | `g.eu` | `g.eu` | [g.eu] | C:PhonoMorph |
| 28 | 𘲜𘯟𘱪 `18C9C 18BDF 18C6A` | `m.uh.ud` | `m.uh.üd` | `m.uh-üd` `[PL]` | [m.uh] | C:PhonoMorph |

### Line 12
> **SOV Clause Translation:** [LACUNA] ; [ad?-PASS] / was / existed [COP.PST] mountain (shan) ; by/with age / years of life sixty (60)
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [NOUN/OBJ] [VERB] [VERB] | C3: [DATE/ERA] [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | 𘰷𘯺𘮢 `18C37 18BFA 18BA2` | `s.a.an` | `s.a.an` | `s.a.an` | mountain (shan) | A:Confirmed |
| 3 | 𘮇𘳔 `18B87 18CD4` | `ad.bu` | `ad.bu` | `ad-bu` `[PASS]` | [ad] | C:PhonoMorph |
| 4 | 𘯺𘲐 `18BFA 18C90` | `a.ai` | `a.ai` | `a.ai` | was / existed [COP.PST] | A:Confirmed |
| 5 | 𘭕𘮒 `18B55 18B92` | `eu.ur` | `eu.ür` | `eu-ür` `[INS]` | age / years of life | A:Confirmed |
| 6 | 𘱌 `18C4C` | `[SIXTY]` | `[SIXTY]` | `[SIXTY]` | sixty (60) | A:Confirmed |

### Line 13
> **Detected Phrases / Anchors:** `北西` (North-West)
> **SOV Clause Translation:** [LACUNA] ; to arrive to [pst] body / oneself / in person [x.i.ing?] [c.eu.g?-ACC/GEN] North-West ; [s.?(18C52).en.de?-DAT.LOC]: erect / build / speak (pl.) [pst] [en?-GEN] [du.ü?]
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [VERB] | C3: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [VERB]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | 𘮶 `18BB6` | `ho` | `hö` | `hö` | body / oneself / in person | B:Lit/Cog |
| 3 | 𘱥𘱤𘮰 `18C65 18C64 18BB0` | `x.i.ing` | `x.i.ing` | `x.i.ing` | [x.i.ing] | C:PhonoMorph |
| 4 | 𘲽𘭕𘱚𘱤 `18CBD 18B55 18C5A 18C64` | `c.eu.g.i` | `c.eu.g.i` | `c.eu.g-i` `[ACC/GEN]` | [c.eu.g] | C:PhonoMorph |
| 5 | 𘬁 `18B01` | `[ABOVE, NORTH]` | `[ABOVE, NORTH]` | `[ABOVE, NORTH]` | North-West | A:Confirmed |
| 6 | 𘬶 `18B36` | `[WEST]` | `[WEST]` | `[WEST]` | ↳ (North-West) | A:Confirmed |
| 7 | 𘱥𘱆𘰣𘱯𘬜 `18C65 18C46 18C23 18C6F 18B1C` | `x.ui.ri.ge.ei` | `x.ui.ri.ge.ei` | `x.ui.ri-ge.ei` `[PST/CVB]` | to arrive to | B:Lit/Cog |
| 8 | 𘱸𘲵 `18C78 18CB5` | `en.on` | `en.on` | `en-on` `[GEN]` | [en] | C:PhonoMorph |
| 9 | 𘰻𘲚 `18C3B 18C9A` | `du.u` | `du.ü` | `du.ü` | [du.ü] | C:PhonoMorph |
| 10 | 𘰷𘱒𘭛𘰍 `18C37 18C52 18B5B 18C0D` | `s.?(18C52).en.de` | `s.?(18C52).en.de` | `s.?(18C52).en-de` `[DAT.LOC]` | [UNRESOLVED] | D:Unres/Gap |
| 11 | 𘭎𘰴𘭂𘲐 `18B4E 18C34 18B42 18C90` | `ke.d.ha.ai` | `ke.d.ha.ai` | `ke-d-ha.ai` `[PL,PST/CVB]` | erect / build / speak | B:Lit/Cog |

### Line 31
> **SOV Clause Translation:** [LACUNA] ; also / then / aged [gio.o.ü?-CVB] heir of from this; from oneself image, portrait ; [LACUNA] ; [s.un?] ten thousand (10,000) [?(18C92)?] dynasty, 2. generation, age, era ; [LACUNA] ; [ke.[NINE]?] the title of the taishi of Chalaán imperial grace (pl.) people; people
> **SOV Clause Structure:** `C1: [LACUNA] | C2: [NOUN/OBJ] [PARTICLE] [VERB] [NOUN/OBJ] [NOUN/OBJ] | C3: [LACUNA] | C4: [NOUN/OBJ] [NOUN/OBJ] [NOUN/OBJ] [DATE/ERA] | C5: [LACUNA] | C6: [NOUN/OBJ] [TITLE/CLAN] [NOUN/OBJ] [NOUN/OBJ]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 2 | 𘮒 `18B92` | `ur` | `ür` | `ür` | heir | B:Lit/Cog |
| 3 | 𘲭 `18CAD` | `giu` | `giu` | `giu` | also / then / aged | A:Confirmed |
| 4 | 𘲻𘭲𘲚𘲳 `18CBB 18B72 18C9A 18CB3` | `gio.o.u.ji` | `gio.o.ü.ji` | `gio.o.ü-ji` `[CVB]` | [gio.o.ü] | C:PhonoMorph |
| 5 | 𘱑𘱸 `18C51 18C78` | `em.en` | `em.en` | `em-en` `[GEN]` | from this; from oneself | B:Lit/Cog |
| 6 | 𘲫𘯌 `18CAB 18BCC` | `un.yo` | `un.yö` | `un.yö` | image, portrait | B:Lit/Cog |
| 7 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 8 | 𘰷𘲏 `18C37 18C8F` | `s.un` | `s.un` | `s.un` | [s.un] | C:PhonoMorph |
| 9 | 𘯸 `18BF8` | `[TEN THOUSAND]` | `[TEN THOUSAND]` | `[TEN THOUSAND]` | ten thousand (10,000) | A:Confirmed |
| 10 | 𘲒 `18C92` | `?(18C92)` | `?(18C92)` | `?(18C92)` | [UNRESOLVED] | D:Unres/Gap |
| 11 | 𘰭𘲵 `18C2D 18CB5` | `n.on` | `n.on` | `n.on` | dynasty, 2. generation, age, era | B:Lit/Cog |
| 12 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 13 | 𘭎𘬪 `18B4E 18B2A` | `ke.[NINE]` | `ke.[NINE]` | `ke.[NINE]` | [ke.[NINE]] | C:PhonoMorph |
| 14 | 𘯲𘯺 `18BF2 18BFA` | `car.a` | `car.a` | `car.a` | the title of the taishi of Chalaán | B:Lit/Cog |
| 15 | 𘱥𘰷𘱯𘱪 `18C65 18C37 18C6F 18C6A` | `x.s.ge.ud` | `x.s.ge.üd` | `x.s.ge-üd` `[PL]` | imperial grace / favor (kesig) | B:Lit/Cog |
| 16 | 𘲏 `18C8F` | `un` | `un` | `un` | people; people | B:Lit/Cog |

### Line 32
> **SOV Clause Translation:** [s.ang?] ; [LACUNA] ; [s.un?] of script / letter / writing ; [LACUNA] ; guard ; [LACUNA] ; official, minister; state man to exist, to be somewhere, feminine vice, deputy edict / order / measure ; [LACUNA] ; by/with compose / author
> **SOV Clause Structure:** `C1: [NOUN/OBJ] | C2: [LACUNA] | C3: [NOUN/OBJ] [NOUN/OBJ] | C4: [LACUNA] | C5: [NOUN/OBJ] | C6: [LACUNA] | C7: [TITLE/CLAN] [VERB] [NOUN/OBJ] [NOUN/OBJ] | C8: [LACUNA] | C9: [VERB]`

| # | Unicode (Codepoints) | Kane (2009) | Revised (`/ö,ü/`) | Morphology | Gloss | Tier |
|---:|:---:|:---|:---|:---|:---|:---|
| 1 | 𘬥𘰆 `18B25 18C06` | `s.ang` | `s.ang` | `s.ang` | [s.ang] | C:PhonoMorph |
| 2 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 3 | 𘬥𘲏 `18B25 18C8F` | `s.un` | `s.un` | `s.un` | [s.un] | C:PhonoMorph |
| 4 | 𘭖𘱚𘲦 `18B56 18C5A 18CA6` | `us.g.en` | `us.g.en` | `us.g-en` `[GEN]` | script / letter / writing | A:Confirmed |
| 5 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 6 | 𘬓𘰫 `18B13 18C2B` | `hur.u` | `hur.u` | `hur.u` | guard / office / be in charge | B:Lit/Cog |
| 7 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 8 | 𘮪𘲚𘯥 `18BAA 18C9A 18BE5` | `pu.u.ku` | `pu.ü.ku` | `pu.ü.ku` | official, minister; state man | B:Lit/Cog |
| 9 | 𘲽𘲦 `18CBD 18CA6` | `c.en` | `c.en` | `c.en` | to exist, to be somewhere, feminine | B:Lit/Cog |
| 10 | 𘰩 `18C29` | `pu` | `pu` | `pu` | vice, deputy | B:Lit/Cog |
| 11 | 𘮛𘱀 `18B9B 18C40` | `k.em` | `k.em` | `k.em` | edict / order / measure | A:Confirmed |
| 12 | `[LACUNA □]` | `□` | `□` | `□` | [LACUNA] | D:Unres/Gap |
| 13 | 𘮵𘯺𘲑 `18BB5 18BFA 18C91` | `[COMPOSE].a.ar` | `[COMPOSE].a.ar` | `[COMPOSE]-a.ar` `[INS]` | compose / author | A:Confirmed |
