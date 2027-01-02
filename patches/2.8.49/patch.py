from pathlib import Path
import re, sys
import numpy as np
from PIL import Image

root = Path(sys.argv[1])
www = root / 'app/src/main/assets/www'
html = www / 'index.html'
gradle = root / 'app/build.gradle'
manifest = root / 'app/src/main/AndroidManifest.xml'
s = html.read_text(encoding='utf-8')
g = gradle.read_text(encoding='utf-8')
m = manifest.read_text(encoding='utf-8')
assert "VERSION='2.8.48'" in s
assert re.search(r'versionCode\\s+302\\b', g) and 'versionName "2.8.48"' in g

def once(old, new, label):
    global s
    count = s.count(old)
    assert count == 1, f'{label}: expected one occurrence, found {count}'
    s = s.replace(old, new, 1)

source = Image.open(www / 'header-poperechnik-silver.png').convert('RGBA')
a = np.asarray(source)
h, w = a.shape[:2]
base = np.empty((h, w, 4), dtype=np.uint8)
base[:, :, :3] = (8, 39, 68)
base[:, :, 3] = 255
grid = (a[:, :, 0] == 137) & (a[:, :, 1] == 180) & (a[:, :, 2] == 210) & (a[:, :, 3] > 0)
alpha = a[:, :, 3:4].astype(np.float32) / 255.0
bg = np.array([8, 39, 68], dtype=np.float32)
line = np.array([137, 180, 210], dtype=np.float32)
composite = np.rint(bg * (1.0 - alpha) + line * alpha).astype(np.uint8)
base[:, :, :3][grid] = composite[grid]
white = (a[:, :, :3].min(axis=2) > 250) & (a[:, :, 3] > 250)
title = np.zeros((h, w, 4), dtype=np.uint8)
title[:, :, :3] = 255
title[:, :, 3][white] = 255
Image.fromarray(base, 'RGBA').save(www / 'header-background-clean.png', optimize=True)
Image.fromarray(title, 'RGBA').save(www / 'header-title-white.png', optimize=True)

once('<header id="appHeader" role="button" aria-label="Открыть панель команд" aria-expanded="false"><img src="header-poperechnik-silver.png" alt="Поперечник" draggable="false"><span id="appHeaderCredit">by Boletusoff</span></header>', '<header id="appHeader" role="button" aria-label="Открыть панель команд" aria-expanded="false"><img class="app-header-title" src="header-title-white.png" alt="Поперечник" draggable="false"><span id="appHeaderCredit">by Boletusoff</span></header>', 'header markup')
old_nav = '<div class="profile-preview-navigation" id="profilePreviewNavigation" aria-label="Переключение поперечников"><button id="profilePrevBtn" type="button" aria-label="Предыдущий поперечник">‹</button><button id="profileNextBtn" type="button" aria-label="Следующий поперечник">›</button></div>'
new_nav = '<div class="profile-preview-navigation" id="profilePreviewNavigation" aria-label="Переключение поперечников"><button id="profilePrevBtn" type="button" aria-label="Предыдущий поперечник">‹</button><input id="profilePageNumber" class="profile-page-number" type="text" inputmode="numeric" pattern="[0-9]*" aria-label="Номер листа" value="1"><button id="profileNextBtn" type="button" aria-label="Следующий поперечник">›</button></div>'
once(old_nav, new_nav, 'preview navigation markup')
old_refresh = "function refreshProfileNavigation(){const rows=activeProfileRows(),pos=rows.indexOf(state.active.r);$('profilePrevBtn').hidden=pos<=0;$('profileNextBtn').hidden=pos<0||pos>=rows.length-1;}"
new_refresh = "function refreshProfileNavigation(){const rows=activeProfileRows(),pos=rows.indexOf(state.active.r);$('profilePrevBtn').hidden=pos<=0;$('profileNextBtn').hidden=pos<0||pos>=rows.length-1;const field=$('profilePageNumber');if(field&&document.activeElement!==field)field.value=String(Math.max(1,pos+1));}"
once(old_refresh, new_refresh, 'preview navigation refresh')
anchor = "function navigateProfile(delta){const rows=activeProfileRows();"
assert s.count(anchor) == 1
navigate_to = "function navigateProfileTo(number){const rows=activeProfileRows();if(!rows.length)return;const n=Number(String(number).trim());if(!Number.isInteger(n)||n<1||n>rows.length){toast('Укажи номер листа от 1 до '+rows.length+'.');refreshProfileNavigation();return;}const target=rows[n-1];state.active={r:target,c:state.active.c};state.range={r0:target,r1:target,c0:state.active.c,c1:state.active.c};profileSheetMeta={number:n,total:rows.length};render();updateProfile();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;centerProfileDrawingInFrame();refreshProfileNavigation();}\n"
s = s.replace(anchor, navigate_to + anchor, 1)
needle = "$('profilePrevBtn').addEventListener('click',()=>navigateProfile(-1));$('profileNextBtn').addEventListener('click',()=>navigateProfile(1));"
once(needle, needle + "\n$('profilePageNumber').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();navigateProfileTo($('profilePageNumber').value);$('profilePageNumber').blur();}});$('profilePageNumber').addEventListener('change',()=>navigateProfileTo($('profilePageNumber').value));", 'page number handlers')
old_focus_tail = "commitPendingEdit();pendingEditBefore=dataSnapshot();activeInput=el;showKeyboard(el);setTimeout(()=>ensureCellVisible(el),120);});"
new_focus_tail = "commitPendingEdit();pendingEditBefore=dataSnapshot();activeInput=el;});"
once(old_focus_tail, new_focus_tail, 'focusin keyboard auto-open')
old_hide = "function hideKeyboard(){closeKeyboardSizeControl();$('keyboard').classList.remove('open');$('keyboard').classList.remove('page-two');document.body.classList.remove('kb-open');syncGridKeyboardInset();activeInput=null;formulaEditTarget=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);}"
once(old_hide, '', 'obsolete duplicate hideKeyboard')
style = '''
/* 2.8.49: clean layered header, restored page number, and safe table bottom. */
header#appHeader{position:relative!important;display:block!important;box-sizing:border-box!important;width:100%!important;height:auto!important;aspect-ratio:17/3!important;min-height:0!important;max-height:none!important;padding:0!important;margin:0!important;overflow:hidden!important;border:0!important;border-radius:0!important;background-color:#082744!important;background-image:url("header-background-clean.png")!important;background-repeat:no-repeat!important;background-position:center!important;background-size:100% 100%!important;box-shadow:none!important;line-height:0!important;}
header#appHeader::before,header#appHeader::after{display:none!important;content:none!important;}
header#appHeader img.app-header-title{display:block!important;position:absolute!important;inset:0!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;object-fit:fill!important;margin:0!important;padding:0!important;background:none!important;transform:scale(.85)!important;transform-origin:center bottom!important;opacity:1!important;filter:none!important;}
#appHeaderCredit{position:absolute!important;left:46.4%!important;top:68%!important;width:28.1%!important;height:10%!important;display:flex!important;align-items:center!important;justify-content:flex-start!important;overflow:visible!important;color:#fff!important;font-family:"Sahajo Script",cursive!important;font-size:clamp(5px,1.55vw,10px)!important;font-weight:400!important;line-height:1!important;white-space:nowrap!important;text-shadow:none!important;filter:none!important;opacity:1!important;transform:scaleX(4.6)!important;transform-origin:left center!important;pointer-events:none!important;background:none!important;}
.profile-preview-navigation{position:absolute!important;z-index:31!important;top:58px!important;left:50%!important;transform:translateX(-50%)!important;display:flex!important;align-items:center!important;justify-content:center!important;gap:12px!important;height:42px!important;}
.profile-preview-navigation button{width:42px!important;height:42px!important;min-width:42px!important;border:1px solid #87939c!important;border-radius:4px!important;background:#354653!important;color:#fff!important;font-size:32px!important;font-weight:500!important;line-height:1!important;padding:0!important;}
.profile-preview-navigation button[hidden]{display:none!important;}
.profile-preview-navigation #profilePageNumber{box-sizing:border-box!important;width:42px!important;height:42px!important;min-width:42px!important;margin:0!important;padding:0!important;border:1px solid #87939c!important;border-radius:4px!important;background:#fff!important;color:#172b3a!important;text-align:center!important;font-size:17px!important;font-weight:700!important;line-height:40px!important;}
.grid-scroll{padding-bottom:48px!important;scroll-padding-bottom:48px!important;}
.grid-scroll.keyboard-visible{padding-bottom:calc(var(--grid-keyboard-inset,0px) + 48px)!important;scroll-padding-bottom:48px!important;}
'''
assert '</head>' in s
s = s.replace('</head>', '<style id="poperechnik-2-8-49-fixes">' + style + '</style>\n</head>', 1)
assert m.count('android:name=".MainActivity"') == 1
if 'android:screenOrientation="portrait"' not in m:
    m = m.replace('android:name=".MainActivity"', 'android:name=".MainActivity"\n            android:screenOrientation="portrait"', 1)
s = s.replace("VERSION='2.8.48'", "VERSION='2.8.49'", 1)
g = re.sub(r'versionCode\\s+302\\b', 'versionCode 303', g, count=1)
g = g.replace('versionName "2.8.48"', 'versionName "2.8.49"', 1)
html.write_text(s, encoding='utf-8')
gradle.write_text(g, encoding='utf-8')
manifest.write_text(m, encoding='utf-8')
assert "VERSION='2.8.49'" in s and 'versionName "2.8.49"' in g and re.search(r'versionCode\\s+303\\b', g)
assert 'profilePageNumber' in s and 'profilePageSlider' not in s
assert 'function navigateProfileTo(number)' in s
assert 'showKeyboard(el)' not in s[s.index("$('gridBody').addEventListener('focusin'"):s.index("let suppressNextCellClick")]
assert s.count('function hideKeyboard()') == 1
assert 'android:screenOrientation="portrait"' in m
assert (www / 'header-background-clean.png').is_file() and (www / 'header-title-white.png').is_file()
print('2.8.49 patch applied')
