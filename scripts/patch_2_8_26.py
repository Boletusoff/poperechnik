#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
gradle = root / "app/build.gradle"
html = root / "app/src/main/assets/www/index.html"

g = gradle.read_text(encoding="utf-8")
h = html.read_text(encoding="utf-8")

assert 'versionCode 276' in g and 'versionName "2.8.22"' in g, "Unexpected Gradle baseline"
assert 'applicationId "ru.poperechnik.test228"' in g, "Unexpected package baseline"
assert "VERSION='2.8.21'" in h, "Unexpected HTML version marker"
assert "BACKUP_SCHEMA" not in h and "backupExport" not in h and "backupImport" not in h, "Unexpected backup feature"

old_guard = "if(width<=0)return {width:0,area:0};"
new_guard = "if(width<0)return {width:0,area:0};"
assert h.count(old_guard) == 1, "Expected zero-width early-return guard was not found exactly once"
h = h.replace(old_guard, new_guard, 1)

g = g.replace('versionCode 276', 'versionCode 280', 1)
g = g.replace('versionName "2.8.22"', 'versionName "2.8.26"', 1)
g = g.replace('applicationId "ru.poperechnik.test228"', 'applicationId "boletusoff.poperechnik"', 1)
h = h.replace("VERSION='2.8.21'", "VERSION='2.8.26'", 1)

gradle.write_text(g, encoding="utf-8")
html.write_text(h, encoding="utf-8")

check_g = gradle.read_text(encoding="utf-8")
check_h = html.read_text(encoding="utf-8")
assert 'versionCode 280' in check_g
assert 'versionName "2.8.26"' in check_g
assert 'applicationId "boletusoff.poperechnik"' in check_g
assert "VERSION='2.8.26'" in check_h
assert new_guard in check_h and old_guard not in check_h
print("2.8.26: zero-width sides now continue through slope extension calculation.")

# Re-trigger build after prolonged GitHub Actions runner queue; geometry patch unchanged.
