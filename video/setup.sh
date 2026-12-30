#!/usr/bin/env bash
# Two environments: Qwen3-TTS for the voices, Whisper for the check. Needs uv and Python 3.11.
set -euo pipefail
cd "$(dirname "$0")"
for env in qwen check; do
  uv venv -q -p 3.11 ".venv-$env"
  VIRTUAL_ENV="$PWD/.venv-$env" uv pip install -q -r "requirements/$env.txt"
done
echo "Ready: .venv-qwen, .venv-check"
