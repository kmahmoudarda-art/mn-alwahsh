// usage: node render.js <outDir> [list of times | all]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2];
  const arg = process.argv.slice(3);
  const FPS = 30, DUR = 34;
  const START = Number(process.env.START_FRAME || 0);
  const END = Number(process.env.END_FRAME || FPS*DUR);
  const times = arg.length && arg[0] !== 'all' ? arg.map(Number) : Array.from({length: END - START}, (_, i) => (i+START)/FPS);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(__dirname, 'scene.html'));
  await p.waitForFunction('window.READY && window.IMGS', null, { timeout: 30000 });
  await p.waitForTimeout(500);
  for (let i = 0; i < times.length; i++) {
    const t = times[i];
    await p.evaluate(t => window.renderAt(t), t);
    const name = arg.length && arg[0] !== 'all' ? `t_${t.toFixed(2)}.png` : `f_${String(i+START).padStart(4,'0')}.png`;
    await p.screenshot({ path: path.join(out, name), omitBackground: true });
  }
  await b.close();
})();
