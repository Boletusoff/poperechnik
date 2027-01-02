from pathlib import Path
import re, sys

root = Path(sys.argv[1])
html_path = root / "app/src/main/assets/www/index.html"
gradle_path = root / "app/build.gradle"
html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

assert "VERSION='2.8.37'" in html, "Expected exact 2.8.37 HTML source"
assert re.search(r"versionCode\s+291\b", gradle), "Expected versionCode 291"
assert re.search(r"versionName\s+['\"]2\.8\.37['\"]", gradle), "Expected versionName 2.8.37"
assert 'id="memoryScreen"' in html and 'id="keyboard"' in html, "Keyboard markup differs from 2.8.37"
assert "keyboardGestureSuppressClickUntil" in html and "keyboardResizeGesture" in html, "Expected old gesture block is missing"

# Replace the three-finger gesture implementation with a single-finger size controller.
start = "let keyboardTouchPointers=new Map(),keyboardResizeGesture=null,keyboardBaseHeight=null,keyboardScale=1,keyboardViewportHeight=0,keyboardGestureSuppressClickUntil=0;"
end = "window.addEventListener('resize',()=>{if(!$('keyboard')?.classList.contains('open')){keyboardBaseHeight=null;return;}const scale=keyboardScale;keyboardBaseHeight=null;const base=keyboardBaseSize();applyKeyboardScale(base*scale);});"
a = html.find(start)
b = html.find(end, a)
assert a >= 0 and b > a, "2.8.37 three-finger block not found"
b += len(end)

controller = r'''let keyboardBaseHeight=null,keyboardScale=1,keyboardViewportHeight=0;
let keyboardSizeHold=null,keyboardSizeTrackDrag=null;
function keyboardBaseSize(){const vh=window.innerHeight||800;if(!keyboardBaseHeight||Math.abs(vh-keyboardViewportHeight)>1){keyboardViewportHeight=vh;keyboardBaseHeight=Math.max(250,Math.min(vh*.42,330));}return keyboardBaseHeight;}
function keyboardSizePercent(){return Math.max(0,Math.min(100,(keyboardScale-.5)*200));}
function updateKeyboardSizeControl(){const p=keyboardSizePercent(),panel=$('keyboardSizeControl');if(!panel)return;panel.style.setProperty('--kb-size-percent',p.toFixed(1)+'%');const value=$('keyboardSizeValue');if(value)value.textContent=Math.round(p)+'%';const track=$('keyboardSizeTrack');if(track)track.setAttribute('aria-valuenow',String(Math.round(p)));}
function applyKeyboardScale(height){const base=keyboardBaseSize(),next=Math.max(base*.5,Math.min(base,height));keyboardScale=next/base;const kb=$('keyboard');if(kb)kb.style.setProperty('--kb-current-height',next.toFixed(1)+'px');document.body.style.setProperty('--kb-current-height',next.toFixed(1)+'px');kb?.style.setProperty('--kb-scale',keyboardScale.toFixed(4));updateKeyboardSizeControl();syncGridKeyboardInset();}
function setKeyboardSizePercent(percent){const p=Math.max(0,Math.min(100,Number(percent)||0));applyKeyboardScale(keyboardBaseSize()*(.5+p*.005));}
function showKeyboardSizeControl(){const panel=$('keyboardSizeControl');if(!panel)return;panel.hidden=false;updateKeyboardSizeControl();}
function closeKeyboardSizeControl(){const panel=$('keyboardSizeControl');if(panel)panel.hidden=true;keyboardSizeTrackDrag=null;}
function updateKeyboardSizeFromTrack(y){const track=$('keyboardSizeTrack');if(!track)return;const r=track.getBoundingClientRect();if(r.height<=0)return;setKeyboardSizePercent(100*(r.bottom-y)/r.height);}
function startKeyboardSizeHold(e,button){keyboardSizeHold={pointerId:e.pointerId,startY:e.clientY,currentY:e.clientY,startPercent:keyboardSizePercent(),active:false};clearTimeout(kbPressTimer);kbLongFired=false;kbSuppressClick=false;kbPressedButton=button;kbPressTimer=setTimeout(()=>{if(!keyboardSizeHold||keyboardSizeHold.pointerId!==e.pointerId)return;keyboardSizeHold.active=true;keyboardSizeHold.startY=keyboardSizeHold.currentY;keyboardSizeHold.startPercent=keyboardSizePercent();kbLongFired=true;kbSuppressClick=true;showKeyboardSizeControl();},520);}
function endKeyboardSizeHold(e){if(!keyboardSizeHold||keyboardSizeHold.pointerId!==e.pointerId)return;clearTimeout(kbPressTimer);const wasLong=keyboardSizeHold.active;keyboardSizeHold=null;if(wasLong){kbLongFired=true;kbSuppressClick=true;setTimeout(()=>{kbSuppressClick=false;},700);}}
document.addEventListener('pointermove',e=>{
 if(keyboardSizeHold&&keyboardSizeHold.pointerId===e.pointerId){keyboardSizeHold.currentY=e.clientY;if(keyboardSizeHold.active){if(e.cancelable)e.preventDefault();e.stopPropagation();const delta=keyboardSizeHold.startY-e.clientY;setKeyboardSizePercent(keyboardSizeHold.startPercent+delta*100/150);}return;}
 if(keyboardSizeTrackDrag?.pointerId===e.pointerId){if(e.cancelable)e.preventDefault();e.stopPropagation();updateKeyboardSizeFromTrack(e.clientY);}
},{capture:true,passive:false});
document.addEventListener('pointerup',e=>{endKeyboardSizeHold(e);if(keyboardSizeTrackDrag?.pointerId===e.pointerId)keyboardSizeTrackDrag=null;},{capture:true});
document.addEventListener('pointercancel',e=>{endKeyboardSizeHold(e);if(keyboardSizeTrackDrag?.pointerId===e.pointerId)keyboardSizeTrackDrag=null;},{capture:true});
$('keyboard').addEventListener('pointerdown',e=>{const track=e.target.closest?.('#keyboardSizeTrack');if(!track)return;if(e.cancelable)e.preventDefault();e.stopPropagation();keyboardSizeTrackDrag={pointerId:e.pointerId};updateKeyboardSizeFromTrack(e.clientY);},{capture:true,passive:false});
document.addEventListener('click',e=>{const panel=$('keyboardSizeControl');if(!panel||panel.hidden)return;if(e.target.closest?.('#keyboardSizeControl,.kb-hide'))return;closeKeyboardSizeControl();},true);
window.addEventListener('resize',()=>{if(!$('keyboard')?.classList.contains('open')){keyboardBaseHeight=null;return;}const scale=keyboardScale;keyboardBaseHeight=null;const base=keyboardBaseSize();applyKeyboardScale(base*scale);});'''
html = html[:a] + controller + html[b:]

old_markup = '<div class="kb-topline"><button class="kb-hide" data-key="hide" type="button" aria-label="Скрыть клавиатуру">⌄</button></div>'
new_markup = '''<div class="kb-topline"><button class="kb-hide" data-key="hide" type="button" aria-label="Скрыть клавиатуру">⌄</button></div>
<div class="kb-size-control" id="keyboardSizeControl" hidden role="group" aria-label="Высота клавиатуры">
 <div class="kb-size-heading"><span class="kb-size-arrow">▲</span><span>Высота</span></div>
 <div class="kb-size-scale"><span class="kb-size-end">100%</span><div class="kb-size-track-wrap"><div class="kb-size-track" id="keyboardSizeTrack" role="slider" tabindex="0" aria-label="Высота клавиатуры" aria-valuemin="0" aria-valuemax="100" aria-valuenow="100"><div class="kb-size-fill"></div><div class="kb-size-thumb"></div></div></div><span class="kb-size-end">0%</span></div>
 <div class="kb-size-value" id="keyboardSizeValue">100%</div>
</div>'''
assert old_markup in html, "Keyboard hide-tab markup not found"
html = html.replace(old_markup, new_markup, 1)

css_marker = "/* 2.8.37 keyboard geometry: restore the verified 2.8.22 anchor; retain 2.8.35 visual design. */"
css_add = r'''/* 2.8.38: long-press the keyboard tab and drag the vertical height controller. */
#keyboard{position:fixed!important;overflow:visible!important;}
#keyboard .kb-size-control[hidden]{display:none!important;}
#keyboard .kb-size-control{position:absolute;left:50%;bottom:calc(100% + 9px);transform:translateX(-50%);z-index:90;box-sizing:border-box;width:82px;height:214px;padding:9px 8px 8px;border:1px solid #c8d4dc;border-radius:13px;background:#f8fbfc;color:#17384b;box-shadow:0 5px 18px #102b3b40;display:flex;flex-direction:column;align-items:center;gap:5px;touch-action:none;user-select:none;-webkit-user-select:none;}
#keyboard .kb-size-heading{display:flex;align-items:center;gap:5px;font:700 11px system-ui,sans-serif;white-space:nowrap;}
#keyboard .kb-size-arrow{color:#c52d55;font-size:12px;line-height:1;}
#keyboard .kb-size-scale{display:grid;grid-template-rows:16px minmax(0,1fr) 16px;justify-items:center;align-items:center;flex:1;min-height:0;width:100%;}
#keyboard .kb-size-end{font:600 10px system-ui,sans-serif;color:#526b79;line-height:1;}
#keyboard .kb-size-track-wrap{position:relative;width:34px;height:100%;min-height:0;touch-action:none;}
#keyboard .kb-size-track{position:absolute;left:50%;top:5px;bottom:5px;width:8px;transform:translateX(-50%);border-radius:8px;background:#d6e0e6;touch-action:none;}
#keyboard .kb-size-fill{position:absolute;left:0;right:0;bottom:0;height:var(--kb-size-percent,100%);border-radius:8px;background:#c52d55;pointer-events:none;}
#keyboard .kb-size-thumb{position:absolute;left:50%;bottom:var(--kb-size-percent,100%);width:19px;height:19px;transform:translate(-50%,50%);box-sizing:border-box;border:2px solid #fff;border-radius:50%;background:#c52d55;box-shadow:0 1px 5px #142b3b55;pointer-events:none;}
#keyboard .kb-size-value{font:700 12px system-ui,sans-serif;color:#17384b;font-variant-numeric:tabular-nums;}
#keyboard .kb-hide{touch-action:none;}
'''
assert css_marker in html, "2.8.37 keyboard CSS marker not found"
html = html.replace(css_marker, css_add + css_marker, 1)

old_hide = "function hideKeyboard(){$('keyboard').classList.remove('open');$('keyboard').classList.remove('page-two');document.body.classList.remove('kb-open');syncGridKeyboardInset();activeInput=null;formulaEditTarget=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);}"
new_hide = "function hideKeyboard(){closeKeyboardSizeControl();$('keyboard').classList.remove('open');$('keyboard').classList.remove('page-two');document.body.classList.remove('kb-open');syncGridKeyboardInset();activeInput=null;formulaEditTarget=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);}"
assert old_hide in html, "Final hideKeyboard function not found"
html = html.replace(old_hide, new_hide, 1)

old_pointer = "$('keyboard').addEventListener('pointerdown',e=>{if(e.target.closest('button'))e.preventDefault();const btn=e.target.closest('button[data-key]');if(!btn)return;kbClickExpected={button:btn,pointerId:e.pointerId};const key=btn.dataset.key;if(!['0','delete','sign','mem','clear','8','9'].includes(key))return;clearTimeout(kbPressTimer);kbLongFired=false;kbPressedButton=btn;kbPressTimer=setTimeout(()=>{if(!kbPressedButton)return;kbLongFired=true;kbSuppressClick=true;longKeyboardAction(key);},520);},{capture:true});"
new_pointer = "$('keyboard').addEventListener('pointerdown',e=>{if(e.target.closest('button'))e.preventDefault();const btn=e.target.closest('button[data-key]');if(!btn)return;kbClickExpected={button:btn,pointerId:e.pointerId};const key=btn.dataset.key;if(key==='hide'){startKeyboardSizeHold(e,btn);return;}if(!['0','delete','sign','mem','clear','8','9'].includes(key))return;clearTimeout(kbPressTimer);kbLongFired=false;kbPressedButton=btn;kbPressTimer=setTimeout(()=>{if(!kbPressedButton)return;kbLongFired=true;kbSuppressClick=true;longKeyboardAction(key);},520);},{capture:true});"
assert old_pointer in html, "Existing keyboard pointerdown handler not found"
html = html.replace(old_pointer, new_pointer, 1)

old_end = "function endKeyboardPress(e){clearTimeout(kbPressTimer);kbPressTimer=null;kbPressedButton=null;if(e?.type==='pointercancel')kbClickExpected=null;if(kbLongFired)setTimeout(()=>{kbSuppressClick=false;},700);}"
new_end = "function endKeyboardPress(e){if(keyboardSizeHold?.active&&e?.type==='pointerleave'&&keyboardSizeHold.pointerId===e.pointerId)return;clearTimeout(kbPressTimer);kbPressTimer=null;kbPressedButton=null;if(e?.type==='pointercancel')kbClickExpected=null;if(kbLongFired)setTimeout(()=>{kbSuppressClick=false;},700);}"
assert old_end in html, "Existing keyboard end-press handler not found"
html = html.replace(old_end, new_end, 1)

old_icon = '#keyboard .key-symbol-svg{width:calc(20px*var(--kb-scale,1))!important;height:calc(20px*var(--kb-scale,1))!important;max-width:calc(20px*var(--kb-scale,1))!important;max-height:calc(20px*var(--kb-scale,1))!important;}'
new_icon = '#keyboard .key-symbol-svg{width:calc(14px*var(--kb-scale,1))!important;height:calc(14px*var(--kb-scale,1))!important;max-width:calc(14px*var(--kb-scale,1))!important;max-height:calc(14px*var(--kb-scale,1))!important;}'
assert old_icon in html, "Current 2.8.37 icon sizing rule not found"
html = html.replace(old_icon, new_icon, 1)

html = html.replace("VERSION='2.8.37'", "VERSION='2.8.38'", 1)
gradle = re.sub(r'versionCode\s+291\b', 'versionCode 292', gradle, count=1)
gradle = re.sub(r'versionName\s+[\'"]2\.8\.37[\'"]', 'versionName "2.8.38"', gradle, count=1)
html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")

for item in ["VERSION='2.8.38'", "keyboardSizeControl", "keyboardSizeTrack", "startKeyboardSizeHold", "setKeyboardSizePercent", "width:calc(14px*var(--kb-scale,1))", "bottom:var(--kb-lift,48px)!important"]:
    assert item in html, "Missing 2.8.38 feature: " + item
for item in ["keyboardTouchPointers", "keyboardResizeGesture", "keyboardGestureSuppressClickUntil", "tenCmCssPixels"]:
    assert item not in html, "Old three-finger code remains: " + item
assert re.search(r'versionCode\s+292\b', gradle)
assert re.search(r'versionName\s+[\'"]2\.8\.38[\'"]', gradle)
print("2.8.38 keyboard size controller patch applied")
