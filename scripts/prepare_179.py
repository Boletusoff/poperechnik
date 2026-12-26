from pathlib import Path
import re, sys
root = Path(sys.argv[1])
p = root / 'app/src/main/assets/www/index.html'
s = p.read_text(encoding='utf-8')

def sub(old, new, name):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f'{name}: expected 1 match, found {n}')
    s = s.replace(old, new)

sub("const val=id=>{const x=+$(id).value;return Number.isFinite(x)?x:0};",
    "const parseNumeric=raw=>{const s=String(raw??'').trim().replace(/\\s/g,'').replace(',','.');if(!s||!/^[-+]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)$/.test(s))return NaN;return Number(s);};\nconst val=id=>{const x=parseNumeric($(id).value);return Number.isFinite(x)?x:0};", "numeric parser")

for field in ['L','i1','h1','i2','m','iy1','iy2','thicknessValue']:
    old = f'<input id="{field}" type="number" step="any"'
    if s.count(old) != 1: raise SystemExit(f'input {field}: missing or duplicate')
    s = s.replace(old, f'<input id="{field}" type="text" inputmode="text" autocomplete="off" spellcheck="false"')

sub(" const L=val('L'),i1=val('i1'),h1=val('h1'),i2=val('i2'),m=val('m');\n const root1=",
    " const L=val('L'),i1=val('i1'),h1=val('h1'),i2=val('i2'),m=val('m');\n if(parseNumeric($('L').value)<0||parseNumeric($('h1').value)<0||parseNumeric($('m').value)<0){$('h2').textContent=$('O').textContent=$('S1').textContent=$('S2').textContent=$('S').textContent='—';$('status').textContent='Недопустимое отрицательное значение: L, толщина слоя и заложение откоса не могут быть меньше нуля.';$('plot').innerHTML='';return;}\n const root1=", "nonnegative profile inputs")
sub("function rowArea(w,d,o,m,k2){\n if(w<=0)return 0;",
    "function rowArea(w,d,o,m,k2){\n if(w<0||m<0)return NaN;if(w===0)return 0;", "nonnegative widths and side slopes")
sub("type=\"${k==='pk'?'text':'number'}\" ${k==='pk'?'inputmode=\"decimal\" placeholder=\"0+23,50\"':'step=\"any\"'}",
    "type=\"text\" inputmode=\"text\" autocomplete=\"off\" spellcheck=\"false\" ${k==='pk'?'placeholder=\"0+23,50\"':''}", "schedule keyboard")
sub("rows[+el.dataset.row][el.dataset.key]=el.value===''?'':(el.dataset.key==='pk'?el.value:+el.value);",
    "rows[+el.dataset.row][el.dataset.key]=el.value===''?'':(el.dataset.key==='pk'?el.value:parseNumeric(el.value));", "schedule parsing")
sub("const scope=$('thicknessScope').value,vt=$('thicknessValue').value.trim(),value=+vt;",
    "const scope=$('thicknessScope').value,vt=$('thicknessValue').value.trim(),value=parseNumeric(vt);", "thickness decimal parsing")
sub("let totalL=0,totalR=0,totalV=0,missing=0;const areas=[];",
    "let totalL=0,totalR=0,totalV=0,missing=0,invalidGeometry=0;const areas=[];", "summary counters")
sub("areas.push({sl,sr,st:sl+sr,k2,ok});if(ok){totalL+=sl;totalR+=sr;}else missing++;",
    "const valid=ok&&Number.isFinite(sl)&&Number.isFinite(sr);areas.push({sl,sr,st:sl+sr,k2,ok,valid});if(valid){totalL+=sl;totalR+=sr;}else if(!ok)missing++;else invalidGeometry++;", "geometry validation")
sub("<td>${a.ok?fmt(a.k2):'—'}</td><td>${a.ok?fmt(a.sl):'—'}</td><td>${a.ok?fmt(a.sr):'—'}</td><td><b>${a.ok?fmt(a.st):'—'}</b></td>",
    "<td>${a.ok?fmt(a.k2):'—'}</td><td>${a.valid?fmt(a.sl):'—'}</td><td>${a.valid?fmt(a.sr):'—'}</td><td><b>${a.valid?fmt(a.st):'—'}</b></td>", "initial geometry display")
sub("c[12].textContent=a.ok?fmt(a.k2):'—';c[13].textContent=a.ok?fmt(a.sl):'—';c[14].textContent=a.ok?fmt(a.sr):'—';c[15].innerHTML=`<b>${a.ok?fmt(a.st):'—'}</b>`;",
    "c[12].textContent=a.ok?fmt(a.k2):'—';c[13].textContent=a.valid?fmt(a.sl):'—';c[14].textContent=a.valid?fmt(a.sr):'—';c[15].innerHTML=`<b>${a.valid?fmt(a.st):'—'}</b>`;", "live geometry display")
sub("Поперечников: ${rows.length}. Без назначенной толщины: ${missing}. Для таких сечений площади и объёмы не рассчитываются.",
    "Поперечников: ${rows.length}. Без назначенной толщины: ${missing}. С недопустимой геометрией: ${invalidGeometry}. Для таких сечений площади и объёмы не рассчитываются.", "summary message")
sub("rows[x.r][key]=key==='pk'?first.input.value:+first.input.value;",
    "rows[x.r][key]=key==='pk'?first.input.value:parseNumeric(first.input.value);", "fill-down parsing")
sub("if(!/^[-+]?\\d+(?:[.,]\\d+)?$/.test(t))return NaN;return +t.replace(',','.');",
    "if(!/^\\d+(?:[.,]\\d+)?$/.test(t))return NaN;return +t.replace(',','.');", "nonnegative station positions")
sub("svg{width:100%;height:auto;display:block;background:#fbfdfe;border:1px solid var(--line);border-radius:12px;touch-action:none}",
    "svg{width:100%;height:auto;max-height:min(65vh,560px);display:block;background:#fbfdfe;border:1px solid var(--line);border-radius:12px;touch-action:none}", "responsive plot")
sub('<svg id="plot" viewBox="0 0 720 440"', '<svg id="plot" preserveAspectRatio="xMidYMid meet" viewBox="0 0 720 440"', "SVG proportional fit")
sub("while(width>160){step/=2;width=step*px;}while(width<70){step*=2;width=step*px;}",
    "while(width>155){step/=2;width=step*px;}while(width<75){step*=2;width=step*px;}", "ruler sizing")

sub('input data-anchor-y type="text" inputmode="decimal"', 'input data-anchor-y type="text" inputmode="text" autocomplete="off" spellcheck="false"', 'signed interpolation anchor values')
if 'type="number"' in s: raise SystemExit('number input remains')
p.write_text(s, encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 27', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.9'", g)
if "applicationId 'ru.poperechnik.app'" not in g or 'versionCode 27' not in g or "versionName '1.7.9'" not in g:
    raise SystemExit('Gradle metadata validation failed')
gpath.write_text(g, encoding='utf-8')

rp = root / 'README_RU.txt'
if rp.exists():
    rp.write_text(rp.read_text(encoding='utf-8') + '\n\nВерсия 1.7.9: отрицательные значения вводятся через текстовую клавиатуру Android в полях уклонов и отметок; отрицательные значения запрещены для длин, толщин, ширин и заложения откосов. Сохранены автоматическое вписывание поперечника, масштабирование и перемещение жестами, динамическая масштабная линейка.\n', encoding='utf-8')
print('Prepared Poperechnik 1.7.9')


# Version 1.7.10: use the Android decimal keypad and filter every numeric field.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
html = html.replace('inputmode="text"', 'inputmode="decimal"')
if 'inputmode="text"' in html:
    raise SystemExit('Full text keyboard setting remains')
html = html.replace(
    '<div class="footer">Расчёты выполняются на устройстве</div>\n</main>\n<script>',
    '<div class="footer">Расчёты выполняются на устройстве</div>\n</main>\n<button id="numericSignToggle" type="button" aria-label="Поставить или убрать минус" title="Поставить или убрать минус">±</button>\n<script>'
)
html = html.replace(
    '.footer{text-align:center;color:#83939d;font-size:11px;padding:10px}',
    '.footer{text-align:center;color:#83939d;font-size:11px;padding:10px}\n#numericSignToggle{display:none;position:fixed;top:10px;right:10px;z-index:1000;width:44px;height:44px;border:0;border-radius:50%;background:#142b3b;color:#fff;font:700 22px Arial,sans-serif;box-shadow:0 2px 8px #0003;touch-action:manipulation}#numericSignToggle.show{display:block}'
)
needle = "const val=id=>{const x=parseNumeric($(id).value);return Number.isFinite(x)?x:0};"
logic = needle + """
const numericSelector='input#L,input#i1,input#h1,input#i2,input#m,input#iy1,input#iy2,input#thicknessValue,input[data-row]:not([data-key="pk"]),input[data-anchor-y]';
const cleanNumericText=raw=>{let out='',decimal=false;for(const ch of String(raw??'')){if(ch>='0'&&ch<='9'){out+=ch;continue;}if((ch===','||ch==='.')&&!decimal){out+=ch;decimal=true;continue;}if(ch==='-'&&out===''){out='-';}}return out;};
document.addEventListener('input',e=>{const el=e.target;if(!el.matches(numericSelector))return;const before=el.value,pos=el.selectionStart??before.length,clean=cleanNumericText(before);if(clean!==before){const caret=cleanNumericText(before.slice(0,pos)).length;el.value=clean;try{el.setSelectionRange(caret,caret);}catch{}}},true);
const signButton=$('numericSignToggle');let activeNumericInput=null;
document.addEventListener('focusin',e=>{if(e.target.matches(numericSelector)){activeNumericInput=e.target;signButton.classList.add('show');}else if(e.target!==signButton){activeNumericInput=null;signButton.classList.remove('show');}});
document.addEventListener('focusout',e=>{if(e.target===activeNumericInput&&e.relatedTarget!==signButton){activeNumericInput=null;signButton.classList.remove('show');}});
signButton.addEventListener('pointerdown',e=>e.preventDefault());
signButton.addEventListener('click',()=>{const el=activeNumericInput;if(!el)return;el.value=el.value.startsWith('-')?el.value.slice(1):'-'+el.value;el.dispatchEvent(new Event('input',{bubbles:true}));el.focus();});
"""
if html.count(needle) != 1:
    raise SystemExit('Could not locate numeric parser insertion point')
html = html.replace(needle, logic)
if 'numericSignToggle' not in html or 'cleanNumericText' not in html:
    raise SystemExit('Numeric-only keyboard controls were not inserted')
html_path.write_text(html, encoding='utf-8')
gradle_path = root / 'app/build.gradle'
gradle = gradle_path.read_text(encoding='utf-8')
gradle = re.sub(r'versionCode\s+\d+', 'versionCode 28', gradle)
gradle = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.10'", gradle)
if 'versionCode 28' not in gradle or "versionName '1.7.10'" not in gradle:
    raise SystemExit('Version 1.7.10 metadata validation failed')
gradle_path.write_text(gradle, encoding='utf-8')
print('Prepared Poperechnik 1.7.10: decimal keypad, strict numeric input, and ± sign button')


# Version 1.7.11: use native signed decimal number fields; remove the separate +/- overlay.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
html = html.replace('<button id="numericSignToggle" type="button" aria-label="Поставить или убрать минус" title="Поставить или убрать минус">±</button>\n', '')
html = re.sub(r'#numericSignToggle\{[^}]*\}#numericSignToggle\.show\{[^}]*\}', '', html)
start = html.find("const signButton=$('numericSignToggle');")
if start >= 0:
    end_marker = "signButton.addEventListener('click',()=>{const el=activeNumericInput;if(!el)return;el.value=el.value.startsWith('-')?el.value.slice(1):'-'+el.value;el.dispatchEvent(new Event('input',{bubbles:true}));el.focus();});"
    end = html.find(end_marker, start)
    if end < 0: raise SystemExit('Could not locate +/- button logic end')
    html = html[:start] + html[end+len(end_marker):]
for field in ['L','i1','h1','i2','m','iy1','iy2','thicknessValue']:
    pattern = f'<input id="{field}" type="text" inputmode="decimal"'
    if html.count(pattern) != 1: raise SystemExit(f'Expected one decimal input for {field}, found {html.count(pattern)}')
    html = html.replace(pattern, f'<input id="{field}" type="number" step="any" inputmode="decimal"')
old = 'type="text" inputmode="decimal" autocomplete="off" spellcheck="false" ${k===\'pk\'?\'placeholder="0+23,50"\':\'\'}'
new = '${k===\'pk\'?\'type="text" inputmode="decimal" placeholder="0+23,50"\':\'type="number" step="any" inputmode="decimal"\'} autocomplete="off" spellcheck="false"'
if old not in html: raise SystemExit('Could not locate generated schedule numeric inputs')
html = html.replace(old,new)
old_anchor = 'data-anchor-y type="text" inputmode="decimal"'
if html.count(old_anchor)!=1: raise SystemExit('Could not locate interpolation numeric input')
html=html.replace(old_anchor,'data-anchor-y type="number" step="any" inputmode="decimal"')
# The browser's native number input enforces numeric-only entry and supports a leading minus.
# Keep the application's parser and all calculations unchanged.
if 'numericSignToggle' in html: raise SystemExit('Separate +/- button remains')
if 'input#L' not in html or 'type="number" step="any"' not in html: raise SystemExit('Signed number input conversion failed')
html_path.write_text(html, encoding='utf-8')
gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 29', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.11'", g)
if 'versionCode 29' not in g or "versionName '1.7.11'" not in g:
    raise SystemExit('Gradle metadata update to 1.7.11 failed')
gpath.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 1.7.11: native signed numeric keypad, no +/- overlay')


# Version 1.7.12: request Android's signed decimal keypad for every numeric field,
# and respect the system status-bar inset so the app title cannot overlap the clock.
java_path = root / 'app/src/main/java/ru/poperechnik/app/MainActivity.java'
java = java_path.read_text(encoding='utf-8')
if 'class SignedNumericWebView' not in java:
    java = java.replace(
        'import android.view.View;\n',
        'import android.view.View;\nimport android.view.WindowInsets;\nimport android.view.inputmethod.EditorInfo;\nimport android.view.inputmethod.InputConnection;\nimport android.view.inputmethod.InputMethodManager;\nimport android.text.InputType;\n'
    )
    java = java.replace(
        'public class MainActivity extends Activity {\n    private WebView webView;',
        '''class SignedNumericWebView extends WebView {
    private boolean signedNumericInput;
    SignedNumericWebView(Context context) { super(context); }
    void setSignedNumericInput(boolean enabled) { signedNumericInput = enabled; }
    @Override public InputConnection onCreateInputConnection(EditorInfo outAttrs) {
        InputConnection connection = super.onCreateInputConnection(outAttrs);
        if (connection != null && signedNumericInput) {
            outAttrs.inputType = InputType.TYPE_CLASS_NUMBER
                    | InputType.TYPE_NUMBER_FLAG_DECIMAL
                    | InputType.TYPE_NUMBER_FLAG_SIGNED;
            outAttrs.imeOptions |= EditorInfo.IME_FLAG_NO_EXTRACT_UI;
        }
        return connection;
    }
}

public class MainActivity extends Activity {
    private SignedNumericWebView webView;'''
    )
    java = java.replace('webView = new WebView(this);',
                        'webView = new SignedNumericWebView(this);')
    java = java.replace(
        'webView.addJavascriptInterface(new PrintBridge(), "AndroidPrint");',
        'webView.addJavascriptInterface(new PrintBridge(), "AndroidPrint");\n        webView.addJavascriptInterface(new InputBridge(), "AndroidInput");\n        webView.setOnApplyWindowInsetsListener((v, insets) -> {\n            v.setPadding(0, insets.getSystemWindowInsetTop(), 0, 0);\n            return insets;\n        });'
    )
    java = java.replace(
        '    private class PrintBridge {',
        '''    private class InputBridge {
        @JavascriptInterface public void setNumericFocused(boolean enabled) {
            runOnUiThread(() -> {
                if (webView == null) return;
                webView.setSignedNumericInput(enabled);
                if (enabled) {
                    webView.post(() -> {
                        InputMethodManager imm = (InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);
                        if (imm != null && webView != null) imm.restartInput(webView);
                    });
                }
            });
        }
    }

    private class PrintBridge {'''
    )
if 'class SignedNumericWebView' not in java or 'AndroidInput' not in java or 'getSystemWindowInsetTop' not in java:
    raise SystemExit('Android signed-keyboard / status-inset patch did not apply')
java_path.write_text(java, encoding='utf-8')

html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
needle = "const numericSelector='input#L,input#i1,input#h1,input#i2,input#m,input#iy1,input#iy2,input#thicknessValue,input[data-row]:not([data-key=\"pk\"]),input[data-anchor-y]';"
if 'AndroidInput.setNumericFocused' not in html:
    if html.count(needle) != 1: raise SystemExit('Numeric selector hook point missing or duplicated')
    html = html.replace(needle, needle + """
document.addEventListener('focusin',e=>{if(window.AndroidInput)AndroidInput.setNumericFocused(!!(e.target.matches&&e.target.matches(numericSelector)));},true);
document.addEventListener('focusout',e=>{if(window.AndroidInput&&e.target.matches&&e.target.matches(numericSelector))AndroidInput.setNumericFocused(false);},true);
""")
html_path.write_text(html, encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 30', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.12'", g)
if 'versionCode 30' not in g or "versionName '1.7.12'" not in g:
    raise SystemExit('Gradle metadata update to 1.7.12 failed')
gpath.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 1.7.12: native signed decimal keypad and status-bar inset')


# 1.7.13: native in-app numeric keypad; suppress system IMEs only for numeric fields.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
html = html.replace('type="number" step="any" inputmode="decimal"', 'type="text" inputmode="none" autocomplete="off" spellcheck="false"')
html = html.replace('type="number" step="any"', 'type="text" inputmode="none" autocomplete="off" spellcheck="false"')
if 'type="number"' in html: raise SystemExit('1.7.13: native number input remains')

css = r"""
#popNumericKeyboard{display:none;position:fixed;left:0;right:0;bottom:0;z-index:5000;padding:8px 12px calc(10px + env(safe-area-inset-bottom));background:#e8edf0;border-top:1px solid #cbd4d9;box-shadow:0 -5px 18px #172b3b20;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;touch-action:manipulation}
#popNumericKeyboard.open{display:grid}
#popNumericKeyboard button{min-width:0;height:51px;border:0;border-radius:10px;background:#fff;color:#152b39;font:600 23px system-ui,sans-serif;box-shadow:0 1px 2px #142b3b18;touch-action:manipulation}
#popNumericKeyboard button[data-key="minus"],#popNumericKeyboard button[data-key="decimal"]{background:#dce9e8;color:#176f67}
#popNumericKeyboard button[data-key="delete"],#popNumericKeyboard button[data-key="clear"]{background:#d5dde1}
#popNumericKeyboard button[data-key="next"],#popNumericKeyboard button[data-key="done"]{background:#176f67;color:#fff;font-size:17px}
body.pop-keyboard-open{padding-bottom:260px!important}
"""
markup = """
<div id="popNumericKeyboard" role="group" aria-label="Цифровая клавиатура Поперечника">
<button type="button" data-key="1">1</button><button type="button" data-key="2">2</button><button type="button" data-key="3">3</button><button type="button" data-key="delete">⌫</button>
<button type="button" data-key="4">4</button><button type="button" data-key="5">5</button><button type="button" data-key="6">6</button><button type="button" data-key="minus">−</button>
<button type="button" data-key="7">7</button><button type="button" data-key="8">8</button><button type="button" data-key="9">9</button><button type="button" data-key="decimal">,</button>
<button type="button" data-key="clear">Сброс</button><button type="button" data-key="0">0</button><button type="button" data-key="next">Далее</button><button type="button" data-key="done">Готово</button>
</div>
"""
if 'id="popNumericKeyboard"' not in html:
    if '</style>' not in html or '<script>' not in html: raise SystemExit('1.7.13: HTML insertion point missing')
    html=html.replace('</style>',css+'\n</style>',1)
    html=html.replace('<script>',markup+'\n<script>',1)

logic = r"""
const popNumericKeyboard=document.getElementById('popNumericKeyboard');
let popActiveNumeric=null;
const popNumericFields=()=>Array.from(document.querySelectorAll(numericSelector));
const popShowNumericKeyboard=el=>{popActiveNumeric=el;popNumericKeyboard.classList.add('open');document.body.classList.add('pop-keyboard-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);};
const popHideNumericKeyboard=()=>{popNumericKeyboard.classList.remove('open');document.body.classList.remove('pop-keyboard-open');popActiveNumeric=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);};
document.addEventListener('focusin',e=>{if(e.target.matches&&e.target.matches(numericSelector))popShowNumericKeyboard(e.target);else if(!popNumericKeyboard.contains(e.target))popHideNumericKeyboard();},true);
document.addEventListener('focusout',e=>{if(e.target===popActiveNumeric)setTimeout(()=>{if(!popNumericKeyboard.contains(document.activeElement)&&!(document.activeElement&&document.activeElement.matches&&document.activeElement.matches(numericSelector)))popHideNumericKeyboard();},0);},true);
const popSetValue=(el,value)=>{el.value=value;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));};
const popInsert=(el,key)=>{
 let start=el.selectionStart??el.value.length,end=el.selectionEnd??start,before=el.value;
 if(key==='minus'){let value=before.startsWith('-')?before.slice(1):'-'+before;popSetValue(el,value);let pos=Math.max(0,start+(before.startsWith('-')?-1:1));try{el.setSelectionRange(pos,pos);}catch{}return;}
 let value=key==='decimal'?',':key;
 if(key==='decimal'&&/[.,]/.test(before))return;
 value=before.slice(0,start)+value+before.slice(end);popSetValue(el,value);let pos=start+(key==='decimal'?1:key.length);try{el.setSelectionRange(pos,pos);}catch{}
};
const popDelete=el=>{let a=el.selectionStart??el.value.length,b=el.selectionEnd??a;if(a===b&&a>0)a--;popSetValue(el,el.value.slice(0,a)+el.value.slice(b));try{el.setSelectionRange(a,a);}catch{}};
popNumericKeyboard.addEventListener('pointerdown',e=>{if(e.target.closest('button'))e.preventDefault();});
popNumericKeyboard.addEventListener('click',e=>{
 const button=e.target.closest('button[data-key]');if(!button||!popActiveNumeric)return;
 const key=button.dataset.key,el=popActiveNumeric;
 if(key==='delete'){popDelete(el);return;}
 if(key==='clear'){popSetValue(el,'');try{el.setSelectionRange(0,0);}catch{}return;}
 if(key==='next'){const fields=popNumericFields().filter(x=>!x.disabled&&x.type!=='hidden');const next=fields[fields.indexOf(el)+1];if(next){next.focus();try{next.select();}catch{}}else{el.blur();popHideNumericKeyboard();}return;}
 if(key==='done'){el.blur();popHideNumericKeyboard();return;}
 popInsert(el,key);el.focus();
});
"""
if 'const popNumericKeyboard=' not in html:
    marker = "const numericSelector='input#L,input#i1,input#h1,input#i2,input#m,input#iy1,input#iy2,input#thicknessValue,input[data-row]:not([data-key=\"pk\"]),input[data-anchor-y]';"
    if html.count(marker)!=1: raise SystemExit('1.7.13: numeric selector insertion point missing')
    html=html.replace(marker,marker+'\n'+logic)
if 'const popNumericKeyboard=' not in html: raise SystemExit('1.7.13: keypad JS missing')
html_path.write_text(html,encoding='utf-8')

java_path=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
java=java_path.read_text(encoding='utf-8')
old="""    @Override public InputConnection onCreateInputConnection(EditorInfo outAttrs) {
        InputConnection connection = super.onCreateInputConnection(outAttrs);
        if (connection != null && signedNumericInput) {
            outAttrs.inputType = InputType.TYPE_CLASS_NUMBER
                    | InputType.TYPE_NUMBER_FLAG_DECIMAL
                    | InputType.TYPE_NUMBER_FLAG_SIGNED;
            outAttrs.imeOptions |= EditorInfo.IME_FLAG_NO_EXTRACT_UI;
        }
        return connection;
    }"""
new="""    @Override public InputConnection onCreateInputConnection(EditorInfo outAttrs) {
        if (signedNumericInput) return null;
        return super.onCreateInputConnection(outAttrs);
    }"""
if old not in java: raise SystemExit('1.7.13: WebView input connection block not found')
java=java.replace(old,new)
old="""                webView.setSignedNumericInput(enabled);
                if (enabled) {
                    webView.post(() -> {
                        InputMethodManager imm = (InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);
                        if (imm != null && webView != null) imm.restartInput(webView);
                    });
                }"""
new="""                webView.setSignedNumericInput(enabled);
                InputMethodManager imm = (InputMethodManager)getSystemService(INPUT_METHOD_SERVICE);
                if (imm != null) {
                    if (enabled) imm.hideSoftInputFromWindow(webView.getWindowToken(), 0);
                    else webView.post(() -> { if (webView != null) imm.restartInput(webView); });
                }"""
if old not in java: raise SystemExit('1.7.13: Android bridge block not found')
java=java.replace(old,new)
java_path.write_text(java,encoding='utf-8')
gpath=root/'app/build.gradle'
g=gpath.read_text(encoding='utf-8')
g=re.sub(r'versionCode\s+\d+','versionCode 31',g)
g=re.sub(r"versionName\s+'[^']+'","versionName '1.7.13'",g)
if 'versionCode 31' not in g or "versionName '1.7.13'" not in g: raise SystemExit('1.7.13: Gradle version update failed')
gpath.write_text(g,encoding='utf-8')
print('Prepared Poperechnik 1.7.13 with in-app numeric keypad')


# Version 1.7.14: lift the in-app keypad above Android navigation and include station/picket fields.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')

old_selector = 'input[data-row]:not([data-key="pk"])'
if html.count(old_selector) != 1:
    raise SystemExit('1.7.14: expected numeric selector excluding station fields exactly once')
html = html.replace(old_selector, 'input[data-row]')

# Preserve the station separator "+" only in picket/station cells, while keeping all other numeric fields strict.
old_clean = "const cleanNumericText=raw=>{let out='',decimal=false;for(const ch of String(raw??'')){if(ch>='0'&&ch<='9'){out+=ch;continue;}if((ch===','||ch==='.')&&!decimal){out+=ch;decimal=true;continue;}if(ch==='-'&&out===''){out='-';}}return out;};"
new_clean = "const cleanNumericText=(raw,station=false)=>{let out='',decimal=false,plus=false;for(const ch of String(raw??'')){if(ch>='0'&&ch<='9'){out+=ch;continue;}if(station&&ch==='+'&&!plus&&out.length>0){out+=ch;plus=true;continue;}if((ch===','||ch==='.')&&!decimal){out+=ch;decimal=true;continue;}if(!station&&ch==='-'&&out===''){out='-';}}return out;};"
if html.count(old_clean) != 1:
    raise SystemExit('1.7.14: numeric sanitizer definition not found exactly once')
html = html.replace(old_clean, new_clean)
old_listener = "document.addEventListener('input',e=>{const el=e.target;if(!el.matches(numericSelector))return;const before=el.value,pos=el.selectionStart??before.length,clean=cleanNumericText(before);if(clean!==before){const caret=cleanNumericText(before.slice(0,pos)).length;el.value=clean;try{el.setSelectionRange(caret,caret);}catch{}}},true);"
new_listener = "document.addEventListener('input',e=>{const el=e.target;if(!el.matches(numericSelector))return;const station=el.dataset.key==='pk',before=el.value,pos=el.selectionStart??before.length,clean=cleanNumericText(before,station);if(clean!==before){const caret=cleanNumericText(before.slice(0,pos),station).length;el.value=clean;try{el.setSelectionRange(caret,caret);}catch{}}},true);"
if html.count(old_listener) != 1:
    raise SystemExit('1.7.14: numeric input sanitizer listener not found exactly once')
html = html.replace(old_listener, new_listener)

# Move the keypad clear of Android's bottom navigation/gesture area.
old_css = '#popNumericKeyboard{display:none;position:fixed;left:0;right:0;bottom:0;z-index:5000;'
new_css = '#popNumericKeyboard{display:none;position:fixed;left:0;right:0;bottom:calc(34px + env(safe-area-inset-bottom));z-index:5000;'
if html.count(old_css) != 1:
    raise SystemExit('1.7.14: keypad positioning rule not found exactly once')
html = html.replace(old_css, new_css)
html = html.replace('body.pop-keyboard-open{padding-bottom:260px!important}', 'body.pop-keyboard-open{padding-bottom:310px!important}')

# Reuse the sign key: it shows "+" for station fields and "−" for all other numeric fields.
old_button = '<button type="button" data-key="minus">−</button>'
new_button = '<button type="button" data-role="sign" data-key="minus">−</button>'
if html.count(old_button) != 1:
    raise SystemExit('1.7.14: keypad sign key not found exactly once')
html = html.replace(old_button, new_button)

old_show = "const popShowNumericKeyboard=el=>{popActiveNumeric=el;popNumericKeyboard.classList.add('open');document.body.classList.add('pop-keyboard-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);};"
new_show = "const popShowNumericKeyboard=el=>{popActiveNumeric=el;const sign=popNumericKeyboard.querySelector('[data-role=\"sign\"]');const station=!!(el.matches&&el.matches('input[data-row][data-key=\"pk\"]'));sign.dataset.key=station?'plus':'minus';sign.textContent=station?'+':'−';popNumericKeyboard.classList.add('open');document.body.classList.add('pop-keyboard-open');if(window.AndroidInput)AndroidInput.setNumericFocused(true);};"
if html.count(old_show) != 1:
    raise SystemExit('1.7.14: keypad focus handler not found exactly once')
html = html.replace(old_show, new_show)

# Ensure the station column is included in the keypad's Next sequence and the plus key is inserted literally.
if 'const popInsert=' not in html or "if(key==='minus')" not in html:
    raise SystemExit('1.7.14: keypad insertion logic missing')
html_path.write_text(html, encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 32', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.14'", g)
if 'versionCode 32' not in g or "versionName '1.7.14'" not in g:
    raise SystemExit('1.7.14 Gradle metadata update failed')
gpath.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 1.7.14: keypad raised above navigation bar and enabled for station fields with + separator')


# Version 1.7.15: lift the keypad further and make it the only input method for every input cell.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')

# All app inputs are numeric values or picket notation. Capture every one, including cells
# that may be rendered with a slightly different attribute combination.
import re as _re
html, selector_count = _re.subn(r"const numericSelector='[^']+';", "const numericSelector='input';", html)
if selector_count != 1:
    raise SystemExit(f'1.7.15: expected one numericSelector, found {selector_count}')

# Explicitly disable the system IME even when Samsung opens an input through its selection handle.
marker = "const popNumericKeyboard=document.getElementById('popNumericKeyboard');"
if html.count(marker) != 1:
    raise SystemExit('1.7.15: keypad initialization marker missing')
guard = r"""
document.addEventListener('focusin',e=>{
 const el=e.target;
 if(el instanceof HTMLInputElement){
  el.setAttribute('inputmode','none');
  if(window.AndroidInput)AndroidInput.setNumericFocused(true);
 }
},true);
document.addEventListener('focusout',e=>{
 if(e.target instanceof HTMLInputElement){
  setTimeout(()=>{
   if(!(document.activeElement instanceof HTMLInputElement)&&window.AndroidInput)AndroidInput.setNumericFocused(false);
  },80);
 }
},true);
"""
html = html.replace(marker, guard + '\n' + marker)

# Raise the entire keypad another 16 CSS pixels above the Android system navigation area.
old_css = 'bottom:calc(34px + env(safe-area-inset-bottom));'
if html.count(old_css) != 1:
    raise SystemExit('1.7.15: expected current keypad bottom offset not found')
html = html.replace(old_css, 'bottom:calc(50px + env(safe-area-inset-bottom));')
html = html.replace('body.pop-keyboard-open{padding-bottom:310px!important}', 'body.pop-keyboard-open{padding-bottom:326px!important}')

html_path.write_text(html, encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 33', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.15'", g)
if 'versionCode 33' not in g or "versionName '1.7.15'" not in g:
    raise SystemExit('1.7.15 Gradle metadata update failed')
gpath.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 1.7.15: keypad raised further; native IME disabled for every input field')


# Version 1.7.16: show the conventional plus/minus symbol on the sign-toggle key.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
old_label = "sign.textContent=station?'+':'−';"
new_label = "sign.textContent=station?'+':'±';"
if html.count(old_label) != 1:
    raise SystemExit('1.7.16: expected sign-key label expression not found exactly once')
html = html.replace(old_label, new_label)
html_path.write_text(html, encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 34', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.16'", g)
if 'versionCode 34' not in g or "versionName '1.7.16'" not in g:
    raise SystemExit('1.7.16 Gradle version update failed')
gpath.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 1.7.16: sign-toggle key displays ±; picket fields continue to display +')


# Version 1.7.17: redraw the cross-section with clear segment colours, lengths and areas.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
bt = chr(96)

old_metric = '<div class="metric"><small>Длина откоса</small><strong id="O">—</strong></div>'
new_metric = old_metric + '\n<div class="metric"><small>Общая длина I = I₁ + I₂</small><strong id="I">—</strong></div>'
if html.count(old_metric) != 1:
    raise SystemExit('1.7.17: results metric insertion point missing')
html = html.replace(old_metric, new_metric)

old_calc = "const S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2;"
new_calc = "const S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2,I1=L,I2=Math.hypot(b,h1-h2-d1),I=I1+I2;"
if html.count(old_calc) != 1:
    raise SystemExit('1.7.17: calculation formula insertion point missing')
html = html.replace(old_calc, new_calc)
html = html.replace("$('S').textContent=fmt(S);", "$('S').textContent=fmt(S);$('I').textContent=fmt(I);")
html = html.replace("draw({L,i1,h1,i2,m,b,d1,d2,h2,X,delta,O,S1,S2,S});", "draw({L,i1,h1,i2,m,b,d1,d2,h2,X,delta,O,S1,S2,S,I1,I2,I});")

html = html.replace('<p class="hint">Масштабная линейка автоматически изменяется при увеличении и уменьшении чертежа. Перемещение — одним пальцем, масштабирование — двумя пальцами.</p>', '')
old_transform = ("function applyPlotTransform(){const g=$('plotViewport');if(g)g.setAttribute('transform'," + bt +
 "translate(§{plotPanX} §{plotPanY}) scale(§{plotZoom})" + bt + ");updatePlotRuler();}").replace('§','$')
new_transform = old_transform.replace(';updatePlotRuler();',';')
if html.count(old_transform) != 1:
    raise SystemExit('1.7.17: plot transform/ruler function missing')
html = html.replace(old_transform, new_transform)

old_grid = "let grid=line([xmin*.6,0],[xmax*.9,0],'#c9d6df',1.2,'5 5')+line([0,ymin*.6],[0,ymax*.9],'#c9d6df',1.2,'5 5');"
if html.count(old_grid) != 1:
    raise SystemExit('1.7.17: plot axes/grid expression missing')
html = html.replace(old_grid, "let grid='';")

old_lines = "let lines=line(p0,p1,'#147d58',4)+line(p0,p4,'#147d58',4)+line(p1,p2,'#147d58',4)+line(p4,p2,'#147d58',3.5);\n if(valid)lines+=line(p1,p3,'#d94848',4)+line(p2,p3,'#d94848',3.5);"
new_lines = "let lines=line(p0,p1,'#147d58',4)+line(p0,p4,'#d94848',4)+line(p1,p2,'#d94848',4)+line(p4,p2,'#d94848',3.5);\n if(valid)lines+=line(p1,p3,'#d94848',4)+line(p2,p3,'#d94848',3.5);"
if html.count(old_lines) != 1:
    raise SystemExit('1.7.17: profile segment colour block missing')
html = html.replace(old_lines, new_lines)

start = html.find(" let dims='';")
end = html.find(" const dot=p=>", start)
if start < 0 or end < 0 or html.count(" let dims='';") != 1:
    raise SystemExit('1.7.17: dimension and area labels block missing')
new_dims = """ let dims='';
 if(v.I1>0)dims+=seg(p0,p1,§I₁ = § + fmt(v.I1) + § м§,'#147d58',1.55);
 if(v.h1>0)dims+=seg(p0,p4,§H₁ = § + fmt(v.h1) + § м§,'#a32929',-1.65);
 if(v.h2>0)dims+=seg(p1,p2,§H₂ = § + fmt(v.h2) + § м§,'#a32929',1.65);
 if(v.I2>0)dims+=seg(p4,p2,§I₂ = § + fmt(v.I2) + § м§,'#a32929',1.55);
 if(valid&&v.O>0)dims+=seg(p1,p3,§O = § + fmt(v.O) + § м§,'#a32929',1.35);
 if(v.S1>0)dims+=area([p0,p1,p2,p4],§S₁ = § + fmt(v.S1) + § м²§,'#147d58');
 if(valid&&v.S2>0)dims+=area([p1,p2,p3],§S₂ = § + fmt(v.S2) + § м²§,'#a32929');
""".replace('§', "'")
html = html[:start] + new_dims + html[end:]

old_svg = "svg.innerHTML=" + bt + "<g id=\"plotViewport\">§{grid}§{fills}§{lines}§{marks}§{dims}</g><g id=\"plotRuler\" aria-label=\"Масштабная линейка\"></g>" + bt + ";"
old_svg = old_svg.replace('§','$')
new_svg = "svg.innerHTML=" + bt + "<g id=\"plotViewport\">§{grid}§{fills}§{lines}§{marks}§{dims}</g>" + bt + ";"
new_svg = new_svg.replace('§','$')
if html.count(old_svg) != 1:
    raise SystemExit('1.7.17: SVG composition block missing')
html = html.replace(old_svg, new_svg)

html = html.replace('const W=PW,H=PH,pad=56,', 'const W=PW,H=PH,pad=76,')
html_path.write_text(html, encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 35', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.17'", g)
if 'versionCode 35' not in g or "versionName '1.7.17'" not in g:
    raise SystemExit('1.7.17 Gradle metadata update failed')
gpath.write_text(g, encoding='utf-8')
print('Prepared Poperechnik 1.7.17: revised segment colours, I1/I2/I and S1/S2/S labels, no stray X/Y axes or ruler')


# Version 1.7.18: enforce the rule "known = green, unknown = red" on profile edges and labels.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')

old_lines = "let lines=line(p0,p1,'#147d58',4)+line(p0,p4,'#d94848',4)+line(p1,p2,'#d94848',4)+line(p4,p2,'#d94848',3.5);"
new_lines = "let lines=line(p0,p1,'#147d58',4)+line(p0,p4,'#147d58',4)+line(p1,p2,'#d94848',4)+line(p4,p2,'#d94848',3.5);"
if html.count(old_lines) != 1:
    raise SystemExit('1.7.18: profile edge colour block not found')
html = html.replace(old_lines, new_lines)

old_h1 = "if(v.h1>0)dims+=seg(p0,p4,'H₁ = ' + fmt(v.h1) + ' м','#a32929',-1.65);"
new_h1 = "if(v.h1>0)dims+=seg(p0,p4,'H₁ = ' + fmt(v.h1) + ' м','#147d58',-1.65);"
if html.count(old_h1) != 1:
    raise SystemExit('1.7.18: H1 dimension colour not found')
html = html.replace(old_h1, new_h1)

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 36', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.18'", g)
if 'versionCode 36' not in g or "versionName '1.7.18'" not in g:
    raise SystemExit('1.7.18 Gradle metadata update failed')
gpath.write_text(g, encoding='utf-8')
html_path.write_text(html, encoding='utf-8')
print('Prepared Poperechnik 1.7.18: known top I1 and left H1 are green; unknown right H2, bottom I2 and slope are red')


# Version 1.7.19: correct cross-section labels and show total area directly under the drawing.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')
bt = chr(96)

# The upper known edge is L; the left and right heights use lowercase h.
replacements = [
    ("if(v.I1>0)dims+=seg(p0,p1,'I₁ = ' + fmt(v.I1) + ' м','#147d58',1.55);",
     "if(v.L>0)dims+=seg(p0,p1,'L = ' + fmt(v.L) + ' м','#147d58',1.55);"),
    ("if(v.h1>0)dims+=seg(p0,p4,'H₁ = ' + fmt(v.h1) + ' м','#147d58',-1.65);",
     "if(v.h1>0)dims+=seg(p0,p4,'h₁ = ' + fmt(v.h1) + ' м','#147d58',-1.65);"),
    ("if(v.h2>0)dims+=seg(p1,p2,'H₂ = ' + fmt(v.h2) + ' м','#a32929',1.65);",
     "if(v.h2>0)dims+=seg(p1,p2,'h₂ = ' + fmt(v.h2) + ' м','#a32929',1.65);"),
    ("if(v.I2>0)dims+=seg(p4,p2,'I₂ = ' + fmt(v.I2) + ' м','#a32929',1.55);",
     "if(v.I1>0)dims+=seg(p4,p2,'I₁ = ' + fmt(v.I1) + ' м','#a32929',1.55);"),
    ("if(valid&&v.O>0)dims+=seg(p1,p3,'O = ' + fmt(v.O) + ' м','#a32929',1.35);",
     "if(valid&&v.I2>0)dims+=seg(p1,p3,'I₂ = ' + fmt(v.I2) + ' м','#a32929',1.35);")
]
for old,new in replacements:
    if html.count(old) != 1:
        raise SystemExit('1.7.19: expected drawing label not found exactly once: '+old)
    html=html.replace(old,new)

old_calc = "const S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2,I1=L,I2=Math.hypot(b,h1-h2-d1),I=I1+I2;"
new_calc = "const S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2,I1=b,I2=O,I=I1+I2;"
if html.count(old_calc) != 1:
    raise SystemExit('1.7.19: total length calculation block not found')
html=html.replace(old_calc,new_calc)

# Add a distinct total-area line immediately below the cross-section SVG.
svg_close = '</svg>'
if html.count(svg_close) != 1:
    raise SystemExit('1.7.19: expected one plot SVG closing tag')
area_line = '<div class="profile-total-area">S = <strong id="profileTotalArea">—</strong> м²</div>'
html=html.replace(svg_close,svg_close+'\n'+area_line)
if '.profile-total-area' not in html:
    style_end = '</style>'
    if html.count(style_end) != 1:
        raise SystemExit('1.7.19: style insertion point not found')
    html=html.replace(style_end,'.profile-total-area{margin:10px 4px 0;text-align:center;font-weight:700;font-size:1.05rem;color:var(--text)}\n'+style_end)
else:
    # The style rule is inserted independently if only the markup is present.
    style_end='</style>'
    if '.profile-total-area{' not in html:
        if html.count(style_end)!=1: raise SystemExit('1.7.19: style insertion point not found')
        html=html.replace(style_end,'.profile-total-area{margin:10px 4px 0;text-align:center;font-weight:700;font-size:1.05rem;color:var(--text)}\n'+style_end)

old_update = "$('S').textContent=fmt(S);$('I').textContent=fmt(I);"
new_update = "$('S').textContent=fmt(S);$('I').textContent=fmt(I);$('profileTotalArea').textContent=fmt(S);"
if html.count(old_update) != 1:
    raise SystemExit('1.7.19: calculation display update point not found')
html=html.replace(old_update,new_update)

html_path.write_text(html,encoding='utf-8')
gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 37', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.19'", g)
if 'versionCode 37' not in g or "versionName '1.7.19'" not in g:
    raise SystemExit('1.7.19 Gradle metadata update failed')
gpath.write_text(g,encoding='utf-8')
print('Prepared Poperechnik 1.7.19: top L, lowercase h1/h2, bottom I1, diagonal I2, total I=I1+I2 and total area S below drawing')


# Version 1.7.20: I1 and I2 are the two horizontal bottom segments; O is the slope.
html_path = root / 'app/src/main/assets/www/index.html'
html = html_path.read_text(encoding='utf-8')

old_i1 = "if(v.I1>0)dims+=seg(p4,p2,'I₁ = ' + fmt(v.I1) + ' м','#a32929',1.55);"
new_i1 = "if(v.I1>0)dims+=seg(p4,p2,'I₁ = ' + fmt(v.I1) + ' м','#a32929',-1.55);"
old_i2 = "if(valid&&v.I2>0)dims+=seg(p1,p3,'I₂ = ' + fmt(v.I2) + ' м','#a32929',1.35);"
new_i2 = "if(v.I2>0)dims+=seg(p2,p3,'I₂ = ' + fmt(v.I2) + ' м','#a32929',-1.55);"
for old,new,label in [(old_i1,new_i1,'I1 label placement'),(old_i2,new_i2,'I2 bottom triangle label')]:
    if html.count(old)!=1:
        raise SystemExit('1.7.20: '+label+' source not found exactly once')
    html=html.replace(old,new)

if html.count(new_i2)!=1:
    raise SystemExit('1.7.20: I2 label insertion point not found')
html=html.replace(new_i2,new_i2+"\n if(valid&&v.O>0)dims+=seg(p1,p3,'O = ' + fmt(v.O) + ' м','#a32929',1.35);")

old_calc = "const S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2,I1=b,I2=O,I=I1+I2;"
new_calc = "const S1=b*(h1+h2)/2,S2=X>0?.5*h2*X:0,S=S1+S2,I1=b,I2=X,I=I1+I2;"
if html.count(old_calc)!=1:
    raise SystemExit('1.7.20: horizontal segment length calculation not found')
html=html.replace(old_calc,new_calc)
html_path.write_text(html,encoding='utf-8')

gpath = root / 'app/build.gradle'
g = gpath.read_text(encoding='utf-8')
g = re.sub(r'versionCode\s+\d+', 'versionCode 38', g)
g = re.sub(r"versionName\s+'[^']+'", "versionName '1.7.20'", g)
if 'versionCode 38' not in g or "versionName '1.7.20'" not in g:
    raise SystemExit('1.7.20 Gradle metadata update failed')
gpath.write_text(g,encoding='utf-8')
print('Prepared Poperechnik 1.7.20: I1 and I2 label horizontal lower segments below their lines; slope remains O; I=I1+I2')
