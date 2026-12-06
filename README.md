# Model Collapse in Indian Languages (ADNN Project, Option 2)

Code for the study: under identical training, do Hindi, Marathi and Telugu lose quality
faster than English when a small LM is retrained on its own output for 5 generations?
Follows the course brief "Does Model Collapse Hit Indian Languages First?".

- **Setting A (compulsory)**: Qwen2.5-0.5B base, full fine-tuning each generation from the original checkpoint
- **Setting B (recommended)**: GPT-2-style model (~50M parameters) trained from scratch with its own SentencePiece tokenizer
- **Toy**: character n-gram on fake data, CPU only. It only checks that the pipeline runs. **Its numbers are not results.**

## Folder map

```
configs/       base.yaml (Setting A), base_12gb.yaml (Setting A on ~12 GB GPU),
               setting_b.yaml, toy.yaml, tiny_b_cpu.yaml
src/mcindic/   text.py      scripts, words, aksharas, conjuncts, stem/suffix proxy
               clean.py     cleaning rules R1-R8 (brief 4.3)
               data.py      article-level split, exact word budgets, prompts, regimes
               metrics.py   RQ1-RQ3 metrics, bootstrap CIs, change vs gen 0
               loop.py      resumable generational loop (gen 0 shared by all regimes)
               stats.py     collapse rates, interaction test, Spearman CI, safe fraction
               plots.py     report figures
               lid.py       fastText lid.176 / IndicLID wrappers
               backends/    ngram.py (toy), torch_lm.py (Qwen + GPT-2), vllm_worker.py
scripts/       setup: check_env.py | data: prepare_data.py, reclean_data.py, measure_fertility.py
               runs: run_loop.py, phases.sh | results: analyze.py, export_sheets.py
tests/         20 tests (incl. a full toy run + resume, and the Qwen code path on a tiny model)
```

## Getting started

```bash
cd ~/model-collapse
bash setup.sh                         # Python 3.12 env, installs everything, runs tests, GPU check
#   Setting A machine: INSTALL_VLLM=1 bash setup.sh      no sudo rights: add SKIP_APT=1
source ~/venvs/mcindic/bin/activate   # every new terminal
hf auth login                         # then accept the FLORES+ terms on its Hugging Face page
python scripts/check_env.py           # GPU, free memory, which config to use, FLORES+ access

python scripts/prepare_data.py --langs en,hi,mr,te          # ~9M clean words per language
#   data prepared with an older version of the rules?  python scripts/reclean_data.py
#   a language short of words?  python scripts/prepare_data.py --langs te --source sangraha --skip-flores
```

### Fast plan (about 1-1.5 weeks)

```bash
bash scripts/fast_plan.sh a    # 16 GB GPU: Setting A, most important runs first
bash scripts/fast_plan.sh b    # laptop:   Setting B in parallel
```
Cost cuts: Accumulate trains on a 2M-word uniform sample of all data so far (`accumulate_mode=subsample`),
and the second seed, Mix and ablations come after the minimum result on fewer languages. Every step writes
`results/summary.md`, so whatever is finished when time runs out is already usable.

### Setting A (compulsory): GPU with ~12 GB or more

```bash
A_CONFIG=configs/base_12gb.yaml bash scripts/phases.sh week1   # tiny checks, fertility, 1 timed generation per language
A_CONFIG=configs/base_12gb.yaml bash scripts/phases.sh 1       # MINIMUM RESULT: Replace + Accumulate, 4 langs, gens 0-5, 2 seeds, fresh control
A_CONFIG=configs/base_12gb.yaml bash scripts/phases.sh 2       # RQ5 Mix f = 0, 0.05, 0.1, 0.2, 0.5
A_CONFIG=configs/base_12gb.yaml bash scripts/phases.sh 3       # ablations: temperature 0.7, filtering, 1M budget, 8-word prompts
```
With 16 GB or more free, drop `A_CONFIG=...` to use `configs/base.yaml`.

### Setting B: runs on a 4 GB laptop GPU

```bash
bash scripts/phases.sh b-week1   # tiny check + timing
bash scripts/phases.sh b1        # Replace + Accumulate, 4 langs, 3 seeds, fresh control
bash scripts/phases.sh b4        # RQ4 vocab sweep 8k / 32k for hi + te (16k comes from b1)
bash scripts/phases.sh b2 / b3   # optional: Mix and ablations in Setting B
```

Every command is **resumable**: if it stops, run the same line again. `python scripts/run_loop.py --help`
runs single experiments; override any setting with `--set key=value`.

**Tuning (brief: once, on English, then frozen):**
`python scripts/run_loop.py --config configs/base_12gb.yaml --lang en --regime replace --gens 0 --set eval_set=flores_dev lr=1e-5 out_dir=runs_tune_lr1e-5`
for lr ∈ {1e-5, 3e-5, 1e-4} × epochs ∈ {1, 2}; compare `bpc_eval`, then write the best values into `configs/base.yaml`.
Tune on FLORES+ **dev**, never on devtest.

## Settings taken from the brief

| Brief | In code |
|---|---|
| 2M words per language, equal for all; report tokens | `budget_words`; tokens and fertility logged |
| Cleaning: markup removed, lines < 80% expected script dropped, NFC, sentence-level dedup | `clean.py` R1-R8 |
| Prompt = first 16 words of a segment; continue up to 128 tokens; 2M words generated | `prompt_words`, `max_new_tokens`, `budget_words` |
| Sampling temperature 1.0, top-p 0.95 | `temperature`, `top_p` |
| No filtering of generated text except empty outputs; filtering is an ablation | `filter: none` (ablation `filter=clean`) |
| Every generation starts from the same checkpoint (Qwen) / random init (GPT-2) | always |
| Regimes Replace, Accumulate, Mix f ∈ {0, 0.05, 0.1, 0.2, 0.5} | `--regime`, `--mix-f` |
| Fresh real-data control, en + te, generations 1-3 | `--regime fresh` |
| Eval: FLORES+ devtest, held-out 5% Wikipedia (by article), generated sample | `bpc_eval`, `bpc_heldout`, corpus metrics |
| Distinct-1/2 on fixed 50,000-word samples | `distinct_words` |
| Bootstrap CIs, 1,000 resamples over test sentences | `bpc_*_ci`, `n_boot` |
| 2 seeds (A) / 3 seeds (B); interaction regression; Spearman with CI (RQ4) | `seeds`, `stats.py` |
| 500 generated samples saved per generation | `*_samples.jsonl` |
| Results table: setting, language, regime, fraction, generation, seed, metric, value | `results/results_long.csv` |
| Setting B ~50M parameters | 8 layers × 640 dims + 16k vocab |

### Choices the brief leaves open (defaults; tell the professor)

1. Generated text keeps only the continuation, not the 16-word real prompt.
2. If a continuation hits the 128-token limit, its cut last word is dropped.
3. Fixed epochs for every regime, so Accumulate (up to 12M words) gets more optimizer steps; steps are logged.
4. Tail retention, char-bigram retention and JSDs use 200,000 generated words (`eval_words`), equal for every run.
5. The 80% script rule counts letters and vowel signs only: digits, punctuation and spaces belong to every script.
6. Tail loss is also reported minus the fresh-data control (`deg_*_vs_fresh`), because a model trained on any other text also "loses" D0's specific rare words.

## Metrics

RQ1: `bpc_eval`, `bits_per_sent_eval`, `bpc_heldout`, `distinct_1/2`, `unigram_jsd`, `repetition_rate`.
RQ2: `ret_rare_lexeme` (rare words), `ret_rare_inflection` (rare forms of frequent stems), `ret_rare_char_bigram`,
`ret_rare_conjunct`, `ret_count_2 / 3_5 / 6_10`, `wordlen_jsd` (in aksharas).
RQ3: `script_purity`, `latin_word_rate`, `lid_target_rate`. RQ4: `fertility.json`. RQ5: safe-fraction table.
Collapse rate = slope of relative degradation over generations 0-5 (absolute change for JSDs, Latin-word rate
and repetition, which start near 0).

## Outputs

`analyze.py` writes `results*/summary.md`, `results_long.csv` (brief format), `results_wide.csv`, tables
(gen 0 vs real-data ceiling, collapse rates, interaction, tail minus fresh control, safe fraction, fertility,
compute) and figures (`fig_collapse_*`, `fig_tail_retention`, `fig_script_drift`, `fig_fertility_vs_rate`).
`export_sheets.py` writes the native-reader sheets: the stem/suffix check, the LID hand-check, and the
qualitative appendix (5 examples from generations 0, 3 and 5, with translation and comment columns).

## Status

Tested on CPU: all tests, a full toy grid with analysis and figures, real PyTorch Setting B, and the Qwen
code path on a tiny random Qwen2 model. Tested on the RTX 3050 laptop: setup and a tiny Setting B run.
Not yet run: real Qwen2.5-0.5B with vLLM, which is the first job on the Setting A machine (`phases.sh week1`).
IndicLID's Python API still needs checking against its repo; fastText LID works as the default.
Synthetic text is model-generated: label it clearly if you ever share it.
