#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
gradle = root / "app/build.gradle"
html = root / "app/src/main/assets/www/index.html"

g = gradle.read_text(encoding="utf-8")
h = html.read_text(encoding="utf-8")

assert 'versionCode 276' in g and 'versionName "2.8.22"' in g, "Unexpected Gradle baseline"
assert "VERSION='2.8.21'" in h, "Unexpected HTML version marker"
assert "BACKUP_SCHEMA" not in h and "backupExport" not in h and "backupImport" not in h, "Backup feature unexpectedly present in 2.8.22 source"

g = g.replace('versionCode 276', 'versionCode 278', 1)
g = g.replace('versionName "2.8.22"', 'versionName "2.8.24"', 1)
h = h.replace("VERSION='2.8.21'", "VERSION='2.8.24'", 1)

gradle.write_text(g, encoding="utf-8")
html.write_text(h, encoding="utf-8")

assert 'versionCode 278' in gradle.read_text(encoding="utf-8")
assert 'versionName "2.8.24"' in gradle.read_text(encoding="utf-8")
assert "VERSION='2.8.24'" in html.read_text(encoding="utf-8")
print("2.8.24 baseline restored from 2.8.22; no backup UI or backup bridge added.")
