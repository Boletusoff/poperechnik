from pathlib import Path
import re,sys
root=Path(sys.argv[1])
hp=root/'app/src/main/assets/www/index.html'
jp=root/'app/src/main/java/ru/poperechnik/app/MainActivity.java'
gp=root/'app/build.gradle'
h=hp.read_text(encoding='utf-8'); j=jp.read_text(encoding='utf-8'); g=gp.read_text(encoding='utf-8')
old1='''    private static Document parseXml(byte[] bytes) throws Exception {DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();f.setNamespaceAware(true);f.setFeature("http://apache.org/xml/features/disallow-doctype-decl",true);f.setFeature("http://xml.org/sax/features/external-general-entities",false);f.setFeature("http://xml.org/sax/features/external-parameter-entities",false);return f.newDocumentBuilder().parse(new ByteArrayInputStream(bytes));}'''
old2='''    private static Document parse(byte[] bytes)throws Exception{DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();f.setNamespaceAware(true);f.setFeature("http://apache.org/xml/features/disallow-doctype-decl",true);f.setFeature("http://xml.org/sax/features/external-general-entities",false);f.setFeature("http://xml.org/sax/features/external-parameter-entities",false);f.setXIncludeAware(false);f.setExpandEntityReferences(false);return f.newDocumentBuilder().parse(new ByteArrayInputStream(bytes));}'''
helper='''    private static void setXmlFeatureIfSupported(DocumentBuilderFactory f,String n,boolean v){try{f.setFeature(n,v);}catch(Exception ignored){}}\n    private static void setXmlAttributeIfSupported(DocumentBuilderFactory f,String n,String v){try{f.setAttribute(n,v);}catch(Exception ignored){}}\n    private static Document secureXmlDocument(byte[] bytes)throws Exception{\n        DocumentBuilderFactory f=DocumentBuilderFactory.newInstance();f.setNamespaceAware(true);\n        setXmlFeatureIfSupported(f,javax.xml.XMLConstants.FEATURE_SECURE_PROCESSING,true);\n        setXmlFeatureIfSupported(f,"http://apache.org/xml/features/disallow-doctype-decl",true);\n        setXmlFeatureIfSupported(f,"http://xml.org/sax/features/external-general-entities",false);\n        setXmlFeatureIfSupported(f,"http://xml.org/sax/features/external-parameter-entities",false);\n        setXmlFeatureIfSupported(f,"http://apache.org/xml/features/nonvalidating/load-external-dtd",false);\n        setXmlAttributeIfSupported(f,"http://javax.xml.XMLConstants/property/accessExternalDTD","");\n        setXmlAttributeIfSupported(f,"http://javax.xml.XMLConstants/property/accessExternalSchema","");\n        try{f.setXIncludeAware(false);}catch(Exception ignored){}\n        try{f.setExpandEntityReferences(false);}catch(Exception ignored){}\n        javax.xml.parsers.DocumentBuilder b=f.newDocumentBuilder();\n        b.setEntityResolver((publicId,systemId)->{throw new org.xml.sax.SAXException("External XML entities are disabled.");});\n        return b.parse(new ByteArrayInputStream(bytes));\n    }\n    private static Document parseXml(byte[] bytes)throws Exception{return secureXmlDocument(bytes);}'''
assert old1 in j and old2 in j, 'XML parser source mismatch'
j=j.replace(old1,helper).replace(old2,'    private static Document parse(byte[] bytes)throws Exception{return secureXmlDocument(bytes);}')
start='let activeTouchPointers=new Set(),touchSelectionBefore=null,activeTouchPoints=new Map(),threeFingerGesture=null;'
end="document.addEventListener('pointerup',releaseTouchPointer,true);document.addEventListener('pointercancel',releaseTouchPointer,true);"
a=h.find(start); b=h.find(end,a)
assert a>=0 and b>=0, 'table gesture block missing'
b+=len(end)
gesture='''let keyboardTouchPointers=new Map(),keyboardResizeGesture=null,keyboardBaseHeight=null,keyboardScale=1;
function keyboardBaseSize(){if(!keyboardBaseHeight){const vh=window.innerHeight||800;keyboardBaseHeight=Math.max(250,Math.min(vh*.42,330));}return keyboardBaseHeight;}
function applyKeyboardScale(height){const base=keyboardBaseSize(),next=Math.max(base*.5,Math.min(base,height));keyboardScale=next/base;const kb=$('keyboard');if(kb)kb.style.setProperty('--kb-current-height',next.toFixed(1)+'px');document.body.style.setProperty('--kb-current-height',next.toFixed(1)+'px');kb?.style.setProperty('--kb-scale',keyboardScale.toFixed(4));syncGridKeyboardInset();}
document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'||!e.target.closest?.('#keyboard'))return;keyboardTouchPointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(keyboardTouchPointers.size===3){const ys=[...keyboardTouchPointers.values()].map(p=>p.y),avg=ys.reduce((a,b)=>a+b,0)/ys.length,kb=$('keyboard');keyboardResizeGesture={startY:avg,startHeight:kb?kb.getBoundingClientRect().height:keyboardBaseSize(),changed:false};e.preventDefault();e.stopImmediatePropagation();}},{capture:true,passive:false});
document.addEventListener('pointermove',e=>{if(e.pointerType!=='touch'||!keyboardTouchPointers.has(e.pointerId))return;keyboardTouchPointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(!keyboardResizeGesture||keyboardTouchPointers.size!==3)return;e.preventDefault();e.stopImmediatePropagation();const ys=[...keyboardTouchPointers.values()].map(p=>p.y),avg=ys.reduce((a,b)=>a+b,0)/ys.length;applyKeyboardScale(keyboardResizeGesture.startHeight+keyboardResizeGesture.startY-avg);keyboardResizeGesture.changed=true;},{capture:true,passive:false});
const releaseKeyboardTouch=e=>{if(e.pointerType!=='touch')return;keyboardTouchPointers.delete(e.pointerId);if(keyboardTouchPointers.size<3&&keyboardResizeGesture){if(keyboardResizeGesture.changed)toast('Высота клавиатуры изменена.');keyboardResizeGesture=null;}if(keyboardTouchPointers.size===0)keyboardResizeGesture=null;};
document.addEventListener('pointerup',releaseKeyboardTouch,true);document.addEventListener('pointercancel',releaseKeyboardTouch,true);'''
h=h[:a]+gesture+h[b:]
oldshow="function showKeyboard(el){if(!el||!el.isConnected)el=cellInput(state.active.r,state.active.c);if(!el)return;activeInput=el;setKeyboardPage(1);$('keyboard').classList.add('open');document.body.classList.add('kb-open');syncGridKeyboardInset();setTimeout(()=>ensureCellVisible(el),80);if(window.AndroidInput)AndroidInput.setNumericFocused(true);}"
newshow="function showKeyboard(el){if(!el||!el.isConnected)el=cellInput(state.active.r,state.active.c);if(!el)return;activeInput=el;const kb=$('keyboard');if(!keyboardBaseHeight){keyboardBaseSize();applyKeyboardScale(keyboardBaseHeight);}setKeyboardPage(1);kb.classList.add('open');document.body.classList.add('kb-open');syncGridKeyboardInset();setTimeout(()=>ensureCellVisible(el),80);if(window.AndroidInput)AndroidInput.setNumericFocused(true);}"
assert oldshow in h, 'showKeyboard source mismatch'
h=h.replace(oldshow,newshow)
# Replace the old multi-field stamp with the requested clean page-number stamp.
fa=h.find('function drawingFrameAndStampSvg(){')
fb=h.find('\n\nfunction updateProfile()',fa)
assert fa>=0 and fb>fa, 'drawing frame function not found'
frame='''function drawingFrameAndStampSvg(){const k=1200/297,left=20*k,edge=5*k,right=1200-edge,bottom=848.53-edge,stampW=185*k,stampH=55*k,sx=right-stampW,sy=bottom-stampH;const n=Math.max(1,Number(profileSheetMeta.number)||1),total=Math.max(1,Number(profileSheetMeta.total)||1);const label='Лист '+n+' из '+total;return '<g id="drawing-frame" fill="none" stroke="#111" stroke-width="2.2"><rect x="'+left.toFixed(2)+'" y="'+edge.toFixed(2)+'" width="'+(right-left).toFixed(2)+'" height="'+(bottom-edge).toFixed(2)+'"/><rect x="'+sx.toFixed(2)+'" y="'+sy.toFixed(2)+'" width="'+stampW.toFixed(2)+'" height="'+stampH.toFixed(2)+'"/></g><text x="'+(sx+stampW/2).toFixed(2)+'" y="'+(sy+stampH/2+9).toFixed(2)+'" text-anchor="middle" fill="#111" font-family="GOST Type B,Arial,sans-serif" font-size="32">'+label+'</text>'; }'''
h=h[:fa]+frame+h[fb:]
oldcancel='<button class="tool" data-cancel>Отмена</button><button class="tool primary" id="printBatchConfirm"'
newcancel='<button class="tool print-batch-cancel" data-cancel><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 5 3 12l7 7M4 12h16"/></svg><span>Отмена</span></button><button class="tool primary" id="printBatchConfirm"'
assert oldcancel in h, 'batch cancel button markup not found'
h=h.replace(oldcancel,newcancel,1)
css='''\n/* 2.8.35 responsive keyboard scaling and modal stacking */\nbody.kb-open{padding-bottom:calc(var(--kb-current-height,min(42vh,330px)) + env(safe-area-inset-bottom) + 10px)!important;}\n#keyboard{height:var(--kb-current-height,min(42vh,330px))!important;min-height:0!important;left:0!important;right:0!important;bottom:0!important;}\n#keyboard button{font-size:calc(clamp(18px,4.8vw,29px)*var(--kb-scale,1))!important;}\n#keyboard .kb-page-one button,#keyboard .kb-side button{font-size:calc(clamp(36px,9.6vw,58px)*var(--kb-scale,1))!important;}\n#keyboard .kb-page-two button{font-size:calc(clamp(30px,8vw,46px)*var(--kb-scale,1))!important;}\n#keyboard button[data-key="done"]{font-size:calc(clamp(60px,14vw,84px)*var(--kb-scale,1))!important;}\n#keyboard .key-symbol-svg{width:20px!important;height:20px!important;max-width:20px!important;max-height:20px!important;}\n#keyboard .memory-screen{flex:0 0 auto!important;height:auto!important;max-height:none!important;transform:none!important;}\n#modalBack:has(#modal.print-batch-modal){z-index:140!important;}\n#profilePrintButton,#profilePreviewClose,.profile-preview-navigation{top:58px!important;}\n#modal .modal-actions .print-batch-cancel{background:#dce2e6!important;color:#52616b!important;border-color:#c5cfd5!important;}
#modal .modal-actions .print-batch-cancel{display:inline-flex!important;align-items:center!important;gap:6px!important;}
#modal .modal-actions .print-batch-cancel svg{width:20px!important;height:20px!important;flex:0 0 20px!important;fill:none!important;stroke:#fff!important;stroke-width:2.4!important;stroke-linecap:round!important;stroke-linejoin:round!important;}\n'''
assert '/* 2.8.35 responsive keyboard scaling and modal stacking */' not in h
h=h.replace('</style>\n\n</head>',css+'</style>\n\n</head>')
h=h.replace("VERSION='2.8.34'","VERSION='2.8.35'")
assert re.search(r'versionCode\s+288\b',g) and "versionName '2.8.34'" in g
g=re.sub(r'versionCode\s+288\b','versionCode 289',g)
g=g.replace("versionName '2.8.34'","versionName '2.8.35'")
hp.write_text(h,encoding='utf-8');jp.write_text(j,encoding='utf-8');gp.write_text(g,encoding='utf-8')
# Make the existing groups of three soil-hatch strokes under the header profile clearer.
asset=root/'app/src/main/assets/www/header-poperechnik-silver.png'
if asset.exists():
    from PIL import Image,ImageDraw
    im=Image.open(asset).convert('RGBA'); draw=ImageDraw.Draw(im)
    for group in range(11):
        x=1402+group*52
        for offset in (0,7,14):
            draw.line((x+offset,291,x+offset+12,275),fill=(218,221,227,255),width=3)
    im.save(asset)
print('2.8.35 patch applied')
