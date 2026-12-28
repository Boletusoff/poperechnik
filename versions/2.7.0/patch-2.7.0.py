from pathlib import Path
import sys

root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')

start=s.index('let fillMode=0,fillDrag=null;')
end=s.index('function translatedFormula',start)
block="""let fillMode=0,fillDrag=null;
let fillAutoScrollFrame=0,fillPointerX=0,fillPointerY=0;
function updateFillDragAtPoint(x,y){
 if(!fillDrag)return;
 const hit=document.elementFromPoint(x,y)?.closest?.('input[data-r][data-c]');
 if(!hit)return;
 const r=+hit.dataset.r,c=+hit.dataset.c,src=fillDrag.src;
 if(fillDrag.mode===2){
  const h=src.r1-src.r0+1,w=src.c1-src.c0+1;
  const r0=Math.max(0,Math.min(state.rows.length-h,r)),c0=Math.max(0,Math.min(state.columns.length-w,c));
  fillDrag.dest={r0,c0,r1:r0+h-1,c1:c0+w-1};
 }else{
  fillDrag.dest={r0:Math.min(src.r0,r),r1:Math.max(src.r1,r),c0:Math.min(src.c0,c),c1:Math.max(src.c1,c)};
 }
 if(fillDrag.mode===0)state.range={r0:fillDrag.dest.r0,c0:fillDrag.dest.c0,r1:fillDrag.dest.r1,c1:fillDrag.dest.c1};
 paintSelection();
}
function fillAutoScrollTick(){
 if(!fillDrag){fillAutoScrollFrame=0;return;}
 const box=gridScroll.getBoundingClientRect(),edge=52;
 let dx=0,dy=0;
 const speed=distance=>Math.max(1,Math.min(18,2+(1-distance/edge)*16));
 if(fillPointerX<box.left+edge&&gridScroll.scrollLeft>0)dx=-speed(fillPointerX-box.left);
 else if(fillPointerX>box.right-edge&&gridScroll.scrollLeft<gridScroll.scrollWidth-gridScroll.clientWidth)dx=speed(box.right-fillPointerX);
 if(fillPointerY<box.top+edge&&gridScroll.scrollTop>0)dy=-speed(fillPointerY-box.top);
 else if(fillPointerY>box.bottom-edge&&gridScroll.scrollTop<gridScroll.scrollHeight-gridScroll.clientHeight)dy=speed(box.bottom-fillPointerY);
 if(dx||dy){
  gridScroll.scrollLeft+=dx;
  gridScroll.scrollTop+=dy;
  updateFillDragAtPoint(Math.max(box.left+2,Math.min(box.right-2,fillPointerX)),Math.max(box.top+2,Math.min(box.bottom-2,fillPointerY)));
 }
 fillAutoScrollFrame=requestAnimationFrame(fillAutoScrollTick);
}
function stopFillAutoScroll(){
 if(fillAutoScrollFrame)cancelAnimationFrame(fillAutoScrollFrame);
 fillAutoScrollFrame=0;
}
$('gridBody').addEventListener('pointerdown',e=>{
 const h=e.target.closest('.fill-handle');if(!h)return;
 e.preventDefault();e.stopPropagation();
 const b=rangeBounds();
 fillPointerX=e.clientX;fillPointerY=e.clientY;
 fillDrag={pointerId:e.pointerId,mode:fillMode,src:{...b},dest:{...b},startX:e.clientX,startY:e.clientY,moved:false};
 try{$('gridBody').setPointerCapture(e.pointerId);}catch(_){}
 if(!fillAutoScrollFrame)fillAutoScrollFrame=requestAnimationFrame(fillAutoScrollTick);
});
"""
s=s[:start]+block+s[end:]

start=s.index("document.addEventListener('pointermove',e=>{if(!fillDrag)return;")
end=s.index("\ndocument.addEventListener('pointerup',e=>{if(!fillDrag)return;",start)
move="""document.addEventListener('pointermove',e=>{
 if(!fillDrag)return;
 fillPointerX=e.clientX;fillPointerY=e.clientY;
 if(!fillDrag.moved&&Math.hypot(e.clientX-fillDrag.startX,e.clientY-fillDrag.startY)<8)return;
 fillDrag.moved=true;
 if(fillDrag.mode===0)$('grid').classList.remove('selection-mode-copy','selection-mode-move');
 updateFillDragAtPoint(e.clientX,e.clientY);
});"""
s=s[:start]+move+s[end:]

old="document.addEventListener('pointerup',e=>{if(!fillDrag)return;const drag=fillDrag;fillDrag=null;const s=drag.src,d=drag.dest;"
new="document.addEventListener('pointerup',e=>{if(!fillDrag)return;const drag=fillDrag;fillDrag=null;stopFillAutoScroll();const s=drag.src,d=drag.dest;"
if s.count(old)!=1: raise SystemExit(f'pointerup expected one match, got {s.count(old)}')
s=s.replace(old,new,1)
needle="document.addEventListener('pointerup',e=>{if(!fillDrag)return;const drag=fillDrag;fillDrag=null;stopFillAutoScroll();"
s=s.replace(needle,"document.addEventListener('pointercancel',()=>{if(fillDrag){fillDrag=null;stopFillAutoScroll();paintSelection();}});\n"+needle,1)

if s.count("VERSION='2.6.9'")!=1: raise SystemExit('HTML version marker mismatch')
s=s.replace("VERSION='2.6.9'","VERSION='2.7.0'",1)
html.write_text(s,encoding='utf-8')

gp=root/'app/build.gradle'
g=gp.read_text(encoding='utf-8')
for a,b in [('versionCode 242','versionCode 243'),('versionName "2.6.9"','versionName "2.7.0"')]:
 if g.count(a)!=1: raise SystemExit(f'Gradle marker {a!r}: {g.count(a)}')
 g=g.replace(a,b,1)
gp.write_text(g,encoding='utf-8')

sw=root/'app/src/main/assets/www/sw.js'
w=sw.read_text(encoding='utf-8')
if w.count('poperechnik-v25')!=1: raise SystemExit('service worker cache marker mismatch')
sw.write_text(w.replace('poperechnik-v25','poperechnik-v26',1),encoding='utf-8')
print('PATCH_270_OK')
