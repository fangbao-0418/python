#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="crewai311"
PY_VER="3.11"

if ! command -v conda >/dev/null 2>&1; then
  echo "conda not found. Install Miniconda/Anaconda first." >&2
  exit 1
fi

# Create env if missing
if ! conda env list | awk '{print $1}' | grep -qx "${ENV_NAME}"; then
  conda create -n "${ENV_NAME}" python="${PY_VER}" -y
fi

# Activate env (works in bash/zsh)
# shellcheck disable=SC1091
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate "${ENV_NAME}"

# Install onnxruntime from conda-forge (required version)
conda install -c conda-forge onnxruntime=1.22.0 -y

# Install Python deps
pip install -r requirements.txt
pip install -r requirements-agent-deps.txt
pip install --no-deps -r requirements-agent-core-conda.txt

pip check

printf "\nDone. Activate with: conda activate %s\n" "${ENV_NAME}"
