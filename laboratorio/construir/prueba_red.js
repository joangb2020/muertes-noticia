// prueba_red.js: maneja Laboratorio_Muertes_Noticia_v4.html en Chrome sin ventana por el protocolo de depuración
// (puntero, clics y teclas reales) y toma capturas de las nueve piezas.
//  1. Cifras en vivo frente al registro: NODF observado con la máscara de la red, juguete (188, 55,38, 60,19, 24),
//     familia (Holm 3, Bonferroni 3), barajas por año cerca de la media del nulo del artículo.
//  2. Interacción: clic en una celda del juguete y vuelta atrás, botones, deslizador, teclas 1 a 9 y N.
//  3. Ningún panel lateral con desborde a 1600 por 900 y a 1280 por 720, en tema oscuro y claro.
//  4. Autoprueba (#1x) sin aviso de error y consola sin errores de JavaScript.
// Uso: node prueba_red.js [carpeta de capturas] [perfil temporal de Chrome]
// Termina con código 1 si algo falla. Chrome se busca en su ruta habitual de Windows o en la variable CHROME.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const lab = path.dirname(__dirname);
const html = path.join(lab, 'Laboratorio_Muertes_Noticia_v4.html');
const url = 'file:///' + html.split(path.sep).join('/');
const sal = path.resolve(process.argv[2] || path.join(lab, 'capturas')); fs.mkdirSync(sal, { recursive: true });
const perfil = path.resolve(process.argv[3] || path.join(require('os').tmpdir(), 'lab_red_perfil'));
const puerto = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn(process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--no-first-run', '--no-default-browser-check',
  '--disable-extensions', '--disable-gpu', '--hide-scrollbars', '--user-data-dir=' + perfil, '--remote-debugging-port=' + puerto, '--window-size=1600,900', 'about:blank'], { stdio: 'ignore' });
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const errores = [], fallos = [], notas = [];
const ok = (c, t) => { (c ? notas : fallos).push((c ? 'BIEN ' : 'FALLA ') + t); };
const cerca = (a, b, tol) => Math.abs(a - b) <= tol;
(async () => {
  let ws = null;
  try {
    let pag = null;
    for (let i = 0; i < 40 && !pag; i++) { await espera(250); try { pag = (await (await fetch('http://127.0.0.1:' + puerto + '/json')).json()).find((t) => t.type === 'page'); } catch (e) { /* aún no */ } }
    if (!pag) throw new Error('Chrome no respondió');
    ws = new WebSocket(pag.webSocketDebuggerUrl);
    await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
    let id = 0; const pend = new Map();
    ws.onmessage = (m) => {
      const d = JSON.parse(m.data);
      if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); }
      if (d.method === 'Runtime.exceptionThrown') errores.push(d.params.exceptionDetails.text + ' ' + JSON.stringify(d.params.exceptionDetails.exception || {}).slice(0, 300));
      if (d.method === 'Runtime.consoleAPICalled' && (d.params.type === 'error' || d.params.type === 'warning')) errores.push('consola: ' + JSON.stringify(d.params.args).slice(0, 300));
      if (d.method === 'Log.entryAdded' && d.params.entry.level === 'error') errores.push('log: ' + d.params.entry.text.slice(0, 300));
    };
    const cdp = (method, params) => new Promise((r) => { const k = ++id; pend.set(k, r); ws.send(JSON.stringify({ id: k, method, params: params || {} })); });
    await cdp('Runtime.enable'); await cdp('Page.enable'); await cdp('Log.enable');
    const ev = async (expr) => { const r = await cdp('Runtime.evaluate', { expression: expr, returnByValue: true }); if (r.result.exceptionDetails) errores.push('evaluate: ' + expr.slice(0, 80) + ' -> ' + r.result.exceptionDetails.text); return r.result.result ? r.result.result.value : undefined; };
    const tam = (w, h) => cdp('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
    const ir = async (hash, ms) => { await cdp('Page.navigate', { url: 'about:blank' }); await espera(200); await cdp('Page.navigate', { url: url + hash }); await espera(ms || 1500); };
    const foto = async (nombre) => { const r = await cdp('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(sal, nombre + '.png'), Buffer.from(r.result.data, 'base64')); };
    const raton = (type, x, y, extra) => cdp('Input.dispatchMouseEvent', Object.assign({ type, x, y, button: 'none', pointerType: 'mouse' }, extra || {}));
    const clic = async (x, y) => { await raton('mouseMoved', x, y); await raton('mousePressed', x, y, { button: 'left', buttons: 1, clickCount: 1 }); await raton('mouseReleased', x, y, { button: 'left', clickCount: 1 }); };
    const tecla = async (k) => { await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key: k, text: k }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key: k }); };
    const centro = (sel) => ev('(function(){var r=document.querySelector(' + JSON.stringify(sel) + ').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2];})()');
    const pulsar = async (sel) => { const c = await centro(sel); await clic(c[0], c[1]); };
    const diag = async () => JSON.parse(await ev('document.getElementById("diag").textContent') || '{}');
    const txt = (i) => ev('document.getElementById(' + JSON.stringify(i) + ').textContent');
    const desborde = () => ev('(function(){var s=document.querySelector(".pieza.activa"),l=s.querySelector(".lado"),h=document.querySelector("header.top");' +
      'return {lado:l.scrollHeight-l.clientHeight,ancho:document.documentElement.scrollWidth-document.documentElement.clientWidth,cab:h.scrollWidth-h.clientWidth};})()');

    // 1. capturas y desborde: nueve piezas, dos tamaños, dos temas
    for (const [w, h] of [[1600, 900], [1280, 720]]) {
      await tam(w, h);
      for (const tema of ['o', 'c']) {
        for (let k = 1; k <= 9; k++) {
          await ir('#' + k + (k === 2 || k === 3 ? 'd' : '') + (tema === 'c' ? 'c' : ''), k === 1 ? 4500 : (k === 3 ? 6000 : 1800));
          const d = await desborde();
          ok(d.lado <= 1 && d.ancho <= 0 && d.cab <= 1, w + 'x' + h + ' tema ' + (tema === 'c' ? 'claro' : 'oscuro') + ' pieza ' + k + ': desborde ' + JSON.stringify(d));
          await foto('p' + k + '_' + (tema === 'c' ? 'claro' : 'oscuro') + '_' + w + 'x' + h);
        }
      }
      // notas para quien presenta (N) en la pieza 8: el panel no debe desbordar
      await ir('#8n', 1500); const dn = await desborde();
      ok(dn.lado <= 1, w + 'x' + h + ' pieza 8 con notas (N): desborde ' + JSON.stringify(dn));
      await foto('p8_notas_' + w + 'x' + h);
    }

    // 2. cifras en vivo e interacción, a 1280 por 720
    await tam(1280, 720);
    await ir('#1', 4500);
    let b = (await diag()).base;
    ok(b && cerca(b.nodfObs, 56.2109, 0.0005), 'NODF observado en la página (máscara de la red): ' + (b && b.nodfObs));
    for (const k of ['8', '9', '7', '2']) { await tecla(k); await espera(500); const a = await ev('document.querySelector(".pieza.activa").id'); ok(a === 'p' + k, 'tecla ' + k + ' abre ' + a); }
    // pieza 2: 200 barajas dentro de cada año
    await pulsar('#b2cien'); await espera(9000);
    let p2 = (await diag()).p2;
    ok(p2 && p2.n >= 200 && cerca(p2.media, 56.97, 0.35), 'pieza 2: ' + JSON.stringify(p2));
    await foto('p2_barajas_1280x720');
    // pieza 7: juguete con clics reales
    await tecla('7'); await espera(700);
    let p7 = (await diag()).p7;
    ok(p7 && p7.matrices === 188 && cerca(p7.media, 55.3848, 0.0001) && cerca(p7.nodf, 60.1852, 0.0001) && p7.llegan === 24 && p7.articulo, 'pieza 7 al abrir: ' + JSON.stringify(p7));
    const r7 = await ev('(function(){var r=document.getElementById("c7").getBoundingClientRect();return [r.left,r.top,r.width,r.height];})()');
    // la celda (fila A, víctima 1) se ubica con la misma geometría de la pieza: se busca por barrido del puntero
    let pos = null;
    for (let y = 0.08; y < 0.6 && !pos; y += 0.01) for (let x = 0.1; x < 0.9 && !pos; x += 0.01) {
      await raton('mouseMoved', r7[0] + x * r7[2], r7[1] + y * r7[3]);
      const t = await ev('document.getElementById("tip").style.display==="block"?document.getElementById("tip").textContent:""');
      if (t.indexOf('Víctima 3, medio C') === 0) pos = [r7[0] + x * r7[2], r7[1] + y * r7[3]];
    }
    ok(!!pos, 'pieza 7: el puntero encuentra la celda víctima 3, medio C');
    if (pos) {
      await clic(pos[0], pos[1]); await espera(400);
      const q = (await diag()).p7;
      ok(q && !q.articulo && q.nodf !== p7.nodf, 'pieza 7 tras un clic: ' + JSON.stringify(q));
      await foto('p7_tras_clic_1280x720');
      await clic(pos[0], pos[1]); await espera(400);
      const q2 = (await diag()).p7;
      ok(q2 && q2.articulo && q2.matrices === 188, 'pieza 7 tras el segundo clic vuelve a la matriz del artículo');
    }
    await pulsar('#b7par'); await espera(400);
    const f7 = await txt('l7frase');
    ok(/100 × 2\/2 = 100/.test(f7), 'pieza 7, primer par: ' + f7.slice(0, 140));
    await foto('p7_par_1280x720');
    await pulsar('#b7otra'); await espera(400);
    const p7b = (await diag()).p7; ok(p7b && p7b.matrices === 188, 'pieza 7, otra con los mismos grados: ' + JSON.stringify(p7b));
    // pieza 8
    await tecla('8'); await espera(700);
    let p8 = (await diag()).p8;
    ok(p8 && p8.holm === 3 && p8.bonf === 3 && p8.rechazos === 3 && p8.cuarto > p8.umbralCuarto, 'pieza 8 al abrir: ' + JSON.stringify(p8));
    await pulsar('#modo8 [data-m="nada"]'); await espera(300); p8 = (await diag()).p8;
    ok(p8.modo === 'nada' && p8.sinCorregir === 17, 'pieza 8 sin corregir: ' + p8.sinCorregir);
    await pulsar('#modo8 [data-m="holm"]'); await pulsar('#b8paso'); await espera(6000);
    const f8 = await txt('l8frase'); ok(/Rango 4/.test(f8) && /no pasa/.test(f8), 'pieza 8, la escalera se detiene en el rango 4: ' + f8.slice(0, 160));
    await foto('p8_escalera_1280x720');
    // pieza 9
    await tecla('9'); await espera(700);
    for (const c of ['0', '1', '2', '-1']) { await pulsar('#capa9 [data-c="' + c + '"]'); await espera(250); }
    await pulsar('#modo9 [data-m="n"]'); await espera(300);
    const p9 = (await diag()).p9; ok(p9 && p9.modo === 'n' && p9.capa === -1, 'pieza 9: ' + JSON.stringify(p9));
    await foto('p9_conteos_1280x720');
    await tecla('n'); await espera(300);
    ok(await ev('document.documentElement.classList.contains("notas")'), 'tecla N muestra las notas para quien presenta');
    await foto('p9_notas_1280x720');

    // ficha por víctima: reducida por defecto (sin identificador, mes ni departamento); la tecla F muestra la completa
    await ir('#2', 2500);
    const r2 = await ev('(function(){var r=document.getElementById("c2").getBoundingClientRect();return [r.left,r.top,r.width,r.height];})()');
    let ficha = '';
    for (let y = 0.1; y < 0.5 && !ficha; y += 0.02) for (let x = 0.2; x < 0.9 && !ficha; x += 0.05) {
      await raton('mouseMoved', r2[0] + x * r2[2], r2[1] + y * r2[3]);
      const t = await ev('document.getElementById("tip").style.display==="block"?document.getElementById("tip").textContent:""');
      if (/celda de/.test(t)) ficha = t;
    }
    ok(ficha && /^Víctima · /.test(ficha) && !/[LF]20\d\d \d{3}/.test(ficha) && !/(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre) de/.test(ficha), 'ficha reducida por defecto: ' + ficha.slice(0, 120));
    await tecla('f'); await espera(200);
    let ficha2 = '';
    for (let y = 0.1; y < 0.5 && !ficha2; y += 0.02) for (let x = 0.2; x < 0.9 && !ficha2; x += 0.05) {
      await raton('mouseMoved', r2[0] + x * r2[2], r2[1] + y * r2[3]);
      const t = await ev('document.getElementById("tip").style.display==="block"?document.getElementById("tip").textContent:""');
      if (/celda de/.test(t)) ficha2 = t;
    }
    ok(/^[LF]20\d\d \d{3} · /.test(ficha2), 'tecla F: ficha completa con identificador (no se copia aquí)');
    await tecla('f'); await espera(200);

    // guía animada (G) de las piezas nuevas: corre completa sin aviso de error
    for (const k of [7, 8, 9]) {
      await ir('#' + k + 'g', 1500); await espera(16000);
      const av = await ev('document.getElementById("aviso").hidden ? "" : document.getElementById("aviso").textContent');
      const g = await ev('document.getElementById("guion").textContent');
      ok(!av, 'guía de la pieza ' + k + ' sin aviso de error; última frase: ' + (g || '').slice(0, 90));
      if (k === 8) await foto('p8_guia_1280x720');
    }
    // 3. autoprueba
    await ir('#1x', 12000);
    const au = (await diag()).autoprueba;
    ok(au && au.pasos > 1000 && !au.aviso, 'autoprueba: ' + JSON.stringify(au));
  } catch (e) { fallos.push('FALLA excepción: ' + e.message); }
  ok(errores.length === 0, 'consola sin errores (' + errores.length + ')' + (errores.length ? ': ' + errores.slice(0, 5).join(' | ') : ''));
  const salida = notas.concat(fallos).join('\n');
  fs.writeFileSync(path.join(sal, 'prueba_red.txt'), salida + '\n');
  console.log(salida); console.log(notas.length + ' bien, ' + fallos.length + ' fallan');
  try { ws && ws.close(); } catch (e) { /* nada */ }
  chrome.kill();
  process.exit(fallos.length ? 1 : 0);
})();
