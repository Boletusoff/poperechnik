from pathlib import Path
import sys

root = Path(sys.argv[1])
www = root / "app/src/main/assets/www"
html_path = www / "index.html"
s = html_path.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    if s.count(old) != 1:
        raise SystemExit(f"Unexpected source while applying: {label}")
    s = s.replace(old, new, 1)

replace_once(
    "const $=id=>document.getElementById(id), STORE='poperechnik.sheet.v3', VERSION='2.6.1';",
    "const $=id=>document.getElementById(id), STORE='poperechnik.sheet.v3', VERSION='2.6.2';",
    "app version"
)
replace_once(
    "function formatNum(n,digits=5){return Number.isFinite(n)?n.toLocaleString('ru-RU',{minimumFractionDigits:digits,maximumFractionDigits:digits}):'—';}",
    "function formatNum(n,digits=5){return Number.isFinite(n)?n.toLocaleString('ru-RU',{minimumFractionDigits:digits,maximumFractionDigits:digits}):'—';}\nfunction displayDigitsForColumn(col){if(!col)return 5;const id=col.id,excel=col.excelCol;if(['widthL','widthR','topWidthL','topWidthR'].includes(id))return 2;if(['crossL','crossR','slopeL','slopeR','topSlopeL','topSlopeR'].includes(id))return 2;if(['elevL','elevAxis','elevR','topElevL','topElevAxis','topElevR'].includes(id))return 3;if(['areaL','areaR','area'].includes(id)||['X','Y'].includes(excel))return 2;return 5;}",
    "precision helper"
)
replace_once("return formatNum(n,5);}\nfunction formulaBarValue", "return formatNum(n,displayDigitsForColumn(col));}\nfunction formulaBarValue", "cell precision")
replace_once(
    "let activeTouchPointers=new Set(),touchSelectionBefore=null;\n$('gridBody').addEventListener('pointerdown',e=>{if(e.pointerType!=='touch')return;if(activeTouchPointers.size===0)touchSelectionBefore={active:{...state.active},range:{...state.range}};activeTouchPointers.add(e.pointerId);if(activeTouchPointers.size>=2){e.preventDefault();e.stopImmediatePropagation();hideKeyboard();clearTimeout(longPressTimer);longPressTimer=null;dragging=false;if(touchSelectionBefore){state.active={...touchSelectionBefore.active};state.range={...touchSelectionBefore.range};paintSelection();} }},{capture:true});",
    "let activeTouchPointers=new Set(),touchSelectionBefore=null;\ndocument.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!e.target.closest?.('#gridBody'))return;if(activeTouchPointers.size===0)touchSelectionBefore={active:{...state.active},range:{...state.range}};activeTouchPointers.add(e.pointerId);if(activeTouchPointers.size>=2){e.preventDefault();e.stopImmediatePropagation();hideKeyboard();clearTimeout(longPressTimer);longPressTimer=null;dragging=false;if(touchSelectionBefore){state.active={...touchSelectionBefore.active};state.range={...touchSelectionBefore.range};paintSelection();}}},{capture:true,passive:false});",
    "two-finger touch guard"
)
replace_once(
    "document.addEventListener('pointermove',e=>{if(!fillDrag)return;if(!fillDrag.moved&&Math.hypot(e.clientX-fillDrag.startX,e.clientY-fillDrag.startY)<8)return;fillDrag.moved=true;",
    "document.addEventListener('pointermove',e=>{if(!fillDrag)return;if(!fillDrag.moved&&Math.hypot(e.clientX-fillDrag.startX,e.clientY-fillDrag.startY)<8)return;fillDrag.moved=true;if(fillDrag.mode===0){$('grid').classList.remove('selection-mode-copy','selection-mode-move');}",
    "green drag state"
)
replace_once(
    ".grid td.drag-destination{background:#ccebdc!important;box-shadow:inset 0 0 0 2px #16845a!important}",
    ".grid td.drag-destination{background:#ccebdc!important;box-shadow:inset 0 0 0 2px #16845a!important}.grid:not(.selection-mode-copy):not(.selection-mode-move) #gridBody td.selected,.grid:not(.selection-mode-copy):not(.selection-mode-move) #gridBody td.active{background:#ccebdc!important;box-shadow:inset 0 0 0 2px #16845a!important}.grid:not(.selection-mode-copy):not(.selection-mode-move) #gridBody td.selected input,.grid:not(.selection-mode-copy):not(.selection-mode-move) #gridBody td.active input{background:transparent!important;color:#153b2c!important}",
    "green selection CSS"
)
replace_once(
    "$('gridHead').addEventListener('pointerup',e=>{clearTimeout(cornerTimer);if(e.target.closest('#selectAllCorner')&&!cornerFired)openFormattingMenu();});$('gridHead').addEventListener('contextmenu',e=>{if(e.target.closest('#selectAllCorner'))e.preventDefault();});$('gridHead').addEventListener('pointercancel',()=>clearTimeout(cornerTimer));",
    "$('gridHead').addEventListener('pointerup',()=>clearTimeout(cornerTimer));$('gridHead').addEventListener('click',e=>{if(!e.target.closest('#selectAllCorner'))return;if(cornerFired){cornerFired=false;e.preventDefault();e.stopPropagation();return;}openFormattingMenu();});$('gridHead').addEventListener('contextmenu',e=>{if(e.target.closest('#selectAllCorner'))e.preventDefault();});$('gridHead').addEventListener('pointercancel',()=>clearTimeout(cornerTimer));",
    "short tap formatting menu"
)
replace_once(
    "$('gridHead').addEventListener('pointerdown',e=>{if(!e.target.closest('#selectAllCorner'))return;e.preventDefault();cornerFired=false;",
    "$('gridHead').addEventListener('pointerdown',e=>{if(!e.target.closest('#selectAllCorner'))return;cornerFired=false;",
    "preserve synthetic click"
)

html_path.write_text(s, encoding="utf-8")
sw_path = www / "sw.js"
sw = sw_path.read_text(encoding="utf-8")
if sw.count("poperechnik-v17") != 1:
    raise SystemExit("Unexpected service-worker cache version")
sw_path.write_text(sw.replace("poperechnik-v17", "poperechnik-v18"), encoding="utf-8")

gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")
if gradle.count("versionCode 234") != 1 or gradle.count('versionName "2.6.1"') != 1:
    raise SystemExit("Unexpected Android version metadata")
gradle = gradle.replace("versionCode 234", "versionCode 235").replace('versionName "2.6.1"', 'versionName "2.6.2"')
if 'applicationId "ru.poperechnik.test228"' not in gradle:
    raise SystemExit("applicationId mismatch")
gradle_path.write_text(gradle, encoding="utf-8")

readme = """ПОПЕРЕЧНИК — Android-проект версии 2.6.2-test

Основа — полный проект 2.6.1-test. Расчётные формулы и данные localStorage poperechnik.sheet.v3 сохранены. Android applicationId остаётся ru.poperechnik.test228; versionCode 235 позволяет установить обновление поверх 2.6.1.

Исправления 2.6.2:
- В зелёном режиме протягивания выделения вся область, включая исходную и добавляемые ячейки, остаётся зелёной. Оранжевый и фиолетовый режимы копирования/перемещения сохранены.
- Второе одновременное касание внутри таблицы перехватывается на уровне документа до обработки ячейки; прежнее выделение восстанавливается.
- Округление отображения с завершающими нулями: ширины и уклоны — 2 знака; высотные отметки — 3; площади и объёмы — 2; остальные числовые поля — 5. Внутренние расчёты сохраняют полную точность.
- Короткое нажатие на угловую кнопку «Выделить всё» открывает меню форматирования; долгое нажатие выделяет таблицу.
- Меню форматирования: размер, GOST Type B/Arial/Times New Roman, жирный, курсив, выравнивание, цвет шапки и линейки строк. Заливка рабочих ячеек не предоставляется.

Старые исходники, APK, промежуточные результаты сборки и кэш 2.6.0/2.6.1 сохранены в резервных копиях.
"""
(root / "README_RU.txt").write_text(readme, encoding="utf-8")
