from pathlib import Path
import base64, gzip, re, sys

root = Path(sys.argv[1]).resolve()
repo = Path(__file__).resolve().parent.parent
encoded = (repo / 'spreadsheet/index.html.gz.b64').read_text(encoding='ascii').strip()
html = gzip.decompress(base64.b64decode(encoded)).decode('utf-8')

def sub(old, new, name):
    global html
    count = html.count(old)
    if count != 1:
        raise SystemExit(f'{name}: expected one source match, found {count}')
    html = html.replace(old, new)

sub("function showKeyboard(el){$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
    "function showKeyboard(el){if(!el||!el.isConnected)el=cellInput(state.active.r,state.active.c);if(!el)return;activeInput=el;const sign=$('keyboard').querySelector('[data-key=\\\"sign\\\"],[data-key=\\\"stationplus\\\"]');const station=state.columns[+el.dataset.c]?.type==='station';if(sign){sign.dataset.key=station?'stationplus':'sign';sign.textContent=station?'+':'±';}$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
    'picketage keyboard sign')
sub("}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='decimal')",
    "}else if(key==='sign'){if(v.startsWith('-'))v=v.slice(1);else v='-'+v;}else if(key==='stationplus'){if(!v.includes('+')&&v.length)v=v.slice(0,a)+'+'+v.slice(b);}else if(key==='decimal')",

    'picketage plus key')

# Make the entire sheet move horizontally as one surface; no frozen row-number or ПК columns.
sub(".grid th:first-child{min-width:42px;width:42px;left:0;z-index:8}.grid td:first-child{position:sticky;left:0;z-index:3;min-width:42px;width:42px;background:#f5f8fa;text-align:center;color:#71838d;font-size:12px}.grid th:nth-child(2),.grid td:nth-child(2){position:sticky;left:42px;z-index:5;min-width:126px}.grid th:nth-child(2){z-index:9;background:#edf3f6}.grid td:nth-child(2){background:#fbfdfe}",
    ".grid th:first-child{min-width:42px;width:42px;text-align:center;padding:6px}.grid td:first-child{min-width:42px;width:42px;background:#f5f8fa;text-align:center;color:#71838d;font-size:12px}.grid th:nth-child(2),.grid td:nth-child(2){min-width:126px}",
    'remove frozen columns')

# Context actions are invoked only by the long-press timer, never by an ordinary pointer release.
sub("document.addEventListener('pointerup',()=>{clearTimeout(longPressTimer);if(!dragging)return;dragging=false;const b=rangeBounds();if(b.r0!==b.r1||b.c0!==b.c1)openMenu();});",
    "document.addEventListener('pointerup',()=>{clearTimeout(longPressTimer);dragging=false;});",
    'long-press only context menu')

# A finger movement means scrolling, never a long press. pointercancel is common when
# the browser takes over a touch gesture for native scrolling; clear the timer there too.
sub("let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false;",
    "let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0;",
    'track touch gesture origin')
sub("$('gridBody').addEventListener('pointerdown',e=>{const inp=e.target.closest('input[data-r]');if(!inp)return;const r=+inp.dataset.r,c=+inp.dataset.c;longPressFired=false;dragging=true;if(e.shiftKey)setRange(r,c,true);else setRange(r,c,false);clearTimeout(longPressTimer);longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);});",
    "$('gridBody').addEventListener('pointerdown',e=>{const inp=e.target.closest('input[data-r]');if(!inp)return;const r=+inp.dataset.r,c=+inp.dataset.c;pointerStartX=e.clientX;pointerStartY=e.clientY;longPressFired=false;dragging=true;if(e.shiftKey)setRange(r,c,true);else setRange(r,c,false);clearTimeout(longPressTimer);longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);});\n$('gridBody').addEventListener('pointermove',e=>{if(!longPressTimer)return;if(Math.hypot(e.clientX-pointerStartX,e.clientY-pointerStartY)>10){clearTimeout(longPressTimer);longPressTimer=null;dragging=false;}});\n$('gridBody').addEventListener('pointercancel',()=>{clearTimeout(longPressTimer);longPressTimer=null;dragging=false;});\n$('gridBody').addEventListener('touchcancel',()=>{clearTimeout(longPressTimer);longPressTimer=null;dragging=false;});",
    'distinguish scrolling from long press')

# Keep the selected cell and custom keyboard alive across context-menu actions that rerender the grid.
sub("function openMenu(){const b=rangeBounds();$('contextTitle').textContent=`Выделено: ${address(b.r0,b.c0)}:${address(b.r1,b.c1)}`;$('contextMenu').classList.add('open');}\nfunction closeMenu(){$('contextMenu').classList.remove('open');}",
    "let restoreKeyboardAfterMenu=false;\nfunction openMenu(){restoreKeyboardAfterMenu=$('keyboard').classList.contains('open');const b=rangeBounds();$('contextTitle').textContent=`Выделено: ${address(b.r0,b.c0)}:${address(b.r1,b.c1)}`;$('contextMenu').classList.add('open');}\nfunction closeMenu(){$('contextMenu').classList.remove('open');if(restoreKeyboardAfterMenu){restoreKeyboardAfterMenu=false;setTimeout(()=>{const el=cellInput(state.active.r,state.active.c);if(el){activeInput=el;el.focus();showKeyboard(el);}},0);}}",
    'restore keyboard after menu')

# Reserve a clear vertical lane between the context panel and the on-screen keypad.
sub("bottom:calc(225px + env(safe-area-inset-bottom));z-index:60",
    "bottom:calc(255px + env(safe-area-inset-bottom));max-height:42vh;overflow-y:auto;z-index:60",
    'separate context panel from keyboard')


# Pinch-to-zoom on the spreadsheet. Two-finger gestures are handled by the
# scroll viewport; one-finger native panning remains available.
sub(".grid{border-collapse:separate;border-spacing:0;min-width:max-content;width:100%;font-size:13px}",
    ".grid{border-collapse:separate;border-spacing:0;min-width:max-content;width:100%;font-size:13px;zoom:var(--grid-zoom,1);transform-origin:top left}",
    'spreadsheet zoom styling')
sub(".keyboard.open{display:grid}.keyboard button{height:48px",
    ".keyboard.open{display:grid}.keyboard button.kb-hide{grid-column:1/-1;height:30px;font-size:13px;background:#d5dde1}.keyboard button{height:48px",
    'keyboard hide control styling')
sub('<button data-key="1">',
    '<button class="kb-hide" data-key="hide">Скрыть клавиатуру ↓</button><button data-key="1">',
    'keyboard hide control')
sub("const el=activeInput,key=btn.dataset.key;let a=el.selectionStart??el.value.length",
    "let el=activeInput;if(!el||!el.isConnected){el=cellInput(state.active.r,state.active.c);activeInput=el;}if(!el)return;const key=btn.dataset.key;if(key==='hide'){hideKeyboard();return;}let a=el.selectionStart??el.value.length",
    'keyboard hide action and recover live cell after rerender')
sub("if(!btn||!activeInput)return;let el=activeInput;","if(!btn)return;let el=activeInput;",'allow keyboard target recovery when active reference is empty')
sub("$('gridBody').addEventListener('touchcancel',()=>{clearTimeout(longPressTimer);longPressTimer=null;dragging=false;});",
    "$('gridBody').addEventListener('touchcancel',()=>{clearTimeout(longPressTimer);longPressTimer=null;dragging=false;});\nlet pinchStartDistance=0,pinchStartZoom=1,currentGridZoom=1;\nconst gridScroll=$('gridBody').closest('.grid-scroll');\nconst touchDistance=t=>Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);\ngridScroll.addEventListener('touchstart',e=>{if(e.touches.length===2){clearTimeout(longPressTimer);longPressTimer=null;dragging=false;pinchStartDistance=touchDistance(e.touches);pinchStartZoom=currentGridZoom;}},{passive:true});\ngridScroll.addEventListener('touchmove',e=>{if(e.touches.length===2&&pinchStartDistance>0){e.preventDefault();const next=Math.max(.65,Math.min(1.6,pinchStartZoom*touchDistance(e.touches)/pinchStartDistance));currentGridZoom=Math.round(next*100)/100;$('grid').style.setProperty('--grid-zoom',String(currentGridZoom));}},{passive:false});\nconst finishPinch=()=>{pinchStartDistance=0;};gridScroll.addEventListener('touchend',finishPinch,{passive:true});gridScroll.addEventListener('touchcancel',finishPinch,{passive:true});",
    'two finger pinch zoom')


# Follow-up UX corrections requested after testing on device.
# Move Save to the first position in the sticky top toolbar and remove duplicate
# bottom actions; the context menu remains the single place for row/column actions.
sub('<button class="tool primary" id="addRow">＋ Строка</button>',
    '<button class="tool primary" id="saveNow">Сохранить</button><button class="tool" id="addRow">＋ Строка</button>',
    'move save to first toolbar position')
sub('<button class="tool" id="importCsv">Импорт / вставка</button><input id="fileInput"',
    '<button class="tool" id="importCsv">Импорт / вставка</button><input id="fileInput"',
    'retain toolbar import')
sub('<div class="bottom-actions"><button class="tool" id="renameColumn">Переименовать столбец</button><button class="tool" id="deleteColumn">Удалить столбец</button><button class="tool" id="deleteRow">Удалить строку</button><button class="tool" id="saveNow">Сохранить</button></div>',
    '',
    'remove duplicate bottom action bar')
sub('<button data-action="function">Функция</button><button data-action="addRow">Добавить строку</button>',
    '<button data-action="function">Функция</button><button data-action="selectRange">Выделить диапазон</button><button data-action="profile">Просмотр поперечника</button><button data-action="addRow">Добавить строку</button>',
    'add range and profile context actions')
sub('<section class="profile-card">',
    '<section class="profile-card hidden" id="profileCard">',
    'hide profile until requested')
sub("let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0;",
    "let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0,rangeSelectMode=false,rangeAnchor=null;",
    'range selection state')
sub("$('gridBody').addEventListener('pointerdown',e=>{const inp=e.target.closest('input[data-r]');if(!inp)return;const r=+inp.dataset.r,c=+inp.dataset.c;pointerStartX=e.clientX;pointerStartY=e.clientY;longPressFired=false;dragging=true;if(e.shiftKey)setRange(r,c,true);else setRange(r,c,false);clearTimeout(longPressTimer);longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);});",
    "$('gridBody').addEventListener('pointerdown',e=>{const inp=e.target.closest('input[data-r]');if(!inp)return;const r=+inp.dataset.r,c=+inp.dataset.c;activeInput=inp;if(rangeSelectMode){if(!rangeAnchor){rangeAnchor={r,c};setRange(r,c,false);toast('Начальная ячейка выбрана. Коснись конечной ячейки.');}else{state.active={r:rangeAnchor.r,c:rangeAnchor.c};state.range={r0:rangeAnchor.r,c0:rangeAnchor.c,r1:r,c1:c};rangeAnchor=null;rangeSelectMode=false;paintSelection();toast('Диапазон выделен. Длительно нажми на выделение для операций.');}return;}pointerStartX=e.clientX;pointerStartY=e.clientY;longPressFired=false;dragging=true;if(e.shiftKey)setRange(r,c,true);else setRange(r,c,false);clearTimeout(longPressTimer);longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);});",
    'tap based touch range selection')
sub("$('gridBody').addEventListener('pointerover',e=>{if(!dragging)return;const inp=e.target.closest('input[data-r]');if(inp)setRange(+inp.dataset.r,+inp.dataset.c,true);});",
    "$('gridBody').addEventListener('pointerover',e=>{if(!dragging)return;const inp=e.target.closest('input[data-r]');if(inp)setRange(+inp.dataset.r,+inp.dataset.c,true);});\ndocument.addEventListener('pointermove',e=>{if(!dragging)return;if(Math.hypot(e.clientX-pointerStartX,e.clientY-pointerStartY)>10){clearTimeout(longPressTimer);longPressTimer=null;const hit=document.elementFromPoint(e.clientX,e.clientY)?.closest?.('input[data-r]');if(hit)setRange(+hit.dataset.r,+hit.dataset.c,true);}});",
    'track drag range across touch cells')
sub("$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');if(!el)return;snapshot();activeInput=el;const r=+el.dataset.r,c=+el.dataset.c;state.active={r,c};$('cellAddress').textContent=address(r,c);$('formulaInput').value=el.value;showKeyboard(el);});",
    "$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');if(!el)return;snapshot();activeInput=el;const r=+el.dataset.r,c=+el.dataset.c;state.active={r,c};$('cellAddress').textContent=address(r,c);$('formulaInput').value=el.value;showKeyboard(el);});\n$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;activeInput=el;showKeyboard(el);});",
    'reopen keyboard on repeated cell tap')
sub("else if(key==='decimal'){if(!/[,.]/.test(v))v=v.slice(0,a)+','+v.slice(b);}",
    "else if(key==='decimal'){if(!/[,.]/.test(v))v=v.slice(0,a)+','+v.slice(b);}",
    'decimal insertion guard')
sub("const p=key==='sign'?0:a+(key==='decimal'||key==='delete'||key==='clear'?0:1);",
    "const p=key==='sign'?0:key==='decimal'?a+1:key==='delete'||key==='clear'?a:a+1;",
    'place cursor after decimal comma')
sub("if(action==='close')return;if(action==='copy')",
    "if(action==='close')return;if(action==='selectRange'){rangeSelectMode=true;rangeAnchor={r:state.active.r,c:state.active.c};toast('Начальная ячейка выбрана. Коснись конечной ячейки.');return;}if(action==='profile'){$('profileCard').classList.remove('hidden');$('profileCard').scrollIntoView({behavior:'smooth',block:'nearest'});return;}if(action==='copy')",
    'context range and profile actions')
sub("$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');",
    "$('saveNow').onclick=()=>{save();toast('Таблица сохранена.');};\n$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');",
    'bind top save button')
sub("else if(key==='done'){el.blur();hideKeyboard();return;}",
    "else if(key==='done'){save();$('keyboard').classList.remove('open');document.body.classList.remove('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(false);activeInput=el;return;}",
    'keep active cell for done and allow reopen')

sub("$('renameColumn').onclick=renameColumn;", "", 'remove obsolete rename button binding')
sub("$('deleteRow').onclick=deleteRows;", "", 'remove obsolete delete row button binding')
sub("$('deleteColumn').onclick=()=>{", "function deleteColumnSelected(){", 'move delete column handler into context menu')
sub("render();save();closeModal();};};", "render();save();closeModal();};}", 'close extracted delete column handler')
sub('<button data-action="rename">Имя столбца</button>',
    '<button data-action="rename">Имя столбца</button><button data-action="deleteCol" class="danger">Удалить столбец</button>',
    'add delete column to context menu')
sub("if(action==='rename'){renameColumn();return;}if(action==='deleteRow')",
    "if(action==='rename'){renameColumn();return;}if(action==='deleteCol'){deleteColumnSelected();return;}if(action==='deleteRow')",
    'wire context delete column')
sub("if(action==='selectRange'){rangeSelectMode=true;rangeAnchor={r:state.active.r,c:state.active.c};toast('Начальная ячейка выбрана. Коснись конечной ячейки.');return;}",
    "if(action==='selectRange'){rangeSelectMode=true;rangeAnchor={r:state.active.r,c:state.active.c};setTimeout(hideKeyboard,20);toast('Начальная ячейка выбрана. Коснись конечной ячейки.');return;}",
    'hide keyboard while selecting range')


# Reliability pass after real-device feedback.
sub("header{background:#142b3b;color:#fff;padding:13px 15px 11px;position:sticky;top:0;z-index:30}h1",
    "header{background:#142b3b;color:#fff;padding:13px 15px 11px;position:relative;top:auto;z-index:30}h1",
    'release header from sticky stacking')
sub(".topbar{display:flex;gap:7px;flex-wrap:wrap;padding:9px;background:#fff;border-bottom:1px solid var(--line);position:sticky;top:64px;z-index:25}",
    ".topbar{display:flex;gap:7px;flex-wrap:wrap;padding:9px;background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:40}",
    'pin save toolbar to top')
sub(".context{display:none;position:fixed;left:10px;right:10px;bottom:calc(255px + env(safe-area-inset-bottom));max-height:42vh;overflow-y:auto;z-index:60;",
    ".context{display:none;position:fixed;left:10px;right:10px;top:8px;bottom:12px;max-height:none;overflow-y:auto;overscroll-behavior:contain;z-index:60;",
    'make context menu fit short and landscape screens')
sub("function openMenu(){restoreKeyboardAfterMenu=$('keyboard').classList.contains('open');",
    "function openMenu(){restoreKeyboardAfterMenu=$('keyboard').classList.contains('open');if(restoreKeyboardAfterMenu)hideKeyboard();",
    'hide keyboard while context menu is open')
sub("const action=btn.dataset.action,b=rangeBounds(),coords=selectedCoords();closeMenu();if(action==='close')return;",
    "const action=btn.dataset.action,b=rangeBounds(),coords=selectedCoords();if(action!=='close')restoreKeyboardAfterMenu=false;closeMenu();if(action==='close')return;",
    'do not reopen keyboard over selected menu action')
sub("let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0,rangeSelectMode=false,rangeAnchor=null;",
    "let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0,rangeSelectMode=false,rangeAnchor=null,rangeSelectionJustCompleted=false;",
    'guard range selection focus events')
sub("$('gridBody').addEventListener('pointerdown',e=>{const inp=e.target.closest('input[data-r]');if(!inp)return;const r=+inp.dataset.r,c=+inp.dataset.c;activeInput=inp;if(rangeSelectMode){if(!rangeAnchor){rangeAnchor={r,c};setRange(r,c,false);toast('Начальная ячейка выбрана. Коснись конечной ячейки.');}else{state.active={r:rangeAnchor.r,c:rangeAnchor.c};state.range={r0:rangeAnchor.r,c0:rangeAnchor.c,r1:r,c1:c};rangeAnchor=null;rangeSelectMode=false;paintSelection();toast('Диапазон выделен. Длительно нажми на выделение для операций.');}return;}pointerStartX=e.clientX;pointerStartY=e.clientY;longPressFired=false;dragging=true;if(e.shiftKey)setRange(r,c,true);else setRange(r,c,false);clearTimeout(longPressTimer);longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);});",
    "$('gridBody').addEventListener('pointerdown',e=>{const inp=e.target.closest('input[data-r]');if(!inp)return;const r=+inp.dataset.r,c=+inp.dataset.c;activeInput=inp;if(rangeSelectMode){if(!rangeAnchor){rangeAnchor={r,c};setRange(r,c,false);toast('Начальная ячейка выбрана. Коснись конечной ячейки.');}else{state.active={r:rangeAnchor.r,c:rangeAnchor.c};state.range={r0:rangeAnchor.r,c0:rangeAnchor.c,r1:r,c1:c};rangeAnchor=null;rangeSelectMode=false;rangeSelectionJustCompleted=true;paintSelection();toast('Диапазон выделен. Выбери «Интерполяция» в меню.');setTimeout(()=>{rangeSelectionJustCompleted=false;openMenu();},0);}return;}pointerStartX=e.clientX;pointerStartY=e.clientY;longPressFired=false;dragging=true;if(e.shiftKey)setRange(r,c,true);else setRange(r,c,false);clearTimeout(longPressTimer);longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);});",
    'complete range selection and open actions immediately')
sub("$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');if(!el)return;snapshot();",
    "$('gridBody').addEventListener('focusin',e=>{const el=e.target.closest('input[data-r]');if(!el||rangeSelectMode||rangeSelectionJustCompleted)return;snapshot();",
    'prevent focus from breaking range selection')
sub("$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;activeInput=el;showKeyboard(el);});",
    "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;return;}if(rangeSelectMode)return;activeInput=el;showKeyboard(el);});",
    'keep range selection from reopening keyboard')

for required in ['id="grid"', 'function interpolateRange()', 'function insertFunction()', 'function updateProfile()', "STORE='poperechnik.sheet.v2'"]:
    if required not in html:
        raise SystemExit('Spreadsheet source validation failed: ' + required)

target = root / 'app/src/main/assets/www/index.html'
target.write_text(html, encoding='utf-8')
gradle = root / 'app/build.gradle'
g = gradle.read_text(encoding='utf-8')
g = re.sub('versionCode[ ]+[0-9]+', 'versionCode 41', g)
g = re.sub("versionName[ ]+'[^']+'", "versionName '2.0.2'", g)
if 'versionCode 41' not in g or "versionName '2.0.2'" not in g:
    raise SystemExit('Gradle metadata update failed')
gradle.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 2.0.2 unified spreadsheet UI')
# Apply the next spreadsheet UI/export revision.
import gzip as _gzip, base64 as _base64
_patch = _base64.b64decode((repo / 'scripts/patch_spreadsheet_210.py.gz.b64').read_text(encoding='ascii').strip())
exec(compile(_gzip.decompress(_patch).decode('utf-8'), 'patch_spreadsheet_210.py', 'exec'))
# Correct fill-series direction for dragging a single source cell horizontally or vertically.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_h = _h.replace("if(mode==='series'&&width===1)", "if(mode==='series'&&(d.r1>s.r1||d.r0<s.r0)&&width===1)")
_h = _h.replace("else if(mode==='series'&&height===1)", "else if(mode==='series'&&(d.c1>s.c1||d.c0<s.c0)&&height===1)")
_hpath.write_text(_h, encoding='utf-8')


# Compact floating cell toolbar: keep the selected cell visible.
_h = _hpath.read_text(encoding='utf-8')
_old_css = ".context{display:none;position:fixed;left:8px;top:8px;right:auto;bottom:auto;width:min(94vw,520px);max-width:520px;z-index:60;background:#142b3b;color:white;border-radius:12px;padding:7px;box-shadow:0 5px 22px #10253655}.context.open{display:block}.context-title{display:none}.context-grid{display:flex;flex-flow:row nowrap;gap:6px;overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:none;-webkit-overflow-scrolling:touch}.context-grid::-webkit-scrollbar{display:none}.context button{flex:0 0 auto;min-height:40px;border:0;border-radius:8px;background:#fff;color:#17384b;padding:8px 12px;font:600 13px inherit;touch-action:pan-x}.context button.danger{color:#a52d2d}"
_new_css = ".context{display:none;position:fixed;left:8px;top:8px;right:auto;bottom:auto;width:max-content;max-width:calc(100vw - 16px);z-index:60;background:#142b3b;color:white;border-radius:9px;padding:4px;box-shadow:0 3px 12px #10253644}.context.open{display:block}.context-title{display:none}.context-grid{display:flex;flex-flow:row nowrap;gap:4px;max-width:calc(100vw - 24px);overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:none;-webkit-overflow-scrolling:touch}.context-grid::-webkit-scrollbar{display:none}.context button{flex:0 0 auto;min-height:32px;border:0;border-radius:6px;background:#fff;color:#17384b;padding:5px 9px;font:600 12px inherit;touch-action:pan-x}.context button.danger{color:#a52d2d}"
if _old_css not in _h:
    raise SystemExit('Could not locate current context toolbar CSS')
_h = _h.replace(_old_css, _new_css, 1)
_new_fn = """function openMenu(){const b=rangeBounds();$('contextTitle').textContent='Выделено: '+address(b.r0,b.c0)+':'+address(b.r1,b.c1);const panel=$('contextMenu'),selector='td[data-r="'+state.active.r+'"][data-c="'+state.active.c+'"]',cell=$('gridBody').querySelector(selector),rect=cell?.getBoundingClientRect();panel.classList.add('open');const keyboardOpen=$('keyboard').classList.contains('open'),bottomLimit=window.innerHeight-(keyboardOpen?260:8),panelHeight=panel.offsetHeight;let top=rect?rect.top-panelHeight-6:8;if(top<8&&rect)top=rect.bottom+6;if(top+panelHeight>bottomLimit)top=Math.max(8,bottomLimit-panelHeight);let left=rect?Math.min(Math.max(8,rect.left),window.innerWidth-panel.offsetWidth-8):8;panel.style.top=top+'px';panel.style.left=left+'px';}"""
_line_start = _h.index("function openMenu(){")
_line_end = _h.index("\n", _line_start)
_h = _h[:_line_start] + _new_fn + _h[_line_end:]
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 42', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.1'", _gs)
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.1 compact cell toolbar')


# Poperechnik 2.1.2: long-press context menu as a vertical panel from the top-right.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_css = ".context{display:none;position:fixed;left:8px;top:8px;right:auto;bottom:auto;width:max-content;max-width:calc(100vw - 16px);z-index:60;background:#142b3b;color:white;border-radius:9px;padding:4px;box-shadow:0 3px 12px #10253644}.context.open{display:block}.context-title{display:none}.context-grid{display:flex;flex-flow:row nowrap;gap:4px;max-width:calc(100vw - 24px);overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:none;-webkit-overflow-scrolling:touch}.context-grid::-webkit-scrollbar{display:none}.context button{flex:0 0 auto;min-height:32px;border:0;border-radius:6px;background:#fff;color:#17384b;padding:5px 9px;font:600 12px inherit;touch-action:pan-x}.context button.danger{color:#a52d2d}"
_new_css = ".context{display:none;position:fixed;top:8px;right:8px;left:auto;bottom:auto;width:max-content;max-width:min(224px,calc(100vw - 16px));max-height:calc(100dvh - 16px);overflow-y:auto;overscroll-behavior:contain;z-index:60;background:#142b3b;color:white;border-radius:9px;padding:4px;box-shadow:0 3px 12px #10253644}.context.open{display:block}.context-title{display:none}.context-grid{display:flex;flex-flow:column nowrap;gap:3px;width:max-content;max-width:100%;overflow:visible}.context-grid::-webkit-scrollbar{display:none}.context button{display:block;flex:0 0 auto;width:100%;min-height:36px;border:0;border-radius:6px;background:#fff;color:#17384b;padding:6px 8px;text-align:left;font:600 12px inherit;touch-action:manipulation}.context button.danger{color:#a52d2d}"
if _old_css not in _h:
    raise SystemExit('2.1.2: current compact context CSS not found')
_h = _h.replace(_old_css, _new_css, 1)
_start = _h.index("function openMenu(){")
_end = _h.index("\n", _start)
_new_fn = """function openMenu(){const b=rangeBounds();$('contextTitle').textContent='Выделено: '+address(b.r0,b.c0)+':'+address(b.r1,b.c1);const panel=$('contextMenu');panel.classList.add('open');panel.style.top='8px';panel.style.right='8px';panel.style.left='auto';panel.style.bottom='auto';const keyboardOpen=$('keyboard').classList.contains('open');const available=Math.max(120,window.innerHeight-(keyboardOpen?270:16));panel.style.maxHeight=available+'px';}"""
_h = _h[:_start] + _new_fn + _h[_end:]
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 44', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.3'", _gs)
if 'versionCode 44' not in _gs or "versionName '2.1.3'" not in _gs:
    raise SystemExit('2.1.3: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.2 vertical top-right long-press menu')

# 2.1.3: keep Gradle version validation aligned with the prepared release.


# 2.1.4: bind the profile drawing and its title to the currently selected table row.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_head = '<h2>Поперечник выбранной строки</h2><small id="profileStation" style="color:var(--muted)">—</small>'
_new_head = '<h2 id="profileTitle">Поперечник —</h2>'
if _old_head not in _h:
    raise SystemExit('2.1.4: profile heading markup not found')
_h = _h.replace(_old_head, _new_head, 1)
_old_range = "function setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}paintSelection();if(!extend){const v=get(r,c);$('formulaInput').value=v;}}"
_new_range = "function setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}paintSelection();updateProfile();if(!extend){const v=get(r,c);$('formulaInput').value=v;}}"
if _old_range not in _h:
    raise SystemExit('2.1.4: setRange function not found')
_h = _h.replace(_old_range, _new_range, 1)
_old_range_pick = "rangeSelectionJustCompleted=true;paintSelection();toast('Диапазон выделен. Выбери «Интерполяция» в меню.');"
_new_range_pick = "rangeSelectionJustCompleted=true;paintSelection();updateProfile();toast('Диапазон выделен. Выбери «Интерполяция» в меню.');"
if _old_range_pick not in _h:
    raise SystemExit('2.1.4: range selection completion handler not found')
_h = _h.replace(_old_range_pick, _new_range_pick, 1)
_old_station = "const pk=get(r,0);$('profileStation').textContent=pk||'Строка '+(r+1);"
_new_station = "const pk=String(get(r,0)??'').trim();$('profileTitle').textContent=pk?'Поперечник ПК '+pk.replace(/^ПК\\s*/i,''):'Поперечник —';"
if _old_station not in _h:
    raise SystemExit('2.1.4: profile station label code not found')
_h = _h.replace(_old_station, _new_station, 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 45', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.4'", _gs)
if 'versionCode 45' not in _gs or "versionName '2.1.4'" not in _gs:
    raise SystemExit('2.1.4: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.4 selected-row profile')


# 2.1.5: format station values as kilometre+metre picket notation.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_station = "const pk=String(get(r,0)??'').trim();$('profileTitle').textContent=pk?'Поперечник ПК '+pk.replace(/^ПК\s*/i,''):'Поперечник —';"
_new_station = r"""const rawStation=String(get(r,0)??'').trim().replace(/^ПК\s*/i,'');let station=rawStation;if(!rawStation.includes('+')){const compact=rawStation.replace(/^(\d+)[\s,](\d{1,2})$/,'$1.$2').replace(/\s/g,'').replace(',','.');const m=compact.match(/^(\d+)(?:\.(\d+))?$/);if(m){const digits=m[1],km=digits.length>2?digits.slice(0,-2):'0',metres=digits.slice(-2).padStart(2,'0');station=km+'+'+metres+(m[2]?','+m[2]:'');}}$('profileTitle').textContent=station?'Поперечник ПК '+station:'Поперечник —';"""
if _old_station not in _h:
    raise SystemExit('2.1.5: current profile station formatter not found')
_h = _h.replace(_old_station, _new_station, 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 46', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.5'", _gs)
if 'versionCode 46' not in _gs or "versionName '2.1.5'" not in _gs:
    raise SystemExit('2.1.5: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.5 picket notation')

# 2.1.5: ensure the picket-format revision is built by the push workflow.

# 2.1.5: rebuild after formatter escaping correction.


# 2.1.6: separate a normal tap (keyboard) from a deliberate long press (context menu).
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_timer = "longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},560);"
_new_timer = "longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},850);"
if _old_timer not in _h:
    raise SystemExit('2.1.6: long-press timer source not found')
_h = _h.replace(_old_timer, _new_timer, 1)
_click_pattern = re.compile(r"\$\('gridBody'\)\.addEventListener\('click',\s*e\s*=>\s*\{.*?\}\);", re.S)
_click_match = _click_pattern.search(_h)
if not _click_match:
    raise SystemExit('2.1.6: cell click handler source not found')
_new_click = "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(longPressFired){e.preventDefault();e.stopPropagation();longPressFired=false;return;}if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;return;}if(rangeSelectMode)return;activeInput=el;showKeyboard(el);});"
_h = _h[:_click_match.start()] + _new_click + _h[_click_match.end():]
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 47', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.6'", _gs)
if 'versionCode 47' not in _gs or "versionName '2.1.6'" not in _gs:
    raise SystemExit('2.1.6: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.6 tap/long-press separation')


# 2.1.7: long press must dismiss the cell keyboard before opening the context menu.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_timer = "longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;openMenu();},850);"
_new_timer = "longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;hideKeyboard();inp.blur();openMenu();},850);"
if _old_timer not in _h:
    raise SystemExit('2.1.7: long-press timer source not found')
_h = _h.replace(_old_timer, _new_timer, 1)
_old_context = "$('gridBody').addEventListener('contextmenu',e=>{if(e.target.closest('input[data-r]')){e.preventDefault();openMenu();}});"
_new_context = "$('gridBody').addEventListener('contextmenu',e=>{const inp=e.target.closest('input[data-r]');if(inp){e.preventDefault();e.stopPropagation();clearTimeout(longPressTimer);longPressTimer=null;longPressFired=true;dragging=false;hideKeyboard();inp.blur();openMenu();}});"
if _old_context not in _h:
    raise SystemExit('2.1.7: native contextmenu handler not found')
_h = _h.replace(_old_context, _new_context, 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 48', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.7'", _gs)
if 'versionCode 48' not in _gs or "versionName '2.1.7'" not in _gs:
    raise SystemExit('2.1.7: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.7: hide keyboard on long press')


# 2.1.8: a movement gesture immediately dismisses the keyboard and scrolls the sheet.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')

_old_drag = "document.addEventListener('pointermove',e=>{if(!dragging)return;if(Math.hypot(e.clientX-pointerStartX,e.clientY-pointerStartY)>10){clearTimeout(longPressTimer);longPressTimer=null;const hit=document.elementFromPoint(e.clientX,e.clientY)?.closest?.('input[data-r]');if(hit)setRange(+hit.dataset.r,+hit.dataset.c,true);}});"
if _old_drag not in _h:
    raise SystemExit('2.1.8: range-drag pointer handler not found')
_h = _h.replace(_old_drag, '', 1)

_click_marker = "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');"
if _click_marker not in _h:
    raise SystemExit('2.1.8: cell click handler not found')
_h = _h.replace(_click_marker,
    "let suppressNextCellClick=false;\n$('gridBody').addEventListener('pointermove',e=>{if(!dragging)return;if(Math.hypot(e.clientX-pointerStartX,e.clientY-pointerStartY)>10){clearTimeout(longPressTimer);longPressTimer=null;dragging=false;suppressNextCellClick=true;setTimeout(()=>{suppressNextCellClick=false;},500);if($('keyboard').classList.contains('open')){hideKeyboard();const focused=document.activeElement;if(focused&&focused.matches&&focused.matches('input[data-r]'))focused.blur();}}},{passive:true});\n" + _click_marker, 1)
_click_new = "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(suppressNextCellClick){e.preventDefault();e.stopPropagation();suppressNextCellClick=false;return;}"
if _h.count(_click_marker) != 1:
    raise SystemExit('2.1.8: expected one cell click handler')
_h = _h.replace(_click_marker, _click_new, 1)

_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 49', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.8'", _gs)
if 'versionCode 49' not in _gs or "versionName '2.1.8'" not in _gs:
    raise SystemExit('2.1.8: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.8: swipe hides keyboard and scrolls')


# 2.1.9: Android WebView may cancel pointer events when native touch scrolling starts.
# Observe touch movement directly, dismiss the custom keypad, and allow the next tap
# to reopen it even when the previous touch was a scroll gesture.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_touch_anchor = "let suppressNextCellClick=false;"
if _h.count(_touch_anchor) != 1:
    raise SystemExit('2.1.9: click suppression state not found')
_touch_code = """let touchStartX=0,touchStartY=0,touchDidMove=false;
$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;},{passive:true});
$('gridBody').addEventListener('touchmove',e=>{if(e.touches.length!==1)return;if(Math.hypot(e.touches[0].clientX-touchStartX,e.touches[0].clientY-touchStartY)>9){touchDidMove=true;clearTimeout(longPressTimer);longPressTimer=null;dragging=false;suppressNextCellClick=true;if($('keyboard').classList.contains('open')){hideKeyboard();const focused=document.activeElement;if(focused&&focused.matches&&focused.matches('input[data-r]'))focused.blur();}}},{passive:true});
$('gridBody').addEventListener('touchend',()=>{if(touchDidMove){setTimeout(()=>{suppressNextCellClick=false;},700);}touchDidMove=false;},{passive:true});
$('gridBody').addEventListener('touchcancel',()=>{touchDidMove=false;suppressNextCellClick=false;clearTimeout(longPressTimer);longPressTimer=null;dragging=false;},{passive:true});
"""
_h = _h.replace(_touch_anchor, _touch_anchor + "\n" + _touch_code, 1)
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 50', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.9'", _gs)
if 'versionCode 50' not in _gs or "versionName '2.1.9'" not in _gs:
    raise SystemExit('2.1.9: Gradle version update failed')
_hpath.write_text(_h, encoding='utf-8')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.9: touch scrolling dismisses keypad; next tap reopens it')


# 2.1.10: recover keypad activation after a native WebView scroll gesture.
# Reset click suppression at the beginning of every new cell press (capture phase),
# then explicitly restore input focus when the user taps a cell.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_anchor = "let suppressNextCellClick=false;"
if _h.count(_anchor) != 1:
    raise SystemExit('2.1.10: click suppression state not found')
_press_reset = """$('gridBody').addEventListener('pointerdown',e=>{if(e.target.closest('input[data-r]'))suppressNextCellClick=false;},{capture:true,passive:true});
"""
if _h.count(_press_reset) != 0:
    raise SystemExit('2.1.10: pointer reset already exists')
_h = _h.replace(_anchor, _anchor + "\n" + _press_reset, 1)
_click_pattern = re.compile(r"\$\('gridBody'\)\.addEventListener\('click',e=>\{const el=e\.target\.closest\('input\[data-r\]'\);.*?\}\);", re.S)
_click_match = _click_pattern.search(_h)
if not _click_match:
    raise SystemExit('2.1.10: cell click handler not found')
_new_click = "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(suppressNextCellClick){e.preventDefault();e.stopPropagation();suppressNextCellClick=false;return;}if(longPressFired){e.preventDefault();e.stopPropagation();longPressFired=false;return;}if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;return;}if(rangeSelectMode)return;activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}showKeyboard(el);});"
_h = _h[:_click_match.start()] + _new_click + _h[_click_match.end():]
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 51', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.10'", _gs)
if 'versionCode 51' not in _gs or "versionName '2.1.10'" not in _gs:
    raise SystemExit('2.1.10: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.10: reset stale swipe suppression and restore cell focus on tap')


# 2.1.11: activate the custom keypad from the native touchstart path.
# Android WebView can fail to deliver a reliable follow-up click/focus after scrolling;
# a real touch on a cell opens the keypad immediately, while touchmove still dismisses it.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_touch = "$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;},{passive:true});"
_new_touch = "$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;const cell=e.target.closest('input[data-r]');if(cell&&!rangeSelectMode&&!rangeSelectionJustCompleted){activeInput=cell;if(document.activeElement!==cell){try{cell.focus({preventScroll:true});}catch(_){cell.focus();}}showKeyboard(cell);}},{passive:true});"
if _h.count(_old_touch) != 1:
    raise SystemExit('2.1.11: touchstart handler not found uniquely')
_h = _h.replace(_old_touch, _new_touch, 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 52', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.11'", _gs)
if 'versionCode 52' not in _gs or "versionName '2.1.11'" not in _gs:
    raise SystemExit('2.1.11: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.11: open keypad on cell touchstart; swipe still dismisses it')


# 2.1.12: register the missing native bridge used by the custom keypad.
# Hide Samsung/Android IME whenever the spreadsheet keypad takes control and
# again after the Activity resumes; spreadsheet editing remains in the HTML keypad.
_main = root / 'app/src/main/java/ru/poperechnik/app/MainActivity.java'
_java = _main.read_text(encoding='utf-8')
_old_bridge = 'webView.addJavascriptInterface(new FilesBridge(), "AndroidFiles");'
_new_bridge = _old_bridge + '\n        webView.addJavascriptInterface(new AndroidInputBridge(), "AndroidInput");'
if _java.count(_old_bridge) != 1:
    raise SystemExit('2.1.12: AndroidFiles bridge registration not found uniquely')
_java = _java.replace(_old_bridge, _new_bridge, 1)
_bridge_class = """    private class AndroidInputBridge {
        @JavascriptInterface public void setNumericFocused(boolean focused) {
            runOnUiThread(() -> hideSystemKeyboard());
        }
    }

    private void hideSystemKeyboard() {
        if (webView == null) return;
        android.view.inputmethod.InputMethodManager imm =
            (android.view.inputmethod.InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);
        if (imm != null) imm.hideSoftInputFromWindow(webView.getWindowToken(), 0);
    }

"""
_marker = '    private class PrintBridge {'
if _java.count(_marker) != 1:
    raise SystemExit('2.1.12: PrintBridge insertion point not found uniquely')
_java = _java.replace(_marker, _bridge_class + _marker, 1)
_resume_marker = '    private class AndroidInputBridge {'
_resume = """    @Override protected void onResume() {
        super.onResume();
        if (webView != null) webView.postDelayed(() -> hideSystemKeyboard(), 180);
    }

"""
_java = _java.replace(_resume_marker, _resume + _resume_marker, 1)
_main.write_text(_java, encoding='utf-8')

_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_h = _h.replace("if(window.AndroidInput)AndroidInput.setNumericFocused(true);",
                "if(window.AndroidInput)AndroidInput.setNumericFocused(true);", 1)
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 53', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.12'", _gs)
if 'versionCode 53' not in _gs or "versionName '2.1.12'" not in _gs:
    raise SystemExit('2.1.12: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.12: register AndroidInput bridge and suppress system IME')


# 2.1.13: tapping a different cell dismisses the context menu and returns to cell editing.
# The menu is intentionally outside gridBody, so the document click handler ignores
# cell taps while it is open. Handle this on the existing touchstart path before
# restoring focus and showing the custom keypad.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_touch = "$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;const cell=e.target.closest('input[data-r]');if(cell&&!rangeSelectMode&&!rangeSelectionJustCompleted){activeInput=cell;if(document.activeElement!==cell){try{cell.focus({preventScroll:true});}catch(_){cell.focus();}}showKeyboard(cell);}},{passive:true});"
_new_touch = "$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;const cell=e.target.closest('input[data-r]');if(cell&&!rangeSelectMode&&!rangeSelectionJustCompleted){if($('contextMenu').classList.contains('open'))closeMenu();activeInput=cell;if(document.activeElement!==cell){try{cell.focus({preventScroll:true});}catch(_){cell.focus();}}showKeyboard(cell);}},{passive:true});"
if _h.count(_old_touch) != 1:
    raise SystemExit('2.1.13: cell touchstart handler not found uniquely')
_h = _h.replace(_old_touch, _new_touch, 1)

# Also cover non-touch pointer/click activation and prevent the menu from lingering
# if a cell click is delivered without a preceding touchstart.
_old_click = "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(suppressNextCellClick){e.preventDefault();e.stopPropagation();suppressNextCellClick=false;return;}if(longPressFired){e.preventDefault();e.stopPropagation();longPressFired=false;return;}if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;return;}if(rangeSelectMode)return;activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}showKeyboard(el);});"
_new_click = "$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r]');if(!el)return;if(suppressNextCellClick){e.preventDefault();e.stopPropagation();suppressNextCellClick=false;return;}if(longPressFired){e.preventDefault();e.stopPropagation();longPressFired=false;return;}if(rangeSelectionJustCompleted){rangeSelectionJustCompleted=false;return;}if(rangeSelectMode)return;if($('contextMenu').classList.contains('open'))closeMenu();activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}showKeyboard(el);});"
if _h.count(_old_click) != 1:
    raise SystemExit('2.1.13: cell click handler not found uniquely')
_h = _h.replace(_old_click, _new_click, 1)
_hpath.write_text(_h, encoding='utf-8')

_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 54', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.13'", _gs)
if 'versionCode 54' not in _gs or "versionName '2.1.13'" not in _gs:
    raise SystemExit('2.1.13: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.13: close context menu when another cell is tapped and reopen custom keypad')


# 2.1.14: make cell tap and long-press mutually exclusive on Android WebView.
# The native WebView contextmenu event was opening the app menu independently
# of the deliberate 850ms long-press timer. Suppress the native event; only the
# app timer may open the context menu. Reset stale longPressFired on every new tap.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_context = "$('gridBody').addEventListener('contextmenu',e=>{const inp=e.target.closest('input[data-r]');if(inp){e.preventDefault();e.stopPropagation();clearTimeout(longPressTimer);longPressTimer=null;longPressFired=true;dragging=false;hideKeyboard();inp.blur();openMenu();}});"
_new_context = "$('gridBody').addEventListener('contextmenu',e=>{if(e.target.closest('input[data-r]')){e.preventDefault();e.stopPropagation();}});"
if _h.count(_old_context) != 1:
    raise SystemExit('2.1.14: native contextmenu handler not found uniquely')
_h = _h.replace(_old_context, _new_context, 1)

_old_touch = "$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;const cell=e.target.closest('input[data-r]');if(cell&&!rangeSelectMode&&!rangeSelectionJustCompleted){if($('contextMenu').classList.contains('open'))closeMenu();activeInput=cell;if(document.activeElement!==cell){try{cell.focus({preventScroll:true});}catch(_){cell.focus();}}showKeyboard(cell);}},{passive:true});"
_new_touch = "$('gridBody').addEventListener('touchstart',e=>{if(e.touches.length!==1)return;suppressNextCellClick=false;longPressFired=false;touchDidMove=false;touchStartX=e.touches[0].clientX;touchStartY=e.touches[0].clientY;const cell=e.target.closest('input[data-r]');if(cell&&!rangeSelectMode&&!rangeSelectionJustCompleted){if($('contextMenu').classList.contains('open'))closeMenu();activeInput=cell;if(document.activeElement!==cell){try{cell.focus({preventScroll:true});}catch(_){cell.focus();}}showKeyboard(cell);}},{passive:true});"
if _h.count(_old_touch) != 1:
    raise SystemExit('2.1.14: cell touchstart handler not found uniquely')
_h = _h.replace(_old_touch, _new_touch, 1)

_old_reset = "$('gridBody').addEventListener('pointerdown',e=>{if(e.target.closest('input[data-r]'))suppressNextCellClick=false;},{capture:true,passive:true});"
_new_reset = "$('gridBody').addEventListener('pointerdown',e=>{if(e.target.closest('input[data-r]')){suppressNextCellClick=false;longPressFired=false;}},{capture:true,passive:true});"
if _h.count(_old_reset) != 1:
    raise SystemExit('2.1.14: pointerdown reset handler not found uniquely')
_h = _h.replace(_old_reset, _new_reset, 1)

_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 55', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.14'", _gs)
if 'versionCode 55' not in _gs or "versionName '2.1.14'" not in _gs:
    raise SystemExit('2.1.14: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.14: only deliberate long press opens context menu; next cell tap restores keypad')

# 2.1.15: replace the fill popup with a three-state selection handle.
# Tap cycles: green=extend selection, amber=copy/fill, blue=four-way move.
# Drag performs the action selected by the current handle state.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')

_old_css = ".fill-handle{position:absolute;right:-1px;bottom:-1px;width:14px;height:14px;padding:0;border:2px solid #fff;border-radius:3px;background:#176b87;z-index:7;touch-action:none;box-shadow:0 0 0 1px #176b87}"
_new_css = ".fill-handle{position:absolute;right:-2px;bottom:-2px;width:17px;height:17px;padding:0;border:2px solid #fff;border-radius:4px;background:#159447;color:#fff;font:bold 12px Arial;line-height:13px;text-align:center;z-index:7;touch-action:none;box-shadow:0 0 0 1px #159447}.fill-handle.mode-1{background:#e3a21a;box-shadow:0 0 0 1px #e3a21a}.fill-handle.mode-2{width:23px;height:23px;right:-4px;bottom:-4px;border-radius:50%;background:#176b87;font-size:17px;line-height:18px;box-shadow:0 0 0 1px #176b87}"
if _h.count(_old_css) != 1:
    raise SystemExit('2.1.15: fill handle CSS not found uniquely')
_h = _h.replace(_old_css, _new_css, 1)

_h = _h.replace("handle=(r===bnd.r1&&i===bnd.c1)?'<button class=\"fill-handle\" type=\"button\" aria-label=\"Протянуть заполнение\"></button>':'';",
                "handle=(r===bnd.r1&&i===bnd.c1)?'<button class=\"fill-handle mode-'+fillMode+'\" type=\"button\" aria-label=\"Режим маркера\">'+(fillMode===2?'✥':'')+'</button>':'';", 1)
if "mode-'+fillMode" not in _h:
    raise SystemExit('2.1.15: render fill handle markup replacement failed')

_h = _h.replace("let fillDrag=null;",
                "let fillMode=0,fillDrag=null;", 1)
if "let fillMode=0,fillDrag=null;" not in _h:
    raise SystemExit('2.1.15: fill drag state not found')

_old_paint = "h.className='fill-handle';h.type='button';h.setAttribute('aria-label','Протянуть заполнение');end.appendChild(h);"
_new_paint = "h.className='fill-handle mode-'+fillMode;h.type='button';h.setAttribute('aria-label','Режим маркера: '+(['выделение','копирование','перемещение'][fillMode]));h.textContent=fillMode===2?'✥':'';end.appendChild(h);"
if _h.count(_old_paint) != 1:
    raise SystemExit('2.1.15: selection marker creation not found uniquely')
_h = _h.replace(_old_paint, _new_paint, 1)

_start = _h.find("$('gridBody').addEventListener('pointerdown',e=>{const h=e.target.closest('.fill-handle');")
_end_marker = "});\n\nlet pinchStartDistance="
_end = _h.find(_end_marker, _start)
if _start < 0 or _end < 0:
    raise SystemExit('2.1.15: old fill drag handlers not found')
_new_handlers = """$('gridBody').addEventListener('pointerdown',e=>{const h=e.target.closest('.fill-handle');if(!h)return;e.preventDefault();e.stopPropagation();const b=rangeBounds();fillDrag={pointerId:e.pointerId,mode:fillMode,src:{...b},dest:{...b},startX:e.clientX,startY:e.clientY,moved:false};try{$('gridBody').setPointerCapture(e.pointerId);}catch(_){}});
function translatedFormula(v,dr,dc){return String(v).replace(/(\\$?)([A-Z]{1,3})(\\$?)(\\d+)/g,(m,ca,letters,ra,row)=>{let ix=0;for(const ch of letters)ix=ix*26+ch.charCodeAt(0)-64;let col=ca?ix:Math.max(1,ix+dc),rr=ra?+row:Math.max(1,+row+dr);let name='';while(col){const rem=(col-1)%26;name=String.fromCharCode(65+rem)+name;col=Math.floor((col-1)/26);}return ca+name+ra+rr;});}
document.addEventListener('pointermove',e=>{if(!fillDrag)return;if(!fillDrag.moved&&Math.hypot(e.clientX-fillDrag.startX,e.clientY-fillDrag.startY)<8)return;fillDrag.moved=true;const hit=document.elementFromPoint(e.clientX,e.clientY)?.closest?.('input[data-r][data-c]');if(!hit)return;const r=+hit.dataset.r,c=+hit.dataset.c,s=fillDrag.src;if(fillDrag.mode===2){const h=s.r1-s.r0+1,w=s.c1-s.c0+1;const r0=Math.max(0,Math.min(state.rows.length-h,r)),c0=Math.max(0,Math.min(state.columns.length-w,c));fillDrag.dest={r0,c0,r1:r0+h-1,c1:c0+w-1};}else fillDrag.dest={r0:Math.min(s.r0,r),r1:Math.max(s.r1,r),c0:Math.min(s.c0,c),c1:Math.max(s.c1,c)};if(fillDrag.mode===0)state.range={r0:fillDrag.dest.r0,c0:fillDrag.dest.c0,r1:fillDrag.dest.r1,c1:fillDrag.dest.c1};paintSelection();});
document.addEventListener('pointerup',e=>{if(!fillDrag)return;const drag=fillDrag;fillDrag=null;const s=drag.src,d=drag.dest;if(!drag.moved){fillMode=(fillMode+1)%3;paintSelection();toast(['Режим выделения','Режим копирования','Режим перемещения'][fillMode]);return;}if(d.r0===s.r0&&d.r1===s.r1&&d.c0===s.c0&&d.c1===s.c1)return;if(drag.mode===0){state.range={r0:d.r0,c0:d.c0,r1:d.r1,c1:d.c1};state.active={r:d.r0,c:d.c0};paintSelection();return;}snapshot();const height=s.r1-s.r0+1,width=s.c1-s.c0+1,matrix=[];for(let r=0;r<height;r++){const row=[];for(let c=0;c<width;c++)row.push(get(s.r0+r,s.c0+c));matrix.push(row);}if(drag.mode===1){for(let r=d.r0;r<=d.r1;r++)for(let c=d.c0;c<=d.c1;c++){if(r>=s.r0&&r<=s.r1&&c>=s.c0&&c<=s.c1)continue;const sr=(r-s.r0+height)%height,sc=(c-s.c0+width)%width;let v=matrix[sr][sc];if(typeof v==='string'&&v.startsWith('='))v=translatedFormula(v,r-(s.r0+sr),c-(s.c0+sc));set(r,c,v);}}else{for(let r=s.r0;r<=s.r1;r++)for(let c=s.c0;c<=s.c1;c++){if(r<d.r0||r>d.r1||c<d.c0||c>d.c1)set(r,c,'');}for(let r=0;r<height;r++)for(let c=0;c<width;c++)set(d.r0+r,d.c0+c,matrix[r][c]);}state.range={r0:d.r0,c0:d.c0,r1:d.r1,c1:d.c1};state.active={r:d.r0,c:d.c0};render();save();toast(drag.mode===1?'Ячейки скопированы.':'Диапазон перемещён.');});

"""
_h = _h[:_start] + _new_handlers + _h[_end+3:]

_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 56', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.15'", _gs)
if 'versionCode 56' not in _gs or "versionName '2.1.15'" not in _gs:
    raise SystemExit('2.1.15: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.15: three-state selection/copy/move marker')



# 2.1.16: show the selected row's cross-section in a full-screen preview.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_preview_css = """
.profile-preview{position:fixed;inset:0;z-index:120;background:rgba(7,18,27,.88);display:none;align-items:center;justify-content:center;padding:env(safe-area-inset-top) 10px env(safe-area-inset-bottom);}.profile-preview.open{display:flex}.profile-preview-panel{width:100%;height:100%;max-width:900px;background:#fff;border-radius:14px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 12px 50px #0007}.profile-preview-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:13px 15px;border-bottom:1px solid #d9e2e8;flex-shrink:0}.profile-preview-head h2{font-size:18px;margin:0;color:#172b3a}.profile-preview-close{width:42px;height:42px;border:0;border-radius:50%;background:#edf2f5;color:#172b3a;font-size:30px;line-height:1;flex-shrink:0}.profile-preview-body{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;overflow:auto;padding:10px}.profile-preview-body svg{display:block;width:100%;height:auto;max-height:calc(100vh - 145px);background:#fbfdfe;border:1px solid #d9e2e8;border-radius:10px}.profile-preview-summary{padding:12px;text-align:center;font-weight:700;color:#147d58;font-size:16px;flex-shrink:0}@media(orientation:landscape){.profile-preview-body svg{max-height:calc(100vh - 115px)}}
"""
if _h.count('</style>') != 1: raise SystemExit('2.1.16: style end not unique')
_h = _h.replace('</style>', _preview_css + '</style>', 1)
_preview_html = """<div class="profile-preview" id="profilePreview" role="dialog" aria-modal="true" aria-label="Просмотр поперечника"><div class="profile-preview-panel"><div class="profile-preview-head"><h2 id="profilePreviewTitle">Поперечник</h2><button class="profile-preview-close" id="profilePreviewClose" type="button" aria-label="Закрыть">×</button></div><div class="profile-preview-body"><svg id="profilePreviewSvg" viewBox="0 0 720 300" role="img" aria-label="Просмотр поперечного профиля"></svg><div class="profile-preview-summary" id="profilePreviewArea">S = — м²</div></div></div></div>"""
if _h.count('<div class="toast" id="toast">') != 1: raise SystemExit('2.1.16: toast insertion point not unique')
_h = _h.replace('<div class="toast" id="toast">', _preview_html + '<div class="toast" id="toast">', 1)
_old_action = "if(action==='profile'){$('profileCard').classList.remove('hidden');$('profileCard').scrollIntoView({behavior:'smooth',block:'nearest'});return;}"
_new_action = "if(action==='profile'){openProfilePreview();return;}"
if _h.count(_old_action) != 1: raise SystemExit('2.1.16: profile menu action not found uniquely')
_h = _h.replace(_old_action, _new_action, 1)
_js_anchor = "$('contextMenu').addEventListener('click',async e=>{"
_preview_js = """function openProfilePreview(){updateProfile();$('profilePreviewTitle').textContent=$('profileTitle').textContent;$('profilePreviewSvg').innerHTML=$('profile').innerHTML;$('profilePreviewSvg').setAttribute('viewBox',$('profile').getAttribute('viewBox')||'0 0 720 300');$('profilePreviewArea').textContent=$('profileArea').textContent;$('profilePreview').classList.add('open');hideKeyboard();}function closeProfilePreview(){$('profilePreview').classList.remove('open');} $('profilePreviewClose').addEventListener('click',closeProfilePreview);document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('profilePreview').classList.contains('open'))closeProfilePreview();});"""
if _h.count(_js_anchor) != 1: raise SystemExit('2.1.16: JS insertion point not unique')
_h = _h.replace(_js_anchor, _preview_js + _js_anchor, 1)
_hpath.write_text(_h,encoding='utf-8')
_g=root/'app/build.gradle'
_gs=_g.read_text(encoding='utf-8')
_gs=re.sub('versionCode[ ]+[0-9]+','versionCode 57',_gs)
_gs=re.sub("versionName[ ]+'[^']+'","versionName '2.1.16'",_gs)
if 'versionCode 57' not in _gs or "versionName '2.1.16'" not in _gs: raise SystemExit('2.1.16: Gradle version update failed')
_g.write_text(_gs,encoding='utf-8')
print('Prepared Poperechnik 2.1.16: full-screen cross-section preview')


# 2.1.17: whenever the user selects a different cell, reset the fill handle
# to its default green selection mode. Cycling the marker remains local to the
# current selection; it must not leak into a newly selected cell.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_range = "function setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}paintSelection();updateProfile();if(!extend){const v=get(r,c);$('formulaInput').value=v;}}"
_new_range = "function setRange(r,c,extend=false){if(extend){state.range.r1=r;state.range.c1=c;}else{if(state.active.r!==r||state.active.c!==c)fillMode=0;state.active={r,c};state.range={r0:r,c0:c,r1:r,c1:c};}paintSelection();updateProfile();if(!extend){const v=get(r,c);$('formulaInput').value=v;}}"
if _h.count(_old_range) != 1:
    raise SystemExit('2.1.17: setRange function not found uniquely')
_h = _h.replace(_old_range, _new_range, 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 58', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.17'", _gs)
if 'versionCode 58' not in _gs or "versionName '2.1.17'" not in _gs:
    raise SystemExit('2.1.17: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.17: reset marker mode to green when selecting a different cell')


# 2.1.18: remove large mode-change toast hints. The marker itself communicates
# the current state through its color/shape; keep the three actions unobtrusive.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_old_mode_toast = "paintSelection();toast(['Режим выделения','Режим копирования','Режим перемещения'][fillMode]);return;"
_new_mode_toast = "paintSelection();return;"
if _h.count(_old_mode_toast) != 1:
    raise SystemExit('2.1.18: marker mode toast handler not found uniquely')
_h = _h.replace(_old_mode_toast, _new_mode_toast, 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 59', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.18'", _gs)
if 'versionCode 59' not in _gs or "versionName '2.1.18'" not in _gs:
    raise SystemExit('2.1.18: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.18: removed large mode-change hints; marker remains visual mode indicator')


# 2.1.19: preserve an existing multi-cell selection when interacting inside it.
# Use capture-phase handlers so earlier cell handlers cannot collapse the range.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_range_menu_js = r"""
// Intercept interaction inside an existing multi-cell selection before cell handlers
// can replace it with a single-cell selection. Long press opens the range menu.
let rangeMenuPress=false,rangeMenuTimer=null,rangeMenuX=0,rangeMenuY=0,rangeMenuSuppressClick=false,rangeMenuOpened=false;
const rangeMenuGrid=$('gridBody');
function rangeMenuCell(e){
  const cell=e.target.closest('input[data-r][data-c]');if(!cell)return null;
  const r=+cell.dataset.r,c=+cell.dataset.c,b=rangeBounds();
  if(b.r0===b.r1&&b.c0===b.c1)return null;
  return r>=b.r0&&r<=b.r1&&c>=b.c0&&c<=b.c1?cell:null;
}
rangeMenuGrid.addEventListener('pointerdown',e=>{
  if(!rangeMenuCell(e))return;
  e.preventDefault();e.stopImmediatePropagation();
  rangeMenuPress=true;rangeMenuOpened=false;rangeMenuSuppressClick=true;rangeMenuX=e.clientX;rangeMenuY=e.clientY;
  clearTimeout(rangeMenuTimer);
  rangeMenuTimer=setTimeout(()=>{if(!rangeMenuPress)return;rangeMenuOpened=true;hideKeyboard();openMenu();},560);
},true);
rangeMenuGrid.addEventListener('pointermove',e=>{
  if(rangeMenuPress&&Math.hypot(e.clientX-rangeMenuX,e.clientY-rangeMenuY)>12){
    clearTimeout(rangeMenuTimer);rangeMenuTimer=null;rangeMenuPress=false;rangeMenuSuppressClick=false;
  }
},true);
rangeMenuGrid.addEventListener('pointerup',()=>{
  const shouldOpen=rangeMenuPress&&!rangeMenuOpened;
  clearTimeout(rangeMenuTimer);rangeMenuTimer=null;
  if(shouldOpen){rangeMenuOpened=true;hideKeyboard();openMenu();}
  rangeMenuPress=false;
},true);
rangeMenuGrid.addEventListener('pointercancel',()=>{
  clearTimeout(rangeMenuTimer);rangeMenuTimer=null;rangeMenuPress=false;rangeMenuSuppressClick=false;rangeMenuOpened=false;
},true);
rangeMenuGrid.addEventListener('click',e=>{
  if(!rangeMenuSuppressClick)return;
  e.preventDefault();e.stopImmediatePropagation();rangeMenuSuppressClick=false;
},true);
"""
if _h.count('})();') != 1:
    raise SystemExit('2.1.19: expected one application IIFE closing point')
_h = _h.replace('})();', _range_menu_js + '\n})();', 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 60', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.19'", _gs)
if 'versionCode 60' not in _gs or "versionName '2.1.19'" not in _gs:
    raise SystemExit('2.1.19: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.19: preserve selected ranges and open context menu on tap/long press')


# 2.1.20: show source and destination ranges during copy/move drags.
# This is a visual-only wrapper around the existing selection painter.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')
_drag_preview_css = """
#gridBody td.drag-source{background-color:rgba(25,118,210,.13)!important;box-shadow:inset 0 0 0 2px #1976d2!important;position:relative;z-index:1}
#gridBody td.drag-destination{background-color:rgba(239,145,35,.18)!important;box-shadow:inset 0 0 0 2px #ef9123!important;position:relative;z-index:2}
#gridBody td.drag-source.drag-destination{background-color:rgba(155,105,190,.18)!important;box-shadow:inset 0 0 0 2px #8e5bb5, inset 0 0 0 4px #1976d2!important}
"""
if _h.count('</style>') != 1:
    raise SystemExit('2.1.20: expected one style closing tag')
_h = _h.replace('</style>', _drag_preview_css + '\n</style>', 1)
_drag_preview_js = r"""
const __paintSelectionWithDragPreview = paintSelection;
paintSelection = function(){
  __paintSelectionWithDragPreview();
  const drag = fillDrag && (fillDrag.mode===1 || fillDrag.mode===2) ? fillDrag : null;
  const cells = document.querySelectorAll('#gridBody input[data-r][data-c]');
  cells.forEach(input=>{
    const td=input.closest('td');if(!td)return;
    const r=+input.dataset.r,c=+input.dataset.c;
    const src=!!drag && r>=drag.src.r0&&r<=drag.src.r1&&c>=drag.src.c0&&c<=drag.src.c1;
    const dst=!!drag && r>=drag.dest.r0&&r<=drag.dest.r1&&c>=drag.dest.c0&&c<=drag.dest.c1;
    td.classList.toggle('drag-source',src);
    td.classList.toggle('drag-destination',dst);
  });
};
"""
if _h.count('})();') != 1:
    raise SystemExit('2.1.20: expected one application IIFE closing point')
_h = _h.replace('})();', _drag_preview_js + '\n})();', 1)
_hpath.write_text(_h, encoding='utf-8')
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 61', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.20'", _gs)
if 'versionCode 61' not in _gs or "versionName '2.1.20'" not in _gs:
    raise SystemExit('2.1.20: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
print('Prepared Poperechnik 2.1.20: blue source and orange destination range indicators')


# 2.1.21: correct version after applying the 2.1.20 base patch.
_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 64', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.23'", _gs)
if 'versionCode 64' not in _gs or "versionName '2.1.23'" not in _gs:
    raise SystemExit('2.1.23: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')
# Build-time guard: interaction patches must run inside the application IIFE,
# where table state and helper functions (rangeBounds, openMenu, fillDrag) are scoped.
_final_html = _hpath.read_text(encoding='utf-8')
_iife_end = _final_html.find('})();')
if _iife_end < 0 or _final_html.count('})();') != 1:
    raise SystemExit('2.1.21: application IIFE boundary is missing or ambiguous')
for _needle in ("let rangeMenuPress=", "const __paintSelectionWithDragPreview = paintSelection;"):
    if _final_html.find(_needle) < 0 or _final_html.find(_needle) > _iife_end:
        raise SystemExit('2.1.21: interaction patch was emitted outside application scope: ' + _needle)
if _final_html.find("rangeMenuGrid.addEventListener('pointerdown'") > _iife_end:
    raise SystemExit('2.1.21: range menu handler is outside application scope')
if "stationplus" not in _final_html or "querySelector(" not in _final_html:
    raise SystemExit('2.1.23: keypad sign-toggle recovery selector missing')
if "if(!el||!el.isConnected){el=cellInput(state.active.r,state.active.c);activeInput=el;}" not in _final_html:
    raise SystemExit('2.1.23: keypad live-cell recovery missing')
if "if(!btn)return;let el=activeInput;" not in _final_html:
    raise SystemExit('2.1.23: keypad empty-target recovery missing')
print('Prepared Poperechnik 2.1.23: keypad sign-toggle recovery and live-cell rebinding')

# 2.1.24: keyboard navigation, advanced math panel, and persistent memory.
_hpath = root / 'app/src/main/assets/www/index.html'
_h = _hpath.read_text(encoding='utf-8')

def _replace_once(old, new, label):
    global _h
    count = _h.count(old)
    if count != 1:
        raise SystemExit('2.1.24: ' + label + ': expected one match, found ' + str(count))
    _h = _h.replace(old, new, 1)

_replace_once(
    '<button class="kb-hide" data-key="hide">Скрыть клавиатуру ↓</button>',
    '<div class="kb-toolbar"><button data-key="toggle-math">ƒx Математика</button><span id="memoryIndicator">M: —</span><button data-key="angle-mode">DEG</button></div><button class="kb-hide" data-key="hide">Скрыть клавиатуру ↓</button>',
    'keyboard toolbar'
)
_replace_once(
    '<button class="action" data-key="done">Готово</button>\n</div>',
    '<button class="action" data-key="done">Enter ↵</button>\n<div class="kb-advanced"><button data-key="math-sqrt">√x</button><button data-key="math-square">x²</button><button data-key="math-power">xʸ</button><button data-key="math-recip">1/x</button><button data-key="math-sin">sin</button><button data-key="math-cos">cos</button><button data-key="math-tan">tan</button><button data-key="math-pi">π</button><button data-key="math-open">(</button><button data-key="math-close">)</button><button data-key="math-div">÷</button><button data-key="math-mul">×</button><button data-key="math-sub">−</button><button data-key="math-add">+</button><button data-key="mem-ms">MS</button><button data-key="mem-mr">MR</button><button data-key="mem-mc">MC</button></div>\n</div>',
    'advanced keypad'
)
_replace_once(
    '.keyboard.open{display:grid}.keyboard button.kb-hide{',
    '.keyboard.open{display:grid}.kb-toolbar{grid-column:1/-1;display:grid;grid-template-columns:1fr auto auto;gap:6px;align-items:center}.keyboard .kb-toolbar button{height:30px;font-size:13px}.kb-toolbar span{font-size:12px;color:#425b68;white-space:nowrap}.kb-advanced{display:none;grid-column:1/-1;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}.keyboard .kb-advanced button{height:42px;font-size:17px}.keyboard.math-open>button{display:none}.keyboard.math-open>button.kb-hide{display:block;grid-column:1/-1;height:30px;font-size:13px}.keyboard.math-open .kb-advanced{display:grid}.keyboard button.kb-hide{',
    'advanced keyboard styles'
)
_replace_once('body.kb-open{padding-bottom:calc(265px + env(safe-area-inset-bottom))}', 'body.kb-open{padding-bottom:calc(315px + env(safe-area-inset-bottom))}', 'reserve space for expanded keypad')
_replace_once(
    "else if(key==='done'){save();$('keyboard').classList.remove('open');document.body.classList.remove('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(false);activeInput=el;return;}",
    "else if(key==='done'){const r=+el.dataset.r+1,c=+el.dataset.c;if(r>=state.rows.length)state.rows.push({});setActive(r,c,true);const next=cellInput(r,c);if(next){activeInput=next;showKeyboard(next);}save();return;}",
    'Enter moves down'
)

# Expand the safe formula parser. Trigonometric input/output uses the selected DEG/RAD mode.
_replace_once(
    r"expr.match(/\s*(SUM|AVERAGE|MIN|MAX|ABS|ROUND|[A-Z]+[0-9]+|[0-9]+(?:[.,][0-9]+)?|[()+*/,:-])\s*/gi)",
    r"expr.match(/\s*(SUM|AVERAGE|MIN|MAX|ABS|ROUND|SQRT|SIN|COS|TAN|ASIN|ACOS|ATAN|POW|RECIP|PI|[A-Z]+[0-9]+|[0-9]+(?:[.,][0-9]+)?|[()+*/^,:-])\s*/gi)",
    'math parser tokens'
)
_replace_once(
    "if(t&&/^(SUM|AVERAGE|MIN|MAX|ABS|ROUND)$/i.test(t))",
    "if(t&&/^(SUM|AVERAGE|MIN|MAX|ABS|ROUND|SQRT|SIN|COS|TAN|ASIN|ACOS|ATAN|POW|RECIP)$/i.test(t))",
    'math parser functions'
)
_replace_once(
    "if(fn==='ABS')return Math.abs(args[0]);return Number(args[0].toFixed(args[1]??0));",
    "if(fn==='ABS')return Math.abs(args[0]);if(fn==='SQRT')return Math.sqrt(args[0]);if(fn==='POW')return Math.pow(args[0],args[1]);if(fn==='RECIP')return 1/args[0];if(fn==='SIN')return Math.sin(angleMode==='DEG'?args[0]*Math.PI/180:args[0]);if(fn==='COS')return Math.cos(angleMode==='DEG'?args[0]*Math.PI/180:args[0]);if(fn==='TAN')return Math.tan(angleMode==='DEG'?args[0]*Math.PI/180:args[0]);if(fn==='ASIN'){const z=Math.asin(args[0]);return angleMode==='DEG'?z*180/Math.PI:z;}if(fn==='ACOS'){const z=Math.acos(args[0]);return angleMode==='DEG'?z*180/Math.PI:z;}if(fn==='ATAN'){const z=Math.atan(args[0]);return angleMode==='DEG'?z*180/Math.PI:z;}return Number(args[0].toFixed(args[1]??0));",
    'math parser calculations'
)
_replace_once(
    "const n=parseNum(t);if(Number.isFinite(n))return n;throw Error('value');",
    "if(t==='PI')return Math.PI;const n=parseNum(t);if(Number.isFinite(n))return n;throw Error('value');",
    'pi constant'
)
_replace_once(
    "function unary(){if(peek()==='-'){take();return -unary();}if(peek()==='+'){take();return unary();}return primary();}",
    "function unary(){if(peek()==='-'){take();return -unary();}if(peek()==='+'){take();return unary();}let v=primary();if(peek()==='^'){take();v=Math.pow(v,unary());}return v;}",
    'power operator'
)
_replace_once(
    "let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0,rangeSelectMode=false,rangeAnchor=null,rangeSelectionJustCompleted=false;",
    "let activeInput=null,dragging=false,longPressTimer=null,longPressFired=false,pointerStartX=0,pointerStartY=0,rangeSelectMode=false,rangeAnchor=null,rangeSelectionJustCompleted=false;\nlet angleMode='DEG',mathMemory=null;",
    'math mode state'
)

_math_js = r"""
function updateMemoryIndicator(){
  const el=$('memoryIndicator');if(!el)return;
  el.textContent=mathMemory===null?'M: —':'M: '+String(Number(mathMemory.toPrecision(10))).replace('.',',');
}
function persistMathMemory(){
  try{if(mathMemory===null)localStorage.removeItem('poperechnik.math.memory.v1');else localStorage.setItem('poperechnik.math.memory.v1',String(mathMemory));}catch(e){}
  updateMemoryIndicator();
}
try{const savedMemory=localStorage.getItem('poperechnik.math.memory.v1');if(savedMemory!==null&&Number.isFinite(Number(savedMemory)))mathMemory=Number(savedMemory);}catch(e){}
function mathCell(){
  let el=activeInput;if(!el||!el.isConnected){el=cellInput(state.active.r,state.active.c);activeInput=el;}return el;
}
function mathWrite(el,value,caret){
  const r=+el.dataset.r,c=+el.dataset.c;
  el.value=String(value);set(r,c,el.value);$('formulaInput').value=el.value;updateProfile();scheduleSave();
  try{el.focus();el.setSelectionRange(caret,caret);}catch(e){}
}
function mathInsert(token){
  const el=mathCell();if(!el)return;
  let v=el.value,a=el.selectionStart??v.length,b=el.selectionEnd??a;
  if(!v.startsWith('=')){v='='+v;a++;b++;}
  const out=v.slice(0,a)+token+v.slice(b);mathWrite(el,out,a+token.length);
}
function mathFunction(name){
  const el=mathCell();if(!el)return;
  const raw=el.value.trim(),n=parseNum(raw);
  if(raw&&!raw.startsWith('=')&&Number.isFinite(n)){
    if(name==='SQRT')return mathWrite(el,'=SQRT('+raw+')',raw.length+7);
    if(name==='SIN'||name==='COS'||name==='TAN')return mathWrite(el,'='+name+'('+raw+')',raw.length+name.length+3);
    if(name==='RECIP')return mathWrite(el,'=1/('+raw+')',raw.length+4);
  }
  mathInsert(name+'(');
}
function setMathPanel(open){
  $('keyboard').classList.toggle('math-open',!!open);
  const b=$('keyboard').querySelector('[data-key="toggle-math"]');
  if(b)b.textContent=open?'123 Числа':'ƒx Математика';
}
function runMathKey(key){
  const el=mathCell();if(!el)return;
  if(key==='mem-ms'){
    const value=valueAt(+el.dataset.r,+el.dataset.c);
    if(!Number.isFinite(value)){toast('В активной ячейке нет числового значения.');return;}
    mathMemory=value;persistMathMemory();toast('Значение сохранено в памяти.');return;
  }
  if(key==='mem-mc'){mathMemory=null;persistMathMemory();toast('Память очищена.');return;}
  if(key==='mem-mr'){
    if(mathMemory===null){toast('Память пуста.');return;}
    const v=String(Number(mathMemory.toPrecision(12))),raw=el.value;
    if(raw.startsWith('='))mathInsert(v);
    else{const a=el.selectionStart??raw.length,b=el.selectionEnd??a;const out=raw.slice(0,a)+v+raw.slice(b);mathWrite(el,out,a+v.length);}
    return;
  }
  if(key==='angle-mode'){angleMode=angleMode==='DEG'?'RAD':'DEG';const b=$('keyboard').querySelector('[data-key="angle-mode"]');if(b)b.textContent=angleMode;return;}
  const tokens={'math-square':'^2','math-power':'^(','math-pi':'PI','math-open':'(','math-close':')','math-div':'/','math-mul':'*','math-sub':'-','math-add':'+'};
  if(key==='math-sqrt')return mathFunction('SQRT');
  if(key==='math-sin')return mathFunction('SIN');
  if(key==='math-cos')return mathFunction('COS');
  if(key==='math-tan')return mathFunction('TAN');
  if(key==='math-recip')return mathFunction('RECIP');
  if(Object.prototype.hasOwnProperty.call(tokens,key))return mathInsert(tokens[key]);
}
$('keyboard').addEventListener('click',e=>{
  const btn=e.target.closest('button[data-key]');if(!btn)return;
  const key=btn.dataset.key;
  if(key==='toggle-math'){e.preventDefault();e.stopImmediatePropagation();setMathPanel(!$('keyboard').classList.contains('math-open'));return;}
  if(key==='angle-mode'||key.startsWith('math-')||key.startsWith('mem-')){
    e.preventDefault();e.stopImmediatePropagation();runMathKey(key);return;
  }
},true);
let keyboardTouchX=0,keyboardTouchY=0;
$('keyboard').addEventListener('touchstart',e=>{
  if(e.touches.length!==1)return;
  keyboardTouchX=e.touches[0].clientX;keyboardTouchY=e.touches[0].clientY;
},{passive:true});
$('keyboard').addEventListener('touchend',e=>{
  if(!e.changedTouches.length)return;
  const dx=e.changedTouches[0].clientX-keyboardTouchX,dy=e.changedTouches[0].clientY-keyboardTouchY;
  if(Math.abs(dx)>48&&Math.abs(dx)>Math.abs(dy)*1.25){
    e.preventDefault();setMathPanel(dx<0);
  }
},{passive:false});
updateMemoryIndicator();
"""
if _h.count('})();') != 1:
    raise SystemExit('2.1.24: expected one application IIFE closing point')
_h = _h.replace('})();', _math_js + '\n})();', 1)
_hpath.write_text(_h, encoding='utf-8')

_g = root / 'app/build.gradle'
_gs = _g.read_text(encoding='utf-8')
_gs = re.sub('versionCode[ ]+[0-9]+', 'versionCode 65', _gs)
_gs = re.sub("versionName[ ]+'[^']+'", "versionName '2.1.24'", _gs)
if 'versionCode 65' not in _gs or "versionName '2.1.24'" not in _gs:
    raise SystemExit('2.1.24: Gradle version update failed')
_g.write_text(_gs, encoding='utf-8')

_final_html = _hpath.read_text(encoding='utf-8')
_iife_end = _final_html.find('})();')
if _iife_end < 0 or _final_html.count('})();') != 1:
    raise SystemExit('2.1.24: application IIFE boundary is missing or ambiguous')
for _needle in ("function updateMemoryIndicator()", "function runMathKey(key)", "data-key=\"mem-ms\"", "data-key=\"math-sqrt\""):
    if _final_html.find(_needle) < 0 or _final_html.find(_needle) > _iife_end:
        raise SystemExit('2.1.24: math keyboard patch missing or outside application scope: ' + _needle)
for _forbidden in ('data-key="math-ln"', 'data-key="math-log"'):
    if _forbidden in _final_html:
        raise SystemExit('2.1.24: logarithm key must not be present')
if "else if(key==='done'){const r=+el.dataset.r+1,c=+el.dataset.c;" not in _final_html:
    raise SystemExit('2.1.24: Enter navigation patch missing')
print('Prepared Poperechnik 2.1.24: Enter navigation, swipe math panel, degree/radian trig, and persistent MS/MR/MC memory')