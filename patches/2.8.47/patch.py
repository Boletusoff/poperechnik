from pathlib import Path
from PIL import Image, ImageDraw
import re, sys
root=Path(sys.argv[1]); hp=root/'app/src/main/assets/www/index.html'; gp=root/'app/build.gradle'; jp=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
s=hp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8'); j=jp.read_text(encoding='utf-8')
assert "VERSION='2.8.46'" in s and re.search(r'versionCode\s+300\b',g) and 'versionName "2.8.46"' in g
def once(old,new):
 global s
 assert s.count(old)==1, f'expected exactly one occurrence: {old[:100]!r}'
 s=s.replace(old,new,1)
for x in ['<input id="profilePageNumber" class="profile-page-number" type="text" inputmode="numeric" pattern="[0-9]*" aria-label="Номер листа" value="1">','<input id="profilePageSlider" class="profile-page-slider" type="range" min="1" max="1" step="1" value="1" aria-label="Выбор листа">']: s=s.replace(x,'')
s=re.sub(r'/\* 2\.8\.46: page navigation field, discrete slider, and photo-view mode\. \*/.*?(?=</style>)','''/* 2.8.47: compact preview controls; no added page selector or slider. */
#profilePreview.controls-hidden #profilePrintButton,#profilePreview.controls-hidden #profilePreviewClose,#profilePreview.controls-hidden #profilePreviewNavigation,#profilePreview.controls-hidden .profile-preview-head{opacity:0!important;visibility:hidden!important;pointer-events:none!important;}
#profilePreview #profilePrintButton,#profilePreview #profilePreviewClose,#profilePreview #profilePreviewNavigation,#profilePreview .profile-preview-head{transition:opacity .14s ease,visibility .14s ease;}
''',s,count=1,flags=re.S)
old="function refreshProfileNavigation(){const rows=activeProfileRows(),pos=rows.indexOf(state.active.r);$('profilePrevBtn').hidden=pos<=0;$('profileNextBtn').hidden=pos<0||pos>=rows.length-1;const field=$('profilePageNumber'),slider=$('profilePageSlider');if(field&&document.activeElement!==field)field.value=String(pos+1);if(slider){slider.max=String(Math.max(1,rows.length));slider.value=String(pos+1);slider.disabled=rows.length<=1;}}"
once(old,"function refreshProfileNavigation(){const rows=activeProfileRows(),pos=rows.indexOf(state.active.r);$('profilePrevBtn').hidden=pos<=0;$('profileNextBtn').hidden=pos<0||pos>=rows.length-1;}")
a=s.find('function navigateProfileTo(number){')
if a>=0:
 b=s.find('\nfunction centerProfileDrawingInFrame()',a); assert b>a; s=s[:a]+s[b+1:]
s=re.sub(r"\$\('profilePageNumber'\)\.addEventListener\('keydown'.*?\$\('profilePageSlider'\)\.addEventListener\('input',e=>navigateProfileTo\(e\.target\.value\)\);",'',s,count=1)
s=s.replace("window.nativePreviewSwipe=(direction)=>{if(!$('profilePreview').classList.contains('open')||profilePreviewZoom>1.001)return;navigateProfile(direction<0?1:-1);};\n",'')
once("""function isCellInKeyboardZone(e){
 const vh=window.innerHeight||document.documentElement.clientHeight||800;
 // Keep the tap-zone boundary at the keyboard's full (100%) height,
 // regardless of the currently selected visual keyboard scale.
 const top=vh-keyboardBaseSize()-syncKeyboardLift();
 return Number.isFinite(top)&&e.clientY>=top;
}""","""function isCellInKeyboardZone(e){
 const vh=window.innerHeight||document.documentElement.clientHeight||800;
 const kb=$('keyboard');
 const top=kb&&kb.classList.contains('open')?kb.getBoundingClientRect().top:vh-keyboardBaseSize()*keyboardScale-syncKeyboardLift();
 return Number.isFinite(top)&&e.clientY>=top;
}""")
once("function showModal(html,options={}){$('modal').innerHTML=html;","function showModal(html,options={}){if($('profilePreview')?.classList.contains('open')&&window.AndroidGestures)AndroidGestures.setPreviewOpen(false);$('modal').innerHTML=html;")
once("function closeModal(){anchoredModalCell=null;","function closeModal(){if($('profilePreview')?.classList.contains('open')&&window.AndroidGestures)AndroidGestures.setPreviewOpen(true);anchoredModalCell=null;")
css='''
/* 2.8.47 batch-list scrolling and equal toolbar keys. */
#modal.print-batch-modal{height:min(84dvh,760px)!important;max-height:84dvh!important;min-height:180px!important;overflow:hidden!important;}
#modal.print-batch-modal h3,#modal.print-batch-modal .print-batch-intro,#modal.print-batch-modal .print-batch-tools,#modal.print-batch-modal .modal-actions{flex:0 0 auto!important;}
#modal.print-batch-modal .print-batch-list{display:block!important;flex:1 1 auto!important;min-height:0!important;height:auto!important;max-height:none!important;overflow-y:auto!important;overflow-x:hidden!important;overscroll-behavior:contain!important;-webkit-overflow-scrolling:touch!important;touch-action:pan-y!important;}
#modalBack:has(#modal.print-batch-modal){touch-action:pan-y!important;}
#topbar{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;gap:5px!important;align-items:center!important;padding-left:9px!important;padding-right:9px!important;}
#topbar>.tool,#topbar>.export-menu-wrap{width:100%!important;min-width:0!important;max-width:none!important;flex:1 1 0!important;margin:0!important;}
#topbar>.tool{height:42px!important;min-height:42px!important;}
#topbar>.export-menu-wrap{display:flex!important;align-items:stretch!important;}
#topbar>.export-menu-wrap>#exportMenuToggle{width:100%!important;min-width:0!important;max-width:none!important;height:42px!important;min-height:42px!important;flex:1 1 0!important;}
#topbar>.tool.pin-tool{position:static!important;right:auto!important;top:auto!important;}
'''
s=s.replace('</style>',css+'\n</style>',1)
old="const ordered=rowIndexes.map(r=>({r,station:parseStation(get(r,0))})).sort((a,b)=>{if(Number.isFinite(a.station)&&Number.isFinite(b.station))return a.station-b.station;if(Number.isFinite(a.station))return -1;if(Number.isFinite(b.station))return 1;return a.r-b.r;});const pages=[];"
new="const ordered=rowIndexes.map(r=>({r,station:parseStation(get(r,0))})).sort((a,b)=>{if(Number.isFinite(a.station)&&Number.isFinite(b.station))return a.station-b.station;if(Number.isFinite(a.station))return -1;if(Number.isFinite(b.station))return 1;return a.r-b.r;});try{localStorage.setItem('poperechnik.lastBatchPrintOrder.v1',JSON.stringify({savedAt:Date.now(),rows:ordered.map((x,i)=>({row:x.r,station:Number.isFinite(x.station)?x.station:null,page:i+1}))}));}catch(_){}const pages=[];"
once(old,new)
s=s.replace("let out=txt(600,titleY,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,700);","let out=txt(axisX,titleY,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,700);")
s=s.replace("out+=txt(600,Math.min(585,overallY),'S поперечника = '+n2(total)+' м²',BASE*1.25,0,700);","out+=txt(axisX,Math.min(585,overallY),'S поперечника = '+n2(total)+' м²',BASE*1.25,0,700);")
once("function centerProfileDrawingInFrame(){const group=$('profilePreviewSvg').querySelector('#profile-drawing-group');if(!group)return;try{const b=group.getBBox();if(!b||!Number.isFinite(b.x)||!Number.isFinite(b.y)||b.width<=0||b.height<=0)return;const dx=630.4-(b.x+b.width/2),dy=424.26-(b.y+b.height/2);group.setAttribute('transform','translate('+dx.toFixed(3)+' '+dy.toFixed(3)+')');}catch(e){}}","function centerDrawingInFrame(svg){const group=svg?.querySelector('#profile-drawing-group');if(!group)return;try{const b=group.getBBox();if(!b||!Number.isFinite(b.x)||!Number.isFinite(b.y)||b.width<=0||b.height<=0)return;const frameLeft=20*1200/297,frameRight=1200-5*1200/297,frameTop=5*1200/297,frameBottom=848.53-5*1200/297,dx=(frameLeft+frameRight)/2-(b.x+b.width/2),dy=(frameTop+frameBottom)/2-(b.y+b.height/2);group.setAttribute('transform','translate('+dx.toFixed(3)+' '+dy.toFixed(3)+')');}catch(e){}}\nfunction centerProfileDrawingInFrame(){centerDrawingInFrame($('profilePreviewSvg'));}")
once("svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=drawingFrameAndStampSvg()+'<g id=\"profile-drawing-group\" transform=\"translate(30.3 0)\">'+out+'</g>'; $('profileArea').textContent='';".replace("; $('profileArea'",";$('profileArea'"),"svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=drawingFrameAndStampSvg()+'<g id=\"profile-drawing-group\">'+out+'</g>';centerDrawingInFrame(svg);$('profileArea').textContent='';")
oldj='''                scaleDetector.onTouchEvent(e);boolean used=gestureActive;
                if(a==MotionEvent.ACTION_UP&&used&&e.getPointerCount()==1){float dx=e.getX()-downX,dy=e.getY()-downY;if(Math.abs(dx)>touchSlop*3&&Math.abs(dx)>Math.abs(dy)*1.35f){evaluateJavascript("window.nativePreviewSwipe&&window.nativePreviewSwipe("+(dx<0?-1:1)+");",null);}}
                gestureActive=false;cancelledWebTouch=false;'''
newj='''                scaleDetector.onTouchEvent(e);boolean used=gestureActive;
                gestureActive=false;cancelledWebTouch=false;'''
assert oldj in j; j=j.replace(oldj,newj,1)
header=root/'app/src/main/assets/www/header-poperechnik-silver.png'; orig=Image.open(header).convert('RGBA')
# Preserve a clean alpha mask of the original title before the temporary 2.8.47 banner is composed.
mask=Image.new('L',orig.size,0); source=orig.load(); target=mask.load()
for yy in range(110,290):
 for xx in range(140,1160):
  rr,gg,bb,aa=source[xx,yy]
  if aa>0 and 165<=rr<=245 and 3<=gg-rr<=9 and 5<=bb-gg<=12: target[xx,yy]=255
mask.save(root/'app/src/main/assets/www/header-title-mask.png',optimize=True)
word=orig.crop((149,97,1151,280)); W,H=2040,360
banner=Image.new('RGBA',(W,H),(8,35,65,255)); px=banner.load()
for y in range(H):
 t=y/(H-1); col=(7+int(4*t),31+int(12*t),58+int(17*t),255)
 for x in range(W): px[x,y]=col
d=ImageDraw.Draw(banner,'RGBA')
for x in range(0,W+1,24): d.line((x,0,x,H),fill=(110,174,214,44 if x%120==0 else 20),width=1)
for y in range(0,H+1,24): d.line((0,y,W,y),fill=(110,174,214,44 if y%120==0 else 20),width=1)
banner.alpha_composite(word,((W-word.width)//2,97)); banner.save(header,optimize=True)
once('<header id="appHeader" role="button" aria-label="Открыть панель команд" aria-expanded="false"><img src="header-poperechnik-silver.png" alt="Поперечник — инженерные расчёты" draggable="false"></header>','<header id="appHeader" role="button" aria-label="Открыть панель команд" aria-expanded="false"><img src="header-poperechnik-silver.png" alt="Поперечник" draggable="false"><span id="appHeaderCredit">by Boletusoff</span></header>')
credit='''
header#appHeader{position:relative!important;}
#appHeaderCredit{position:absolute;left:47%;top:74%;width:24%;height:22%;display:flex;align-items:center;justify-content:flex-start;overflow:visible;color:#e4edf5;font-family:"Sahajo Script",cursive;font-size:clamp(7px,2vw,14px);font-weight:400;line-height:1;white-space:nowrap;text-shadow:0 1px 2px #001b35;pointer-events:none;}
'''
s=s.replace('</style>',credit+'\n</style>',1)
s=s.replace("VERSION='2.8.46'","VERSION='2.8.47'",1); g=re.sub(r'versionCode\s+300\b','versionCode 301',g,count=1); g=g.replace('versionName "2.8.46"','versionName "2.8.47"',1)
hp.write_text(s,encoding='utf-8'); gp.write_text(g,encoding='utf-8'); jp.write_text(j,encoding='utf-8')
assert "VERSION='2.8.47'" in s and 'versionName "2.8.47"' in g and re.search(r'versionCode\s+301\b',g)
assert all(x not in s for x in ('profilePageSlider','profilePageNumber','nativePreviewSwipe'))
print('2.8.47 patch applied')
