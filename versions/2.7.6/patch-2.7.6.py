#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
def rep(old,new,label):
    global s
    if s.count(old)!=1:
        raise SystemExit(f'Expected exactly one source marker for {label}, found {s.count(old)}')
    s=s.replace(old,new,1)
rep("VERSION='2.7.5'","VERSION='2.7.6'","version")
rep('Math.max(1,lastDataRow+2,state.active.r+1,state.manualVisibleRows||0)','Math.max(1,lastDataRow+1,state.active.r+1,state.manualVisibleRows||0)','disable automatic extra row')
rep("pinButton.textContent=toolbarPinned?'📍':'📌';", "pinButton.innerHTML='<svg viewBox=\"0 0 24 24\" width=\"22\" height=\"22\" aria-hidden=\"true\"><path d=\"M8 3h8l-1 6 3 3v2H6v-2l3-3zM12 14v7\" fill=\"none\" stroke=\"#111111\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>';","persistent monochrome pin icon")
html.write_text(s,encoding='utf-8')

gradle=root/'app/build.gradle'
g=gradle.read_text(encoding='utf-8')
if g.count('versionCode 248')!=1 or g.count('versionName "2.7.5"')!=1:
    raise SystemExit('Gradle version markers missing or ambiguous')
g=g.replace('versionCode 248','versionCode 249',1).replace('versionName "2.7.5"','versionName "2.7.6"',1)
gradle.write_text(g,encoding='utf-8')

sw=root/'app/src/main/assets/www/sw.js'
w=sw.read_text(encoding='utf-8')
if w.count('poperechnik-v31')!=1:
    raise SystemExit('Service worker cache marker missing')
sw.write_text(w.replace('poperechnik-v31','poperechnik-v32',1),encoding='utf-8')

java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
old='ZipOutputStream z=new ZipOutputStream(output);'
if j.count(old)!=1:
    raise SystemExit('XLSX ZIP output marker missing')
j=j.replace(old,'ByteArrayOutputStream packageBuffer=new ByteArrayOutputStream();ZipOutputStream z=new ZipOutputStream(packageBuffer);',1)
old='z.finish();z.flush();'
if j.count(old)!=1:
    raise SystemExit('XLSX ZIP finalization marker missing')
j=j.replace(old,'z.close();byte[] archive=packageBuffer.toByteArray();verifyXlsxArchive(archive);output.write(archive);output.flush();',1)
verify='''    private static void verifyXlsxArchive(byte[] archive)throws Exception{
        Set<String> required=new HashSet<>(Arrays.asList("[Content_Types].xml","_rels/.rels","xl/workbook.xml","xl/_rels/workbook.xml.rels","xl/styles.xml","xl/worksheets/sheet1.xml"));
        Map<String,byte[]> parts=new HashMap<>();
        try(ZipInputStream in=new ZipInputStream(new ByteArrayInputStream(archive))){
            ZipEntry entry;
            byte[] buffer=new byte[8192];
            while((entry=in.getNextEntry())!=null){
                ByteArrayOutputStream part=new ByteArrayOutputStream();
                int n;
                while((n=in.read(buffer))>0)part.write(buffer,0,n);
                parts.put(entry.getName(),part.toByteArray());
            }
        }
        if(!parts.keySet().containsAll(required))throw new IOException("Неполный XLSX-архив: отсутствуют обязательные части книги");
        for(String name:required)parse(parts.get(name));
    }
'''
marker='    private static int edgeMask('
if j.count(marker)!=1:
    raise SystemExit('XLSX helper insertion point missing')
j=j.replace(marker,verify+marker,1)
java.write_text(j,encoding='utf-8')
print('Поперечник 2.7.6: патч применён.')

# Rebuild trigger: corrected verification workflow.

# Rebuild trigger: corrected APK DEX verification.
