#!/usr/bin/env bash
# Every run in results/ and results_B/, in the order it was actually executed on the
# 16 GB GPU machine (the original queue scripts are kept in scripts/run_history/).
# Resumable: if it stops, run it again. Total time: several days on one 16 GB GPU.
#
#   bash scripts/reproduce_all_runs.sh
#
# Seeds are fixed: data_seed=0 (identical D0 / held-out / fresh pools for every run),
# run seeds 0 and 1 (Setting A) and 0 (Setting B), set in the configs and on the command line.
set -euo pipefail
cd "$(dirname "$0")/.."
A=configs/base_12gb.yaml       # same effective batch (32 blocks) as base.yaml
B=configs/setting_b.yaml
SUB="accumulate_mode=subsample"
G="gen_batch_size=512"         # Setting B generation batch; speed only, no effect on results
run() { echo "+ run_loop $*"; python scripts/run_loop.py "$@"; }

# ---- Setting A: Qwen2.5-0.5B --------------------------------------------------------
for l in en hi mr te; do run --config $A --lang $l --regime replace,accumulate --seed 0 --set $SUB; done
run --config $A --lang en,te --regime fresh --seed 0 --gens 3                 # fresh-data control
for l in en hi; do                                                             # ablations 1 and 2
  run --config $A --lang $l --regime replace --seed 0 --set temperature=0.7
  run --config $A --lang $l --regime replace --seed 0 --set filter=clean
done
run --config $A --lang en,hi --regime mix --mix-f 0.1,0.5 --seed 0            # RQ5
for l in en hi mr te; do run --config $A --lang $l --regime replace,accumulate --seed 1 --set $SUB; done
# (Telugu accumulate seed 1 ran out of memory while scoring gen 5; it was resumed with
#  score_batch_size=2, which changes memory use only.)
run --config $A --lang en,hi --regime mix --mix-f 0.05,0.2 --seed 0           # RQ5
run --config $A --lang hi --regime replace --seed 0 --set max_new_tokens=480  # word-matched length
run --config $A --lang te --regime replace --seed 0 --set max_new_tokens=1150 vllm_max_model_len=2048

# ---- Setting B: 50M GPT-2 from scratch ------------------------------------------------
for l in en hi mr te; do run --config $B --lang $l --regime replace,accumulate --seed 0 --set $SUB $G; done
for l in te hi; do for v in 8000 32000; do                                     # RQ4 vocabulary sweep
  run --config $B --lang $l --regime replace --seed 0 --set vocab_size=$v $G
done; done
for l in en hi; do                                                             # ablations 3 and 4
  run --config $B --lang $l --regime replace --seed 0 --set budget_words=1000000 $G
  run --config $B --lang $l --regime replace --seed 0 --set prompt_words=8 $G
done

# ---- Tables and figures ---------------------------------------------------------------
python scripts/analyze.py --runs runs --out results --setting A
python scripts/analyze.py --runs runs --out results_B --setting B
python scripts/make_paper_figures.py results/results_wide.csv results/paper_figures \
    results/table_collapse_rates_per_run.csv results/table_fertility_raw.csv
echo "ALL RUNS DONE"
