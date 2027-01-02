from pathlib import Path
import re, sys

root = Path(sys.argv[1])
html_path = root / "app/src/main/assets/www/index.html"
gradle_path = root / "app/build.gradle"
html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

assert "VERSION='2.8.35'" in html, "Expected exact 2.8.35 source"
assert re.search(r"versionCode\\s+289\\b", gradle), "Expected versionCode 289"
assert re.search(r"versionName\\s+[\"']2\\.8\\.35[\"']", gradle), "Expected versionName 2.8.35"
assert (root / "app/src/main/assets/www/gost_type_b.ttf").is_file(), "Approved GOST Type B font is missing"
assert 'id="memoryScreen"' in html and "key-symbol-svg" in html, "Keyboard markup differs from verified source"

start = "let keyboardTouchPointers=new Map(),keyboardResizeGesture=null,keyboardBaseHeight=null,keyboardScale=1;"
end = "document.addEventListener('pointerup',releaseKeyboardTouch,true);document.addEventListener('pointercancel',releaseKeyboardTouch,true);"
a = html.find(start)
b = html.find(end, a)
assert a >= 0 and b > a, "2.8.35 keyboard gesture block not found"
b += len(end)

gesture = r'''let keyboardTouchPointers=new Map(),keyboardResizeGesture=null,keyboardBaseHeight=null,keyboardScale=1,keyboardViewportHeight=0,keyboardGestureSuppressClickUntil=0;
function keyboardBaseSize(){const vh=window.innerHeight||800;if(!keyboardBaseHeight||Math.abs(vh-keyboardViewportHeight)>1){keyboardViewportHeight=vh;keyboardBaseHeight=Math.max(250,Math.min(vh*.42,330));}return keyboardBaseHeight;}
function applyKeyboardScale(height){const base=keyboardBaseSize(),next=Math.max(base*.5,Math.min(base,height));keyboardScale=next/base;const kb=$('keyboard');if(kb)kb.style.setProperty('--kb-current-height',next.toFixed(1)+'px');document.body.style.setProperty('--kb-current-height',next.toFixed(1)+'px');kb?.style.setProperty('--kb-scale',keyboardScale.toFixed(4));syncGridKeyboardInset();}
function keyboardGesturePoints(ids){return ids.map(id=>keyboardTouchPointers.get(id)).filter(Boolean);}
function keyboardGestureAverageY(ids){const pts=keyboardGesturePoints(ids);return pts.length?pts.reduce((sum,p)=>sum+p.y,0)/pts.length:null;}
function stopKeyboardGestureEvent(e){if(e.cancelable)e.preventDefault();e.stopImmediatePropagation();}
document.addEventListener('pointerdown',e=>{
 if(e.pointerType!=='touch')return;
 const kb=$('keyboard');if(!kb||!kb.classList.contains('open'))return;
 keyboardTouchPointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(!keyboardResizeGesture&&keyboardTouchPointers.size===3){
  const ids=[...keyboardTouchPointers.keys()].slice(0,3),startY=keyboardGestureAverageY(ids);
  keyboardResizeGesture={ids,startY,startScale:keyboardScale,baseHeight:keyboardBaseSize()};
  keyboardGestureSuppressClickUntil=Date.now()+700;
  if(typeof kbPressTimer!=='undefined'&&kbPressTimer){clearTimeout(kbPressTimer);kbPressTimer=null;}
  if(typeof kbPressedButton!=='undefined')kbPressedButton=null;
  stopKeyboardGestureEvent(e);
 }
},{capture:true,passive:false});
document.addEventListener('pointermove',e=>{
 if(e.pointerType!=='touch'||!keyboardTouchPointers.has(e.pointerId))return;
 keyboardTouchPointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(!keyboardResizeGesture||!keyboardResizeGesture.ids.includes(e.pointerId))return;
 stopKeyboardGestureEvent(e);
 const currentY=keyboardGestureAverageY(keyboardResizeGesture.ids);if(currentY===null)return;
 // Android WebView CSS pixels are density-independent pixels: about 160 dp per inch.
 // A 10 cm vertical swipe therefore spans approximately 10 * 160 / 2.54 CSS pixels.
 const tenCmCssPixels=10*160/2.54;
 const scaleDelta=(keyboardResizeGesture.startY-currentY)*(0.5/tenCmCssPixels);
 const nextScale=Math.max(.5,Math.min(1,keyboardResizeGesture.startScale+scaleDelta));
 applyKeyboardScale(keyboardResizeGesture.baseHeight*nextScale);
},{capture:true,passive:false});
const releaseKeyboardTouch=e=>{
 if(e.pointerType!=='touch'||!keyboardTouchPointers.has(e.pointerId))return;
 const wasGesture=!!keyboardResizeGesture;
 if(wasGesture&&keyboardResizeGesture.ids.includes(e.pointerId))stopKeyboardGestureEvent(e);
 keyboardTouchPointers.delete(e.pointerId);
 if(wasGesture&&keyboardResizeGesture.ids.includes(e.pointerId)){
  keyboardGestureSuppressClickUntil=Date.now()+700;keyboardResizeGesture=null;keyboardTouchPointers.clear();
 }else if(keyboardTouchPointers.size===0)keyboardResizeGesture=null;
};
document.addEventListener('pointerup',releaseKeyboardTouch,true);document.addEventListener('pointercancel',releaseKeyboardTouch,true);
document.addEventListener('click',e=>{if(Date.now()<keyboardGestureSuppressClickUntil){if(e.cancelable)e.preventDefault();e.stopImmediatePropagation();}},true);
window.addEventListener('resize',()=>{if(!$('keyboard')?.classList.contains('open')){keyboardBaseHeight=null;return;}const scale=keyboardScale;keyboardBaseHeight=null;const base=keyboardBaseSize();applyKeyboardScale(base*scale);});'''
html = html[:a] + gesture + html[b:]

old_css = '''/* 2.8.35 responsive keyboard scaling and modal stacking */
body.kb-open{padding-bottom:calc(var(--kb-current-height,min(42vh,330px)) + env(safe-area-inset-bottom) + 10px)!important;}
#keyboard{height:var(--kb-current-height,min(42vh,330px))!important;min-height:0!important;left:0!important;right:0!important;bottom:0!important;}
#keyboard button{font-size:calc(clamp(18px,4.8vw,29px)*var(--kb-scale,1))!important;}
#keyboard .kb-page-one button,#keyboard .kb-side button{font-size:calc(clamp(36px,9.6vw,58px)*var(--kb-scale,1))!important;}
#keyboard .kb-page-two button{font-size:calc(clamp(30px,8vw,46px)*var(--kb-scale,1))!important;}
#keyboard button[data-key="done"]{font-size:calc(clamp(60px,14vw,84px)*var(--kb-scale,1))!important;}
#keyboard .key-symbol-svg{width:20px!important;height:20px!important;max-width:20px!important;max-height:20px!important;}
#keyboard .memory-screen{flex:0 0 auto!important;height:auto!important;max-height:none!important;transform:none!important;}
#modalBack:has(#modal.print-batch-modal){z-index:140!important;}
#profilePrintButton,#profilePreviewClose,.profile-preview-navigation{top:58px!important;}
#modal .modal-actions .print-batch-cancel{background:#dce2e6!important;color:#52616b!important;border-color:#c5cfd5!important;}
#modal .modal-actions .print-batch-cancel{display:inline-flex!important;align-items:center!important;gap:6px!important;}
#modal .modal-actions .print-batch-cancel svg{width:20px!important;height:20px!important;flex:0 0 20px!important;fill:none!important;stroke:#fff!important;stroke-width:2.4!important;stroke-linecap:round!important;stroke-linejoin:round!important;}'''
new_css = '''/* 2.8.37 keyboard geometry: restore the verified 2.8.22 anchor; retain 2.8.35 visual design. */
body.kb-open{padding-bottom:0!important;}
#keyboard{height:var(--kb-current-height,min(42vh,330px))!important;min-height:0!important;left:0!important;right:0!important;bottom:var(--kb-lift,48px)!important;}
#keyboard button{font-size:calc(clamp(18px,4.8vw,29px)*var(--kb-scale,1))!important;}
#keyboard .kb-page-one button,#keyboard .kb-side button{font-size:calc(clamp(36px,9.6vw,58px)*var(--kb-scale,1))!important;}
#keyboard .kb-page-two button{font-size:calc(clamp(30px,8vw,46px)*var(--kb-scale,1))!important;}
#keyboard button[data-key="done"]{font-size:calc(clamp(60px,14vw,84px)*var(--kb-scale,1))!important;}
#keyboard .key-symbol-svg{width:calc(20px*var(--kb-scale,1))!important;height:calc(20px*var(--kb-scale,1))!important;max-width:calc(20px*var(--kb-scale,1))!important;max-height:calc(20px*var(--kb-scale,1))!important;}
#keyboard .memory-screen{flex:0 0 auto!important;height:auto!important;max-height:none!important;transform:none!important;font-size:calc(clamp(12px,3.2vw,16px)*var(--kb-scale,1))!important;margin-top:calc(3px*var(--kb-scale,1))!important;padding:calc(3px*var(--kb-scale,1)) calc(5px*var(--kb-scale,1))!important;border-radius:calc(4px*var(--kb-scale,1))!important;}
#modalBack:has(#modal.print-batch-modal){z-index:140!important;}
#profilePrintButton,#profilePreviewClose,.profile-preview-navigation{top:58px!important;}
#modal .modal-actions .print-batch-cancel{background:#dce2e6!important;color:#52616b!important;border-color:#c5cfd5!important;}
#modal .modal-actions .print-batch-cancel{display:inline-flex!important;align-items:center!important;gap:6px!important;}
#modal .modal-actions .print-batch-cancel svg{width:20px!important;height:20px!important;flex:0 0 20px!important;fill:none!important;stroke:#fff!important;stroke-width:2.4!important;stroke-linecap:round!important;stroke-linejoin:round!important;}'''
assert old_css in html, "Expected 2.8.35 CSS block not found; refusing broad replacement"
html = html.replace(old_css, new_css, 1)

gradle = re.sub(r"versionCode\\s+289\\b", "versionCode 291", gradle, count=1)
gradle = re.sub(r"versionName\\s+[\"']2\\.8\\.35[\"']", 'versionName "2.8.37"', gradle, count=1)
html = html.replace("VERSION='2.8.35'", "VERSION='2.8.37'", 1)
html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("2.8.37 keyboard patch applied")
