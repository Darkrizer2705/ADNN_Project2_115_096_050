# Does Model Collapse Hit Indian Languages First?

Code, configurations and saved results for our ADNN course project (Option 2): a controlled study of
recursive training ("model collapse") in English, Hindi, Marathi and Telugu.

- **Setting A**: Qwen2.5-0.5B base, fully fine-tuned from the original checkpoint at every generation.
- **Setting B**: a GPT-2-style model (about 50M parameters) trained from scratch, with its own SentencePiece tokenizer per language.
- **Regimes**: Replace, Accumulate (2M-word sample of all data so far), Mix (real fraction f = 0.05, 0.1, 0.2, 0.5), and a fresh-data control.
- 2M words per language and generation, 5 generations, FLORES+ devtest as the main evaluation set.

**Main result.** Under Replace, FLORES+ bits per character worsens 2.8% per generation in English and 11-15% in the
Indian languages (Setting A). Most of that gap is a length effect of the 128-token generation cap: with a word-matched
cap it shrinks by 64-86%, and the from-scratch model (Setting B) degrades at the same rate in all four languages.
Details are in the report.

---

## 1. Reproduce every table and figure from the saved results (no GPU, about 1 minute)

The per-generation metrics of all 48 runs are saved in `results/results_wide.csv`. These three commands rebuild
every table and figure in `results/`, `results_B/` and the report from that file:

```bash
pip install -r requirements.txt && pip install -e .

python scripts/analyze.py --from-results results --out results   --setting A   # tables + Setting A figures
python scripts/analyze.py --from-results results --out results_B --setting B   # same tables, Setting B figures
python scripts/make_paper_figures.py results/results_wide.csv results/paper_figures \
       results/table_collapse_rates_per_run.csv results/table_fertility_raw.csv  # report Figures 1-5
```

Where each item in the report comes from:

| Report | File |
|---|---|
| Table 1 (data, fertility, gen-0 BPC) | `results/table_fertility_raw.csv`, `results/table_gen0.csv` |
| Table 2 (collapse rates with 95% CIs) | `results/table_collapse_rates.csv` (metric `bpc_eval`), `results/table_interaction.csv` |
| Table 3 (rare-type loss) | `results/table_collapse_rates.csv` (metrics `ret_rare_*`) |
| Table 4 (RQ5, real-data fraction) | `results/table_collapse_rates.csv` (regime `mix`), `results/table_safe_fraction.csv` |
| Table 5 (word-matched length) | `results/table_collapse_rates.csv` (`max_new_tokens` 480 / 1150) |
| Table 6 (ablations) | `results/table_ablations.csv` |
| Figure 1 (collapse curves) | `results/paper_figures/fig_collapse.pdf` |
| Figure 2 (tail retention) | `results/paper_figures/fig_tail.pdf`, numbers in `results/table_tail_vs_fresh.csv` |
| Figure 3 (script drift) | `results/paper_figures/fig_drift.pdf` |
| Figure 4 (fertility vs collapse rate, RQ4) | `results/paper_figures/fig_fertility.pdf`, `results/table_fertility.csv`, Spearman in `results/summary.md` |
| Figure 5 (words per continuation) | `results/paper_figures/fig_length.pdf`, `results/table_words_per_continuation*.csv` |

`results_long.csv` is the results table in the brief's format: one row per setting, language, regime, fraction,
generation, seed and metric. `summary.md` shows all tables in one page.

## 2. Re-run the experiments (GPU)

```bash
bash setup.sh                         # Python 3.12 venv, packages, fastText LID model, tests, GPU check
#   with vLLM (Setting A generation):  INSTALL_VLLM=1 bash setup.sh      no sudo rights: SKIP_APT=1
source ~/venvs/mcindic/bin/activate
hf auth login                         # then accept the FLORES+ terms on its Hugging Face page
python scripts/check_env.py

# data: unpack the release (section 3), then FLORES+ and a checksum check
python scripts/prepare_data.py --langs en,hi,mr,te --skip-wiki
python scripts/verify_splits.py --check data_manifest/manifest.json
bash scripts/reproduce_all_runs.sh                     # every run, in the order it was executed
```

`scripts/reproduce_all_runs.sh` lists all 48 runs with their exact settings. All runs used one 16 GB GPU with
`configs/base_12gb.yaml` (Setting A; the same effective batch of 32 blocks as `base.yaml`) and
`configs/setting_b.yaml` (Setting B). The original queue scripts are in `scripts/run_history/`.
Single runs: `python scripts/run_loop.py --help`; any config value can be overridden with `--set key=value`.

Raw run outputs (models, generated corpora, 500 samples per generation, `metrics.jsonl` per run) are written to
`runs/` and are too large for Git; see section 5.

## 3. Data

The cleaned Wikipedia corpora and the exact D0 / held-out / fresh splits used in every run are released as
GitHub release assets, with SHA-256 checksums of every file in `data_manifest/manifest.json`.
`data_manifest/README.md` describes the data, the licences and three ways to get it:

1. **Download the release** and check it: `python scripts/verify_splits.py --check data_manifest/manifest.json`.
2. **Rebuild the splits** from the released corpora with `scripts/make_splits.py` (same code as the runs,
   byte-identical output).
3. **Rebuild the corpora** from Wikipedia with `scripts/prepare_data.py` (pinned to revision
   `b04c8d1c`; may select slightly different articles, see `data_manifest/README.md`).

FLORES+ is not redistributed (its terms ask not to); `python scripts/prepare_data.py --skip-wiki` downloads it.

## 4. Seeds and determinism

| What | Seed |
|---|---|
| Wikipedia streaming shuffle in `prepare_data.py` | `--seed 0` |
| D0 / held-out / fresh-pool split (`data.split_pools`) | `data_seed: 0` (identical for every run seed) |
| Prompt order, training data order, Mix and Accumulate sampling | run seed (`random.Random`, derived per generation) |
| Model training (`torch.manual_seed`, also seeds CUDA) | run seed |
| Generation (vLLM engine seed or `torch.manual_seed`) | derived from run seed, chunk and folder name (`loop.generate_words`) |
| Bootstrap CIs | run seed (`np.random.default_rng`) |

Run seeds: 0 and 1 in Setting A main runs; 0 in Setting B, Mix, word-matched and ablation runs.
GPU kernels (cuBLAS, flash attention, vLLM batching) are not bit-wise deterministic, so a re-run gives
very close but not identical numbers. Early Telugu generations fell back from vLLM to Hugging Face
`generate` with the same sampling settings.

## 5. Where the large outputs are

| Item | Location |
|---|---|
| Saved results (all tables and figures) | this repository, `results/` and `results_B/` |
| Raw runs, 500 generated samples per language / regime / generation, gen-0 models | `runs/` on the experiment machine; archive `mc_results_backup.tar.gz` (link: TODO) |
| Report | `report/Model_Collapse_Indian_Languages_Report.pdf` |

## 6. Repository map

```
configs/       base.yaml (Setting A), base_12gb.yaml (used for all Setting A runs), setting_b.yaml, toy.yaml, tiny_b_cpu.yaml
src/mcindic/   text.py (scripts, aksharas, conjuncts, stem/suffix proxy), clean.py, data.py (pools, regimes),
               metrics.py, loop.py (generational loop), stats.py (collapse rates, interaction, Spearman, safe fraction),
               plots.py, lid.py, backends/ (Qwen, GPT-2 + SentencePiece, vLLM worker, toy n-gram)
scripts/       prepare_data.py, reclean_data.py, make_splits.py, verify_splits.py, export_splits.py,
               measure_fertility.py, run_loop.py, reproduce_all_runs.sh,
               analyze.py, make_paper_figures.py, export_sheets.py, check_env.py, make_toy_data.py,
               fast_plan.sh / phases.sh (the original run plans), run_history/ (the queues actually executed)
data_manifest/ dataset description, licences, checksums of every corpus and split (manifest.json)
tests/         unit tests, a full toy run with resume, and the Qwen code path on a tiny model: pytest -q
results/       saved results, Setting A figures, paper_figures/
results_B/     the same tables with Setting B figures
```

## 7. Protocol choices and departures from the brief

1. Generated text keeps only the continuation, not the 16-word prompt. Each continuation is one training line.
2. If a continuation hits the 128-token cap, its possibly cut last word is dropped.
3. Accumulate trains on a uniform 2M-word sample of D0 + S1..Sk (`accumulate_mode=subsample`), so every generation costs the same as Replace.
4. Learning rate and epochs were left at their defaults, not tuned on English.
5. Mix and ablations 1-2 (temperature, filtering) ran on English and Hindi; ablations 3-4 (1M budget, 8-word prompts) ran in Setting B.
6. Setting B used one seed (the brief asks for three) and has no fresh-data control.
7. Tail retention, JSDs and drift use 200,000 generated words per generation; distinct-n uses 50,000.
8. Tail loss is also reported minus the fresh-data control (`deg_*_vs_fresh`).

Generated text in `runs/` is model output, not real Wikipedia text; label it as synthetic if you share it.
