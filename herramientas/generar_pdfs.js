// Convierte docs/informe.html y docs/triptico.html a PDF con Chromium (Playwright)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  for (const [f, opt] of [['informe', { format: 'Letter' }], ['triptico', { width: '11in', height: '8.5in' }]]) {
    await p.goto('file://' + path.resolve(__dirname, `../docs/${f}.html`)); await p.waitForLoadState('networkidle');
    await p.pdf({ path: path.resolve(__dirname, `../docs/${f}.pdf`), printBackground: true, preferCSSPageSize: true, ...opt });
  }
  await b.close();
})();
