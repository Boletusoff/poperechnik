#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
old='<button type="button" class="context-rail" data-menu-toggle aria-label="Свернуть меню" title="Потяни влево, чтобы свернуть; вправо, чтобы развернуть"><span aria-hidden="true"></span></button>'
if s.count(old)!=2:
    raise SystemExit(f'Expected two context rail buttons, found {s.count(old)}')
s=s.replace(old,'')
s=s.replace('.context.icons-only .context-head{justify-content:flex-end;padding-bottom:5px;}','.context.icons-only .context-head{display:none!important;}')
start='let menuRailGesture=null,menuRailHandled=false;document.querySelectorAll(\'.context-rail\')'
pos=s.find(start)
if pos<0: raise SystemExit('Old context rail gesture handler not found')
end=s.find('\n',pos)
s=s[:pos]+s[end+1:]
needle="function toggleContextMode(){contextIconsOnly=!contextIconsOnly;try{localStorage.setItem(CONTEXT_MODE_KEY,contextIconsOnly?'icons':'full');}catch(_){}applyContextMode();document.querySelectorAll('.context.open').forEach(menu=>positionContextMenu(menu,menu.id==='rowContextMenu'?$('gridBody').querySelector('td[data-row-head=\"'+rowContextTarget+'\"]'):$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]')));scheduleContextMenuReposition();}"
if needle not in s: raise SystemExit('toggleContextMode function not found exactly')
addition=r'''
// 2.7.4: long press any menu item to switch full/compact mode; short press remains the command.
let menuLongPress=null,menuLongPressSuppressed=null;
function installContextLongPress(menu){
  menu.addEventListener('pointerdown',e=>{
    const item=e.target.closest('button[data-action],button[data-row-action]');
    if(!item||e.button!==0)return;
    clearTimeout(menuLongPress?.timer);
    menuLongPress={menu,item,pointerId:e.pointerId,x:e.clientX,y:e.clientY,fired:false,timer:null};
    const press=menuLongPress;
    press.timer=setTimeout(()=>{
      if(menuLongPress!==press)return;
      press.fired=true;
      menuLongPress=null;
      menuLongPressSuppressed={menu,pointerId:press.pointerId};
      toggleContextMode();
    },550);
  },true);
  document.addEventListener('pointermove',e=>{
    const press=menuLongPress;
    if(!press||press.menu!==menu||press.pointerId!==e.pointerId)return;
    if(Math.hypot(e.clientX-press.x,e.clientY-press.y)>10){clearTimeout(press.timer);menuLongPress=null;}
  },true);
  menu.addEventListener('contextmenu',e=>{if(e.target.closest('button[data-action],button[data-row-action]'))e.preventDefault();},true);
  const cancel=e=>{if(menuLongPress?.menu===menu&&(!e||menuLongPress.pointerId===e.pointerId)){clearTimeout(menuLongPress.timer);menuLongPress=null;}};
  document.addEventListener('pointerup',cancel,true);
  document.addEventListener('pointercancel',cancel,true);
  document.addEventListener('pointerup',e=>{const held=menuLongPressSuppressed;if(held?.pointerId===e.pointerId)setTimeout(()=>{if(menuLongPressSuppressed===held)menuLongPressSuppressed=null;},700);},true);
  document.addEventListener('pointercancel',e=>{if(menuLongPressSuppressed?.pointerId===e.pointerId)menuLongPressSuppressed=null;},true);
  menu.addEventListener('click',e=>{
    if(menuLongPressSuppressed?.menu!==menu)return;
    if(!e.target.closest('button[data-action],button[data-row-action]'))return;
    e.preventDefault();e.stopPropagation();e.stopImmediatePropagation();
    menuLongPressSuppressed=null;
  },true);
}
document.querySelectorAll('.context').forEach(installContextLongPress);
'''
s=s.replace(needle,needle+addition,1)
old1="$('contextMenu').addEventListener('click',async e=>{if(e.target.closest('[data-menu-toggle]')){if(menuRailHandled){menuRailHandled=false;return;}toggleContextMode();return;}const btn=e.target.closest('button[data-action]');"
new1="$('contextMenu').addEventListener('click',async e=>{const btn=e.target.closest('button[data-action]');"
if old1 not in s: raise SystemExit('Cell-menu toggle click branch not found')
s=s.replace(old1,new1,1)
old2="$('rowContextMenu').addEventListener('click',e=>{if(e.target.closest('[data-menu-toggle]')){if(menuRailHandled){menuRailHandled=false;return;}toggleContextMode();return;}const btn=e.target.closest('[data-row-action]');"
new2="$('rowContextMenu').addEventListener('click',e=>{const btn=e.target.closest('[data-row-action]');"
if old2 not in s: raise SystemExit('Row-menu toggle click branch not found')
s=s.replace(old2,new2,1)
if "VERSION='2.7.3'" not in s: raise SystemExit('Expected 2.7.3 HTML marker missing')
s=s.replace("VERSION='2.7.3'","VERSION='2.7.4'",1)
lines=[line for line in s.splitlines() if '.context-rail' not in line]
s='\n'.join(lines)+'\n'
s=s.replace("function applyContextMode(){document.querySelectorAll('.context').forEach(menu=>{menu.classList.toggle('icons-only',contextIconsOnly);const toggle=menu.querySelector('[data-menu-toggle]');if(toggle){toggle.setAttribute('aria-label',contextIconsOnly?'Развернуть меню':'Свернуть меню');toggle.title=contextIconsOnly?'Потяни вправо, чтобы развернуть':'Потяни влево, чтобы свернуть';toggle.setAttribute('aria-pressed',String(contextIconsOnly));}});}", "function applyContextMode(){document.querySelectorAll('.context').forEach(menu=>menu.classList.toggle('icons-only',contextIconsOnly));}")
s=s.replace('.context{transform:none!important;left:auto;right:auto;padding-right:26px!important;}','.context{transform:none!important;left:auto;right:auto;padding-right:6px!important;}')
s=s.replace('.context.icons-only{padding-right:26px!important;width:64px!important;min-width:64px!important;max-width:64px!important;}','.context.icons-only{padding-right:6px!important;width:48px!important;min-width:48px!important;max-width:48px!important;}')
s=s.replace('.context.icons-only .context-grid{display:flex!important;flex-direction:column!important;flex-wrap:nowrap!important;align-items:center!important;width:32px!important;max-width:32px!important;}','.context.icons-only .context-grid{display:flex!important;flex-direction:column!important;flex-wrap:nowrap!important;align-items:center!important;width:36px!important;max-width:36px!important;}')
s=s.replace('.context.icons-only button{width:32px!important;min-width:32px!important;height:32px!important;min-height:32px!important;flex:0 0 32px!important;}','.context.icons-only button{width:36px!important;min-width:36px!important;height:36px!important;min-height:36px!important;flex:0 0 36px!important;}')
s=s.replace('</style>', '.context{padding-right:6px!important;} .context.icons-only{width:48px!important;min-width:48px!important;max-width:48px!important;padding:6px!important;overflow-x:hidden!important;} .context.icons-only .context-head{display:none!important;} .context.icons-only .context-grid{width:36px!important;max-width:36px!important;} .context.icons-only button{width:36px!important;min-width:36px!important;height:36px!important;min-height:36px!important;flex:0 0 36px!important;}\n</style>',1)
assert 'context-rail' not in s and 'data-menu-toggle' not in s and 'menuRailHandled' not in s
assert "document.querySelectorAll('.context').forEach(installContextLongPress)" in s
assert 'data-action="clear"' in s and 'data-row-action="add"' in s and 'data-row-action="delete"' in s
html.write_text(s,encoding='utf-8')
gradle=root/'app/build.gradle'
g=gradle.read_text(encoding='utf-8')
if 'versionCode 246' not in g or 'versionName "2.7.3"' not in g: raise SystemExit('Expected 2.7.3 Gradle metadata missing')
gradle.write_text(g.replace('versionCode 246','versionCode 247',1).replace('versionName "2.7.3"','versionName "2.7.4"',1),encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js'
w=sw.read_text(encoding='utf-8')
if 'poperechnik-v29' not in w: raise SystemExit('Expected poperechnik-v29 cache marker missing')
sw.write_text(w.replace('poperechnik-v29','poperechnik-v30',1),encoding='utf-8')
print('2.7.4 patch applied: arrow rail removed; long-press mode switch enabled in both menus.')
