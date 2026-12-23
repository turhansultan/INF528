#!/bin/bash
set -eu
cd "$(dirname "$0")"
py="$HOME/.venvs/inf528-solar/bin/python"
if [ ! -x "$py" ]; then
    echo 'First, run bash run.sh --check in the chatbot folder.' >&2
    exit 1
fi
exec "$py" -I -B evaluate.py "$@"
