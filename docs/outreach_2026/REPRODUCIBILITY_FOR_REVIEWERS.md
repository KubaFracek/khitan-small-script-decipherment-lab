# Reviewer's 2-Minute Reproducibility Guide

Every quantitative claim in `SCHOLARLY_BRIEF_RONA_TAS_2026.md` is 100% deterministic (`SEED = 20261213` / `20261214`) and reproducible from a clean checkout without any external copyrighted PDFs.

## 1. Setup (Python 3.10+)
```bash
git clone https://github.com/KubaFracek/khitan-small-script-decipherment-lab.git
cd khitan-small-script-decipherment-lab
python -m pip install -r requirements.txt
```

## 2. Verify All Unit Tests & Bytecode Compilation (~3 seconds)
```bash
python -m compileall -q src experiments
python -m unittest discover -s tests -v
```
Expected: all unit tests pass (`OK`, exit code `0`), including automated zero-leakage quarantine tests for `strict_blind` evaluation on *Gao Shi* and *Daozong/Renyi*, gap-barrier enforcement, and Kane lexicon immutability.

## 3. Reproduce the Headline Findings Directly (~60 seconds total)
```bash
# 1. Gap-aware Wikisource-8 audit & Róna-Tas (2026) Sec. 19.1 blind cross-test (AUC 0.889 / 0.952)
python experiments/exp11_gap_aware_frontier/run.py
python experiments/exp12_ronatas2026_blind_crosstest/run.py

# 2. Verify Corpus v3, v4 (18 docs) and v5 (19 docs, 13,252 blocks) without external PDFs
python experiments/exp13_corpus_expansion/run.py --verify-only
python experiments/exp16_corpus_scaling_v4/run.py --verify-only
python experiments/exp23_corpus_v5_maximum_ceiling/run.py --verify-only

# 3. Reproduce Blind v3 (Daozong+Renyi) Laws & 100% Facsimile-Verified 4+1 Conflict Statistics
python experiments/exp19_conflict_and_frontier_resolution/run.py
python experiments/exp22_visual_epigraphic_audit/run.py
```

## 4. Inspect the Complete Facsimile-Verified Witness Ledger
- Full block-by-block provenance (PDF source, exact book & PDF page, expected vs. visually confirmed Ch1985/WJ2010 IDs, and the single purged OCR artifact at `Dao L26-slot25`):
  - `experiments/exp22_visual_epigraphic_audit/verified_conflict_witnesses.json`
  - `experiments/exp22_visual_epigraphic_audit/notes.md`

## 5. Run the Interlinear Reader CLI on Any Inscription or Custom Unicode String
```bash
# Strict zero-leakage blind reading of Emperor Daozong (1101 CE) with SOV clause parsing:
python -m src.khitan_reader --doc "Epitaph_for_Emperor_Daozong" --mode strict_blind --exclude-sigla Dao,Ren --translate --format markdown

# Custom Unicode KSS string:
python -m src.khitan_reader --text "𘲇 𘮝 𘱚𘮒𘲦 𘱛𘳑𘰕 𘬝𘱰𘲦" --translate --format markdown
```
