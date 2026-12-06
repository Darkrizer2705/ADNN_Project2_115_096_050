#!/usr/bin/env bash
# FAST PLAN (about 1-1.5 weeks): the most important runs first, so whatever is finished
# when time runs out is already a usable result. Resumable: if it stops, run it again.
#
#   New system (16 GB GPU, Setting A):   bash scripts/fast_plan.sh a
#   Laptop (4 GB GPU, Setting B):        bash scripts/fast_plan.sh b
#
# Cost cuts vs the full brief (state them in the report; agree them with the professor):
#   - Accumulate trains on a 2M-word uniform sample of D0 + S1..Sk (accumulate_mode=subsample),
#     so each generation costs the same as Replace instead of growing to 6x.
#   - Seed 1, Mix and ablations run only after the minimum result, on fewer languages.
set -euo pipefail
cd "$(dirname "$0")/.."
A=${A_CONFIG:-configs/base_12gb.yaml}
B=configs/setting_b.yaml
FAST="accumulate_mode=subsample"
step() { echo; echo "######## $(date '+%a %d %b %H:%M')  $*"; }
run() { echo "+ run_loop $*"; python scripts/run_loop.py "$@"; }
an() { python scripts/analyze.py --runs runs --out "$1" --setting "$2" > /dev/null 2>&1 \
         && echo "  -> updated $1/summary.md" || echo "  (analysis failed; runs continue - tell Claude)"; }

case "${1:-}" in
  a)
    step "A0  tiny check on Telugu (memory, ~15 min)"
    run --config $A --lang te --regime replace --tiny
    step "A1  MINIMUM RESULT, seed 0: Replace + Accumulate, gens 0-5, en hi mr te"
    for l in en hi mr te; do run --config $A --lang $l --regime replace,accumulate --seed 0 --set $FAST; an results A; done
    step "A2  fresh real-data control: en + te, gens 1-3"
    run --config $A --lang en,te --regime fresh --seed 0 --gens 3; an results A
    step "A3  compulsory ablations (temperature 0.7, filtering): Replace, en + hi"
    for l in en hi; do
      run --config $A --lang $l --regime replace --seed 0 --set temperature=0.7
      run --config $A --lang $l --regime replace --seed 0 --set filter=clean
    done; an results A
    step "A5  RQ5 Mix f = 0.1, 0.5: en + hi (f = 0 is Replace)"
    run --config $A --lang en,hi --regime mix --mix-f 0.1,0.5 --seed 0; an results A
    step "A4  second seed: Replace + Accumulate, en hi mr te"
    for l in en hi mr te; do run --config $A --lang $l --regime replace,accumulate --seed 1 --set $FAST; an results A; done
    step "ALL DONE (Setting A)" ;;
  b)
    step "B0  tiny check"
    run --config $B --lang te --regime replace --tiny
    step "B1  Setting B, seed 0: Replace + Accumulate, gens 0-5, en hi mr te (vocab 16k)"
    for l in en hi mr te; do run --config $B --lang $l --regime replace,accumulate --seed 0 --set $FAST; an results_B B; done
    step "B2  RQ4 vocab sweep 8k / 32k: hi + te, Replace"
    for l in te hi; do for v in 8000 32000; do
      run --config $B --lang $l --regime replace --seed 0 --set vocab_size=$v
    done; done; an results_B B
    step "B3  ablations 3 + 4 (1M-word budget, 8-word prompts): te + en, Replace"
    for l in te en; do
      run --config $B --lang $l --regime replace --seed 0 --set budget_words=1000000
      run --config $B --lang $l --regime replace --seed 0 --set prompt_words=8
    done; an results_B B
    step "B4  seeds 1 and 2: Replace + Accumulate"
    for s in 1 2; do for l in en hi mr te; do
      run --config $B --lang $l --regime replace,accumulate --seed $s --set $FAST
    done; done; an results_B B
    step "ALL DONE (Setting B)" ;;
  *) echo "usage: bash scripts/fast_plan.sh a   (16 GB GPU)   |   bash scripts/fast_plan.sh b   (laptop)"; exit 1 ;;
esac
