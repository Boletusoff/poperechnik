from pathlib import Path
from PIL import Image, ImageDraw
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
def rep(old,new,label):
    global s
    n=s.count(old)
    if n!=1: raise SystemExit(f'{label}: expected exactly one match, got {n}')
    s=s.replace(old,new,1)

rep("VERSION='2.6.8'", "VERSION='2.6.9'", 'HTML version')
old="function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;const sx=window.scrollX||document.documentElement.scrollLeft||0,sy=window.scrollY||document.documentElement.scrollTop||0,L=sx+8,T=sy+8,R=sx+document.documentElement.clientWidth-8,B=sy+document.documentElement.clientHeight-8;menu.style.position='absolute';menu.style.right='auto';menu.style.bottom='auto';menu.style.transform='none';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,B-T)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right+sx,top=a.top+sy-m.height;if(left+m.width>R)left=a.left+sx-m.width;if(left<L)left=Math.max(L,Math.min(a.right+sx,R-m.width));if(top<T)top=a.bottom+sy;if(top+m.height>B)top=Math.max(T,B-m.height);menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}"
new="function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;const L=8,T=8,R=window.innerWidth-8,B=window.innerHeight-8;menu.style.setProperty('position','fixed','important');menu.style.setProperty('right','auto','important');menu.style.setProperty('bottom','auto','important');menu.style.setProperty('transform','none','important');menu.style.setProperty('width','auto','important');menu.style.setProperty('max-width','min(270px,calc(100vw - 16px))','important');menu.style.setProperty('left','0px','important');menu.style.setProperty('top','0px','important');menu.style.maxHeight=Math.max(110,B-T)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right,top=a.top-m.height;if(left+m.width>R)left=a.left-m.width;if(left<L)left=Math.max(L,Math.min(a.right,R-m.width));if(top<T)top=a.bottom;if(top+m.height>B)top=Math.max(T,B-m.height);menu.style.setProperty('left',Math.round(left)+'px','important');menu.style.setProperty('top',Math.round(top)+'px','important');}"
rep(old,new,'viewport-fixed context menu positioning')

old="function openRowMenu(r){rowContextTarget=r;hideKeyboard();closeMenu();state.active={r,c:0};state.range={r0:r,r1:r,c0:0,c1:state.columns.length-1};paintSelection();const menu=$('rowContextMenu');$('rowContextTitle').textContent='Строка '+(r+1);applyContextMode();menu.classList.add('open');const anchor=$('gridBody').querySelector('td[data-row-head="'+r+'"]');positionContextMenu(menu,anchor);scheduleContextMenuReposition();}"
new="function openRowMenu(r){const prior=rangeBounds(),isWholeRows=prior.c0===0&&prior.c1===state.columns.length-1&&r>=prior.r0&&r<=prior.r1;rowContextTarget=r;hideKeyboard();closeMenu();if(!isWholeRows){state.active={r,c:0};state.range={r0:r,r1:r,c0:0,c1:state.columns.length-1};}else{state.active={r:prior.r0,c:0};}paintSelection();const menu=$('rowContextMenu');const b=rangeBounds();$('rowContextTitle').textContent=b.r0===b.r1?'Строка '+(b.r0+1):'Строки '+(b.r0+1)+'–'+(b.r1+1);applyContextMode();menu.classList.add('open');const anchor=$('gridBody').querySelector('td[data-row-head="'+r+'"]');positionContextMenu(menu,anchor);scheduleContextMenuReposition();}"
rep(old,new,'preserve multi-row selection in row menu')

old="rowDrag={pointerId:e.pointerId,start:r,end:r,moved:false};rowPressStart={x:e.clientX,y:e.clientY};state.active={r,c:0};state.range={r0:r,r1:r,c0:0,c1:state.columns.length-1};"
new="const prior=rangeBounds(),priorWasWholeRows=prior.c0===0&&prior.c1===state.columns.length-1&&r>=prior.r0&&r<=prior.r1;rowDrag={pointerId:e.pointerId,start:r,end:r,moved:false,priorRange:{...state.range},priorActive:{...state.active},priorWasWholeRows};rowPressStart={x:e.clientX,y:e.clientY};state.active={r,c:0};state.range={r0:r,r1:r,c0:0,c1:state.columns.length-1};"
rep(old,new,'remember row range before long press')
old="const target=rowDrag.start;rowDrag=null;rowPressTimer=null;rowPressStart=null;openRowMenu(target);"
new="const target=rowDrag.start,priorRange=rowDrag.priorRange,priorActive=rowDrag.priorActive,keepPrior=rowDrag.priorWasWholeRows;rowDrag=null;rowPressTimer=null;rowPressStart=null;if(keepPrior){state.range=priorRange;state.active=priorActive;}openRowMenu(target);"
rep(old,new,'restore selected rows on long press')

old="$('rowContextMenu').addEventListener('click',e=>{if(e.target.closest('[data-menu-toggle]')){if(menuRailHandled){menuRailHandled=false;return;}toggleContextMode();return;}const btn=e.target.closest('[data-row-action]');if(!btn||rowContextTarget===null)return;const row=rowContextTarget;closeRowMenu();if(btn.dataset.rowAction==='add'){addRow(row);return;}if(btn.dataset.rowAction==='delete'){deleteSingleRow(row);return;}});"
new="$('rowContextMenu').addEventListener('click',e=>{if(e.target.closest('[data-menu-toggle]')){if(menuRailHandled){menuRailHandled=false;return;}toggleContextMode();return;}const btn=e.target.closest('[data-row-action]');if(!btn||rowContextTarget===null)return;const row=rowContextTarget,selected=rangeBounds();closeRowMenu();if(btn.dataset.rowAction==='add'){addRow(row);return;}if(btn.dataset.rowAction==='delete'){deleteSelectedRows(selected.r0,selected.r1);return;}});"
rep(old,new,'one delete command for single or multiple rows')
old="function deleteSingleRow(r){if(!Number.isInteger(r)||r<0||r>=state.rows.length)return;snapshot();shiftFormattingRows(r,-1,1);state.rows.splice(r,1);if(!state.rows.length)state.rows=[{}];refreshFormulaRows();state.active.r=Math.min(r,state.rows.length-1);state.range={r0:state.active.r,c0:0,r1:state.active.r,c1:state.columns.length-1};render();save();rowContextTarget=null;toast('Строка удалена.');}"
new="function deleteSelectedRows(first,last){first=Math.max(0,Math.min(state.rows.length-1,first));last=Math.max(first,Math.min(state.rows.length-1,last));if(!state.rows.length)return;const count=last-first+1;snapshot();for(let r=last;r>=first;r--){shiftFormattingRows(r,-1,1);state.rows.splice(r,1);}if(!state.rows.length)state.rows=[{}];refreshFormulaRows();state.active={r:Math.min(first,state.rows.length-1),c:0};state.range={r0:state.active.r,c0:0,r1:state.active.r,c1:state.columns.length-1};render();save();rowContextTarget=null;toast(count===1?'Строка удалена.':'Удалено строк: '+count+'.');}"
rep(old,new,'delete selected row range')

old="window.addEventListener('resize',()=>{if($('contextMenu').classList.contains('open'))openMenu();if($('rowContextMenu').classList.contains('open'))openRowMenu(rowContextTarget);});"
new="window.addEventListener('resize',()=>{if($('contextMenu').classList.contains('open')||$('rowContextMenu').classList.contains('open'))scheduleContextMenuReposition();});"
rep(old,new,'resize repositions without reopening')

old="const h=$('gridHead'),b=$('gridBody');const hasAnyCompleteRow=state.rows.some((_,r)=>rowInputsComplete(r));$('grid').classList.toggle('hide-computed-columns',!hasAnyCompleteRow);h.innerHTML="
new="const h=$('gridHead'),b=$('gridBody');const hasAnyCompleteRow=state.rows.some((_,r)=>rowInputsComplete(r));const hasCompletePair=state.rows.some((_,r)=>r<state.rows.length-1&&rowInputsComplete(r)&&rowInputsComplete(r+1));$('grid').classList.toggle('hide-computed-columns',!hasAnyCompleteRow);$('grid').classList.toggle('hide-pair-columns',!hasCompletePair);h.innerHTML="
rep(old,new,'pair-dependent columns readiness')
old='class="${c.computed?\'computed-col\':\'editable-col\'}" style="width:${c.width||130}px"'
new='class="${c.computed?\'computed-col\':\'editable-col\'} ${[\'X\',\'Y\'].includes(c.excelCol)?\'pair-computed\':\'\'}" style="width:${c.width||130}px"'
rep(old,new,'pair-dependent header classes')
old='${c.computed?\'computed-col\':\'editable-col\'}" data-r="${r}"'
new='${c.computed?\'computed-col\':\'editable-col\'} ${[\'X\',\'Y\'].includes(c.excelCol)?\'pair-computed\':\'\'}" data-r="${r}"'
rep(old,new,'pair-dependent body classes')
old="#grid.hide-computed-columns .computed-col{display:none!important;} .computed-pending{visibility:hidden!important;border-color:transparent!important;background:transparent!important;}"
new="#grid.hide-computed-columns .computed-col{display:none!important;} #grid.hide-pair-columns .pair-computed{display:none!important;} .computed-pending input{visibility:hidden!important;}"
rep(old,new,'preserve visible grid borders and hide pair columns')

old="body.kb-open{padding-bottom:calc(min(39vh,330px) + env(safe-area-inset-bottom) + 8px)!important}\n#keyboard{height:min(39vh,330px)!important;min-height:225px!important;bottom:0!important;"
new="body.kb-open{padding-bottom:calc(min(35vh,295px) + env(safe-area-inset-bottom) + 8px)!important}\n#keyboard{height:min(35vh,295px)!important;min-height:210px!important;bottom:0!important;"
rep(old,new,'reduce keyboard height')
old=".toast{bottom:calc(min(48vh,430px) + 18px + env(safe-area-inset-bottom))}"
new=".toast{bottom:calc(min(35vh,295px) + 18px + env(safe-area-inset-bottom))}"
rep(old,new,'adjust toast above shorter keyboard')
old='#keyboard .kb-layout{height:100%;min-height:0}'
new='#keyboard .kb-layout{height:100%;min-height:0}#keyboard .kb-page-one{height:calc(80% - 1px);align-self:start}#keyboard .kb-side{height:100%}'
rep(old,new,'equalize key heights across main and side columns')

html.write_text(s,encoding='utf-8')
gp=root/'app/build.gradle';g=gp.read_text(encoding='utf-8')
for a,b in [('versionCode 241','versionCode 242'),('versionName "2.6.8"','versionName "2.6.9"')]:
    if g.count(a)!=1: raise SystemExit(f'Gradle marker {a!r}: {g.count(a)}')
    g=g.replace(a,b,1)
gp.write_text(g,encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js';w=sw.read_text(encoding='utf-8')
if w.count('poperechnik-v24')!=1: raise SystemExit('service worker cache marker mismatch')
sw.write_text(w.replace('poperechnik-v24','poperechnik-v25',1),encoding='utf-8')

icons=root/'app/src/main/res/drawable-nodpi'
for name in ['ic_launcher.png','ic_launcher_foreground.png','ic_launcher_image.png']:
    p=icons/name
    im=Image.open(p).convert('RGBA')
    if im.size!=(1024,1024): raise SystemExit(f'{name}: unexpected size {im.size}')
    art=im.crop((150,315,874,857))
    mask=Image.new('L',art.size,0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,art.width-1,art.height-1),radius=60,fill=255)
    art.putalpha(mask)
    target_w=900
    target_h=round(art.height*target_w/art.width)
    art=art.resize((target_w,target_h),Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(1024,1024),(255,255,255,255))
    canvas.alpha_composite(art,((1024-target_w)//2,(1024-target_h)//2))
    canvas.save(p,optimize=True)
print('PATCH_269_OK')
