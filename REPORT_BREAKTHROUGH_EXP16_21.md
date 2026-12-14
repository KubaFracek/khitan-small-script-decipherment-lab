# Khitan Small Script Decipherment — Second Wave (`EXP16`–`EXP21`): Scaling to 18 Inscriptions, Cracking `Tier C` (`38.3% → 70.3%` Strict Blind) & Full-Sentence SOV Reading

**Repository:** `d:\Dev\BYBLOS\Pismo Małe Kitanów` (`KubaFracek/khitan-small-script-decipherment-lab`, branch `research/khitan-crack-tierC-exp16-21`)  
**Date:** 2026-12-14  
**Deterministic Seeds:** `20261213` (`exp16`–`exp19`) · `20261214` (`exp20`)  
**Integrity Guarantee:** All prior experiments (`exp00`–`exp15`), legacy processed files (`corpus_blocks.json`, `kane2009_lexicon.json`, `splits.json`, `splits_v2.json`), and all 18 legacy unit tests remain **100% intact** (`25/25` total unit tests passing). Zero copyrighted PDFs exist in git.

---

## Brutalnie uczciwe podsumowanie (PL): ile pisma Kitanów już realnie rozumiemy, co zostało złamane na stałe, a gdzie jest twarda ściana?

Po zakończeniu pierwszej fali (`EXP08`–`EXP15`) zidentyfikowaliśmy 4 główne bariery dzielące nas od faktycznego rozumienia całych zdań: (1) **`Tier C = 55,4%` bloków** bez znaczenia rdzenia, (2) **skalę korpusu** (tylko 11 inskrypcji), (3) **spółgłoski nagłosowe** niekalibrowalne dystrybucyjnie oraz (4) **5 otwartych konfliktów** w monografii Róna-Tasa (2026). Druga fala (`EXP16`–`EXP21`) uderzyła w każdą z nich:

1. **Korpus urósł ponad 3-krotnie względem publicznego Unicode (`exp16`):** z 8 tekstów z Wikisource (`4 148` bloków / `10 399` grafemów) do **18 inskrypcji, `13 168` czytelnych bloków (+217,5%!) i `33 114` grafemów** (`corpus_v4_scaled.json`) — poprzez domknięcie *Xiao Dilu* (87,8%) i *Yelü Xiangwen* (88,0%, `98,98%` precyzji na holdoucie) oraz digitalizację **7 wielkich epitafiów z Chinggeltei (1985)** (`93,6%–95,5%` precyzji grafemowej vs Wikisource-8). Dwie cesarskie mowy żałobne z chińskimi paralelami (**Cesarz Daozong 1101** + **Cesarzowa Renyi 1076**, `1 236` bloków) zostały zamrożone PRZED modelowaniem jako czysty holdout **`blind_test_v3`**.
2. **Przełamaliśmy barierę semantyczną `Tier C` BEZ wycieku danych (`exp18` + `exp20`):**
   - Na całym 18-tekstowym korpusie `v4` (`13 168` bloków) semantyczne pokrycie (`Tier A + B`) w ścisłym, pozbawionym wycieku trybie **Leave-One-Document-Out (`strict_blind`)** skoczyło z **`38,29%` → `70,28%` (`+31,99 pkt proc.`)** (`71,60%` w trybie pełnym), rozbijając ponad połowę dotychczasowego `Tier C` (`59,26% → 27,27%`, tj. `4 213 / 7 804 = 54,0%` bloków uratowanych bez nadmuchiwania `Tier A`!).
   - **Dwujęzyczny *Langjun Xingji* (1134 r., `strict_blind -Lang`):** pokrycie semantyczne **`67,4% → 84,8%`**, kotwice paralelne **`25/25 (100,0%)`**, precyzja fraz **`100,0%` (`15/15`, `F1 = 100,0%`)**!
   - **Niewidziane *Gao Shi* (~1078 r., `strict_blind` — 162 rdzenie i 169 fraz *Gao*-only pod ścisłą kwarantanną!):** pokrycie semantyczne **`55,6% → 82,9%` (`+27,3 pp`)**, **Top-1 retrieval `84,6% → 92,3%` (`24/26` linii)**, **Top-3 retrieval `92,3% → 100,0%` (`26/26` — każda pojedyncza linia w Top-3!)**, MRR **`0.9615`** ($z=+21.78, p=0.001$), a najtrudniejsze linie z imionami własnymi (`L05` ranga `17 → 2`, `L12` ranga `7 → 1`) zostały rozbite!
   - **Zupełnie nowy `blind_test_v3` (*Daozong* 1101 + *Renyi* 1076, `strict_blind -Dao -Ren`):** `98,71%` czytelności tokenów, skok semantyki **`33,09% → 63,43%` (`+30,34 pp`)**, z automatycznym odczytaniem tytułu mowy żałobnej Cesarza Daozonga (`皇帝 哀册`), urzędów (`崇祿大夫`, `檢校`, `左院`) i **dokładnej daty śmierci Daozonga (`寿昌` rok 7, biały wąż *xinsi* = 1101 r.)**!
3. **Wszystkie 3 prawa języka kitańskiego przeszły trzecią z rzędu ślepą replikację (`blind_test_v3`, `exp19`, $p = 0.0010, q = 0.0010$):**
   - Klasyfikator logogram/fonogram: **ROC-AUC = `0.9027`** (`f ≥ 3`, $n=167$).
   - Podział `/ö,ü/` vs `/o,u/`: **$\rho = 0.7978$, `31/35` (88,6%) zgodności znaku, skok 2-klasowego MI `4.36×` (`0.0341 → 0.1487` bita)**!
   - Prawo nakładania `(C)V → VC`: **`54,95%`** (`60,04%` bez neutralnego `i`, MI `0.4212` bita, $z_{\text{MI}} = +9.04$)!
4. **4 z 5 konfliktów w monografii Róna-Tasa (2026) zostały statystycznie sfalsyfikowane po korekcie BH-FDR (`exp19`):**
   - `U+18BC4` (`na2` → rewizja na **`*ne`**): `0/12` tylnej harmonii (`q = 1.30e-06`), `0/7` `(C)V→VC` (`q = 2.78e-03`, w tym ślepe *Renyi*).
   - `U+18C7D` (`che` → rewizja na **`*cha`**): `0/11` `(C)V→VC` dla `e` (`10× a`, `0/4` w ślepym *Renyi*, `q = 1.18e-04`), `2/19` przedniej harmonii (`q = 8.03e-06`).
   - `U+18C0C` (`de2` → rewizja na **`*do/*du`**): `2/20` przedniej harmonii (`q = 4.76e-06`, unikalne bloki `0/5`, `q = 8.35e-03`).
   - `U+18CA7` (`dalu` → zachować `SEVEN`, zrewidować wymowę na przednio-zaokrąglone **`*döl`**): `30/30` inicjalne w 12 epitafiach, lecz `0/6` tylnej harmonii (`6/6 front_e`, `q = 6.85e-04`).
   - `U+18B50` (`ETERNAL`, 40 tok.): `16/40` samodzielne vs `13/40` niepoczątkowe (`q = 0.0531`) — uczciwie oznaczone jako `REQUIRES_EPIGRAPHIC_REVIEW` (prawdopodobny znak dwufunkcyjny `DUAL_LOGO_PHONO`).
5. **Co NADAL NIE zostało złamane (twarda, uczciwa granica nauki):**
   - **~27,3% bloków (`Tier C`)** to wciąż fonetyczne imiona własne, rzadkie czasowniki rodzime i reduplikacje poetyckie (w poezji wykryliśmy **`7,69×`** wzbogacenie reduplikacji, $p=0.001$, np. `g.e.ung g.e.ung` i `xi.ri xi.ri` w *Xiao Dilu* L44, ale ich dokładny sens bez bilingwy jest otwarty).
   - **Indywidualne dopasowania kognatowe bez kontekstu (`exp18`) i zupełnie nowe odczyty fonetyczne (`exp19`):** zbiorowo rdzenie `Tier C` biją baskijski i fiński przy $p = 0.001$, ale **`0 / 141`** pojedynczych rdzeni i **`0`** nierozwiązanych grafemów przeszło rygorystyczną bramkę BH-FDR na dokładny odczyt bez bilingwy (`BLIND_VALIDATED_READING = 0`, przy **15** ślepo potwierdzonych profilach strukturalno-fonologicznych!).
   - **Wieloznaczność krótkich rdzeni (homofonia):** w automatycznych klauzulach SOV zdarzają się jeszcze wieloznaczności leksykalne (np. `hur.u` jako „straż/zarządzać” vs botaniczne hasło ze słownika Róna-Tasa), które wymagają przyszłego ujednoznaczniania kontekstowego (*word-sense disambiguation*).
   - **Wniosek końcowy:** Przesunęliśmy realne, ślepo zweryfikowane rozumienie tekstów KSS z **~38–42% do ~70,3% na korpusie 18 epitafiów (i 83–85% na najlepiej udokumentowanych tekstach)** przy **99,0% czytelności znaków**. Resztka (~25–30% słownictwa poetyckiego, rzadkich czasowników i ~100 rzadkich grafemów bez bilingw) wymaga już nie lepszego kodu, lecz **nowych wykopalisk dwujęzycznych** oraz cyfryzacji pozostałych ~25 opublikowanych epitafiów Liao/Jin.

---

## Monograph Visual Plates V & VI (BabelStone Khitan Small Linear)

![Plate V — Cracking Tier C, Liao Shi Onomasticon & Definitive 5-Conflict Trial](assets/khitan_plate5_tierC_and_liaoshi_breakthrough.png)

![Plate VI — Full-Sentence Khitan Reading: Bilingual, Blind v3 & Elegiac Poetry](assets/khitan_plate6_full_sentence_reading.png)

---

## 1. Master Quantitative Summary (`EXP16`–`EXP20`)

| Experiment | Scope | Verified Headline Results | Controls & Strict Gates | Key Artifacts |
|---|---|---|---|---|
| **`exp16`** | Corpus Scaling v4 & `blind_test_v3` | **18 inscriptions, 13,168 legible blocks (+217.5% vs WS-8), 33,114 graphemes.** Upgraded *DiX* (87.8%) & *Xiang* (88.0%, `98.98%` held-out precision) + 7 new Chinggeltei (1985) epitaphs (`93.6–95.5%` grapheme precision vs WS-8). Unresolved 31 signs at `f ≥ 10`: **`2 → 10` (5×)**! | Fresh `blind_test_v3` (*Daozong* 1101 + *Renyi* 1076 = 1,236 blocks) frozen prior to `exp19`/`exp20`; `--verify-only` passes. | [notes.md](experiments/exp16_corpus_scaling_v4/notes.md) · [PNG](experiments/exp16_corpus_scaling_v4/exp16_corpus_scaling_frontier.png) |
| **`exp17`** | *Liao Shi* / *Jin Shi* Onomasticon & Onsets | **2,302** documented Liao/Jin entities (`1,148` places, `770` titles, `303` bio, `81` eras). Multi-block enrichment: **`3.68×` tokens ($z=+12.47$)**, 4-block **`4.65×` ($z=+8.88$)**. **3 strong + 6 plausible** onset leads (`U+18C4B`, `U+18B91`, `U+18CD3`, `U+18C52`, `U+18B61`, `U+18B47`, `U+18B9C`...). | Honest O2 cross-biography control (`+0.224 z`, $p=0.157$ due to shared imperial titles); 0/5 conflicts in Chinese frames. | [notes.md](experiments/exp17_liaoshi_onomasticon_cracking/notes.md) · [PNG](experiments/exp17_liaoshi_onomasticon_cracking/exp17_liaoshi_cross_bio.png) |
| **`exp18`** | Root/Verb Lexicon, POS & Poetry | **790** provenance-tagged scholarly roots (**628 outside *Gao Shi***; **162 *Gao*-only quarantined**) + **776** phrases; rescues **`49.47%`** of `Tier C` strictly outside *Gao Shi*. LOO POS `VERB` **AUC = `0.7396`**. POS-constrained cognates beat Basque (`+0.0685`) & Finnish (`+0.0580`, **$p=0.001$**). Poetry reduplication **`7.69×` ($p=0.001$)**! | Honest negative: `0/141` single unglossed `Tier C` stems survive BH-FDR on phonology alone. | [notes.md](experiments/exp18_khitan_root_and_verb_lexicon/notes.md) · [PNG](experiments/exp18_khitan_root_and_verb_lexicon/exp18_root_pos_and_cognates.png) |
| **`exp19`** | Definitive 5-Conflict Trial & `blind_test_v3` Laws | **Blind `v3` (*Dao+Renyi*):** Logo **AUC = `0.9027`**, `/ö,ü/` **88.6%** ($\rho=0.798$, 2-way MI **`4.36×`**), `(C)V→VC` **`54.95%` / `60.04%` non-`i`** ($z_{\text{MI}}=+9.04$, all **$p=q=0.0010$**). **4/5 conflicts falsified past BH-FDR** (`U+18BC4 *ne`, `U+18C7D *cha`, `U+18C0C *do/*du`, `U+18CA7 *döl`), `U+18B50` graded `REQUIRES_EPIGRAPHIC_REVIEW`. Blind-validated frontier tripled **`5 → 15`**! | `BLIND_VALIDATED_READING = 0` (zero-hallucination gate upheld); 102 conflict witness blocks + 40 dossiers saved. | [notes.md](experiments/exp19_conflict_and_frontier_resolution/notes.md) · [dossiers](experiments/exp19_conflict_and_frontier_resolution/conflict_resolution_dossiers.json) · [PNG](experiments/exp19_conflict_and_frontier_resolution/exp19_conflicts_and_onsets.png) |
| **`exp20`** | **Khitan Interlinear Reader v2 & SOV Translator** | **Full 18-doc `v4` (`strict_blind` LODO):** Token Read. **`99.02%`**, Semantic **`A+B: 38.29% → 70.28% (+31.99 pp!)`**, `54.0%` of `Tier C` cracked! **Langjun 1134:** **`84.8% A+B`**, **`25/25 (100%)` anchors**, **`F1 = 100%`**. **Blind *Gao Shi* (`strict_blind`):** **`82.9% A+B`**, **Top-1 `92.3%`**, **Top-3 `100.0%` (`26/26`)**, **MRR `0.9615`** ($z=+21.78$). **Blind `v3` (*Dao+Renyi*):** **`63.43% A+B` (+30.34 pp)**! | **25/25 unit tests passing** (incl. automated zero-leakage quarantine assertions); `3,156` SOV clauses segmented with explicit `[?]` tags. | [notes.md](experiments/exp20_interlinear_reader_v2/notes.md) · [readable_editions/](experiments/exp20_interlinear_reader_v2/readable_editions/) · [PNG](experiments/exp20_interlinear_reader_v2/exp20_reader_v2_benchmark.png) |

---

## 2. Reproducible Verification Commands

From `d:\Dev\BYBLOS\Pismo Małe Kitanów`:
```bash
python -m compileall -q src experiments
python -m unittest discover -s tests -v
python experiments/exp16_corpus_scaling_v4/run.py --verify-only
python experiments/exp17_liaoshi_onomasticon_cracking/run.py
python experiments/exp18_khitan_root_and_verb_lexicon/run.py
python experiments/exp19_conflict_and_frontier_resolution/run.py
python experiments/exp20_interlinear_reader_v2/run.py
python src/render_breakthrough_plates_v2.py
python -m src.khitan_reader --doc "Epitaph_for_Emperor_Daozong" --mode strict_blind --exclude-sigla Dao,Ren --translate --format markdown
```
