// Renderiza el esquemático A3 a PNG (tema claro, escala 3).
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1400,height:900},deviceScaleFactor:3,colorScheme:'light'});
await p.goto('file://'+path.join(__dirname,'figuras','esquema_A3.html'));await p.waitForTimeout(800);
await (await p.$('#esqA3')).screenshot({path:path.join(__dirname,'figuras','esquema_A3.png')});await (await p.$('#esqIN')).screenshot({path:path.join(__dirname,'figuras','esquema_entrada.png')});await b.close();})();
