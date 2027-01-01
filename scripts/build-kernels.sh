#!/usr/bin/env bash
# Compile the C++17 molecular-dynamics kernels — a fast toolchain sanity check.
#
# The Python run drivers compile these on demand; this script just confirms a working
# C++17 compiler is present and the kernels build. Binaries go to build/kernels/ (gitignored)
# unless SYNTAX_ONLY=1, which only type-checks.
#
# Usage: scripts/build-kernels.sh            # compile to build/kernels/
#        SYNTAX_ONLY=1 scripts/build-kernels.sh
set -euo pipefail
WS_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$WS_ROOT/viva_autopoiesis"
OUT="$WS_ROOT/build/kernels"

CXX="${CXX:-$(command -v g++ || command -v c++ || true)}"
[ -n "$CXX" ] || { echo "error: no C++ compiler (g++/c++) on PATH" >&2; exit 127; }
echo "compiler: $CXX ($("$CXX" --version | head -1))"

mkdir -p "$OUT"
rc=0
for f in "$SRC"/*.cpp; do
  name="$(basename "${f%.cpp}")"
  if [ "${SYNTAX_ONLY:-0}" = "1" ]; then
    printf "  %-16s " "$name"; "$CXX" -std=c++17 -O2 -fsyntax-only "$f" && echo "ok (syntax)" || rc=1
  else
    printf "  %-16s " "$name"; "$CXX" -std=c++17 -O2 -o "$OUT/$name" "$f" && echo "-> build/kernels/$name" || rc=1
  fi
done
exit $rc
