from pathlib import Path
import re,sys
root=Path(sys.argv[1]); html=root/'app/src/main/assets/www/index.html'; gradle=root/'app/build.gradle'; java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
s=html.read_text(encoding='utf-8'); g=gradle.read_text(encoding='utf-8'); j=java.read_text(encoding='utf-8')
assert "VERSION='2.8.45'" in s and re.search(r'versionCode\s+299\b',g) and 'versionName "2.8.45"' in g
old='<div class="profile-preview-navigation" aria-label="Переключение поперечников"><button id="profilePrevBtn" type="button" aria-label="Предыдущий поперечник">‹</button><button id="profileNextBtn" type="button" aria-label="Следующий поперечник">›</button></div>'
new='<div class="profile-preview-navigation" id="profilePreviewNavigation" aria-label="Переключение поперечников"><button id="profilePrevBtn" type="button" aria-label="Предыдущий поперечник">‹</button><input id="profilePageNumber" class="profile-page-number" type="text" inputmode="numeric" pattern="[0-9]*" aria-label="Номер листа" value="1"><button id="profileNextBtn" type="button" aria-label="Следующий поперечник">›</button><input id="profilePageSlider" class="profile-page-slider" type="range" min="1" max="1" step="1" value="1" aria-label="Выбор листа"></div>'
assert s.count(old)==1;s=s.replace(old,new,1)
style='''\n/* 2.8.46: page navigation field, discrete slider, and photo-view mode. */
.profile-preview-navigation{height:66px!important;display:grid!important;grid-template-columns:42px 42px 42px;grid-template-rows:42px 16px;column-gap:8px!important;row-gap:3px!important;align-items:center!important;justify-items:center!important;}
.profile-preview-navigation #profilePageNumber{grid-column:2;grid-row:1;box-sizing:border-box!important;width:42px!important;height:42px!important;min-width:42px!important;border:1px solid #87939c!important;border-radius:4px!important;background:#fff!important;color:#172b3a!important;text-align:center!important;font-size:17px!important;font-weight:700!important;padding:0!important;}
.profile-preview-navigation #profilePageSlider{grid-column:1/4;grid-row:2;width:100%!important;height:16px!important;margin:0!important;accent-color:#245a82;touch-action:pan-x!important;}
.profile-preview-navigation #profilePrevBtn{grid-column:1;grid-row:1}.profile-preview-navigation #profileNextBtn{grid-column:3;grid-row:1}
#profilePreview.controls-hidden #profilePrintButton,#profilePreview.controls-hidden #profilePreviewClose,#profilePreview.controls-hidden #profilePreviewNavigation,#profilePreview.controls-hidden .profile-preview-head{opacity:0!important;visibility:hidden!important;pointer-events:none!important;}
#profilePreview #profilePrintButton,#profilePreview #profilePreviewClose,#profilePreview #profilePreviewNavigation,#profilePreview .profile-preview-head{transition:opacity .14s ease,visibility .14s ease;}
'''
s=s.replace('</style>',style+'\n</style>',1)
old="function refreshProfileNavigation(){const rows=activeProfileRows(),pos=rows.indexOf(state.active.r);$('profilePrevBtn').hidden=pos<=0;$('profileNextBtn').hidden=pos<0||pos>=rows.length-1;}"
new="""function refreshProfileNavigation(){const rows=activeProfileRows(),pos=rows.indexOf(state.active.r);$('profilePrevBtn').hidden=pos<=0;$('profileNextBtn').hidden=pos<0||pos>=rows.length-1;const field=$('profilePageNumber'),slider=$('profilePageSlider');if(field&&document.activeElement!==field)field.value=String(pos+1);if(slider){slider.max=String(Math.max(1,rows.length));slider.value=String(pos+1);slider.disabled=rows.length<=1;}}"""
assert s.count(old)==1;s=s.replace(old,new,1)
insert="""function navigateProfileTo(number){const rows=activeProfileRows();if(!rows.length)return;const n=Number(String(number).trim());if(!Number.isInteger(n)||n<1||n>rows.length){toast('Укажи номер листа от 1 до '+rows.length+'.');refreshProfileNavigation();return;}const target=rows[n-1];state.active={r:target,c:state.active.c};state.range={r0:target,r1:target,c0:state.active.c,c1:state.active.c};profileSheetMeta={number:n,total:rows.length};render();updateProfile();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;centerProfileDrawingInFrame();refreshProfileNavigation();}
function centerProfileDrawingInFrame(){const group=$('profilePreviewSvg').querySelector('#profile-drawing-group');if(!group)return;try{const b=group.getBBox();if(!b||!Number.isFinite(b.x)||!Number.isFinite(b.y)||b.width<=0||b.height<=0)return;const dx=630.4-(b.x+b.width/2),dy=424.26-(b.y+b.height/2);group.setAttribute('transform','translate('+dx.toFixed(3)+' '+dy.toFixed(3)+')');}catch(e){}}
"""
assert s.count('function openProfilePreview(){')==1;s=s.replace('function openProfilePreview(){',insert+'function openProfilePreview(){',1)
s=s.replace("$('profilePreviewSvg').innerHTML=$('profile').innerHTML;refreshProfileNavigation();}","$('profilePreviewSvg').innerHTML=$('profile').innerHTML;centerProfileDrawingInFrame();refreshProfileNavigation();}",1)
s=s.replace("$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox','0 0 1200 848.53');","$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox','0 0 1200 848.53');centerProfileDrawingInFrame();",1)
needle="$('profilePrevBtn').addEventListener('click',()=>navigateProfile(-1));$('profileNextBtn').addEventListener('click',()=>navigateProfile(1));"
assert s.count(needle)==1
s=s.replace(needle,needle+"\n$('profilePageNumber').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();navigateProfileTo($('profilePageNumber').value);$('profilePageNumber').blur();}});$('profilePageNumber').addEventListener('change',()=>navigateProfileTo($('profilePageNumber').value));$('profilePageSlider').addEventListener('input',e=>navigateProfileTo(e.target.value));",1)
anchor="$('profilePreviewClose').addEventListener('click',closeProfilePreview);"
assert s.count(anchor)==1
s=s.replace(anchor,anchor+"\n$('profilePreview').addEventListener('click',e=>{if(!e.target.closest('button,input,.profile-preview-navigation,.profile-preview-head'))$('profilePreview').classList.toggle('controls-hidden');});",1)
s=s.replace("window.nativePreviewPan=(dx,dy)=>{","window.nativePreviewSwipe=(direction)=>{if(!$('profilePreview').classList.contains('open')||profilePreviewZoom>1.001)return;navigateProfile(direction<0?1:-1);};\nwindow.nativePreviewPan=(dx,dy)=>{",1)
oldj='''            if(a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_CANCEL){
                scaleDetector.onTouchEvent(e);boolean used=gestureActive;gestureActive=false;cancelledWebTouch=false;
                return used||super.dispatchTouchEvent(e);
            }'''
newj='''            if(a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_CANCEL){
                scaleDetector.onTouchEvent(e);boolean used=gestureActive;
                if(a==MotionEvent.ACTION_UP&&used&&e.getPointerCount()==1){float dx=e.getX()-downX,dy=e.getY()-downY;if(Math.abs(dx)>touchSlop*3&&Math.abs(dx)>Math.abs(dy)*1.35f){evaluateJavascript("window.nativePreviewSwipe&&window.nativePreviewSwipe("+(dx<0?-1:1)+");",null);}}
                gestureActive=false;cancelledWebTouch=false;
                return used||super.dispatchTouchEvent(e);
            }'''
if j.count(oldj)==1:j=j.replace(oldj,newj,1)
elif newj not in j:raise Exception('native touch block missing')
s=s.replace("VERSION='2.8.45'","VERSION='2.8.46'",1);g=re.sub(r'versionCode\s+299\b','versionCode 300',g,count=1);g=g.replace('versionName "2.8.45"','versionName "2.8.46"',1)
html.write_text(s,encoding='utf-8');gradle.write_text(g,encoding='utf-8');java.write_text(j,encoding='utf-8')
assert "VERSION='2.8.46'" in s and 'versionName "2.8.46"' in g and re.search(r'versionCode\s+300\b',g)
print('2.8.46 patch applied')
