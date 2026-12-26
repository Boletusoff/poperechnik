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
