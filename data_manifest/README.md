# Datasets and splits

## What was used

| Language | Source | Clean words | D0 | Held-out | Fresh pools |
|---|---|---|---|---|---|
| English | Wikipedia 20231101.en | 8.70M | 2M | 100k | 3 × 2M |
| Hindi | Wikipedia 20231101.hi | 8.68M | 2M | 100k | 3 × 2M (not used in runs) |
| Marathi | Wikipedia 20231101.mr | 8.27M | 2M | 100k | 3 × 2M (not used in runs) |
| Telugu | Wikipedia 20231101.te | 8.50M | 2M | 100k | 3 × 2M |

- **Wikipedia**: Hugging Face `wikimedia/wikipedia`, revision `b04c8d1ceb2f5cd4588862100d08de323dccfbaa`
  (unchanged since 2024-01-09), streamed with shuffle seed 0 and buffer 20,000.
- **Cleaning** (`src/mcindic/clean.py`): NFC normalisation; markup and URLs removed; lines with less than 80% of
  letters in the expected script dropped; sentence-level deduplication across each language; articles under 50
  words dropped.
- **Splits** (`mcindic.data.split_pools`, `data_seed=0`): articles are shuffled once and assigned whole to
  D0 → held-out → fresh 1-3, each cut to its exact word budget. The same splits are used by every run seed.
  Setting A and Setting B build identical pools from the same `articles.jsonl`; the Setting B 1M-word ablation
  uses its own 1M-word pools (`pools/data0_b1000000/`).
- **Evaluation**: FLORES+ devtest (`openlanguagedata/flores_plus`; revision in `manifest.json`).

## How to get them

**1. Download the released data (recommended).** The cleaned corpora and the exact splits used in the
experiments are in the repository's GitHub release `data-v1` (`mc_indic_data_{en,hi,mr,te}.tar.gz`).
Unpack them in the repository root, then check every file against the committed checksums:

```bash
for l in en hi mr te; do tar xzf mc_indic_data_$l.tar.gz; done
python scripts/prepare_data.py --langs en,hi,mr,te --skip-wiki   # FLORES+ only (gated: hf auth login first)
python scripts/verify_splits.py --runs runs --data data --check data_manifest/manifest.json
```

**2. Rebuild the splits from the released corpora.** `scripts/make_splits.py` runs the same code as the
experiments and writes byte-identical split files (tested):

```bash
python scripts/make_splits.py --config configs/base_12gb.yaml --langs en,hi,mr,te
python scripts/make_splits.py --config configs/setting_b.yaml --langs en,hi,mr,te
python scripts/make_splits.py --config configs/setting_b.yaml --langs en,hi --set budget_words=1000000
python scripts/verify_splits.py --runs runs --data data --check data_manifest/manifest.json
```

**3. Rebuild the corpora from Wikipedia.** `scripts/prepare_data.py` downloads the pinned revision and applies
the current cleaning rules. Our corpora were first downloaded with an earlier version of the rules and then
re-cleaned with `scripts/reclean_data.py` (see the `cleaning` section of `manifest.json`), so a fresh download
can select a slightly different set of articles. Use the released corpora when exact reproduction matters.

## Licences

- **Wikipedia** text is available under CC BY-SA and the GFDL (https://dumps.wikimedia.org/legal.html). Our
  cleaned and split version is shared under CC BY-SA 4.0 with attribution to the Wikipedia contributors
  (`LICENSE_DATA.md` in every archive).
- **FLORES+** is CC BY-SA 4.0, but its terms ask users not to use it as training data and not to redistribute
  it publicly without protection against scraping. We therefore do not include it; `scripts/prepare_data.py`
  downloads it at the recorded revision after you accept the terms on Hugging Face.
- **Generated text** (the synthetic corpora and samples) is model output, not Wikipedia text.

## Files

- `manifest.json`: SHA-256, line and word counts of every corpus, split and FLORES+ file used, the FLORES+
  revision per language, and the cleaning statistics. Written on the experiment machine by
  `scripts/export_splits.py`.
