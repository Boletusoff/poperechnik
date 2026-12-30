from pathlib import Path
import sys
root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
s=hp.read_text(encoding='utf-8')
def rep(old,new,name):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f'{name}: expected one match, found {n}')
 s=s.replace(old,new,1)

rep(r""".profile-preview-sheet{overflow:auto!important;overscroll-behavior:contain!important;}\n.profile-preview-sheet svg""",
    """.profile-preview-sheet{overflow:hidden!important;overscroll-behavior:contain!important;transform-origin:center center!important;will-change:transform;}
.profile-preview-sheet svg""", "sheet CSS")
rep("""let profilePreviewZoom=1,profilePinchStart=0,profilePinchZoom=1;function applyProfilePreviewZoom(){const svg=$('profilePreviewSvg');svg.style.setProperty('width',(100*profilePreviewZoom)+'%','important');svg.style.transform='none';}""",
    """let profilePreviewZoom=1,profilePinchStart=0,profilePinchZoom=1;function applyProfilePreviewZoom(){const sheet=$('profilePreviewSheet');sheet.style.transform='scale('+profilePreviewZoom+')';sheet.style.transformOrigin='center center';}""", "whole-sheet pinch zoom")
rep("""const FONT=getComputedStyle(document.querySelector('#grid')).fontFamily||'Arial,sans-serif',BASE=20;""",
    """const FONT=getComputedStyle(document.querySelector('#grid')).fontFamily||'Arial,sans-serif',BASE=Math.max(12,Math.min(24,20*scale/230));""", "proportional font")
rep("""const line=(a,b,color='#111',w=5,dash='')=>""",
    """const line=(a,b,color='#111',w=Math.max(2,scale*.0217),dash='')=>""", "proportional line weight")
rep("""const vertical=(a,b,label,offset,size=BASE)=>{const A=xy(a),B=xy(b);return txt((A.x+B.x)/2+offset,(A.y+B.y)/2,label,size,-90);};""",
    """const vertical=(a,b,label,offset,size=BASE)=>{const A=xy(a),B=xy(b),length=Math.hypot(B.x-A.x,B.y-A.y),fit=Math.min(size,length/Math.max(1,String(label).length*.62));return txt((A.x+B.x)/2+offset,(A.y+B.y)/2,label,Math.max(7,fit),-90);};""", "vertical label fit")
rep("""const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=Math.max(A.y,B.y)+offset,tick=x=>'<line x1="'+(x-6)+'" y1="'+(y+7)+'" x2="'+(x+6)+'" y2="'+(y-7)+'" stroke="#222" stroke-width="1.7"/>';return '<g fill="none" stroke="#333" stroke-width="1.1"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+7)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+7)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-14,label,BASE);};""",
    """const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=Math.max(A.y,B.y)+offset,t=BASE*.3,sw=Math.max(1,scale*.005);const tick=x=>'<line x1="'+(x-t)+'" y1="'+(y+t)+'" x2="'+(x+t)+'" y2="'+(y-t)+'" stroke="#222" stroke-width="'+sw+'"/>';return '<g fill="none" stroke="#333" stroke-width="'+sw+'"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+t)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+t)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-BASE*.7,label,BASE);};""", "proportional overall dimensions")
rep("""const mark=p=>{const P=xy(p);return '<circle cx="'+P.x+'" cy="'+P.y+'" r="5" fill="#f59b23" stroke="#c97700" stroke-width="1"/>';};""",
    """const mark=p=>{const P=xy(p),r=Math.max(2.5,scale*.0217);return '<circle cx="'+P.x+'" cy="'+P.y+'" r="'+r+'" fill="#f59b23" stroke="#c97700" stroke-width="'+Math.max(1,scale*.0043)+'"/>';};""", "proportional node markers")
rep("""let out=txt(600,82,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',32,0,500);
 out+=line(TL,TC)+line(TC,TR)+line(BL,BC)+line(BC,BR)+line(XL,TL)+line(TR,XR);
 out+=line({x:0,y:y0-.1},{x:0,y:y1+.1},'#777',1.4,'10 8');""",
    """const geomTop=sy(y1),geomBottom=sy(y0);
 let out=txt(600,Math.max(28,geomTop-3.1*BASE),Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,500);
 out+=line(TL,TC)+line(TC,TR)+line(BL,BC)+line(BC,BR)+line(XL,TL)+line(TR,XR)+line(TL,BL)+line(TR,BR)+line(XL,BL)+line(BR,XR);""", "closed triangles and dynamic picket label")
rep("""out+=horizontal(TL,TC,n2(bL),-25)+horizontal(TC,TR,n2(bR),-25);""",
    """out+=horizontal(TL,TC,n2(bL),-BASE*1.25)+horizontal(TC,TR,n2(bR),-BASE*1.25);""", "top dimension spacing")
rep("""out+=labelAlong(XL,TL,n2(Math.hypot(TL.x-XL.x,TL.y-XL.y)),-22);""",
    """out+=labelAlong(XL,TL,n2(Math.hypot(TL.x-XL.x,TL.y-XL.y)),-BASE*1.1);""", "left slope spacing")
rep("""out+=labelAlong(TR,XR,n2(Math.hypot(TR.x-XR.x,TR.y-XR.y)),-22);""",
    """out+=labelAlong(TR,XR,n2(Math.hypot(TR.x-XR.x,TR.y-XR.y)),-BASE*1.1);""", "right slope spacing")
rep("""out+=vertical(TL,BL,n2(hL),-24)+vertical(TR,BR,n2(hR),24);""",
    """out+=vertical(TL,BL,n2(hL),BASE*1.25)+vertical(TR,BR,n2(hR),-BASE*1.25);""", "vertical labels inside trapezoid")
rep("""const axisMid=xy({x:0,y:(TC.y+BC.y)/2});out+=txt(axisMid.x+24,axisMid.y,n2(K),BASE,-90);""",
    """out+=vertical(TC,BC,n2(K),BASE*1.25,BASE);""", "road clothing thickness fit")
rep("""out+=horizontal(XL,BL,n2(Math.max(0,M-bL)),22)+horizontal(BR,XR,n2(Math.max(0,N-bR)),22);""",
    """out+=horizontal(XL,BL,n2(Math.max(0,M-bL)),BASE*1.1)+horizontal(BR,XR,n2(Math.max(0,N-bR)),BASE*1.1);""", "triangle base label spacing")
rep("""out+=horizontal(BL,BC,n2(bL),22)+horizontal(BC,BR,n2(bR),22);""",
    """out+=horizontal(BL,BC,n2(bL),BASE*1.1)+horizontal(BC,BR,n2(bR),BASE*1.1);""", "trapezoid base label spacing")
rep("""out+=overallDim(XL,BC,n2(M),250)+overallDim(BC,XR,n2(N),250);""",
    """const overallOffset=Math.max(3.2*BASE,Math.min(5*BASE,848.53-geomBottom-5*BASE));
 out+=overallDim(XL,BC,n2(M),overallOffset)+overallDim(BC,XR,n2(N),overallOffset);""", "dynamic lower dimensions")
rep("""out+=txt(600,790,'S поперечника = '+n2(total)+' м²',27,0,700);""",
    """const overallY=geomBottom+overallOffset+3.1*BASE;
 out+=txt(600,Math.min(832,overallY),'S поперечника = '+n2(total)+' м²',BASE*1.25,0,700);""", "total area below dimensions")
rep("VERSION='2.8.16'", "VERSION='2.8.17'", "app version")
hp.write_text(s,encoding='utf-8')
gp=root/'app/build.gradle'
g=gp.read_text(encoding='utf-8')
if g.count('versionCode 270')!=1 or g.count('versionName "2.8.16"')!=1:
 raise SystemExit('Gradle base version mismatch')
gp.write_text(g.replace('versionCode 270','versionCode 271',1).replace('versionName "2.8.16"','versionName "2.8.17"',1),encoding='utf-8')
j=(root/'app/src/main/java/ru/poperechnik/app/MainActivity.java').read_text(encoding='utf-8')
if 'WindowInsets.Type.systemBars()' not in j or 'v.setPadding(leftInset, topInset, rightInset, bottomInset)' not in j:
 raise SystemExit('2.8.16 insets baseline missing; aborting to protect keyboard behavior')
print('Applied drawing-only 2.8.17 patch; Android Java unchanged.')
