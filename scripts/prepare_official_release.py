#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
gradle = root / "app/build.gradle"
html = root / "app/src/main/assets/www/index.html"

g = gradle.read_text(encoding="utf-8")
h = html.read_text(encoding="utf-8")

checks = [
    ('namespace \'ru.poperechnik.app\'', "Android namespace"),
    ('applicationId "ru.poperechnik.test228"', "test applicationId"),
    ('versionCode 282', "versionCode"),
    ('versionName "2.8.28"', "versionName"),
    ('signingConfigs {', "signingConfigs"),
    ('release {', "release signing configuration"),
]
for marker, label in checks:
    if marker not in g:
        raise SystemExit(f"Unexpected project baseline: missing {label}")

old = 'applicationId "ru.poperechnik.test228"'
new = 'applicationId "boletusoff.poperechnik"'
if g.count(old) != 1:
    raise SystemExit("Expected exactly one test applicationId marker")
g = g.replace(old, new, 1)

if "if(width<0)return {width:0,area:0};" not in h:
    raise SystemExit("Tested zero-width slope correction is missing")
if "if(width<=0)return {width:0,area:0};" in h:
    raise SystemExit("Old zero-width slope guard unexpectedly remains")
if "poperechnik.sheet.v3" not in h:
    raise SystemExit("Expected application data schema marker is missing")

gradle.write_text(g, encoding="utf-8")
check = gradle.read_text(encoding="utf-8")
assert new in check
assert 'namespace \'ru.poperechnik.app\'' in check
assert 'versionCode 282' in check and 'versionName "2.8.28"' in check
print("PASS: official applicationId set; tested 2.8.28 source, namespace, version and data schema preserved.")
