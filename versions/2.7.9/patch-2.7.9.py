from pathlib import Path
import re,sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
s=s.replace("VERSION='2.7.8'", "VERSION='2.7.9'", 1)
old="return Math.min(state.rows.length,Math.max(1,lastDataRow+2,state.manualVisibleRows||0));"
new="return Math.min(state.rows.length,Math.max(1,lastDataRow+1,state.manualVisibleRows||0));"
assert s.count(old)==1
s=s.replace(old,new,1)
old="setKeyboardPage(dx<0?2:1);"
new="setKeyboardPage(keyboardPage===1?2:1);"
assert s.count(old)==1
s=s.replace(old,new,1)
s=s.replace('id="exportExcel">Экспорт Excel</button>', 'id="exportExcel">Экспорт в Excel</button><button class="tool" id="exportPdf">Экспорт в PDF</button>',1)
old="AndroidFiles.exportXlsx(JSON.stringify({headers,rows}));}\nwindow.onExcelExported="
new="toast('Подготовка файла Excel…');AndroidFiles.exportXlsx(JSON.stringify({headers,rows}));}\nwindow.onExcelExported="
assert s.count(old)==1
s=s.replace(old,new,1)
s=s.replace("const headers=state.columns.map(c=>c.name),rows=state.rows.map((row,r)=>state.columns.map((c,ci)=>", "const headers=state.columns.map(c=>c.name),rows=state.rows.slice(0,getVisibleRowCount()).map((row,r)=>state.columns.map((c,ci)=>",1)
old="window.onExcelExported=(ok,message)=>toast(ok?'Файл Excel сохранён.':(message||'Не удалось сохранить файл Excel.'));$('exportExcel').onclick=exportExcel;"
new=old+"\nfunction exportPdf(){if(!save())return;if(!window.AndroidFiles||!AndroidFiles.exportPdf){toast('Экспорт PDF недоступен в этой версии приложения.');return;}const headers=state.columns.map(c=>c.name),rows=state.rows.slice(0,getVisibleRowCount()).map((row,r)=>state.columns.map((c,ci)=>{const raw=row[c.id]??'';if(raw==='')return '';const shown=displayCellValue(r,ci,raw);return shown===''||shown==='#ОШИБКА'?'':String(shown);}));toast('Подготовка PDF…');AndroidFiles.exportPdf(JSON.stringify({headers,rows}));}\nwindow.onPdfExported=(ok,message)=>toast(ok?'PDF-файл сохранён.':(message||'Не удалось сохранить PDF.'));$('exportPdf').onclick=exportPdf;"
assert s.count(old)==1
s=s.replace(old,new,1)
start=s.index('<div class="context-grid">',s.index('id="contextMenu"'))
end=s.index('</div></div>',start)+len('</div></div>')
block=s[start:end]
buttons=re.findall(r'<button type="button" data-action="[\s\S]*?</button>',block)
assert len(buttons)==6, len(buttons)
by={re.search(r'data-action="([^"]+)"',b).group(1):b for b in buttons}
assert set(by)=={'clear','copy','cut','paste','interpolate','profile'}
newblock='<div class="context-grid">'+'\n'.join(by[k] for k in ['copy','cut','paste','clear','interpolate','profile'])+'</div></div>'
s=s[:start]+newblock+s[end:]
s=s.replace('M3 20 8 5h8l5 15Z','M3 20 8 7h8l5 13Z')
css='''\n/* 2.7.9: consistent sizing on both keyboard screens and menu icon balance. */
#keyboard .kb-page-one{height:100%!important;align-self:stretch!important;}\n#keyboard .kb-side{height:100%!important;align-self:stretch!important;}\n#keyboard .kb-page-two{grid-template-rows:repeat(4,minmax(0,1fr));align-content:stretch;min-height:0;height:100%;}
#keyboard .kb-page-two button{height:100%;min-height:0;max-height:100%;align-self:stretch;}
#contextMenu [data-action="interpolate"] .menu-icon{font-size:23px!important;transform:scale(1.08);}
'''
s=s.replace('</style>',css+'</style>',1)
html.write_text(s,encoding='utf-8')
java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
j=j.replace('import android.app.Activity;','import android.app.Activity;\nimport android.graphics.Canvas;\nimport android.graphics.Paint;\nimport android.graphics.Color;\nimport android.graphics.Typeface;\nimport android.graphics.pdf.PdfDocument;',1)
j=j.replace('private static final int CREATE_XLSX = 4101;','private static final int CREATE_XLSX = 4101;\n    private static final int CREATE_PDF = 4102;',1)
j=j.replace('private byte[] pendingExportBytes;','private byte[] pendingExportBytes;\n    private byte[] pendingPdfBytes;',1)
marker='''        }); }
    }
    @Override protected void onActivityResult'''
pdf_method='''        }); }
        @JavascriptInterface public void exportPdf(String json) { runOnUiThread(() -> {
            try {
                if(json==null||json.trim().isEmpty())throw new IOException("Нет данных для PDF");
                ByteArrayOutputStream out=new ByteArrayOutputStream();
                writePdf(new JSONObject(json),out);
                pendingPdfBytes=out.toByteArray();
                if(pendingPdfBytes.length<100)throw new IOException("Сформированный PDF пустой");
                Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT); i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("application/pdf"); i.putExtra(Intent.EXTRA_TITLE,"Ведомость_поперечников.pdf"); startActivityForResult(i,CREATE_PDF);
            } catch(Exception e) { pendingPdfBytes=null; String msg="Ошибка PDF: "+e.getMessage(); runJs("if(window.onPdfExported)window.onPdfExported(false,"+JSONObject.quote(msg)+");"); }
        }); }
    }
    @Override protected void onActivityResult'''
assert j.count(marker)==1
j=j.replace(marker,pdf_method,1)
old='''super.onActivityResult(requestCode,resultCode,data); if(requestCode==CREATE_XLSX&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingExportBytes=null;return;} if(resultCode!=RESULT_OK||data==null||data.getData()==null)return;'''
new='''super.onActivityResult(requestCode,resultCode,data); if(requestCode==CREATE_XLSX&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingExportBytes=null;runJs("if(window.onExcelExported)window.onExcelExported(false,'Сохранение отменено.');");return;} if(requestCode==CREATE_PDF&&(resultCode!=RESULT_OK||data==null||data.getData()==null)){pendingPdfBytes=null;runJs("if(window.onPdfExported)window.onPdfExported(false,'Сохранение отменено.');");return;} if(resultCode!=RESULT_OK||data==null||data.getData()==null)return;'''
assert j.count(old)==1
j=j.replace(old,new,1)
old='''            if(requestCode==CREATE_XLSX){byte[] bytes=pendingExportBytes;pendingExportBytes=null;if(bytes==null||bytes.length<100)throw new IOException("Нет подготовленного файла Excel");try(OutputStream out=getContentResolver().openOutputStream(uri,"wt")){if(out==null)throw new IOException("Не удалось открыть файл для записи");out.write(bytes);out.flush();}runJs("if(window.onExcelExported)window.onExcelExported(true,'Файл Excel сохранён.');");}
        } catch(Exception e){String msg="Ошибка Excel: "+e.getMessage();runJs("if(window.onExcelExported)window.onExcelExported(false,"+JSONObject.quote(msg)+");");}'''
new='''            if(requestCode==CREATE_XLSX){byte[] bytes=pendingExportBytes;pendingExportBytes=null;if(bytes==null||bytes.length<100)throw new IOException("Нет подготовленного файла Excel");try(OutputStream out=getContentResolver().openOutputStream(uri,"wt")){if(out==null)throw new IOException("Не удалось открыть файл для записи");out.write(bytes);out.flush();}runJs("if(window.onExcelExported)window.onExcelExported(true,'Файл Excel сохранён.');");}
            else if(requestCode==CREATE_PDF){byte[] bytes=pendingPdfBytes;pendingPdfBytes=null;if(bytes==null||bytes.length<100)throw new IOException("Нет подготовленного PDF");try(OutputStream out=getContentResolver().openOutputStream(uri,"wt")){if(out==null)throw new IOException("Не удалось открыть файл для записи");out.write(bytes);out.flush();}runJs("if(window.onPdfExported)window.onPdfExported(true,'PDF-файл сохранён.');");}
        } catch(Exception e){String msg=e.getMessage()==null?"Неизвестная ошибка":e.getMessage();if(requestCode==CREATE_PDF)runJs("if(window.onPdfExported)window.onPdfExported(false,"+JSONObject.quote("Ошибка PDF: "+msg)+");");else runJs("if(window.onExcelExported)window.onExcelExported(false,"+JSONObject.quote("Ошибка Excel: "+msg)+");");}'''
assert j.count(old)==1
j=j.replace(old,new,1)
insert='''
    private static String[] pdfWrap(String value, Paint paint, float maxWidth) {
        String text=value==null?"":value.replace('\\n',' ').trim();
        if(text.isEmpty())return new String[]{""};
        ArrayList<String> lines=new ArrayList<>(); StringBuilder line=new StringBuilder();
        for(String word:text.split("\\\\s+")){
            String candidate=line.length()==0?word:line+" "+word;
            if(paint.measureText(candidate)>maxWidth&&line.length()>0){lines.add(line.toString());line.setLength(0);line.append(word);}
            else {if(line.length()>0)line.append(' ');line.append(word);}
        }
        if(line.length()>0)lines.add(line.toString());
        return lines.toArray(new String[0]);
    }
    private void writePdf(JSONObject data, OutputStream output) throws Exception {
        JSONArray headers=data.getJSONArray("headers"), rows=data.getJSONArray("rows");
        int cols=headers.length(); if(cols==0)throw new IOException("Нет столбцов для экспорта");
        PdfDocument doc=new PdfDocument();
        final int pageW=842,pageH=595; final float left=28,tableW=pageW-56;
        float[] widths=new float[cols];for(int c=0;c<cols;c++)widths[c]=tableW/cols;
        Paint title=new Paint(Paint.ANTI_ALIAS_FLAG);title.setColor(Color.rgb(20,43,59));title.setTypeface(Typeface.create("sans-serif",Typeface.BOLD));title.setTextSize(17);
        Paint subtitle=new Paint(Paint.ANTI_ALIAS_FLAG);subtitle.setColor(Color.rgb(90,108,119));subtitle.setTextSize(8);
        Paint hp=new Paint(Paint.ANTI_ALIAS_FLAG);hp.setColor(Color.WHITE);hp.setTypeface(Typeface.create("sans-serif",Typeface.BOLD));hp.setTextSize(Math.max(5.2f,Math.min(8f,10f-cols*.18f)));
        Paint cp=new Paint(Paint.ANTI_ALIAS_FLAG);cp.setColor(Color.rgb(30,48,59));cp.setTextSize(Math.max(5f,Math.min(7.5f,9f-cols*.17f)));
        Paint grid=new Paint(Paint.ANTI_ALIAS_FLAG);grid.setColor(Color.rgb(190,203,211));grid.setStrokeWidth(.55f);grid.setStyle(Paint.Style.STROKE);
        Paint hb=new Paint(Paint.ANTI_ALIAS_FLAG);hb.setColor(Color.rgb(32,67,88));
        Paint alt=new Paint(Paint.ANTI_ALIAS_FLAG);alt.setColor(Color.rgb(244,248,250));
        Paint totalBg=new Paint(Paint.ANTI_ALIAS_FLAG);totalBg.setColor(Color.rgb(32,67,88));
        ArrayList<String[]> values=new ArrayList<>();
        for(int r=0;r<rows.length();r++){JSONArray row=rows.optJSONArray(r);String[] line=new String[cols];for(int c=0;c<cols;c++){Object v=row==null?null:row.opt(c);line[c]=v==null||v==JSONObject.NULL?"":String.valueOf(v);}values.add(line);}
        double sum=0;for(String[] row:values)if(cols>0)try{sum+=Double.parseDouble(row[cols-1].replace(',','.'));}catch(Exception ignored){}
        String[] total=new String[cols];Arrays.fill(total,"");total[0]="ИТОГО";if(cols>1)total[cols-1]=String.format(Locale.US,"%.3f",sum);values.add(total);
        int ri=0,pageNo=0;
        do {
            pageNo++;PdfDocument.Page page=doc.startPage(new PdfDocument.PageInfo.Builder(pageW,pageH,pageNo).create());Canvas canvas=page.getCanvas();
            canvas.drawText("ВЕДОМОСТЬ ПОПЕРЕЧНИКОВ",left,27,title);canvas.drawText("Сформировано приложением «Поперечник»",left,42,subtitle);canvas.drawText("Страница "+pageNo,left+tableW-55,42,subtitle);
            float y=54,x=left;canvas.drawRect(left,y,left+tableW,y+31,hb);
            for(int c=0;c<cols;c++){String[] lines=pdfWrap(headers.optString(c,""),hp,widths[c]-7);float ty=y+11;for(int k=0;k<Math.min(3,lines.length);k++){canvas.drawText(lines[k],x+3,ty,hp);ty+=8;}canvas.drawRect(x,y,x+widths[c],y+31,grid);x+=widths[c];}y+=31;
            while(ri<values.size()){
                String[] row=values.get(ri);boolean isTotal=ri==values.size()-1;Paint p=isTotal?hp:cp;
                String[][] wrapped=new String[cols][];int maxLines=1;for(int c=0;c<cols;c++){wrapped[c]=pdfWrap(row[c],p,widths[c]-7);maxLines=Math.max(maxLines,Math.min(4,wrapped[c].length));}
                float rh=Math.max(20,Math.min(39,7+maxLines*(p.getTextSize()+2)));if(y+rh>pageH-28)break;
                if(isTotal)canvas.drawRect(left,y,left+tableW,y+rh,totalBg);else if((ri&1)==1)canvas.drawRect(left,y,left+tableW,y+rh,alt);
                x=left;for(int c=0;c<cols;c++){float ty=y+9+p.getTextSize();for(int k=0;k<Math.min(4,wrapped[c].length);k++){canvas.drawText(wrapped[c][k],x+3,ty,p);ty+=p.getTextSize()+2;}canvas.drawRect(x,y,x+widths[c],y+rh,grid);x+=widths[c];}
                canvas.drawLine(left,y+rh,left+tableW,y+rh,grid);y+=rh;ri++;
            }
            doc.finishPage(page);
        }while(ri<values.size());
        try{doc.writeTo(output);}finally{doc.close();}
    }
'''
assert 'private void runJs(String js)' in j
j=j.replace('    private void runJs(String js)',insert+'\n    private void runJs(String js)',1)
java.write_text(j,encoding='utf-8')
p=root/'app/build.gradle';g=p.read_text(encoding='utf-8')
assert 'versionCode 251' in g and 'versionName "2.7.8"' in g
g=g.replace('versionCode 251','versionCode 252',1).replace('versionName "2.7.8"','versionName "2.7.9"',1);p.write_text(g,encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js';w=sw.read_text(encoding='utf-8');m=re.search(r'poperechnik-v\d+',w);assert m
sw.write_text(w[:m.start()]+'poperechnik-v35'+w[m.end():],encoding='utf-8')
print('Applied 2.7.9 changes')
