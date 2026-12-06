#!/usr/bin/env bash
set -uo pipefail
cd ~/model-collapse && source ~/venvs/mcindic/bin/activate
while pgrep -f after_a4.sh > /dev/null; do sleep 300; done
A=configs/base_12gb.yaml
# FIX: A4 crashed with OOM in scoring (Telugu accumulate seed1 gen5 eval). Resume with score_batch_size=2 (no effect on results).
python scripts/run_loop.py --config $A --lang te --regime accumulate --seed 1 --set accumulate_mode=subsample score_batch_size=2
python scripts/analyze.py --runs runs --out results --setting A
python scripts/run_loop.py --config $A --lang hi --regime replace --seed 0 --set max_new_tokens=480
python scripts/run_loop.py --config $A --lang te --regime replace --seed 0 --set max_new_tokens=1150 vllm_max_model_len=2048
python scripts/analyze.py --runs runs --out results --setting A
echo "QUEUE 2 DONE"
