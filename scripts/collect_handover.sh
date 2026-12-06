#!/usr/bin/env bash
# Run ONCE on the experiment machine (the one with ~/model-collapse/runs). About 10-20 minutes.
# Collects everything the remaining deliverables need, into ~/model-collapse/handover_out/:
#
#   requirements.lock.txt, env.txt     exact package versions, Python, CUDA, GPU     (deliverable 8)
#   mc_indic_data_{en,hi,mr,te}.tar.gz cleaned corpora + exact splits, manifest.json  (deliverable 9)
#   mc_runs_light.tar.gz               metrics.jsonl, eval/geninfo/metrics json and the 500 saved
#                                      samples of every run and generation, no models (deliverables 10, 11)
#
#   cd ~/model-collapse && git pull && bash scripts/collect_handover.sh
set -euo pipefail
cd "$(dirname "$0")/.."
source ~/venvs/mcindic/bin/activate 2>/dev/null || true
OUT=handover_out
mkdir -p "$OUT"

echo "== 1/3 environment"
pip freeze > "$OUT/requirements.lock.txt"
{ echo "python: $(python --version 2>&1)"
  python -c "import torch; print('torch', torch.__version__, 'cuda', torch.version.cuda, 'cudnn', torch.backends.cudnn.version())" 2>&1
  python -c "import vllm; print('vllm', vllm.__version__)" 2>&1 || true
  python -c "import transformers, datasets; print('transformers', transformers.__version__, 'datasets', datasets.__version__)" 2>&1
  uname -a; nvidia-smi 2>&1 | head -15
} > "$OUT/env.txt"

echo "== 2/3 data release (deliverable 9)"
python scripts/export_splits.py --runs runs --data data --out "$OUT"

echo "== 3/3 light copy of the runs (no model weights, no 2M-word corpora)"
find runs -type f \( -name 'metrics.jsonl' -o -name '*_samples.jsonl' -o -name '*_geninfo.json' \
     -o -name '*_metrics.json' -o -name 'eval.json' -o -name 'train_info.json' -o -name 'fertility.json' \
     -o -name 'real_ceiling_*.json' -o -name 'pools.json' \) > "$OUT/runs_light_files.txt"
tar czf "$OUT/mc_runs_light.tar.gz" -T "$OUT/runs_light_files.txt"
python scripts/verify_splits.py --runs runs --data data --check "$OUT/manifest.json" || true

echo
ls -lh "$OUT"
echo "Send the whole $OUT folder (e.g. zip it to Google Drive)."
