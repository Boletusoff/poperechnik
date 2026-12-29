from pathlib import Path
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text()
assert "VERSION='2.8.8'" in s
s=s.replace("VERSION='2.8.8'","VERSION='2.8.9'")
s=s.replace('<div class="profile-preview-summary" id="profilePreviewArea">S = — м²</div>','<div class="profile-preview-summary" id="profilePreviewArea" aria-hidden="true"></div>')
old="function openProfilePreview(){updateProfile();$('profilePreviewTitle').textContent='Поперечник';$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox',$('profile').getAttribute('viewBox')||'0 0 1200 620');$('profilePreviewArea').textContent=$('profileArea').textContent;profilePreviewZoom=1;applyProfilePreviewZoom();$('profilePreview').classList.add('open');hideKeyboard();}"
new="function openProfilePreview(){updateProfile();$('profilePreviewTitle').textContent='Поперечник';$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox','0 0 1200 848.53');$('profilePreviewArea').textContent='';profilePreviewZoom=1;applyProfilePreviewZoom();$('profilePreview').classList.add('open');hideKeyboard();}"
assert old in s
s=s.replace(old,new)
a=s.index('function updateProfile(){')
b=s.index("\n$('undo').onclick=",a)
fn=r'''function updateProfile(){
 refreshComputedDisplay();
 const r=state.active.r,v=id=>{const c=state.columns.findIndex(x=>x.id===id);return c<0?NaN:valueAt(r,c);};
 const pk=parseStation(get(r,0)),B=v('widthL'),C=v('widthR'),D=v('crossL'),E=v('crossR'),F=v('elevL'),G=v('elevAxis'),H=v('elevR'),M=v('topWidthL'),N=v('topWidthR'),Q=v('topElevL'),R=v('topElevAxis'),S=v('topElevR'),K=v('th'),oL=v('topSlopeL'),oR=v('topSlopeR');
 $('profileTitle').textContent=Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —';
 const svg=$('profile'),req=[B,C,D,E,F,G,H,M,N,Q,R,S,K,oL,oR];
 if(req.some(x=>!Number.isFinite(x))){svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML='<text x="600" y="424" text-anchor="middle" fill="#52616a" font-size="24">Заполни исходные данные выбранной строки</text>';$('profileArea').textContent='';return;}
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
 const txt=(x,y,t,size=21,angle=0)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" dominant-baseline="middle" font-family="Arial,sans-serif" font-size="'+size+'" fill="#111" stroke="#fff" stroke-width="4" paint-order="stroke" transform="rotate('+angle+' '+x+' '+y+')">'+t+'</text>';
 const labelAlong=(a,b,label,offset=0,size=20)=>{const A=xy(a),B=xy(b),dx=B.x-A.x,dy=B.y-A.y,len=Math.hypot(dx,dy)||1,nx=-dy/len,ny=dx/len;let ang=Math.atan2(dy,dx)*180/Math.PI;if(ang>90||ang< -90)ang+=180;return txt((A.x+B.x)/2+nx*offset,(A.y+B.y)/2+ny*offset,label,size,ang);};
 const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=A.y+offset,tick=x=>'<line x1="'+(x-6)+'" y1="'+(y+7)+'" x2="'+(x+6)+'" y2="'+(y-7)+'" stroke="#222" stroke-width="1.7"/>';return '<g fill="none" stroke="#333" stroke-width="1.1"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+7)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+7)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-14,label,21);};
 const mark=p=>{const P=xy(p);return '<circle cx="'+P.x+'" cy="'+P.y+'" r="5" fill="#f59b23" stroke="#c97700" stroke-width="1"/>';};
 let out=txt(600,150,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',32);
 out+=line(TL,TC)+line(TC,TR)+line(BL,BC)+line(BC,BR)+line(XL,TL)+line(TR,XR)+line(XL,BL,'#333',1.8)+line(BR,XR,'#333',1.8);
 out+=line({x:0,y:y0-.1},{x:0,y:y1+.1},'#777',1.4,'10 8');
 labelAlong(TL,TC,n2(B),-24,22);labelAlong(TC,TR,n2(C),-24,22);
 labelAlong(BL,BC,n2(bL),24,21);labelAlong(BC,BR,n2(bR),24,21);
 labelAlong(XL,TL,n2(Math.hypot(TL.x-XL.x,TL.y-XL.y)),-20,19);labelAlong(TR,XR,n2(Math.hypot(TR.x-XR.x,TR.y- XR.y)),-20,19);
 labelAlong(TL,BL,n2(hL),-25,19);labelAlong(TR,BR,n2(hR),25,19);
 const s1L=Math.max(0,bL*(K+hL)/2),s1R=Math.max(0,bR*(K+hR)/2),s2L=Math.max(0,.5*hL*Math.max(0,M-bL)),s2R=Math.max(0,.5*hR*Math.max(0,N-bR));
 const cL=xy({x:(TL.x+BC.x)/2,y:(TL.y+BL.y)/2}),cR=xy({x:(TR.x+BC.x)/2,y:(TR.y+BR.y)/2});
 out+=txt(cL.x-12,cL.y,'S='+n2(s1L)+' м²',20)+txt(cR.x+12,cR.y,'S='+n2(s1R)+' м²',20);
 if(s2L>0)out+=txt((sx(XL.x)+sx(TL.x)+sx(BL.x))/3,(sy(XL.y)+sy(TL.y)+sy(BL.y))/3,'S='+n2(s2L)+' м²',18);
 if(s2R>0)out+=txt((sx(XR.x)+sx(TR.x)+sx(BR.x))/3,(sy(XR.y)+sy(TR.y)+sy(BR.y))/3,'S='+n2(s2R)+' м²',18);
 out+=overallDim(XL,BC,n2(M),250)+overallDim(BC,XR,n2(N),250);
 [XL,TL,BL,TC,BC,TR,BR,XR].forEach(p=>out+=mark(p));
 svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=out;$('profileArea').textContent='';
}'''
s=s[:a]+fn+s[b:]
css=r'''
/* 2.8.9 full-bleed header and landscape A4 cross-section preview. */
header#appHeader{position:relative!important;width:100vw!important;max-width:none!important;margin-left:calc(50% - 50vw)!important;padding:0!important;background:linear-gradient(to bottom,#e5e9ef 0%,#e5e9ef calc(100% - 12px),#138b35 calc(100% - 12px),#138b35 100%)!important;overflow:hidden!important;}
header#appHeader img{display:block!important;width:100%!important;height:auto!important;max-height:110px!important;object-fit:contain!important;transform:scale(.85)!important;transform-origin:center bottom!important;margin:0 auto!important;}
#topbar{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:clamp(4px,1.5vw,10px)!important;width:100%!important;}
#topbar .tool{flex:1 1 0!important;min-width:0!important;width:auto!important;height:48px!important;padding:4px 2px!important;display:flex!important;align-items:center!important;justify-content:center!important;}
#topbar .icon-tool{flex:0 1 54px!important;min-width:0!important;width:auto!important;font-size:23px!important;}
#topbar .export-tool{flex:1 1 0!important;min-width:0!important;width:auto!important;font-size:clamp(12px,3.4vw,16px)!important;}
#topbar .pin-tool{flex:0 1 54px!important;}
.profile-preview{background:#101820!important;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)!important;align-items:center!important;justify-content:center!important;}
.profile-preview-panel{position:relative!important;width:100%!important;height:100%!important;max-width:none!important;border:0!important;border-radius:0!important;background:#101820!important;box-shadow:none!important;overflow:visible!important;}
.profile-preview-head{display:none!important;}
.profile-preview-body{position:absolute!important;inset:0!important;display:flex!important;align-items:center!important;justify-content:center!important;overflow:hidden!important;padding:8px!important;background:#101820!important;}
.profile-preview-sheet{width:min(100%,calc((100dvh - 84px)*1.4142))!important;max-width:none!important;aspect-ratio:297/210!important;height:auto!important;max-height:calc(100dvh - 84px)!important;flex:0 1 auto!important;overflow:hidden!important;background:#fff!important;border:0!important;box-shadow:0 2px 18px #0008!important;touch-action:pan-x pan-y!important;display:block!important;}
.profile-preview-sheet{overflow:auto!important;overscroll-behavior:contain!important;}\n.profile-preview-sheet svg{display:block!important;width:100%!important;height:auto!important;min-height:100%!important;max-height:none!important;aspect-ratio:297/210!important;background:#fff!important;border:0!important;border-radius:0!important;margin:0!important;transform-origin:center center!important;}
.profile-preview-close{position:absolute!important;z-index:30!important;top:58px!important;right:8px!important;width:42px!important;height:42px!important;min-width:42px!important;border:0!important;border-radius:3px!important;background:#d71920!important;color:#fff!important;font-size:30px!important;font-weight:400!important;line-height:1!important;box-shadow:0 1px 4px #0008!important;}
.profile-preview-summary{display:none!important;}
'''
s=s.replace('</style>',css+'\n</style>',1)
html.write_text(s)
g=root/'app/build.gradle';t=g.read_text().replace('versionCode 262','versionCode 263').replace('versionName "2.8.8"','versionName "2.8.9"');g.write_text(t)
sw=root/'app/src/main/assets/www/sw.js'
if sw.exists(): sw.write_text(sw.read_text().replace('poperechnik-v44','poperechnik-v45'))
print('2.8.9 patch applied')
