from pathlib import Path
import re,sys
root=Path(sys.argv[1])
html=root/'app/src/main/assets/www/index.html'
grad=root/'app/build.gradle'
s=html.read_text(encoding='utf-8')
g=grad.read_text(encoding='utf-8')
assert "VERSION='2.8.40'" in s
assert re.search(r'versionCode\s+294\b',g)
assert re.search(r'versionName\s+["\']2\.8\.40["\']',g)

old="""rangeMenuGrid.addEventListener('pointerup',()=>{
  const shouldOpen=rangeMenuPress&&!rangeMenuOpened;
  clearTimeout(rangeMenuTimer);rangeMenuTimer=null;
  if(shouldOpen){rangeMenuOpened=true;hideKeyboard();openMenu();}
  rangeMenuPress=false;
},true);"""
new="""rangeMenuGrid.addEventListener('pointerup',()=>{
  // A release is never a long press. The menu may only be opened by the
  // timer after the pointer has remained down for the full hold interval.
  clearTimeout(rangeMenuTimer);rangeMenuTimer=null;
  rangeMenuPress=false;
},true);"""
assert old in s, "Expected short-release context-menu fallback not found"
s=s.replace(old,new,1)

# Use one clear long-press threshold for both a single cell and an existing range.
s=s.replace("longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;hideKeyboard();inp.blur();openMenu();},850);",
            "longPressTimer=setTimeout(()=>{longPressFired=true;dragging=false;hideKeyboard();inp.blur();openMenu();},650);",1)
s=s.replace("rangeMenuTimer=setTimeout(()=>{if(!rangeMenuPress)return;rangeMenuOpened=true;hideKeyboard();openMenu();},560);",
            "rangeMenuTimer=setTimeout(()=>{if(!rangeMenuPress)return;rangeMenuOpened=true;hideKeyboard();openMenu();},650);",1)

# Keep the timer cancellable on any meaningful movement or interruption.
assert "rangeMenuGrid.addEventListener('pointercancel',()=>" in s
assert "rangeMenuGrid.addEventListener('pointermove',e=>" in s
s=s.replace("Math.hypot(e.clientX-rangeMenuX,e.clientY-rangeMenuY)>12",
            "Math.hypot(e.clientX-rangeMenuX,e.clientY-rangeMenuY)>10",1)

g=re.sub(r'versionCode\s+294\b','versionCode 295',g,count=1)
g=re.sub(r'versionName\s+["\']2\.8\.40["\']','versionName "2.8.41"',g,count=1)
s=s.replace("VERSION='2.8.40'","VERSION='2.8.41'",1)
html.write_text(s,encoding='utf-8')
grad.write_text(g,encoding='utf-8')

assert "const shouldOpen=rangeMenuPress&&!rangeMenuOpened" not in s
assert "if(shouldOpen){rangeMenuOpened=true;hideKeyboard();openMenu();}" not in s
assert "},650);" in s
assert "VERSION='2.8.41'" in s
assert re.search(r'versionCode\s+295\b',g)
assert 'versionName "2.8.41"' in g
print("2.8.41 long-press-only context menu patch applied")
