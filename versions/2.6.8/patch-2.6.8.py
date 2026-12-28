from pathlib import Path
from PIL import Image, ImageChops
import sys
root=Path(sys.argv[1])

def once(path, old, new, label):
    s=path.read_text(encoding='utf-8')
    n=s.count(old)
    if n!=1: raise SystemExit(f'{label}: expected exactly one match, got {n}')
    path.write_text(s.replace(old,new,1),encoding='utf-8')

hp=root/'app/src/main/assets/www/index.html'
s=hp.read_text(encoding='utf-8')
def rep(old,new,label):
    global s
    n=s.count(old)
    if n!=1: raise SystemExit(f'{label}: expected exactly one match, got {n}')
    s=s.replace(old,new,1)

rep("VERSION='2.6.7'","VERSION='2.6.8'",'html version')
old="function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;const vv=window.visualViewport,ox=vv?vv.offsetLeft:0,oy=vv?vv.offsetTop:0,L=ox+8,T=oy+8,R=ox+(vv?vv.width:window.innerWidth)-8,B=oy+(vv?vv.height:window.innerHeight)-8;menu.style.right='auto';menu.style.bottom='auto';menu.style.transform='none';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,B-T)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right+ox,top=a.top+oy-m.height;if(left+m.width>R)left=a.left+ox-m.width;if(left<L)left=Math.max(L,Math.min(a.right+ox,R-m.width));if(top<T)top=a.bottom+oy;if(top+m.height>B)top=Math.max(T,B-m.height);menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}"
new="""function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;const sx=window.scrollX||document.documentElement.scrollLeft||0,sy=window.scrollY||document.documentElement.scrollTop||0,L=sx+8,T=sy+8,R=sx+document.documentElement.clientWidth-8,B=sy+document.documentElement.clientHeight-8;menu.style.position='absolute';menu.style.right='auto';menu.style.bottom='auto';menu.style.transform='none';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,B-T)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right+sx,top=a.top+sy-m.height;if(left+m.width>R)left=a.left+sx-m.width;if(left<L)left=Math.max(L,Math.min(a.right+sx,R-m.width));if(top<T)top=a.bottom+sy;if(top+m.height>B)top=Math.max(T,B-m.height);menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}"""
rep(old,new,'absolute document menu coordinates')
rep("function scheduleContextMenuReposition(){requestAnimationFrame(()=>{repositionOpenContextMenus();requestAnimationFrame(repositionOpenContextMenus);});}",
    "function scheduleContextMenuReposition(){requestAnimationFrame(()=>{repositionOpenContextMenus();requestAnimationFrame(repositionOpenContextMenus);});}window.addEventListener('scroll',scheduleContextMenuReposition,true);window.addEventListener('resize',scheduleContextMenuReposition);$('gridScroll').addEventListener('scroll',scheduleContextMenuReposition,{passive:true});",
    'menu reflow listeners')
rep("const h=$('gridHead'),b=$('gridBody');h.innerHTML=",
    "const h=$('gridHead'),b=$('gridBody');const hasAnyCompleteRow=state.rows.some((_,r)=>rowInputsComplete(r));$('grid').classList.toggle('hide-computed-columns',!hasAnyCompleteRow);h.innerHTML=",
    'hide all computed columns before first complete row')
rep("header#appHeader img{width:92%!important;max-height:112px!important;height:auto!important;object-fit:contain!important;}",
    "header#appHeader img{width:100%!important;max-height:96px!important;height:auto!important;object-fit:fill!important;}",
    'restore full header width')
rep(".computed-pending{visibility:hidden!important;border-color:transparent!important;background:transparent!important;}",
    "#grid.hide-computed-columns .computed-col{display:none!important;} .computed-pending{visibility:hidden!important;border-color:transparent!important;background:transparent!important;}",
    'hide full computed columns')
rep(".keyboard{bottom:calc(40px + env(safe-area-inset-bottom))!important;}",
    ".keyboard{bottom:0!important;}",
    'keyboard bottom inside inset-adjusted webview')
hp.write_text(s,encoding='utf-8')

gp=root/'app/build.gradle'
g=gp.read_text(encoding='utf-8')
for old,new in [('versionCode 240','versionCode 241'),('versionName "2.6.7"','versionName "2.6.8"')]:
    if g.count(old)!=1: raise SystemExit(f'Gradle marker missing/duplicate: {old}')
    g=g.replace(old,new,1)
gp.write_text(g,encoding='utf-8')

sp=root/'app/src/main/assets/www/sw.js'
once(sp,"const CACHE='poperechnik-v23'","const CACHE='poperechnik-v24'",'service worker cache')

java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
once(java,"v.setPadding(0, topInset, 0, 0);","v.setPadding(0, topInset, 0, insets.getSystemWindowInsetBottom());",'Android bottom navigation inset')

# Increase only the launcher artwork within the same 1024x1024 canvas.
icons=root/'app/src/main/res/drawable-nodpi'
for name in ['ic_launcher.png','ic_launcher_foreground.png','ic_launcher_image.png']:
    p=icons/name
    if not p.exists(): continue
    im=Image.open(p).convert('RGBA')
    bbox=ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,'white')).getbbox()
    if not bbox: raise SystemExit(f'Empty launcher art: {name}')
    art=im.crop(bbox)
    scale=min(880/art.width,880/art.height)
    size=(round(art.width*scale),round(art.height*scale))
    art=art.resize(size,Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(1024,1024),(255,255,255,255))
    canvas.alpha_composite(art,((1024-size[0])//2,(1024-size[1])//2))
    canvas.save(p,optimize=True)

# Header: keep full-width banner, slightly scale down its two foreground elements and lower them.
header=root/'app/src/main/assets/www/header-poperechnik-silver.png'
try:
    import cv2, numpy as np
    im=Image.open(header).convert('RGB')
    arr=np.array(im)
    h,w=arr.shape[:2]
    # Build masks for navy/yellow foreground artwork only, excluding green lower stripe.
    hsv=cv2.cvtColor(arr,cv2.COLOR_RGB2HSV)
    mask=np.zeros((h,w),np.uint8)
    roi=hsv[:int(h*.84),:,:]
    navy=((roi[:,:,0]>90)&(roi[:,:,0]<135)&(roi[:,:,1]>65)&(roi[:,:,2]<170))
    yellow=((roi[:,:,0]>18)&(roi[:,:,0]<42)&(roi[:,:,1]>120)&(roi[:,:,2]>150))
    mask[:int(h*.84),:][navy|yellow]=255
    # Inpaint only the colored drawing/text, leaving silver banner and green strip intact.
    clean=cv2.inpaint(arr,mask,7,cv2.INPAINT_TELEA)
    fg=np.zeros_like(arr); fg[mask>0]=arr[mask>0]
    # Split the wordmark and cross-section sketch into their respective regions.
    for x0,x1,y0,y1,scale,dy in [(65,1285,55,285,.96,5),(1350,2010,35,285,.96,5)]:
        submask=mask[y0:y1,x0:x1]
        ys,xs=np.where(submask>0)
        if len(xs)==0: continue
        xlo,xhi=x0+xs.min(),x0+xs.max()+1
        ylo,yhi=y0+ys.min(),y0+ys.max()+1
        crop=Image.fromarray(arr[ylo:yhi,xlo:xhi]).convert('RGBA')
        cw,ch=crop.size
        nw,nh=max(1,int(cw*scale)),max(1,int(ch*scale))
        crop=crop.resize((nw,nh),Image.Resampling.LANCZOS)
        # Clear original foreground pixels in the clean plate, then place the scaled artwork.
        clean[mask>0]=clean[mask>0]
        base=Image.fromarray(clean).convert('RGBA')
        # only erase the source region's foreground mask
        patch=base.crop((xlo,ylo,xhi,yhi))
        pm=Image.fromarray(submask[ys.min():ys.max()+1,xs.min():xs.max()+1])
        # Composite the new object centered and slightly lower.
        px=xlo+(cw-nw)//2; py=ylo+(ch-nh)//2+dy
        base.alpha_composite(crop,(px,py))
        clean=np.array(base.convert('RGB'))
    Image.fromarray(clean).save(header,optimize=True)
except ImportError:
    print('HEADER_IMAGE_NOTE: cv2/numpy unavailable; kept original banner image')

print('PATCH_268_OK')
