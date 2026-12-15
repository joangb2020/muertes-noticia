// prueba_texto.js: abre Laboratorio_Texto_Red_v2.html en Chrome sin ventana (protocolo de depuración) y
//  1. toma capturas de las cinco piezas a 1280 por 720 y a 1600 por 900, en tema oscuro y claro;
//  2. mide si el panel lateral o la cabecera desbordan (texto cortado o encimado);
//  3. prueba la interacción con eventos reales de ratón y teclado: puntero sobre un término, clic, arrastre de un
//     nodo, arrastre del fondo, rueda, búsqueda, deslizador, botones, selectores, leyenda y teclas;
//  4. recoge los errores de consola.
// Uso: node prueba_texto.js [carpeta_de_capturas]   (variables: CHROME, PERFIL). Sale con código 1 si algo falla.
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const html = path.join(path.dirname(__dirname), 'Laboratorio_Texto_Red_v2.html');
const URL0 = 'file:///' + html.split(path.sep).join('/');
const sal = process.argv[2] || path.join(path.dirname(__dirname), 'capturas_texto');
fs.mkdirSync(sal, { recursive: true });
const perfil = process.env.PERFIL || path.join(os.tmpdir(), 'lab_texto_perfil');
const puerto = 9300 + Math.floor(Math.random() * 500);
const chrome = spawn(process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--no-first-run',
  '--no-default-browser-check', '--disable-extensions', '--disable-gpu', '--hide-scrollbars', '--user-data-dir=' + perfil,
  '--remote-debugging-port=' + puerto, '--window-size=1600,900', 'about:blank'], { stdio: 'ignore' });
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const errores = [], fallos = [], notas = [];
const ok = (c, t) => { (c ? notas : fallos).push((c ? 'BIEN ' : 'FALLA ') + t); };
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
    const ir = async (hash, ms) => { await cdp('Page.navigate', { url: 'about:blank' }); await espera(150); await cdp('Page.navigate', { url: URL0 + hash }); await espera(ms || 1200); };
    const foto = async (nombre) => { const r = await cdp('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(sal, nombre + '.png'), Buffer.from(r.result.data, 'base64')); };
    const raton = (type, x, y, extra) => cdp('Input.dispatchMouseEvent', Object.assign({ type, x, y, button: 'none', pointerType: 'mouse' }, extra || {}));
    const clic = async (x, y) => { await raton('mouseMoved', x, y); await raton('mousePressed', x, y, { button: 'left', buttons: 1, clickCount: 1 }); await raton('mouseReleased', x, y, { button: 'left', clickCount: 1 }); };
    const arrastrar = async (x0, y0, x1, y1) => { await raton('mouseMoved', x0, y0); await raton('mousePressed', x0, y0, { button: 'left', buttons: 1, clickCount: 1 }); for (let s = 1; s <= 8; s++) { await raton('mouseMoved', x0 + (x1 - x0) * s / 8, y0 + (y1 - y0) * s / 8, { button: 'left', buttons: 1 }); await espera(20); } await raton('mouseReleased', x1, y1, { button: 'left', clickCount: 1 }); };
    const tecla = async (key, code, vk) => { await cdp('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: vk }); await cdp('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: vk }); };
    const centro = (sel) => ev('(function(){var r=document.querySelector(' + JSON.stringify(sel) + ').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,r.width,r.height,r.left,r.top];})()');
    const pulsar = async (sel) => { const c = await centro(sel); await clic(c[0], c[1]); };
    const txt = (i) => ev('document.getElementById(' + JSON.stringify(i) + ').textContent');
    const desborde = () => ev('(function(){var s=document.querySelector(".pieza.activa .lado"),h=document.querySelector("header.top"),n=document.getElementById("tabs");return {lado:s.scrollHeight-s.clientHeight,cab:n.scrollWidth-n.clientWidth,cabTotal:h.scrollWidth-h.clientWidth};})()');

    // 1 y 2. capturas y desbordes
    for (const [w, h] of [[1280, 720], [1600, 900]]) {
      for (const tema of ['dark', 'light']) {
        await tam(w, h);
        for (let p = 1; p <= 5; p++) {
          await ir('#' + p, p === 1 || p === 2 ? 2500 : 900);
          if (tema === 'light') { await tecla('t', 'KeyT', 84); await espera(500); }
          await raton('mouseMoved', 2, 2);
          const d = await desborde();
          ok(d.lado <= 2 && d.cab <= 2 && d.cabTotal <= 2, w + 'x' + h + ' ' + tema + ' pieza ' + p + ': desborde lateral ' + d.lado + ' px, cabecera ' + d.cab + '/' + d.cabTotal + ' px');
          await foto('texto_p' + p + '_' + w + 'x' + h + '_' + (tema === 'dark' ? 'oscuro' : 'claro'));
        }
      }
    }

    // 3. interacción real a 1280 por 720
    await tam(1280, 720); await ir('#1', 3500);
    let p = await ev('LABT.p1.pos("grupos armados")');
    await raton('mouseMoved', p[0], p[1]); await espera(250);
    let e = await ev('LABT.p1.estado()'), tip = await ev('document.getElementById("tip").style.display');
    ok(e.hover === 'grupos armados' && tip === 'block', 'puntero sobre «grupos armados»: hover=' + e.hover + ', ficha emergente ' + tip);
    await foto('texto_interaccion_1_puntero');
    await clic(p[0], p[1]); await espera(200);
    e = await ev('LABT.p1.estado()');
    const h3 = await ev('document.querySelector("#f1 h3") && document.querySelector("#f1 h3").textContent');
    ok(e.sel === 'grupos armados' && h3 === 'grupos armados', 'clic fija la ficha: sel=' + e.sel + ', ficha «' + h3 + '»');
    p = await ev('LABT.p1.pos("grupos armados")');
    await arrastrar(p[0], p[1], p[0] + 90, p[1] + 60); await espera(100);
    const p2 = await ev('LABT.p1.pos("grupos armados")');
    ok(Math.hypot(p2[0] - p[0], p2[1] - p[1]) > 40, 'arrastre del nodo: de ' + p.slice(0, 2).map(Math.round) + ' a ' + p2.slice(0, 2).map(Math.round));
    await foto('texto_interaccion_2_arrastre');
    const c1 = await centro('#c1');
    e = await ev('LABT.p1.estado()');
    // fondo: esquina superior izquierda del lienzo (sin nodos)
    await arrastrar(c1[4] + 12, c1[5] + 12, c1[4] + 112, c1[5] + 62); await espera(100);
    let e2 = await ev('LABT.p1.estado()');
    ok(Math.abs(e2.tx - e.tx - 100) < 3 && Math.abs(e2.ty - e.ty - 50) < 3, 'arrastre del fondo desplaza la vista: ' + Math.round(e2.tx - e.tx) + ', ' + Math.round(e2.ty - e.ty));
    await cdp('Input.dispatchMouseEvent', { type: 'mouseWheel', x: c1[0], y: c1[1], deltaX: 0, deltaY: -300, pointerType: 'mouse' }); await espera(150);
    const e3 = await ev('LABT.p1.estado()');
    ok(e3.k > e2.k * 1.2, 'rueda acerca: escala ' + e2.k.toFixed(3) + ' a ' + e3.k.toFixed(3));
    await pulsar('#b1enc'); await espera(100);
    await pulsar('#q1'); await cdp('Input.insertText', { text: 'Fiscal' }); await tecla('Enter', 'Enter', 13); await espera(300);
    e = await ev('LABT.p1.estado()');
    ok(e.sel === 'Fiscalía', 'búsqueda «Fiscal» + Intro selecciona: ' + e.sel);
    await foto('texto_interaccion_3_busqueda');
    await pulsar('#b1lim');
    const a0 = await txt('l1ar'), r1 = await centro('#r1');
    await clic(r1[4] + r1[2] * 0.6, r1[1]); await espera(300);
    const a1 = await txt('l1ar'), o1 = await txt('o1');
    ok(a1 !== a0, 'deslizador al 60 %: aristas a la vista ' + a0 + ' a ' + a1 + ' (peso mínimo ' + o1 + ')');
    await foto('texto_interaccion_4_deslizador');
    await pulsar('#chips1 label:nth-child(2) input'); await espera(300);
    const a2 = await txt('l1ar');
    ok(a2 !== a1, 'casilla de comunidad apaga aristas: ' + a1 + ' a ' + a2);
    // teclas
    await raton('mouseMoved', 2, 2);
    await tecla('ArrowRight', 'ArrowRight', 39); await espera(2500);
    const act = await ev('document.querySelector(".pieza.activa").id');
    ok(act === 'p2', 'flecha derecha pasa a la pieza 2: ' + act);
    const n2 = await txt('l2trcs');
    ok(/\(50 redes\)/.test(n2), 'recableo en vivo al abrir la pieza: ' + n2);
    await pulsar('#b2rec'); await espera(4000);
    const n3 = await txt('l2trcs'), t3 = await txt('l2trc');
    ok(/100 redes/.test(n3), 'botón «Recablear 50 redes más»: ' + n3 + ', media ' + t3);
    await tecla('g', 'KeyG', 71); await espera(200);
    const gv = await ev('getComputedStyle(document.getElementById("guion")).display');
    ok(gv === 'block', 'tecla G muestra el guion: ' + gv);
    await foto('texto_interaccion_5_guion');
    await tecla('g', 'KeyG', 71);
    const gn0 = await ev('getComputedStyle(document.getElementById("g2")).display');
    await tecla('n', 'KeyN', 78); await espera(200);
    const gn1 = await ev('getComputedStyle(document.getElementById("g2")).display');
    ok(gn0 === 'none' && gn1 === 'block', 'línea «Para decir» oculta al abrir (' + gn0 + ') y visible con N (' + gn1 + ')');
    await foto('texto_interaccion_5b_para_decir');
    await tecla('n', 'KeyN', 78);
    await tecla('3', 'Digit3', 51); await espera(600);
    await ev('(function(){var s=document.getElementById("s3");s.value="rol";s.dispatchEvent(new Event("change",{bubbles:true}));})()'); await espera(300);
    await pulsar('#ley3 span[data-i="0"]'); await espera(200);
    const apag = await ev('document.querySelector("#ley3 span[data-i=\\"0\\"]").className');
    ok(apag === 'apag', 'clic en la leyenda del mapa apaga la categoría: ' + apag);
    const c3 = await centro('#c3');
    let hubo = '';
    for (let dx = -200; dx <= 200 && !hubo; dx += 20) for (let dy = -150; dy <= 150 && !hubo; dy += 20) { await raton('mouseMoved', c3[0] + dx, c3[1] + dy); hubo = await ev('document.getElementById("tip").style.display==="block"?document.getElementById("tip").textContent:""'); }
    ok(/Una nota/.test(hubo) && !/Caracol|Blu|Infobae|Espectador|Vanguardia|Heraldo|Silla|Informa/.test(hubo), 'ficha de una nota sin medio: ' + hubo);
    await foto('texto_interaccion_6_mapa_rol');
    await tecla('4', 'Digit4', 52); await espera(500);
    await pulsar('#sel4 .b:nth-child(2)'); await espera(300);
    const t4 = await txt('t4'), c4 = await centro('#c4');
    await raton('mouseMoved', c4[0] + 40, c4[5] + 70); await espera(200);
    const tip4 = await ev('document.getElementById("tip").textContent');
    ok(/independientes/i.test(t4) && /Bonferroni/.test(tip4), 'pieza 4, segundo contraste y ficha: ' + t4 + ' | ' + tip4.slice(0, 120));
    await foto('texto_interaccion_7_distintivas');
    await tecla('5', 'Digit5', 53); await espera(500);
    await ev('(function(){var s=document.getElementById("s5g");s.value="medio";s.dispatchEvent(new Event("change",{bubbles:true}));})()'); await espera(300);
    const v5 = await ev('document.getElementById("s5v").value');
    ok(v5 === 'nombra', 'pieza 5 por medio: variable ' + v5 + ', ' + (await txt('l5g')));
    await foto('texto_interaccion_8_quien_mata_medio');
  } catch (err) { fallos.push('EXCEPCIÓN ' + err.stack); }
  finally {
    try { ws && ws.close(); } catch (e) { /* nada */ }
    chrome.kill(); await espera(800);
    try { fs.rmSync(perfil, { recursive: true, force: true }); } catch (e) { /* bloqueado */ }
    notas.forEach((n) => console.log(n)); fallos.forEach((n) => console.log(n));
    console.log(errores.length ? 'ERRORES DE CONSOLA:\n' + errores.join('\n') : 'Consola sin errores.');
    process.exit(fallos.length || errores.length ? 1 : 0);
  }
})();
