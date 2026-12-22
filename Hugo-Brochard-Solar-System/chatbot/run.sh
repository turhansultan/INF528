#!/bin/bash
# macOS launcher. All project files stay in this folder. Virtualenv lives outside it.
set -eu
cd "$(dirname "$0")"
if ! command -v ollama >/dev/null 2>&1 && [ -x /Applications/Ollama.app/Contents/Resources/ollama ]; then
    export PATH="/Applications/Ollama.app/Contents/Resources:$PATH"
fi
if ! command -v ollama >/dev/null 2>&1; then
    echo 'Install and open Ollama from https://ollama.com/download/mac, then retry.' >&2
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; sys.exit(sys.version_info < (3,9))'; then
    echo 'Python 3.9+ required. Install Python 3 from https://www.python.org/downloads/macos/.' >&2
    exit 1
fi
export OLLAMA_HOST=127.0.0.1:11434
if ! ollama list >/dev/null 2>&1; then
    if [ "$(uname -s)" = Darwin ]; then open -a Ollama || true; fi
    for i in {1..15}; do
        if ollama list >/dev/null 2>&1; then break; fi
        sleep 1
    done
fi
if ! ollama list >/dev/null 2>&1; then
    echo 'Open the Ollama app or run ollama serve in another Terminal, then retry.' >&2
    exit 1
fi
MODEL="${SOLAR_MODEL:-qwen3:4b}"
if ! ollama list | awk 'NR>1 {print $1}' | grep -Fxq -- "$MODEL"; then
    echo "Downloading $MODEL locally (qwen3:4b is about 2.5 GB)..."
    ollama pull "$MODEL"
fi
VENV="${HOME}/.venvs/inf528-solar"
if [ ! -x "$VENV/bin/python" ]; then
    echo "Preparing the Python environment..."
    python3 -m venv "$VENV"
fi
if ! "$VENV/bin/python" -I -c 'import neo4j; assert (5,26)<=tuple(map(int,neo4j.__version__.split(".")[:2]))<(7,0)' >/dev/null 2>&1; then
    "$VENV/bin/python" -I -m pip install --disable-pip-version-check -r requirements.txt
fi
exec "$VENV/bin/python" -I -B solar_chat.py "$@"
