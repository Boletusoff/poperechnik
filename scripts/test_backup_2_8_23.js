const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync(process.argv[2] || 'app/src/main/assets/www/index.html', 'utf8');
const start = html.indexOf('// Full application backup.');
const end = html.indexOf(" $('backupExport').addEventListener", start);
const end2 = html.indexOf("$('backupExport').addEventListener", start);
if (start < 0 || end2 < 0) throw new Error('Backup implementation markers are missing');
const source = html.slice(start, end2) + '\nthis.backupApi={createBackup,validateBackup,restoreBackupTransaction,BACKUP_KEYS};';
const original = {
 'poperechnik.sheet.v3':JSON.stringify({columns:[{id:'pk'}],rows:[{pk:'ПК0+00'}],manualVisibleRows:1,version:'2.8.23'}),
 'poperechnik.formatting.v1':JSON.stringify({headerColor:'#ffffff',rowNumberColor:'#eeeeee',cells:{}}),
 'poperechnik.context.mode.v1':'icons',
 'poperechnik.math.memory.v1':'12.5',
 'poperechnik.toolbar.pinned.v1':'1'
};
function makeContext(store,failOnce=false){
 let shouldFail=failOnce;
 const localStorage={
  getItem:key=>Object.prototype.hasOwnProperty.call(store,key)?store[key]:null,
  setItem:(key,value)=>{if(shouldFail&&key==='poperechnik.formatting.v1'){shouldFail=false;throw new Error('simulated quota error');}store[key]=String(value);},
  removeItem:key=>{delete store[key];}
 };
 const formatting=JSON.parse(original['poperechnik.formatting.v1']);
 const context={localStorage,formatting,commitPendingEdit(){},save(){return true;},saveFormatting(){localStorage.setItem('poperechnik.formatting.v1',JSON.stringify(formatting));},toast(){},$:()=>({addEventListener(){}}),window:{},Date,JSON,Number,Object,Array,Error,Math,setTimeout(){}};
 vm.createContext(context);vm.runInContext(source,context);return context;
}
const store={...original},ctx=makeContext(store),backup=ctx.backupApi.createBackup(),parsed=ctx.backupApi.validateBackup(backup);
if(ctx.backupApi.BACKUP_KEYS.length!==6)throw new Error('Expected five live keys plus the optional legacy table key');
if(parsed.data['poperechnik.sheet.v3']!==original['poperechnik.sheet.v3'])throw new Error('Main table was not included');
if(parsed.data['poperechnik.sheet.v2']!==null)throw new Error('Missing legacy key was not represented explicitly');
store['poperechnik.context.mode.v1']='full';store['poperechnik.math.memory.v1']='99';store['poperechnik.sheet.v2']='stale';
ctx.backupApi.restoreBackupTransaction(parsed);
if(store['poperechnik.context.mode.v1']!=='icons'||store['poperechnik.math.memory.v1']!=='12.5'||Object.prototype.hasOwnProperty.call(store,'poperechnik.sheet.v2'))throw new Error('Successful restore did not restore all keys');
for(const bad of ['{',JSON.stringify({...parsed,schemaVersion:99}),JSON.stringify({...parsed,data:{...parsed.data,'unknown.key':'x'}}),JSON.stringify({...parsed,data:{...parsed.data,'poperechnik.toolbar.pinned.v1':undefined}})]){
 let rejected=false;try{ctx.backupApi.validateBackup(bad);}catch(_){rejected=true;}if(!rejected)throw new Error('Invalid backup was accepted');
}
const rollbackStore={...original},rollbackCtx=makeContext(rollbackStore,true);let rolledBack=false;
try{rollbackCtx.backupApi.restoreBackupTransaction(parsed);}catch(_){rolledBack=true;}
if(!rolledBack)throw new Error('Simulated storage failure was not reported');
for(const key of Object.keys(original))if(rollbackStore[key]!==original[key])throw new Error('Rollback did not restore '+key);
console.log('PASS: backup creation, schema validation, full restore, legacy cleanup, invalid-file rejection, rollback after storage failure');