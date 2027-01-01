#!/usr/bin/env bash
# Run the same checks CI runs (.github/workflows/check.yml), locally.
# Usage: scripts/check.sh
set -euo pipefail
WS_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$WS_ROOT"

run() { echo ">>> $*"; "$@"; }

run uv run --locked python -m viva_autopoiesis.equilibrium
run uv run --locked python -m discovery_engine.discover status autopoiesis
run uv run --locked python -m discovery_engine.discover lint
run uv run --locked python -m viva_autopoiesis.check
run uv run --locked python -m viva_autopoiesis.check_s2

echo "all checks passed"
