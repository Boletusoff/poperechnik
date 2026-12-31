#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
gradle = root / "app/build.gradle"
html = root / "app/src/main/assets/www/index.html"

g = gradle.read_text(encoding="utf-8")
h = html.read_text(encoding="utf-8")

assert 'versionCode 278' in g and 'versionName "2.8.24"' in g, "Unexpected Gradle baseline"
assert 'applicationId "ru.poperechnik.test228"' in g, "Unexpected applicationId baseline"
assert "VERSION='2.8.24'" in h, "Unexpected HTML version marker"
assert "BACKUP_SCHEMA" not in h and "backupExport" not in h and "backupImport" not in h, "Unexpected backup feature"

old_guard = "if(width<=0)return {width:0,area:0};"
new_guard = "if(width<0)return {width:0,area:0};"
assert h.count(new_guard) == 0, "Baseline already contains the zero-width correction"
assert h.count(old_guard) == 1, "Expected zero-width early-return guard was not found exactly once"
h = h.replace(old_guard, new_guard, 1)

g = g.replace('versionCode 278', 'versionCode 282', 1)
g = g.replace('versionName "2.8.24"', 'versionName "2.8.28"', 1)
h = h.replace("VERSION='2.8.24'", "VERSION='2.8.28'", 1)

gradle.write_text(g, encoding="utf-8")
html.write_text(h, encoding="utf-8")

check_g = gradle.read_text(encoding="utf-8")
check_h = html.read_text(encoding="utf-8")
assert 'versionCode 282' in check_g
assert 'versionName "2.8.28"' in check_g
assert 'applicationId "ru.poperechnik.test228"' in check_g
assert "VERSION='2.8.28'" in check_h
assert new_guard in check_h and old_guard not in check_h
print("2.8.28: zero-width slope correction retained; package ID and storage-compatible baseline preserved.")
