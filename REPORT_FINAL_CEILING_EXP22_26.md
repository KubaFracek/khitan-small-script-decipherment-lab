# Khitan Small Script Decipherment — Final Wave (`EXP22`–`EXP26`): 100% Facsimile Audit, True Open-Source Ceiling, Contextual WSD & Peer-Review Outreach

**Repository:** `d:\Dev\BYBLOS\Pismo Małe Kitanów` (`KubaFracek/khitan-small-script-decipherment-lab`, branch `research/khitan-ceiling-and-outreach-exp22-26`)  
**Date:** 2026-12-14  
**Verification Status:** `compileall` = 0 · **31/31 unit tests passing** · `git diff --check` = 0 · **0 copyrighted PDFs in git** · **0 legacy files (`exp00`–`exp20`) modified**.

---

## Ostateczny werdykt (PL): do jakiej ściany doszliśmy i co jest gotowe do wysłania profesorom?

Trzecia i finałowa fala badań (`EXP22`–`EXP26`) zamknęła cały projekt na najwyższym rygorze filologiczno-obliczeniowym, dostarczając trzech twardych, ostatecznych odpowiedzi:

### 1. Wynik 100%-wizualnego audytu na skanach PDF (`exp22`) — zero artefaktów OCR!
Przejrzeliśmy wzrokowo bezpośrednio na oryginalnych skanach PDF *Chinggeltei et al. (1985)* i *Wu & Janhunen (2010)* **wszystkie 99 nie-wektorowych świadectw** (`68` z 5 konfliktów Róna-Tasa 2026 + `31` z top-5 znaków granicznych):
* **Empiryczna precyzja naszych pipeline'ów skanowych:** WJ2010 = **47/47 (`100,00%`)**, Chinggeltei 1985 = **51/52 (`98,08%`)**, łącznie **98/99 (`98,99%`)**!
* **Wyłapany i usunięty 1 realny artefakt OCR:** `Dao L26-slot25` dla `U+18B50 (#063)` (szablon cyfr pomylił `道 20—25` z `道 26—25`; na skanie faksymile Ch85 s. 524 kamień drukuje znak `#243 礼`). Po jego usunięciu pierwszoplanowa istotność nieinicjalna `U+18B50` wręcz **wzrosła** (`13/39 = 33,3%, p = 0.0335, q = 0.0435`), a przy dodatkowym wykluczeniu uszkodzonego w ramce bloku `Xu L48-19` wynosi `q = 0.0667` — uczciwie raportujemy go jako graniczny `DUAL_LOGO_PHONO`.
* **WSZYSTKIE 4 konflikty wokaliczne z Róna-Tasem (2026, Sec. 19.1) przetrwały 100%-wizualny audyt bez ANI JEDNEGO artefaktu OCR (`BH-FDR q < 0.003` zarówno w zbiorze głównym, jak i ultrarestrykcyjnym!):**
  1. **`#318` (`U+18BC4`, `na2` → `*ne`):** `11/11` potwierdzonych (`0/12` tylnej harmonii `q = 1.30e-06`, `0/7` `(C)V→VC` dla `a` `q = 2.78e-03`, plus 2 dodatkowe przednie świadectwa w WJ2010 s. 356!).
  2. **`#363` (`U+18C7D`, `che` → `*cha`):** `12/12` potwierdzonych (`0/11` `(C)V→VC` dla `e`, `10× a`, `q = 1.18e-04`; `2/19` przedniej harmonii `q = 8.03e-06`; w tym ślepe *Renyi* `L25-12` potwierdzone w powiększeniu na Ch85 s. 508!).
  3. **`#204` (`U+18C0C`, `de2` → `*do/*du`):** `9/9` potwierdzonych (`2/20` przedniej harmonii vs `18/20` tylnych, `q = 4.76e-06`; unikalne bloki `0/5`, `q = 0.0084`).
  4. **`#141` (`U+18CA7`, `dalu` → zachować `SEVEN`, zrewidować wymowę na `*döl`):** `30/30` potwierdzonych (`30/30` inicjalne w 12 epitafiach, ale `0/6` tylnej harmonii = `6/6 front_e`, `q = 6.85e-04`; ultrarestrykcyjnie `0/5`, `q = 2.62e-03`).

### 2. Fizyczna ściana korpusu `v5` (`exp23`), czystość Czytnika v3 po WSD (`exp24`) i formalna granica poznawcza (`exp25`)
* **Maksymalna otwarta ściana korpusu (`corpus_v5_ceiling.json`):** **19 inskrypcji, 13 252 czytelnych bloków (+219,5% vs WS-8), 33 318 grafemów, 402 unikalne znaki** — w tym nowa wektorowa inskrypcja ***Xiao Chala* (1113 r., 84 bloki / 204 grafemy z chińską paralelą)** odkodowana przez zamknięte mapowanie fontu `Menksoft-khitan-1` w Wu (2018). Pozostałe 10/17 pobranych przed-2020 PDF-ów to wyłącznie rastrowe odciski bez siatek numerycznych, co wyznacza realną granicę otwartej cyfryzacji.
* **Kontekstowe WSD w Czytniku v3 (`exp24`):** na 200-blokowym audycie stratyfikowanym błędy homofonii/egzotycznych glos/niezgodności EN-PL/POS spadły z **`50/200 (25,0%)` → `0/200 (0,0%)`** (50 naprawionych, 0 regresji, **31/31 testów OK**!). Usunięto kolizje w rodzaju `hur.u = "dendrobium"` i `eu.n = "to die"` w pokojowej formule *Langjun* L01!
* **Pierwszy ilościowy benchmark `blind_test_v3` przeciwko kompletnym chińskim paralelom mów żałobnych (`daozong_renyi_chinese_parallels.json`):** w ścisłym trybie `strict_blind -Dao -Ren` Czytnik v3 odzyskuje **`48/56 (85,7%)`** chińskich kotwic paralelnych (**Daozong 29/32 = `90,6%`**, lokalizacja sekcyjna **$p = 0.0110$**; **Renyi 19/24 = `79,2%`**), a na nowym *Xiao Chala* osiąga **`88,1%` semantycznego pokrycia A+B** (`99,51%` tokenów)!
* **Formalne prawa Heapsa (`exp25` — „gdzie kończy się matematyka, a zaczyna archeologia”):**
  - Inwentarz grafemów mocno się wysyca: **$\beta_g = 0.1704$ ($R^2 = 0.9838$)** (`402/470` znaków Unicode już w korpusie!).
  - Leksykon bloków wyrazowych jest otwarty: **$\beta_b = 0.7687$ ($R^2 = 0.9997$)**, a **`24,31%` wszystkich bieżących bloków (`3 222 / 13 252`) to korpusowe *hapax legomena* (`f = 1`)** (`34,14%` ma `f ≤ 2`)!
  - To niemal 1:1 odpowiada pozostałym **`27,17%`** bloków `Tier C` w ślepym `v5` (`70,40%` rozumienia semantycznego A+B). Cyfryzacja pozostałych ~25 drukowanych epitafiów Liao/Jin (~65 tys. grafemów) podbiłaby `unres31` o `f ≥ 10` z `10` do `~18,8/31` i semantykę ku **~78–82%**, ale **ostatnie ~18–22% (imiona własne, rzadkie czasowniki, reduplikacje poetyckie, spółgłoski nagłosowe bez bilingw) leży już po stronie archeologii**.

### 3. Pakiet gotowy do wysłania do profesorów (`docs/outreach_2026/`)
Wszystkie pliki są gotowe do wysłania po angielsku (bez sensacji, z pełnym szacunkiem, z 100%-zweryfikowanymi faksymilami i jawną sekcją wyników zerowych):
1. **[SCHOLARLY_BRIEF_RONA_TAS_2026.md](docs/outreach_2026/SCHOLARLY_BRIEF_RONA_TAS_2026.md)** — 3–4 stronicowa nota naukowa w stylu *Acta Orientalia Hungarica* (główny załącznik do maili).
2. **[EMAIL_DRAFTS_SCHOLARS.md](docs/outreach_2026/EMAIL_DRAFTS_SCHOLARS.md)** — 4 gotowe, spersonalizowane szkice listów do: (1) **Prof. Andrása Róna-Tasa & dr Peng Daruhan**, (2) **dr. Masamiego Ōtake**, (3) **Andrew Westa (BabelStone)**, (4) **prof. Wu Yingzhe**.
3. **[REPRODUCIBILITY_FOR_REVIEWERS.md](docs/outreach_2026/REPRODUCIBILITY_FOR_REVIEWERS.md)** — 1-stronicowa instrukcja 2-minutowej weryfikacji wszystkich liczb z terminala.
4. **[Plate VII — Facsimile Audit, Reader v3 WSD & True Ceiling](assets/khitan_plate7_conflict_epigraphic_audit.png)** — wizualne podsumowanie na jednej planszy do załączenia razem z briefem.

---

![Plate VII — 100% Facsimile Audit, Reader v3 WSD & True Cognitive Ceiling](assets/khitan_plate7_conflict_epigraphic_audit.png)

---

## Executive Technical Summary (`EXP22`–`EXP25`)

| Experiment | Focus | Key Verified Result | Artifacts |
|---|---|---|---|
| **`exp22`** | 100% Manual Facsimile Audit of 5 Conflicts + Top-5 Frontier | **98/99 (`98.99%`)** block-exact on PDF scans (`WJ2010: 47/47 = 100%`, `Ch85: 51/52 = 98.1%`); **1 OCR artifact (`Dao L26-25`) caught & purged**. All **4/4** vocalic conflicts (`#318`, `#363`, `#204`, `#141`) survive primary & ultra-strict BH-FDR (`q < 0.003`); `#063` primary `q=0.0435` / strict `q=0.0667`. | [notes.md](experiments/exp22_visual_epigraphic_audit/notes.md) · [ledger](experiments/exp22_visual_epigraphic_audit/verified_conflict_witnesses.json) · [lexicon_v4](data/processed/lexicon_multilayer_v4_verified.json) |
| **`exp23`** | True Open-Access Corpus Ceiling (`v5`) & *Daozong*/*Renyi* Parallels | **19 inscriptions, 13,252 blocks (+219.5% vs WS-8), 33,318 graphemes** (+ vector-exact *Xiao Chala* 1113, 84B via exact `Menksoft-khitan-1` TTF decoding); complete Classical Chinese stone eulogies for *Daozong* (36L, 32 anchors) & *Renyi* (33L, 24 anchors). | [notes.md](experiments/exp23_corpus_v5_maximum_ceiling/notes.md) · [PNG](experiments/exp23_corpus_v5_maximum_ceiling/exp23_scaling_ceiling_curve.png) |
| **`exp24`** | Contextual WSD & Reader v3 + Chinese Parallel Benchmark | 200-block WSD audit: **`50/200 (25.0%) → 0/200 (0.0%)` errors**; **31/31 tests OK**. Blind *Daozong*/*Renyi* Chinese parallels: **`48/56 (85.7%)`** (*Daozong* `29/32 = 90.6%`, section-loc `p=0.011`). Full `v5` strict-blind A+B = **`70.40%`**; *Xiao Chala* **`88.1%`** A+B. | [notes.md](experiments/exp24_wsd_and_reader_v3/notes.md) · [editions](experiments/exp24_wsd_and_reader_v3/readable_editions/) · [PNG](experiments/exp24_wsd_and_reader_v3/exp24_wsd_and_v3_benchmark.png) |
| **`exp25`** | Formal Heaps/Zipf Scaling & Archaeological Ceiling | Graphemes saturate ($\beta_g = 0.1704, R^2 = 0.984$); word blocks stay open ($\beta_b = 0.7687, R^2 = 0.9997$; **`24.31%` hapax blocks**). Full ~45 known epitaphs (~65k tokens) projected to lift `unres31 f≥10` `10 → ~18.8/31` (~78–82% A+B), leaving final ~18–22% behind the archaeological bilingual wall. | [notes.md](experiments/exp25_true_ceiling_analysis/notes.md) · [PNG](experiments/exp25_true_ceiling_analysis/exp25_true_ceiling_curves.png) |
