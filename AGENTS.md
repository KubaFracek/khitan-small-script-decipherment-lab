# Khitan Small Script

Read README.md for the experiment sequence and REPORT.md for interpretation. Start corpus checks with experiments/exp00_corpus_audit/notes.md and metrics.json.

- Preserve source material and the epitaph assignments in data/processed/splits.json. Keep held-out examples out of tuning and report any prior exposure.
- Inspect the target script before running it. Use a separate working copy for experiments that regenerate tracked results. Record the input version, seed, baseline and metric for new analyses.
- Distinguish structural evidence from proposed sounds or translations. Cite the experiment path and describe limitations.
- Check the affected files with `git diff --check`. For Python edits, run `python -m compileall -q src experiments` and the relevant targeted checks. State which checks ran.
