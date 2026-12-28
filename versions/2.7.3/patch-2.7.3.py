#!/usr/bin/env python3
from pathlib import Path
from PIL import Image
import sys

root=Path(sys.argv[1])
asset=root/"app/src/main/assets/www/header-poperechnik-silver.png"
im=Image.open(asset).convert("RGBA")
w,h=im.size
# The silver header occupies the area above the green separator.
# Move its complete contents down by 15% of that panel's height.
green_y=None
pix=im.convert("RGB")
for y in range(h):
    r,g,b=pix.getpixel((w//2,y))
    if g>r*1.35 and g>b*1.15:
        green_y=y
        break
if green_y is None:
    raise SystemExit("Green separator not found in header artwork")
shift=round(green_y*0.15)
if shift<=0 or green_y+shift>=h:
    raise SystemExit("Invalid header shift")
panel=im.crop((0,0,w,green_y))
out=im.copy()
# Fill the newly exposed top with a clean continuation of the silver panel.
top_strip=panel.crop((0,shift-1,w,shift))
top_fill=top_strip.resize((w,shift),Image.Resampling.BILINEAR)
out.paste(top_fill,(0,0))
# Shift the entire silver panel contents down; keep the green separator fixed.
out.paste(panel.crop((0,0,w,green_y-shift)),(0,shift))
out.save(asset,optimize=True)

html=root/"app/src/main/assets/www/index.html"
s=html.read_text(encoding="utf-8")
if "VERSION='2.7.2'" not in s:
    raise SystemExit("Expected 2.7.2 marker not found")
html.write_text(s.replace("VERSION='2.7.2'","VERSION='2.7.3'",1),encoding="utf-8")

gradle=root/"app/build.gradle"
s=gradle.read_text(encoding="utf-8")
if "versionCode 245" not in s or 'versionName "2.7.2"' not in s:
    raise SystemExit("Expected 2.7.2 Gradle version not found")
s=s.replace("versionCode 245","versionCode 246",1).replace('versionName "2.7.2"','versionName "2.7.3"',1)
gradle.write_text(s,encoding="utf-8")

sw=root/"app/src/main/assets/www/sw.js"
s=sw.read_text(encoding="utf-8")
if "poperechnik-v28" not in s:
    raise SystemExit("Expected service worker cache version not found")
sw.write_text(s.replace("poperechnik-v28","poperechnik-v29",1),encoding="utf-8")

# Verify the shift and preserve the original panel dimensions and green separator.
check=Image.open(asset).convert("RGB")
assert check.size==(w,h)
r,g,b=check.getpixel((w//2,green_y+10))
assert g>r*1.35 and g>b*1.15, "Green separator changed"
print(f"Header artwork shifted down {shift}px ({shift/green_y:.1%} of silver panel); app version 2.7.3")
