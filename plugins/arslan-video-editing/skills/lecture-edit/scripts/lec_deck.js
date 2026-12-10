// node lec_deck.js info | node lec_deck.js shots  -> renders every slide/step at 1920x1080
const fs = require('fs'), path = require('path');
const { L, DIR, openDeck } = require('./lec_browser');
(async () => {
  const { browser, page } = await openDeck();
  await new Promise(r => setTimeout(r, 800));
  const info = await page.evaluate(() => [...document.querySelectorAll('.slide')].map((s, i) => {
    let auto = 0; s.querySelectorAll('.step').forEach(el => { const n = el.getAttribute('data-s'); if (n) auto = Math.max(auto, +n); else auto++; });
    const txt = s.textContent.replace(/\s+/g, ' ').trim().slice(0, 700);
    return { i: i + 1, steps: auto, enter: s.getAttribute('data-enter'), txt };
  }));
  fs.writeFileSync(path.join(L, 'deck.json'), JSON.stringify(info, null, 1));
  if (process.argv[2] === 'info') { info.forEach(s => console.log(s.i, 'steps', s.steps, s.enter || '', '|', s.txt.slice(0, 150))); await browser.close(); return; }
  for (const s of info) {
    for (let t = 0; t <= s.steps; t++) {
      if (!(s.i === 1 && t === 0)) await page.keyboard.press('ArrowRight');
      await new Promise(r => setTimeout(r, t === 0 ? 1600 : 1500));
      await page.mouse.move(1919, 1079);
      await page.screenshot({ path: path.join(DIR, `s${String(s.i).padStart(2, '0')}_t${String(t).padStart(2, '0')}.png`) });
    }
  }
  console.log('shots done');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });

