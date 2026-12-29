from pathlib import Path
import sys

root = Path(sys.argv[1])
html = root / "app/src/main/assets/www/index.html"
s = html.read_text(encoding="utf-8")
assert "VERSION='2.7.9'" in s
s = s.replace("VERSION='2.7.9'", "VERSION='2.8.0'", 1)
old = "AndroidFiles.exportPdf(JSON.stringify({headers,rows}));"
new = "AndroidFiles.exportPdf(JSON.stringify({headers,rows,total:totalVolumeText()}));"
assert s.count(old) == 1
s = s.replace(old, new, 1)
html.write_text(s, encoding="utf-8")

java = root / "app/src/main/java/ru/poperechnik/app/MainActivity.java"
j = java.read_text(encoding="utf-8")
assert "private static String[] pdfWrap(String value, Paint paint, float maxWidth)" in j
start = j.index("    private static String[] pdfWrap(String value, Paint paint, float maxWidth)")
end = j.index("    private void runJs(String js)", start)
replacement = r'''    private static String[] pdfWrap(String value, Paint paint, float maxWidth) {
        String text = value == null ? "" : value.replace('\n', ' ').trim();
        if (text.isEmpty()) return new String[]{""};
        ArrayList<String> lines = new ArrayList<>();
        StringBuilder line = new StringBuilder();
        for (String word : text.split("\\s+")) {
            String candidate = line.length() == 0 ? word : line + " " + word;
            if (paint.measureText(candidate) > maxWidth && line.length() > 0) {
                lines.add(line.toString()); line.setLength(0); line.append(word);
            } else if (paint.measureText(word) > maxWidth) {
                if (line.length() > 0) { lines.add(line.toString()); line.setLength(0); }
                StringBuilder part = new StringBuilder();
                for (int i = 0; i < word.length(); i++) {
                    String next = part.toString() + word.charAt(i);
                    if (paint.measureText(next) > maxWidth && part.length() > 0) {
                        lines.add(part.toString()); part.setLength(0);
                    }
                    part.append(word.charAt(i));
                }
                if (part.length() > 0) line.append(part);
            } else {
                if (line.length() > 0) line.append(' ');
                line.append(word);
            }
        }
        if (line.length() > 0) lines.add(line.toString());
        return lines.toArray(new String[0]);
    }

    private void writePdf(JSONObject data, OutputStream output) throws Exception {
        JSONArray headers = data.getJSONArray("headers"), rows = data.getJSONArray("rows");
        int cols = headers.length();
        if (cols == 0) throw new IOException("Нет столбцов для экспорта");
        final int pageW = 842, pageH = 595;
        final float left = 28, tableW = pageW - 56;
        float[] widths = new float[cols];
        for (int c = 0; c < cols; c++) widths[c] = tableW / cols;

        Paint title = new Paint(Paint.ANTI_ALIAS_FLAG);
        title.setColor(Color.BLACK);
        title.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        title.setTextSize(18f);
        title.setTextAlign(Paint.Align.CENTER);

        Paint pageText = new Paint(Paint.ANTI_ALIAS_FLAG);
        pageText.setColor(Color.BLACK);
        pageText.setTextSize(8f);
        pageText.setTextAlign(Paint.Align.CENTER);

        Paint headerPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        headerPaint.setColor(Color.BLACK);
        headerPaint.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        headerPaint.setTextSize(Math.max(8f, Math.min(10f, 11f - cols * 0.12f)));
        headerPaint.setTextAlign(Paint.Align.CENTER);

        Paint cellPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        cellPaint.setColor(Color.BLACK);
        cellPaint.setTextSize(13.5f);
        cellPaint.setTextAlign(Paint.Align.CENTER);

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
        // The app already calculates the official total from complete adjacent picket pairs.
        // Never recalculate it by summing an arbitrary last column in the PDF layer.
        String[] total = new String[cols];
        Arrays.fill(total, "");
        total[0] = "ИТОГО";
        if (cols > 1) total[cols - 1] = data.optString("total", "—");
        values.add(total);

        PdfDocument doc = new PdfDocument();
        int rowIndex = 0, pageNo = 0;
        try {
            do {
                pageNo++;
                PdfDocument.Page page = doc.startPage(new PdfDocument.PageInfo.Builder(pageW, pageH, pageNo).create());
                Canvas canvas = page.getCanvas();
                canvas.drawText("ВЕДОМОСТЬ ЗЕМЛЯНЫХ РАБОТ", pageW / 2f, 29f, title);
                canvas.drawText("Страница " + pageNo, pageW / 2f, 45f, pageText);

                float y = 57f;
                float headerHeight = 38f;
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
                float tableTop = 57f;

                while (rowIndex < values.size()) {
                    String[] row = values.get(rowIndex);
                    boolean isTotal = rowIndex == values.size() - 1;
                    Paint p = isTotal ? headerPaint : cellPaint;
                    String[][] wrapped = new String[cols][];
                    int maxLines = 1;
                    for (int c = 0; c < cols; c++) {
                        wrapped[c] = pdfWrap(row[c], p, widths[c] - 8f);
                        maxLines = Math.max(maxLines, Math.min(4, wrapped[c].length));
                    }
                    float lineHeight = p.getTextSize() + 2f;
                    float rowHeight = Math.max(27f, Math.min(60f, 8f + maxLines * lineHeight));
                    if (y + rowHeight > pageH - 28f) break;

                    x = left;
                    for (int c = 0; c < cols; c++) {
                        String[] lines = wrapped[c];
                        int count = Math.min(4, lines.length);
                        float blockHeight = count * lineHeight;
                        float baseline = y + (rowHeight - blockHeight) / 2f + p.getTextSize();
                        for (int k = 0; k < count; k++) {
                            canvas.drawText(lines[k], x + widths[c] / 2f, baseline + k * lineHeight, p);
                        }
                        canvas.drawRect(x, y, x + widths[c], y + rowHeight, thin);
                        x += widths[c];
                    }
                    y += rowHeight;
                    rowIndex++;
                }

                // Bold outline around the whole table; header has its own bold outline.
                canvas.drawRect(left, tableTop, left + tableW, y, outer);
                canvas.drawRect(left, tableTop, left + tableW, tableTop + headerHeight, headerBorder);
                doc.finishPage(page);
            } while (rowIndex < values.size());
            doc.writeTo(output);
        } finally {
            doc.close();
        }
    }
'''
j = j[:start] + replacement + j[end:]
j = j.replace("Ведомость_поперечников.pdf", "Ведомость_земляных_работ.pdf")
java.write_text(j, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
assert "versionCode 252" in g and 'versionName "2.7.9"' in g
g = g.replace("versionCode 252", "versionCode 253", 1)
g = g.replace('versionName "2.7.9"', 'versionName "2.8.0"', 1)
gradle.write_text(g, encoding="utf-8")

sw = root / "app/src/main/assets/www/sw.js"
w = sw.read_text(encoding="utf-8")
assert "poperechnik-v35" in w
sw.write_text(w.replace("poperechnik-v35", "poperechnik-v36", 1), encoding="utf-8")
print("Applied Poperechnik 2.8.0 PDF layout and total-value patch.")
