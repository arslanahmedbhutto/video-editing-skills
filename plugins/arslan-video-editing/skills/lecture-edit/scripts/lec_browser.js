// shared by lec_deck.js and lec_extra.js: reads project.json and opens the deck in Edge or Chrome
// puppeteer-core is looked up in the project folder first: run `npm i puppeteer-core` there
const fs = require('fs'), path = require('path');
const { pathToFileURL } = require('url');
const PROJECT = path.resolve(process.env.LEC_PROJECT || '.');
const puppeteer = require(require.resolve('puppeteer-core', { paths: [PROJECT, __dirname] }));
const CFG = JSON.parse(fs.readFileSync(path.join(PROJECT, 'project.json'), 'utf8'));
const L = path.join(PROJECT, 'lec'), DIR = path.join(L, 'deck'); fs.mkdirSync(DIR, { recursive: true });
const BROWSERS = [process.env.BROWSER_PATH, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
async function openDeck() {
  const executablePath = BROWSERS.find(p => p && fs.existsSync(p));
  if (!executablePath) throw new Error('No Edge or Chrome found: set BROWSER_PATH');
  const browser = await puppeteer.launch({ executablePath, headless: 'new', args: ['--allow-file-access-from-files', '--hide-scrollbars', '--force-color-profile=srgb'] });
  const page = await browser.newPage();
  page.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(path.join(PROJECT, CFG.deck)).href + '#rec', { waitUntil: 'networkidle0' });
  await page.evaluate(async () => { await document.fonts.ready; window.dispatchEvent(new Event('resize')); });
  return { browser, page };
}
module.exports = { CFG, L, DIR, openDeck };
