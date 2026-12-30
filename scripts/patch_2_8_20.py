from pathlib import Path
import sys
root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
s=hp.read_text(encoding='utf-8')
start=s.find('let profilePreviewZoom=1')
end=s.find("$('contextMenu').addEventListener('click'", start)
if start < 0 or end < 0 or s.count('let profilePreviewZoom=1') != 1:
    raise SystemExit('2.8.19 preview block markers are not unique')
js=r"""let profilePreviewZoom=1,profilePreviewBaseWidth=0,profilePreviewBaseHeight=0;
let profilePointerMap=new Map(),profileGestureMode='idle';
let profilePanStartX=0,profilePanStartY=0,profilePanScrollX=0,profilePanScrollY=0;
let profilePinchStartDistance=0,profilePinchStartZoom=1,profilePinchAnchorX=0,profilePinchAnchorY=0,profilePinchLocalX=0,profilePinchLocalY=0;
function profilePreviewElements(){return {body:$('profilePreview').querySelector('.profile-preview-body'),stage:$('profilePreviewStage'),sheet:$('profilePreviewSheet')};}
function profilePreviewBaseSize(){const {body}=profilePreviewElements();const w=Math.max(160,body.clientWidth-16),h=Math.max(120,body.clientHeight-16);return {width:Math.min(w,h*297/210),height:Math.min(w,h*297/210)*210/297};}
function applyProfilePreviewZoom(){const {body,stage,sheet}=profilePreviewElements();if(!profilePreviewBaseWidth){const b=profilePreviewBaseSize();profilePreviewBaseWidth=b.width;profilePreviewBaseHeight=b.height;}const width=profilePreviewBaseWidth*profilePreviewZoom,height=profilePreviewBaseHeight*profilePreviewZoom;stage.style.width=Math.max(body.clientWidth-16,width)+'px';stage.style.height=Math.max(body.clientHeight-16,height)+'px';sheet.style.width=width+'px';sheet.style.height=height+'px';}
function profilePointerPair(){return Array.from(profilePointerMap.values()).slice(0,2);}
function profilePointerDistance(pair){return Math.hypot(pair[0].x-pair[1].x,pair[0].y-pair[1].y);}
function profilePointerMidpoint(pair){return {x:(pair[0].x+pair[1].x)/2,y:(pair[0].y+pair[1].y)/2};}
function profileBeginPan(p){const {body}=profilePreviewElements();profileGestureMode='pan';profilePanStartX=p.x;profilePanStartY=p.y;profilePanScrollX=body.scrollLeft;profilePanScrollY=body.scrollTop;}
function profileBeginPinch(){const pair=profilePointerPair();if(pair.length!==2)return;const {body,stage,sheet}=profilePreviewElements(),mid=profilePointerMidpoint(pair),br=body.getBoundingClientRect(),sh=sheet.getBoundingClientRect(),cs=getComputedStyle(body),padL=parseFloat(cs.paddingLeft)||0,padT=parseFloat(cs.paddingTop)||0;profileGestureMode='pinch';profilePinchStartDistance=Math.max(1,profilePointerDistance(pair));profilePinchStartZoom=profilePreviewZoom;profilePinchLocalX=mid.x-br.left-body.clientLeft-padL;profilePinchLocalY=mid.y-br.top-body.clientTop-padT;profilePinchAnchorX=Math.max(0,Math.min(profilePreviewBaseWidth,(mid.x-sh.left)/Math.max(1,sh.width)*profilePreviewBaseWidth));profilePinchAnchorY=Math.max(0,Math.min(profilePreviewBaseHeight,(mid.y-sh.top)/Math.max(1,sh.height)*profilePreviewBaseHeight));}
function openProfilePreview(){updateProfile();$('profilePreviewTitle').textContent='Поперечник';$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox','0 0 1200 848.53');$('profilePreviewArea').textContent='';profilePreviewZoom=1;profilePreviewBaseWidth=0;profilePreviewBaseHeight=0;profilePointerMap.clear();profileGestureMode='idle';$('profilePreview').classList.add('open');hideKeyboard();requestAnimationFrame(()=>{applyProfilePreviewZoom();const b=profilePreviewElements().body;b.scrollLeft=0;b.scrollTop=0;});}
function closeProfilePreview(){$('profilePreview').classList.remove('open');profilePreviewZoom=1;profilePreviewBaseWidth=0;profilePreviewBaseHeight=0;profilePointerMap.clear();profileGestureMode='idle';const {stage,sheet}=profilePreviewElements();stage.style.width='';stage.style.height='';sheet.style.width='';sheet.style.height='';}
$('profilePreviewClose').addEventListener('click',closeProfilePreview);
const previewBody=profilePreviewElements().body;
previewBody.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!$('profilePreview').classList.contains('open'))return;e.preventDefault();profilePointerMap.set(e.pointerId,{x:e.clientX,y:e.clientY});try{previewBody.setPointerCapture(e.pointerId);}catch(_){}if(profilePointerMap.size>=2){profileBeginPinch();}else{profileBeginPan({x:e.clientX,y:e.clientY});}},{passive:false});
previewBody.addEventListener('pointermove',e=>{if(!profilePointerMap.has(e.pointerId))return;e.preventDefault();profilePointerMap.set(e.pointerId,{x:e.clientX,y:e.clientY});const {body,stage,sheet}=profilePreviewElements();if(profileGestureMode==='pinch'&&profilePointerMap.size>=2){const pair=profilePointerPair(),distance=profilePointerDistance(pair),next=Math.max(1,Math.min(4,profilePinchStartZoom*distance/profilePinchStartDistance));if(Math.abs(next-profilePreviewZoom)<0.002)return;profilePreviewZoom=next;applyProfilePreviewZoom();const offsetX=Math.max(0,(stage.clientWidth-sheet.offsetWidth)/2),offsetY=Math.max(0,(stage.clientHeight-sheet.offsetHeight)/2);body.scrollLeft=Math.max(0,Math.min(body.scrollWidth-body.clientWidth,offsetX+profilePinchAnchorX*(next/profilePinchStartZoom)-profilePinchLocalX));body.scrollTop=Math.max(0,Math.min(body.scrollHeight-body.clientHeight,offsetY+profilePinchAnchorY*(next/profilePinchStartZoom)-profilePinchLocalY));}else if(profileGestureMode==='pan'&&profilePointerMap.size===1){body.scrollLeft=Math.max(0,Math.min(body.scrollWidth-body.clientWidth,profilePanScrollX-(e.clientX-profilePanStartX)));body.scrollTop=Math.max(0,Math.min(body.scrollHeight-body.clientHeight,profilePanScrollY-(e.clientY-profilePanStartY)));}},{passive:false});
function profileEndPointer(e){if(profilePointerMap.has(e.pointerId))profilePointerMap.delete(e.pointerId);if(profilePointerMap.size>=2){profileBeginPinch();}else if(profilePointerMap.size===1){const p=profilePointerMap.values().next().value;profileBeginPan(p);}else{profileGestureMode='idle';profilePinchStartDistance=0;}}
previewBody.addEventListener('pointerup',profileEndPointer,{passive:true});previewBody.addEventListener('pointercancel',profileEndPointer,{passive:true});previewBody.addEventListener('lostpointercapture',profileEndPointer,{passive:true});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('profilePreview').classList.contains('open'))closeProfilePreview();});"""
s=s[:start]+js+'\n'+s[end:]
css="""
/* 2.8.20: native touch gestures are routed to Pointer Events */
.profile-preview-body,.profile-preview-stage,.profile-preview-sheet,.profile-preview-sheet svg{touch-action:none!important;-webkit-user-select:none!important;user-select:none!important;}
.profile-preview-body{overscroll-behavior:none!important;}
"""
if s.count('</head>') != 1:
    raise SystemExit('head close mismatch')
s=s.replace('</head>','<style>'+css+'</style></head>',1)
if s.count("VERSION='2.8.19'") != 1:
    raise SystemExit('expected 2.8.19 app version marker')
s=s.replace("VERSION='2.8.19'","VERSION='2.8.20'",1)
hp.write_text(s,encoding='utf-8')
gp=root/'app/build.gradle'
g=gp.read_text(encoding='utf-8')
if g.count('versionCode 273') != 1 or g.count('versionName "2.8.19"') != 1:
    raise SystemExit('Gradle baseline mismatch')
gp.write_text(g.replace('versionCode 273','versionCode 274',1).replace('versionName "2.8.19"','versionName "2.8.20"',1),encoding='utf-8')
print('Applied 2.8.20 Pointer Events preview patch.')
