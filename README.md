# Khitan Small Script

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25842347.svg)](https://doi.org/10.5281/zenodo.25842347)

![Khitan Small Script · Liao and Jin · Ancient Scripts lab 02](assets/collection.png)

[All five labs](https://github.com/KubaFracek/ancient-scripts-decipherment-lab) · [Illustrated guide](assets/khitan_how_to_read_step_by_step.png) · [Research report](REPORT_FINAL_CEILING_EXP22_26.md) · [Editions](#editions) · [Run locally](#run-locally)

## How do signs combine into blocks on a stone inscription?

Khitan inscriptions stack several signs in a single block. Start with one illustrated block, then follow the reader’s choices beside the Chinese parallel text of the Daozong eulogy.

**19 inscriptions** · [Study notes](experiments/exp24_wsd_and_reader_v3/notes.md) · [Experiments](experiments/) · [Cite this lab](CITATION.cff)

## What the evidence shows

The [reader study](experiments/exp24_wsd_and_reader_v3/notes.md) compares proposed readings with parallel texts. The study assigns 70.4% of blocks to its A and B categories. This measures coverage, and the accuracy of complete translations remains a separate question.

Compare the [19-text corpus](data/processed/corpus_v5_ceiling.json) with the [held-out inscriptions](data/processed/splits_v3.json). For individual readings, the [facsimile audit](docs/technical_notes/TECHNICAL_NOTE_RONA_TAS_2026.md) gives the underlying evidence.

## Editions

- [Langjun Xingji (1134 CE — Bilingual, 25/25 anchors)](experiments/exp24_wsd_and_reader_v3/readable_editions/langjun_1134_v3_clean.md)
- [Epitaph of Yelü Han Gaoshi (~1078 CE — Strict Blind, 100% Top-3)](experiments/exp24_wsd_and_reader_v3/readable_editions/gaoshi_1078_v3_strict_blind.md)
- [Emperor Daozong Imperial Eulogy (1101 CE — Blind v3 vs Chinese Parallel)](experiments/exp24_wsd_and_reader_v3/readable_editions/daozong_1101_v3_vs_chinese_parallel.md)
- [Empress Renyi Imperial Eulogy (1076 CE — Blind v3 vs Chinese Parallel)](experiments/exp24_wsd_and_reader_v3/readable_editions/renyi_1076_v3_vs_chinese_parallel.md)
- [Xiao Chala Last Words (1113 CE — interlinear text)](experiments/exp24_wsd_and_reader_v3/readable_editions/xiaochala_1113_v3_interlinear.md)

Read the [first study](REPORT.md), [experiments 8–15](REPORT_BREAKTHROUGH_EXP08_15.md), [experiments 16–21](REPORT_BREAKTHROUGH_EXP16_21.md) and [final report](REPORT_FINAL_CEILING_EXP22_26.md) in sequence.

## Illustrated guide

[![Khitan Small Script sign forms and examples](assets/khitan_how_to_read_step_by_step.png)](assets/khitan_how_to_read_step_by_step.png)

<details>
<summary>Browse the other six plates</summary>

- [I · Block structure](assets/khitan_script_primer_blocks.png)
- [II · Glyph atlas](assets/khitan_glyph_atlas_discoveries.png)
- [III · Early experiments](assets/khitan_breakthrough_exp08_15_progress.png)
- [V · Reader coverage](assets/khitan_plate5_tierC_and_liaoshi_breakthrough.png)
- [VI · Clause examples](assets/khitan_plate6_full_sentence_reading.png)
- [VII · Facsimile comparisons](assets/khitan_plate7_conflict_epigraphic_audit.png)

</details>

## Run locally

Use Python 3.10 or later in a fresh virtual environment. Install the [dependencies](requirements.txt) and run the commands from the repository root. Some scripts regenerate tracked outputs, so use a separate clone for comparisons.

```bash
python -m pip install -r requirements.txt

# Read Emperor Daozong's Imperial Eulogy (1101 CE) in the held-out setting:
python -m src.khitan_reader --doc "Epitaph_for_Emperor_Daozong" --mode strict_blind --exclude-sigla Dao,Ren --translate --format markdown

# Analyse a custom Unicode Khitan Small Script phrase:
python -m src.khitan_reader --text "𘲇 𘮝 𘱚𘮒𘲦 𘱛𘳑𘰕 𘬝𘱰𘲦" --translate --format markdown

# Run the reader tests
python -m unittest discover -s tests -v
```

[Reproduction guide](docs/technical_notes/REPRODUCIBILITY.md) · [Reader tests](tests/) · [Annotated texts](experiments/exp24_wsd_and_reader_v3/readable_editions/)

---

[Ancient Scripts](https://github.com/KubaFracek/ancient-scripts-decipherment-lab) · [Jakub Frąckiewicz](https://github.com/KubaFracek/KubaFracek) · [Credits](NOTICE) · [Licence](LICENSE) · [Citation](CITATION.cff) · [Contribute](CONTRIBUTING.md)
