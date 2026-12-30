from pathlib import Path
import sys,re
root=Path(sys.argv[1]); www=root/'app/src/main/assets/www'; html=www/'index.html'
s=html.read_text(encoding='utf-8')
assert "VERSION='2.8.14'" in s
start=s.index('function updateProfile(){'); end=s.index("\n$('undo').onclick=",start)
new=r'''function updateProfile(){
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
 const x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
 // Fit the complete cross-section into a centered safe region of the A4 sheet.
 const scale=Math.min(930/Math.max(.5,x1-x0),430/Math.max(.3,y1-y0));
 const ox=600-(x0+x1)*scale/2,oy=480+(y0+y1)*scale/2;
 const sx=x=>ox+x*scale,sy=y=>oy-y*scale,xy=p=>({x:sx(p.x),y:sy(p.y)});
 const n2=x=>Number(x).toFixed(2).replace('.',',');
 const FONT=getComputedStyle(document.querySelector('#grid')).fontFamily||'Arial,sans-serif',BASE=20;
 const txt=(x,y,t,size=BASE,angle=0,weight=400)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" dominant-baseline="middle" font-family="'+FONT+'" font-size="'+size+'" font-style="normal" font-weight="'+weight+'" fill="#111" stroke="#fff" stroke-width="4" paint-order="stroke" transform="rotate('+angle+' '+x+' '+y+')">'+t+'</text>';
 const line=(a,b,color='#111',w=5,dash='')=>{const A=xy(a),B=xy(b);return '<line x1="'+A.x+'" y1="'+A.y+'" x2="'+B.x+'" y2="'+B.y+'" stroke="'+color+'" stroke-width="'+w+'" stroke-linecap="round" '+(dash?'stroke-dasharray="'+dash+'"':'')+'/>';};
 const labelAlong=(a,b,label,offset=0,size=BASE)=>{const A=xy(a),B=xy(b),dx=B.x-A.x,dy=B.y-A.y,len=Math.hypot(dx,dy)||1,nx=-dy/len,ny=dx/len;let ang=Math.atan2(dy,dx)*180/Math.PI;if(ang>90||ang< -90)ang+=180;return txt((A.x+B.x)/2+nx*offset,(A.y+B.y)/2+ny*offset,label,size,ang);};
 const horizontal=(a,b,label,offset,size=BASE)=>{const A=xy(a),B=xy(b);return txt((A.x+B.x)/2,(A.y+B.y)/2+offset,label,size);};
 const vertical=(a,b,label,offset,size=BASE)=>{const A=xy(a),B=xy(b);return txt((A.x+B.x)/2+offset,(A.y+B.y)/2,label,size,-90);};
 const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=Math.max(A.y,B.y)+offset,tick=x=>'<line x1="'+(x-6)+'" y1="'+(y+7)+'" x2="'+(x+6)+'" y2="'+(y-7)+'" stroke="#222" stroke-width="1.7"/>';return '<g fill="none" stroke="#333" stroke-width="1.1"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+7)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+7)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-14,label,BASE);};
 const fitTriangle=(a,b,c,label)=>{const A=xy(a),B=xy(b),C=xy(c);const topY=Math.min(A.y,B.y,C.y),bottomY=Math.max(A.y,B.y,C.y);let best=null;for(let f=.35;f<=.72;f+=.03){const y=topY+(bottomY-topY)*f;let xs=[];for(const [p,q] of [[A,B],[B,C],[C,A]])if((p.y<=y&&q.y>y)||(q.y<=y&&p.y>y))xs.push(p.x+(y-p.y)*(q.x-p.x)/(q.y-p.y));if(xs.length>=2){const width=Math.max(...xs)-Math.min(...xs);if(!best||width>best.width)best={x:(Math.min(...xs)+Math.max(...xs))/2,y,width};}}if(!best)best={x:(A.x+B.x+C.x)/3,y:(A.y+B.y+C.y)/3,width:24};const size=Math.max(8,Math.min(BASE,best.width/(String(label).length*.58)));return txt(best.x,best.y,label,size);};
 const mark=p=>{const P=xy(p);return '<circle cx="'+P.x+'" cy="'+P.y+'" r="5" fill="#f59b23" stroke="#c97700" stroke-width="1"/>';};
 let out=txt(600,82,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',32,0,500);
 out+=line(TL,TC)+line(TC,TR)+line(BL,BC)+line(BC,BR)+line(XL,TL)+line(TR,XR);
 out+=line({x:0,y:y0-.1},{x:0,y:y1+.1},'#777',1.4,'10 8');
 // 13 dimension labels: top widths(2), slopes(2), verticals(3), triangle bases(2), trapezoid bases(2), overall widths(2).
 out+=horizontal(TL,TC,n2(bL),-25)+horizontal(TC,TR,n2(bR),-25);
 out+=labelAlong(XL,TL,n2(Math.hypot(TL.x-XL.x,TL.y-XL.y)),-22);
 out+=labelAlong(TR,XR,n2(Math.hypot(TR.x-XR.x,TR.y-XR.y)),-22);
 out+=vertical(TL,BL,n2(hL),-24)+vertical(TR,BR,n2(hR),24);
 const axisMid=xy({x:0,y:(TC.y+BC.y)/2});out+=txt(axisMid.x+24,axisMid.y,n2(K),BASE,-90);
 out+=horizontal(XL,BL,n2(Math.max(0,M-bL)),22)+horizontal(BR,XR,n2(Math.max(0,N-bR)),22);
 out+=horizontal(BL,BC,n2(bL),22)+horizontal(BC,BR,n2(bR),22);
 const s1L=Math.max(0,bL*(K+hL)/2),s1R=Math.max(0,bR*(K+hR)/2),s2L=Math.max(0,.5*hL*Math.max(0,M-bL)),s2R=Math.max(0,.5*hR*Math.max(0,N-bR));
 const cL=xy({x:-bL/2,y:(TL.y+BL.y)/2}),cR=xy({x:bR/2,y:(TR.y+BR.y)/2});
 out+=txt(cL.x-12,cL.y,'S='+n2(s1L)+' м²')+txt(cR.x+12,cR.y,'S='+n2(s1R)+' м²');
 if(s2L>0)out+=fitTriangle(XL,TL,BL,'S='+n2(s2L)+' м²');
 if(s2R>0)out+=fitTriangle(XR,TR,BR,'S='+n2(s2R)+' м²');
 out+=overallDim(XL,BC,n2(M),250)+overallDim(BC,XR,n2(N),250);
 [XL,TL,BL,TC,BC,TR,BR,XR].forEach(p=>out+=mark(p));
 const total=s1L+s1R+s2L+s2R;
 out+=txt(600,790,'S поперечника = '+n2(total)+' м²',27,0,700);
 svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=out;$('profileArea').textContent='';
}
'''
s=s[:start]+new+s[end:]
s=s.replace("VERSION='2.8.14'","VERSION='2.8.15'",1)
g=root/'app/build.gradle'; gs=g.read_text(encoding='utf-8'); assert 'versionCode 268' in gs and 'versionName "2.8.14"' in gs
gs=gs.replace('versionCode 268','versionCode 269',1).replace('versionName "2.8.14"','versionName "2.8.15"',1);g.write_text(gs,encoding='utf-8')
sw=www/'sw.js'
if sw.exists():
 t=sw.read_text(encoding='utf-8')
 for a,b in [('poperechnik-v50','poperechnik-v51'),('2.8.14','2.8.15')]: t=t.replace(a,b)
 sw.write_text(t,encoding='utf-8')
html.write_text(s,encoding='utf-8')
print('Applied 2.8.15 drawing patch')
