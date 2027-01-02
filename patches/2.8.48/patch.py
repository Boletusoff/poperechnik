from pathlib import Path
import base64, re, sys
from PIL import Image, ImageDraw
root=Path(sys.argv[1]); hp=root/'app/src/main/assets/www/index.html'; gp=root/'app/build.gradle'; jp=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
s=hp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8'); j=jp.read_text(encoding='utf-8')
assert "VERSION='2.8.47'" in s and re.search(r'versionCode\\s+301\\b',g) and 'versionName "2.8.47"' in g
def once(old,new,label):
 global s
 assert s.count(old)==1, f'{label}: expected exactly one occurrence, got {s.count(old)}'
 s=s.replace(old,new,1)
old=""" const titleY=Math.max(28,geomTop-4.03*BASE);
 let out=txt(axisX,titleY,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,700);
 const axisX=sx(0),axisStart=titleY+1.35*BASE,axisEnd=Math.min(560,geomBottom+Math.max(3.2*BASE,Math.min(5*BASE,590-geomBottom-5*BASE))+1.6*BASE);"""
new=""" const titleY=Math.max(28,geomTop-4.03*BASE);
 const axisX=sx(0),axisStart=titleY+1.35*BASE,axisEnd=Math.min(560,geomBottom+Math.max(3.2*BASE,Math.min(5*BASE,590-geomBottom-5*BASE))+1.6*BASE);
 let out=txt(axisX,titleY,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,700);"""
once(old,new,'axisX declaration')
fn="""function isCellInKeyboardZone(e){
 const vh=window.innerHeight||document.documentElement.clientHeight||800;
 const kb=$('keyboard');
 const top=kb&&kb.classList.contains('open')?kb.getBoundingClientRect().top:vh-keyboardBaseSize()*keyboardScale-syncKeyboardLift();
 return Number.isFinite(top)&&e.clientY>=top;
}
"""
assert s.count(fn)==1
s=s.replace(fn,'',1)
branch=""" if(isCellInKeyboardZone(e)){
  lastCellTap=null;
  if(state.columns[c]?.computed){hideKeyboard();}
  else{activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}showKeyboard(el);}
  e.preventDefault();return;
 }
"""
assert s.count(branch)==1
s=s.replace(branch,'',1)
anchor="window.nativePreviewPan=(dx,dy)=>{"
assert s.count(anchor)==1
s=s.replace(anchor,"window.nativePreviewSwipe=(direction)=>{if(!$('profilePreview').classList.contains('open')||profilePreviewZoom>1.001)return;navigateProfile(direction<0?1:-1);};\\n"+anchor,1)
oldj="""            if(a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_CANCEL){
                scaleDetector.onTouchEvent(e);boolean used=gestureActive;
                gestureActive=false;cancelledWebTouch=false;
                return used||super.dispatchTouchEvent(e);
            }"""
newj="""            if(a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_CANCEL){
                scaleDetector.onTouchEvent(e);boolean used=gestureActive;
                if(a==MotionEvent.ACTION_UP&&used&&e.getPointerCount()==1){float dx=e.getX()-downX,dy=e.getY()-downY;if(Math.abs(dx)>touchSlop*3&&Math.abs(dx)>Math.abs(dy)*1.35f){evaluateJavascript("window.nativePreviewSwipe&&window.nativePreviewSwipe("+(dx<0?-1:1)+");",null);}}
                gestureActive=false;cancelledWebTouch=false;
                return used||super.dispatchTouchEvent(e);
            }"""
assert j.count(oldj)==1
j=j.replace(oldj,newj,1)
# Use the title mask saved by the preceding 2.8.47 patch, rather than the old flattened banner.
mask_path=root/'app/src/main/assets/www/header-title-mask.png'
assert mask_path.is_file(), 'missing preserved title mask'
mask=Image.open(mask_path).convert('RGBA'); W,H=2040,360
banner=Image.new('RGBA',(W,H),(8,39,68,255)); d=ImageDraw.Draw(banner,'RGBA')
for x in range(0,W+1,24): d.line((x,0,x,H),fill=(137,180,210,26 if x%120 else 42),width=1)
for y in range(0,H+1,24): d.line((0,y,W,y),fill=(137,180,210,26 if y%120 else 42),width=1)
alpha=mask.getchannel('A'); bbox=alpha.getbbox(); assert bbox
alpha=alpha.crop(bbox); white=Image.new('RGBA',alpha.size,(255,255,255,0)); white.putalpha(alpha)
banner.alpha_composite(white,((W-alpha.width)//2,bbox[1]))
banner.save(root/'app/src/main/assets/www/header-poperechnik-silver.png',optimize=True)
font_dir=root/'app/src/main/assets/www/fonts'; font_dir.mkdir(parents=True,exist_ok=True)
font_b64="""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"""
(font_dir/'SahajoScript_PERSONAL_USE_ONLY.woff2').write_bytes(base64.b64decode(font_b64))
oldcss='#appHeaderCredit{position:absolute;left:47%;top:74%;width:24%;height:22%;display:flex;align-items:center;justify-content:flex-start;overflow:visible;color:#e4edf5;font-family:"Sahajo Script",cursive;font-size:clamp(7px,2vw,14px);font-weight:400;line-height:1;white-space:nowrap;text-shadow:0 1px 2px #001b35;pointer-events:none;}'
newcss='''@font-face{font-family:"Sahajo Script";src:url("fonts/SahajoScript_PERSONAL_USE_ONLY.woff2") format("woff2");font-style:normal;font-weight:400;font-display:swap;}
#appHeader{background:#082744!important;box-shadow:none!important;}
#appHeaderCredit{position:absolute;left:46.4%;top:68%;width:28.1%;height:10%;display:flex;align-items:center;justify-content:flex-start;overflow:visible;color:#fff;font-family:"Sahajo Script",cursive;font-size:clamp(5px,1.55vw,10px);font-weight:400;line-height:1;white-space:nowrap;text-shadow:none;transform:scaleX(4.6);transform-origin:left center;pointer-events:none;}'''
once(oldcss,newcss,'Sahajo credit style')
s=s.replace("VERSION='2.8.47'","VERSION='2.8.48'",1); g=re.sub(r'versionCode\\s+301\\b','versionCode 302',g,count=1); g=g.replace('versionName "2.8.47"','versionName "2.8.48"',1)
hp.write_text(s,encoding='utf-8'); gp.write_text(g,encoding='utf-8'); jp.write_text(j,encoding='utf-8')
assert "VERSION='2.8.48'" in s and 'versionName "2.8.48"' in g and re.search(r'versionCode\\s+302\\b',g)
assert s.index('const axisX=sx(0)')<s.index('let out=txt(axisX,titleY')
assert 'isCellInKeyboardZone' not in s and 'window.nativePreviewSwipe=' in s
assert 'profilePageSlider' not in s and 'profilePageNumber' not in s
assert (font_dir/'SahajoScript_PERSONAL_USE_ONLY.woff2').is_file()
print('2.8.48 repair patch applied')
