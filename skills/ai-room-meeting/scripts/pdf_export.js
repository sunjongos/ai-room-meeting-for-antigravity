// HTML 파일을 A4 인쇄 최적화 PDF로 변환한다 (배경 그래픽·SVG 인포그래픽·한글 폰트 보존).
// 사용법: node pdf_export.js 입력.html 출력.pdf
const path = require('path');
const fs = require('fs');
function playwright() {
  try { return require('playwright'); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; }
  return require(path.join(require('child_process').execSync('npm root -g', { encoding: 'utf8' }).trim(), 'playwright'));
}
const { chromium } = playwright();
if (process.argv[2] === '--check') process.exit(fs.existsSync(chromium.executablePath()) ? 0 : 1);

(async () => {
  const [, , inHtml, outPdf] = process.argv;
  if (!inHtml || !outPdf) {
    console.error('Usage: node pdf_export.js <input.html> <output.pdf>');
    process.exit(2);
  }
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1120, height: 1580 } });
    await page.goto(require('url').pathToFileURL(path.resolve(inHtml)).href, { waitUntil: 'load' });
    await page.evaluate(async () => {
      document.body.classList.add('pdf-print-mode');
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    });
    await page.waitForTimeout(350);
    await page.pdf({
      path: path.resolve(outPdf),
      format: 'A4',
      printBackground: true,
      preferCSSPageSize: true,
      margin: { top: '12mm', right: '12mm', bottom: '14mm', left: '12mm' },
      displayHeaderFooter: true,
      headerTemplate: '<div></div>',
      footerTemplate: '<div style="width:100%;font-size:8.5px;color:#64748b;padding:0 12mm;display:flex;justify-content:space-between;font-family:sans-serif;"><span>Antigravity LUCA Executive Report · /ai-room-meeting</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>',
    });
  } finally {
    await browser.close();
  }
})();
