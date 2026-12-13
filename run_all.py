"""One-command deterministic reproduction runner for all Khitan Small Script experiments (exp00-exp07)."""
from __future__ import annotations

import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent

EXPERIMENTS = [
    "experiments/exp00_corpus_audit/run.py",
    "experiments/exp01_logo_phono_separation/run.py",
    "experiments/exp02_vowel_harmony_morphology/run.py",
    "experiments/exp03_external_anchors_chinese/run.py",
    "experiments/exp04_anchored_solver_calibration/run.py",
    "experiments/exp05_unread_candidates_and_bilingual_audit/run.py",
    "experiments/exp06_blind_epitaph_validation/run.py",
    "experiments/exp07_vowel_overlapping_bilingual/run.py",
]


def main() -> None:
    t0 = time.time()
    for rel in EXPERIMENTS:
        script = ROOT / rel
        print(f"\n{'=' * 72}\nRunning {rel}\n{'=' * 72}", flush=True)
        ts = time.time()
        res = subprocess.run([sys.executable, str(script)], cwd=str(ROOT))
        if res.returncode != 0:
            print(f"FAILED: {rel} (exit code {res.returncode})", file=sys.stderr)
            sys.exit(res.returncode)
        print(f"Completed {rel} in {time.time() - ts:.1f}s", flush=True)
    print(f"\nAll 8 experiments (exp00-exp07) reproduced successfully in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
