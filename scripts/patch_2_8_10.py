from pathlib import Path
import sys

root = Path(sys.argv[1])
html = root / "app/src/main/assets/www/index.html"
s = html.read_text(encoding="utf-8")

assert "VERSION='2.8.9'" in s, "Ожидался исходный проект 2.8.9"
s = s.replace("VERSION='2.8.9'", "VERSION='2.8.10'", 1)

start = s.index("function updateProfile(){")
end = s.index("\n$('undo').onclick=", start)

fn = r'''function updateProfile(){
 refreshComputedDisplay();
 const r=state.active.r,v=id=>{const c=state.columns.findIndex(x=>x.id===id);return c<0?NaN:valueAt(r,c);};
 const pk=parseStation(get(r,0)),B=v('widthL'),C=v('widthR'),D=v('crossL'),E=v('crossR'),F=v('elevL'),G=v('elevAxis'),H=v('elevR'),M=v('topWidthL'),N=v('topWidthR'),Q=v('topElevL'),R=v('topElevAxis'),S=v('topElevR'),K=v('th'),oL=v('topSlopeL'),oR=v('topSlopeR');
 $('profileTitle').textContent=Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —';
 const svg=$('profile'),req=[B,C,D,E,F,G,H,M,N,Q,R,S,K,oL,oR];
 if(req.some(x=>!Number.isFinite(x))){svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML='<text x="600" y="424" text-anchor="middle" fill="#52616a" font-size="20" font-family="Arial,sans-serif">Заполни исходные данные выбранной строки</text>';$('profileArea').textContent='';return;}
 const bL=B/Math.sqrt(1+(D/1000)**2),bR=C/Math.sqrt(1+(E/1000)**2);
 const hL=Math.max(0,K+bL*oL/1000-(B*D/1000)/Math.sqrt(1+(D/1000)**2)),hR=Math.max(0,K+bR*oR/1000-(C*E/1000)/Math.sqrt(1+(E/1000)**2));
 const TL={x:-bL,y:F},TC={x:0,y:G},TR={x:bR,y:H},BL={x:-bL,y:F-hL},BC={x:0,y:R},BR={x:bR,y:H-hR},XL={x:-M,y:Q},XR={x:N,y:S};
 const pts=[TL,TC,TR,BL,BC,BR,XL,XR],xs=pts.map(p=>p.x),ys=pts.map(p=>p.y);
 let x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
 const scale=Math.min(900/Math.max(.5,x1-x0),390/Math.max(.3,y1-y0));
 const ox=600-(x0+x1)*scale/2,oy=485+(y0+y1)*scale/2;
 const sx=x=>ox+x*scale,sy=y=>oy-y*scale,xy=p=>({x:sx(p.x),y:sy(p.y)});
 const n2=x=>Number(x).toFixed(2).replace('.',',');
 const line=(a,b,color='#111',w=5,dash='')=>{const A=xy(a),B=xy(b);return '<line x1="'+A.x+'" y1="'+A.y+'" x2="'+B.x+'" y2="'+B.y+'" stroke="'+color+'" stroke-width="'+w+'" stroke-linecap="round" '+(dash?'stroke-dasharray="'+dash+'"':'')+'/>';};
 const FONT='Arial,sans-serif',BASE=20;
 const txt=(x,y,t,size=BASE,angle=0,weight=400)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" dominant-baseline="middle" font-family="'+FONT+'" font-size="'+size+'" font-style="normal" font-weight="'+weight+'" fill="#111" stroke="#fff" stroke-width="4" paint-order="stroke" transform="rotate('+angle+' '+x+' '+y+')">'+t+'</text>';
 const labelAlong=(a,b,label,offset=0)=>{const A=xy(a),B=xy(b),dx=B.x-A.x,dy=B.y-A.y,len=Math.hypot(dx,dy)||1,nx=-dy/len,ny=dx/len;let ang=Math.atan2(dy,dx)*180/Math.PI;if(ang>90||ang< -90)ang+=180;return txt((A.x+B.x)/2+nx*offset,(A.y+B.y)/2+ny*offset,label,BASE,ang);};
 const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=A.y+offset,tick=x=>'<line x1="'+(x-6)+'" y1="'+(y+7)+'" x2="'+(x+6)+'" y2="'+(y-7)+'" stroke="#222" stroke-width="1.7"/>';return '<g fill="none" stroke="#333" stroke-width="1.1"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+7)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+7)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-14,label,BASE);};
 const fitTriangle=(a,b,c,label)=>{const A=xy(a),B=xy(b),C=xy(c),cx=(A.x+B.x+C.x)/3,cy=(A.y+B.y+C.y)/3;const edges=[[A,B],[B,C],[C,A]];let hits=[];for(const [p,q] of edges){if((p.y<=cy&&q.y>cy)||(q.y<=cy&&p.y>cy)){const x=p.x+(cy-p.y)*(q.x-p.x)/(q.y-p.y);hits.push(x);}}const span=hits.length>=2?Math.max(0,Math.max(...hits)-Math.min(...hits)-12):24;const size=Math.max(8,Math.min(BASE,span/(String(label).length*.60)));return txt(cx,cy,label,size);};
 const mark=p=>{const P=xy(p);return '<circle cx="'+P.x+'" cy="'+P.y+'" r="5" fill="#f59b23" stroke="#c97700" stroke-width="1"/>';};
 let out=txt(600,150,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —');
 // Only the actual cross-section contour and center axis are lines inside the drawing.
 out+=line(TL,TC)+line(TC,TR)+line(BL,BC)+line(BC,BR)+line(XL,TL)+line(TR,XR);
 out+=line({x:0,y:y0-.1},{x:0,y:y1+.1},'#777',1.4,'10 8');
 // Dimensions are text labels only; no dimension leaders or arrows are drawn here.
 labelAlong(TL,TC,n2(B),-24);labelAlong(TC,TR,n2(C),-24);
 labelAlong(BL,BC,n2(bL),24);labelAlong(BC,BR,n2(bR),24);
 labelAlong(XL,TL,n2(Math.hypot(TL.x-XL.x,TL.y-XL.y)),-20);
 labelAlong(TR,XR,n2(Math.hypot(TR.x-XR.x,TR.y-XR.y)),-20);
 labelAlong(TL,BL,n2(hL),-25);labelAlong(TR,BR,n2(hR),25);
 // Road-surface thickness is shown on the central axis, as a value from the table.
 const axisMid=xy({x:0,y:(TC.y+BC.y)/2});
 out+=txt(axisMid.x+24,axisMid.y,n2(K),BASE,-90);
 const s1L=Math.max(0,bL*(K+hL)/2),s1R=Math.max(0,bR*(K+hR)/2),s2L=Math.max(0,.5*hL*Math.max(0,M-bL)),s2R=Math.max(0,.5*hR*Math.max(0,N-bR));
 const cL=xy({x:(TL.x+BC.x)/2,y:(TL.y+BL.y)/2}),cR=xy({x:(TR.x+BC.x)/2,y:(TR.y+BR.y)/2});
 out+=txt(cL.x-12,cL.y,'S='+n2(s1L)+' м²')+txt(cR.x+12,cR.y,'S='+n2(s1R)+' м²');
 if(s2L>0)out+=fitTriangle(XL,TL,BL,'S='+n2(s2L)+' м²');
 if(s2R>0)out+=fitTriangle(XR,TR,BR,'S='+n2(s2R)+' м²');
 // The only dimension lines retained are the two lower half-width lines with slash ticks.
 out+=overallDim(XL,BC,n2(M),250)+overallDim(BC,XR,n2(N),250);
 [XL,TL,BL,TC,BC,TR,BR,XR].forEach(p=>out+=mark(p));
 const total=s1L+s1R+s2L+s2R;
 out+=txt(600,770,'S поперечника = '+n2(total)+' м²',25,0,700);
 svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=out;$('profileArea').textContent='';
}'''
s = s[:start] + fn + s[end:]

# Keep preview mechanics from 2.8.9; enforce a uniform sans-serif style in the SVG.
css = r'''
/* 2.8.10 drawing typography: one sans-serif family and one base size. */
#profile, #profilePreviewSvg{font-family:Arial,sans-serif!important;font-style:normal!important;}
#profile text, #profilePreviewSvg text{font-family:Arial,sans-serif!important;font-style:normal!important;}
'''
if "2.8.10 drawing typography" not in s:
    s = s.replace("</style>", css + "\n</style>", 1)

html.write_text(s, encoding="utf-8")
gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
assert "versionCode 263" in g and 'versionName "2.8.9"' in g
g = g.replace("versionCode 263", "versionCode 264", 1).replace('versionName "2.8.9"', 'versionName "2.8.10"', 1)
gradle.write_text(g, encoding="utf-8")
sw = root / "app/src/main/assets/www/sw.js"
if sw.exists():
    t = sw.read_text(encoding="utf-8").replace("poperechnik-v45", "poperechnik-v46")
    sw.write_text(t, encoding="utf-8")
print("2.8.10 patch applied")
