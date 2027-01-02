#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
bash patches/2.8.34/apply.sh "$ROOT"
python3 patches/2.8.35/patch.py "$ROOT"
