# Experiment 08: Literature Reconciliation Crosswalk (Róna-Tas 2026) & Multi-Layer Lexicon

## Summary
- **Corpus totals:** 10,399 grapheme tokens across 335 observed types.
- **Kane (2009) undeciphered frontier:** 67 types (240 tokens).
- **Róna-Tas (2026, vol. II, pp. 803–810) matched proposals:** **26 types** (100 tokens) — including 24 phonetic transcriptions and 2 semantic glosses (`U+18B50 ETERNAL`, `U+18C68 WINE`).
- **Remaining unmatched after EXP08:** 41 types (140 tokens; includes 10 tokens of the `U+18CD1` `qudug` ligature component audited in EXP10/EXP11).

## Non-Destructive Layering Principle
- `data/processed/kane2009_lexicon.json` is **never modified**.
- All published proposals are stored in a dedicated `ronatas2026` layer inside `data/processed/lexicon_multilayer.json` alongside `kane2009`, `otake2017`, `exp07_ou_split`, `babelstone_calendar`, and `ligature_notes`.

## Multi-Layer Lexicon Summary (`data/processed/lexicon_multilayer.json`)
- Total KSS signs indexed: **470**
- Otake (2017) vowel-class annotations: **38**
- EXP07 blind-validated `/ö,ü/` vs `/o,u/` split profiles: **43**
- Róna-Tas (2026) proposals: **26**
- Consensus display tiers: `{'tier1_kane2009': 288, 'tier4_undeciphered': 155, 'tier3_ronatas2026_proposal': 25, 'tier2_babelstone_calendar': 1, 'tier2_ligature_component': 1}`

## Matched Róna-Tas (2026) Proposals
| Unicode | Glyph | Hohhot ID | Kane No. | Proposal | Kind | Tokens | Page | Notes |
|---|---|---:|---|---|---|---:|---:|---|
| U+18B50 | 𘭐 | 63 | 063 | `ETERNAL` | semantic_gloss | 12 | 804 | Semantic gloss only. Do not assign phonetic value. |
| U+18BC2 | 𘯂 | 316 | 316 | `zhul` | published_transcription | 10 | 809 | Do not conflate with 316.1 or 316.2 (COMPOSE variants). |
| U+18C5D | 𘱝 | 336 | 336 | `ul2` | published_transcription | 9 | 809 | Preverbal negation. Older gi reading; keep both hypotheses. |
| U+18CA7 | 𘲧 | 141 | 141 | `dalu` | published_transcription | 9 | 805 | Seven; source gives dalu and CWJ dol. Keep competing readings. |
| U+18CC1 | 𘳁 | 212 | 212 | `od2` | published_transcription | 8 | 807 |  |
| U+18B9F | 𘮟 | 287 | 287 | `xar` | published_transcription | 6 | 808 |  |
| U+18BB7 | 𘮷 | 310 | 310 | `li4` | published_transcription | 5 | 808 | BabelStone labels COMPOSE2; do not conflate transcription systems. |
| U+18CB9 | 𘲹 | 158 | 158 | `l4` | published_transcription | 5 | 806 |  |
| U+18C8F | 𘲏 | 121 | 121 | `un3` | published_transcription | 4 | 805 | Source marks n.i.; preserve this qualification. |
| U+18BC4 | 𘯄 | 318 | 318 | `na2` | published_transcription | 3 | 809 |  |
| U+18C0C | 𘰌 | 204 | 204 | `de2` | published_transcription | 3 | 807 |  |
| U+18C70 | 𘱰 | 350 | 350 | `d2` | published_transcription | 3 | 809 |  |
| U+18C7D | 𘱽 | 363 | 363 | `che` | published_transcription | 3 | 810 |  |
| U+18C8E | 𘲎 | 120 | 120 | `shi` | published_transcription | 3 | 805 |  |
| U+18B0F | 𘬏 | 10 | 010 | `hoii` | published_transcription | 2 | 803 |  |
| U+18B2F | 𘬯 | 38 | 038 | `ri3` | published_transcription | 2 | 804 |  |
| U+18B39 | 𘬹 | 43 | 043 | `mod` | published_transcription | 2 | 804 |  |
| U+18BFF | 𘯿 | 193 | 193 | `nas` | published_transcription | 2 | 806 |  |
| U+18C96 | 𘲖 | 128 | 128 | `ri2` | published_transcription | 2 | 805 | Source differs from alternative zhi2 transcription in BabelStone. |
| U+18B38 | 𘬸 | 42 | 042 | `kus` | published_transcription | 1 | 804 |  |
| U+18B73 | 𘭳 | 91 | 091 | `do2` | published_transcription | 1 | 805 |  |
| U+18BE0 | 𘯠 | 173 | 173 | `jel` | published_transcription | 1 | 806 |  |
| U+18C05 | 𘰅 | 198 | 198 | `hiu` | published_transcription | 1 | 806 |  |
| U+18C16 | 𘰖 | 223 | 223 | `mu2` | published_transcription | 1 | 807 |  |
| U+18C68 | 𘱨 | 342 | 342 | `WINE` | semantic_gloss | 1 | 809 | Semantic gloss only, not a phonetic value. Competing uid~ud proposal: https://journal.num.edu.mn/ms/article/view/10331 |
| U+18CC6 | 𘳆 | 216 | 216 | `hus` | published_transcription | 1 | 807 |  |
