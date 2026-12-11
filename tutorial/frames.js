// node frames.js <html> full|<t1> <t2> ...   (OUT=dir)
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const [file, mode, ...ts] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: mode === 'full' ? 2 : 1 });
  await p.goto('file://' + path.resolve(file));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const OUT = process.env.OUT || 'frames'; fs.mkdirSync(OUT, { recursive: true });
  if (mode === 'full') {
    const n = Math.round(await p.evaluate(() => window.TOTAL) * 30);
    for (let i = 0; i < n; i++) { await p.evaluate((t) => window.render(t), i / 30); await p.screenshot({ path: `${OUT}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 }); }
    console.log('frames', n);
  } else {
    for (const t of [mode, ...ts].map(Number)) { await p.evaluate((t) => window.render(t), t); await p.screenshot({ path: `${OUT}/t_${t}.png` }); }
  }
  await b.close();
})();
