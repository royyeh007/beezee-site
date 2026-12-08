const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const mode = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: mode === 'full' ? 2 : 1 });
  await p.goto('file:///home/claude/ad/' + (process.env.AD || 'ad_built.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  if (mode === 'full') {
    const OUT = process.env.OUT || 'frames'; fs.mkdirSync(OUT, { recursive: true });
    const total = await p.evaluate(() => window.TOTAL);
    const n = Math.round(total * 30);
    for (let i = 0; i < n; i++) {
      await p.evaluate((t) => window.render(t), i / 30);
      await p.screenshot({ path: `${OUT}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
    }
    console.log('frames', n);
  } else {
    const ts = process.argv.slice(3).map(Number);
    for (const t of ts) { await p.evaluate((t) => window.render(t), t); await p.screenshot({ path: `${process.env.OUT || '.'}/test_${t}.png` }); }
  }
  await b.close();
})();
