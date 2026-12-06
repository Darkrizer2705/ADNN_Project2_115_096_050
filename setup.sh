#!/usr/bin/env bash
# One-time setup for the Model Collapse project (WSL2 Ubuntu or a Linux GPU server).
# Run from this project folder:   bash setup.sh
# Uses Python 3.12 (some packages do not support Ubuntu's newer default Python yet).
# vLLM is only needed for Setting A:   INSTALL_VLLM=1 bash setup.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
VENV=~/venvs/mcindic
PYVER=3.12

echo "== 1/6  System packages =="
# Shared servers usually give no sudo rights: skip with SKIP_APT=1 (or it is skipped on failure).
if [ "${SKIP_APT:-0}" != "1" ]; then
  { sudo apt-get update && sudo apt-get install -y build-essential git wget curl; } \
    || echo "WARNING: could not install system packages (no sudo?) - continuing; ask the admin if a later step fails."
fi
for t in git wget curl gcc; do command -v $t >/dev/null || echo "WARNING: '$t' not found"; done

echo "== 2/6  Checking the GPU is visible inside WSL =="
if ! nvidia-smi; then
  echo "GPU NOT visible. On WSL: update the Windows NVIDIA driver and run 'wsl --update'."
  echo "On a cluster: run this on a GPU node (e.g. inside an interactive GPU job), not the login node."
  exit 1
fi

echo "== 3/6  Python $PYVER environment ($VENV) =="
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
if [ -x "$VENV/bin/python" ] && ! "$VENV/bin/python" -c "import sys; exit(sys.version_info[:2] != (3, 12))"; then
  echo "   removing old environment (wrong Python version)"
  rm -rf "$VENV"
fi
[ -d "$VENV" ] || uv venv --seed --python "$PYVER" "$VENV"
source "$VENV/bin/activate"
python --version
pip install --upgrade pip wheel

echo "== 4/6  Packages =="
if [ "${INSTALL_VLLM:-0}" = "1" ]; then
  pip install vllm || echo "WARNING: vLLM failed to install - Setting A will use Hugging Face generate (slower)."
fi
pip install -r requirements.txt
pip install -e .

echo "== 5/6  Language-ID model =="
mkdir -p models
[ -f models/lid.176.bin ] || wget -q --show-progress -O models/lid.176.bin \
  https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.bin
[ -d ~/IndicLID ] || git clone -q https://github.com/AI4Bharat/IndicLID ~/IndicLID || true

echo "== 6/6  Checks =="
python -m pytest -q
python scripts/check_env.py

echo
echo "Done. In every new terminal:  cd $HERE && source $VENV/bin/activate"
