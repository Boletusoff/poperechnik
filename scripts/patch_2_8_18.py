from pathlib import Path
import sys

root = Path(sys.argv[1])
html = root / "app/src/main/assets/www/index.html"
s = html.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    s = s.replace(old, new, 1)

old_body = ".profile-preview-body{position:absolute!important;inset:0!important;display:flex!important;align-items:center!important;justify-content:center!important;overflow:hidden!important;padding:8px!important;background:#101820!important;}"
new_body = ".profile-preview-body{position:absolute!important;inset:0!important;display:block!important;overflow:auto!important;overscroll-behavior:contain!important;padding:8px!important;box-sizing:border-box!important;background:#101820!important;touch-action:pan-x pan-y!important;-webkit-overflow-scrolling:touch!important;}"
replace_once(old_body, new_body, "scrollable preview viewport")

old_sheet = ".profile-preview-sheet{width:min(100%,calc((100dvh - 84px)*1.4142))!important;max-width:none!important;aspect-ratio:297/210!important;height:auto!important;max-height:calc(100dvh - 84px)!important;flex:0 1 auto!important;overflow:hidden!important;background:#fff!important;border:0!important;box-shadow:0 2px 18px #0008!important;touch-action:pan-x pan-y!important;display:block!important;}"
new_sheet = ".profile-preview-sheet{width:min(100%,calc((100dvh - 84px)*1.4142))!important;max-width:none!important;aspect-ratio:297/210!important;height:auto!important;max-height:none!important;flex:0 0 auto!important;overflow:hidden!important;background:#fff!important;border:0!important;box-shadow:0 2px 18px #0008!important;touch-action:pan-x pan-y!important;display:block!important;margin:0 auto!important;}"
replace_once(old_sheet, new_sheet, "A4 sheet layout")

old_zoom_css = ".profile-preview-sheet{overflow:hidden!important;overscroll-behavior:contain!important;transform-origin:center center!important;will-change:transform;}"
replace_once(old_zoom_css, "", "remove compositor transform")
old_svg = ".profile-preview-sheet svg{display:block!important;width:100%!important;height:auto!important;min-height:100%!important;max-height:none!important;aspect-ratio:297/210!important;background:#fff!important;border:0!important;border-radius:0!important;margin:0!important;transform-origin:center center!important;}"
new_svg = ".profile-preview-sheet svg{display:block!important;width:100%!important;height:100%!important;min-height:100%!important;max-height:none!important;aspect-ratio:297/210!important;background:#fff!important;border:0!important;border-radius:0!important;margin:0!important;shape-rendering:geometricPrecision!important;text-rendering:geometricPrecision!important;}"
replace_once(old_svg, new_svg, "vector SVG rendering")

old_js = """let profilePreviewZoom=1,profilePinchStart=0,profilePinchZoom=1;function applyProfilePreviewZoom(){const sheet=$('profilePreviewSheet');sheet.style.transform='scale('+profilePreviewZoom+')';sheet.style.transformOrigin='center center';}function openProfilePreview(){updateProfile();$('profilePreviewTitle').textContent='Поперечник';$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox','0 0 1200 848.53');$('profilePreviewArea').textContent='';profilePreviewZoom=1;applyProfilePreviewZoom();$('profilePreview').classList.add('open');hideKeyboard();}function closeProfilePreview(){ $('profilePreview').classList.remove('open');profilePreviewZoom=1;applyProfilePreviewZoom();}"""
# The actual source has no whitespace after the opening brace in closeProfilePreview.
old_js = old_js.replace("function closeProfilePreview(){ $('profilePreview')", "function closeProfilePreview(){$('profilePreview')")
new_js = """let profilePreviewZoom=1,profilePinchStart=0,profilePinchZoom=1,profilePreviewBaseWidth=0;
function applyProfilePreviewZoom(){const body=$('profilePreview').querySelector('.profile-preview-body'),sheet=$('profilePreviewSheet');if(!profilePreviewBaseWidth){const w=Math.max(160,body.clientWidth-16),h=Math.max(120,body.clientHeight-16);profilePreviewBaseWidth=Math.min(w,h*297/210);}const width=profilePreviewBaseWidth*profilePreviewZoom;sheet.style.width=width+'px';sheet.style.height=(width*210/297)+'px';sheet.style.maxWidth='none';sheet.style.maxHeight='none';}
function openProfilePreview(){updateProfile();$('profilePreviewTitle').textContent='Поперечник';$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox','0 0 1200 848.53');$('profilePreviewArea').textContent='';profilePreviewZoom=1;profilePreviewBaseWidth=0;$('profilePreview').classList.add('open');hideKeyboard();requestAnimationFrame(()=>{profilePreviewBaseWidth=0;applyProfilePreviewZoom();const body=$('profilePreview').querySelector('.profile-preview-body');body.scrollLeft=0;body.scrollTop=0;});}
function closeProfilePreview(){$('profilePreview').classList.remove('open');profilePreviewZoom=1;profilePreviewBaseWidth=0;const sheet=$('profilePreviewSheet');sheet.style.width='';sheet.style.height='';}
$('profilePreviewClose').addEventListener('click',closeProfilePreview);
function previewTouchDistance(t){return Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);}
const previewSheet=$('profilePreviewSheet'),previewBody=$('profilePreview').querySelector('.profile-preview-body');
previewSheet.addEventListener('touchstart',e=>{if(e.touches.length===2){profilePinchStart=previewTouchDistance(e.touches);profilePinchZoom=profilePreviewZoom;}},{passive:true});
previewSheet.addEventListener('touchmove',e=>{if(e.touches.length===2&&profilePinchStart>0){e.preventDefault();const oldZoom=profilePreviewZoom,newZoom=Math.max(1,Math.min(4,profilePinchZoom*previewTouchDistance(e.touches)/profilePinchStart));const rect=previewBody.getBoundingClientRect(),cx=(e.touches[0].clientX+e.touches[1].clientX)/2-rect.left-8,cy=(e.touches[0].clientY+e.touches[1].clientY)/2-rect.top-8;const contentX=(previewBody.scrollLeft+cx)/oldZoom,contentY=(previewBody.scrollTop+cy)/oldZoom;profilePreviewZoom=newZoom;applyProfilePreviewZoom();previewBody.scrollLeft=Math.max(0,contentX*newZoom-cx);previewBody.scrollTop=Math.max(0,contentY*newZoom-cy);}},{passive:false});
previewSheet.addEventListener('touchend',e=>{if(e.touches.length<2)profilePinchStart=0;},{passive:true});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('profilePreview').classList.contains('open'))closeProfilePreview();});"""
replace_once(old_js, new_js, "native-size pinch zoom and scrolling")

replace_once("VERSION='2.8.17'", "VERSION='2.8.18'", "app version")
html.write_text(s, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode 271") != 1 or g.count('versionName "2.8.17"') != 1:
    raise SystemExit("Expected 2.8.17 Gradle baseline not found")
g = g.replace("versionCode 271", "versionCode 272", 1).replace('versionName "2.8.17"', 'versionName "2.8.18"', 1)
gradle.write_text(g, encoding="utf-8")

# The Android activity is deliberately untouched: insets, keyboard and close-button screen positioning stay as in 2.8.17.
java = (root / "app/src/main/java/ru/poperechnik/app/MainActivity.java").read_text(encoding="utf-8")
if "WindowInsets.Type.systemBars()" not in java or "v.setPadding(leftInset, topInset, rightInset, bottomInset)" not in java:
    raise SystemExit("Android insets baseline missing; aborting")
print("Applied 2.8.18 preview-only patch: native-size A4 zoom, scrollable overflow, vector SVG rendering.")
