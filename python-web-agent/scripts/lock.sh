#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP_DIR="${ROOT_DIR}/.venv-lock"

if [ -d "${TMP_DIR}" ]; then
  rm -rf "${TMP_DIR}"
fi

python -m venv "${TMP_DIR}"
# shellcheck disable=SC1091
source "${TMP_DIR}/bin/activate"

pip install -r "${ROOT_DIR}/requirements.txt"
pip install -r "${ROOT_DIR}/requirements-agent-deps.txt"
pip install --no-deps -r "${ROOT_DIR}/requirements-agent-core.txt"

pip freeze > "${ROOT_DIR}/requirements-lock.txt"

deactivate
rm -rf "${TMP_DIR}"

printf "Wrote %s\n" "${ROOT_DIR}/requirements-lock.txt"
