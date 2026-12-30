from pathlib import Path
import sys

root = Path(sys.argv[1])
html = root / "app/src/main/assets/www/index.html"
s = html.read_text(encoding="utf-8")

assert "VERSION='2.8.10'" in s, "Ожидался исходный проект 2.8.10"
s = s.replace("VERSION='2.8.10'", "VERSION='2.8.11'", 1)

css = r"""
/* 2.8.11: flat full-width header; no inset panel behind the title/sketch. */
header#appHeader {
  position:relative!important;
  width:100vw!important;
  max-width:none!important;
  margin-left:calc(50% - 50vw)!important;
  padding:0!important;
  background:#e5e9ef!important;
  background-image:none!important;
  box-shadow:none!important;
  border:0!important;
  overflow:hidden!important;
}
header#appHeader::after {
  content:"";
  position:absolute;
  z-index:5;
  left:0;right:0;bottom:0;
  height:12px;
  background:#138b35;
  pointer-events:none;
}
header#appHeader > * {
  position:relative;
  z-index:1;
  background:transparent!important;
  background-color:transparent!important;
  background-image:none!important;
  box-shadow:none!important;
  border-color:transparent!important;
}
header#appHeader * {
  background-color:transparent!important;
  background-image:none!important;
  box-shadow:none!important;
  border-color:transparent!important;
}
"""

js = r"""
/* 2.8.11: lift transient notices by exactly one visible numeric-key height. */
(function(){
  if (window.__poperechnikToastLift211) return;
  window.__poperechnikToastLift211 = true;
  const noticeWords = /(сохран|импорт|экспорт|ошиб|удален|добавлен|скопирован|готово|отменен|повторен)/i;
  function visible(el){
    if(!el || !el.getBoundingClientRect) return false;
    const r=el.getBoundingClientRect(), st=getComputedStyle(el);
    return r.width>0 && r.height>0 && st.display!=="none" && st.visibility!=="hidden" && Number(st.opacity||1)>0.02;
  }
  function keyHeight(){
    const candidates=Array.from(document.querySelectorAll('button,[role="button"],[onclick],[class*="key"],[class*="Key"]'));
    const hits=candidates.filter(el=>{
      if(!visible(el)) return false;
      const label=(el.innerText||el.textContent||"").trim();
      if(!/^[0-9]$/.test(label)) return false;
      const r=el.getBoundingClientRect();
      return r.bottom>innerHeight*.52 && r.width>=32 && r.height>=32 && r.height<innerHeight*.45;
    });
    if(!hits.length) return 0;
    hits.sort((a,b)=>b.getBoundingClientRect().height-a.getBoundingClientRect().height);
    return hits[0].getBoundingClientRect().height;
  }
  function noticeElement(){
    const leaves=Array.from(document.querySelectorAll('body *')).filter(el=>{
      if(el.children.length>2 || !visible(el)) return false;
      const t=(el.innerText||el.textContent||"").trim();
      return t.length>3 && t.length<180 && noticeWords.test(t);
    });
    let best=null;
    for(const leaf of leaves){
      let el=leaf;
      for(let depth=0;el && el!==document.body && depth<7;depth++,el=el.parentElement){
        const t=(el.innerText||el.textContent||"").trim();
        if(t.length>220) break;
        const st=getComputedStyle(el);
        const named=/(toast|snack|notice|notification|message)/i.test(String(el.id||"")+" "+String(el.className||""));
        if(st.position==="fixed" || named){
          if(visible(el) && t.length<220) best=el;
          break;
        }
      }
    }
    return best;
  }
  let scheduled=false;
  function update(){
    scheduled=false;
    const h=keyHeight(), el=noticeElement();
    if(!h || !el) return;
    const marker=String(Math.round(h*100)/100);
    if(el.dataset.poperechnikToastLift211===marker) return;
    el.style.setProperty("translate","0 calc(-1 * "+h+"px)","important");
    el.dataset.poperechnikToastLift211=marker;
  }
  function schedule(){
    if(scheduled) return;
    scheduled=true;
    requestAnimationFrame(update);
  }
  const observer=new MutationObserver(schedule);
  function start(){
    if(!document.body) return;
    observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:["class","style","hidden"]});
    window.addEventListener("resize",schedule,{passive:true});
    schedule();
  }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",start,{once:true});
  else start();
})();
"""

if "2.8.11: flat full-width header" not in s:
    assert "</style>" in s, "Не найден закрывающий тег style"
    s = s.replace("</style>", css + "\n</style>", 1)
if "poperechnikToastLift211" not in s:
    assert "</body>" in s, "Не найден закрывающий тег body"
    s = s.replace("</body>", "<script>\n" + js + "\n</script>\n</body>", 1)

html.write_text(s, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
assert "versionCode 264" in g and 'versionName "2.8.10"' in g, "Неожиданные версия/versionCode"
g = g.replace("versionCode 264", "versionCode 265", 1)
g = g.replace('versionName "2.8.10"', 'versionName "2.8.11"', 1)
gradle.write_text(g, encoding="utf-8")

sw = root / "app/src/main/assets/www/sw.js"
if sw.exists():
    sw.write_text(sw.read_text(encoding="utf-8").replace("poperechnik-v46", "poperechnik-v47"))

print("2.8.11 header and toast patch applied; cross-section source left unchanged")
