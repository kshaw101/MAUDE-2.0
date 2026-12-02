#!/usr/bin/env bash
# Run from an existing Codespace checkout. No Git edits, stash, or reset.
set -euo pipefail
repo_dir="$(git rev-parse --show-toplevel)"
env_dir="${DEVICE_INSIGHT_APP_ENV:-$HOME/.venvs/device-insight-provider}"
if [ ! -x "$env_dir/bin/python" ]; then
  python3 -m venv "$env_dir"
fi
"$env_dir/bin/python" -m pip install -r "$repo_dir/device-insight/requirements.txt"
exec "$env_dir/bin/python" -m streamlit run "$repo_dir/device-insight/provider_app.py" \
  --server.address 0.0.0.0 --server.port "${PORT:-8501}" --server.headless true
