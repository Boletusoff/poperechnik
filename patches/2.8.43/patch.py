from pathlib import Path
import re, sys

root = Path(sys.argv[1])
html = root / 'app/src/main/assets/www/index.html'
gradle = root / 'app/build.gradle'
s = html.read_text(encoding='utf-8')
g = gradle.read_text(encoding='utf-8')

assert "VERSION='2.8.42'" in s, 'Expected 2.8.42 HTML baseline'
assert re.search(r'versionCode\\s+296\\b', g), 'Expected versionCode 296'
assert re.search(r'versionName\\s+["\\']2\\.8\\.42["\\']', g), 'Expected versionName 2.8.42'

old_outside = "document.addEventListener('click',e=>{if(!$('contextMenu').contains(e.target)&&!e.target.closest('#gridBody'))closeMenu();if(!$('rowContextMenu').contains(e.target)&&!e.target.closest('[data-row-head]'))closeRowMenu();});"
new_outside = """document.addEventListener('pointerdown',e=>{if(!$('contextMenu').contains(e.target))closeMenu();if(!$('rowContextMenu').contains(e.target)&&!e.target.closest('[data-row-head]'))closeRowMenu();},{capture:true});
document.addEventListener('click',e=>{if(!$('contextMenu').contains(e.target))closeMenu();if(!$('rowContextMenu').contains(e.target)&&!e.target.closest('[data-row-head]'))closeRowMenu();});"""
assert s.count(old_outside) == 1, 'Expected outside-menu handler not found or ambiguous'
s = s.replace(old_outside, new_outside, 1)

marker = "let lastCellTap=null;\\n$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r][data-c]');if(!el)return;"
replacement = """function isCellInKeyboardZone(e){
 const kb=$('keyboard'),vh=window.innerHeight||document.documentElement.clientHeight||800;
 let top;
 if(kb?.classList.contains('open'))top=kb.getBoundingClientRect().top;
 else top=vh-keyboardBaseSize()*keyboardScale-syncKeyboardLift();
 return Number.isFinite(top)&&e.clientY>=top;
}
let lastCellTap=null;
$('gridBody').addEventListener('click',e=>{const el=e.target.closest('input[data-r][data-c]');if(!el)return;"""
assert s.count(marker) == 1, 'Expected cell click handler marker not found or ambiguous'
s = s.replace(marker, replacement, 1)

old_click_tail = """ const zw=box?Math.min(38,Math.max(22,box.width*.30)):0,zh=box?Math.min(38,Math.max(22,box.height*.48)):0,modeCorner=!!(box&&e.clientX>=box.right-zw&&e.clientY>=box.bottom-zh&&!e.target.closest('.fill-handle'));
 if(!same){lastCellTap={key,at:now};if($('keyboard').classList.contains('open'))hideKeyboard();if(document.activeElement===el)el.blur();e.preventDefault();return;}
 lastCellTap=null;if($('contextMenu').classList.contains('open'))closeMenu();
 if(modeCorner){fillMode=(fillMode+1)%3;paintSelection();if(document.activeElement===el)el.blur();e.preventDefault();return;}
 activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}if(state.columns[c]?.computed)hideKeyboard();else showKeyboard(el);
});"""
new_click_tail = """ const zw=box?Math.min(38,Math.max(22,box.width*.30)):0,zh=box?Math.min(38,Math.max(22,box.height*.48)):0,modeCorner=!!(box&&e.clientX>=box.right-zw&&e.clientY>=box.bottom-zh&&!e.target.closest('.fill-handle'));
 // In the lower screen zone, one tap edits any part of the cell; the zone follows the keyboard's real top edge.
 if(isCellInKeyboardZone(e)){
  lastCellTap=null;
  if(state.columns[c]?.computed){hideKeyboard();}
  else{activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}showKeyboard(el);}
  e.preventDefault();return;
 }
 if(!same){lastCellTap={key,at:now};if($('keyboard').classList.contains('open'))hideKeyboard();if(document.activeElement===el)el.blur();e.preventDefault();return;}
 lastCellTap=null;if($('contextMenu').classList.contains('open'))closeMenu();
 if(modeCorner){fillMode=(fillMode+1)%3;paintSelection();if(document.activeElement===el)el.blur();e.preventDefault();return;}
 activeInput=el;if(document.activeElement!==el){try{el.focus({preventScroll:true});}catch(_){el.focus();}}if(state.columns[c]?.computed)hideKeyboard();else showKeyboard(el);
});"""
assert s.count(old_click_tail) == 1, 'Expected cell click logic not found or ambiguous'
s = s.replace(old_click_tail, new_click_tail, 1)

old_glyph = '#keyboard .key-symbol-svg{width:calc(14px*var(--kb-scale,1))!important;height:calc(14px*var(--kb-scale,1))!important;max-width:calc(14px*var(--kb-scale,1))!important;max-height:calc(14px*var(--kb-scale,1))!important;}'
new_glyph = '#keyboard .key-symbol-svg{width:calc(13.3px*var(--kb-scale,1))!important;height:calc(13.3px*var(--kb-scale,1))!important;max-width:calc(13.3px*var(--kb-scale,1))!important;max-height:calc(13.3px*var(--kb-scale,1))!important;stroke-width:3.8!important;}'
assert s.count(old_glyph) == 1, 'Expected final glyph-size rule not found or ambiguous'
s = s.replace(old_glyph, new_glyph, 1)

s = s.replace("VERSION='2.8.42'", "VERSION='2.8.43'", 1)
g = re.sub(r'versionCode\\s+296\\b', 'versionCode 297', g, count=1)
g = re.sub(r'versionName\\s+["\\']2\\.8\\.42["\\']', 'versionName "2.8.43"', g, count=1)
html.write_text(s, encoding='utf-8')
gradle.write_text(g, encoding='utf-8')

assert "VERSION='2.8.43'" in s
assert re.search(r'versionCode\\s+297\\b', g)
assert 'versionName "2.8.43"' in g
assert "document.addEventListener('pointerdown',e=>{if(!$('contextMenu').contains(e.target))closeMenu();" in s
assert 'function isCellInKeyboardZone(e)' in s
assert 'vh-keyboardBaseSize()*keyboardScale-syncKeyboardLift()' in s
assert '13.3px*var(--kb-scale,1)' in s and 'stroke-width:3.8!important' in s
print('2.8.43 patch applied: outside-tap close, lower-zone single-tap edit, glyph refinement')
