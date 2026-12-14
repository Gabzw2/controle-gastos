// Captura o piloto do Dragão Negro (pagina/piloto.html, rodada 2) com Playwright.
// Uso: node capturar_piloto.js   (saída em /mnt/project-files/mascotes-previas/piloto_negro_r2/)
// Gera: estados_1.png, estados_2.png, cenarios.png, seletor.png, tira_idle.png, piloto_r2.mp4
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), cp = require('child_process');
const R = path.join(__dirname, 'pagina');
const OUT = '/mnt/project-files/mascotes-previas/piloto_negro_r2';
const T = { '.html': 'text/html', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.json': 'application/json', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const f = path.join(R, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(R)) { r.writeHead(403); r.end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});

// roteiro do vídeo: [cenário, estado, segundos]; ~20 s a 20 fps
const ROTEIRO = [
  ['sem', 'idle', 2.0], ['sem', 'feliz', 1.6], ['sem', 'bravo', 1.4], ['sem', 'dormir', 1.6],
  ['trabalho', 'idle', 1.6], ['trabalho', 'feliz', 1.6], ['lazer', 'idle', 1.6], ['lazer_noite', 'idle', 1.6],
  ['casa', 'idle', 1.6], ['casa', 'feliz', 1.6], ['comer', 'idle', 1.6], ['comer', 'feliz', 1.6],
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await new Promise(o => srv.listen(8767, '127.0.0.1', o));
  const b = await chromium.launch();
  const url = 'http://127.0.0.1:8767/piloto.html?captura=1';

  // ---- imagens estáticas (alta resolução) ----
  const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 1.5 });
  p.on('pageerror', e => console.log('ERRO', e.message));
  await p.goto(url);
  await p.waitForFunction(() => window.pronto, null, { timeout: 120000 });

  await p.evaluate(() => modo('conjunto'));
  const grade = await p.$('#g-estados');
  for (const [t, n] of [[1.0, 'estados_1'], [2.3, 'estados_2']]) {
    await p.evaluate(t => quadro(t), t);
    await grade.screenshot({ path: `${OUT}/${n}.png` });
  }
  // cenários: só os "parado" (4 + lazer noite)
  await p.evaluate(() => quadro(1.5));
  await p.evaluate(() => document.querySelectorAll('#g-cen .cel').forEach(c => { if (!c.dataset.p.endsWith('_idle')) c.style.display = 'none'; }));
  await p.evaluate(() => quadro(1.5));
  await (await p.$('#g-cen')).screenshot({ path: `${OUT}/cenarios.png` });
  await p.evaluate(() => document.querySelectorAll('#g-cen .cel').forEach(c => { c.style.display = ''; }));

  // seletor: palco com Comer + Feliz, um instante depois do pulo
  await p.evaluate(() => modo('palco'));
  await p.evaluate(() => quadro(10));
  await p.evaluate(() => escolher('comer', 'feliz'));
  await p.evaluate(() => quadro(10.45));
  await p.screenshot({ path: `${OUT}/seletor.png` });
  // combinação que não existe: aviso
  await p.evaluate(() => escolher('casa', 'bravo'));
  await p.evaluate(() => quadro(10.6));
  await p.screenshot({ path: `${OUT}/seletor_aviso.png` });
  await p.close();

  // ---- tira do idle: 8 quadros a cada 0,4 s (cauda, asas e peito se mexendo) ----
  cp.execFileSync('python3', ['-I', '-c', `
from PIL import Image
D='${R}/piloto/estados/idle/'
fr=[Image.open(D+'%03d.webp'%(i*8)).convert('RGB').crop((110,110,530,590)) for i in range(8)]
w,h=fr[0].size
s=0.6
fr=[f.resize((int(w*s),int(h*s)),Image.LANCZOS) for f in fr]
w,h=fr[0].size
o=Image.new('RGB',(w*8,h))
for i,f in enumerate(fr): o.paste(f,(i*w,0))
o.save('${OUT}/tira_idle.png')
`]);

  // ---- vídeo: roteiro pelo seletor, quadro a quadro, ffmpeg ----
  let ff = false; try { cp.execSync('ffmpeg -version', { stdio: 'ignore' }); ff = true; } catch (e) {}
  if (ff) {
    const v = await b.newPage({ viewport: { width: 1280, height: 780 }, deviceScaleFactor: 1 });
    v.on('pageerror', e => console.log('ERRO', e.message));
    await v.goto(url);
    await v.waitForFunction(() => window.pronto, null, { timeout: 120000 });
    const tmp = fs.mkdtempSync('/tmp/piloto_frames_');
    let n = 0, Tg = 0;
    for (const [c, e, d] of ROTEIRO) {
      await v.evaluate(([c, e, t]) => { return quadro(t).then(() => escolher(c, e)); }, [c, e, Tg]);
      const N = Math.round(d * 20);
      for (let k = 0; k < N; k++) {
        await v.evaluate(t => quadro(t), Tg + k / 20);
        await v.screenshot({ path: `${tmp}/${String(n++).padStart(4, '0')}.png` });
      }
      Tg += d;
    }
    cp.execSync(`ffmpeg -y -loglevel error -framerate 20 -i ${tmp}/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 23 -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" ${OUT}/piloto_r2.mp4`);
    fs.rmSync(tmp, { recursive: true, force: true });
    console.log('video', n, 'quadros');
  }
  await b.close(); srv.close();
  console.log('ok', OUT);
})();
