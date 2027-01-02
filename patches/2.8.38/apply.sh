#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
bash patches/2.8.37/apply.sh "$ROOT"
python3 patches/2.8.38/patch.py "$ROOT"
