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
    "function showKeyboard(el){const sign=$('keyboard').querySelector('[data-key=\\\"sign\\\"]');const station=state.columns[+el.dataset.c]?.type==='station';sign.dataset.key=station?'stationplus':'sign';sign.textContent=station?'+':'±';$('keyboard').classList.add('open');document.body.classList.add('kb-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);}",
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
sub('<div class="keyboard" id="keyboard" role="group" aria-label="Цифровая клавиатура Поперечника">\\n<button data-key="1">',
    '<div class="keyboard" id="keyboard" role="group" aria-label="Цифровая клавиатура Поперечника">\\n<button class="kb-hide" data-key="hide">Скрыть клавиатуру ↓</button><button data-key="1">',
    'keyboard hide control')
sub("const el=activeInput,key=btn.dataset.key;let a=el.selectionStart??el.value.length",
    "const el=activeInput,key=btn.dataset.key;if(key==='hide'){hideKeyboard();return;}let a=el.selectionStart??el.value.length",
    'keyboard hide action')
sub("$('gridBody').addEventListener('touchcancel',()=>{clearTimeout(longPressTimer);longPressTimer=null;dragging=false;});",
    "$('gridBody').addEventListener('touchcancel',()=>{clearTimeout(longPressTimer);longPressTimer=null;dragging=false;});\\nlet pinchStartDistance=0,pinchStartZoom=1,currentGridZoom=1;\\nconst gridScroll=$('gridBody').closest('.grid-scroll');\\nconst touchDistance=t=>Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);\\ngridScroll.addEventListener('touchstart',e=>{if(e.touches.length===2){clearTimeout(longPressTimer);longPressTimer=null;dragging=false;pinchStartDistance=touchDistance(e.touches);pinchStartZoom=currentGridZoom;}},{passive:true});\\ngridScroll.addEventListener('touchmove',e=>{if(e.touches.length===2&&pinchStartDistance>0){e.preventDefault();const next=Math.max(.65,Math.min(1.6,pinchStartZoom*touchDistance(e.touches)/pinchStartDistance));currentGridZoom=Math.round(next*100)/100;$('grid').style.setProperty('--grid-zoom',String(currentGridZoom));}},{passive:false});\\nconst finishPinch=()=>{pinchStartDistance=0;};gridScroll.addEventListener('touchend',finishPinch,{passive:true});gridScroll.addEventListener('touchcancel',finishPinch,{passive:true});",
    'two finger pinch zoom')

for required in ['id="grid"', 'function interpolateRange()', 'function insertFunction()', 'function updateProfile()', "STORE='poperechnik.sheet.v2'"]:
    if required not in html:
        raise SystemExit('Spreadsheet source validation failed: ' + required)

target = root / 'app/src/main/assets/www/index.html'
target.write_text(html, encoding='utf-8')
gradle = root / 'app/build.gradle'
g = gradle.read_text(encoding='utf-8')
g = re.sub('versionCode[ ]+[0-9]+', 'versionCode 39', g)
g = re.sub("versionName[ ]+'[^']+'", "versionName '2.0.0'", g)
if 'versionCode 39' not in g or "versionName '2.0.0'" not in g:
    raise SystemExit('Gradle metadata update failed')
gradle.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 2.0.0 unified spreadsheet UI')
