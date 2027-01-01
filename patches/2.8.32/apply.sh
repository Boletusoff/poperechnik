#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:?project root required}"
HTML="$ROOT/app/src/main/assets/www/index.html"
GRADLE="$ROOT/app/build.gradle"
test -s "$HTML"
test -s "$GRADLE"
python3 - "$HTML" <<'PY'
from pathlib import Path
import re,sys
p=Path(sys.argv[1]); s=p.read_text(encoding="utf-8")
def once(old,new,label):
 global s
 n=s.count(old)
 if n!=1: raise SystemExit(f"{label}: expected one match, got {n}")
 s=s.replace(old,new,1)
# Keyboard: double symbol scale, keep all key dimensions unchanged, and use a Unicode-capable face for operators.
once('</head>','''<style id="poperechnik-2-8-32-key-symbols">
/* 2.8.32: keep key geometry; double the symbol scale on both keyboard pages. */
#keyboard .kb-page-one button, #keyboard .kb-side button { font-size: clamp(36px, 9.6vw, 58px) !important; }
#keyboard .kb-page-two button { font-size: clamp(30px, 8vw, 46px) !important; }
#keyboard button[data-key="done"] { font-size: clamp(60px, 14vw, 84px) !important; }
#keyboard button[data-key="op-mul"], #keyboard button[data-key="op-div"], #profilePreviewClose { font-family: Arial, "DejaVu Sans", sans-serif !important; font-weight: 700 !important; }
</style>
</head>''','keyboard style insertion')
once('data-key="fn-abs">|x|','data-key="fn-abs">|X|','absolute value key')
once('const titleY=Math.max(28,geomTop-3.1*BASE);','const titleY=Math.max(28,geomTop-4.03*BASE);','profile header spacing')
once("BASE*1.35,0,500);","BASE*1.35,0,700);",'profile station bold')
# Row height scale: step 1 = 8 px, step 30 = 37 px.
once('function applyRowHeightLayout(){','function rowHeightPx(step){return Math.max(8,Math.min(37,Math.round(Number(step)||21)+7));}\nfunction rowHeightStep(px){return Math.max(1,Math.min(30,Math.round((Number(px)||28)-7)));}\nfunction applyRowHeightLayout(){','row height helpers')
s=s.replace('Math.max(8,Math.min(28,Number(row._height)||28))','Math.max(8,Math.min(37,Number(row._height)||28))')
once('Math.max(8,Math.min(28,Number.isFinite(raw)&&raw>0?raw:28))','Math.max(8,Math.min(37,Number.isFinite(raw)&&raw>0?raw:28))','row height clamp')
# Formatting menu now contains only row-height control and the existing colour controls.
start=s.index('function openFormattingMenu(){')
end=s.index('\nlet anchoredModalCell=null;',start)
new='''function openFormattingMenu(){const b=rangeBounds(),currentPx=Number(state.rows[b.r0]?._height)||28,currentStep=rowHeightStep(currentPx);showModal(`<h3>Форматирование</h3><p>Область: ${esc(address(b.r0,b.c0))}:${esc(address(b.r1,b.c1))}</p><label for="rowHeightValue">Высота строк — ступень 1–30</label><input id="rowHeightValue" type="number" inputmode="numeric" min="1" max="30" step="1" value="${currentStep}"><p class="format-note">Ступень 1 — 8 px; каждая следующая ступень увеличивает высоту на 1 px. Ступень 30 — 37 px. Изменение применяется ко всем выделенным строкам.</p><label>Цвет шапки таблицы</label><div class="color-picker-row"><input id="fmtHeaderColor" type="color" value="${formatting.headerColor}"><button type="button" class="tool" id="fmtHeaderDefault">По умолчанию</button></div><label>Цвет линейки номеров строк</label><div class="color-picker-row"><input id="fmtRowColor" type="color" value="${formatting.rowNumberColor}"><button type="button" class="tool" id="fmtRowDefault">По умолчанию</button></div><p class="format-note">Шрифт ГОСТ тип Б и центрирование текста сохраняются. Цветовое форматирование рабочих ячеек не изменяется.</p><div class="modal-actions"><button class="tool" data-cancel>Отмена</button><button class="tool primary" id="applyFormatting">Применить</button></div>`,{anchor:$('selectAllCorner')});$('fmtHeaderDefault').onclick=()=>{$('fmtHeaderColor').value=FORMAT_DEFAULTS.headerColor;};$('fmtRowDefault').onclick=()=>{$('fmtRowColor').value=FORMAT_DEFAULTS.rowNumberColor;};$('applyFormatting').onclick=()=>{const raw=Number($('rowHeightValue').value);if(!Number.isFinite(raw)||$('rowHeightValue').value.trim()===''){toast('Укажи ступень высоты от 1 до 30.');return;}const step=Math.max(1,Math.min(30,Math.round(raw))),px=rowHeightPx(step);snapshot();for(let r=b.r0;r<=b.r1;r++){if(state.rows[r])state.rows[r]._height=px;}formatting.headerColor=validColor($('fmtHeaderColor').value,FORMAT_DEFAULTS.headerColor);formatting.rowNumberColor=validColor($('fmtRowColor').value,FORMAT_DEFAULTS.rowNumberColor);saveFormatting();closeModal();render();const saved=save();toast(saved?'Высота '+px+' px (ступень '+step+') применена к строкам '+(b.r0+1)+'–'+(b.r1+1)+'.':'Высота изменена, но сохранить её не удалось.');};}'''
s=s[:start]+new+s[end:]
# Remove row-height action from the row context menu.
s=re.sub(r'\n<button type="button" data-row-action="height".*?</button>','',s,count=1)
once("if(btn.dataset.rowAction==='height'){setSelectedRowHeight(selected.r0,selected.r1);return;}","",'remove old row-height handler')
start=s.find('function setSelectedRowHeight(')
if start!=-1:
 end=s.find('\n',start)
 s=s[:start]+s[end+1:]
# Keep a single preview header row: destination column names; source names remain available as title text.
old="const heading='<tr>'+previewHeaders.map((h,i)=>'<th>'+esc(h)+'</th>').join('')+'</tr>';\n const mappingHeaders=Array.from({length:Math.max(effectiveWidth,first.length)},(_,i)=>exact?(state.columns[headerMap[i]]?.name||'—'):(editable[i]?.c.name||'Нет столбца'));\n const mappingRow='<tr class=\\\"import-map-row\\\">'+mappingHeaders.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr>';"
new="const mappingHeaders=Array.from({length:Math.max(effectiveWidth,first.length)},(_,i)=>exact?(state.columns[headerMap[i]]?.name||'—'):(editable[i]?.c.name||'Нет столбца'));\n const heading='<tr class=\\\"import-map-row\\\">'+mappingHeaders.map((h,i)=>'<th title=\\\"'+esc(hasHeader?(first[i]||''):'Сопоставление по порядку')+'\\\">'+esc(h)+'</th>').join('')+'</tr>';"
once(old,new,'single import header')
once('${heading}</thead><tbody>${mappingRow}${previewRows}','${heading}</thead><tbody>${previewRows}','remove duplicate import header')
# Force centering while retaining previously saved GOST/font styling data.
once('--cell-text-align:${f.align};','--cell-text-align:center;','fixed centered alignment')
once("VERSION='2.8.31'","VERSION='2.8.32'","web app version")
p.write_text(s,encoding="utf-8")
PY
python3 - "$GRADLE" <<'PY'
from pathlib import Path
import re,sys
p=Path(sys.argv[1]); s=p.read_text(encoding="utf-8")
s,n=re.subn(r'versionCode\s+\d+','versionCode 286',s,count=1)
if n!=1: raise SystemExit('versionCode not found exactly once')
s,n=re.subn(r"versionName\s+['\\\"]2\.8\.31['\\\"]","versionName '2.8.32'",s,count=1)
if n!=1: raise SystemExit('versionName 2.8.31 not found exactly once')
p.write_text(s,encoding="utf-8")
PY

# Trigger the 2.8.32 build workflow.
