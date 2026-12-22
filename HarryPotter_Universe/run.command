#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONPATH
export INF528_CACHE="${INF528_CACHE:-$PWD/.cache}"
export OPENAI_MODEL="${OPENAI_MODEL:-gpt-6-luna}"
if [[ "${1:-chat}" == chat ]]; then echo "OpenAI modeli  $OPENAI_MODEL · Flex"; fi
if [[ ! -x .venv/bin/python ]]; then
  PYTHON=""
  if command -v python3.12 >/dev/null 2>&1; then
    PYTHON=$(command -v python3.12)
  elif command -v uv >/dev/null 2>&1; then
    PYTHON=$(uv python find 3.12 --no-python-downloads 2>/dev/null || true)
  elif [[ -x "$HOME/.local/bin/uv" ]]; then
    PYTHON=$("$HOME/.local/bin/uv" python find 3.12 --no-python-downloads 2>/dev/null || true)
  fi
  if [[ -z "$PYTHON" ]]; then PYTHON=python3; fi
  if ! "$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3,12))' 2>/dev/null; then
    echo "Please install Python 3.12 and try again." >&2
    exit 1
  fi
  "$PYTHON" -m venv .venv
fi
PY=.venv/bin/python
if ! cmp -s requirements.txt .venv/inf528-installed.txt; then
  if command -v uv >/dev/null 2>&1 && uv pip install --offline --python "$PY" -r requirements.txt >/dev/null 2>&1; then
    echo "Dependencies installed from the local uv cache."
  else
    "$PY" -m pip --version >/dev/null 2>&1 || "$PY" -m ensurepip
    "$PY" -m pip install -r requirements.txt
  fi
  cp requirements.txt .venv/inf528-installed.txt
fi
case "${1:-chat}" in
  test) exec "$PY" -m src.selftest ;;
  multilingual) exec "$PY" -m src.multilang ;;
  ui) exec "$PY" -m src.webui ;;
  review) "$PY" -m src.evaluate --review "${2:?Pass the exact runs/... folder}" ;;
  *) "$PY" -m src.demo "$@" ;;
esac
