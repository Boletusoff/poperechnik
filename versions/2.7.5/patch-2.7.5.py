#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
def rep(old,new,label):
    global s
    if old not in s: raise SystemExit('Missing expected source: '+label)
    s=s.replace(old,new,1)
rep("VERSION='2.7.4'","VERSION='2.7.5'","version")
rep("history:[],future:[],savedAt:0};","history:[],future:[],savedAt:0,manualVisibleRows:0};","state")
rep("function dataSnapshot(){return JSON.stringify({columns:state.columns,rows:state.rows,formatting});}","function dataSnapshot(){return JSON.stringify({columns:state.columns,rows:state.rows,formatting,manualVisibleRows:state.manualVisibleRows||0});}","history snapshot")
rep("localStorage.setItem(STORE,JSON.stringify({columns:state.columns,rows:state.rows,version:VERSION}))","localStorage.setItem(STORE,JSON.stringify({columns:state.columns,rows:state.rows,manualVisibleRows:state.manualVisibleRows||0,version:VERSION}))","save")
rep("if(x&&Array.isArray(x.rows)){if(Array.isArray(x.columns)","if(x&&Array.isArray(x.rows)){state.manualVisibleRows=Math.max(0,Math.min(x.rows.length,Number(x.manualVisibleRows)||0));if(Array.isArray(x.columns)","load")
rep("Math.max(1,lastDataRow+2,state.active.r+1)","Math.max(1,lastDataRow+2,state.active.r+1,state.manualVisibleRows||0)","visible row count")
rep("const fresh=Array.from({length:count},()=>({}));state.rows.splice(at,0,...fresh);refreshFormulaRows();render();save();closeModal();setActive(at,state.active.c,true);","const fresh=Array.from({length:count},()=>({}));state.rows.splice(at,0,...fresh);state.manualVisibleRows=(state.manualVisibleRows||0)>=at?Math.min(state.rows.length,(state.manualVisibleRows||0)+count):at+count;refreshFormulaRows();render();save();closeModal();setActive(at,state.active.c,true);","add rows")
rep("const count=last-first+1;snapshot();for(let r=last;r>=first;r--){shiftFormattingRows(r,-1,1);state.rows.splice(r,1);}","const count=last-first+1;snapshot();if((state.manualVisibleRows||0)>first)state.manualVisibleRows=Math.max(first,state.manualVisibleRows-count);for(let r=last;r>=first;r--){shiftFormattingRows(r,-1,1);state.rows.splice(r,1);}","delete rows")
rep("state.columns=x.columns;state.rows=x.rows;if(x.formatting)formatting=x.formatting;saveFormatting();render();save();toast('Действие отменено.');","state.columns=x.columns;state.rows=x.rows;state.manualVisibleRows=x.manualVisibleRows||0;if(x.formatting)formatting=x.formatting;saveFormatting();render();save();toast('Действие отменено.');","undo")
rep("state.columns=x.columns;state.rows=x.rows;if(x.formatting)formatting=x.formatting;saveFormatting();render();save();toast('Действие повторено.');","state.columns=x.columns;state.rows=x.rows;state.manualVisibleRows=x.manualVisibleRows||0;if(x.formatting)formatting=x.formatting;saveFormatting();render();save();toast('Действие повторено.');","redo")
old="function exportExcel(){save();if(!window.AndroidFiles||!AndroidFiles.exportXlsx){toast('Экспорт Excel доступен в установленной версии приложения.');return;}const headers=state.columns.map(c=>c.name),rows=state.rows.map(row=>state.columns.map(c=>{const v=row[c.id]??'';if(v===''||String(v).startsWith('='))return v;const n=parseNum(v);return Number.isFinite(n)?n:String(v);}));AndroidFiles.exportXlsx(JSON.stringify({headers,rows}));}"
new="function exportExcel(){save();if(!window.AndroidFiles||!AndroidFiles.exportXlsx){toast('Экспорт Excel доступен в установленной версии приложения.');return;}const headers=state.columns.map(c=>c.name),rows=state.rows.map((row,r)=>state.columns.map((c,ci)=>{const raw=row[c.id]??'';if(raw==='')return '';if(c.computed||String(raw).startsWith('=')){const shown=displayCellValue(r,ci,raw);if(shown===''||shown==='#ОШИБКА')return '';const n=parseNum(shown);return Number.isFinite(n)?n:String(shown);}if(c.type==='station')return String(displayCellValue(r,ci,raw));const n=parseNum(raw);return Number.isFinite(n)?n:String(raw);}));AndroidFiles.exportXlsx(JSON.stringify({headers,rows}));}"
rep(old,new,"Excel values")
rep('id="saveNow" aria-label="Сохранить книгу Excel">💾</button>','id="saveNow" aria-label="Сохранить книгу Excel"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M4 3h13l3 3v15H4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8 3v6h8V3M8 21v-7h8v7" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>',"save icon")
rep('title="Закрепить панель">📌</button>','title="Закрепить панель"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M8 3h8l-1 6 3 3v2H6v-2l3-3zM12 14v7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>',"pin icon")
css="""
/* 2.7.5: consistent full-width context-menu items and visible touch feedback. */
.context:not(.icons-only){box-sizing:border-box;}
#contextMenu:not(.icons-only){width:190px!important;min-width:190px!important;max-width:190px!important;}
#rowContextMenu:not(.icons-only){width:174px!important;min-width:174px!important;max-width:174px!important;}
.context:not(.icons-only) .context-grid{width:100%!important;align-items:stretch!important;}
.context:not(.icons-only) button{width:100%!important;min-width:100%!important;max-width:100%!important;justify-content:center!important;text-align:center!important;gap:7px!important;}
button:not(:disabled),[role=button]{-webkit-tap-highlight-color:transparent;}
button:not(:disabled):active,[role=button]:active{transform:translateY(2px) scale(.97)!important;filter:brightness(.82)!important;box-shadow:inset 0 2px 6px #0005,0 0 0 2px #315d78!important;transition:transform .04s,filter .04s,box-shadow .04s!important;}
"""
rep("</style>",css+"</style>","styles")
html.write_text(s,encoding='utf-8')
gradle=root/'app/build.gradle';g=gradle.read_text(encoding='utf-8')
if 'versionCode 247' not in g or 'versionName "2.7.4"' not in g: raise SystemExit('Gradle version marker missing')
gradle.write_text(g.replace('versionCode 247','versionCode 248',1).replace('versionName "2.7.4"','versionName "2.7.5"',1),encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js';w=sw.read_text(encoding='utf-8')
if 'poperechnik-v30' not in w: raise SystemExit('Service worker marker missing')
sw.write_text(w.replace('poperechnik-v30','poperechnik-v31',1),encoding='utf-8')
java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
start=j.index('    private void writeXlsx(JSONObject data,OutputStream output)throws Exception{')
end=j.index('    private static void cellText(',start)
method=r'''    private void writeXlsx(JSONObject data,OutputStream output)throws Exception{
        JSONArray headers=data.getJSONArray("headers"),rows=data.getJSONArray("rows");
        int cols=headers.length(),dataCount=rows.length(),totalRow=dataCount+2;
        StringBuilder sheet=new StringBuilder("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?><worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><sheetViews><sheetView workbookViewId=\"0\"><pane ySplit=\"1\" topLeftCell=\"A2\" activePane=\"bottomLeft\" state=\"frozen\"/></sheetView></sheetViews><sheetFormatPr defaultRowHeight=\"20\"/><cols>");
        for(int c=0;c<cols;c++){String h=headers.optString(c,"");double width=Math.max(12,Math.min(34,h.length()+3));sheet.append("<col min=\"").append(c+1).append("\" max=\"").append(c+1).append("\" width=\"").append(width).append("\" customWidth=\"1\"/>");}
        sheet.append("</cols><sheetData><row r=\"1\" ht=\"32\" customHeight=\"1\">");
        for(int c=0;c<cols;c++)cellTextStyled(sheet,col(c+1)+"1",headers.optString(c),styleId(true,edgeMask(0,c,0,cols)));
        sheet.append("</row>");double[] totals=new double[cols];
        for(int r=0;r<dataCount;r++){JSONArray row=rows.optJSONArray(r);if(row==null)row=new JSONArray();int rn=r+2;sheet.append("<row r=\"").append(rn).append("\">");
            for(int c=0;c<cols;c++){Object v=row.opt(c);int st=styleId(false,edgeMask(r+1,c,dataCount+1,cols));String ref=col(c+1)+rn;
                if(v==null||v==JSONObject.NULL||String.valueOf(v).isEmpty()){sheet.append("<c r=\"").append(ref).append("\" s=\"").append(st).append("\"/>");continue;}
                if(v instanceof Number){sheet.append("<c r=\"").append(ref).append("\" s=\"").append(st).append("\"><v>").append(v).append("</v></c>");if((c>=13&&c<=15)||c==17)totals[c]+=((Number)v).doubleValue();}
                else cellTextStyled(sheet,ref,String.valueOf(v),st);}
            sheet.append("</row>");}
        sheet.append("<row r=\"").append(totalRow).append("\">");
        for(int c=0;c<cols;c++){int st=styleId(true,edgeMask(dataCount+1,c,dataCount+1,cols));String ref=col(c+1)+totalRow;
            if(c==0)cellTextStyled(sheet,ref,"ИТОГО",st);
            else if(c>=13&&c<=17&&c!=16)sheet.append("<c r=\"").append(ref).append("\" s=\"").append(st).append("\"><v>").append(totals[c]).append("</v></c>");
            else sheet.append("<c r=\"").append(ref).append("\" s=\"").append(st).append("\"/>");}
        sheet.append("</row>");
        JSONArray intervals=data.optJSONArray("thicknessIntervals");
        if(intervals!=null&&intervals.length()>0){int base=rows.length()+4;sheet.append("<row r=\"").append(base).append("\">");cellText(sheet,"A"+base,"НАЗНАЧЕНИЯ ТОЛЩИНЫ ДОРОЖНОЙ ОДЕЖДЫ");sheet.append("</row>");
            int head=base+1;sheet.append("<row r=\"").append(head).append("\">");cellText(sheet,"A"+head,"Область применения");cellText(sheet,"B"+head,"Начальный пикетаж");cellText(sheet,"C"+head,"Конечный пикетаж");cellText(sheet,"D"+head,"Толщина, м");sheet.append("</row>");
            for(int i=0;i<intervals.length();i++){JSONObject item=intervals.optJSONObject(i);if(item==null)continue;int rn=head+i+1;sheet.append("<row r=\"").append(rn).append("\">");cellText(sheet,"A"+rn,"all".equals(item.optString("scope"))?"Весь участок":"Интервал");cellText(sheet,"B"+rn,item.optString("from",""));cellText(sheet,"C"+rn,item.optString("to",""));if(item.has("value"))sheet.append("<c r=\"D").append(rn).append("\"><v>").append(item.optDouble("value")).append("</v></c>");sheet.append("</row>");}}
        sheet.append("</sheetData></worksheet>");ZipOutputStream z=new ZipOutputStream(output);
        put(z,"[Content_Types].xml","<?xml version=\"1.0\" encoding=\"UTF-8\"?><Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/><Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/><Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/><Override PartName=\"/xl/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml\"/></Types>");
        put(z,"_rels/.rels","<?xml version=\"1.0\" encoding=\"UTF-8\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"xl/workbook.xml\"/></Relationships>");
        put(z,"xl/workbook.xml","<?xml version=\"1.0\" encoding=\"UTF-8\"?><workbook xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\"><sheets><sheet name=\"Ведомость\" sheetId=\"1\" r:id=\"rId1\"/></sheets></workbook>");
        put(z,"xl/_rels/workbook.xml.rels","<?xml version=\"1.0\" encoding=\"UTF-8\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet1.xml\"/><Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/></Relationships>");
        put(z,"xl/styles.xml",xlsxStyles());put(z,"xl/worksheets/sheet1.xml",sheet.toString());z.finish();z.flush();
    }
    private static int edgeMask(int row,int col,int lastRow,int lastCol){return (row==0?1:0)|(row==lastRow?2:0)|(col==0?4:0)|(col==lastCol-1?8:0);}
    private static int styleId(boolean bold,int border){return 1+(bold?16:0)+border;}
    private static String xlsxStyles(){StringBuilder b=new StringBuilder("<?xml version=\"1.0\" encoding=\"UTF-8\"?><styleSheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><fonts count=\"2\"><font><sz val=\"11\"/><name val=\"Arial\"/></font><font><b/><sz val=\"11\"/><name val=\"Arial\"/></font></fonts><fills count=\"2\"><fill><patternFill patternType=\"none\"/></fill><fill><patternFill patternType=\"gray125\"/></fill></fills><borders count=\"16\">");
        for(int m=0;m<16;m++){b.append("<border>");b.append((m&1)!=0?"<top style=\"thick\"><color auto=\"1\"/></top>":"<top style=\"thin\"><color auto=\"1\"/></top>");b.append((m&2)!=0?"<bottom style=\"thick\"><color auto=\"1\"/></bottom>":"<bottom style=\"thin\"><color auto=\"1\"/></bottom>");b.append((m&4)!=0?"<left style=\"thick\"><color auto=\"1\"/></left>":"<left style=\"thin\"><color auto=\"1\"/></left>");b.append((m&8)!=0?"<right style=\"thick\"><color auto=\"1\"/></right>":"<right style=\"thin\"><color auto=\"1\"/></right>");b.append("<diagonal/></border>");}
        b.append("</borders><cellStyleXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellStyleXfs><cellXfs count=\"33\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\" xfId=\"0\"/>");
        for(int f=0;f<2;f++)for(int m=0;m<16;m++)b.append("<xf numFmtId=\"0\" fontId=\"").append(f).append("\" fillId=\"0\" borderId=\"").append(m).append("\" xfId=\"0\" applyFont=\"1\" applyBorder=\"1\" applyAlignment=\"1\"><alignment horizontal=\"center\" vertical=\"center\" wrapText=\"1\"/></xf>");
        return b.append("</cellXfs><cellStyles count=\"1\"><cellStyle name=\"Normal\" xfId=\"0\" builtinId=\"0\"/></cellStyles></styleSheet>").toString();}
    private static void cellTextStyled(StringBuilder b,String ref,String value,int style){b.append("<c r=\"").append(ref).append("\" s=\"").append(style).append("\" t=\"inlineStr\"><is><t xml:space=\"preserve\">").append(esc(value)).append("</t></is></c>");}
'''
j=j[:start]+method+j[end:]
java.write_text(j,encoding='utf-8')
print('2.7.5 patch applied')
