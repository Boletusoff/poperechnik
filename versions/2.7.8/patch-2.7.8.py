#!/usr/bin/env python3
from pathlib import Path
import sys
import re
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
def rep(old,new,label,count=1):
    global s
    n=s.count(old)
    if n!=count: raise SystemExit(f'{label}: expected {count} marker(s), found {n}')
    s=s.replace(old,new,count)

rep("VERSION='2.7.6'", "VERSION='2.7.8'", 'HTML version')
old="let lastDataRow=-1;for(let r=state.rows.length-1;r>=0;r--){if(state.columns.some(c=>!c.computed&&String(state.rows[r]?.[c.id]??'').trim()!=='')){lastDataRow=r;break;}}const visibleRowCount=Math.min(state.rows.length,Math.max(1,lastDataRow+1,state.active.r+1,state.manualVisibleRows||0));"
rep(old,"const visibleRowCount=getVisibleRowCount();",'visible row calculation')
marker="function render(){\n"
helper="function getVisibleRowCount(){let lastDataRow=-1;for(let r=state.rows.length-1;r>=0;r--){if(state.columns.some(c=>!c.computed&&String(state.rows[r]?.[c.id]??'').trim()!=='')){lastDataRow=r;break;}}return Math.min(state.rows.length,Math.max(1,lastDataRow+2,state.manualVisibleRows||0));}\n"
rep(marker,helper+marker,'visible row helper')
rep("function setActive(r,c,focus=false){r=Math.max(0,Math.min(state.rows.length-1,r));","function setActive(r,c,focus=false){r=Math.max(0,Math.min(getVisibleRowCount()-1,r));",'active row clamp')

needle="function formulaBarValue(r,c){const col=state.columns[c];if(!col?.computed)return get(r,c);const shown=displayCellValue(r,c,get(r,c));return shown&&shown!=='#ОШИБКА'?'='+shown:'';}\n"
refresh="function refreshComputedCells(){const count=getVisibleRowCount();for(let r=0;r<count;r++)for(let c=0;c<state.columns.length;c++){const col=state.columns[c];if(!col?.computed)continue;const el=cellInput(r,c);if(!el)continue;const shown=displayCellValue(r,c,get(r,c));if(document.activeElement!==el)el.value=shown;el.closest('td')?.classList.toggle('computed-pending',!rowInputsComplete(r));}const total=$('totalVolume');if(total)total.textContent='ИТОГО: ОБЪЁМ = '+totalVolumeText()+' м³';}\n"
rep(needle,needle+refresh,'computed cell refresher')
rep("if(!formulaDraft){set(r,c,el.value);updateProfile();scheduleSave();}else formulaEditTarget.caret=el.selectionStart??el.value.length;","if(!formulaDraft){set(r,c,el.value);refreshComputedCells();updateProfile();scheduleSave();}else formulaEditTarget.caret=el.selectionStart??el.value.length;",'grid input refresh')
rep("if(!isFormulaDraft){set(r,c,el.value);updateProfile();scheduleSave();}","if(!isFormulaDraft){set(r,c,el.value);refreshComputedCells();updateProfile();scheduleSave();}",'keyboard writeCell refresh')
rep("if(!formulaDraft){set(r,c,v);updateProfile();scheduleSave();}else formulaEditTarget.caret=el?.selectionStart??v.length;","if(!formulaDraft){set(r,c,v);refreshComputedCells();updateProfile();scheduleSave();}else formulaEditTarget.caret=el?.selectionStart??v.length;",'formula bar refresh')

rep('<button class="tool primary icon-tool" id="saveNow" aria-label="Сохранить книгу Excel">','<button class="tool primary icon-tool" id="saveNow" aria-label="Сохранить таблицу в приложении">','save button label')
rep('<button class="tool icon-tool" id="undo"','<button class="tool" id="exportExcel">Экспорт Excel</button><button class="tool icon-tool" id="undo"','separate export button')
rep("$('saveNow').onclick=exportExcel;","$('exportExcel').onclick=exportExcel;",'export button handler')
old="function save(){try{localStorage.setItem(STORE,JSON.stringify({columns:state.columns,rows:state.rows,manualVisibleRows:state.manualVisibleRows||0,version:VERSION}));state.savedAt=Date.now();$('status').textContent='';}catch(e){toast('Не удалось сохранить данные: память браузера недоступна.');}}"
new="function save(){try{const payload=JSON.stringify({columns:state.columns,rows:state.rows,manualVisibleRows:state.manualVisibleRows||0,version:VERSION});localStorage.setItem(STORE,payload);if(localStorage.getItem(STORE)!==payload)throw new Error('Проверка сохранения не пройдена');state.savedAt=Date.now();$('status').textContent='';return true;}catch(e){toast('Не удалось сохранить данные: '+(e?.message||'память браузера недоступна.'));return false;}}"
rep(old,new,'verified local save')
rep("$('saveNow').onclick=()=>{save();toast('Таблица сохранена.');};","$('saveNow').onclick=()=>{if(save())toast('Таблица сохранена в приложении.');};",'save button action')
rep("function exportExcel(){save();if(!window.AndroidFiles||!AndroidFiles.exportXlsx){","function exportExcel(){if(!save())return;if(!window.AndroidFiles||!AndroidFiles.exportXlsx){",'export pre-save check')

rep('<button class="tool" id="importExcel">Импорт Excel</button>','','import button')
start=s.find("let pendingXlsx=null;\n$('importExcel').onclick=")
end=s.find("\n\n\n$('gridHead').addEventListener('pointerdown'",start)
if start<0 or end<0: raise SystemExit('Excel import JS block boundaries not found')
s=s[:start]+s[end+2:]

rep('<button class="sign comma-key" data-key="decimal-history"><span class="key-main">,</span><span class="key-sub">ИСТ</span></button>','<button class="sign comma-key" data-key="decimal"><span class="key-main">,</span></button>','comma key without history')
start=s.find("const HISTORY_KEY='poperechnik.calc.history.v1'")
end=s.find('function calculateEquals()',start)
if start<0 or end<0: raise SystemExit('Calculator history block boundaries not found')
s=s[:start]+s[end:]
rep("if(key==='history'){openCalcHistory();return;}if(key==='decimal-history'){insertDecimal();return;}","if(key==='decimal'){insertDecimal();return;}",'short keyboard history removal')
rep("if(key==='decimal-history'){openCalcHistory();return;}","",'long keyboard history removal')
rep("['0','delete','sign','mem','clear','8','9','decimal-history'].includes(key)","['0','delete','sign','mem','clear','8','9'].includes(key)",'long press history removal')

old="pinButton.innerHTML='<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" aria-hidden=\"true\"><path d=\"M8 3h8l-1 6 3 3v2H6v-2l3-3zM12 14v7\" fill=\"none\" stroke=\"#111111\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>';"
new="pinButton.innerHTML='<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" aria-hidden=\"true\"><path d=\"M8 3h8l-1 6 3 3v2H6v-2l3-3zM12 14v7\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>';"
rep(old,new,'monochrome pin currentColor')
rep('</style>','#gridBody button:active,#gridBody [role=button]:active{transform:none!important;filter:none!important;box-shadow:none!important;transition:none!important;}\n</style>','cell press effect exclusion')
rep('body.kb-open{padding-bottom:calc(min(35vh,295px) + env(safe-area-inset-bottom) + 8px)!important}','body.kb-open{padding-bottom:calc(max(250px,min(42vh,330px)) + env(safe-area-inset-bottom) + 10px)!important}','keyboard safe inset')
rep('#keyboard{height:min(35vh,295px)!important;min-height:210px!important;','#keyboard{height:min(42vh,330px)!important;min-height:250px!important;','keyboard panel height')
rep('#keyboard .kb-layout{height:100%;min-height:0}#keyboard .kb-page-one{height:calc(80% - 1px);align-self:start}#keyboard .kb-side{height:100%}','#keyboard .kb-layout{height:100%;min-height:0;align-items:stretch}#keyboard .kb-page-one{height:80%;align-self:start;grid-template-rows:repeat(4,minmax(0,1fr))}#keyboard .kb-side{height:100%;align-self:stretch;grid-template-rows:repeat(5,minmax(0,1fr));min-height:0}#keyboard .kb-side button{height:auto!important;min-height:0!important;max-height:100%;align-self:stretch}#keyboard .kb-side>.kb-side-enter{grid-row:5!important;position:relative!important;inset:auto!important;width:100%!important;height:100%!important;min-height:0!important;max-height:100%!important;align-self:stretch!important;margin:0!important}','keyboard fifth row sizing')
rep('.toast{bottom:calc(min(35vh,295px) + 18px + env(safe-area-inset-bottom))}','.toast{bottom:calc(max(250px,min(42vh,330px)) + 18px + env(safe-area-inset-bottom))}','keyboard toast position')

rep("let keyboardPage=1,kbPressTimer=null,kbLongFired=false,kbSuppressClick=false,kbPressedButton=null,formulaEditTarget=null;","let keyboardPage=1,kbPressTimer=null,kbLongFired=false,kbSuppressClick=false,kbPressedButton=null,kbClickExpected=null,formulaEditTarget=null;",'keyboard click target state')
old="$('keyboard').addEventListener('pointerdown',e=>{if(e.target.closest('button'))e.preventDefault();const btn=e.target.closest('button[data-key]');if(!btn)return;const key=btn.dataset.key;if(!['0','delete','sign','mem','clear','8','9'].includes(key))return;clearTimeout(kbPressTimer);kbLongFired=false;kbPressedButton=btn;kbPressTimer=setTimeout(()=>{if(!kbPressedButton)return;kbLongFired=true;kbSuppressClick=true;longKeyboardAction(key);},520);},{capture:true});"
new="$('keyboard').addEventListener('pointerdown',e=>{if(e.target.closest('button'))e.preventDefault();const btn=e.target.closest('button[data-key]');if(!btn)return;kbClickExpected={button:btn,pointerId:e.pointerId};const key=btn.dataset.key;if(!['0','delete','sign','mem','clear','8','9'].includes(key))return;clearTimeout(kbPressTimer);kbLongFired=false;kbPressedButton=btn;kbPressTimer=setTimeout(()=>{if(!kbPressedButton)return;kbLongFired=true;kbSuppressClick=true;longKeyboardAction(key);},520);},{capture:true});"
rep(old,new,'keyboard pointer tracking')
rep("function endKeyboardPress(){clearTimeout(kbPressTimer);kbPressTimer=null;kbPressedButton=null;if(kbLongFired)setTimeout(()=>{kbSuppressClick=false;},700);}","function endKeyboardPress(e){clearTimeout(kbPressTimer);kbPressTimer=null;kbPressedButton=null;if(e?.type==='pointercancel')kbClickExpected=null;if(kbLongFired)setTimeout(()=>{kbSuppressClick=false;},700);}",'keyboard pointer end')
old="$('keyboard').addEventListener('click',e=>{const btn=e.target.closest('button[data-key]');if(!btn)return;if(kbSuppressClick){e.preventDefault();e.stopImmediatePropagation();kbSuppressClick=false;return;}e.preventDefault();e.stopImmediatePropagation();shortKeyboardAction(btn.dataset.key);},true);"
new="$('keyboard').addEventListener('click',e=>{const btn=e.target.closest('button[data-key]');if(!btn)return;if(kbSuppressClick){e.preventDefault();e.stopImmediatePropagation();kbSuppressClick=false;kbClickExpected=null;return;}if(kbClickExpected){const expected=kbClickExpected;kbClickExpected=null;if(expected.button!==btn){e.preventDefault();e.stopImmediatePropagation();return;}}e.preventDefault();e.stopImmediatePropagation();shortKeyboardAction(btn.dataset.key);},true);"
rep(old,new,'keyboard click guard')

layout_js = r"""
(function installFiveKeySideColumn(){
  const arrange=()=>{
    const keyboard=document.getElementById('keyboard');
    const side=keyboard&&keyboard.querySelector('.kb-side');
    if(!side)return false;
    const buttons=Array.from(document.querySelectorAll('#keyboard button,button'));
    const enter=buttons.find(b=>/kb-enter|enter-key/i.test(b.className||'')||/[↵⏎]/.test(b.textContent||'')||/enter|ввод/i.test((b.getAttribute('aria-label')||'')+' '+(b.title||'')))
      ||buttons.find(b=>/^(enter|return|commit)$/i.test(b.dataset.key||''));
    if(!enter)return false;
    if(!side.contains(enter))side.appendChild(enter);
    enter.classList.add('kb-side-enter');
    Array.from(side.children).forEach(el=>{
      if(el!==enter && el.matches('button') && !el.dataset.key && !(el.textContent||'').trim())el.remove();
    });
    side.style.display='grid';
    side.style.gridTemplateRows='repeat(5,minmax(0,1fr))';
    return true;
  };
  if(!arrange()){
    const observer=new MutationObserver(()=>{if(arrange())observer.disconnect();});
    observer.observe(document.documentElement,{childList:true,subtree:true});
    setTimeout(()=>observer.disconnect(),8000);
  }
})();
"""
script_close='</script>'
if s.count(script_close)!=1: raise SystemExit('Expected one application script block')
s=s.replace(script_close,layout_js+'\n'+script_close,1)
html.write_text(s,encoding='utf-8')
java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
j=re.sub(r',?\\s*OPEN_XLSX\\s*=\\s*\\d+','',j)
if 'OPEN_XLSX' in j: raise SystemExit('Excel import request code remains in Java')
j=j.replace('private String pendingExport = "";','private byte[] pendingExportBytes;')
bridge_start=j.find('        @JavascriptInterface public void exportXlsx(String json)')
bridge_end=j.find('        }); }',bridge_start)
if bridge_start<0 or bridge_end<0: raise SystemExit('Native export bridge boundaries missing')
bridge_end+=len('        }); }')
new_bridge="\n".join(["        @JavascriptInterface public void exportXlsx(String json) { runOnUiThread(() -> {","            try {","                if(json==null||json.trim().isEmpty())throw new IOException(\"Нет данных для экспорта\");","                ByteArrayOutputStream workbook=new ByteArrayOutputStream();","                writeXlsx(new JSONObject(json),workbook);","                pendingExportBytes=workbook.toByteArray();","                if(pendingExportBytes.length<100)throw new IOException(\"Сформированный файл Excel пустой\");","                Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE);","                i.setType(\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\");","                i.putExtra(Intent.EXTRA_TITLE,\"Ведомость_поперечников.xlsx\"); startActivityForResult(i,CREATE_XLSX);","            } catch(Exception e) { pendingExportBytes=null; String msg=\"Ошибка Excel: \"+e.getMessage(); runJs(\"if(window.onExcelExported)window.onExcelExported(false,\"+JSONObject.quote(msg)+\");\"); }","        }); }"])
j=j[:bridge_start]+new_bridge+j[bridge_end:]
old='''        @JavascriptInterface public void importXlsx() { runOnUiThread(() -> {
            Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"); startActivityForResult(i,OPEN_XLSX);
        }); }
'''
if j.count(old)!=1: raise SystemExit('Native import bridge marker missing')
j=j.replace(old,'')
old='''            else if(requestCode==OPEN_XLSX){try(InputStream in=getContentResolver().openInputStream(uri)){JSONObject result=readXlsx(in);runJs("window.onXlsxImported("+JSONObject.quote(result.toString())+");");}}
        } catch(Exception e){String msg="Ошибка Excel: "+e.getMessage();if(requestCode==OPEN_XLSX)runJs("if(window.onXlsxImportError)window.onXlsxImportError("+JSONObject.quote(msg)+");");else runJs("if(window.onExcelExported)window.onExcelExported(false,"+JSONObject.quote(msg)+");");}
'''
new='''        } catch(Exception e){String msg="Ошибка Excel: "+e.getMessage();runJs("if(window.onExcelExported)window.onExcelExported(false,"+JSONObject.quote(msg)+");");}
'''
if j.count(old)!=1: raise SystemExit('Native import result block marker missing')
j=j.replace(old,new)
start=j.find('    private JSONObject readXlsx(InputStream input)throws Exception{')
end=j.find('    private static Document parse(byte[] bytes)throws Exception{',start)
if start<0 or end<0: raise SystemExit('Native XLSX import parser boundaries missing')
parse_end=j.find('\n',end)
if parse_end<0: raise SystemExit('XML parse helper line missing')
parse_line=j[end:parse_end+1]
j=j[:start]+parse_line+j[parse_end+1:]
j=j.replace('import org.json.JSONException;\n','')
j=j.replace('super.onActivityResult(requestCode,resultCode,data); if(resultCode!=RESULT_OK||data==null||data.getData()==null)return;', 'super.onActivityResult(requestCode,resultCode,data); if(requestCode==CREATE_XLSX&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingExportBytes=null;return;} if(resultCode!=RESULT_OK||data==null||data.getData()==null)return;')
j=j.replace('JSONArray headers=data.getJSONArray("headers"),rows=data.getJSONArray("rows");\n        int cols=headers.length(),dataCount=rows.length(),totalRow=dataCount+2;', 'JSONArray headers=data.getJSONArray("headers"),rows=data.getJSONArray("rows");\n        int cols=headers.length(),dataCount=rows.length(),totalRow=dataCount+2;\n        if(cols==0||dataCount==0)throw new IOException("Таблица не содержит столбцов или строк для экспорта");')
j=j.replace("    private static int colIndex(String ref){int n=0;for(int i=0;i<ref.length()&&Character.isLetter(ref.charAt(i));i++)n=n*26+(Character.toUpperCase(ref.charAt(i))-'A'+1);return n;}\n","")
old="if(requestCode==CREATE_XLSX){try(OutputStream out=getContentResolver().openOutputStream(uri)){writeXlsx(new JSONObject(pendingExport),out);} pendingExport=\"\"; runJs(\"if(window.onExcelExported)window.onExcelExported(true,'Файл Excel сохранён.');\");}"
new="if(requestCode==CREATE_XLSX){byte[] bytes=pendingExportBytes;pendingExportBytes=null;if(bytes==null||bytes.length<100)throw new IOException(\"Нет подготовленного файла Excel\");try(OutputStream out=getContentResolver().openOutputStream(uri,\"wt\")){if(out==null)throw new IOException(\"Не удалось открыть файл для записи\");out.write(bytes);out.flush();}runJs(\"if(window.onExcelExported)window.onExcelExported(true,'Файл Excel сохранён.');\");}"
if j.count(old)!=1: raise SystemExit('SAF output write block marker missing')
j=j.replace(old,new)
old='''for(int m=0;m<16;m++){b.append("<border>");b.append((m&1)!=0?"<top style=\\"thick\\"><color auto=\\"1\\"/></top>":"<top style=\\"thin\\"><color auto=\\"1\\"/></top>");b.append((m&2)!=0?"<bottom style=\\"thick\\"><color auto=\\"1\\"/></bottom>":"<bottom style=\\"thin\\"><color auto=\\"1\\"/></bottom>");b.append((m&4)!=0?"<left style=\\"thick\\"><color auto=\\"1\\"/></left>":"<left style=\\"thin\\"><color auto=\\"1\\"/></left>");b.append((m&8)!=0?"<right style=\\"thick\\"><color auto=\\"1\\"/></right>":"<right style=\\"thin\\"><color auto=\\"1\\"/></right>");b.append("<diagonal/></border>");}'''
new='''for(int m=0;m<16;m++){b.append("<border>");b.append((m&4)!=0?"<left style=\\"thick\\"><color auto=\\"1\\"/></left>":"<left style=\\"thin\\"><color auto=\\"1\\"/></left>");b.append((m&8)!=0?"<right style=\\"thick\\"><color auto=\\"1\\"/></right>":"<right style=\\"thin\\"><color auto=\\"1\\"/></right>");b.append((m&1)!=0?"<top style=\\"thick\\"><color auto=\\"1\\"/></top>":"<top style=\\"thin\\"><color auto=\\"1\\"/></top>");b.append((m&2)!=0?"<bottom style=\\"thick\\"><color auto=\\"1\\"/></bottom>":"<bottom style=\\"thin\\"><color auto=\\"1\\"/></bottom>");b.append("<diagonal/></border>");}'''
if j.count(old)!=1: raise SystemExit('XLSX border order marker missing')
j=j.replace(old,new)
j=j.replace('if((c>=13&&c<=15)||c==17)totals[c]+=((Number)v).doubleValue();','if(c==cols-1)totals[c]+=((Number)v).doubleValue();')
j=j.replace('else if(c>=13&&c<=17&&c!=16)sheet.append("<c r=\\"").append(ref).append("\\" s=\\"").append(st).append("\\"><v>").append(totals[c]).append("</v></c>");','else if(c==cols-1)sheet.append("<c r=\\"").append(ref).append("\\" s=\\"").append(st).append("\\"><v>").append(totals[c]).append("</v></c>");')
java.write_text(j,encoding='utf-8')

gradle=root/'app/build.gradle'
g=gradle.read_text(encoding='utf-8')
if g.count('versionCode 249')!=1 or g.count('versionName "2.7.6"')!=1: raise SystemExit('Gradle 2.7.6 version markers missing')
g=g.replace('versionCode 249','versionCode 251',1).replace('versionName "2.7.6"','versionName "2.7.8"',1)
gradle.write_text(g,encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js'
w=sw.read_text(encoding='utf-8')
if w.count('poperechnik-v32')!=1: raise SystemExit('Service worker cache marker missing')
sw.write_text(w.replace('poperechnik-v32','poperechnik-v34',1),encoding='utf-8')
print('Poperechnik 2.7.8 patch applied')
