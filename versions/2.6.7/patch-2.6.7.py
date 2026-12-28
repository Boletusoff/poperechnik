from pathlib import Path
from PIL import Image, ImageChops
import sys

root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
s=hp.read_text(encoding='utf-8')
def rep(old,new,label):
    global s
    n=s.count(old)
    if n!=1: raise SystemExit(f'{label}: expected 1 match, got {n}')
    s=s.replace(old,new,1)

rep("VERSION='2.6.6'","VERSION='2.6.7'",'HTML version')
old="function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;menu.style.right='auto';menu.style.bottom='auto';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,window.innerHeight-16)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right,top=a.top-m.height;const vw=window.visualViewport?.width||window.innerWidth,vh=window.visualViewport?.height||window.innerHeight;left=Math.max(8,Math.min(left,vw-m.width-8));top=Math.max(8,Math.min(top,vh-m.height-8));menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}"
new="""function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;const vv=window.visualViewport,ox=vv?vv.offsetLeft:0,oy=vv?vv.offsetTop:0,L=ox+8,T=oy+8,R=ox+(vv?vv.width:window.innerWidth)-8,B=oy+(vv?vv.height:window.innerHeight)-8;menu.style.right='auto';menu.style.bottom='auto';menu.style.transform='none';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,B-T)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right+ox,top=a.top+oy-m.height;if(left+m.width>R)left=a.left+ox-m.width;if(left<L)left=Math.max(L,Math.min(a.right+ox,R-m.width));if(top<T)top=a.bottom+oy;if(top+m.height>B)top=Math.max(T,B-m.height);menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}"""
rep(old,new,'menu positioning')
old="function positionAnchoredModal(anchor){if(anchor&&anchor.isConnected)anchoredModalCell=anchor;const target=anchoredModalCell;if(!target||!target.isConnected)return;const back=$('modalBack'),modal=$('modal');back.classList.add('anchored');modal.classList.add('anchored');modal.style.left='0px';modal.style.top='0px';const a=target.getBoundingClientRect(),m=modal.getBoundingClientRect(),vw=window.visualViewport?.width||window.innerWidth,vh=window.visualViewport?.height||window.innerHeight;let left=a.left,top=a.top;left=Math.max(8,Math.min(left,vw-m.width-8));top=Math.max(8,Math.min(top,vh-m.height-8));modal.style.left=Math.round(left)+'px';modal.style.top=Math.round(top)+'px';}"
new="""function positionAnchoredModal(anchor){if(anchor&&anchor.isConnected)anchoredModalCell=anchor;const target=anchoredModalCell;if(!target||!target.isConnected)return;const vv=window.visualViewport,ox=vv?vv.offsetLeft:0,oy=vv?vv.offsetTop:0,L=ox+8,T=oy+8,R=ox+(vv?vv.width:window.innerWidth)-8,B=oy+(vv?vv.height:window.innerHeight)-8;const back=$('modalBack'),modal=$('modal');back.classList.add('anchored');modal.classList.add('anchored');modal.style.left='0px';modal.style.top='0px';const a=target.getBoundingClientRect(),m=modal.getBoundingClientRect();let left=a.right+ox,top=a.bottom+oy;if(left+m.width>R)left=Math.max(L,R-m.width);if(top+m.height>B)top=Math.max(T,B-m.height);modal.style.left=Math.round(left)+'px';modal.style.top=Math.round(top)+'px';}"""
rep(old,new,'format dialog positioning')
rep("{anchor:$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]')}",
    "{anchor:$('selectAllCorner')}",'fixed formatting anchor')
rep("window.addEventListener('resize',()=>{if($('modalBack')?.classList.contains('anchored'))positionAnchoredModal();});",
    "function repositionAnchoredFormatting(){if($('modalBack')?.classList.contains('anchored'))positionAnchoredModal();}window.addEventListener('resize',repositionAnchoredFormatting);if(window.visualViewport){window.visualViewport.addEventListener('resize',repositionAnchoredFormatting);window.visualViewport.addEventListener('scroll',repositionAnchoredFormatting);}$('gridScroll').addEventListener('scroll',repositionAnchoredFormatting,{passive:true});",
    'format dialog listeners')
rep("let cl=isSelected(r,i)?'selected':'';if(state.active.r===r&&state.active.c===i)cl+=' active';const bnd=rangeBounds()",
    "let cl=isSelected(r,i)?'selected':'';if(state.active.r===r&&state.active.c===i)cl+=' active';if(c.computed&&!rowInputsComplete(r))cl+=' computed-pending';const bnd=rangeBounds()",
    'hide incomplete formula cells')
old="function rowInputsComplete(r){const required=['widthL','widthR','crossL','crossR','elevAxis','slopeL','slopeR','th','topSlopeL','topSlopeR'];return required.every(id=>{const i=state.columns.findIndex(x=>x.id===id);return i>=0&&String(get(r,i)).trim()!==''&&Number.isFinite(parseNum(get(r,i)));});}"
new="function rowInputsComplete(r){const p=state.columns.findIndex(x=>x.id==='pk');if(p<0||!Number.isFinite(parseStation(get(r,p))))return false;const required=['widthL','widthR','crossL','crossR','elevAxis','slopeL','slopeR','th','topSlopeL','topSlopeR'];return required.every(id=>{const i=state.columns.findIndex(x=>x.id===id);return i>=0&&String(get(r,i)).trim()!==''&&Number.isFinite(parseNum(get(r,i)));});}"
rep(old,new,'complete row criteria')
css = r'''
/* 2.6.7 corrections from phone testing feedback. */
.context{transform:none!important;left:auto;right:auto;padding-right:26px!important;}
.context .context-rail{right:1px!important;width:22px!important;min-width:22px!important;height:34px!important;min-height:34px!important;top:50%!important;bottom:auto!important;transform:translateY(-50%)!important;padding:0!important;margin:0!important;border:0!important;border-radius:0 7px 7px 0!important;background:#355468!important;display:flex!important;align-items:center!important;justify-content:center!important;}
.context .context-rail::before{content:'‹';display:block;color:#fff;font:700 25px/1 Arial,sans-serif;text-align:center;}
.context .context-rail span{display:none!important;}
.context.icons-only .context-rail::before{content:'›';}
.context.icons-only{padding-right:26px!important;width:64px!important;min-width:64px!important;max-width:64px!important;}
.context.icons-only .context-grid{display:flex!important;flex-direction:column!important;flex-wrap:nowrap!important;align-items:center!important;width:32px!important;max-width:32px!important;}
.context.icons-only button{width:32px!important;min-width:32px!important;height:32px!important;min-height:32px!important;flex:0 0 32px!important;}
.context.icons-only .context-rail{width:22px!important;min-width:22px!important;height:34px!important;min-height:34px!important;}
.computed-pending{visibility:hidden!important;border-color:transparent!important;background:transparent!important;}
header#appHeader img{width:92%!important;max-height:112px!important;height:auto!important;object-fit:contain!important;}
.keyboard{bottom:calc(40px + env(safe-area-inset-bottom))!important;}
'''
if '2.6.7 corrections from phone testing feedback' in s: raise SystemExit('patch already applied')
rep('</style>',css+'\n</style>','2.6.7 CSS')
hp.write_text(s,encoding='utf-8')

gp=root/'app/build.gradle'
g=gp.read_text(encoding='utf-8').replace('versionCode 239','versionCode 240').replace('versionName "2.6.6"','versionName "2.6.7"')
if 'versionCode 240' not in g or 'versionName "2.6.7"' not in g: raise SystemExit('Gradle version update failed')
gp.write_text(g,encoding='utf-8')
sp=root/'app/src/main/assets/www/sw.js'
sw=sp.read_text(encoding='utf-8').replace("const CACHE='poperechnik-v22'","const CACHE='poperechnik-v23'")
if 'poperechnik-v23' not in sw: raise SystemExit('service worker cache update failed')
sp.write_text(sw,encoding='utf-8')

icons=root/'app/src/main/res/drawable-nodpi'
for name in ['ic_launcher.png','ic_launcher_foreground.png','ic_launcher_image.png']:
    p=icons/name
    im=Image.open(p).convert('RGBA')
    bbox=ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,'white')).getbbox()
    if not bbox: raise SystemExit(f'Empty launcher art: {name}')
    art=im.crop(bbox)
    scale=min(800/art.width,800/art.height)
    size=(round(art.width*scale),round(art.height*scale))
    art=art.resize(size,Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(1024,1024),(255,255,255,255))
    canvas.alpha_composite(art,((1024-size[0])//2,(1024-size[1])//2))
    canvas.save(p,optimize=True)
print('PATCH_OK')
