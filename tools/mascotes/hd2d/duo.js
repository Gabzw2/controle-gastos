const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await pg.goto('http://127.0.0.1:8765/index.html?captura=1');
  await pg.waitForFunction(() => window.HD2D && window.HD2D.pronto());
  fs.mkdirSync('/tmp/hd2d/duo', { recursive: true }); let i = 0;
  const seq = [['idle','idle',3],['falar','pensar',4],['comemorar','feliz',3],['atencao','surpreso',2.5],['bravo','comemorar',3],['timido','acenar',3],['dormir','dormir',3]];
  for (const [a, c, d] of seq) for (let k = 0; k < d * 12; k++) {
    const url = await pg.evaluate(([t, a, c]) => { HD2D.render(t, { psicopato: a, dragao: c }); return document.getElementById('palco').toDataURL('image/jpeg', 0.95); }, [k / 12, a, c]);
    fs.writeFileSync(`/tmp/hd2d/duo/${String(i++).padStart(4, '0')}.jpg`, Buffer.from(url.split(',')[1], 'base64'));
  }
  await b.close(); console.log(i, 'quadros');
})();
