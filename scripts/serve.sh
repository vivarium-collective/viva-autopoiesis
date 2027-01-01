#!/usr/bin/env bash
# Serve the interactive vivarium-workbench dashboard for this workspace — browse every
# investigation and study, run composites, inspect evidence. Ctrl-C to stop.
#
# Usage: scripts/serve.sh [-- <extra vwb serve args>]
#   e.g. scripts/serve.sh --open        # also open a browser
#        scripts/serve.sh --port 8099
set -euo pipefail
WS_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if ! command -v vwb >/dev/null 2>&1; then
  echo "error: 'vwb' (vivarium-workbench) not on PATH." >&2
  echo "       install it, e.g.:  uv tool install vivarium-workbench" >&2
  exit 127
fi

exec vwb serve --workspace "$WS_ROOT" "$@"
