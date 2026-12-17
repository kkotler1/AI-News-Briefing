const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
 const dir=process.argv[2], photo=process.argv[3]||'grandma.jpg', scale=+process.argv[4]||1;
 let html=fs.readFileSync(path.join(dir,'shorts_thumbs.html'),'utf8').replaceAll('src="PHOTO"',`src="${photo}"`);
 fs.writeFileSync(path.join(dir,'_r.html'),html);
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:scale});
 await p.goto('file://'+path.join(dir,'_r.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
 for(const [id,name] of [['cold','short_cold-open'],['lang','short_foreign-language'],['opt','short_optimist']]){
   await (await p.$('#'+id)).screenshot({path:path.join(dir,`not-technical_thumb_${name}${scale==2?"_2160x3840":"_1080x1920"}.png`)});
 }
 await b.close();})();
