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
