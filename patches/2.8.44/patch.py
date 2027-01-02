from pathlib import Path
import re, sys

root = Path(sys.argv[1])
html = root / 'app/src/main/assets/www/index.html'
gradle = root / 'app/build.gradle'
s = html.read_text(encoding='utf-8')
g = gradle.read_text(encoding='utf-8')

assert "VERSION='2.8.43'" in s, 'Expected 2.8.43 HTML baseline'
assert re.search(r'versionCode\\s+297\\b', g), 'Expected versionCode 297'
assert re.search(r'versionName\\s+["\\']2\\.8\\.43["\\']', g), 'Expected versionName 2.8.43'

old = """function isCellInKeyboardZone(e){
 const kb=$('keyboard'),vh=window.innerHeight||document.documentElement.clientHeight||800;
 let top;
 if(kb?.classList.contains('open'))top=kb.getBoundingClientRect().top;
 else top=vh-keyboardBaseSize()*keyboardScale-syncKeyboardLift();
 return Number.isFinite(top)&&e.clientY>=top;
}"""
new = """function isCellInKeyboardZone(e){
 const vh=window.innerHeight||document.documentElement.clientHeight||800;
 // Keep the tap-zone boundary at the keyboard's full (100%) height,
 // regardless of the currently selected visual keyboard scale.
 const top=vh-keyboardBaseSize()-syncKeyboardLift();
 return Number.isFinite(top)&&e.clientY>=top;
}"""
assert s.count(old) == 1, 'Expected 2.8.43 keyboard-zone function not found or ambiguous'
s = s.replace(old, new, 1)
s = s.replace("VERSION='2.8.43'", "VERSION='2.8.44'", 1)
g = re.sub(r'versionCode\\s+297\\b', 'versionCode 298', g, count=1)
g = re.sub(r'versionName\\s+["\\']2\\.8\\.43["\\']', 'versionName "2.8.44"', g, count=1)
html.write_text(s, encoding='utf-8')
gradle.write_text(g, encoding='utf-8')

assert "VERSION='2.8.44'" in s
assert re.search(r'versionCode\\s+298\\b', g)
assert 'versionName "2.8.44"' in g
assert 'const top=vh-keyboardBaseSize()-syncKeyboardLift();' in s
assert 'getBoundingClientRect().top' not in s[s.index('function isCellInKeyboardZone(e)'):s.index('let lastCellTap=null;')]
assert 'vh-keyboardBaseSize()*keyboardScale-syncKeyboardLift()' not in s
print('2.8.44 patch applied: lower-zone boundary fixed to full-size keyboard geometry')
