from pathlib import Path
import re,sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
gradle=root/'app/build.gradle'
s=html.read_text(encoding='utf-8')
g=gradle.read_text(encoding='utf-8')
assert "VERSION='2.8.44'" in s
assert re.search(r'versionCode\s+298\b',g)
assert 'versionName "2.8.44"' in g

# Preview zoom: reserve scrollable travel room on all four sides after zooming.
old="""function applyProfilePreviewZoom(){const {body,stage,sheet}=profilePreviewElements();if(!profilePreviewBaseWidth){const b=profilePreviewBaseSize();profilePreviewBaseWidth=b.width;profilePreviewBaseHeight=b.height;}const width=profilePreviewBaseWidth*profilePreviewZoom,height=profilePreviewBaseHeight*profilePreviewZoom;stage.style.setProperty('--preview-stage-width',Math.max(body.clientWidth-16,width)+'px');stage.style.setProperty('--preview-stage-height',Math.max(body.clientHeight-16,height)+'px');sheet.style.setProperty('--preview-sheet-width',width+'px');sheet.style.setProperty('--preview-sheet-height',height+'px');}"""
new="""function applyProfilePreviewZoom(){const {body,stage,sheet}=profilePreviewElements();if(!profilePreviewBaseWidth){const b=profilePreviewBaseSize();profilePreviewBaseWidth=b.width;profilePreviewBaseHeight=b.height;}const width=profilePreviewBaseWidth*profilePreviewZoom,height=profilePreviewBaseHeight*profilePreviewZoom;const panRoom=profilePreviewZoom>1.001?1:0;stage.style.setProperty('--preview-stage-width',Math.max(body.clientWidth-16,width)+panRoom*body.clientWidth+'px');stage.style.setProperty('--preview-stage-height',Math.max(body.clientHeight-16,height)+panRoom*body.clientHeight+'px');sheet.style.setProperty('--preview-sheet-width',width+'px');sheet.style.setProperty('--preview-sheet-height',height+'px');}"""
assert s.count(old)==1,'preview zoom sizing function not found or ambiguous'
s=s.replace(old,new,1)

old="""window.nativePreviewPan=(dx,dy)=>{if(!$('profilePreview').classList.contains('open'))return;const {body}=profilePreviewElements();body.scrollLeft=Math.max(0,Math.min(body.scrollWidth-body.clientWidth,body.scrollLeft-dx));body.scrollTop=Math.max(0,Math.min(body.scrollHeight-body.clientHeight,body.scrollTop-dy));};"""
new="""window.nativePreviewPan=(dx,dy)=>{if(!$('profilePreview').classList.contains('open'))return;const {body}=profilePreviewElements();const maxX=Math.max(0,body.scrollWidth-body.clientWidth),maxY=Math.max(0,body.scrollHeight-body.clientHeight);body.scrollTo({left:Math.max(0,Math.min(maxX,body.scrollLeft-dx)),top:Math.max(0,Math.min(maxY,body.scrollTop-dy)),behavior:'instant'});};"""
assert s.count(old)==1,'preview pan function not found or ambiguous'
s=s.replace(old,new,1)

# Sort all eligible profiles by actual picketage for navigation and sheet numbering.
old="function activeProfileRows(){return state.rows.map((_,i)=>i).filter(i=>rowInputsComplete(i));}"
new="function activeProfileRows(){return state.rows.map((_,i)=>i).filter(i=>rowInputsComplete(i)).sort((a,b)=>parseStation(get(a,0))-parseStation(get(b,0))||a-b);}"
assert s.count(old)==1,'active profile list not found or ambiguous'
s=s.replace(old,new,1)
old="""function navigateProfile(delta){const rows=activeProfileRows();if(!rows.length)return;let pos=rows.indexOf(state.active.r);if(pos<0){pos=rows.findIndex(i=>i>=state.active.r);if(pos<0)pos=rows.length-1;}const target=pos+delta;if(target<0||target>=rows.length)return;state.active={r:rows[target],c:state.active.c};state.range={r0:rows[target],r1:rows[target],c0:state.active.c,c1:state.active.c};render();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;refreshProfileNavigation();}"""
new="""function navigateProfile(delta){const rows=activeProfileRows();if(!rows.length)return;let pos=rows.indexOf(state.active.r);if(pos<0){pos=rows.findIndex(i=>i>=state.active.r);if(pos<0)pos=rows.length-1;}const target=pos+delta;if(target<0||target>=rows.length)return;state.active={r:rows[target],c:state.active.c};state.range={r0:rows[target],r1:rows[target],c0:state.active.c,c1:state.active.c};profileSheetMeta={number:target+1,total:rows.length};render();updateProfile();$('profilePreviewSvg').innerHTML=$('profile').innerHTML;refreshProfileNavigation();}"""
assert s.count(old)==1,'profile navigation function not found or ambiguous'
s=s.replace(old,new,1)

# Keep the two overall dimension lines on one shared horizontal level.
old="""const overallDim=(a,b,label,offset)=>{const A=xy(a),B=xy(b),y=Math.max(A.y,B.y)+offset,t=BASE*.3,sw=Math.max(1,scale*.005);const tick=x=>'<line x1="'+(x-t)+'" y1="'+(y+t)+'" x2="'+(x+t)+'" y2="'+(y-t)+'" stroke="#222" stroke-width="'+sw+'"/>';return '<g fill="none" stroke="#333" stroke-width="'+sw+'"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+t)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+t)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-BASE*.7,label,BASE);};"""
new="""const overallDim=(a,b,label,y)=>{const A=xy(a),B=xy(b),t=BASE*.3,sw=Math.max(1,scale*.005);const tick=x=>'<line x1="'+(x-t)+'" y1="'+(y+t)+'" x2="'+(x+t)+'" y2="'+(y-t)+'" stroke="#222" stroke-width="'+sw+'"/>';return '<g fill="none" stroke="#333" stroke-width="'+sw+'"><line x1="'+A.x+'" y1="'+(A.y+4)+'" x2="'+A.x+'" y2="'+(y+t)+'"/><line x1="'+B.x+'" y1="'+(B.y+4)+'" x2="'+B.x+'" y2="'+(y+t)+'"/><line x1="'+A.x+'" y1="'+y+'" x2="'+B.x+'" y2="'+y+'"/></g>'+tick(A.x)+tick(B.x)+txt((A.x+B.x)/2,y-BASE*.7,label,BASE);};"""
assert s.count(old)==1,'overall dimension renderer not found or ambiguous'
s=s.replace(old,new,1)
old="""const overallOffset=Math.max(3.2*BASE,Math.min(5*BASE,590-geomBottom-5*BASE));
if(leftActive)out+=overallDim(leftSlope?XL:TL,BC,n2(M),overallOffset);
if(rightActive)out+=overallDim(BC,rightSlope?XR:TR,n2(N),overallOffset);"""
new="""const overallOffset=Math.max(3.2*BASE,Math.min(5*BASE,590-geomBottom-5*BASE)),overallDimY=geomBottom+overallOffset;
if(leftActive)out+=overallDim(leftSlope?XL:TL,BC,n2(M),overallDimY);
if(rightActive)out+=overallDim(BC,rightSlope?XR:TR,n2(N),overallDimY);"""
assert s.count(old)==1,'overall dimension calls not found or ambiguous'
s=s.replace(old,new,1)

# Move the complete profile drawing as one group to the centre of the frame's inner area.
old="svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=drawingFrameAndStampSvg()+out;$('profileArea').textContent='';"
new="svg.setAttribute('viewBox','0 0 1200 848.53');svg.innerHTML=drawingFrameAndStampSvg()+'<g id=\"profile-drawing-group\" transform=\"translate(30.3 0)\">'+out+'</g>';$('profileArea').textContent='';"
assert s.count(old)==1,'profile SVG assembly not found or ambiguous'
s=s.replace(old,new,1)

s=s.replace("VERSION='2.8.44'","VERSION='2.8.45'",1)
g=re.sub(r'versionCode\s+298\b','versionCode 299',g,count=1)
g=re.sub(r'versionName\s+["\']2\.8\.44["\']','versionName "2.8.45"',g,count=1)
html.write_text(s,encoding='utf-8');gradle.write_text(g,encoding='utf-8')
assert "VERSION='2.8.45'" in s and re.search(r'versionCode\s+299\b',g) and 'versionName "2.8.45"' in g
assert "transform=\"translate(30.3 0)\"" in s
assert "overallDim(BC,rightSlope?XR:TR,n2(N),overallDimY)" in s
assert "parseStation(get(a,0))-parseStation(get(b,0))" in s
assert "panRoom=profilePreviewZoom>1.001?1:0" in s
print('2.8.45 patch applied: four-way preview pan room, frame-relative whole-drawing centering, shared dimension-line level, sorted automatic sheet numbering')
