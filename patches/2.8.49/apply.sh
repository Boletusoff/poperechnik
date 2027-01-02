#!/usr/bin/env bash
set -euo pipefail
# Re-run with corrected image-processing dependencies.
ROOT="${1:?project root required}"
bash patches/2.8.48/apply.sh "$ROOT"
python3 patches/2.8.49/patch.py "$ROOT"
