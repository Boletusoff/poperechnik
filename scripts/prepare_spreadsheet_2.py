from pathlib import Path
import base64, gzip, re, sys
root=Path(sys.argv[1]).resolve(); repo=Path(__file__).resolve().parent.parent
encoded=(repo/'spreadsheet/index.html.gz.b64').read_text(encoding='ascii').strip()
html=gzip.decompress(base64.b64decode(encoded)).decode('utf-8')
def sub(old,new,name):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f'{name}: expected one source match, found {n}')
    html=html.replace(old,new)
old_cols="""const defaultColumns=[
 {id:'pk',name:'ПК+',type:'station',width:126},
 {id:'th',name:'Толщина, м',type:'number',width:130},
 {id:'wl',name:'Ширина слева, м',type:'number',width:140},
 {id:'wr',name:'Ширина справа, м',type:'number',width:145},
 {id:'z0',name:'Отметка оси, м',type:'number',width:135},
 {id:'zl',name:'Отметка слева, м',type:'number',width:140},
 {id:'zr',name:'Отметка справа, м',type:'number',width:145},
 {id:'it',name:'Уклон верха, ‰',type:'number',width:135},
 {id:'ib',name:'Уклон низа, ‰',type:'number',width:135}
];"""
new_cols="""const defaultColumns=[
 {id:'pk',name:'ПК+',type:'station',width:126},
 {id:'L',name:'L — длина верха, м',type:'number',width:145},
 {id:'i1',name:'i₁ — уклон верха, ‰',type:'number',width:150},
 {id:'h1',name:'h₁ — толщина слоя, м',type:'number',width:150},
 {id:'i2',name:'i₂ — уклон низа, ‰',type:'number',width:150},
 {id:'m',name:'m — заложение откоса',type:'number',width:150},
 {id:'th',name:'Толщина дорожной одежды, м',type:'number',width:165},
 {id:'wl',name:'Ширина слева, м',type:'number',width:140},
 {id:'wr',name:'Ширина справа, м',type:'number',width:145},
 {id:'itL',name:'Уклон верха слева, ‰',type:'number',width:155},
 {id:'itR',name:'Уклон верха справа, ‰',type:'number',width:155},
 {id:'zl',name:'Отметка слева, м',type:'number',width:140},
 {id:'z0',name:'Отметка оси, м',type:'number',width:135},
 {id:'zr',name:'Отметка справа, м',type:'number',width:145},
 {id:'ml',name:'Заложение слева',type:'number',width:140},
 {id:'mr',name:'Заложение справа',type:'number',width:145},
 {id:'ibL',name:'Уклон низа слева, ‰',type:'number',width:155},
 {id:'ibR',name:'Уклон низа справа, ‰',type:'number',width:155},
 {id:'areaL',name:'Площадь слева, м²',type:'number',width:145},
 {id:'areaR',name:'Площадь справа, м²',type:'number',width:145},
 {id:'area',name:'Общая площадь, м²',type:'number',width:155},
 {id:'dist',name:'Расстояние, м',type:'number',width:130},
 {id:'vol',name:'Объём, м³',type:'number',width:125}
];"""
sub(old_cols,new_cols,'default columns')
sub("function setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}render();}",
    "function paintSelection(){document.querySelectorAll('#gridBody td.selected,#gridBody td.active').forEach(td=>td.classList.remove('selected','active'));const b=rangeBounds();for(let r=b.r0;r<=b.r1;r++)for(let c=b.c0;c<=b.c1;c++){const td=$('gridBody').querySelector('td[data-r=\"'+r+'\"][data-c=\"'+c+'\"]');if(td)td.classList.add('selected');}const active=$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]');if(active)active.classList.add('active');$('cellAddress').textContent=address(state.active.r,state.active.c);$('selectionInfo').textContent=selectionLabel();}\nfunction setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}paintSelection();if(!extend)$('formulaInput').value=get(r,c);}",'selection rendering')
sub("function showKeyboard(el){$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
    "function showKeyboard(el){const sign=$('keyboard').querySelector('[data-key=\"sign\"]');const station=state.columns[+el.dataset.c]?.type==='station';sign.dataset.key=station?'stationplus':'sign';sign.textContent=station?'+':'±';$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",'station plus key')
sub("}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='decimal')",
    "}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='stationplus'){if(!v.includes('+')&&v.length)v=v.slice(0,a)+'+'+v.slice(b);}else if(key==='decimal')",'station plus insertion')
def sub(old,new,name):
    global html
    n=html.count(old)
    if n!=1: raise SystemExit(f'{name}: expected one source match, found {n}')
    html=html.replace(old,new)

old_cols="""const defaultColumns=[
 {id:'pk',name:'ПК+',type:'station',width:126},
 {id:'th',name:'Толщина, м',type:'number',width:130},
 {id:'wl',name:'Ширина слева, м',type:'number',width:140},
 {id:'wr',name:'Ширина справа, м',type:'number',width:145},
 {id:'z0',name:'Отметка оси, м',type:'number',width:135},
 {id:'zl',name:'Отметка слева, м',type:'number',width:140},
 {id:'zr',name:'Отметка справа, м',type:'number',width:145},
 {id:'it',name:'Уклон верха, ‰',type:'number',width:135},
 {id:'ib',name:'Уклон низа, ‰',type:'number',width:135}
];"""
new_cols="""const defaultColumns=[
 {id:'pk',name:'ПК+',type:'station',width:126},
 {id:'L',name:'L — длина верха, м',type:'number',width:145},
 {id:'i1',name:'i₁ — уклон верха, ‰',type:'number',width:150},
 {id:'h1',name:'h₁ — толщина слоя, м',type:'number',width:150},
 {id:'i2',name:'i₂ — уклон низа, ‰',type:'number',width:150},
 {id:'m',name:'m — заложение откоса',type:'number',width:150},
 {id:'th',name:'Толщина дорожной одежды, м',type:'number',width:165},
 {id:'wl',name:'Ширина слева, м',type:'number',width:140},
 {id:'wr',name:'Ширина справа, м',type:'number',width:145},
 {id:'itL',name:'Уклон верха слева, ‰',type:'number',width:155},
 {id:'itR',name:'Уклон верха справа, ‰',type:'number',width:155},
 {id:'zl',name:'Отметка слева, м',type:'number',width:140},
 {id:'z0',name:'Отметка оси, м',type:'number',width:135},
 {id:'zr',name:'Отметка справа, м',type:'number',width:145},
 {id:'ml',name:'Заложение слева',type:'number',width:140},
 {id:'mr',name:'Заложение справа',type:'number',width:145},
 {id:'ibL',name:'Уклон низа слева, ‰',type:'number',width:155},
 {id:'ibR',name:'Уклон низа справа, ‰',type:'number',width:155},
 {id:'areaL',name:'Площадь слева, м²',type:'number',width:145},
 {id:'areaR',name:'Площадь справа, м²',type:'number',width:145},
 {id:'area',name:'Общая площадь, м²',type:'number',width:155},
 {id:'dist',name:'Расстояние, м',type:'number',width:130},
 {id:'vol',name:'Объём, м³',type:'number',width:125}
];"""
sub(old_cols,new_cols,'default spreadsheet columns')
sub("function setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}render();}",
    "function paintSelection(){document.querySelectorAll('#gridBody td.selected,#gridBody td.active').forEach(td=>td.classList.remove('selected','active'));const b=rangeBounds();for(let r=b.r0;r<=b.r1;r++)for(let c=b.c0;c<=b.c1;c++){const td=$('gridBody').querySelector('td[data-r=\"'+r+'\"][data-c=\"'+c+'\"]');if(td)td.classList.add('selected');}const active=$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]');if(active)active.classList.add('active');$('cellAddress').textContent=address(state.active.r,state.active.c);$('selectionInfo').textContent=selectionLabel();}\nfunction setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}paintSelection();if(!extend)$('formulaInput').value=get(r,c);}",'non-destructive cell selection')
sub("$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');if(!el)return;activeInput=el;",
    "$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');if(!el)return;snapshot();activeInput=el;",'undo snapshot on edit')
sub("$('gridBody').addEventListener('change',()=>{snapshot();save();});",
    "$('gridBody').addEventListener('change',()=>{save();});",'undo change timing')
sub("function showKeyboard(el){$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
    "function showKeyboard(el){const sign=$('keyboard').querySelector('[data-key=\"sign\"]');const station=state.columns[+el.dataset.c]?.type==='station';sign.dataset.key=station?'stationplus':'sign';sign.textContent=station?'+':'±';$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",'station plus key')
sub("}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='decimal')",
    "}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='stationplus'){if(!v.includes('+')&&v.length)v=v.slice(0,a)+'+'+v.slice(b);}else if(key==='decimal')",'station plus insertion')

# Replace the simple rectangle preview with the established profile geometry.
start=html.index('function updateProfile(){')
end=html.index("$('undo').onclick=",start)
profile=r"""function updateProfile(){
 const r=state.active.r,find=id=>{const c=state.columns.findIndex(x=>x.id===id);return c<0?NaN:valueAt(r,c);};
 const pk=get(r,0);$('profileStation').textContent=pk||'Строка '+(r+1);
 const L=find('L'),i1=find('i1'),h1=find('h1'),i2=find('i2'),m=find('m'),svg=$('profile');
 if(!Number.isFinite(L)||!Number.isFinite(h1)||L<=0||h1<0){svg.innerHTML='<text x="360" y="150" text-anchor="middle" fill="#81939d" font-size="16">Заполни L и h₁ в выбранной строке</text>';$('profileArea').textContent='S = — м²';return;}
 const a=Number.isFinite(i1)?i1:0,bb=Number.isFinite(i2)?i2:0,ratio=Number.isFinite(m)?m:0,root=Math.sqrt(1+(a/1000)**2),b=L/root,d1=L*(a/1000)/root,d2=b*(bb/1000),h2=h1+d2-d1,den=1000-bb*ratio,xr=h2<=0?0:(den===0?NaN:1000*ratio*h2/den),X=h2>0&&ratio!==0&&Number.isFinite(xr)&&xr>0?xr:0,O=X>0?X*Math.sqrt(1+1/(ratio*ratio)):0,delta=(bb/1000)*(b+X),S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2,I1=b,I2=X,I=I1+I2;
 const pts=[[0,0],[b,-d1],[b,-h2-d1],[b+X,-h1-delta],[0,-h1]];
 let xmin=Math.min(...pts.map(p=>p[0]),0),xmax=Math.max(...pts.map(p=>p[0]),1),ymin=Math.min(...pts.map(p=>p[1]),0),ymax=Math.max(...pts.map(p=>p[1]),1);
 const dx=Math.max(.35,(xmax-xmin)*.22),dy=Math.max(.35,(ymax-ymin)*.28);xmin-=dx;xmax+=dx;ymin-=dy;ymax+=dy;
 const sc=Math.min(570/(xmax-xmin),190/(ymax-ymin)),ox=(720-(xmax-xmin)*sc)/2-xmin*sc,oy=(300-(ymax-ymin)*sc)/2+ymax*sc,sx=x=>ox+x*sc,sy=y=>oy-y*sc,pt=p=>sx(p[0])+','+sy(p[1]);
 const line=(p,q,color,w)=>'<line x1="'+sx(p[0])+'" y1="'+sy(p[1])+'" x2="'+sx(q[0])+'" y2="'+sy(q[1])+'" stroke="'+color+'" stroke-width="'+w+'" stroke-linecap="round"/>';
 const lab=(p,q,t,c,below)=>'<text x="'+((sx(p[0])+sx(q[0]))/2)+'" y="'+((sy(p[1])+sy(q[1]))/2+(below?18:-12))+'" text-anchor="middle" fill="'+c+'" font-size="13" font-weight="700" stroke="#fff" stroke-width="3" paint-order="stroke">'+t+'</text>';
 const p0=pts[0],p1=pts[1],p2=pts[2],p3=pts[3],p4=pts[4],valid=h2>0&&ratio!==0&&X>0;
 let html='<line x1="35" y1="'+sy(0)+'" x2="685" y2="'+sy(0)+'" stroke="#d5dfe5" stroke-dasharray="6 6"/><polygon points="'+[p0,p1,p2,p4].map(pt).join(' ')+'" fill="#147d58" fill-opacity=".10"/>';
 if(valid)html+='<polygon points="'+[p1,p2,p3].map(pt).join(' ')+'" fill="#c13e3e" fill-opacity=".12"/>';
 html+=line(p0,p1,'#147d58',5)+line(p0,p4,'#147d58',5)+line(p1,p2,'#c13e3e',4)+line(p4,p2,'#c13e3e',4);
 if(valid)html+=line(p1,p3,'#c13e3e',4)+line(p2,p3,'#c13e3e',4);
 html+=lab(p0,p1,'L = '+formatNum(L)+' м','#147d58',false)+lab(p0,p4,'h₁ = '+formatNum(h1)+' м','#147d58',false);
 if(h2>0)html+=lab(p1,p2,'h₂ = '+formatNum(h2)+' м','#c13e3e',false);
 html+=lab(p4,p2,'I₁ = '+formatNum(I1)+' м','#c13e3e',true);
 if(valid)html+=lab(p2,p3,'I₂ = '+formatNum(I2)+' м','#c13e3e',true)+lab(p1,p3,'O = '+formatNum(O)+' м','#9b3333',false);
 html+='<text x="'+sx((p0[0]+p1[0]+p2[0]+p4[0])/4)+'" y="'+sy((p0[1]+p1[1]+p2[1]+p4[1])/4)+'" text-anchor="middle" fill="#147d58" font-size="14" font-weight="700">S₁ = '+formatNum(S1)+' м²</text>';
 if(valid)html+='<text x="'+sx((p1[0]+p2[0]+p3[0])/3)+'" y="'+sy((p1[1]+p2[1]+p3[1])/3)+'" text-anchor="middle" fill="#9b3333" font-size="13" font-weight="700">S₂ = '+formatNum(S2)+' м²</text>';
 svg.innerHTML=html;$('profileArea').textContent='S = '+formatNum(S)+' м² · I = '+formatNum(I)+' м';
}
"""
html=html[:start]+profile+html[end:]
for required in ['id="grid"','function interpolateRange()','function updateProfile()','STORE=\'poperechnik.sheet.v2\'','data-action="interpolate"']:
    if required not in html: raise SystemExit('Spreadsheet UI validation failed: '+required)
target=root/'app/src/main/assets/www/index.html'; target.write_text(html,encoding='utf-8')
gradle=root/'app/build.gradle'; g=gradle.read_text(encoding='utf-8')
g=re.sub(r'versionCode\s+\d+','versionCode 39',g); g=re.sub(r"versionName\s+'[^']+'","versionName '2.0.0'",g)
if 'versionCode 39' not in g or "versionName '2.0.0'" not in g: raise SystemExit('Gradle metadata update failed')
gradle.write_text(g,encoding='utf-8')
print('Prepared Poperechnik 2.0.0 unified spreadsheet UI')
