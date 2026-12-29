from pathlib import Path
import re,sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
assert "VERSION='2.8.1'" in s
start=s.index('function updateProfile(){')
end=s.index("$('undo').onclick",start)
profile=r"""function updateProfile(){
 refreshComputedDisplay();
 const r=state.active.r,v=id=>{const c=state.columns.findIndex(x=>x.id===id);return c<0?NaN:valueAt(r,c);};
 const pk=parseStation(get(r,0)),B=v('widthL'),C=v('widthR'),D=v('crossL'),E=v('crossR'),F=v('elevL'),G=v('elevAxis'),H=v('elevR'),M=v('topWidthL'),N=v('topWidthR'),Q=v('topElevL'),R=v('topElevAxis'),S=v('topElevR'),K=v('th'),oL=v('topSlopeL'),oR=v('topSlopeR');
 $('profileTitle').textContent=Number.isFinite(pk)?'Поперечник ПК '+formatStation(pk):'Поперечник —';
 const svg=$('profile'),req=[B,C,D,E,F,G,H,M,N,Q,R,S,K,oL,oR];
 if(req.some(x=>!Number.isFinite(x))){svg.setAttribute('viewBox','0 0 1000 540');svg.innerHTML='<text x="500" y="270" text-anchor="middle" fill="#81939d" font-size="20">Заполни исходные данные выбранной строки</text>'; $('profileArea').textContent='S слева = — · S справа = —';return;}
 const bL=B/Math.sqrt(1+(D/1000)**2),bR=C/Math.sqrt(1+(E/1000)**2);
 const hL=Math.max(0,K+bL*oL/1000-(B*D/1000)/Math.sqrt(1+(D/1000)**2)),hR=Math.max(0,K+bR*oR/1000-(C*E/1000)/Math.sqrt(1+(E/1000)**2));
 const TL={x:-bL,y:F},TC={x:0,y:G},TR={x:bR,y:H},BL={x:-bL,y:F-hL},BC={x:0,y:R},BR={x:bR,y:H-hR},XL={x:-M,y:Q},XR={x:N,y:S};
 const pts=[TL,TC,TR,BL,BC,BR,XL,XR],xs=pts.map(p=>p.x),ys=pts.map(p=>p.y);
 let x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
 const dx=Math.max(.35,(x1-x0)*.1),dy=Math.max(.2,(y1-y0)*.28);x0-=dx;x1+=dx;y0-=dy;y1+=dy;
 const sc=Math.min(820/(x1-x0),300/(y1-y0)),ox=500-(x0+x1)*sc/2,oy=320+(y0+y1)*sc/2,sx=x=>ox+x*sc,sy=y=>oy-y*sc;
 const line=(a,b,c,w)=>'<line x1="'+sx(a.x)+'" y1="'+sy(a.y)+'" x2="'+sx(b.x)+'" y2="'+sy(b.y)+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>';
 const poly=(a,c)=>'<polygon points="'+a.map(p=>sx(p.x)+','+sy(p.y)).join(' ')+'" fill="'+c+'"/>';
 const txt=(x,y,t,size,rot)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" font-family="Arial" font-size="'+size+'" fill="#111" stroke="#fff" stroke-width="4" paint-order="stroke" '+(rot?'transform="rotate('+rot+' '+x+' '+y+')"':'')+'>'+t+'</text>';
 const mark=p=>'<circle cx="'+sx(p.x)+'" cy="'+sy(p.y)+'" r="5" fill="#f59b23" stroke="#d47b08"/>';
 const dim=(a,b,y,t)=>'<line x1="'+sx(a)+'" y1="'+y+'" x2="'+sx(b)+'" y2="'+y+'" stroke="#333" stroke-width="1.3"/>'+txt((sx(a)+sx(b))/2,y-8,t,16,0);
 let out=poly([TL,TC,TR,BR,BC,BL],'#e8edf0')+poly([XL,TL,BL],'#f4e4c9')+poly([TR,XR,BR],'#f4e4c9');
 out+=line(TL,TC,'#111',5)+line(TC,TR,'#111',5)+line(BL,BC,'#111',5)+line(BC,BR,'#111',5)+line(XL,TL,'#111',4)+line(TR,XR,'#111',4)+line(XL,BL,'#555',2)+line(BR,XR,'#555',2);
 out+='<line x1="'+sx(0)+'" y1="45" x2="'+sx(0)+'" y2="455" stroke="#777" stroke-width="1.5" stroke-dasharray="9 7"/>'+txt(500,38,'ПК'+(Number.isFinite(pk)?formatStation(pk):'—'),24,0);
 [XL,TL,BL,TC,BC,TR,BR,XR].forEach(p=>out+=mark(p));
 const areaL=v('areaL'),areaR=v('areaR'),s1L=Math.max(0,bL*(K+hL)/2),s1R=Math.max(0,bR*(K+hR)/2),s2L=Math.max(0,.5*hL*(M-bL)),s2R=Math.max(0,.5*hR*(N-bR));
 out+=txt((sx(TL.x)+sx(BC.x))/2,(sy(TL.y)+sy(BL.y))/2,'S₁='+formatNum(s1L)+' м²',17,0)+txt((sx(TR.x)+sx(BC.x))/2,(sy(TR.y)+sy(BR.y))/2,'S₁='+formatNum(s1R)+' м²',17,0);
 out+=txt((sx(XL.x)+sx(TL.x)+sx(BL.x))/3,(sy(XL.y)+sy(TL.y)+sy(BL.y))/3,'S₂='+formatNum(s2L)+' м²',15,0)+txt((sx(XR.x)+sx(TR.x)+sx(BR.x))/3,(sy(XR.y)+sy(TR.y)+sy(BR.y))/3,'S₂='+formatNum(s2R)+' м²',15,0);
 out+=txt((sx(XL.x)+sx(TL.x))/2-16,(sy(XL.y)+sy(TL.y))/2,formatNum(Math.hypot(TL.x-XL.x,TL.y-XL.y))+' м',15,-58)+txt((sx(XR.x)+sx(TR.x))/2+16,(sy(XR.y)+sy(TR.y))/2,formatNum(Math.hypot(TR.x-XR.x,TR.y-XR.y))+' м',15,58);
 out+=dim(-bL,0,405,formatNum(B)+' м')+dim(0,bR,405,formatNum(C)+' м')+dim(-M,-bL,445,formatNum(Math.max(0,M-bL))+' м')+dim(bR,N,445,formatNum(Math.max(0,N-bR))+' м')+dim(-M,0,475,formatNum(M)+' м')+dim(0,N,475,formatNum(N)+' м');
 out+='<line x1="'+sx(-bL)+'" y1="'+sy(TL.y)+'" x2="'+sx(-bL)+'" y2="'+sy(BL.y)+'" stroke="#b07a17" stroke-width="2" stroke-dasharray="5 4"/><line x1="'+sx(bR)+'" y1="'+sy(TR.y)+'" x2="'+sx(bR)+'" y2="'+sy(BR.y)+'" stroke="#b07a17" stroke-width="2" stroke-dasharray="5 4"/>';
 out+=txt(sx(-bL)-12,(sy(TL.y)+sy(BL.y))/2,'h='+formatNum(hL),14,-90)+txt(sx(bR)+12,(sy(TR.y)+sy(BR.y))/2,'h='+formatNum(hR),14,90)+txt(500,520,'S поперечника = '+formatNum(v('area'))+' м²',20,0);
 svg.setAttribute('viewBox','0 0 1000 540');svg.innerHTML=out;
 $('profileArea').textContent='S слева = '+formatNum(areaL)+' м² · S справа = '+formatNum(areaR)+' м² · ΣS = '+formatNum(v('area'))+' м²';
}
"""
s=s[:start]+profile+s[end:]
css="""
/* 2.8.2: toolbar pin remains attached to the top row. */
.topbar{position:sticky!important;top:0!important;padding-right:58px!important;min-height:56px!important;}
.topbar .pin-tool{position:absolute!important;right:9px!important;top:9px!important;margin:0!important;z-index:2!important;}
#pdfPreviewScroll{width:100%;max-height:42vh;overflow:auto;overscroll-behavior:contain;border:1px solid #cbd4d9;background:#eef2f4;padding:8px;}
#pdfPreviewPage{width:1000px;min-height:707px;aspect-ratio:1.414/1;background:#fff;margin:0 auto;padding:24px;color:#111;box-shadow:0 1px 5px #0002;}
#pdfPreviewTable{width:100%;border-collapse:collapse;table-layout:auto;margin-top:8px;color:#111;background:#fff;}
#pdfPreviewTable th,#pdfPreviewTable td{border:1px solid #777;padding:5px 4px;text-align:center;vertical-align:middle;overflow-wrap:anywhere;min-width:76px;}
#pdfPreviewTable th{font-weight:700;min-width:92px;}
"""
s=s.rsplit('</style>',1)[0]+css+'</style>'+s.rsplit('</style>',1)[1]
s=s.replace('<div style="overflow-x:auto"><table id="pdfPreviewTable" style="font-size:10.5px">','<div id="pdfPreviewScroll"><div id="pdfPreviewPage"><div style="text-align:center;font-weight:700;font-size:18px">ВЕДОМОСТЬ ПОДСЧЁТА ОБЪЁМОВ ЗЕМЛЯНЫХ РАБОТ</div><table id="pdfPreviewTable" style="font-size:10.5px">',1)
s=s.replace('</tbody></table></div><div class="pdf-preview-total" id="pdfPreviewTotal">','</tbody></table><div class="pdf-preview-total" id="pdfPreviewTotal">',1)
s=s.replace(' м³</div><div class="modal-actions"><button class="tool" data-cancel>Назад</button>',' м³</div></div></div><div class="modal-actions"><button class="tool" data-cancel>Назад</button>',1)
s=s.replace("VERSION='2.8.1'","VERSION='2.8.2'",1)
html.write_text(s,encoding='utf-8')
java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
assert 'final int pageW = 842, pageH = 595;' in j
j=j.replace('final int pageW = 842, pageH = 595;','final int pageW = 1191, pageH = 842;',1)
old='''float[] widths = new float[cols];
        for (int c = 0; c < cols; c++) widths[c] = tableW / cols;'''
new='''float[] widths = new float[cols];
        float weightSum = 0f;
        for (int c = 0; c < cols; c++) {
            String h = headers.optString(c, "");
            widths[c] = Math.max(1f, Math.min(2.4f, 0.9f + h.length() / 22f));
            weightSum += widths[c];
        }
        for (int c = 0; c < cols; c++) widths[c] = tableW * widths[c] / weightSum;'''
assert old in j
j=j.replace(old,new,1).replace('title.setTextSize(18f);','title.setTextSize(20f);',1).replace('float y = 52f;\n                float headerHeight = 38f;','float y = 58f;\n                float headerHeight = 48f;',1)
java.write_text(j,encoding='utf-8')
gfile=root/'app/build.gradle';g=gfile.read_text(encoding='utf-8')
m=re.search(r'versionCode\s+(\d+)',g);assert m
g=g[:m.start(1)]+str(int(m.group(1))+1)+g[m.end(1):]
g=g.replace('versionName "2.8.1"','versionName "2.8.2"',1);gfile.write_text(g,encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js';w=sw.read_text(encoding='utf-8')
m=re.search(r'poperechnik-v(\d+)',w);assert m
w=w[:m.start()]+f'poperechnik-v{int(m.group(1))+1}'+w[m.end():];sw.write_text(w,encoding='utf-8')
print('Applied Poperechnik 2.8.2 patch')
