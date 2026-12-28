from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
root=Path(sys.argv[1])
S=1024
im=Image.new("RGB",(S,S),(5,35,78))
px=im.load()
# Silver brushed header, clean square edges.
for y in range(0,290):
    base=int(222-10*y/290)
    for x in range(S):
        grain=((x*17+y*31)%9)-4
        v=max(0,min(255,base+grain))
        px[x,y]=(v,min(255,v+2),min(255,v+5))
# Subtle brushed horizontal lines
d=ImageDraw.Draw(im)
for y in range(4,286,5):
    d.line((0,y,1023,y),fill=(min(255,222+(y%7)),min(255,224+(y%7)),min(255,227+(y%7))),width=1)
# Header text, intentionally inset to survive Android icon masks.
font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font=ImageFont.truetype(font_path,116)
label="Поперечник"
bbox=d.textbbox((0,0),label,font=font,stroke_width=0)
while bbox[2]-bbox[0] > 850:
    font=ImageFont.truetype(font_path,font.size-2)
    bbox=d.textbbox((0,0),label,font=font)
tw=bbox[2]-bbox[0]; th=bbox[3]-bbox[1]
d.text(((S-tw)//2, (286-th)//2-bbox[1]-2),label,font=font,fill=(8,36,82))
# Green separator strip.
d.rectangle((0,286,1023,318),fill=(0,160,20))
d.rectangle((0,286,1023,291),fill=(0,205,20))
d.line((0,318,1023,318),fill=(0,70,20),width=3)
# Blue blueprint field with a soft vertical gradient.
for y in range(319,1024):
    t=(y-319)/705
    col=(7-int(2*t),54-int(10*t),116-int(13*t))
    d.line((0,y,1023,y),fill=col)
# Grid lines
for x in range(30,1024,64):
    d.line((x,320,x,1023),fill=(18,111,190),width=3)
for y in range(352,1024,64):
    d.line((0,y,1023,y),fill=(18,111,190),width=3)
# Cross-section and dimensions are centered with comfortable edge margins.
white=(247,250,255); yellow=(255,220,0)
# Ground hatch band and baseline
d.line((72,738,952,738),fill=white,width=14)
for x in range(74,950,44):
    d.line((x,748,x-44,792),fill=white,width=4)
# Trapezoidal road embankment outline
profile=[(150,738),(330,485),(694,485),(874,738)]
d.line(profile,fill=white,width=16,joint="curve")
# Top horizontal dimension
d.line((330,390,694,390),fill=yellow,width=10)
d.polygon([(330,390),(374,366),(374,414)],fill=yellow)
d.polygon([(694,390),(650,366),(650,414)],fill=yellow)
d.line((330,350,330,430),fill=yellow,width=9)
d.line((694,350,694,430),fill=yellow,width=9)
# Vertical thickness dimension
d.line((512,500,512,726),fill=yellow,width=10)
d.polygon([(512,482),(488,526),(536,526)],fill=yellow)
d.polygon([(512,744),(488,700),(536,700)],fill=yellow)
# Bottom width dimension
d.line((150,826,874,826),fill=yellow,width=10)
d.polygon([(150,826),(194,802),(194,850)],fill=yellow)
d.polygon([(874,826),(830,802),(830,850)],fill=yellow)
d.line((150,756,150,864),fill=yellow,width=9)
d.line((874,756,874,864),fill=yellow,width=9)
# Soft subtle shadow under profile for separation.
# Export identical full-square artwork into each launcher bitmap slot.
outdir=root/"app/src/main/res/drawable-nodpi"
outdir.mkdir(parents=True,exist_ok=True)
for name in ("ic_launcher.png","ic_launcher_foreground.png","ic_launcher_image.png"):
    im.save(outdir/name,format="PNG",optimize=True)
html=root/"app/src/main/assets/www/index.html"
s=html.read_text(encoding="utf-8")
if "VERSION='2.7.0'" not in s: raise SystemExit("HTML 2.7.0 marker missing")
html.write_text(s.replace("VERSION='2.7.0'","VERSION='2.7.1'",1),encoding="utf-8")
gradle=root/"app/build.gradle"
g=gradle.read_text(encoding="utf-8")
for a,b in [('versionCode 243','versionCode 244'),('versionName "2.7.0"','versionName "2.7.1"')]:
    if g.count(a)!=1: raise SystemExit("Gradle marker mismatch: "+a)
    g=g.replace(a,b,1)
gradle.write_text(g,encoding="utf-8")
sw=root/"app/src/main/assets/www/sw.js"
w=sw.read_text(encoding="utf-8")
if "poperechnik-v26" not in w: raise SystemExit("service worker cache marker missing")
sw.write_text(w.replace("poperechnik-v26","poperechnik-v27",1),encoding="utf-8")
print("PATCH_271_ICON_OK")
