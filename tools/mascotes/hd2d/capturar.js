// Captura com Playwright: screenshots de cada personagem em todos os estados + quadros para GIF + checagem de grade de pixels
// Uso: SAIDA=/tmp/hd2d/capturas node capturar.js   (sobe um servidor estático em pagina/ e lê o formato v2: CEL 224, sprite.json versao 2)
const { chromium } = require('playwright');
const fs = require('fs');
const http = require('http');
const path = require('path');
const RAIZ = path.join(__dirname, 'pagina');
const TIPOS = { '.html': 'text/html', '.png': 'image/png', '.json': 'application/json', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const f = path.join(RAIZ, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+$/, '/index.html'));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});
const OUT = '' + (process.env.SAIDA || '/tmp/hd2d/capturas') + '';
(async () => {
  await new Promise(ok => srv.listen(8765, '127.0.0.1', ok));
  fs.mkdirSync(OUT + '/quadros', { recursive: true });
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  pg.on('console', m => console.log('[pagina]', m.text()));
  pg.on('pageerror', e => console.log('[ERRO pagina]', e.message));
  await pg.goto('http://127.0.0.1:8765/index.html?captura=1');
  await pg.waitForFunction(() => window.HD2D && window.HD2D.pronto(), null, { timeout: 30000 });
  const info = await pg.evaluate(() => HD2D.info());
  const estados = await pg.evaluate(() => HD2D.estados);
  const rel = { grade: {}, quadros: {} };
  for (const id of Object.keys(info)) {
    for (const e of estados) {
      const sel = { psicopato: e, dragao: e, foco: id };
      const dur = info[id].clipes[e].dur;
      // 1) checagem de nitidez: sem efeitos e sem fundo, todo pixel de arte deve virar um bloco 2x2 idêntico
      const chk = await pg.evaluate(([sel, id, dur]) => {
        const inf = HD2D.info()[id]; const C = inf.cel * inf.escala; const [x0, y0] = inf.pos;
        let ruins = 0, blocos = 0, corte = 0;
        for (let i = 0; i < 6; i++) {
          HD2D.render(dur * i / 6, Object.assign({}, sel, { fx: false, fundo: false }));
          const d = document.getElementById('palco').getContext('2d').getImageData(x0, y0, C, C).data;
          const S = inf.escala;
          for (let y = 0; y < C; y += S) for (let x = 0; x < C; x += S) {
            const k = (y * C + x) * 4, ks = []; for (let a = 0; a < S; a++) for (let b = 0; b < S; b++) ks.push(k + (a * C + b) * 4);
            blocos++;
            for (const kk of ks.slice(1)) if (d[kk] !== d[k] || d[kk + 1] !== d[k + 1] || d[kk + 2] !== d[k + 2]) { ruins++; break; }
          }
          // corte: algum pixel do personagem encostando na borda do quadro?
          for (let x = 0; x < C; x++) for (const y of [0, C - 1]) { const k = (y * C + x) * 4; if (Math.abs(d[k] - 0x3a) + Math.abs(d[k + 1] - 0x46) + Math.abs(d[k + 2] - 0x60) > 30) corte++; }
          for (let y = 0; y < C; y++) for (const x of [0, C - 1]) { const k = (y * C + x) * 4; if (Math.abs(d[k] - 0x3a) + Math.abs(d[k + 1] - 0x46) + Math.abs(d[k + 2] - 0x60) > 30) corte++; }
        }
        return { ruins, blocos, corte };
      }, [sel, id, dur]);
      rel.grade[`${id}/${e}`] = chk;
      // 2) quadros para GIF (com tudo ligado), 12 fps durante um ciclo (máx 4 s)
      const n = Math.min(48, Math.max(12, Math.round((dur + 0.12) * 12)));
      fs.mkdirSync(`${OUT}/quadros/${id}_${e}`, { recursive: true });
      for (let i = 0; i < n; i++) {
        const url = await pg.evaluate(([t, sel]) => { HD2D.render(t, sel); return document.getElementById('palco').toDataURL('image/png'); }, [i / 12, sel]);
        fs.writeFileSync(`${OUT}/quadros/${id}_${e}/${String(i).padStart(2, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
      }
      rel.quadros[`${id}/${e}`] = n;
      // 3) screenshot real da página no momento de destaque do estado
      const tDest = (await pg.evaluate(() => HD2D.acoes))[e] !== undefined ? (await pg.evaluate(() => HD2D.acoes))[e] * dur + 0.06 : dur * 0.4;
      await pg.evaluate(([t, sel]) => HD2D.render(t, sel), [e === 'falar' ? 1.6 : tDest, sel]);
      await pg.screenshot({ path: `${OUT}/${id}_${e}.png` });
    }
  }
  // cena com os dois juntos
  for (const [e1, e2, t] of [['idle', 'idle', 0.8], ['falar', 'feliz', 1.7], ['comemorar', 'bravo', 0.95]]) {
    await pg.evaluate(([e1, e2, t]) => HD2D.render(t, { psicopato: e1, dragao: e2 }), [e1, e2, t]);
    await pg.screenshot({ path: `${OUT}/cena_${e1}_${e2}.png` });
  }
  fs.writeFileSync(OUT + '/relatorio.json', JSON.stringify(rel, null, 1));
  console.log(JSON.stringify(rel.grade));
  await b.close(); srv.close();
})();
