// captures clicked states of interactive slides (quiz answers, checks) listed in project.json "clicks":
//   { "slide": 12, "step": 2, "actions": [ { "click": ".opt[data-ok='1']", "index": 0, "save": "s12_t03" }, { "key": "ArrowRight", "save": "s12_t04" } ] }
const fs = require('fs'), path = require('path');
const { CFG, L, DIR, openDeck } = require('./lec_browser');
const info = JSON.parse(fs.readFileSync(path.join(L, 'deck.json')));
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const { browser, page } = await openDeck();
  const go = async (slide, step) => {
    await page.keyboard.press('Home'); await wait(300);
    let n = step; for (let j = 0; j < slide - 1; j++) n += info[j].steps + 1;
    for (let i = 0; i < n; i++) await page.keyboard.press('ArrowRight');
    await wait(1600);
  };
  const shot = async name => { await page.mouse.move(1919, 1079); await wait(1300); await page.screenshot({ path: path.join(DIR, name + '.png') }); console.log(name); };
  const click = async (sel, i = 0) => page.evaluate((s, i) => document.querySelectorAll('.slide.active ' + s)[i].click(), sel, i);
  for (const c of CFG.clicks || []) {
    await go(c.slide, c.step);
    for (const a of c.actions) { if (a.key) await page.keyboard.press(a.key); else await click(a.click, a.index || 0); if (a.save) await shot(a.save); }
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
