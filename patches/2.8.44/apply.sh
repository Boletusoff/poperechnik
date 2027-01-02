#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
bash patches/2.8.43/apply.sh "$ROOT"
python3 patches/2.8.44/patch.py "$ROOT"
