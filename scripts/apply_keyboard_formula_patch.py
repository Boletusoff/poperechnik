from pathlib import Path
import re,sys,subprocess,tempfile
root=Path(sys.argv[1])
files=[p for p in root.rglob('index.html') if 'function shortKeyboardAction' in p.read_text(errors='ignore')]
if not files: raise SystemExit('index.html not found')
key='''<div class="keyboard" id="keyboard" role="group" aria-label="Клавиатура Поперечника"><div class="kb-topline"><button class="kb-page-toggle" data-key="page-toggle" type="button">ƒx</button><button class="kb-hide" data-key="hide" type="button" aria-label="Скрыть клавиатуру">⌄</button></div><div class="kb-layout"><div class="kb-page kb-page-one" id="kbPageOne"><button data-key="1">1</button><button data-key="2">2</button><button data-key="3">3</button><button class="action" data-key="mem"><span class="key-main">MR</span><span class="key-sub">MS</span></button><button data-key="4">4</button><button data-key="5">5</button><button data-key="6">6</button><button class="sign" data-key="op-mul">×</button><button data-key="7">7</button><button data-key="8"><span class="key-main">8</span><span class="key-sub">(</span></button><button data-key="9"><span class="key-main">9</span><span class="key-sub">)</span></button><button class="sign" data-key="op-div">÷</button><button class="soft" data-key="clear"><span class="key-main">C</span><span class="key-sub">MC</span></button><button data-key="0">0</button><button class="sign comma-key" data-key="decimal-history"><span class="key-main">,</span><span class="memory-screen" id="memoryScreen" hidden></span></button><button class="action" data-key="next">→</button></div><div class="kb-side"><button class="soft" data-key="delete">⌫</button><button class="sign" data-key="op-add">+</button><button class="sign" data-key="sign"><span class="key-main">−</span><span class="key-sub">±</span></button><button class="sign" data-key="equals">=</button><button class="action" data-key="done" aria-label="Завершить ввод">↵</button></div><div class="kb-page kb-page-two" id="kbPageTwo" hidden><button data-key="fn-sin">sin</button><button data-key="fn-cos">cos</button><button data-key="fn-tan">tan</button><button data-key="fn-cot">cot</button><button data-key="fn-sqrt">√x</button><button data-key="fn-square">x²</button><button data-key="fn-power">xʸ</button><button data-key="fn-pi">π</button><button data-key="fn-asin">asin</button><button data-key="fn-acos">acos</button><button data-key="fn-atan">atan</button><button data-key="fn-abs">|x|</button><button data-key="fn-recip">1/x</button><button data-key="fn-ln">ln</button><button data-key="fn-log">log</button><button data-key="fn-exp">eˣ</button></div></div></div>'''
css='''body.kb-open{padding-bottom:calc(min(48vh,430px) + env(safe-area-inset-bottom) + 10px)}#keyboard{height:min(48vh,430px);min-height:290px;bottom:0;padding:5px 8px calc(7px + env(safe-area-inset-bottom));display:none;grid-template-columns:1fr;grid-template-rows:22px minmax(0,1fr);gap:5px;background:#e8edf0}#keyboard.open{display:grid}#keyboard .kb-topline{grid-column:1/-1;position:relative;display:flex;align-items:center}#keyboard .kb-topline button{height:20px;min-height:20px;border:0;border-radius:7px;background:#d5dde1;color:#17384b;font:700 13px system-ui;padding:0 10px;box-shadow:none}#keyboard .kb-topline .kb-hide{position:absolute;left:50%;top:-5px;transform:translateX(-50%);width:62px;height:20px;border-radius:0 0 10px 10px;font-size:16px;padding:0}#keyboard .kb-layout{display:grid;grid-template-columns:minmax(0,4fr) minmax(48px,1fr);gap:6px;min-height:0}#keyboard .kb-page-one{display:grid;grid-column:1;grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(4,minmax(0,1fr));gap:6px;min-height:0}#keyboard .kb-side{display:grid;grid-template-rows:repeat(5,minmax(0,1fr));gap:6px}#keyboard button{min-width:0;min-height:0;height:auto;border:0;border-radius:10px;background:#fff;color:#0b2f5b;font:700 clamp(18px,4.8vw,29px) system-ui;box-shadow:0 1px 3px #142b3b22;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.02;padding:2px;touch-action:manipulation}#keyboard .key-main{font-size:1em}#keyboard .key-sub{font-size:.48em;color:#d49a00;margin-top:3px}#keyboard [data-key="mem"]{background:#dff8e8}#keyboard [data-key="clear"],#keyboard [data-key="delete"]{background:#dce7f1}#keyboard [data-key="next"]{background:#dff8e8;color:#008f32}#keyboard [data-key="done"]{background:#008f32;color:#fff;font-size:clamp(30px,7vw,42px)}#keyboard button.sign{background:#dce9e8;color:#176f67}#keyboard .comma-key{position:relative}#keyboard .memory-screen{max-width:90%;overflow:hidden;white-space:nowrap;margin-top:3px;padding:2px 4px;border:1px solid #86a99a;border-radius:3px;background:#f4fff8;color:#126447;font:600 clamp(7px,1.8vw,10px) ui-monospace;line-height:1.1}#keyboard .memory-screen[hidden]{display:none}#keyboard .kb-page-two{display:none;grid-column:1/-1;grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(4,minmax(0,1fr));gap:6px;min-height:0}#keyboard.page-two .kb-layout{display:block}#keyboard.page-two .kb-page-one,#keyboard.page-two .kb-side{display:none!important}#keyboard.page-two .kb-page-two{display:grid!important;height:100%}#keyboard .kb-page-two button{font-size:clamp(15px,4vw,23px)}.toast{bottom:calc(min(48vh,430px) + 18px + env(safe-area-inset-bottom))}'''
def replfun(s,n,t):
 a=s.find('function '+n+'(')
 if a<0: raise SystemExit('Missing '+n)
 m=re.search(r'\nfunction |\n\$\(',s[a+1:]); z=a+1+m.start() if m else len(s)
 return s[:a]+t+s[z:]
for p in files:
 h=p.read_text(); a=h.find('<div class="keyboard" id="keyboard"')
 if a<0: raise SystemExit('keyboard not found')
 depth=0;z=-1
 for m in re.finditer(r'<\s*(/?)div\b[^>]*>',h[a:],re.I):
  depth+=-1 if m.group(1) else 1
  if depth==0:z=a+m.end();break
 if z<0:raise SystemExit('keyboard close not found')
 h=h[:a]+key+h[z:]
 h=h.replace('</style>',css+'\n</style>',1)
 h=replfun(h,'setKeyboardPage', '''function setKeyboardPage(page){keyboardPage=page===2?2:1;const p1=$('kbPageOne'),p2=$('kbPageTwo'),k=$('keyboard'),b=k.querySelector('[data-key="page-toggle"]');if(p1)p1.hidden=keyboardPage!==1;if(p2)p2.hidden=keyboardPage!==2;k.classList.toggle('page-two',keyboardPage===2);if(b)b.textContent=keyboardPage===1?'ƒx':'123';}''')
 old="if(sign){sign.dataset.station=station?'1':'0';sign.textContent=station?'+':'+';}"
 new="if(sign){sign.dataset.station=station?'1':'0';const main=sign.querySelector('.key-main'),sub=sign.querySelector('.key-sub');if(main)main.textContent=station?'+':'−';if(sub){sub.textContent='±';sub.hidden=station;}}"
 if old not in h:raise SystemExit('minus display patch anchor missing')
 h=h.replace(old,new,1)
 old="function persistMathMemory(){try{if(mathMemory===null)localStorage.removeItem('poperechnik.math.memory.v1');else localStorage.setItem('poperechnik.math.memory.v1',String(mathMemory));}catch(e){toast('Не удалось сохранить память калькулятора.');}}"
 new="function updateMemoryScreen(){const s=$('memoryScreen');if(!s)return;if(mathMemory===null){s.textContent='';s.hidden=true;}else{s.textContent=String(Number(mathMemory.toPrecision(10))).replace('.',',');s.hidden=false;}}\nfunction persistMathMemory(){try{if(mathMemory===null)localStorage.removeItem('poperechnik.math.memory.v1');else localStorage.setItem('poperechnik.math.memory.v1',String(mathMemory));}catch(e){toast('Не удалось сохранить память калькулятора.');}updateMemoryScreen();}"
 if old not in h:raise SystemExit('memory persistence anchor missing')
 h=h.replace(old,new,1).replace("}catch(e){}\nfunction memoryStore()","}catch(e){}\nupdateMemoryScreen();\nfunction memoryStore()",1)
 marker="function insertText(token){const el=keyboardCell();if(!el)return;const v=el.value,a=el.selectionStart??v.length,b=el.selectionEnd??a;const out=v.slice(0,a)+token+v.slice(b);writeCell(el,out,a+token.length);}"
 if marker not in h:raise SystemExit('insertText anchor missing')
 h=h.replace(marker,marker+"\nfunction insertDecimal(){const el=keyboardCell();if(!el)return;const v=el.value,a=el.selectionStart??v.length,b=el.selectionEnd??a;if(!v.startsWith('=')){insertOperator('0,');return;}const token=v.slice(0,a).split(/[-+*/^(),]/).pop()||'';if(/[.,]/.test(token))return;const add=token===''?'0,':',';writeCell(el,v.slice(0,a)+add+v.slice(b),a+add.length);}",1)
 old="function calculateEquals(){const el=keyboardCell();if(!el)return;const raw=el.value.trim();if(!raw){toast('Сначала введи выражение.');return;}const expression=raw.startsWith('=')?raw:'='+raw;const result=formulaValue(expression);if(!Number.isFinite(result)){toast('Не удалось вычислить выражение. Проверь числа и скобки.');return;}const rounded=Number(result.toPrecision(12));addCalcHistory(expression,rounded,el);writeCell(el,String(rounded).replace('.',','),String(rounded).length);toast('Результат: '+String(rounded).replace('.',','));}"
 new="function calculateEquals(){const el=keyboardCell();if(!el)return;const r=+el.dataset.r,c=+el.dataset.c;if(state.columns[c]?.type==='station'){toast('Формулы доступны в числовых ячейках.');return;}if(!el.value.startsWith('='))writeCell(el,'=',1);else{try{el.focus();el.setSelectionRange(el.value.length,el.value.length);}catch(e){}}formulaEditTarget={r,c};activeInput=el;toast('Ввод формулы: набери выражение или коснись ячейки для вставки её адреса. Нажми ↵ для завершения.');}"
 if old not in h:raise SystemExit('equals function anchor missing')
 h=h.replace(old,new,1)
 h=h.replace("let keyboardPage=1,kbPressTimer=null,kbLongFired=false,kbSuppressClick=false,kbPressedButton=null;","let keyboardPage=1,kbPressTimer=null,kbLongFired=false,kbSuppressClick=false,kbPressedButton=null,formulaEditTarget=null;",1)
 cell="function keyboardCell(){let el=activeInput;if(!el||!el.isConnected){el=cellInput(state.active.r,state.active.c);activeInput=el;}return el;}"
 ref=cell+"\nfunction insertFormulaCellReference(r,c){if(!formulaEditTarget)return;const target=cellInput(formulaEditTarget.r,formulaEditTarget.c);if(!target){formulaEditTarget=null;return;}activeInput=target;const v=target.value,a=target.selectionStart??v.length,b=target.selectionEnd??a,ref=address(r,c);writeCell(target,v.slice(0,a)+ref+v.slice(b),a+ref.length);toast('Добавлена ссылка '+ref+'.');}\n$('gridBody').addEventListener('pointerdown',e=>{if(!formulaEditTarget)return;const cell=e.target.closest('input[data-r]');if(!cell)return;e.preventDefault();e.stopImmediatePropagation();insertFormulaCellReference(+cell.dataset.r,+cell.dataset.c);},{capture:true});"
 if cell not in h:raise SystemExit('keyboardCell anchor missing')
 h=h.replace(cell,ref,1)
 old="function hideKeyboard(){$('keyboard').classList.remove('open');document.body.classList.remove('kb-open');activeInput=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);}"
 new="function hideKeyboard(){$('keyboard').classList.remove('open');$('keyboard').classList.remove('page-two');document.body.classList.remove('kb-open');activeInput=null;formulaEditTarget=null;if(window.AndroidInput)AndroidInput.setNumericFocused(false);}"
 if old not in h:raise SystemExit('hide keyboard anchor missing')
 h=h.replace(old,new,1)
 h=h.replace("const val=row[c.id]??'';let cl=isSelected(r,i)?'selected':'';","const raw=row[c.id]??'';const val=typeof raw==='string'&&raw.startsWith('=')&&!(state.active.r===r&&state.active.c===i)?(Number.isFinite(formulaValue(raw))?formatNum(formulaValue(raw)):'#ОШИБКА'):raw;let cl=isSelected(r,i)?'selected':'';",1)
 old="activeInput=el;const r=+el.dataset.r,c=+el.dataset.c;state.active={r,c};$('cellAddress').textContent=address(r,c);$('formulaInput').value=el.value;showKeyboard(el);"
 new="activeInput=el;const r=+el.dataset.r,c=+el.dataset.c;state.active={r,c};const raw=get(r,c);if(typeof raw==='string'&&raw.startsWith('='))el.value=raw;$('cellAddress').textContent=address(r,c);$('formulaInput').value=raw;showKeyboard(el);"
 if old not in h:raise SystemExit('focus handler anchor missing')
 h=h.replace(old,new,1)
 h=h.replace("$('formulaInput').addEventListener('focus',()=>{const el=cellInput(state.active.r,state.active.c);if(el){activeInput=el;showKeyboard(el);}});","$('formulaInput').addEventListener('focus',()=>{const el=cellInput(state.active.r,state.active.c);if(el){activeInput=el;el.value=get(state.active.r,state.active.c);showKeyboard(el);}});",1)
 h=h.replace("$('gridBody').addEventListener('change',()=>{save();});","$('gridBody').addEventListener('focusout',e=>{const el=e.target.closest('input[data-r]');if(!el)return;const raw=get(+el.dataset.r,+el.dataset.c);if(typeof raw==='string'&&raw.startsWith('=')){const v=formulaValue(raw);el.value=Number.isFinite(v)?formatNum(v):'#ОШИБКА';}});\n$('gridBody').addEventListener('change',()=>{save();});",1)
 short="if(key==='history'){openCalcHistory();return;}"
 add=short+"if(key==='decimal-history'){insertDecimal();return;}if(key.startsWith('fn-')){const f={'fn-sin':'SIN(','fn-cos':'COS(','fn-tan':'TAN(','fn-cot':'COT(','fn-sqrt':'SQRT(','fn-square':'^2','fn-power':'^','fn-pi':'PI','fn-asin':'ASIN(','fn-acos':'ACOS(','fn-atan':'ATAN(','fn-abs':'ABS(','fn-recip':'RECIP(','fn-ln':'LN(','fn-log':'LOG(','fn-exp':'EXP('};insertOperator(f[key]||'');return;}"
 if short not in h:raise SystemExit('short action anchor missing')
 h=h.replace(short,add,1)
 long="if(key==='op-open'){insertOperator(')');return;}"
 if long not in h:raise SystemExit('long action bracket anchor missing')
 h=h.replace(long,"if(key==='8'){insertOperator('(');return;}if(key==='9'){insertOperator(')');return;}if(key==='decimal-history'){openCalcHistory();return;}",1)
 h=h.replace("['0','sign','mem','clear','op-open']","['0','sign','mem','clear','8','9','decimal-history']",1)
 h=h.replace("if(key==='done'){if(!el)return;const r=+el.dataset.r+1,c=+el.dataset.c;","if(key==='done'){if(!el)return;formulaEditTarget=null;const r=+el.dataset.r+1,c=+el.dataset.c;",1)
 for old,new in [("(SUM|AVERAGE|MIN|MAX|ABS|ROUND|SQRT|SIN|COS|TAN|ASIN|ACOS|ATAN|POW|RECIP|PI|","(SUM|AVERAGE|MIN|MAX|ABS|ROUND|SQRT|SIN|COS|TAN|COT|LN|LOG|EXP|ASIN|ACOS|ATAN|POW|RECIP|PI|"),("(SUM|AVERAGE|MIN|MAX|ABS|ROUND|SQRT|SIN|COS|TAN|ASIN|ACOS|ATAN|POW|RECIP)","(SUM|AVERAGE|MIN|MAX|ABS|ROUND|SQRT|SIN|COS|TAN|COT|LN|LOG|EXP|ASIN|ACOS|ATAN|POW|RECIP)")]:
  if old not in h:raise SystemExit('parser token anchor missing')
  h=h.replace(old,new,1)
 tan="if(fn==='TAN')return Math.tan(angleMode==='DEG'?args[0]*Math.PI/180:args[0]);"
 if tan not in h:raise SystemExit('TAN anchor missing')
 h=h.replace(tan,tan+"if(fn==='COT')return 1/Math.tan(angleMode==='DEG'?args[0]*Math.PI/180:args[0]);if(fn==='LN')return Math.log(args[0]);if(fn==='LOG')return Math.log10(args[0]);if(fn==='EXP')return Math.exp(args[0]);",1)
 if 'data-key="history"' in h or 'sign.textContent' in h:raise SystemExit('Legacy keypad element/code remains')
 p.write_text(h)
 scripts=re.findall(r'<script>(.*?)</script>',h,re.S)
 with tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8') as f:f.write(scripts[-1]);js=f.name
 subprocess.run(['node','--check',js],check=True);Path(js).unlink()
 lines=h.splitlines(); parser=[x for x in lines if x.startswith('function formulaValue(') or x.startswith('function evalFormula(')]
 harness="const angleMode='DEG';const values={'0:0':'7'};function get(r,c){return values[r+':'+c]??'';}function parseStation(x){return parseNum(x);}function parseNum(x){const s=String(x??'').trim().replace(/\\s/g,'').replace(',','.');return /^[-+]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)$/.test(s)?Number(s):NaN;}\n"+'\n'.join(parser)+"\nfor(const [e,w] of [['=2+3*4',14],['=A1+5',12],['=COT(45)',1],['=SQRT(81)',9],['=2^3',8],['=LN(1)',0],['=LOG(100)',2],['=EXP(0)',1]]){const v=formulaValue(e);if(!Number.isFinite(v)||Math.abs(v-w)>1e-8)throw Error(e+': '+v);}console.log('PASS formula engine');"
 with tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8') as f:f.write(harness);t=f.name
 subprocess.run(['node',t],check=True);Path(t).unlink()
 inter=[x for x in lines if x.startswith('function insertFormulaCellReference(') or x.startswith('function calculateEquals(')]
 harness2="let formulaEditTarget={r:0,c:0},activeInput=null;const target={value:'=A1+',selectionStart:4,selectionEnd:4,dataset:{r:'0',c:'0'},focus(){}};const state={columns:[{type:'number'}]};function keyboardCell(){return target;}function cellInput(){return target;}function address(){return 'B2';}function writeCell(e,v,p){e.value=v;e.selectionStart=e.selectionEnd=p;}function toast(){}\n"+'\n'.join(inter)+"\ninsertFormulaCellReference(1,1);if(target.value!=='=A1+B2')throw Error('ref insert');target.value='25';formulaEditTarget=null;calculateEquals();if(target.value!=='='||!formulaEditTarget)throw Error('equals start');console.log('PASS formula cell picking');"
 with tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8') as f:f.write(harness2);t=f.name
 subprocess.run(['node',t],check=True);Path(t).unlink()
 for q in ['id="kbPageTwo"','data-key="decimal-history"','id="memoryScreen"','data-key="fn-cot"','formulaEditTarget']:
  if q not in h:raise SystemExit('Missing '+q)
 print('PASS keyboard structure and JavaScript syntax')
print('Unified 2.2.6 patch applied')
