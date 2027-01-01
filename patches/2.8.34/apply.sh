#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
bash patches/2.8.33/apply.sh "$ROOT"
python3 - <<'PY'
from pathlib import Path
import base64, zlib
encoded=Path("patches/2.8.34/patch.py.zlib.b64").read_bytes()
Path("/tmp/poperechnik-2.8.34-patch.py").write_bytes(zlib.decompress(base64.b64decode(encoded)))
PY
python3 /tmp/poperechnik-2.8.34-patch.py "$ROOT"
