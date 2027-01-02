from pathlib import Path
import re,sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
grad=root/'app/build.gradle'
s=html.read_text(encoding='utf-8')
g=grad.read_text(encoding='utf-8')
assert "VERSION='2.8.41'" in s
assert re.search(r'versionCode\\s+295\\b',g)
assert re.search(r'versionName\\s+["\\']2\\.8\\.41["\\']',g)
old="if(!drag.moved){paintSelection();return;}"
new="if(!drag.moved){fillMode=(fillMode+1)%3;paintSelection();return;}"
assert s.count(old)==1, "Expected single-tap fill-handle branch not found or ambiguous"
s=s.replace(old,new,1)
s=s.replace("VERSION='2.8.41'","VERSION='2.8.42'",1)
g=re.sub(r'versionCode\\s+295\\b','versionCode 296',g,count=1)
g=re.sub(r'versionName\\s+["\\']2\\.8\\.41["\\']','versionName "2.8.42"',g,count=1)
html.write_text(s,encoding='utf-8')
grad.write_text(g,encoding='utf-8')
assert "if(!drag.moved){fillMode=(fillMode+1)%3;paintSelection();return;}" in s
assert "VERSION='2.8.42'" in s
assert re.search(r'versionCode\\s+296\\b',g)
assert 'versionName "2.8.42"' in g
print("2.8.42 marker tap-to-cycle patch applied")
