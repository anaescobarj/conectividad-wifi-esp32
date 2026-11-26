// Renderiza los diagramas SVG/HTML de docs/diagramas.html a PNG (docs/figuras)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(__dirname, '../docs/diagramas.html'));
  for (const id of ['bloques', 'esquema', 'app', 'montaje'])
    await (await p.$('#' + id)).screenshot({ path: path.resolve(__dirname, `../docs/figuras/${id}.png`) });
  await b.close();
})();
