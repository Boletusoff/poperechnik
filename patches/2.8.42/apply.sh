#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
bash patches/2.8.41/apply.sh "$ROOT"
python3 patches/2.8.42/patch.py "$ROOT"
