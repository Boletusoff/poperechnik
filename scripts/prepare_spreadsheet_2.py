from pathlib import Path
import base64, gzip, re, sys

root = Path(sys.argv[1]).resolve()
repo = Path(__file__).resolve().parent.parent
encoded = (repo / 'spreadsheet/index.html.gz.b64').read_text(encoding='ascii').strip()
html = gzip.decompress(base64.b64decode(encoded)).decode('utf-8')

def sub(old, new, name):
    global html
    count = html.count(old)
    if count != 1:
        raise SystemExit(f'{name}: expected one source match, found {count}')
    html = html.replace(old, new)

sub("function showKeyboard(el){$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
    "function showKeyboard(el){const sign=$('keyboard').querySelector('[data-key=\\\"sign\\\"]');const station=state.columns[+el.dataset.c]?.type==='station';sign.dataset.key=station?'stationplus':'sign';sign.textContent=station?'+':'±';$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
    'picketage keyboard sign')
sub("}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='decimal')",
    "}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='stationplus'){if(!v.includes('+')&&v.length)v=v.slice(0,a)+'+'+v.slice(b);}else if(key==='decimal')",
    'picketage plus key')

for required in ['id="grid"', 'function interpolateRange()', 'function insertFunction()', 'function updateProfile()', "STORE='poperechnik.sheet.v2'"]:
    if required not in html:
        raise SystemExit('Spreadsheet source validation failed: ' + required)

target = root / 'app/src/main/assets/www/index.html'
target.write_text(html, encoding='utf-8')
gradle = root / 'app/build.gradle'
g = gradle.read_text(encoding='utf-8')
g = re.sub('versionCode[ ]+[0-9]+', 'versionCode 39', g)
g = re.sub("versionName[ ]+'[^']+'", "versionName '2.0.0'", g)
if 'versionCode 39' not in g or "versionName '2.0.0'" not in g:
    raise SystemExit('Gradle metadata update failed')
gradle.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 2.0.0 unified spreadsheet UI')
