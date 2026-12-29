from pathlib import Path
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
assert "VERSION='2.8.0'" in s
s=s.replace("VERSION='2.8.0'", "VERSION='2.8.1'", 1)
# Raise the entire keyboard by the actual formula-bar height without changing key geometry.
old="function syncGridKeyboardInset(){const k=$('keyboard'),open=k.classList.contains('open');if(!open){gridScroll.classList.remove('keyboard-visible');gridScroll.style.removeProperty('--grid-keyboard-inset');return;}const h=Math.ceil(k.getBoundingClientRect().height);gridScroll.style.setProperty('--grid-keyboard-inset',(h+12)+'px');gridScroll.classList.add('keyboard-visible');}"
new="function syncKeyboardLift(){const bar=document.querySelector('.formula-bar'),h=bar?Math.ceil(bar.getBoundingClientRect().height):48;document.documentElement.style.setProperty('--kb-lift',Math.max(40,Math.min(64,h))+'px');return Math.max(40,Math.min(64,h));}\nfunction syncGridKeyboardInset(){const k=$('keyboard'),open=k.classList.contains('open');const lift=syncKeyboardLift();if(!open){gridScroll.classList.remove('keyboard-visible');gridScroll.style.removeProperty('--grid-keyboard-inset');return;}const h=Math.ceil(k.getBoundingClientRect().height);gridScroll.style.setProperty('--grid-keyboard-inset',(h+lift+12)+'px');gridScroll.classList.add('keyboard-visible');}"
assert s.count(old)==1
s=s.replace(old,new,1)
css='''\n/* 2.8.1: raise the complete numeric keyboard by the formula-bar height. */\n#keyboard{bottom:var(--kb-lift,48px)!important;}\n#pdfPreviewTable{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:8px;color:#111;background:#fff;}\n#pdfPreviewTable th,#pdfPreviewTable td{border:1px solid #777;padding:5px 3px;text-align:center;vertical-align:middle;overflow-wrap:anywhere;}\n#pdfPreviewTable th{font-weight:700;}\n#pdfFontSize{padding:0!important;accent-color:#176f67;}\n.pdf-preview-caption{font-size:12px;color:var(--muted);margin:8px 0 2px;}\n.pdf-preview-total{text-align:right;font-weight:700;font-variant-numeric:tabular-nums;margin-top:8px;white-space:nowrap;font-size:10.5px;}\n'''
assert '</style>' in s
s=s.rsplit('</style>',1)[0]+css+'</style>'+s.rsplit('</style>',1)[1]
old_func="function exportPdf(){if(!save())return;if(!window.AndroidFiles||!AndroidFiles.exportPdf){toast('Экспорт PDF недоступен в этой версии приложения.');return;}const headers=state.columns.map(c=>c.name),rows=state.rows.slice(0,getVisibleRowCount()).map((row,r)=>state.columns.map((c,ci)=>{const raw=row[c.id]??'';if(raw==='')return '';const shown=displayCellValue(r,ci,raw);return shown===''||shown==='#ОШИБКА'?'':String(shown);}));toast('Подготовка PDF…');AndroidFiles.exportPdf(JSON.stringify({headers,rows,total:totalVolumeText()}));}"
new_func=r'''function exportPdf(){
 if(!save())return;
 if(!window.AndroidFiles||!AndroidFiles.exportPdf){toast('Экспорт PDF недоступен в этой версии приложения.');return;}
 hideKeyboard();
 const headers=state.columns.map(c=>c.name),rows=state.rows.slice(0,getVisibleRowCount()).map((row,r)=>state.columns.map((c,ci)=>{const raw=row[c.id]??'';if(raw==='')return '';const shown=displayCellValue(r,ci,raw);return shown===''||shown==='#ОШИБКА'?'':String(shown);}));
 const previewRows=rows.slice(0,3);
 const headHtml=headers.map(v=>'<th>'+esc(String(v))+'</th>').join('');
 const bodyHtml=previewRows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(String(v))+'</td>').join('')+'</tr>').join('');
 showModal('<h3>Предпросмотр PDF</h3><p>Выберите размер цифр. Образец ниже сразу меняется вместе с настройкой.</p><label for="pdfFontSize">Размер цифр: <b id="pdfFontValue">10,5</b></label><input id="pdfFontSize" type="range" min="9" max="13.5" step="0.5" value="10.5"><div class="pdf-preview-caption">Пример оформления таблицы</div><div style="overflow-x:auto"><table id="pdfPreviewTable" style="font-size:10.5px"><thead><tr>'+headHtml+'</tr></thead><tbody>'+bodyHtml+'</tbody></table></div><div class="pdf-preview-total" id="pdfPreviewTotal">ИТОГО: Объём по участку = '+esc(totalVolumeText())+' м³</div><div class="modal-actions"><button class="tool" data-cancel>Назад</button><button class="tool primary" id="savePdfNow">Сохранить PDF</button></div>');
 const slider=$('pdfFontSize'),preview=$('pdfPreviewTable'),label=$('pdfFontValue');
 slider.oninput=()=>{const v=Number(slider.value);preview.style.fontSize=v+'px';$('pdfPreviewTotal').style.fontSize=v+'px';label.textContent=String(v).replace('.',',');};
 $('savePdfNow').onclick=()=>{const fontSize=Number(slider.value);closeModal();toast('Подготовка PDF…');AndroidFiles.exportPdf(JSON.stringify({headers,rows,total:totalVolumeText(),fontSize}));};
}'''
assert s.count(old_func)==1
s=s.replace(old_func,new_func,1)
html.write_text(s,encoding='utf-8')

java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
assert 'canvas.drawText("Страница " + pageNo, pageW / 2f, 45f, pageText);' in j
assert 'values.add(total);' in j
start=j.index('    private void writePdf(JSONObject data, OutputStream output) throws Exception {')
end=j.index('    private void runJs(String js)',start)
method=r'''    private void writePdf(JSONObject data, OutputStream output) throws Exception {
        JSONArray headers = data.getJSONArray("headers"), rows = data.getJSONArray("rows");
        int cols = headers.length();
        if (cols == 0) throw new IOException("Нет столбцов для экспорта");
        final int pageW = 842, pageH = 595;
        final float left = 28f, tableW = pageW - 56f;
        final float footerY = pageH - 10f;
        float[] widths = new float[cols];
        for (int c = 0; c < cols; c++) widths[c] = tableW / cols;

        float fontSize = (float)data.optDouble("fontSize", 10.5);
        fontSize = Math.max(9f, Math.min(13.5f, fontSize));

        Paint title = new Paint(Paint.ANTI_ALIAS_FLAG);
        title.setColor(Color.BLACK);
        title.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        title.setTextSize(18f);
        title.setTextAlign(Paint.Align.CENTER);

        Paint pageText = new Paint(Paint.ANTI_ALIAS_FLAG);
        pageText.setColor(Color.BLACK);
        pageText.setTextSize(8f);
        pageText.setTextAlign(Paint.Align.RIGHT);

        Paint headerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        headerPaint.setColor(Color.BLACK);
        headerPaint.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        headerPaint.setTextSize(Math.max(8f, Math.min(10f, 11f - cols * 0.12f)));
        headerPaint.setTextAlign(Paint.Align.CENTER);

        Paint cellPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        cellPaint.setColor(Color.BLACK);
        cellPaint.setTextSize(fontSize);
        cellPaint.setTextAlign(Paint.Align.CENTER);

        Paint totalPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        totalPaint.setColor(Color.BLACK);
        totalPaint.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        totalPaint.setTextSize(fontSize);
        totalPaint.setTextAlign(Paint.Align.RIGHT);

        Paint thin = new Paint(Paint.ANTI_ALIAS_FLAG);
        thin.setColor(Color.BLACK);
        thin.setStrokeWidth(0.55f);
        thin.setStyle(Paint.Style.STROKE);

        Paint headerBorder = new Paint(Paint.ANTI_ALIAS_FLAG);
        headerBorder.setColor(Color.BLACK);
        headerBorder.setStrokeWidth(1.5f);
        headerBorder.setStyle(Paint.Style.STROKE);

        Paint outer = new Paint(Paint.ANTI_ALIAS_FLAG);
        outer.setColor(Color.BLACK);
        outer.setStrokeWidth(2.2f);
        outer.setStyle(Paint.Style.STROKE);

        ArrayList<String[]> values = new ArrayList<>();
        for (int r = 0; r < rows.length(); r++) {
            JSONArray row = rows.optJSONArray(r);
            String[] line = new String[cols];
            for (int c = 0; c < cols; c++) {
                Object v = row == null ? null : row.opt(c);
                line[c] = v == null || v == JSONObject.NULL ? "" : String.valueOf(v);
            }
            values.add(line);
        }
        // The total is supplied by the app's existing calculation; do not recalculate it here.
        String totalLine = "ИТОГО: Объём по участку = " + data.optString("total", "—") + " м³";

        PdfDocument doc = new PdfDocument();
        int rowIndex = 0, pageNo = 0;
        try {
            do {
                pageNo++;
                PdfDocument.Page page = doc.startPage(new PdfDocument.PageInfo.Builder(pageW, pageH, pageNo).create());
                Canvas canvas = page.getCanvas();
                canvas.drawText("ВЕДОМОСТЬ ПОДСЧЁТА ОБЪЁМОВ ЗЕМЛЯНЫХ РАБОТ", pageW / 2f, 29f, title);

                float y = 52f;
                float headerHeight = 38f;
                float tableTop = y;
                float x = left;
                for (int c = 0; c < cols; c++) {
                    String[] lines = pdfWrap(headers.optString(c, ""), headerPaint, widths[c] - 8f);
                    float lineHeight = headerPaint.getTextSize() + 2f;
                    float blockHeight = Math.min(3, lines.length) * lineHeight;
                    float baseline = y + (headerHeight - blockHeight) / 2f + headerPaint.getTextSize();
                    for (int k = 0; k < Math.min(3, lines.length); k++) {
                        canvas.drawText(lines[k], x + widths[c] / 2f, baseline + k * lineHeight, headerPaint);
                    }
                    canvas.drawRect(x, y, x + widths[c], y + headerHeight, headerBorder);
                    x += widths[c];
                }
                y += headerHeight;

                while (rowIndex < values.size()) {
                    String[] row = values.get(rowIndex);
                    String[][] wrapped = new String[cols][];
                    int maxLines = 1;
                    for (int c = 0; c < cols; c++) {
                        wrapped[c] = pdfWrap(row[c], cellPaint, widths[c] - 8f);
                        maxLines = Math.max(maxLines, Math.min(4, wrapped[c].length));
                    }
                    float lineHeight = cellPaint.getTextSize() + 2f;
                    float rowHeight = Math.max(20f, Math.min(58f, 6f + maxLines * lineHeight));
                    // Reserve space for the separate total line when placing the final table row.
                    float totalReserve = rowIndex == values.size() - 1 ? fontSize + 14f : 0f;
                    if (y + rowHeight + totalReserve > pageH - 30f) break;

                    x = left;
                    for (int c = 0; c < cols; c++) {
                        String[] lines = wrapped[c];
                        int count = Math.min(4, lines.length);
                        float blockHeight = count * lineHeight;
                        float baseline = y + (rowHeight - blockHeight) / 2f + cellPaint.getTextSize();
                        for (int k = 0; k < count; k++) {
                            canvas.drawText(lines[k], x + widths[c] / 2f, baseline + k * lineHeight, cellPaint);
                        }
                        canvas.drawRect(x, y, x + widths[c], y + rowHeight, thin);
                        x += widths[c];
                    }
                    y += rowHeight;
                    rowIndex++;
                }

                // The summary is not part of the table: one bold line, right-aligned below its border.
                canvas.drawRect(left, tableTop, left + tableW, y, outer);
                canvas.drawRect(left, tableTop, left + tableW, tableTop + headerHeight, headerBorder);
                if (rowIndex == values.size()) {
                    float totalBaseline = y + fontSize + 8f;
                    if (totalBaseline > pageH - 24f) throw new IOException("Недостаточно места для итоговой строки PDF");
                    canvas.drawText(totalLine, left + tableW, totalBaseline, totalPaint);
                }
                canvas.drawText("Страница " + pageNo, pageW - left, footerY, pageText);
                doc.finishPage(page);
            } while (rowIndex < values.size());
            doc.writeTo(output);
        } finally {
            doc.close();
        }
    }
'''
j=j[:start]+method+j[end:]
j=j.replace('"Ведомость_земляных_работ.pdf"','"Ведомость_подсчёта_объёмов_земляных_работ.pdf"')
java.write_text(j,encoding='utf-8')

gradle=root/'app/build.gradle'; g=gradle.read_text(encoding='utf-8')
assert 'versionCode 253' in g and 'versionName "2.8.0"' in g
g=g.replace('versionCode 253','versionCode 254',1).replace('versionName "2.8.0"','versionName "2.8.1"',1)
gradle.write_text(g,encoding='utf-8')
sw=root/'app/src/main/assets/www/sw.js'; w=sw.read_text(encoding='utf-8')
assert 'poperechnik-v36' in w
sw.write_text(w.replace('poperechnik-v36','poperechnik-v37',1),encoding='utf-8')
print('2.8.1 patch applied')
