from pathlib import Path
import sys
from PIL import Image, ImageChops

root = Path(sys.argv[1])
html_path = root / "app/src/main/assets/www/index.html"
s = html_path.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected exactly one match, got {n}")
    s = s.replace(old, new, 1)

replace_once("VERSION='2.6.5'", "VERSION='2.6.6'", "HTML version")
old_pos = "function positionContextMenu(menu,anchor){if(!anchor)return;menu.style.right='auto';menu.style.bottom='auto';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,window.innerHeight-16)+'px';const a=anchor.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right,top=a.top-m.height;left=Math.max(8,Math.min(left,window.innerWidth-m.width-8));top=Math.max(8,Math.min(top,window.innerHeight-m.height-8));menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}"
new_pos = """const contextMenuAnchors=new WeakMap();
function positionContextMenu(menu,anchor){if(!menu)return;if(anchor&&anchor.isConnected)contextMenuAnchors.set(menu,anchor);const target=contextMenuAnchors.get(menu);if(!target||!target.isConnected)return;menu.style.right='auto';menu.style.bottom='auto';menu.style.left='0px';menu.style.top='0px';menu.style.maxHeight=Math.max(110,window.innerHeight-16)+'px';const a=target.getBoundingClientRect(),m=menu.getBoundingClientRect();let left=a.right,top=a.top-m.height;const vw=window.visualViewport?.width||window.innerWidth,vh=window.visualViewport?.height||window.innerHeight;left=Math.max(8,Math.min(left,vw-m.width-8));top=Math.max(8,Math.min(top,vh-m.height-8));menu.style.left=Math.round(left)+'px';menu.style.top=Math.round(top)+'px';}
function repositionOpenContextMenus(){document.querySelectorAll('.context.open').forEach(menu=>{const anchor=contextMenuAnchors.get(menu);if(anchor?.isConnected)positionContextMenu(menu,anchor);});}
function scheduleContextMenuReposition(){requestAnimationFrame(()=>{repositionOpenContextMenus();requestAnimationFrame(repositionOpenContextMenus);});}"""
replace_once(old_pos, new_pos, "context menu positioning")
replace_once("panel.classList.add('open');const anchor=$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]');positionContextMenu(panel,anchor);}", "panel.classList.add('open');const anchor=$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]');positionContextMenu(panel,anchor);scheduleContextMenuReposition();}", "open cell menu")
replace_once("menu.classList.add('open');const anchor=$('gridBody').querySelector('td[data-row-head=\"'+r+'\"]');positionContextMenu(menu,anchor);}", "menu.classList.add('open');const anchor=$('gridBody').querySelector('td[data-row-head=\"'+r+'\"]');positionContextMenu(menu,anchor);scheduleContextMenuReposition();}", "open row menu")
replace_once("applyContextMode();document.querySelectorAll('.context.open').forEach(menu=>positionContextMenu(menu,menu.id==='rowContextMenu'?$('gridBody').querySelector('td[data-row-head=\"'+rowContextTarget+'\"]'):$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]')));}", "applyContextMode();document.querySelectorAll('.context.open').forEach(menu=>positionContextMenu(menu,menu.id==='rowContextMenu'?$('gridBody').querySelector('td[data-row-head=\"'+rowContextTarget+'\"]'):$('gridBody').querySelector('td[data-r=\"'+state.active.r+'\"][data-c=\"'+state.active.c+'\"]')));scheduleContextMenuReposition();}", "toggle menu mode")
needle = "const gridScroll=$('gridBody').closest('.grid-scroll');"
insert = needle + "\ngridScroll.addEventListener('scroll',scheduleContextMenuReposition,{passive:true});window.addEventListener('resize',scheduleContextMenuReposition);if(window.visualViewport){window.visualViewport.addEventListener('resize',scheduleContextMenuReposition);window.visualViewport.addEventListener('scroll',scheduleContextMenuReposition);}"
replace_once(needle, insert, "menu reposition listeners")
needle = "$('grid').style.setProperty('--grid-zoom',String(currentGridZoom));"
replace_once(needle, needle+"scheduleContextMenuReposition();", "zoom menu reposition")

old_modal = "function positionAnchoredModal(anchor){if(!anchor)return;const back=$('modalBack'),modal=$('modal');back.classList.add('anchored');modal.classList.add('anchored');modal.style.left='0px';modal.style.top='0px';const a=anchor.getBoundingClientRect(),m=modal.getBoundingClientRect();let left=a.left,top=a.top;left=Math.max(8,Math.min(left,window.innerWidth-m.width-8));top=Math.max(8,Math.min(top,window.innerHeight-m.height-8));modal.style.left=Math.round(left)+'px';modal.style.top=Math.round(top)+'px';}"
new_modal = """let anchoredModalCell=null;
function positionAnchoredModal(anchor){if(anchor&&anchor.isConnected)anchoredModalCell=anchor;const target=anchoredModalCell;if(!target||!target.isConnected)return;const back=$('modalBack'),modal=$('modal');back.classList.add('anchored');modal.classList.add('anchored');modal.style.left='0px';modal.style.top='0px';const a=target.getBoundingClientRect(),m=modal.getBoundingClientRect(),vw=window.visualViewport?.width||window.innerWidth,vh=window.visualViewport?.height||window.innerHeight;let left=a.left,top=a.top;left=Math.max(8,Math.min(left,vw-m.width-8));top=Math.max(8,Math.min(top,vh-m.height-8));modal.style.left=Math.round(left)+'px';modal.style.top=Math.round(top)+'px';}
window.addEventListener('resize',()=>{if($('modalBack')?.classList.contains('anchored'))positionAnchoredModal();});"""
replace_once(old_modal, new_modal, "anchored formatting dialog")
replace_once("function closeModal(){$('modalBack').classList.remove('open','anchored');$('modal').classList.remove('anchored');$('modal').style.left='';$('modal').style.top='';}", "function closeModal(){anchoredModalCell=null;$('modalBack').classList.remove('open','anchored');$('modal').classList.remove('anchored');$('modal').style.left='';$('modal').style.top='';}", "close formatting dialog")

css = r'''
/* 2.6.6 — measured anchors, compact menus, safer pinned toolbar and enlarged header. */
header#appHeader img{max-height:129px!important;}
.topbar.open{padding:14px 9px 9px!important;}
.topbar.pinned{position:relative!important;top:auto!important;left:auto!important;right:auto!important;z-index:40!important;width:100%!important;max-height:none!important;height:auto!important;min-height:0!important;overflow:visible!important;padding:14px 9px 9px!important;margin:0!important;}
.context{width:max-content!important;min-width:0!important;max-width:calc(100vw - 12px)!important;padding:6px 30px 6px 6px!important;}
.context-head{max-width:100%!important;}
.context-title{max-width:100%!important;}
.context-grid{width:max-content!important;max-width:100%!important;}
.context button{width:max-content!important;max-width:100%!important;}
.context .context-label{overflow:visible!important;text-overflow:clip!important;}
.context .context-rail{right:1px!important;width:26px!important;min-width:26px!important;min-height:42px!important;top:50%!important;bottom:auto!important;height:42px!important;transform:translateY(-50%)!important;border-radius:7px!important;background:#355468!important;cursor:ew-resize!important;}
.context .context-rail::before{content:'‹';display:block;color:#fff;font:700 25px/1 Arial,sans-serif;text-align:center;}
.context .context-rail span{display:none!important;}
.context.icons-only{width:66px!important;min-width:66px!important;max-width:66px!important;padding:6px 28px 6px 4px!important;overflow-y:auto!important;overflow-x:hidden!important;}
.context.icons-only .context-head{display:block!important;position:static!important;height:0!important;min-height:0!important;padding:0!important;overflow:visible!important;}
.context.icons-only .context-grid{display:flex!important;flex-direction:column!important;flex-wrap:nowrap!important;align-items:center!important;width:34px!important;max-width:34px!important;gap:5px!important;}
.context.icons-only button{display:flex!important;flex:0 0 34px!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;width:34px!important;min-width:34px!important;height:34px!important;min-height:34px!important;padding:0!important;}
.context.icons-only .context-rail{right:1px!important;width:26px!important;min-width:26px!important;height:42px!important;min-height:42px!important;top:50%!important;bottom:auto!important;transform:translateY(-50%)!important;}
.context.icons-only .context-rail::before{content:'›';}
.modal.anchored{width:min(252px,calc(100vw - 16px))!important;max-width:calc(100vw - 16px)!important;}
.modal.anchored .modal-actions{flex-wrap:wrap!important;}
'''
if "2.6.6 — measured anchors" in s:
    raise SystemExit("2.6.6 CSS already applied")
s = s.replace("</style>", css + "\n</style>", 1)
html_path.write_text(s, encoding="utf-8")

gradle_path = root / "app/build.gradle"
g = gradle_path.read_text(encoding="utf-8")
g = g.replace("versionCode 238", "versionCode 239").replace('versionName "2.6.5"', 'versionName "2.6.6"')
if 'versionName "2.6.6"' not in g:
    raise SystemExit("Gradle version update failed")
gradle_path.write_text(g, encoding="utf-8")

sw_path = root / "app/src/main/assets/www/sw.js"
sw = sw_path.read_text(encoding="utf-8").replace("const CACHE='poperechnik-v21'", "const CACHE='poperechnik-v22'")
if "poperechnik-v22" not in sw:
    raise SystemExit("Service worker cache update failed")
sw_path.write_text(sw, encoding="utf-8")

readme = root / "README_RU.txt"
if readme.exists():
    r = readme.read_text(encoding="utf-8")
    r = r.replace("версии 2.6.5-test", "версии 2.6.6-test")
    r = r.replace("полный проект 2.6.4-test", "полный проект 2.6.5-test")
    r = r.replace("versionCode 238", "versionCode 239")
    r += """
Исправления 2.6.6:
- компактные контекстные меню с узкой, но удобной полосой сворачивания;
- повторное позиционирование меню по фактической геометрии выбранной ячейки при прокрутке, масштабировании и смене режима;
- компактное окно форматирования с привязкой к ячейке;
- закреплённая панель команд занимает место в разметке и не перекрывает адрес ячейки и строку формул;
- увеличена высота шапки и верхний отступ панели команд;
- увеличен размер рисунка утверждённой иконки без изменения дизайна и цветов.
"""
    readme.write_text(r, encoding="utf-8")

icon_dir = root / "app/src/main/res/drawable-nodpi"
for icon_name in ["ic_launcher.png", "ic_launcher_image.png", "ic_launcher_foreground.png"]:
    icon_path = icon_dir / icon_name
    image = Image.open(icon_path).convert("RGBA")
    rgb = image.convert("RGB")
    bbox = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white")).getbbox()
    if not bbox:
        raise SystemExit(f"Empty launcher image: {icon_name}")
    art = image.crop(bbox)
    target = round(art.width * 1.25) if art.width < 700 else art.width
    target = min(target, 1024)
    art = art.resize((target, target), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (1024, 1024), (255, 255, 255, 255))
    canvas.alpha_composite(art, ((1024 - target) // 2, (1024 - target) // 2))
    canvas.save(icon_path, optimize=True)

print("PATCH_OK")
