from pathlib import Path
import sys

root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
s=html.read_text(encoding='utf-8')
assert "VERSION='2.8.15'" in s
assert 'width:100vw!important;' in s
assert 'margin-left:calc(50% - 50vw)!important;' in s
css=r"""
/* poperechnik-2816-viewport-width
   2.8.16: keep the app viewport inside the actual WebView width.
   Avoid 100vw plus negative margins, which can extend beyond the usable
   width when Android applies system-bar insets. */
html, body {
  width:100%!important;
  max-width:100%!important;
  overflow-x:hidden!important;
}
header#appHeader {
  width:100%!important;
  max-width:100%!important;
  margin-left:0!important;
  margin-right:0!important;
}
"""
assert 'poperechnik-2816-viewport-width' not in s
s=s.replace('</style>',css+'\n</style>',1)
s=s.replace("VERSION='2.8.15'","VERSION='2.8.16'",1)
html.write_text(s,encoding='utf-8')

java=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
assert 'import android.view.View;' in j
assert 'webView.setOnApplyWindowInsetsListener((v, insets) -> {' in j
old='''        webView.setOnApplyWindowInsetsListener((v, insets) -> {
            int topInset = insets.getSystemWindowInsetTop();
            v.setPadding(0, topInset, 0, insets.getSystemWindowInsetBottom());
            return insets;
        });'''
new='''        webView.setOnApplyWindowInsetsListener((v, insets) -> {
            int leftInset, topInset, rightInset, bottomInset;
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.R) {
                android.graphics.Insets bars = insets.getInsets(
                    android.view.WindowInsets.Type.systemBars()
                    | android.view.WindowInsets.Type.displayCutout()
                );
                leftInset = bars.left;
                topInset = bars.top;
                rightInset = bars.right;
                bottomInset = bars.bottom;
            } else {
                leftInset = insets.getSystemWindowInsetLeft();
                topInset = insets.getSystemWindowInsetTop();
                rightInset = insets.getSystemWindowInsetRight();
                bottomInset = insets.getSystemWindowInsetBottom();
            }
            v.setPadding(leftInset, topInset, rightInset, bottomInset);
            return insets;
        });'''
assert old in j, 'Expected legacy WebView inset handler not found'
j=j.replace(old,new,1)
java.write_text(j,encoding='utf-8')

gradle=root/'app/build.gradle'
g=gradle.read_text(encoding='utf-8')
assert 'versionCode 269' in g and 'versionName "2.8.15"' in g
g=g.replace('versionCode 269','versionCode 270',1).replace('versionName "2.8.15"','versionName "2.8.16"',1)
gradle.write_text(g,encoding='utf-8')
print('Applied 2.8.16: modern system-bar insets and safe WebView width')
