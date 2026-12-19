const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path=require('path'),fs=require('fs');
(async()=>{
 const mode=process.argv[2],dur=+process.argv[3],out=process.argv[4],spot=process.argv.slice(5).map(Number);
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch();const W=spot.length?1:6;const N=Math.round(dur*30);
 await Promise.all(Array.from({length:W},(_,w)=>(async()=>{
  const p=await b.newPage({viewport:{width:1920,height:1080}});
  await p.goto('file://'+path.resolve(__dirname,'scene.html')+'#'+mode);
  await p.waitForFunction('window.READY');await p.waitForTimeout(800);
  const list=spot.length?spot:Array.from({length:N},(_,i)=>i).filter(i=>i%W==w);
  for(const x of list){const t=spot.length?x:x/30;await p.evaluate(t=>window.renderAt(t),t);
   await p.screenshot({path:path.join(out,spot.length?`t_${t.toFixed(1)}.png`:`f_${String(x).padStart(5,'0')}.png`)});}
 })()));
 await b.close();
})();
