"""Experiment 00: Lossless Khitan Small Script Corpus Audit, Kane 2009 Ground-Truth Lexicon,
Comparanda Verification, and Freezing of Blind Epitaph & LOO Validation Splits."""
from __future__ import annotations

import json
import pathlib
import random
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.khitan_corpus import (
    load_full_corpus,
    parse_babelstone_calendar_anchors,
    parse_kane2009_lexicon,
)
from src.comparanda import (
    load_conllu_control_lexicon,
    load_ilcaa_mongolic_dagur,
    load_middle_chinese_lexicon,
    load_secret_history_mongols,
)

EXP_DIR = pathlib.Path(__file__).resolve().parent
PROC_DIR = ROOT / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)

SEED = 20261213

# Frozen epitaph-level blind split (decided purely by document identity BEFORE any modeling!)
EXPLORE_DOCS = [
    "Epitaph_for_Yelü_Dilie",
    "Epitaph_for_Xiao_Hudujin",
    "大金皇弟都統經略郎君行記",
    "Kaesong_mirror_inscription",
    "Khitan_inscription_A_on_the_White_Pagoda",
]
BLIND_TEST_DOCS = [
    "Epitaph_for_Empress_Xuanyi",
    "Epitaph_for_Grand_Preceptor_Shilu",
    "Khitan_inscription_B_on_the_White_Pagoda",
]


def main():
    rng = random.Random(SEED)

    # 1. Load Khitan Small Script corpus & verify vs Frostbyrne
    corpus = load_full_corpus()
    docs = corpus["documents"]
    audit = corpus["audit_vs_frostbyrne"]

    # 2. Load Kane 2009 ground-truth lexicon & calendar anchors
    lexicon = parse_kane2009_lexicon()
    calendar = parse_babelstone_calendar_anchors()

    # 3. Compute corpus statistics (full, explore_train, blind_test)
    all_blocks = [b for d in docs.values() for b in d["blocks"]]
    exp_blocks = [b for k in EXPLORE_DOCS for b in docs[k]["blocks"]]
    tst_blocks = [b for k in BLIND_TEST_DOCS for b in docs[k]["blocks"]]

    all_g = Counter(g for b in all_blocks for g in b)
    exp_g = Counter(g for b in exp_blocks for g in b)
    tst_g = Counter(g for b in tst_blocks for g in b)

    block_len_dist = Counter(len(b) for b in all_blocks)
    exp_block_len = Counter(len(b) for b in exp_blocks)
    tst_block_len = Counter(len(b) for b in tst_blocks)

    # Categorize observed graphemes against Kane 2009
    cat_counts_all_types = Counter()
    cat_counts_all_tokens = Counter()
    cat_counts_exp_types = Counter()
    phono_stype_counts = Counter()
    harmony_counts = Counter()

    for ch, cnt in all_g.items():
        info = lexicon.get(ch, {"category": "undeciphered"})
        cat = info["category"]
        cat_counts_all_types[cat] += 1
        cat_counts_all_tokens[cat] += cnt
        if exp_g[ch] > 0:
            cat_counts_exp_types[cat] += 1
        if info.get("norm_reading"):
            phono_stype_counts[info["syllable_type"]] += 1
            harmony_counts[info["harmony_3way"]] += 1

    # Known vs undeciphered token coverage
    deciphered_cats = {"logogram", "phonogram", "dual_logo_phono", "composite_ligature"}
    known_tokens = sum(cat_counts_all_tokens[c] for c in deciphered_cats)
    unread_tokens = cat_counts_all_tokens["undeciphered"]
    total_tokens = sum(all_g.values())

    # 4. Build frozen LOO & stratified 5-fold splits on known graphemes in explore_train
    known_exp_phonetic = sorted(
        [
            ch for ch, cnt in exp_g.items()
            if cnt >= 3 and lexicon.get(ch, {}).get("norm_reading")
        ],
        key=lambda c: (-exp_g[c], ord(c)),
    )
    known_exp_all_cat = sorted(
        [
            ch for ch, cnt in exp_g.items()
            if cnt >= 3 and lexicon.get(ch, {}).get("category") in {"logogram", "phonogram", "dual_logo_phono"}
        ],
        key=lambda c: (-exp_g[c], ord(c)),
    )
    unread_exp_freq3 = sorted(
        [
            ch for ch, cnt in exp_g.items()
            if cnt >= 3 and lexicon.get(ch, {}).get("category") == "undeciphered"
        ],
        key=lambda c: (-exp_g[c], ord(c)),
    )
    unread_exp_in_blind = [ch for ch in unread_exp_freq3 if tst_g[ch] > 0]

    # Deterministic stratified 5-fold CV for known_exp_all_cat
    by_cat = {}
    for ch in known_exp_all_cat:
        by_cat.setdefault(lexicon[ch]["category"], []).append(ch)
    cv5_folds = {}
    for cat, items in by_cat.items():
        shuf = list(items)
        rng.shuffle(shuf)
        for idx, ch in enumerate(shuf):
            cv5_folds[ch] = idx % 5

    splits = {
        "seed": SEED,
        "epitaph_split": {
            "explore_train_docs": EXPLORE_DOCS,
            "blind_test_docs": BLIND_TEST_DOCS,
            "explore_blocks": len(exp_blocks),
            "explore_graphemes": sum(exp_g.values()),
            "explore_unique_graphemes": len(exp_g),
            "blind_test_blocks": len(tst_blocks),
            "blind_test_graphemes": sum(tst_g.values()),
            "blind_test_unique_graphemes": len(tst_g),
            "blind_fraction_blocks": round(len(tst_blocks) / len(all_blocks), 4),
            "blind_fraction_graphemes": round(sum(tst_g.values()) / total_tokens, 4),
        },
        "grapheme_loo_split": {
            "known_phonetic_exp_freq3": known_exp_phonetic,
            "known_phonetic_exp_freq5": [c for c in known_exp_phonetic if exp_g[c] >= 5],
            "known_phonetic_exp_freq10": [c for c in known_exp_phonetic if exp_g[c] >= 10],
            "known_categorized_exp_freq3": known_exp_all_cat,
            "cv5_folds_categorized": cv5_folds,
            "unread_target_exp_freq3": unread_exp_freq3,
            "unread_target_exp_freq5": [c for c in unread_exp_freq3 if exp_g[c] >= 5],
            "unread_target_exp_freq3_also_in_blind": unread_exp_in_blind,
        },
    }

    # 5. Load & verify comparative corpora
    sh = load_secret_history_mongols()
    ilcaa = load_ilcaa_mongolic_dagur()
    mc = load_middle_chinese_lexicon()
    basque = load_conllu_control_lexicon("ud_basque_test.conllu")
    finnish = load_conllu_control_lexicon("ud_finnish_test.conllu")

    dagur_types = set(f for e in ilcaa for f in e["dagur"])
    wm_types = set(e["wm"] for e in ilcaa if e["wm"])
    kham_types = set(f for e in ilcaa for f in e["khamnigan"])

    comparanda_summary = {
        "secret_history_mongols": {
            "n_sentences": sh["n_sentences"],
            "n_tokens": sh["n_tokens"],
            "n_types": sh["n_types"],
            "top_15_words": sh["word_freq"].most_common(15),
        },
        "ilcaa_mongolic_dagur_2026": {
            "n_entries": len(ilcaa),
            "n_written_mongolian_types": len(wm_types),
            "n_dagur_types": len(dagur_types),
            "n_khamnigan_types": len(kham_types),
        },
        "baxter_sagart_middle_chinese": {
            "n_unique_characters": len(mc),
            "n_total_readings": sum(len(v) for v in mc.values()),
        },
        "negative_controls": {
            "basque_ud_types": len(basque),
            "basque_ud_tokens": sum(basque.values()),
            "finnish_ud_types": len(finnish),
            "finnish_ud_tokens": sum(finnish.values()),
        },
    }

    # 6. Persist processed datasets cleanly
    (PROC_DIR / "corpus_blocks.json").write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")
    (PROC_DIR / "kane2009_lexicon.json").write_text(json.dumps(lexicon, ensure_ascii=False, indent=2), encoding="utf-8")
    (PROC_DIR / "splits.json").write_text(json.dumps(splits, ensure_ascii=False, indent=2), encoding="utf-8")
    (PROC_DIR / "calendar_anchors.json").write_text(json.dumps(calendar, ensure_ascii=False, indent=2), encoding="utf-8")
    (PROC_DIR / "comparanda_summary.json").write_text(json.dumps(comparanda_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save compact comparative wordlists for fast reuse by exp01..exp06
    comp_lex = {
        "middle_mongolian_freq": dict(sh["word_freq"]),
        "ilcaa_entries": ilcaa,
        "basque_ctrl_freq": dict(basque),
        "finnish_ctrl_freq": dict(finnish),
    }
    (PROC_DIR / "comparanda_lexicons.json").write_text(json.dumps(comp_lex, ensure_ascii=False), encoding="utf-8")

    # 7. Save exp00 config & metrics
    config = {
        "experiment": "exp00_corpus_audit",
        "seed": SEED,
        "explore_docs": EXPLORE_DOCS,
        "blind_test_docs": BLIND_TEST_DOCS,
    }
    metrics = {
        "corpus_totals": {
            "n_documents": len(docs),
            "n_lines": sum(d["n_lines"] for d in docs.values()),
            "n_blocks": len(all_blocks),
            "n_grapheme_tokens": total_tokens,
            "n_unique_graphemes_observed": len(all_g),
            "n_unicode_lexicon_entries": len(lexicon),
            "mean_graphemes_per_block": round(total_tokens / len(all_blocks), 3),
            "block_length_distribution": {str(k): v for k, v in sorted(block_len_dist.items())},
        },
        "audit_vs_frostbyrne": audit,
        "kane2009_coverage_in_corpus": {
            "types_by_category": dict(cat_counts_all_types),
            "tokens_by_category": dict(cat_counts_all_tokens),
            "known_token_coverage": round(known_tokens / total_tokens, 4),
            "unread_token_fraction": round(unread_tokens / total_tokens, 4),
            "known_phonetic_syllable_types": dict(phono_stype_counts),
            "known_phonetic_harmony_3way": dict(harmony_counts),
        },
        "frozen_splits": {
            "explore_blocks": len(exp_blocks),
            "explore_graphemes": sum(exp_g.values()),
            "blind_blocks": len(tst_blocks),
            "blind_graphemes": sum(tst_g.values()),
            "blind_fraction_graphemes": round(sum(tst_g.values()) / total_tokens, 4),
            "n_known_phonetic_exp_freq3": len(known_exp_phonetic),
            "n_known_phonetic_exp_freq5": len(splits["grapheme_loo_split"]["known_phonetic_exp_freq5"]),
            "n_known_categorized_exp_freq3": len(known_exp_all_cat),
            "n_unread_exp_freq3": len(unread_exp_freq3),
            "n_unread_exp_freq5": len(splits["grapheme_loo_split"]["unread_target_exp_freq5"]),
            "n_unread_exp_freq3_also_in_blind": len(unread_exp_in_blind),
        },
        "comparanda": comparanda_summary,
    }
    (EXP_DIR / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    (EXP_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    # 8. Plot 4-panel overview figure
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5), dpi=150)
    fig.suptitle("Khitan Small Script (KSS) Corpus Audit & Frozen Blind Validation Splits (exp00)", fontsize=13, fontweight="bold")

    # Panel A: Document sizes colored by Explore vs Blind Test
    ax = axes[0, 0]
    doc_order = sorted(docs.keys(), key=lambda k: docs[k]["n_graphemes"], reverse=True)
    short_names = [docs[k]["short_id"] for k in doc_order]
    vals = [docs[k]["n_graphemes"] for k in doc_order]
    colors = ["#2b5c8f" if k in EXPLORE_DOCS else "#d95f02" for k in doc_order]
    bars = ax.barh(short_names[::-1], vals[::-1], color=colors[::-1], edgecolor="black", linewidth=0.6)
    ax.set_xlabel("Grapheme tokens")
    ax.set_title("A. Corpus by Epitaph (Blue = Explore 79%, Orange = Blind Test 21%)")
    for b, v in zip(bars, vals[::-1]):
        ax.text(v + 40, b.get_y() + b.get_height()/2, f"{v:,d}", va="center", fontsize=8.5)
    ax.set_xlim(0, max(vals) * 1.18)

    # Panel B: Word-block length distribution (1..7+ graphemes)
    ax = axes[0, 1]
    lens = sorted(block_len_dist.keys())
    exp_pct = [100 * exp_block_len[l] / len(exp_blocks) for l in lens]
    tst_pct = [100 * tst_block_len[l] / len(tst_blocks) for l in lens]
    x = np.arange(len(lens))
    ax.bar(x - 0.18, exp_pct, width=0.36, label="Explore Train", color="#2b5c8f", edgecolor="black", linewidth=0.5)
    ax.bar(x + 0.18, tst_pct, width=0.36, label="Blind Holdout", color="#d95f02", edgecolor="black", linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels([str(l) for l in lens])
    ax.set_xlabel("Graphemes per Word Block")
    ax.set_ylabel("Share of Word Blocks (%)")
    ax.set_title("B. Block-Length Distribution (Explore vs Blind Holdout)")
    ax.legend(frameon=False)

    # Panel C: Kane 2009 Ground-Truth Categories (Types vs Tokens)
    ax = axes[1, 0]
    cats = ["phonogram", "logogram", "dual_logo_phono", "composite_ligature", "undeciphered"]
    cat_labels = ["Phonogram", "Logogram", "Dual L+P", "Ligature", "Undeciphered"]
    type_pct = [100 * cat_counts_all_types[c] / len(all_g) for c in cats]
    tok_pct = [100 * cat_counts_all_tokens[c] / total_tokens for c in cats]
    x = np.arange(len(cats))
    ax.bar(x - 0.18, type_pct, width=0.36, label=f"Unique Types (N={len(all_g)})", color="#4daf4a", edgecolor="black", linewidth=0.5)
    ax.bar(x + 0.18, tok_pct, width=0.36, label=f"Running Tokens (N={total_tokens:,d})", color="#984ea3", edgecolor="black", linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(cat_labels, rotation=15, ha="right")
    ax.set_ylabel("Share (%)")
    ax.set_title("C. Kane 2009 Decipherment Status Across Corpus")
    ax.legend(frameon=False, fontsize=8.5)

    # Panel D: Phonogram Syllable Shapes & Vowel Harmony Classes in Kane 2009
    ax = axes[1, 1]
    stypes = ["CV", "VC", "CVC", "V", "C", "POLY"]
    svals = [phono_stype_counts[s] for s in stypes]
    h_order = ["back_a", "back_ou", "front_e", "neutral_i"]
    h_vals = [harmony_counts[h] for h in h_order]
    labels_d = [f"Shape:{s}" for s in stypes] + [f"VH:{h}" for h in h_order]
    vals_d = svals + h_vals
    cols_d = ["#377eb8"] * len(stypes) + ["#e41a1c", "#ff7f00", "#4daf4a", "#999999"]
    ax.barh(labels_d[::-1], vals_d[::-1], color=cols_d[::-1], edgecolor="black", linewidth=0.5)
    ax.set_xlabel("Observed Kane 2009 Phonetic Graphemes")
    ax.set_title("D. Attested Syllable Shapes & Vowel-Harmony Classes")
    for idx, v in enumerate(vals_d[::-1]):
        ax.text(v + 1, idx, str(v), va="center", fontsize=8.5)
    ax.set_xlim(0, max(vals_d) * 1.18)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(EXP_DIR / "exp00_corpus_overview.png", dpi=150)
    plt.close()

    # 9. Write concise notes.md
    notes = f"""# Experiment 00: Corpus Audit, Kane 2009 Ground Truth & Frozen Blind Splits

## 1. Primary Khitan Small Script Corpus
- **Documents:** {len(docs)} complete Unicode KSS inscriptions from `wikisource.org` (cross-audited against `Frostbyrne/khitan-graphemes` `kss_corpus.json`).
- **Totals:** **{len(all_blocks):,d} word blocks**, **{total_tokens:,d} grapheme tokens**, **{len(all_g)} unique graphemes** observed (out of {len(lexicon)} Unicode KSS codepoints in N4725R). Mean block length = **{total_tokens/len(all_blocks):.2f} graphemes/block**.
- **Kane 2009 Decipherment Status (observed in corpus):**
  - Phonograms: {cat_counts_all_types['phonogram']} types ({cat_counts_all_tokens['phonogram']:,d} tokens, {100*cat_counts_all_tokens['phonogram']/total_tokens:.1f}%)
  - Logograms: {cat_counts_all_types['logogram']} types ({cat_counts_all_tokens['logogram']:,d} tokens, {100*cat_counts_all_tokens['logogram']/total_tokens:.1f}%)
  - Dual logogram+phonogram: {cat_counts_all_types['dual_logo_phono']} types ({cat_counts_all_tokens['dual_logo_phono']:,d} tokens, {100*cat_counts_all_tokens['dual_logo_phono']/total_tokens:.1f}%)
  - Composite ligatures: {cat_counts_all_types['composite_ligature']} types ({cat_counts_all_tokens['composite_ligature']:,d} tokens)
  - **Undeciphered:** **{cat_counts_all_types['undeciphered']} types** ({cat_counts_all_tokens['undeciphered']:,d} tokens, **{100*unread_tokens/total_tokens:.1f}% of running text**!)

## 2. Frozen Validation Splits (`data/processed/splits.json`, seed={SEED})
- **Epitaph-Level Blind Holdout (`blind_test`):** 3 unseen inscriptions (`Empress Xuanyi 1101`, `Grand Preceptor Shilu 1100`, `White Pagoda B`) = **{len(tst_blocks):,d} blocks ({sum(tst_g.values()):,d} graphemes, {100*sum(tst_g.values())/total_tokens:.1f}%)**. Never used for exploratory training or candidate selection!
- **Exploratory Set (`explore_train`):** 5 inscriptions (`Yelü Dilie 1092`, `Xiao Hudujin 1091`, `Langjun 1134 bilingual`, `Kaesong Mirror`, `White Pagoda A`) = **{len(exp_blocks):,d} blocks ({sum(exp_g.values()):,d} graphemes)**.
- **Known-Grapheme Blind LOO Calibration Pool (`explore_train`, freq >= 3):**
  - **{len(known_exp_all_cat)} categorized graphemes** (logogram / phonogram / dual) for Stage B separation benchmark.
  - **{len(known_exp_phonetic)} phonetic graphemes** ({len(splits['grapheme_loo_split']['known_phonetic_exp_freq5'])} at freq >= 5, {len(splits['grapheme_loo_split']['known_phonetic_exp_freq10'])} at freq >= 10) for Stage C–E LOO vowel-harmony & phonetic-value benchmarks.
- **Unread Target Pool (`explore_train`, freq >= 3):** **{len(unread_exp_freq3)} undeciphered graphemes** ({len(splits['grapheme_loo_split']['unread_target_exp_freq5'])} at freq >= 5), of which **{len(unread_exp_in_blind)} also recur in the blind held-out epitaphs** (enabling strict Stage F blind cross-epitaph validation!).

## 3. Verified Comparative Linguistic Corpora
- **Middle Mongolian (*Secret History of the Mongols*, 1228 CE):** {sh['n_sentences']:,d} sections/lines, {sh['n_tokens']:,d} tokens, {sh['n_types']:,d} unique forms.
- **ILCAA 2026 Comparative Mongolic & Dagur Basic Vocabulary:** {len(ilcaa):,d} comparative entries ({len(wm_types)} Written Mongolian, **{len(dagur_types)} Dagur**, {len(kham_types)} Khamnigan types).
- **Baxter–Sagart Middle Chinese (2015):** {len(mc):,d} unique Chinese characters ({sum(len(v) for v in mc.values()):,d} readings) + Liao Early Mandarin normalizer.
- **Negative Controls (unrelated languages):** Basque UD-BDT ({len(basque):,d} types, non-harmonic agglutinative) & Finnish UD-TDT ({len(finnish):,d} types, harmonic agglutinative).
"""
    (EXP_DIR / "notes.md").write_text(notes, encoding="utf-8")

    print("=== EXP00 CORPUS AUDIT COMPLETE ===")
    print(f"Total: {len(docs)} docs, {len(all_blocks):,d} blocks, {total_tokens:,d} graphemes, {len(all_g)} unique graphemes")
    print(f"Explore: {len(exp_blocks):,d} blocks ({sum(exp_g.values()):,d} graphemes) | Blind Test: {len(tst_blocks):,d} blocks ({sum(tst_g.values()):,d} graphemes, {100*sum(tst_g.values())/total_tokens:.1f}%)")
    print("Wikisource vs Frostbyrne audit:")
    for dk, av in audit.items():
        print(f"  {dk:<42} WS={av['ws_blocks']:4d}b/{av['ws_graphemes']:4d}g  FB={av['fb_blocks']:4d}b/{av['fb_graphemes']:4d}g  exact={av['exact_block_match']}")
    print("Kane 2009 observed categories (types / tokens):", dict(cat_counts_all_types), "/", dict(cat_counts_all_tokens))
    print(f"LOO known phonetic (freq>=3/5/10): {len(known_exp_phonetic)} / {len(splits['grapheme_loo_split']['known_phonetic_exp_freq5'])} / {len(splits['grapheme_loo_split']['known_phonetic_exp_freq10'])}")
    print(f"Unread targets (freq>=3/5 / in_blind): {len(unread_exp_freq3)} / {len(splits['grapheme_loo_split']['unread_target_exp_freq5'])} / {len(unread_exp_in_blind)}")
    print(f"Comparanda: SH={sh['n_types']} types ({sh['n_tokens']} tok), ILCAA={len(ilcaa)} entries ({len(dagur_types)} Dagur), MC={len(mc)} zi, Basque={len(basque)}, Finnish={len(finnish)}")


if __name__ == "__main__":
    main()
