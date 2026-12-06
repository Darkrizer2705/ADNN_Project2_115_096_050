#!/usr/bin/env bash
# Run the plan's phases. Every command is resumable: if it stops (power cut, crash,
# laptop sleep), run the same line again and it continues where it left off.
#
# Setting B only (small GPT-2 from scratch; fits a 4 GB laptop GPU):
#   bash scripts/phases.sh b-week1   # tiny checks + one timed generation-0 per language
#   bash scripts/phases.sh b1        # minimum result: replace + accumulate, 4 langs, 3 seeds (+ fresh control)
#   bash scripts/phases.sh b2        # RQ5 mix fractions (brief: Mix may be Setting A only if time is short)
#   bash scripts/phases.sh b3        # ablations: temperature 0.7, filtering (clean rules)
#   bash scripts/phases.sh b4        # RQ4 vocab sweep 8k / 32k for hi + te (16k comes from b1)
#
# Setting A (Qwen2.5-0.5B, COMPULSORY, needs ~12 GB GPU memory):
#   A_CONFIG=configs/base_12gb.yaml bash scripts/phases.sh week1 | 1 | 2 | 3
#   week1 = tiny checks + timing, 1 = minimum result, 2 = Mix (RQ5), 3 = ablations
set -euo pipefail
cd "$(dirname "$0")/.."
A=${A_CONFIG:-configs/base.yaml}   # 12 GB GPU: A_CONFIG=configs/base_12gb.yaml bash scripts/phases.sh week1
B=configs/setting_b.yaml
run() { echo "+ $*"; python scripts/run_loop.py "$@"; }

case "${1:-}" in
  b-week1)
    run --config $B --lang te --regime replace --tiny
    for l in en hi mr te; do run --config $B --lang $l --regime replace --seed 0 --gens 0; done
    python scripts/analyze.py --runs runs --out results_B --setting B ;;
  b1)
    for l in en hi mr te; do run --config $B --lang $l --regime replace,accumulate; done
    run --config $B --lang en,te --regime fresh --gens 3
    python scripts/analyze.py --runs runs --out results_B --setting B ;;
  b2)
    for l in en hi mr te; do run --config $B --lang $l --regime mix --mix-f 0,0.05,0.1,0.2,0.5; done
    python scripts/analyze.py --runs runs --out results_B --setting B ;;
  b3)
    for l in en hi mr te; do
      run --config $B --lang $l --regime replace --set temperature=0.7
      run --config $B --lang $l --regime replace --set filter=clean
    done
    python scripts/analyze.py --runs runs --out results_B --setting B ;;
  b4)
    for l in hi te; do for v in 8000 32000; do
      run --config $B --lang $l --regime replace --set vocab_size=$v
    done; done
    python scripts/analyze.py --runs runs --out results_B --setting B ;;
  week1)
    python scripts/measure_fertility.py
    for l in en hi mr te; do run --config $A --lang $l --regime replace --tiny; done
    for l in en hi mr te; do run --config $A --lang $l --regime replace --seed 0 --gens 0; done
    python scripts/analyze.py --runs runs --out results ;;
  1)
    for l in en hi mr te; do run --config $A --lang $l --regime replace,accumulate --seed 0,1; done
    run --config $A --lang en,te --regime fresh --seed 0,1 --gens 3
    python scripts/analyze.py --runs runs --out results ;;
  2)
    for l in en hi mr te; do run --config $A --lang $l --regime mix --mix-f 0,0.05,0.1,0.2,0.5 --seed 0,1; done
    python scripts/analyze.py --runs runs --out results ;;
  3)
    for l in en hi mr te; do
      run --config $A --lang $l --regime replace --seed 0,1 --set temperature=0.7
      run --config $A --lang $l --regime replace --seed 0,1 --set filter=clean
    done
    # two more ablations (brief: at least four), English + Telugu to save GPU time
    for l in en te; do
      run --config $A --lang $l --regime replace --seed 0,1 --set budget_words=1000000
      run --config $A --lang $l --regime replace --seed 0,1 --set prompt_words=8
    done
    python scripts/analyze.py --runs runs --out results ;;
  *) echo "usage: bash scripts/phases.sh b-week1|b1|b2|b3|b4   (Setting A: week1|1|2|3)"; exit 1 ;;
esac
