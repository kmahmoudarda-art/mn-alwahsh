const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const out = process.argv[2]; const arg = process.argv.slice(3).map(Number);
  const spot = arg.length>0; const W=6; const N=600;
  const b = await chromium.launch();
  const jobs = [];
  for (let w=0; w<W; w++) jobs.push((async()=>{
    const p = await b.newPage({ viewport:{width:1080,height:1920} });
    await p.goto('file://'+path.resolve(__dirname,'captions_scene.html'));
    await p.waitForFunction('window.READY'); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(800);
    const list = spot ? arg.filter((_,i)=>i%W==w) : Array.from({length:(+process.env.END||N)-(+process.env.START||0)},(_,i)=>i+(+process.env.START||0)).filter(i=>i%W==w);
    for (const x of list) {
      const t = spot ? x : x/30;
      await p.evaluate(t=>window.renderAt(t), t);
      const name = spot ? `t_${t.toFixed(1)}.png` : `f_${String(x).padStart(6,'0')}.png`;
      await p.screenshot({ path: path.join(out,name), omitBackground:true });
    }
  })());
  await Promise.all(jobs); await b.close();
})();
