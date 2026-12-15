// p04_navegador_v2.js: prueba lectura_LOCAL_v2.html en Chrome sin ventana (como p03, que probó la v1).
// Comprueba: la búsqueda va primero (casos que esperan), la ventana desde t−3, la clase de la fecha hallada, «No evaluable»,
// que los casos de una víctima aparecen al completar su búsqueda, y el CSV exportado con las columnas nuevas.
// Respuestas de PRUEBA (lector «PRUEBA_NAVEGADOR_V2»), no lecturas de nadie. Capturas y CSV en pruebas\navegador_v2_LOCAL\.
// Uso: node p04_navegador_v2.js
const path = require("path"), fs = require("fs");
const pw = require(path.join(process.env.APPDATA, "npm", "node_modules", "@playwright", "cli", "node_modules", "playwright-core"));
const F10 = path.resolve(__dirname, "..");
const SAL = path.join(__dirname, "navegador_v2_LOCAL");
const PERFIL = "<carpeta_temporal>\\f10_perfil_chrome_v2";
fs.mkdirSync(SAL, {recursive: true});
fs.rmSync(PERFIL, {recursive: true, force: true});
const log = [];
const ok = (c, m) => log.push((c ? "BIEN  " : "FALLA ") + m);
(async () => {
  const ctx = await pw.chromium.launchPersistentContext(PERFIL, {
    executablePath: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", headless: true,
    viewport: {width: 1440, height: 900}, acceptDownloads: true, args: ["--no-first-run", "--no-default-browser-check"]});
  const page = ctx.pages()[0] || await ctx.newPage();
  const externas = [];
  await page.route("**/*", r => { const u = r.request().url(); if (!u.startsWith("file:")) { externas.push(u); return r.abort(); } return r.continue(); });
  const errores = [];
  page.on("pageerror", e => errores.push(String(e)));
  page.on("console", m => { if (m.type() === "error") errores.push(m.text()); });
  const t0 = Date.now();
  await page.goto("file:///" + path.join(F10, "lectura_LOCAL_v2.html").replace(/\\/g, "/"));
  log.push(`carga: ${Date.now() - t0} ms`);
  await page.fill("#iLector", "PRUEBA_NAVEGADOR_V2"); await page.press("#iLector", "Tab");
  await page.screenshot({path: path.join(SAL, "01_inicio_LOCAL.png")});
  const tarjetas = await page.$$eval(".tarj h2", hs => hs.map(h => h.textContent));
  ok(tarjetas[0].startsWith("Paso 1. Búsqueda independiente"), "la búsqueda es la primera tarjeta: " + tarjetas[0]);
  const esperaT1 = await page.evaluate(() => lista(1).filter(bloqueado).length);
  const esperaT2 = await page.evaluate(() => lista(2).filter(bloqueado).length);
  ok(esperaT1 === 2 && esperaT2 === 33, `casos que esperan la búsqueda: tanda 1 ${esperaT1}, tanda 2 ${esperaT2}`);
  // tanda 1: ningún caso visible es de una víctima de la búsqueda
  await page.click("button[data-t='1']");
  log.push("cabecera tanda 1: " + await page.textContent("#hest"));
  const visibles = await page.evaluate(() => libres(1).some(c => D_DE_V[c.v]));
  ok(!visibles, "ningún caso libre de la tanda 1 es de una víctima de la búsqueda");
  for (const k of ["1", "x"]) { await page.keyboard.press(k); await page.waitForTimeout(350); }
  const rot = await page.evaluate(() => OPC.find(o => o.v === "nose").txt);
  ok(rot.startsWith("No evaluable"), "rótulo de x: " + rot);
  await page.click("#bInicio");
  // búsqueda: la víctima D de la que esperan casos de la tanda 1
  const dId = await page.evaluate(() => { const c = lista(1).find(bloqueado); return D_DE_V[c.v].id; });
  await page.click("button[data-t='D']");
  await page.selectOption("#sD", dId);
  const texto = await page.textContent(".inicio p");
  const esperadas = await page.evaluate(id => { const d = D.D.find(x => x.id === id), f = D.victimas[d.v].fecha;
    return [fechaLarga(sumaDias(f, -3)), fechaLarga(sumaDias(f, 21))]; }, dId);
  ok(texto.includes("Desde el " + esperadas[0]) && texto.includes(esperadas[1]), "ventana desde t−3 y fin en t+21 en el texto: " + esperadas.join(" / "));
  const medios = await page.$$eval("table.D input[type=radio][value='no_encontre']:not([disabled])", r => r.map(x => x.name.slice(2)));
  // primer medio: encontré, con dirección y fecha dentro de la ventana; segundo: no evaluable; el resto: no encontré
  const fDentro = await page.evaluate(id => { const d = D.D.find(x => x.id === id); return sumaDias(D.victimas[d.v].fecha, 5); }, dId);
  const fFuera = await page.evaluate(id => { const d = D.D.find(x => x.id === id); return sumaDias(D.victimas[d.v].fecha, 30); }, dId);
  await page.check(`input[name='r_${medios[0]}'][value='encontre']`);
  await page.fill(`input[data-m='${medios[0]}']`, "https://ejemplo.invalid/prueba-dentro"); await page.press(`input[data-m='${medios[0]}']`, "Tab");
  await page.fill(`input[data-f='${medios[0]}']`, fDentro); await page.dispatchEvent(`input[data-f='${medios[0]}']`, "change");
  await page.check(`input[name='r_${medios[1]}'][value='encontre']`);
  await page.fill(`input[data-f='${medios[1]}']`, fFuera); await page.dispatchEvent(`input[data-f='${medios[1]}']`, "change");
  const incompleta = await page.evaluate(id => !dHecha(D.D.find(x => x.id === id)), dId);
  ok(incompleta, "con medios sin responder la búsqueda no está completa");
  await page.check(`input[name='r_${medios[2]}'][value='no_evaluable']`);
  for (const m of medios.slice(3)) await page.check(`input[name='r_${m}'][value='no_encontre']`);
  await page.screenshot({path: path.join(SAL, "02_busqueda_LOCAL.png"), fullPage: true});
  const clases = await page.evaluate(id => { const d = D.D.find(x => x.id === id), x = E.d[id];
    return d.medios.filter(m => m.obs).slice(0, 2).map(m => dClase(d, x[m.m])); }, dId);
  ok(clases[0] === "ventana" && clases[1] === "posterior", "clase de las fechas halladas: " + clases.join(", "));
  const hecha = await page.evaluate(id => dHecha(D.D.find(x => x.id === id)), dId);
  ok(hecha, "búsqueda completa tras responder todos los medios");
  await page.click("#bInicio");
  const esperaT1b = await page.evaluate(() => lista(1).filter(bloqueado).length);
  ok(esperaT1b < esperaT1, `al completar la búsqueda, los casos que esperan en la tanda 1 bajan de ${esperaT1} a ${esperaT1b}`);
  // responder el caso liberado y comprobar que guarda que la búsqueda ya estaba completa
  await page.evaluate(id => { UI.tanda = 1; const L = libres(1); UI.i = L.findIndex(c => D_DE_V[c.v] && D_DE_V[c.v].id === id); caso(); }, dId);
  await page.keyboard.press("0"); await page.waitForTimeout(350);
  const dAntes = await page.evaluate(id => { const c = lista(1).find(c => D_DE_V[c.v] && D_DE_V[c.v].id === id); return E.r[c.id] && E.r[c.id].d_antes; }, dId);
  ok(dAntes === 1, "la respuesta guarda que la búsqueda de su víctima estaba completa antes de verla");
  // retoma tras recargar
  await page.reload();
  const sigue = await page.evaluate(id => dHecha(D.D.find(x => x.id === id)), dId);
  ok(sigue, "la búsqueda sigue completa tras recargar");
  // pantalla angosta en la búsqueda
  await page.setViewportSize({width: 420, height: 900});
  await page.click("button[data-t='D']");
  await page.screenshot({path: path.join(SAL, "03_angosta_LOCAL.png")});
  log.push(`ancho del documento a 420 px en la búsqueda: ${await page.evaluate(() => document.documentElement.scrollWidth)}`);
  await page.setViewportSize({width: 1440, height: 900});
  const [dl] = await Promise.all([page.waitForEvent("download"), page.click("#bExportar")]);
  const dest = path.join(SAL, dl.suggestedFilename());
  await dl.saveAs(dest);
  const csv = fs.readFileSync(dest, "utf8").replace(/^\uFEFF/, "").split(/\r\n/);
  const cab = csv[0].split(",");
  ok(["version_app", "fecha_hallada", "dias_desde_hecho", "clase_ventana", "busqueda_completa_antes"].every(c => cab.includes(c)), "columnas nuevas en el CSV");
  ok(path.basename(dest).startsWith("lecturas_v2_"), "nombre del CSV: " + path.basename(dest));
  log.push("peticiones fuera de file://: " + externas.length);
  log.push("errores de la página: " + (errores.length ? errores.join(" | ") : "ninguno"));
  await ctx.close();
  fs.rmSync(PERFIL, {recursive: true, force: true});
  log.push("perfil temporal borrado: " + !fs.existsSync(PERFIL));
  fs.writeFileSync(path.join(__dirname, "p04_salida.txt"), log.join("\n") + "\n", "utf8");
  console.log(log.join("\n"));
})().catch(e => { console.error(e); process.exit(1); });
