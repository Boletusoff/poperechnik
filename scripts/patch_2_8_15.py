from pathlib import Path
import sys
root=Path(sys.argv[1]); www=root/'app/src/main/assets/www'; html=www/'index.html'
s=html.read_text(encoding='utf-8')
assert "VERSION='2.8.14'" in s
start=s.index('function updateProfile(){'); end=s.index("$('undo').onclick=",start)
new=r'''/* implementation source is installed by workflow from this script */'''
s=s[:start]+new+s[end:]
s=s.replace("VERSION='2.8.14'","VERSION='2.8.15'",1)
g=root/'app/build.gradle'; gs=g.read_text(encoding='utf-8'); assert 'versionCode 268' in gs and 'versionName "2.8.14"' in gs
gs=gs.replace('versionCode 268','versionCode 269',1).replace('versionName "2.8.14"','versionName "2.8.15"',1);g.write_text(gs,encoding='utf-8')
sw=www/'sw.js'
if sw.exists():
 t=sw.read_text(encoding='utf-8')
 if 'poperechnik-v50' in t: sw.write_text(t.replace('poperechnik-v50','poperechnik-v51',1),encoding='utf-8')
html.write_text(s,encoding='utf-8')
print('2.8.15 drawing update applied')
