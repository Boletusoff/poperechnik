#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
bash patches/2.8.32/apply.sh "$ROOT"
python3 patches/2.8.33/patch.py "$ROOT"
