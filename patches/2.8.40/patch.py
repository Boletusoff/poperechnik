from pathlib import Path
import re,sys
r=Path(sys.argv[1]); h=r/'app/src/main/assets/www/index.html'; g=r/'app/build.gradle'
s=h.read_text(encoding='utf-8'); grad=g.read_text(encoding='utf-8')
assert "VERSION='2.8.39'" in s and re.search(r'versionCode\s+293\b',grad) and re.search(r"versionName\s+['\"]2\.8\.39['\"]",grad)
def rep(a,b):
 global s
 assert a in s, 'Expected source fragment missing: '+a[:90]
 s=s.replace(a,b,1)

# Compact +/- popup; step size is five percentage points.
a=s.index('<div class="kb-size-control" id="keyboardSizeControl"')
b=s.index('</div>\n<div class="kb-layout">',a)+6
s=s[:a]+'''<div class="kb-size-control" id="keyboardSizeControl" hidden role="group" aria-label="Настройка высоты клавиатуры">
 <div class="kb-size-heading">Высота клавиатуры</div>
 <div class="kb-size-actions"><button type="button" class="kb-size-step" data-size-step="-1" aria-label="Уменьшить высоту">−</button><output class="kb-size-value" id="keyboardSizeValue">100%</output><button type="button" class="kb-size-step" data-size-step="1" aria-label="Увеличить высоту">+</button></div>
 <div class="kb-size-hint">Шаг 5%</div>
</div>'''+s[b:]

# Replace the slider, drag listeners and global popup event gate with click-only controls.
a=s.index('function keyboardSizePercent(){')
marker="window.addEventListener('resize',()=>{if(!$('keyboard')?.classList.contains('open')){keyboardBaseHeight=null;return;}const scale=keyboardScale;keyboardBaseHeight=null;const base=keyboardBaseSize();applyKeyboardScale(base*scale);});"
b=s.index(marker,a)+len(marker)
s=s[:a]+r'''function keyboardSizePercent(){return Math.max(0,Math.min(100,(keyboardScale-.5)*200));}
function updateKeyboardSizeControl(){const v=$('keyboardSizeValue');if(v)v.textContent=Math.round(keyboardSizePercent())+'%';}
function applyKeyboardScale(height){const base=keyboardBaseSize(),next=Math.max(base*.5,Math.min(base,height));keyboardScale=next/base;const kb=$('keyboard');if(kb)kb.style.setProperty('--kb-current-height',next.toFixed(1)+'px');document.body.style.setProperty('--kb-current-height',next.toFixed(1)+'px');kb?.style.setProperty('--kb-scale',keyboardScale.toFixed(4));updateKeyboardSizeControl();syncGridKeyboardInset();}
function setKeyboardSizePercent(p){applyKeyboardScale(keyboardBaseSize()*(.5+Math.max(0,Math.min(100,Number(p)||0))*.005));}
function showKeyboardSizeControl(){const p=$('keyboardSizeControl');if(p){p.hidden=false;updateKeyboardSizeControl();}}
function closeKeyboardSizeControl(){const p=$('keyboardSizeControl');if(p)p.hidden=true;}
function startKeyboardSizeHold(e,button){keyboardSizeHold={pointerId:e.pointerId,active:false};clearTimeout(kbPressTimer);kbLongFired=false;kbSuppressClick=false;kbPressedButton=button;kbPressTimer=setTimeout(()=>{if(!keyboardSizeHold||keyboardSizeHold.pointerId!==e.pointerId)return;keyboardSizeHold.active=true;kbLongFired=true;kbSuppressClick=true;showKeyboardSizeControl();},520);}
function endKeyboardSizeHold(e){if(!keyboardSizeHold||keyboardSizeHold.pointerId!==e.pointerId)return;clearTimeout(kbPressTimer);const long=keyboardSizeHold.active;keyboardSizeHold=null;if(long){kbLongFired=true;kbSuppressClick=true;setTimeout(()=>{kbSuppressClick=false;},700);}}
$('keyboardSizeControl').addEventListener('click',e=>{const b=e.target.closest?.('[data-size-step]');if(!b)return;e.preventDefault();e.stopPropagation();setKeyboardSizePercent(keyboardSizePercent()+(Number(b.dataset.sizeStep)||0)*5);});
document.addEventListener('click',e=>{const p=$('keyboardSizeControl');if(p&&!p.hidden&&!e.target.closest?.('#keyboardSizeControl'))closeKeyboardSizeControl();},true);
document.addEventListener('pointerup',e=>endKeyboardSizeHold(e),{capture:true});
document.addEventListener('pointercancel',e=>endKeyboardSizeHold(e),{capture:true});
window.addEventListener('resize',()=>{if(!$('keyboard')?.classList.contains('open')){keyboardBaseHeight=null;return;}const scale=keyboardScale;keyboardBaseHeight=null;applyKeyboardScale(keyboardBaseSize()*scale);});'''+s[b:]
rep('let keyboardSizeHold=null,keyboardSizeTrackDrag=null;','let keyboardSizeHold=null;')

# Multi-touch cancels pending cell interaction but leaves pinch events untouched.
a=s.index('let blockedGridMultiTouch=false;'); b=s.index('let touchStartX=0,touchStartY=0,touchDidMove=false;',a)
s=s[:a]+r'''let multiTouchGridActive=false,multiTouchSelectionSnapshot=null;
document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!e.target.closest?.('#gridBody'))return;if(!multiTouchSelectionSnapshot)multiTouchSelectionSnapshot={active:{...state.active},range:{...state.range},fillMode};},{capture:true,passive:true});
document.addEventListener('touchstart',e=>{if(!e.target.closest?.('#gridBody')||e.touches.length<2)return;multiTouchGridActive=true;suppressNextCellClick=true;lastCellTap=null;clearTimeout(longPressTimer);longPressTimer=null;dragging=false;if(multiTouchSelectionSnapshot){state.active={...multiTouchSelectionSnapshot.active};state.range={...multiTouchSelectionSnapshot.range};fillMode=multiTouchSelectionSnapshot.fillMode;paintSelection();}},{capture:true,passive:true});
document.addEventListener('touchend',e=>{if(e.touches.length===0){const wasMulti=multiTouchGridActive;multiTouchGridActive=false;multiTouchSelectionSnapshot=null;if(wasMulti)setTimeout(()=>{suppressNextCellClick=false;},500);}},{capture:true,passive:true});
document.addEventListener('touchcancel',()=>{multiTouchGridActive=false;multiTouchSelectionSnapshot=null;suppressNextCellClick=false;clearTimeout(longPressTimer);longPressTimer=null;dragging=false;},{capture:true,passive:true});
'''+s[b:]

# A single tap only selects. The next tap on the same cell edits, unless it is in
# the lower-right mode zone outside the small green fill handle.
a=s.index("$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)")
b=s.index('},{passive:false});',a)+len('},{passive:false});')
s=s[:a]+"$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;const cell=e.target.closest('input[data-r][data-c]');if(cell&&formulaEditTarget&&( +cell.dataset.r!==formulaEditTarget.r||+cell.dataset.c!==formulaEditTarget.c)){e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();return;}if(multiTouchGridActive)return;suppressNextCellClick=false;longPressFired=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;},{passive:false});"+s[b:]
old="$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(suppressNextCellClick){e.preventDefault();e.stopPropagation();suppressNextCellClick=false;return;}if(longPressFired){e.preventDefault();e.stopPropagation();longPressFired=false;return;}if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;return;}if(rangeSelectMode)return;if($('contextMenu').classList.contains('open'))closeMenu();activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}if(state.columns[+el.dataset.c]?.computed)hideKeyboard();else showKeyboard(el);});"
new=r'''let lastCellTap=null;
$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r][data-c]');if(!el)return;
 if(suppressNextCellClick||multiTouchGridActive){e.preventDefault();e.stopPropagation();suppressNextCellClick=false;lastCellTap=null;return;}
 if(longPressFired){e.preventDefault();e.stopPropagation();longPressFired=false;lastCellTap=null;return;}
 if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;lastCellTap=null;return;}if(rangeSelectMode)return;
 const r=+el.dataset.r,c=+el.dataset.c,key=r+':'+c,now=Date.now(),same=lastCellTap&&lastCellTap.key===key&&now-lastCellTap.at<=700,td=el.closest('td'),box=td?.getBoundingClientRect();
 const zw=box?Math.min(38,Math.max(22,box.width*.30)):0,zh=box?Math.min(38,Math.max(22,box.height*.48)):0,modeCorner=!!(box&&e.clientX>=box.right-zw&&e.clientY>=box.bottom-zh&&!e.target.closest('.fill-handle'));
 if(!same){lastCellTap={key,at:now};if($('keyboard').classList.contains('open'))hideKeyboard();if(document.activeElement===el)el.blur();e.preventDefault();return;}
 lastCellTap=null;if($('contextMenu').classList.contains('open'))closeMenu();
 if(modeCorner){fillMode=(fillMode+1)%3;paintSelection();if(document.activeElement===el)el.blur();e.preventDefault();return;}
 activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}if(state.columns[c]?.computed)hideKeyboard();else showKeyboard(el);
});'''
rep(old,new)
rep('if(!drag.moved){fillMode=(fillMode+1)%3;paintSelection();return;}','if(!drag.moved){paintSelection();return;}')
old="function hideKeyboard(){if(formulaEditTarget){const f=formulaEditTarget,el=cellInput(f.r,f.c);if(el){el.value=f.original??get(f.r,f.c);$('formulaInput').value=el.value;}formulaEditTarget=null;} $('keyboard').classList.remove('open');$('keyboard').classList.remove('page-two');document.body.classList.remove('kb-open');activeInput=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);}"
rep(old,old.replace('function hideKeyboard(){','function hideKeyboard(){closeKeyboardSizeControl();'))

cssmark='/* 2.8.39: narrowly scoped visual refinements and gesture ownership. */'
css='''/* 2.8.40: discrete keyboard-height popup; no drag surface or global touch capture. */
#keyboard .kb-size-control[hidden]{display:none!important;}
#keyboard .kb-size-control{position:absolute;left:50%;bottom:calc(100% + 9px);transform:translateX(-50%);z-index:90;box-sizing:border-box;width:194px;min-height:88px;padding:10px 12px;border:1px solid #c8d4dc;border-radius:13px;background:#f8fbfc;color:#17384b;box-shadow:0 5px 18px #102b3b40;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;touch-action:manipulation;user-select:none;-webkit-user-select:none;}
#keyboard .kb-size-heading{font:700 12px system-ui,sans-serif;white-space:nowrap;}
#keyboard .kb-size-actions{display:grid;grid-template-columns:42px minmax(64px,1fr) 42px;align-items:center;gap:9px;width:100%;}
#keyboard .kb-size-step{height:36px;min-width:42px;padding:0;border:1px solid #9aafbb;border-radius:8px;background:#dce7ed;color:#17384b;font:700 25px/1 system-ui,sans-serif;touch-action:manipulation;}
#keyboard .kb-size-value{display:block;text-align:center;font:700 17px/1.2 system-ui,sans-serif;color:#17384b;font-variant-numeric:tabular-nums;}
#keyboard .kb-size-hint{font:500 10px system-ui,sans-serif;color:#627986;}
'''
rep(cssmark,css+cssmark)
s=s.replace("VERSION='2.8.39'","VERSION='2.8.40'",1)
grad=re.sub(r'versionCode\s+293\b','versionCode 294',grad,count=1)
grad=re.sub(r"versionName\s+['\"]2\.8\.39['\"]",'versionName "2.8.40"',grad,count=1)
h.write_text(s,encoding='utf-8');g.write_text(grad,encoding='utf-8')
for x in ["VERSION='2.8.40'",'data-size-step="-1"','data-size-step="1"','let lastCellTap=null','let multiTouchGridActive=false,multiTouchSelectionSnapshot=null','appKeyboardSwipeStart','12.6px*var(--kb-scale,1)']:
 assert x in s,'Missing feature: '+x
for x in ['keyboardSizePanelOwnsTarget','blockedGridMultiTouch','updateKeyboardSizeFromTrack','id="keyboardSizeTrack"','keyboardSizeTrackDrag']:
 assert x not in s,'Obsolete code remains: '+x
assert re.search(r'versionCode\s+294\b',grad) and 'versionName "2.8.40"' in grad
print('2.8.40 patch applied')