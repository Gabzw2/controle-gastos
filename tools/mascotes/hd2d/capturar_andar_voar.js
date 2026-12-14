// Captura Andar e Voar do Dragão Negro (pagina/piloto.html) com Playwright, quadro a quadro (a página roda em modo ?captura=1,
// o relógio da prévia é comandado daqui: window.quadro(t), window.escolher, window.direcao, window.velocidade, window.legenda).
// Uso: node capturar_andar_voar.js   (saída em /mnt/project-files/mascotes-previas/piloto_negro_andar_voar/)
// Gera: andar_voar.mp4 (~28 s, H.264 yuv420p, 30 fps, legendas na própria página) e pagina.png (os controles).
// As tiras (tira_andar.png, tira_voar.png) saem de tira_andar_voar.py (usam os quadros PNG do harness e feet.json).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), cp = require('child_process');
const R = path.join(__dirname, 'pagina');
const OUT = '/mnt/project-files/mascotes-previas/piloto_negro_andar_voar';
const T = { '.html': 'text/html', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const f = path.join(R, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(R)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});

const FPS = 30;
// roteiro: [legenda, cenário, estado, direção, velocidade, segundos de vídeo, pedir virada para (opcional)]
const ROTEIRO = [
  ['Andar à direita · 1x', 'sem', 'andar', 'd', 1, 3.6, null],
  ['Câmera lenta 0.25x · o pé de apoio fica parado no chão', 'sem', 'andar', 'd', 0.25, 3.4, null],
  ['Troca de direção: flip com pulinho', null, 'andar', null, 1, 1.9, 'e'],
  ['Andar à esquerda · 1x', null, 'andar', null, 1, 2.6, null],
  ['Voar à direita · 1x (2 batidas + planeio)', 'sem', 'voar', 'd', 1, 3.6, null],
  ['Voar em câmera lenta 0.25x · descida rápida, corpo sobe', 'sem', 'voar', 'd', 0.25, 3.6, null],
  ['Troca de direção em voo', null, 'voar', null, 1, 2.4, 'e'],
  ['Voo à esquerda · 1x', null, 'voar', null, 1, 2.0, null],
  ['Andar no cenário Lazer (tarde)', 'lazer', 'andar', 'e', 1, 2.6, null],
  ['Voo com cenário Lazer (tarde)', 'lazer', 'voar', 'e', 1, 3.6, 'd'],
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await new Promise(o => srv.listen(8768, '127.0.0.1', o));
  const b = await chromium.launch();
  const url = 'http://127.0.0.1:8768/piloto.html?captura=1';

  // ---- pagina.png: a página com os controles (Voar, Lazer, câmera lenta) ----
  const p = await b.newPage({ viewport: { width: 1400, height: 860 }, deviceScaleFactor: 1.5 });
  p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto(url);
  await p.waitForFunction(() => window.pronto, null, { timeout: 120000 });
  await p.evaluate(() => { velocidade(0.25); direcao('d'); return escolher('lazer', 'voar'); });
  await p.evaluate(() => quadro(0.55));
  await p.screenshot({ path: `${OUT}/pagina.png` });
  await p.close();

  // ---- vídeo ----
  const v = await b.newPage({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 1 });
  v.on('pageerror', e => console.log('ERRO', e.message));
  await v.goto(url);
  await v.waitForFunction(() => window.pronto, null, { timeout: 120000 });
  const tmp = fs.mkdtempSync('/tmp/av_frames_');
  let n = 0, t = 0;
  for (const [leg, cen, est, dir, vel, dur, vira] of ROTEIRO) {
    await v.evaluate(([leg, cen, est, dir, vel]) => {
      legenda(leg); velocidade(vel);
      const e = estadoPagina();
      if (dir) direcao(dir, true);                       // direção inicial imediata (sem virada)
      const c = cen || e.cen, s = est || e.est;
      if (c !== e.cen || s !== e.est || (dir && dir !== e.dir)) return escolher(c, s); // só recomeça o clipe se mudou
    }, [leg, cen, est, dir, vel]);
    if (vira) await v.evaluate(d => direcao(d), vira);   // pedido de virada: espera o ponto de emenda e toca o flip
    const N = Math.round(dur * FPS);
    for (let k = 0; k < N; k++) {
      t += vel / FPS;
      await v.evaluate(tt => quadro(tt), t);
      await v.screenshot({ path: `${tmp}/${String(n++).padStart(5, '0')}.png` });
    }
  }
  cp.execSync(`ffmpeg -y -loglevel error -framerate ${FPS} -i ${tmp}/%05d.png -c:v libx264 -pix_fmt yuv420p -crf 22 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" ${OUT}/andar_voar.mp4`);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log('video', n, 'quadros', (n / FPS).toFixed(1), 's');
  await b.close(); srv.close();
  console.log('ok', OUT);
})();
