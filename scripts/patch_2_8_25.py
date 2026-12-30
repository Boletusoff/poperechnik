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
assert "BACKUP_SCHEMA" not in h and "backupExport" not in h and "backupImport" not in h, "Backup feature unexpectedly present"

g = g.replace('versionCode 276', 'versionCode 279', 1)
g = g.replace('versionName "2.8.22"', 'versionName "2.8.25"', 1)
g = g.replace('applicationId "ru.poperechnik.test228"', 'applicationId "boletusoff.poperechnik"', 1)
h = h.replace("VERSION='2.8.21'", "VERSION='2.8.25'", 1)

gradle.write_text(g, encoding="utf-8")
html.write_text(h, encoding="utf-8")

assert 'versionCode 279' in gradle.read_text(encoding="utf-8")
assert 'versionName "2.8.25"' in gradle.read_text(encoding="utf-8")
assert 'applicationId "boletusoff.poperechnik"' in gradle.read_text(encoding="utf-8")
assert "VERSION='2.8.25'" in html.read_text(encoding="utf-8")
print("2.8.25 test identity configured: boletusoff.poperechnik.")
