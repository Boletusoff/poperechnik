from pathlib import Path
import sys
root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
s=hp.read_text(encoding='utf-8')
old='const leftActive=!(B===0&&oL===0),rightActive=!(C===0&&oR===0),leftSlope=oL!==0,rightSlope=oR!==0;'
new="const slopeRatioL=v('slopeL'),slopeRatioR=v('slopeR');\n const leftActive=!(B===0&&slopeRatioL===0),rightActive=!(C===0&&slopeRatioR===0),leftSlope=leftActive&&slopeRatioL!==0&&M>bL+1e-9,rightSlope=rightActive&&slopeRatioR!==0&&N>bR+1e-9;"
assert s.count(old)==1, 'slope predicate marker mismatch'
s=s.replace(old,new,1)
old=" let out=txt(600,Math.max(28,geomTop-3.1*BASE),Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,500);"
new=" const titleY=Math.max(28,geomTop-3.1*BASE);\n let out=txt(600,titleY,Number.isFinite(pk)?'ПК'+formatStation(pk):'ПК —',BASE*1.35,0,500);\n const axisX=sx(0),axisStart=titleY+1.35*BASE,axisEnd=Math.min(840,geomBottom+Math.max(3.2*BASE,Math.min(5*BASE,848.53-geomBottom-5*BASE))+1.6*BASE);\n out+='<line x1=\"'+axisX+'\" y1=\"'+axisStart+'\" x2=\"'+axisX+'\" y2=\"'+axisEnd+'\" stroke=\"#555\" stroke-width=\"'+Math.max(1.2,scale*.008)+'\" stroke-dasharray=\"8 8\"/>';"
assert s.count(old)==1, 'axis insertion marker mismatch'
s=s.replace(old,new,1)
old='.profile-preview-navigation button[hidden]{display:none!important;}\n</style>'
new='''.profile-preview-navigation button[hidden]{display:none!important;}
/* 2.8.22: JS-controlled A4 dimensions must override earlier !important auto sizing. */
.profile-preview-stage{width:var(--preview-stage-width,100%)!important;height:var(--preview-stage-height,100%)!important;min-width:0!important;min-height:0!important;flex:0 0 auto!important;}
.profile-preview-sheet{width:var(--preview-sheet-width,auto)!important;height:var(--preview-sheet-height,auto)!important;max-width:none!important;max-height:none!important;flex:0 0 auto!important;}
</style>'''
assert s.count(old)==1, 'preview CSS insertion marker mismatch'
s=s.replace(old,new,1)
old="function applyProfilePreviewZoom(){const {body,stage,sheet}=profilePreviewElements();if(!profilePreviewBaseWidth){const b=profilePreviewBaseSize();profilePreviewBaseWidth=b.width;profilePreviewBaseHeight=b.height;}const width=profilePreviewBaseWidth*profilePreviewZoom,height=profilePreviewBaseHeight*profilePreviewZoom;stage.style.width=Math.max(body.clientWidth-16,width)+'px';stage.style.height=Math.max(body.clientHeight-16,height)+'px';sheet.style.width=width+'px';sheet.style.height=height+'px';}"
new="function applyProfilePreviewZoom(){const {body,stage,sheet}=profilePreviewElements();if(!profilePreviewBaseWidth){const b=profilePreviewBaseSize();profilePreviewBaseWidth=b.width;profilePreviewBaseHeight=b.height;}const width=profilePreviewBaseWidth*profilePreviewZoom,height=profilePreviewBaseHeight*profilePreviewZoom;stage.style.setProperty('--preview-stage-width',Math.max(body.clientWidth-16,width)+'px');stage.style.setProperty('--preview-stage-height',Math.max(body.clientHeight-16,height)+'px');sheet.style.setProperty('--preview-sheet-width',width+'px');sheet.style.setProperty('--preview-sheet-height',height+'px');}"
assert s.count(old)==1, 'zoom function marker mismatch'
s=s.replace(old,new,1)
old="const {stage,sheet}=profilePreviewElements();stage.style.width='';stage.style.height='';sheet.style.width='';sheet.style.height='';}"
new="const {stage,sheet}=profilePreviewElements();for(const [el,key] of [[stage,'--preview-stage-width'],[stage,'--preview-stage-height'],[sheet,'--preview-sheet-width'],[sheet,'--preview-sheet-height']])el.style.removeProperty(key);}"
assert s.count(old)==1, 'zoom reset marker mismatch'
s=s.replace(old,new,1)
hp.write_text(s,encoding='utf-8')
gp=root/'app/build.gradle'
g=gp.read_text(encoding='utf-8')
assert 'versionCode 275' in g and 'versionName "2.8.21"' in g
gp.write_text(g.replace('versionCode 275','versionCode 276',1).replace('versionName "2.8.21"','versionName "2.8.22"',1),encoding='utf-8')
print('Applied 2.8.22 patch')