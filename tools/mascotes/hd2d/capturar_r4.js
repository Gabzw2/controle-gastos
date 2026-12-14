// Captura da prévia do piloto (rodada 4) com Playwright. Uso: node capturar_r4.js <pasta_saida>
// Gera pagina.png (página com o seletor de estação visível). As outras provas vêm do harness (VizR4Kt) e de
// montar_provas.py (folha das estações, tiras de andar/voar e o vídeo).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const R = path.join(__dirname, 'pagina');
const OUT = process.argv[2] || '/tmp/provas';
const T = { '.html': 'text/html', '.png': 'image/png', '.webm': 'video/webm', '.json': 'application/json', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const f = path.join(R, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(R)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await new Promise(o => srv.listen(8768, '127.0.0.1', o));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto('http://127.0.0.1:8768/piloto.html?captura=1');
  await p.waitForFunction(() => window.pronto, null, { timeout: 120000 });
  await p.evaluate(() => estacao('inverno'));
  await p.evaluate(() => escolher('casa', 'andar'));
  await p.evaluate(() => quadro(11));
  await p.screenshot({ path: `${OUT}/pagina.png` });
  console.log(JSON.stringify(await p.evaluate(() => estadoPagina())));
  await b.close(); srv.close();
})();
