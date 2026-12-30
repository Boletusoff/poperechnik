from pathlib import Path
import re
import sys
import numpy as np
from PIL import Image

root = Path(sys.argv[1])
www = root / "app/src/main/assets/www"
html = www / "index.html"
s = html.read_text(encoding="utf-8")

assert "VERSION='2.8.12'" in s, "Ожидался исходный проект 2.8.12"
s = s.replace("VERSION='2.8.12'", "VERSION='2.8.13'", 1)

# The 2.8.12 base already contains the fixed keyboard-anchor implementation.
assert "poperechnikToastLift211" not in s, "Обнаружен устаревший скрипт подсказок 2.8.11"

css = r"""
/* 2.8.13: one continuous deep-metallic header background. */
:root { --keyboard-anchor-height: max(290px, min(48vh, 430px)); }
header#appHeader {
  background:#A7B1BC!important;
  background-color:#A7B1BC!important;
  background-image:none!important;
}
header#appHeader img {
  background:transparent!important;
  background-color:transparent!important;
  background-image:none!important;
}
.toast {
  bottom:var(--keyboard-anchor-height)!important;
}
/* Three dark, strictly horizontal strokes; preserve the corner cell's actions. */
.grid th#selectAllCorner {
  display:table-cell;
  vertical-align:middle;
  text-align:center;
}
.grid th#selectAllCorner .corner-lines {
  display:inline-grid;
  grid-template-rows:repeat(3,2px);
  gap:4px;
  width:20px;
  height:14px;
  vertical-align:middle;
}
.grid th#selectAllCorner .corner-lines i {
  display:block;
  width:20px;
  height:2px;
  margin:0;
  padding:0;
  background:#3F4A53;
  border:0;
  border-radius:1px;
}
"""
assert "</style>" in s, "Не найден закрывающий тег style"
s = s.replace("</style>", css + "\n</style>", 1)
# Replace only the corner symbol; keep its tap and long-press behavior unchanged.
old_corner = '''<th id="selectAllCorner" aria-label="Выделить всю таблицу">▦</th>'''
new_corner = '''<th id="selectAllCorner" aria-label="Выделить всю таблицу"><span class="corner-lines" aria-hidden="true"><i></i><i></i><i></i></span></th>'''
assert s.count(old_corner) == 1, "Не найден единственный старый символ угла таблицы"
s = s.replace(old_corner, new_corner, 1)

corner_old = 'aria-label="Выделить всю таблицу">▦</th>'
corner_new = 'aria-label="Выделить всю таблицу"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" focusable="false" style="display:block;margin:auto"><path d="M4 6H20 M4 12H20 M4 18H20" fill="none" stroke="#3F4A52" stroke-width="2.2" stroke-linecap="round"/></svg></th>'
assert s.count(corner_old) == 1, "Не найден единственный старый угловой символ таблицы"
s = s.replace(corner_old, corner_new, 1)

html.write_text(s, encoding="utf-8")

# Remove the old silver texture from the header artwork. The transparent
# artwork then sits over one continuous CSS background color.
asset = www / "header-poperechnik-silver.png"
assert asset.is_file(), "Не найден исходный файл шапки"
existing = Image.open(asset)
if existing.mode == "RGBA" and np.any(np.asarray(existing.getchannel("A")) == 0):
    # The 2.8.12 source already has transparent artwork; preserve it exactly.
    pass
else:
    im = np.asarray(existing.convert("RGB"), dtype=np.float32)
    bg = np.array([210.0, 218.0, 228.0], dtype=np.float32)
    delta = im - bg
    magnitude = np.sqrt(np.sum(delta * delta, axis=2))
    alpha = np.clip((magnitude - 7.0) / 65.0, 0.0, 1.0)
    alpha[304:, :] = 0.0
    saturation = im.max(axis=2) - im.min(axis=2)
    low_gray = (saturation < 38.0) & (im.mean(axis=2) > 100.0)
    alpha[low_gray] = 0.0
    alpha3 = np.maximum(alpha, 0.001)[..., None]
    foreground = (im - bg * (1.0 - alpha[..., None])) / alpha3
    foreground = np.clip(foreground, 0.0, 255.0)
    out = np.dstack([foreground, alpha * 255.0]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(asset)

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
assert "versionCode 266" in g and 'versionName "2.8.12"' in g, "Неожиданные версия/versionCode"
g = g.replace("versionCode 266", "versionCode 267", 1)
g = g.replace('versionName "2.8.12"', 'versionName "2.8.13"', 1)
gradle.write_text(g, encoding="utf-8")

sw = www / "sw.js"
if sw.exists():
    sw_text = sw.read_text(encoding="utf-8")
    assert "poperechnik-v48" in sw_text, "Неожиданный маркер кэша"
    sw.write_text(sw_text.replace("poperechnik-v48", "poperechnik-v49", 1), encoding="utf-8")

print("2.8.13: deep metallic header and three horizontal corner lines applied")
