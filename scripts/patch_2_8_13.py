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

# Remove the previous heuristic that searched for visible numeric keys.
s, n = re.subn(
    r"<script>\s*/\* 2\.8\.11: lift transient notices by exactly one visible numeric-key height\. \*/.*?</script>",
    "",
    s,
    count=1,
    flags=re.S,
)
assert n == 1, "Не найден старый скрипт позиционирования подсказки 2.8.11"

css = r"""
/* 2.8.12: the full header has one real background; artwork is transparent. */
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
/* The toast lower edge is exactly the keyboard's reserved top coordinate,
   even while #keyboard is display:none. No focus or keyboard-opening action. */
.toast {
  bottom:var(--keyboard-anchor-height)!important;
}
"""
assert "</style>" in s, "Не найден закрывающий тег style"
s = s.replace("</style>", css + "\n</style>", 1)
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

print("2.8.13: deep metallic header background applied")
