#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
gradle = root / "app/build.gradle"
html = root / "app/src/main/assets/www/index.html"

g = gradle.read_text(encoding="utf-8")
h = html.read_text(encoding="utf-8")

# Strictly require the checked 2.8.24 project as the starting point.
assert 'versionCode 278' in g, "Unexpected 2.8.24 versionCode baseline"
assert 'versionName "2.8.24"' in g, "Unexpected 2.8.24 versionName baseline"
assert 'applicationId "ru.poperechnik.test228"' in g, "Unexpected 2.8.24 applicationId baseline"
assert "VERSION='2.8.24'" in h, "Unexpected 2.8.24 HTML version marker"
assert "BACKUP_SCHEMA" not in h and "backupExport" not in h and "backupImport" not in h, "Unexpected backup feature in stable baseline"

old_guard = "if(width<=0)return {width:0,area:0};"
new_guard = "if(width<0)return {width:0,area:0};"
assert h.count(old_guard) == 1, "Expected side-width guard was not found exactly once"

# The only geometry change: allow width=0 to continue into slope-extension calculation.
h = h.replace(old_guard, new_guard, 1)

# Isolated test identity/version; do not overwrite the installed 2.8.24 app.
g = g.replace('versionCode 278', 'versionCode 280', 1)
g = g.replace('versionName "2.8.24"', 'versionName "2.8.26"', 1)
g = g.replace('applicationId "ru.poperechnik.test228"', 'applicationId "boletusoff.poperechnik"', 1)
h = h.replace("VERSION='2.8.24'", "VERSION='2.8.26'", 1)

gradle.write_text(g, encoding="utf-8")
html.write_text(h, encoding="utf-8")

check_g = gradle.read_text(encoding="utf-8")
check_h = html.read_text(encoding="utf-8")
assert 'versionCode 280' in check_g
assert 'versionName "2.8.26"' in check_g
assert 'applicationId "boletusoff.poperechnik"' in check_g
assert "VERSION='2.8.26'" in check_h
assert new_guard in check_h and old_guard not in check_h
print("2.8.26: built from the verified 2.8.24 project; only the zero-width slope guard and test app version/ID changed.")
