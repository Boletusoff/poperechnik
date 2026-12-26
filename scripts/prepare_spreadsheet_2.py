from pathlib import Path
import base64, gzip, re, sys
root=Path(sys.argv[1]).resolve(); repo=Path(__file__).resolve().parent.parent
encoded=(repo/'spreadsheet/index.html.gz.b64').read_text(encoding='ascii').strip()
html=gzip.decompress(base64.b64decode(encoded)).decode('utf-8')
for required in ['id="grid"','function interpolateRange()','function updateProfile()','STORE=\'poperechnik.sheet.v2\'','data-action="interpolate"']:
    if required not in html: raise SystemExit('Spreadsheet UI validation failed: '+required)
target=root/'app/src/main/assets/www/index.html'; target.write_text(html,encoding='utf-8')
gradle=root/'app/build.gradle'; g=gradle.read_text(encoding='utf-8')
g=re.sub(r'versionCode\s+\d+','versionCode 39',g); g=re.sub(r"versionName\s+'[^']+'","versionName '2.0.0'",g)
if 'versionCode 39' not in g or "versionName '2.0.0'" not in g: raise SystemExit('Gradle metadata update failed')\ngradle.write_text(g,encoding='utf-8')
print('Prepared Poperechnik 2.0.0 unified spreadsheet UI')
