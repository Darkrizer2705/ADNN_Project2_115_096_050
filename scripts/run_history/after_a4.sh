#!/usr/bin/env bash
set -uo pipefail
cd ~/model-collapse && source ~/venvs/mcindic/bin/activate
while pgrep -f fast_plan_v2.sh > /dev/null; do sleep 300; done   # wait for A4
A=configs/base_12gb.yaml; B=configs/setting_b.yaml
G="gen_batch_size=512"   # faster generation on 16 GB; does not change results
for l in en hi mr te; do python scripts/run_loop.py --config $B --lang $l --regime replace,accumulate --seed 0 --set accumulate_mode=subsample $G; done
python scripts/analyze.py --runs runs --out results_B --setting B
for l in te hi; do for v in 8000 32000; do python scripts/run_loop.py --config $B --lang $l --regime replace --seed 0 --set vocab_size=$v $G; done; done
python scripts/analyze.py --runs runs --out results_B --setting B
for l in en hi; do
  python scripts/run_loop.py --config $B --lang $l --regime replace --seed 0 --set budget_words=1000000 $G
  python scripts/run_loop.py --config $B --lang $l --regime replace --seed 0 --set prompt_words=8 $G
done
python scripts/analyze.py --runs runs --out results_B --setting B
python scripts/run_loop.py --config $A --lang en,hi --regime mix --mix-f 0.05,0.2 --seed 0
python scripts/analyze.py --runs runs --out results --setting A
echo "ALL DONE"
