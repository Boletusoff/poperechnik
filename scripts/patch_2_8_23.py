from pathlib import Path
import sys
root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
jp=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
gp=root/'app/build.gradle'
s=hp.read_text(encoding='utf-8')
j=jp.read_text(encoding='utf-8')
g=gp.read_text(encoding='utf-8')
assert "STORE='poperechnik.sheet.v3', VERSION='2.8.21'" in s
s=s.replace("STORE='poperechnik.sheet.v3', VERSION='2.8.21'", "STORE='poperechnik.sheet.v3', VERSION='2.8.23'", 1)
anchor='<button class="tool export-tool" id="exportPdf" title="Экспорт в PDF">PDF</button>'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'<button class="tool export-tool" id="backupExport" title="Создать полную резервную копию">Копия</button><button class="tool export-tool" id="backupImport" title="Восстановить данные из резервной копии">Восстановить</button>',1)
anchor="$('exportPdf').addEventListener('click',exportPdf);"
assert s.count(anchor)==1
backup_js=r'''// Full application backup. Values remain in their native localStorage representation.
const BACKUP_SCHEMA=1;
const BACKUP_KEYS=['poperechnik.sheet.v3','poperechnik.formatting.v1','poperechnik.context.mode.v1','poperechnik.math.memory.v1','poperechnik.toolbar.pinned.v1','poperechnik.sheet.v2'];
function createBackup(){
 try{
  commitPendingEdit();
  if(!save())throw new Error('Не удалось сохранить текущую таблицу. Резервная копия не создана.');
  saveFormatting();
  if(localStorage.getItem('poperechnik.formatting.v1')!==JSON.stringify(formatting))throw new Error('Не удалось сохранить пользовательское форматирование. Резервная копия не создана.');
  const data={};
  for(const key of BACKUP_KEYS)data[key]=localStorage.getItem(key);
  return JSON.stringify({format:'poperechnik-backup',schemaVersion:BACKUP_SCHEMA,appVersion:'2.8.23',createdAt:new Date().toISOString(),data});
 }catch(e){toast(e?.message||'Не удалось подготовить резервную копию.');return null;}
}
function validateBackup(raw){
 if(typeof raw!=='string'||raw.length>16*1024*1024)throw new Error('Файл пустой или превышает допустимый размер 16 МБ.');
 const b=JSON.parse(raw);
 if(!b||b.format!=='poperechnik-backup'||b.schemaVersion!==BACKUP_SCHEMA||!b.data||typeof b.data!=='object'||Array.isArray(b.data))throw new Error('Неизвестный формат или версия резервной копии.');
 for(const key of Object.keys(b.data))if(!BACKUP_KEYS.includes(key))throw new Error('В копии обнаружен неизвестный раздел данных.');
 for(const key of BACKUP_KEYS){if(!Object.prototype.hasOwnProperty.call(b.data,key))throw new Error('В резервной копии отсутствует раздел '+key+'.');if(b.data[key]!==null&&typeof b.data[key]!=='string')throw new Error('Раздел '+key+' имеет неверный тип данных.');}
 const main=b.data['poperechnik.sheet.v3'];
 if(typeof main!=='string')throw new Error('В резервной копии нет основной таблицы.');
 const sheet=JSON.parse(main);
 if(!sheet||!Array.isArray(sheet.columns)||!sheet.columns.length||!Array.isArray(sheet.rows))throw new Error('Основная таблица повреждена или имеет неверную структуру.');
 const fmt=b.data['poperechnik.formatting.v1'];
 if(fmt!==null){const f=JSON.parse(fmt);if(!f||typeof f!=='object'||Array.isArray(f))throw new Error('Раздел форматирования повреждён.');}
 const mode=b.data['poperechnik.context.mode.v1'];if(mode!==null&&mode!=='icons'&&mode!=='full')throw new Error('Недопустимый режим контекстного меню.');
 const memory=b.data['poperechnik.math.memory.v1'];if(memory!==null&&!Number.isFinite(Number(memory)))throw new Error('Память калькулятора содержит неверное значение.');
 const pinned=b.data['poperechnik.toolbar.pinned.v1'];if(pinned!==null&&pinned!=='0'&&pinned!=='1')throw new Error('Настройка панели инструментов повреждена.');
 const legacy=b.data['poperechnik.sheet.v2'];if(legacy!==null){const old=JSON.parse(legacy);if(!old||!Array.isArray(old.rows))throw new Error('Старые данные таблицы повреждены.');}
 return b;
}
function restoreBackupTransaction(b){
 const previous={};for(const key of BACKUP_KEYS)previous[key]=localStorage.getItem(key);
 try{
  for(const key of BACKUP_KEYS){const value=b.data[key];if(value===null)localStorage.removeItem(key);else localStorage.setItem(key,value);}
  for(const key of BACKUP_KEYS)if(localStorage.getItem(key)!==b.data[key])throw new Error('Проверка записи не пройдена: '+key);
 }catch(e){
  for(const key of BACKUP_KEYS){try{localStorage.removeItem(key);}catch(_){}}
  for(const key of BACKUP_KEYS){try{if(previous[key]!==null)localStorage.setItem(key,previous[key]);}catch(_){}}
  throw new Error('Не удалось восстановить копию. Прежние данные возвращены. '+(e?.message||''));
 }
}
$('backupExport').addEventListener('click',()=>{const json=createBackup();if(!json)return;if(!window.AndroidFiles||typeof AndroidFiles.exportBackup!=='function'){toast('Системное сохранение резервной копии недоступно.');return;}toast('Выбери место для сохранения резервной копии.');AndroidFiles.exportBackup(json);});
$('backupImport').addEventListener('click',()=>{if(!window.AndroidFiles||typeof AndroidFiles.importBackup!=='function'){toast('Системное восстановление резервной копии недоступно.');return;}toast('Выбери ранее сохранённый файл резервной копии.');AndroidFiles.importBackup();});
window.onBackupFileRead=raw=>{
 try{
  const b=validateBackup(raw);
  const when=b.createdAt?new Date(b.createdAt).toLocaleString('ru-RU'):'дата неизвестна';
  showModal('<h3>Восстановление резервной копии</h3><p>Файл создан: '+esc(when)+'.</p><p>Текущие данные таблицы и настройки будут заменены содержимым файла. Перед продолжением убедись, что текущие данные сохранены отдельно.</p><div class="modal-actions"><button class="tool" data-cancel>Отмена</button><button class="tool primary" id="confirmBackupRestore">Восстановить</button></div>');
  $('confirmBackupRestore').onclick=()=>{try{restoreBackupTransaction(b);closeModal();toast('Данные восстановлены. Приложение перезапустит экран.');setTimeout(()=>window.location.reload(),700);}catch(e){closeModal();toast('Резервная копия не восстановлена: '+(e?.message||'ошибка записи'));}};
 }catch(e){toast('Резервная копия не восстановлена: '+(e?.message||'ошибка проверки файла'));}
};
window.onBackupFileError=message=>toast(message||'Не удалось прочитать файл резервной копии.');
window.onBackupExported=(ok,message)=>toast(ok?'Резервная копия сохранена.':(message||'Не удалось сохранить резервную копию.'));'''
s=s.replace(anchor,backup_js,1)
assert 'private static final int CREATE_PDF = 4102;' in j
j=j.replace('private static final int CREATE_PDF = 4102;','private static final int CREATE_PDF = 4102;\n    private static final int CREATE_BACKUP = 4103;\n    private static final int OPEN_BACKUP = 4104;',1)
anchor='''    }
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {'''
assert j.count(anchor)==1
methods='''        @JavascriptInterface public void exportBackup(String json) { runOnUiThread(() -> {
            try {
                if(json==null||json.trim().isEmpty())throw new IOException("Нет данных резервной копии");
                if(json.getBytes(StandardCharsets.UTF_8).length>16*1024*1024)throw new IOException("Резервная копия превышает 16 МБ");
                JSONObject backup=new JSONObject(json);
                if(!"poperechnik-backup".equals(backup.optString("format"))||backup.optInt("schemaVersion",-1)!=1||!backup.has("data"))throw new IOException("Неверный формат резервной копии");
                pendingBackupJson=json;
                Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("application/json"); i.putExtra(Intent.EXTRA_TITLE,"Поперечник_резервная_копия.json");
                startActivityForResult(i,CREATE_BACKUP);
            } catch(Exception e) { pendingBackupJson=null; runJs("if(window.onBackupExported)window.onBackupExported(false,"+JSONObject.quote("Ошибка резервной копии: "+(e.getMessage()==null?"не удалось подготовить файл":e.getMessage()))+");"); }
        }); }
        @JavascriptInterface public void importBackup() { runOnUiThread(() -> {
            try {
                Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("application/json"); i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                startActivityForResult(i,OPEN_BACKUP);
            } catch(Exception e) { runJs("if(window.onBackupFileError)window.onBackupFileError("+JSONObject.quote("Не удалось открыть выбор файла: "+e.getMessage())+");"); }
        }); }
    }
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {'''
j=j.replace(anchor,methods,1)
assert 'private byte[] pendingPdfBytes;' in j
j=j.replace('private byte[] pendingPdfBytes;','private byte[] pendingPdfBytes;\n    private String pendingBackupJson;',1)
anchor='''    if(requestCode==CREATE_PDF&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingPdfBytes=null;runJs("if(window.onPdfExported)window.onPdfExported(false,'Сохранение отменено.');");return;}
    if(resultCode!=RESULT_OK||data==null||data.getData()==null)return;'''
replacement='''    if(requestCode==CREATE_PDF&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingPdfBytes=null;runJs("if(window.onPdfExported)window.onPdfExported(false,'Сохранение отменено.');");return;}
    if(requestCode==CREATE_BACKUP&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingBackupJson=null;runJs("if(window.onBackupExported)window.onBackupExported(false,'Сохранение отменено.');");return;}
    if(requestCode==OPEN_BACKUP&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){runJs("if(window.onBackupFileError)window.onBackupFileError('Выбор файла отменён.');");return;}
    if(resultCode!=RESULT_OK||data==null||data.getData()==null)return;'''
assert j.count(anchor)==1
j=j.replace(anchor,replacement,1)
anchor='''        else if(requestCode==CREATE_PDF){byte[] bytes=pendingPdfBytes;pendingPdfBytes=null;if(bytes==null||bytes.length<100)throw new IOException("Нет подготовленного PDF");try(OutputStream out=getContentResolver().openOutputStream(uri)){if(out==null)throw new IOException("Не удалось открыть файл для записи");out.write(bytes);out.flush();}runJs("if(window.onPdfExported)window.onPdfExported(true,'PDF-файл сохранён.');");}
    } catch(Exception e){String msg=e.getMessage()==null?"Неизвестная ошибка":e.getMessage();if(requestCode==CREATE_PDF)runJs("if(window.onPdfExported)window.onPdfExported(false,"+JSONObject.quote("Ошибка PDF: "+msg)+");");else runJs("if(window.onExcelExported)window.onExcelExported(false,"+JSONObject.quote("Ошибка Excel: "+msg)+");");}'''
replacement='''        else if(requestCode==CREATE_PDF){byte[] bytes=pendingPdfBytes;pendingPdfBytes=null;if(bytes==null||bytes.length<100)throw new IOException("Нет подготовленного PDF");try(OutputStream out=getContentResolver().openOutputStream(uri)){if(out==null)throw new IOException("Не удалось открыть файл для записи");out.write(bytes);out.flush();}runJs("if(window.onPdfExported)window.onPdfExported(true,'PDF-файл сохранён.');");}
        else if(requestCode==CREATE_BACKUP){String json=pendingBackupJson;pendingBackupJson=null;if(json==null||json.isEmpty())throw new IOException("Нет подготовленных данных копии");try(OutputStream out=getContentResolver().openOutputStream(uri)){if(out==null)throw new IOException("Не удалось открыть файл для записи");out.write(json.getBytes(StandardCharsets.UTF_8));out.flush();}runJs("if(window.onBackupExported)window.onBackupExported(true,'Резервная копия сохранена.');");}
        else if(requestCode==OPEN_BACKUP){StringBuilder content=new StringBuilder();try(InputStream in=getContentResolver().openInputStream(uri)){if(in==null)throw new IOException("Не удалось открыть выбранный файл");ByteArrayOutputStream bytes=new ByteArrayOutputStream();byte[] buffer=new byte[8192];int n;while((n=in.read(buffer))!=-1){if(bytes.size()+n>16*1024*1024)throw new IOException("Файл превышает допустимый размер 16 МБ");bytes.write(buffer,0,n);}content.append(new String(bytes.toByteArray(),StandardCharsets.UTF_8));}runJs("if(window.onBackupFileRead)window.onBackupFileRead("+JSONObject.quote(content.toString())+");");}
    } catch(Exception e){String msg=e.getMessage()==null?"Неизвестная ошибка":e.getMessage();if(requestCode==CREATE_PDF)runJs("if(window.onPdfExported)window.onPdfExported(false,"+JSONObject.quote("Ошибка PDF: "+msg)+");");else if(requestCode==CREATE_BACKUP)runJs("if(window.onBackupExported)window.onBackupExported(false,"+JSONObject.quote("Ошибка резервной копии: "+msg)+");");else if(requestCode==OPEN_BACKUP)runJs("if(window.onBackupFileError)window.onBackupFileError("+JSONObject.quote("Не удалось прочитать резервную копию: "+msg)+");");else runJs("if(window.onExcelExported)window.onExcelExported(false,"+JSONObject.quote("Ошибка Excel: "+msg)+");");}'''
assert j.count(anchor)==1
j=j.replace(anchor,replacement,1)
assert 'versionCode 276' in g and 'versionName "2.8.22"' in g
g=g.replace('versionCode 276','versionCode 277',1).replace('versionName "2.8.22"','versionName "2.8.23"',1)
hp.write_text(s,encoding='utf-8')
jp.write_text(j,encoding='utf-8')
gp.write_text(g,encoding='utf-8')
print('Applied Poperechnik 2.8.23 backup/restore patch')
