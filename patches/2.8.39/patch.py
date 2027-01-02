from pathlib import Path
import re,sys
root=Path(sys.argv[1]); hp=root/'app/src/main/assets/www/index.html'; gp=root/'app/build.gradle'
s=hp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8')
assert "VERSION='2.8.38'" in s and re.search(r'versionCode\s+292\b',g) and re.search(r"""versionName\s+['"]2\.8\.38['"]""",g)
old="document.addEventListener('click',e=>{const panel=$('keyboardSizeControl');if(!panel||panel.hidden)return;if(e.target.closest?.('#keyboardSizeControl,.kb-hide'))return;closeKeyboardSizeControl();},true);"
new="document.addEventListener('click',e=>{const panel=$('keyboardSizeControl');if(!panel||panel.hidden)return;if(e.target.closest?.('#keyboardSizeControl'))return;e.preventDefault();e.stopImmediatePropagation();},true);"
assert old in s;s=s.replace(old,new,1)
anchor="document.addEventListener('pointermove',e=>{\n if(keyboardSizeHold&&keyboardSizeHold.pointerId===e.pointerId)"
assert anchor in s
gate=r'''function keyboardSizePanelOwnsTarget(target){const panel=$('keyboardSizeControl');return !!(panel&&!panel.hidden&&target?.closest?.('#keyboardSizeControl'));}
for(const type of ['pointerdown','pointermove','pointerup','pointercancel','touchstart','touchmove','touchend','touchcancel']){document.addEventListener(type,e=>{const panel=$('keyboardSizeControl');if(!panel||panel.hidden||keyboardSizePanelOwnsTarget(e.target))return;if(e.cancelable)e.preventDefault();e.stopImmediatePropagation();},{capture:true,passive:false});}
'''
s=s.replace(anchor,gate+anchor,1)
old="let gridSwipeStart=null,gridSwipeConsumed=false;gridScroll.addEventListener('touchstart',e=>{if(e.touches.length===1&&$('keyboard').classList.contains('open')){const t=e.touches[0];gridSwipeStart={x:t.clientX,y:t.clientY};gridSwipeConsumed=false;}else gridSwipeStart=null;},{passive:true});gridScroll.addEventListener('touchend',e=>{if(!gridSwipeStart||!e.changedTouches.length)return;const t=e.changedTouches[0],dx=t.clientX-gridSwipeStart.x,dy=t.clientY-gridSwipeStart.y;gridSwipeStart=null;if(Math.max(Math.abs(dx),Math.abs(dy))>52){gridSwipeConsumed=true;hideKeyboard();setTimeout(()=>{gridSwipeConsumed=false;},450);}},{passive:true});gridScroll.addEventListener('touchcancel',()=>{gridSwipeStart=null;gridSwipeConsumed=false;},{passive:true});"
assert old in s
new=r'''let appKeyboardSwipeStart=null;
document.addEventListener('touchstart',e=>{if(!$('keyboard').classList.contains('open')||e.touches.length!==1||e.target.closest?.('#keyboard')){appKeyboardSwipeStart=null;return;}const t=e.touches[0];appKeyboardSwipeStart={x:t.clientX,y:t.clientY};},{capture:true,passive:true});
document.addEventListener('touchend',e=>{if(!appKeyboardSwipeStart||!e.changedTouches.length)return;const t=e.changedTouches[0],dx=t.clientX-appKeyboardSwipeStart.x,dy=t.clientY-appKeyboardSwipeStart.y;appKeyboardSwipeStart=null;if(Math.max(Math.abs(dx),Math.abs(dy))>52){if(e.cancelable)e.preventDefault();e.stopPropagation();hideKeyboard();}},{capture:true,passive:false});
document.addEventListener('touchcancel',()=>{appKeyboardSwipeStart=null;},{capture:true,passive:true});'''
s=s.replace(old,new,1)
needle="let touchStartX=0,touchStartY=0,touchDidMove=false;";assert needle in s
multi=r'''let blockedGridMultiTouch=false;
document.addEventListener('touchstart',e=>{if(!e.target.closest?.('#gridBody')||e.touches.length<2)return;blockedGridMultiTouch=true;suppressNextCellClick=true;clearTimeout(longPressTimer);longPressTimer=null;dragging=false;if(e.cancelable)e.preventDefault();e.stopImmediatePropagation();},{capture:true,passive:false});
document.addEventListener('touchmove',e=>{if(!blockedGridMultiTouch)return;if(e.cancelable)e.preventDefault();e.stopImmediatePropagation();},{capture:true,passive:false});
document.addEventListener('touchend',e=>{if(!blockedGridMultiTouch)return;if(e.touches.length===0){blockedGridMultiTouch=false;setTimeout(()=>{suppressNextCellClick=false;},500);}if(e.cancelable)e.preventDefault();e.stopImmediatePropagation();},{capture:true,passive:false});
document.addEventListener('touchcancel',()=>{blockedGridMultiTouch=false;suppressNextCellClick=false;clearTimeout(longPressTimer);longPressTimer=null;dragging=false;},{capture:true,passive:true});
'''
s=s.replace(needle,multi+needle,1)
oldtab='<button class="kb-hide" data-key="hide" type="button" aria-label="Скрыть клавиатуру">⌄</button>'
newtab='<button class="kb-hide" data-key="hide" type="button" aria-label="Скрыть клавиатуру"><svg class="kb-hide-chevron" viewBox="0 0 24 20" aria-hidden="true"><path d="M4 3.5 12 10l8-6.5M4 10 12 16.5 20 10"/></svg></button>'
assert oldtab in s;s=s.replace(oldtab,newtab,1)
marker='/* 2.8.37 keyboard geometry: restore the verified 2.8.22 anchor; retain 2.8.35 visual design. */';assert marker in s
css=r'''/* 2.8.39: narrowly scoped visual refinements and gesture ownership. */
#keyboard .kb-hide{background:#b9cbd5!important;color:#17384b!important;}
#keyboard .kb-hide .kb-hide-chevron{display:block!important;width:19px!important;height:16px!important;fill:none!important;stroke:currentColor!important;stroke-width:2.7!important;stroke-linecap:round!important;stroke-linejoin:round!important;}
#keyboard button[data-key="op-mul"] .key-symbol-svg,#keyboard button[data-key="op-div"] .key-symbol-svg{width:calc(12.6px*var(--kb-scale,1))!important;height:calc(12.6px*var(--kb-scale,1))!important;max-width:calc(12.6px*var(--kb-scale,1))!important;max-height:calc(12.6px*var(--kb-scale,1))!important;stroke-width:3.1!important;}
#undo,#redo{background:#68757e!important;border-color:#59666f!important;color:#fff!important;}
#undo svg,#redo svg{display:block!important;width:21px!important;height:21px!important;fill:none!important;stroke:currentColor!important;stroke-width:2.7!important;stroke-linecap:round!important;stroke-linejoin:round!important;}
'''
s=s.replace(marker,css+marker,1)
s=s.replace('<button class="tool icon-tool" id="undo" aria-label="Отменить">↶</button><button class="tool icon-tool" id="redo" aria-label="Повторить">↷</button>','''<button class="tool icon-tool" id="undo" aria-label="Отменить"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 14 4 9l5-5M4 9h9a7 7 0 1 1-7 7"/></svg></button><button class="tool icon-tool" id="redo" aria-label="Повторить"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 14 5-5-5-5m5 5h-9a7 7 0 1 0 7 7"/></svg></button>''',1)
s=s.replace("VERSION='2.8.38'","VERSION='2.8.39'",1);g=re.sub(r'versionCode\s+292\b','versionCode 293',g,count=1);g=re.sub(r"""versionName\s+['"]2\.8\.38['"]""",'versionName "2.8.39"',g,count=1)
hp.write_text(s,encoding='utf-8');gp.write_text(g,encoding='utf-8')
assert "VERSION='2.8.39'" in s and 'keyboardSizePanelOwnsTarget' in s and 'appKeyboardSwipeStart' in s and 'blockedGridMultiTouch' in s and 'kb-hide-chevron' in s and '12.6px*var(--kb-scale,1)' in s and 'id="undo" aria-label="Отменить"><svg' in s
print('2.8.39 patch applied')
