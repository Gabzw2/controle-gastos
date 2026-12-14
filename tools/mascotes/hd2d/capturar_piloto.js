// Captura o piloto do Dragão Negro (pagina/piloto.html) com Playwright.
// Uso: node capturar_piloto.js   (saída em /mnt/project-files/mascotes-previas/piloto_negro/)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), cp = require('child_process');
const R = path.join(__dirname, 'pagina');
const OUT = '/mnt/project-files/mascotes-previas/piloto_negro';
const T = { '.html': 'text/html', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const f = path.join(R, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(R)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await new Promise(o => srv.listen(8767, '127.0.0.1', o));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto('http://127.0.0.1:8767/piloto.html?captura=1');
  await p.waitForFunction(() => window.pronto, null, { timeout: 120000 });
  const sec = async (id, nome) => { await (await p.$('#' + id)).screenshot({ path: `${OUT}/${nome}.png` }); };
  // t0 e t1: dois instantes (t1 cai no meio do ciclo dos estados e dos cenários)
  for (const [t, n] of [[0, 't0'], [1.2, 't1']]) {
    await p.evaluate(t => quadro(t), t);
    await p.screenshot({ path: `${OUT}/pagina_${n}.png`, fullPage: true });
  }
  await p.evaluate(() => quadro(1.2));
  await sec('estados', 'estados'); await sec('aura', 'aura_close'); await sec('cenarios', 'cenarios');
  // vídeo curto (opcional, se houver ffmpeg): 3 s da página a 20 fps, quadro a quadro
  let ff = false; try { cp.execSync('ffmpeg -version', { stdio: 'ignore' }); ff = true; } catch (e) {}
  if (ff) {
    const tmp = fs.mkdtempSync('/tmp/piloto_frames_');
    const N = 60;
    for (let i = 0; i < N; i++) { await p.evaluate(t => quadro(t), i / 20); await p.screenshot({ path: `${tmp}/${String(i).padStart(3, '0')}.png`, fullPage: true, scale: 'css' }); }
    cp.execSync(`ffmpeg -y -loglevel error -framerate 20 -i ${tmp}/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 23 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" ${OUT}/piloto.mp4`);
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  await b.close(); srv.close();
  console.log('ok', OUT);
})();
