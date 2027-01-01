from pathlib import Path
from PIL import Image, ImageFilter
import re, sys
root=Path(sys.argv[1])
hp=root/"app/src/main/assets/www/index.html"
s=hp.read_text(encoding="utf-8")
def once(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f"{label}: expected one match, got {n}")
 s=s.replace(old,new,1)
once('<button class="sign" data-key="op-mul">×</button>','<button class="sign" data-key="op-mul" aria-label="Умножение"><svg class="key-symbol-svg" viewBox="0 0 48 48" aria-hidden="true"><path d="M12 12L36 36M36 12L12 36"/></svg></button>',"multiply")
once('<button class="sign" data-key="op-div">÷</button>','<button class="sign" data-key="op-div" aria-label="Деление"><svg class="key-symbol-svg" viewBox="0 0 48 48" aria-hidden="true"><path d="M10 24H38"/><circle cx="24" cy="10" r="3"/><circle cx="24" cy="38" r="3"/></svg></button>',"divide")
once('<button data-key="fn-abs">|X|</button>','<button data-key="fn-abs" aria-label="Модуль X"><svg class="key-abs-svg" viewBox="0 0 72 42" aria-hidden="true"><path d="M7 5V37M65 5V37"/><text x="36" y="30" text-anchor="middle">X</text></svg></button>',"absolute")
once('<button class="profile-preview-close" id="profilePreviewClose" type="button" aria-label="Закрыть">×</button>','<button class="profile-preview-close" id="profilePreviewClose" type="button" aria-label="Закрыть"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5L19 19M19 5L5 19"/></svg></button>',"profile close")
old='<button class="tool export-tool" id="importFile" type="button">Импорт</button><div class="export-menu-wrap"><button class="tool export-tool" id="exportMenuToggle" type="button" aria-expanded="false">Экспорт ▾</button><div class="export-menu" id="exportMenu" hidden><button type="button" id="exportExcel">Excel</button><button type="button" id="exportPdf">PDF</button></div></div>'
new='''<button class="tool export-tool import-tool" id="importFile" type="button" aria-label="Импорт" title="Импорт"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></svg></button><div class="export-menu-wrap"><button class="tool export-tool export-tool-main" id="exportMenuToggle" type="button" aria-label="Экспорт" title="Экспорт" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21V9m-5 5 5-5 5 5M4 7V3h16v4"/></svg></button><div class="export-menu" id="exportMenu" hidden><button type="button" id="exportExcel"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/></svg><span>Excel</span></button><i class="export-menu-divider" aria-hidden="true"></i><button type="button" id="exportPdf"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h9l5 5v15H6zM15 2v6h5M9 14h7M9 17h7"/></svg><span>PDF</span></button></div></div>'''
once(old,new,"toolbar")
once("input.style.setProperty('line-height','1','important');","input.style.setProperty('line-height','1','important');const baseFont=Math.max(7,13*px/28);const fontPx=td.classList.contains('numeric-cell')?baseFont*1.5:baseFont;input.style.setProperty('font-size',fontPx.toFixed(2)+'px','important');","font scaling")
s=s.replace("c.computed?'computed-col':'editable-col'} ${['X','Y'].includes(c.excelCol)?'pair-computed':''}","c.computed?'computed-col':'editable-col'} ${c.type==='number'?'numeric-cell':''} ${['X','Y'].includes(c.excelCol)?'pair-computed':''}")
a=s.index("function openFormattingMenu(){"); b=s.index("\nlet anchoredModalCell=null;",a)
s=s[:a]+r'''function openFormattingMenu(){const currentPx=Number(state.rows[0]?._height)||28,currentStep=rowHeightStep(currentPx),progress=((currentStep-1)/29*100).toFixed(1);showModal('<h3>Форматирование</h3><label for="rowHeightSlider">Высота строки</label><div class="row-height-values"><span>1</span><output id="rowHeightValue">'+currentStep+'</output><span>30</span></div><input id="rowHeightSlider" class="row-height-slider" type="range" min="1" max="30" step="1" value="'+currentStep+'" aria-label="Высота строки"><div class="row-height-ramp"><span id="rowHeightRampFill" style="width:'+progress+'%"></span></div><label>Цвет шапки таблицы</label><div class="color-picker-row"><input id="fmtHeaderColor" type="color" value="'+formatting.headerColor+'"><button type="button" class="tool" id="fmtHeaderDefault">По умолчанию</button></div><label>Цвет линейки номеров строк</label><div class="color-picker-row"><input id="fmtRowColor" type="color" value="'+formatting.rowNumberColor+'"><button type="button" class="tool" id="fmtRowDefault">По умолчанию</button></div><div class="modal-actions"><button class="tool" data-cancel>Отмена</button><button class="tool primary" id="applyFormatting">Применить</button></div>',{anchor:$('selectAllCorner')});const slider=$('rowHeightSlider'),value=$('rowHeightValue'),ramp=$('rowHeightRampFill');slider.addEventListener('input',()=>{value.textContent=slider.value;ramp.style.width=(((Number(slider.value)-1)/29)*100).toFixed(1)+'%';});$('fmtHeaderDefault').onclick=()=>{$('fmtHeaderColor').value=FORMAT_DEFAULTS.headerColor;};$('fmtRowDefault').onclick=()=>{$('fmtRowColor').value=FORMAT_DEFAULTS.rowNumberColor;};$('applyFormatting').onclick=()=>{const step=Math.max(1,Math.min(30,Math.round(Number(slider.value)||1))),px=rowHeightPx(step);snapshot();state.rows.forEach(row=>{if(row)row._height=px;});formatting.headerColor=validColor($('fmtHeaderColor').value,FORMAT_DEFAULTS.headerColor);formatting.rowNumberColor=validColor($('fmtRowColor').value,FORMAT_DEFAULTS.rowNumberColor);saveFormatting();closeModal();render();const saved=save();toast(saved?'Высота строки применена.':'Высота изменена, но сохранить её не удалось.');};}'''+s[b:]
oldpin="function applyToolbarPin(){toolbar.classList.toggle('pinned',toolbarPinned);pinButton.setAttribute('aria-pressed',String(toolbarPinned));pinButton.setAttribute('aria-label',toolbarPinned?'Открепить панель':'Закрепить панель');pinButton.title=toolbarPinned?'Открепить панель':'Закрепить панель';if(toolbarPinned)toggleToolbar(true);}"
newpin="function applyToolbarPin(){toolbar.classList.toggle('pinned',toolbarPinned);pinButton.setAttribute('aria-pressed',String(toolbarPinned));pinButton.setAttribute('aria-label',toolbarPinned?'Открепить панель':'Закрепить панель');pinButton.title=toolbarPinned?'Открепить панель':'Закрепить панель';pinButton.innerHTML=toolbarPinned?'<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M12 3.2c4.85 0 8.8 3.95 8.8 8.8s-3.95 8.8-8.8 8.8-8.8-3.95-8.8-8.8 3.95-8.8 8.8-8.8Z\"/><circle cx=\"12\" cy=\"12\" r=\"3.1\"/></svg>':'<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path d=\"M8 3h8l-1 6 3 3v2H6v-2l3-3zM12 14v7\"/></svg>';if(toolbarPinned)toggleToolbar(true);}"
once(oldpin,newpin,"pin icon")
once("const r=btn.getBoundingClientRect(),w=52,h=m.offsetHeight||92;","const r=btn.getBoundingClientRect(),w=164,h=m.offsetHeight||86;","popup size")
oldtouch="""let activeTouchPointers=new Set(),touchSelectionBefore=null;
document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!e.target.closest?.('#gridBody'))return;if(activeTouchPointers.size===0)touchSelectionBefore={active:{...state.active},range:{...state.range}};activeTouchPointers.add(e.pointerId);if(activeTouchPointers.size>=2){e.preventDefault();e.stopImmediatePropagation();hideKeyboard();clearTimeout(longPressTimer);longPressTimer=null;dragging=false;if(touchSelectionBefore){state.active={...touchSelectionBefore.active};state.range={...touchSelectionBefore.range};paintSelection();}}},{capture:true,passive:false});
const releaseTouchPointer=e=>{if(e.pointerType==='touch'){activeTouchPointers.delete(e.pointerId);if(activeTouchPointers.size===0)touchSelectionBefore=null;}};"""
newtouch="""let activeTouchPointers=new Set(),touchSelectionBefore=null,activeTouchPoints=new Map(),threeFingerGesture=null;
function applyThreeFingerHeight(step){const px=rowHeightPx(step);state.rows.forEach(row=>{if(row)row._height=px;});applyRowHeightLayout();const slider=$('rowHeightSlider'),value=$('rowHeightValue'),ramp=$('rowHeightRampFill');if(slider){slider.value=String(step);if(value)value.textContent=String(step);if(ramp)ramp.style.width=(((step-1)/29)*100).toFixed(1)+'%';}}
document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!e.target.closest?.('#gridBody'))return;if(activeTouchPointers.size===0)touchSelectionBefore={active:{...state.active},range:{...state.range}};activeTouchPointers.add(e.pointerId);activeTouchPoints.set(e.pointerId,{x:e.clientX,y:e.clientY});if(activeTouchPointers.size===3){snapshot();const ys=[...activeTouchPoints.values()].map(p=>p.y);const step=rowHeightStep(Number(state.rows[0]?._height)||28);threeFingerGesture={startY:ys.reduce((a,b)=>a+b,0)/ys.length,startStep:step,lastStep:step,changed:false};}if(activeTouchPointers.size>=2){e.preventDefault();e.stopImmediatePropagation();hideKeyboard();clearTimeout(longPressTimer);longPressTimer=null;dragging=false;if(touchSelectionBefore){state.active={...touchSelectionBefore.active};state.range={...touchSelectionBefore.range};paintSelection();}}},{capture:true,passive:false});
document.addEventListener('pointermove',e=>{if(e.pointerType!=='touch'||!activeTouchPointers.has(e.pointerId))return;activeTouchPoints.set(e.pointerId,{x:e.clientX,y:e.clientY});if(!threeFingerGesture||activeTouchPointers.size!==3)return;e.preventDefault();const ys=[...activeTouchPoints.values()].map(p=>p.y),avg=ys.reduce((a,b)=>a+b,0)/ys.length,delta=threeFingerGesture.startY-avg,step=Math.max(1,Math.min(30,threeFingerGesture.startStep+Math.round(delta/18)));if(step!==threeFingerGesture.lastStep){threeFingerGesture.lastStep=step;threeFingerGesture.changed=true;applyThreeFingerHeight(step);}},{capture:true,passive:false});
const releaseTouchPointer=e=>{if(e.pointerType==='touch'){if(threeFingerGesture&&threeFingerGesture.changed){save();toast('Масштаб таблицы изменён.');}activeTouchPointers.delete(e.pointerId);activeTouchPoints.delete(e.pointerId);if(activeTouchPointers.size===0){touchSelectionBefore=null;threeFingerGesture=null;}else if(activeTouchPointers.size<3)threeFingerGesture=null;}};"""
once(oldtouch,newtouch,"three finger handlers")
a=s.index(" $('confirmMatrixImport')?.addEventListener('click',()=>{"); b=s.index("\n}",a)
handler=r''' $('confirmMatrixImport')?.addEventListener('click',()=>{
  const stationCol=state.columns.findIndex(c=>c.type==='station');
  const imported=data.map(line=>{const row={};line.forEach((value,ci)=>{const c=targetMap[ci];if(c===undefined||c<0||state.columns[c]?.computed){if(String(value??'').trim()!=='')throw new Error('В файле есть данные за пределами распознаваемых столбцов.');return;}const col=state.columns[c];let v=String(value??'');if(col.type==='station')v=v.replace(/^ПК\\s*/i,'').trim();row[col.id]=v;});return row;});
  const existing=state.rows.filter(row=>state.columns.some(c=>!c.computed&&String(row?.[c.id]??'').trim()!==''));
  const stationKey=row=>{const v=row?.[state.columns[stationCol]?.id];const n=parseStation(v);return Number.isFinite(n)?String(n):'';};
  const staged=existing.map(row=>({...row}));
  const pending=[];let added=0,replaced=0,skipped=0;
  function sortAndFinish(){const keyed=staged.map((row,index)=>({row,index,key:stationKey(row)}));keyed.sort((a,b)=>{if(a.key&&b.key)return Number(a.key)-Number(b.key)||a.index-b.index;if(a.key)return -1;if(b.key)return 1;return a.index-b.index;});state.rows=keyed.map(x=>x.row);while(state.rows.length<16)state.rows.push({});refreshFormulaRows();state.manualVisibleRows=Math.max(state.manualVisibleRows||0,keyed.length);render();save();closeModal();toast('Импорт завершён. Добавлено: '+added+', заменено: '+replaced+', пропущено: '+skipped+'.');}
  function resolveNext(){while(pending.length){const item=pending.shift(),existingIndex=staged.findIndex(row=>stationKey(row)===item.key);if(existingIndex<0){staged.push(item.row);added++;continue;}showModal('<h3>Совпадающий пикетаж</h3><p>'+esc(item.station)+'</p><div class=\"modal-actions\"><button class=\"tool\" id=\"keepImportedStation\">Оставить</button><button class=\"tool primary\" id=\"replaceImportedStation\">Заменить</button></div>');$('keepImportedStation').onclick=()=>{skipped++;resolveNext();};$('replaceImportedStation').onclick=()=>{const old=staged[existingIndex];if(old&&old._height!==undefined)item.row._height=old._height;staged[existingIndex]=item.row;replaced++;resolveNext();};return;}sortAndFinish();}
  snapshot();for(const row of imported){const key=stationKey(row);if(key){const value=row[state.columns[stationCol].id];pending.push({row,key,station:'ПК '+value});}else{staged.push(row);added++;}}
  resolveNext();
 });'''
s=s[:a]+handler+s[b:]
s=s.replace("<p>Данные будут добавлены после существующих строк. Существующие значения не перезаписываются.</p>","<p>Данные будут объединены с существующими строками и отсортированы по пикетажу. При совпадении пикетажа потребуется выбрать действие.</p>")
s=s.replace("$('exportPdf').addEventListener('click',exportPdf);","")
once("$('exportExcel').addEventListener('click',()=>{$('exportMenu').hidden=true;$('exportMenuToggle').setAttribute('aria-expanded','false');exportExcel();});",
     "$('exportExcel').addEventListener('click',()=>{$('exportMenu').hidden=true;$('exportMenuToggle').setAttribute('aria-expanded','false');exportExcel();});$('exportPdf').addEventListener('click',()=>{$('exportMenu').hidden=true;$('exportMenuToggle').setAttribute('aria-expanded','false');exportPdf();});","pdf menu click")
css=r'''
<style id="poperechnik-2-8-33-ui">
#topbar .import-tool,#topbar .export-tool-main{display:flex!important;align-items:center!important;justify-content:center!important;padding:4px!important;border:0!important;color:#fff!important;}
#topbar .import-tool{background:#278F9B!important;}#topbar .export-tool-main{background:#B08D57!important;}
#topbar .import-tool svg,#topbar .export-tool-main svg{width:23px!important;height:23px!important;display:block;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}
.export-menu{position:fixed!important;z-index:300!important;display:flex!important;align-items:center!important;justify-content:center!important;gap:5px!important;width:164px!important;min-width:164px!important;padding:6px!important;background:#102b48!important;border:1px solid #54718c!important;border-radius:10px!important;box-shadow:0 6px 20px #0005!important;}
.export-menu[hidden]{display:none!important;}
.export-menu button{display:flex!important;flex:1 1 0!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:4px!important;width:70px!important;height:68px!important;min-width:0!important;padding:5px 3px!important;border:0!important;border-radius:7px!important;color:#fff!important;font:600 11px "GOST Type B",sans-serif!important;}
.export-menu button:active{filter:brightness(.82)!important;}#exportExcel{background:#278F9B!important;}#exportPdf{background:#C52D55!important;}
.export-menu button svg{display:block!important;width:29px!important;height:29px!important;fill:none!important;stroke:#fff!important;stroke-width:1.8!important;stroke-linecap:round!important;stroke-linejoin:round!important;}
.export-menu button span{display:block!important;color:#fff!important;line-height:1!important;}
.export-menu-divider{display:block!important;flex:0 0 1px!important;width:1px!important;height:52px!important;background:#8295a8!important;}
.key-symbol-svg{display:block!important;width:72%!important;height:72%!important;fill:none!important;stroke:currentColor!important;stroke-width:3.6!important;stroke-linecap:round!important;stroke-linejoin:round!important;}
.key-symbol-svg circle{fill:currentColor!important;stroke:none!important;}
.key-abs-svg{display:block!important;width:78%!important;height:76%!important;overflow:visible!important;}
.key-abs-svg path{fill:none!important;stroke:currentColor!important;stroke-width:2.4!important;}
.key-abs-svg text{fill:currentColor!important;font:700 27px Arial,sans-serif!important;}
#profilePreviewClose{display:flex!important;align-items:center!important;justify-content:center!important;}
#profilePreviewClose svg{width:25px!important;height:25px!important;display:block;fill:none;stroke:#fff;stroke-width:2.6;stroke-linecap:round;}
#pinToolbar svg{width:22px;height:22px;display:block;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}
#pinToolbar[aria-pressed="false"] svg{transform:rotate(45deg);transform-origin:center;}
#topbar .export-menu-wrap{width:32px!important;height:34px!important;display:flex!important;align-items:center!important;justify-content:center!important;}#topbar .export-menu-wrap>#exportMenuToggle{width:32px!important;min-width:32px!important;height:34px!important;padding:3px 2px!important;margin:0!important;}
.row-height-values{display:grid;grid-template-columns:24px minmax(0,1fr) 24px;align-items:center;gap:8px;margin:2px 0 4px;text-align:center;font-size:13px;font-weight:700;color:#526976;}
.row-height-values output{font-size:18px;color:#17384b;}
.row-height-slider{display:block!important;width:100%!important;height:24px!important;padding:0!important;margin:0!important;border:0!important;background:transparent!important;appearance:none;-webkit-appearance:none;accent-color:#278F9B;}.row-height-slider::-webkit-slider-runnable-track{height:5px;border-radius:4px;background:#d7e1e7;}.row-height-slider::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;margin-top:-6px;border:2px solid #fff;border-radius:50%;background:#278F9B;box-shadow:0 0 0 1px #278F9B;}
.row-height-ramp{height:9px;width:100%;margin:1px 0 12px;background:#e4ebef;clip-path:polygon(0 100%,100% 0,100% 100%);overflow:hidden;}
.row-height-ramp span{display:block;height:100%;background:#278F9B;clip-path:polygon(0 100%,100% 0,100% 100%);}
.grid td.numeric-cell input{font-size:1.5em!important;}
header#appHeader{background-color:#071F45!important;background-image:linear-gradient(rgba(94,151,202,.13) 1px,transparent 1px),linear-gradient(90deg,rgba(94,151,202,.13) 1px,transparent 1px),linear-gradient(rgba(94,151,202,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(94,151,202,.045) 1px,transparent 1px)!important;background-size:32px 32px,32px 32px,8px 8px,8px 8px!important;box-shadow:none!important;border:0!important;}
header#appHeader::after{display:none!important;content:none!important;}
header#appHeader img{transform:scale(.85)!important;transform-origin:center bottom!important;}
</style>
'''
once("</head>",css+"\n</head>","CSS")
s=s.replace("VERSION='2.8.32'","VERSION='2.8.33'",1)
hp.write_text(s,encoding="utf-8")

img_path=root/"app/src/main/assets/www/header-poperechnik-silver.png"
im=Image.open(img_path).convert("RGBA"); pix=im.load(); w,h=im.size
title=Image.new("L",(w,h),0)
for y in range(h):
 for x in range(min(1280,w)):
  r,g,b,a=pix[x,y]
  if a:title.putpixel((x,y),a)
eroded=title.filter(ImageFilter.MinFilter(3))
for y in range(h):
 for x in range(min(1280,w)):
  r,g,b,a=pix[x,y]
  if not a:continue
  t=y/max(1,h-1); base=int(226-34*t+9*(1-abs(t-.5)*2))
  edge=max(0,title.getpixel((x,y))-eroded.getpixel((x,y)))
  shade=max(92,min(244,base-int(edge*.34)))
  pix[x,y]=(shade,min(248,shade+5),min(255,shade+12),a)
for y in range(h):
 for x in range(1280,w):
  r,g,b,a=pix[x,y]
  if not a or (r>155 and g>125 and b<145):continue
  lum=int((r+g+b)/3);v=max(178,min(244,218+int(lum*.08)))
  pix[x,y]=(v,min(250,v+3),min(255,v+9),a)
im.save(img_path)

gp=root/"app/build.gradle";g=gp.read_text(encoding="utf-8")
g,n=re.subn(r"versionCode\s+286\b","versionCode 287",g,count=1)
if n!=1:raise SystemExit("versionCode 286 not found exactly once")
g,n=re.subn(r"versionName\s+['\"]2\.8\.32['\"]","versionName '2.8.33'",g,count=1)
if n!=1:raise SystemExit("versionName 2.8.32 not found exactly once")
gp.write_text(g,encoding="utf-8")
