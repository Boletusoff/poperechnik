from pathlib import Path
import sys
root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
gp=root/'app/build.gradle'
h=hp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8')
old="let profileSheetMeta={number:1,total:1};\nfunction drawingFrameAndStampSvg(){const k=1200/297,left=20*k,edge=5*k,right=1200-edge,bottom=848.53-edge,stampW=185*k,stampH=55*k,sx=right-stampW,sy=bottom-stampH;const n=Math.max(1,Number(profileSheetMeta.number)||1),total=Math.max(1,Number(profileSheetMeta.total)||1);const label='Лист '+n+' из '+total;return '<g id=\"drawing-frame\" fill=\"none\" stroke=\"#111\" stroke-width=\"2.2\"><rect x=\"'+left.toFixed(2)+'\" y=\"'+edge.toFixed(2)+'\" width=\"'+(right-left).toFixed(2)+'\" height=\"'+(bottom-edge).toFixed(2)+'\"/><rect x=\"'+sx.toFixed(2)+'\" y=\"'+sy.toFixed(2)+'\" width=\"'+stampW.toFixed(2)+'\" height=\"'+stampH.toFixed(2)+'\"/></g><text x=\"'+(sx+stampW/2).toFixed(2)+'\" y=\"'+(sy+stampH/2+9).toFixed(2)+'\" text-anchor=\"middle\" fill=\"#111\" font-family=\"GOST Type B,Arial,sans-serif\" font-size=\"32\">'+label+'</text>'; }"
assert old in h, 'old stamp renderer not found'
new=r'''let profileSheetMeta={number:1,total:1,station:''};
const stampStorageKey='poperechnik_print_stamp_v1';
const stampDefaults={docCode:'1234567890',lit:'',mass:'',scale:'',change:'',changeSheet:'',changeDoc:'',changeSign:'',changeDate:'',developer:'Боровиков В.С.',developerSign:'',developerDate:'',reviewer:'Боровиков В.С.',reviewerSign:'',reviewerDate:'',techControl:'',techControlSign:'',techControlDate:'',normControl:'',normControlSign:'',normControlDate:'',approved:'',approvedSign:'',approvedDate:'',title:'Поперечный профиль земляного полотна'};
let printStampData={...stampDefaults};
try{const saved=JSON.parse(localStorage.getItem(stampStorageKey)||'{}');if(saved&&typeof saved==='object')printStampData={...printStampData,...saved};}catch(e){}
const stampFields=[['docCode','Обозначение документа'],['lit','Литера'],['mass','Масса'],['scale','Масштаб'],['change','Изм.'],['changeSheet','Лист (изм.)'],['changeDoc','№ документа (изм.)'],['changeSign','Подпись (изм.)'],['changeDate','Дата (изм.)'],['developer','Разработал'],['developerSign','Подпись разработчика'],['developerDate','Дата разработчика'],['reviewer','Проверил'],['reviewerSign','Подпись проверяющего'],['reviewerDate','Дата проверки'],['techControl','Технический контроль'],['techControlSign','Подпись техконтроля'],['techControlDate','Дата техконтроля'],['normControl','Нормоконтроль'],['normControlSign','Подпись нормоконтроля'],['normControlDate','Дата нормоконтроля'],['approved','Утвердил'],['approvedSign','Подпись утверждения'],['approvedDate','Дата утверждения'],['title','Наименование документа']];
function openStampEditor(){const rows=stampFields.map(([key,label])=>'<label class="stamp-edit-field"><span>'+label+'</span><input data-stamp-key="'+key+'" value="'+esc(printStampData[key]||'')+'"></label>').join('');showModal('<h3>Заполнение штампа</h3><p class="print-batch-intro">Пикетаж и номера листов подставляются автоматически из выбранного перечня.</p><div class="stamp-edit-grid">'+rows+'</div><div class="modal-actions"><button class="tool" data-cancel>Отмена</button><button class="tool primary" id="saveStampData">Сохранить</button></div>');$('saveStampData').onclick=()=>{const next={...printStampData};$('modal').querySelectorAll('[data-stamp-key]').forEach(el=>next[el.dataset.stampKey]=el.value.trim());printStampData=next;try{localStorage.setItem(stampStorageKey,JSON.stringify(printStampData));}catch(e){}closeModal();updateProfile();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;toast('Данные штампа сохранены.');};}
function stampText(x,y,value,size=12,anchor='middle',weight=400){return '<text x="'+x.toFixed(2)+'" y="'+y.toFixed(2)+'" text-anchor="'+anchor+'" dominant-baseline="middle" fill="#111" font-family="GOST Type B,Arial,sans-serif" font-size="'+size+'" font-weight="'+weight+'">'+esc(String(value??''))+'</text>';}
function drawingFrameAndStampSvg(){
 const k=1200/297,left=20*k,edge=5*k,right=1200-edge,bottom=848.53-edge;
 const n=Math.max(1,Number(profileSheetMeta.number)||1),total=Math.max(1,Number(profileSheetMeta.total)||1),station=profileSheetMeta.station||'ПК —';
 const line=(x1,y1,x2,y2,w=1.35)=>'<line x1="'+x1.toFixed(2)+'" y1="'+y1.toFixed(2)+'" x2="'+x2.toFixed(2)+'" y2="'+y2.toFixed(2)+'" stroke="#111" stroke-width="'+w+'"/>';
 const rect=(x,y,w,h,sw=2.2)=>'<rect x="'+x.toFixed(2)+'" y="'+y.toFixed(2)+'" width="'+w.toFixed(2)+'" height="'+h.toFixed(2)+'" fill="none" stroke="#111" stroke-width="'+sw+'"/>';
 let out='<g id="drawing-frame">'+rect(left,edge,right-left,bottom-edge)+'</g>';
 if(n===1){
  const W=185*k,H=55*k,x=right-W,y=bottom-H,wl=60*k,wm=70*k,wr=W-wl-wm,row=H/7,head=10*k;
  out+='<g id="first-sheet-stamp">'+rect(x,y,W,H,2.4)+line(x+wl,y,x+wl,y+H)+line(x+wl+wm,y,x+wl+wm,y+H)+line(x+wl,y+head,x+W,y+head);
  for(let i=1;i<7;i++)out+=line(x,y+i*row,x+wl,y+i*row);
  const cw=wl/5;for(let i=1;i<5;i++)out+=line(x+i*cw,y,x+i*cw,y+H);
  out+=line(x+wl+wm,y+head+10*k,x+W,y+head+10*k)+line(x+wl+wm+wr/3,y+head,x+wl+wm+wr/3,y+head+10*k)+line(x+wl+wm+2*wr/3,y+head,x+wl+wm+2*wr/3,y+head+10*k);
  out+=line(x+wl+wm,y+head+17*k,x+W,y+head+17*k)+line(x+wl+wm+wr*.40,y+head+10*k,x+wl+wm+wr*.40,y+head+17*k)+line(x+wl+wm+wr*.72,y+head+10*k,x+wl+wm+wr*.72,y+head+17*k);
  const lab=['Изм.','Лист','№ докум.','Подп.','Дата'];lab.forEach((v,i)=>out+=stampText(x+(i+.5)*cw,y+row*.27,v,8));
  const hv=[printStampData.change,printStampData.changeSheet,printStampData.changeDoc,printStampData.changeSign,printStampData.changeDate];hv.forEach((v,i)=>out+=stampText(x+(i+.5)*cw,y+row*.72,v||'',8));
  const roles=[['Разраб.',printStampData.developer,'',printStampData.developerSign,printStampData.developerDate],['Пров.',printStampData.reviewer,'',printStampData.reviewerSign,printStampData.reviewerDate],['Т. контр.',printStampData.techControl,'',printStampData.techControlSign,printStampData.techControlDate],['Н. контр.',printStampData.normControl,'',printStampData.normControlSign,printStampData.normControlDate],['Утв.',printStampData.approved,'',printStampData.approvedSign,printStampData.approvedDate]];
  roles.forEach((a,i)=>{const yy=y+(i+1.5)*row;a.forEach((v,j)=>out+=stampText(x+(j+.5)*cw,yy,v||'',j===0?8:9));});
  out+=stampText(x+wl+wm/2,y+head/2,printStampData.docCode,20)+stampText(x+wl+wm+wr/6,y+head+5*k,'Лит. '+(printStampData.lit||''),9)+stampText(x+wl+wm+wr/2,y+head+5*k,'Масса '+(printStampData.mass||''),9)+stampText(x+wl+wm+wr*5/6,y+head+5*k,'Масштаб '+(printStampData.scale||''),9);
  out+=stampText(x+wl+wm/2,y+head+13.5*k,printStampData.title,14)+stampText(x+wl+wm+wr*.2,y+head+13.5*k,'Лист 1',10)+stampText(x+wl+wm+wr*.57,y+head+13.5*k,'Листов '+total,10);
  out+=stampText(x+wl+wm/2,y+H-3*k,station,16,'middle',600)+'</g>';
 }else{
  const x=left,y=bottom-17*k,W=right-left,H=17*k,wl=70*k,wr=11*k,wm=W-wl-wr;
  out+='<g id="continuation-sheet-stamp">'+rect(x,y,W,H,2.4)+line(x+wl,y,x+wl,y+H)+line(x+wl+wm,y,x+wl+wm,y+H)+line(x+wl,y+H-5*k,x+wl+wm,y+H-5*k);
  const labels=['Изм.','Лист','№ докум.','Подп.','Дата'],cw=wl/5;labels.forEach((v,i)=>{out+=line(x+(i+1)*cw,y,x+(i+1)*cw,y+H)+stampText(x+(i+.5)*cw,y+H-2.5*k,v,9);});
  const vals=[printStampData.change,printStampData.changeSheet,printStampData.changeDoc,printStampData.changeSign,printStampData.changeDate];vals.forEach((v,i)=>out+=stampText(x+(i+.5)*cw,y+H-8.2*k,v||'',10));
  out+=stampText(x+wl+wm/2,y+H/2-2,station,23,'middle',600)+stampText(x+wl+wm+wr/2,y+H*.28,'Лист',10)+stampText(x+wl+wm+wr/2,y+H*.72,String(n),13,'middle',600)+'</g>';
 }
 return out;
}'''
h=h.replace(old,new)
old_nav="function navigateProfile(delta){const rows=activeProfileRows();if(!rows.length)return;let pos=rows.indexOf(state.active.r);if(pos<0){pos=rows.findIndex(i=>i>=state.active.r);if(pos<0)pos=rows.length-1;}const target=pos+delta;if(target<0||target>=rows.length)return;state.active={r:rows[target],c:state.active.c};state.range={r0:rows[target],r1:rows[target],c0:state.active.c,c1:state.active.c};render();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;refreshProfileNavigation();}"
new_nav="function navigateProfile(delta){const rows=activeProfileRows();if(!rows.length)return;let pos=rows.indexOf(state.active.r);if(pos<0){pos=rows.findIndex(i=>i>=state.active.r);if(pos<0)pos=rows.length-1;}const target=pos+delta;if(target<0||target>=rows.length)return;state.active={r:rows[target],c:state.active.c};state.range={r0:rows[target],r1:rows[target],c0:state.active.c,c1:state.active.c};profileSheetMeta={number:target+1,total:rows.length,station:'ПК '+formatStation(parseStation(get(rows[target],0)))};render();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;refreshProfileNavigation();}"
assert old_nav in h;h=h.replace(old_nav,new_nav)
old_open="function openProfilePreview(){profileSheetMeta={number:Math.max(1,activeProfileRows().indexOf(state.active.r)+1),total:Math.max(1,activeProfileRows().length)};updateProfile();"
new_open="function openProfilePreview(){const rows=activeProfileRows(),pos=Math.max(0,rows.indexOf(state.active.r));profileSheetMeta={number:pos+1,total:Math.max(1,rows.length),station:'ПК '+formatStation(parseStation(get(state.active.r,0)))};updateProfile();"
assert old_open in h;h=h.replace(old_open,new_open)
old_print="profileSheetMeta={number:i+1,total:ordered.length};updateProfile();"
new_print="profileSheetMeta={number:i+1,total:ordered.length,station:'ПК '+formatStation(item.station)};updateProfile();"
assert old_print in h;h=h.replace(old_print,new_print)
old_dim="const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=Math.max(A.y,B.y)+offset,t=BASE*.3,sw=Math.max(1,scale*.005);"
new_dim="const overallDim=(a,b,label,y)=>{const A=xy(a),B=xy(b),t=BASE*.3,sw=Math.max(1,scale*.005);"
assert old_dim in h;h=h.replace(old_dim,new_dim)
old_calls="if(leftActive)out+=overallDim(leftSlope?XL:TL,BC,n2(M),overallOffset);\nif(rightActive)out+=overallDim(BC,rightSlope?XR:TR,n2(N),overallOffset);"
new_calls="const bottomDimY=Math.max(geomBottom+overallOffset,xy(leftActive?(leftSlope?XL:TL):TC).y+overallOffset,xy(rightActive?(rightSlope?XR:TR):TC).y+overallOffset);\nif(leftActive)out+=overallDim(leftSlope?XL:TL,BC,n2(M),bottomDimY);\nif(rightActive)out+=overallDim(BC,rightSlope?XR:TR,n2(N),bottomDimY);"
assert old_calls in h;h=h.replace(old_calls,new_calls)
old_head='<div class="profile-preview-head"><h2 id="profilePreviewTitle">Поперечник</h2></div>'
new_head='<div class="profile-preview-head"><h2 id="profilePreviewTitle">Поперечник</h2><button class="tool stamp-edit-trigger" id="stampEditButton" type="button">Штамп</button></div>'
assert old_head in h;h=h.replace(old_head,new_head)
old_event="$('profilePrintButton').addEventListener('click',openBatchPrintMenu);"
new_event="$('profilePrintButton').addEventListener('click',openBatchPrintMenu);$('stampEditButton').addEventListener('click',openStampEditor);"
assert old_event in h;h=h.replace(old_event,new_event)
css='''\n/* 2.8.36: editable GOST title-block fields */\n.stamp-edit-trigger{position:relative!important;z-index:3;margin-left:auto;min-width:76px;height:34px;padding:0 12px!important;font-family:"GOST Type B",sans-serif!important;}\n.stamp-edit-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;max-height:min(62vh,520px);overflow:auto;padding:2px 3px 8px;}\n.stamp-edit-field{display:flex;flex-direction:column;gap:3px;min-width:0;font-size:12px;color:var(--muted,#66717a);}\n.stamp-edit-field input{width:100%;min-width:0;box-sizing:border-box;font-family:"GOST Type B",sans-serif!important;}\n@media(max-width:520px){.stamp-edit-grid{grid-template-columns:1fr;}}\n'''
assert '2.8.36: editable GOST title-block fields' not in h
h=h.replace('</style>\n\n</head>',css+'</style>\n\n</head>')
assert "versionCode 289" in g and "versionName '2.8.35'" in g and "VERSION='2.8.35'" in h
g=g.replace('versionCode 289','versionCode 290').replace("versionName '2.8.35'","versionName '2.8.36'")
h=h.replace("VERSION='2.8.35'","VERSION='2.8.36'")
hp.write_text(h,encoding='utf-8');gp.write_text(g,encoding='utf-8')
print('2.8.36 stamp and dimension patch applied')
