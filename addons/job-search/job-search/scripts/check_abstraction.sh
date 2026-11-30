#!/usr/bin/env bash
# job-search abstraction wrapper
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$ROOT/check_abstraction.py" "$@"
