// Aside 브라우저 미실행 환경을 위한 Playwright 폴백 화면 촬영기.  node snap.js 페이지.html 저장폴더
const path = require('path');
function playwright() {
  try { return require('playwright'); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
  return require(path.join(require('child_process').execSync('npm root -g', { encoding: 'utf8' }).trim(), 'playwright'));
}
const { chromium } = playwright();
if (process.argv[2] === '--check') process.exit(require('fs').existsSync(chromium.executablePath()) ? 0 : 1);
(async () => {
  const [, , file, dir] = process.argv; const b = await chromium.launch(); let bad = 0;
  for (const [name, width, height] of [['PC', 1280, 800], ['폰', 390, 844]]) {
    const p = await b.newPage({ viewport: { width, height } }); const errors = [];
    p.on('pageerror', e => errors.push(e.message)); p.on('requestfailed', r => errors.push('불러오기 실패: ' + r.url().slice(0, 100)));
    await p.goto(require('url').pathToFileURL(path.resolve(file)).href); await p.waitForTimeout(500);
    const over = await p.evaluate(() => Math.max(0, document.documentElement.scrollWidth - innerWidth));
    await p.screenshot({ path: path.join(dir, `화면_${name}.png`), fullPage: true });
    console.log(`${name}: 가로 넘침 ${over}px, 오류 ${errors.length}건`, errors.join(' / ')); if (over > 0 || errors.length) bad = 1;
  }
  await b.close(); process.exit(bad);
})();
