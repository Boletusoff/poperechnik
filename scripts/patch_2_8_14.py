from pathlib import Path
import sys
root=Path(sys.argv[1])
www=root/"app/src/main/assets/www"
html=www/"index.html"
s=html.read_text(encoding="utf-8")
assert "VERSION='2.8.13'" in s, "Ожидался исходный проект 2.8.13"
s=s.replace("VERSION='2.8.13'","VERSION='2.8.14'",1)
css=r"""
/* 2.8.14: keep the normal press feedback, but prevent the header from scaling inward. */
header#appHeader {
  -webkit-tap-highlight-color:transparent!important;
}
header#appHeader:active {
  transform:none!important;
}
"""
assert "</style>" in s
assert "header#appHeader:active" not in s
s=s.replace("</style>",css+"\n</style>",1)

# Clear native text/table selection and dismiss the Android context toolbar
# when the user taps an empty table cell outside the toolbar.
reset_js = r"""
<script id="poperechnik-2814-empty-cell-reset">
(function () {
  function clearSelection() {
    var selection = window.getSelection && window.getSelection();
    if (selection) selection.removeAllRanges();
    var active = document.activeElement;
    if (active && active !== document.body && typeof active.blur === "function") active.blur();
  }
  function isEmptyCell(cell) {
    var text = (cell.innerText || cell.textContent || "").replace(/\\u00a0/g, " ").trim();
    var controls = Array.prototype.slice.call(cell.querySelectorAll("input,textarea,select,[contenteditable='true']"));
    var controlsEmpty = controls.every(function (el) {
      return !String(el.value || el.textContent || "").trim();
    });
    return !text && controlsEmpty;
  }
  function resetFromEmptyCell(event) {
    var target = event.target;
    var cell = target && target.closest ? target.closest("td") : null;
    if (cell && isEmptyCell(cell)) clearSelection();
  }
  document.addEventListener("pointerdown", resetFromEmptyCell, true);
  document.addEventListener("click", resetFromEmptyCell, true);
})();
</script>
"""
assert "poperechnik-2814-empty-cell-reset" not in s
assert "</body>" in s, "Не найден закрывающий тег body"
s = s.replace("</body>", reset_js + "\\n</body>", 1)

html.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle"
g=gradle.read_text(encoding="utf-8")
assert "versionCode 267" in g and 'versionName "2.8.13"' in g
g=g.replace("versionCode 267","versionCode 268",1).replace('versionName "2.8.13"','versionName "2.8.14"',1)
gradle.write_text(g,encoding="utf-8")
sw=www/"sw.js"
if sw.exists():
    t=sw.read_text(encoding="utf-8")
    if "poperechnik-v49" in t:
        t=t.replace("poperechnik-v49","poperechnik-v50",1)
        sw.write_text(t,encoding="utf-8")
print("2.8.14: header press feedback retained without scaling; empty-cell tap clears table selection")
