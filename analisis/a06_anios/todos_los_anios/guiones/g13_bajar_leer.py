# G2, paso g13 (parte 2): cuerpos y lectura de la primera pasada de un año anterior a 2022 (panel de cinco medios).
# Uso: python -I -X utf8 g13_bajar_leer.py <anio> bajar <tope>   (red: tarea g2_cuerpos<anio>)
#      python -I -X utf8 g13_bajar_leer.py <anio> B                (lector B; toma el candado de Ollama)
#      python -I -X utf8 g13_bajar_leer.py <anio> union             (código final, desacuerdos y celdas; sin red)
# Protocolo (el de la base, primera pasada):
#   - pares: los de la primera pasada del instrumento (tipo instrumento N, P o R, ciertos o inciertos, y extra no saturada;
#     prioridades 1 a 5), sin la búsqueda ampliada ni la cobertura previa;
#   - orden por celda: prioridad y luego cercanía a la fecha; la celda deja de leerse al hallar un 1 provisional de A dentro
#     de la ventana (como el ciclo de lectura de la base); una nota se baja una vez aunque sea candidata de varias víctimas;
#   - texto: la caché de prensa_web, extraer(), fecha_publicacion() y etiquetar(), con la regla de pago del proyecto (si la
#     página se declara de pago: solo titular y entradilla), por el puente ma_comun (mismo que F2);
#   - ventana: con la fecha de publicación de la página, [t - 3, t + 21]; sin ella, la fecha del instrumento salvo que sea la
#     última modificación del mapa (entonces «sin fecha»: la celda queda sin decidir si no hay otro 1);
#   - lector A (c03, reglas) en todos los pares leídos; lector B (c04, qwen3:8b, instrucción b_v3) en los pares leídos
#     con texto, no fuera de la ventana y con el nombre en la nota (A halló al menos una posición del nombre, o A dio 1, M
#     o X), como la base («B en primera pasada con el nombre en el cuerpo»); en 2021 B se corrió primero sobre todos los
#     pares y sus códigos de los pares sin el nombre no se usan; desacuerdos binarios (uno de los dos da 1) a adjudicación (archivo
#     adjudicacion_LOCAL.csv, con la instrucción adjudicador_v1.md); los demás desacuerdos quedan sin código final.
# Salidas en datos_LOCAL/anteriores/<anio>/ (todo LOCAL: identificadores y direcciones).
import sys, pathlib, time, os, json
import numpy as np, pandas as pd
MN = pathlib.Path(r"<raiz_de_trabajo>")
G2 = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MN / "articulo_2026-12/fuentes_externas/cruce/marco_ampliado_2026-12-11"))
import ma_comun as M  # noqa: E402  (añade herramientas y codificacion_v10 al camino)
from prensa_web import Raspador, TopeAlcanzado  # noqa: E402

anio = int(sys.argv[1]); fase = sys.argv[2]
AQ = G2 / "datos_LOCAL" / "anteriores" / str(anio)
M.CRUDO_B = AQ / "b_crudo_LOCAL"
CANDADO = MN / "<carpeta_de_estudios>/OLLAMA_EN_USO.lock"
ROTULO = "todos_los_anios (lector B, primera pasada de años anteriores)"
PRI = {("instrumento", "N", 1): 1, ("instrumento", "P", 1): 2, ("instrumento", "R", 1): 3}

V = M.cargar_victimas()
_nota_base = M.nota_de_html


def _texto_arc(html):
    """Párrafos de texto del contenido Arc de la página (Fusion.globalContent, elementos de tipo text)."""
    import re, json, html as H
    m = re.search(r"Fusion\.globalContent\s*=\s*(\{.*?\});\s*Fusion\.", html, re.S)
    if not m: return []
    try:
        g = json.loads(m.group(1))
    except Exception:
        return []
    out = []
    for e in g.get("content_elements", []) or []:
        if e.get("type") == "text" and e.get("content"):
            t = H.unescape(re.sub(r"<[^>]+>", " ", e["content"])); t = re.sub(r"\s+", " ", t).strip()
            if t: out.append(t)
    return out


def nota_de_html(url, medio, html=None, url_final=None):
    """Igual que ma_comun.nota_de_html. Corrección de extracción (no de protocolo): en Vanguardia, las páginas de 2019 a
    2021 bajadas en diciembre de 2026 no dan cuerpo con trafilatura (unas 14 palabras, un recuadro de otra nota); el texto
    está en el contenido Arc de la misma página. Si el cuerpo extraído tiene menos de 60 palabras y el contenido Arc trae
    texto, los párrafos se toman de ahí (mismo etiquetar, misma regla de pago)."""
    n = _nota_base(url, medio, html=html, url_final=url_final)
    if n is None or medio != "vanguardia" or n["palabras_cuerpo"] >= 60 or n["solo_titular"]: return n
    if html is None:
        d = M.html_cache(url); html = d.get("html") if d else None
    if not html: return n
    pars = _texto_arc(html)
    if sum(len(p.split()) for p in pars) < 60: return n
    n["parrafos"] = M.etiquetar(pars, "", ""); n["fuente_texto"] = "html_contenido_arc"
    n["palabras_cuerpo"] = sum(len(p["t"].split()) for p in n["parrafos"] if p["papel"] == "cuerpo")
    return n


M.nota_de_html = nota_de_html


def seleccion_B(F):
    S = F[(F.estado == "leida") & (F.ventana != "fuera")].drop_duplicates(["id_nota", "id_victima"])
    return S[(S.codigo_A != "0") | (pd.to_numeric(S.A_posiciones, errors="coerce").fillna(0) > 0)]


def pares_primera():
    ev = pd.read_csv(AQ / "evidencia_LOCAL.csv", dtype=str, keep_default_na=False)
    ev = ev[ev.tipo.isin(["instrumento", "extra"])].copy()
    ev["cierta"] = ev.cierta.astype(int)
    ev["prioridad"] = [PRI.get((t, r, c), 4 if t == "instrumento" else 5) for t, r, c in zip(ev.tipo, ev.regla, ev.cierta)]
    ev["dem_abs"] = pd.to_numeric(ev.demora_dias, errors="coerce").abs().fillna(99)
    ev = ev.sort_values(["id_caso", "medio", "prioridad", "dem_abs"]).drop_duplicates(["id_caso", "url_canonica"])
    return ev


def ventana(nota, idv, fecha_instr, fuente_instr):
    t = V.loc[idv, "fecha"]
    fp = pd.to_datetime(nota.get("fecha_publicacion") or "", errors="coerce", utc=True) if nota else pd.NaT
    if pd.notna(fp):
        d = (fp.tz_convert("America/Bogota").tz_localize(None).normalize() - t).days; fuente = "pagina"
    elif fuente_instr != "mapa_lastmod":
        d = (pd.to_datetime(fecha_instr) - t).days; fuente = "instrumento"
    else:
        return "sin_fecha", np.nan
    return ("dentro" if -3 <= d <= 21 else "fuera"), d


if fase == "bajar":
    tope = int(sys.argv[3])
    ev = pares_primera()
    r = Raspador(raiz=str(MN / "02_datos"), tarea=f"g2_cuerpos{anio}", tope=tope)
    print("pares de primera pasada:", len(ev), "| URL:", ev.url_canonica.nunique(), "| celdas:", ev.groupby(["id_caso", "medio"]).ngroups,
          "| peticiones previas de la tarea:", r.n, flush=True)
    O = M.c03.Otras(V)
    notas, filas, cerradas, tope_ok = {}, [], set(), True
    for x in ev.itertuples():
        celda = (x.id_caso, x.medio)
        if celda in cerradas:
            filas.append({"id_victima": x.id_caso, "medio": x.medio, "url": x.url, "prioridad": x.prioridad, "estado": "no_leida_celda_con_1"}); continue
        if x.url not in notas:
            if not tope_ok:
                filas.append({"id_victima": x.id_caso, "medio": x.medio, "url": x.url, "prioridad": x.prioridad, "estado": "sin_bajar_tope"}); continue
            try:
                d = r.bajar(x.url)
            except TopeAlcanzado:
                tope_ok = False
                filas.append({"id_victima": x.id_caso, "medio": x.medio, "url": x.url, "prioridad": x.prioridad, "estado": "sin_bajar_tope"}); continue
            except Exception as e:
                d = {"http": f"error_{type(e).__name__}"}
            nota = None
            if str(d.get("http")) == "200" and d.get("html"):
                nota = M.nota_de_html(x.url, x.medio, html=d["html"], url_final=d.get("url_final") or x.url)
            notas[x.url] = (str(d.get("http")), nota)
        http, nota = notas[x.url]
        if nota is None:
            filas.append({"id_victima": x.id_caso, "medio": x.medio, "url": x.url, "prioridad": x.prioridad, "estado": f"sin_texto_{http}"}); continue
        M.registrar(nota)
        vn, dem = ventana(nota, x.id_caso, x.fecha, x.fuente_fecha)
        a = M.c03.codificar_A(nota, V.loc[x.id_caso], O)
        filas.append({"id_victima": x.id_caso, "medio": x.medio, "url": x.url, "id_nota": nota["id_nota"], "prioridad": x.prioridad,
                      "regla": x.regla, "tipo": x.tipo, "estado": "leida", "ventana": vn, "demora_pagina": dem,
                      "texto_fuente": nota["fuente_texto"], "palabras_cuerpo": nota["palabras_cuerpo"], **a})
        if a["codigo_A"] == "1" and vn == "dentro":
            cerradas.add(celda)
    F = pd.DataFrame(filas)
    F.to_csv(AQ / "pares_A_LOCAL.csv", index=False)
    print("peticiones de la tarea:", r.n, "| estados:", F.estado.value_counts().to_dict())
    print(pd.crosstab(F.codigo_A.fillna("-"), F.ventana.fillna("-")).to_string())

elif fase == "B":
    F = pd.read_csv(AQ / "pares_A_LOCAL.csv", dtype=str, keep_default_na=False)
    S = seleccion_B(F)
    # textos de la caché (sin red)
    for u, m in zip(S.url, S.medio):
        n = M.nota_de_html(u, m)
        if n is not None: M.registrar(n)
    while True:
        try:
            fd = os.open(str(CANDADO), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{ROTULO} {time.strftime('%Y-%m-%d %H:%M:%S')}\n".encode()); os.close(fd); break
        except FileExistsError:
            print("candado tomado por:", CANDADO.read_text(encoding="utf-8", errors="replace").strip()[:80], "; espero 60 s", flush=True)
            time.sleep(60)
    try:
        t0 = time.time()
        B = M.c04.correr(S[["id_nota", "id_victima"]].copy(), AQ / "pares_B_LOCAL.csv", modelo="qwen3:8b", version="b_v3")
        print("B:", len(B), "pares en", round(time.time() - t0), "s", "| códigos:", B.codigo_B.value_counts().to_dict())
    finally:
        CANDADO.unlink(missing_ok=True)

elif fase == "union":
    F = pd.read_csv(AQ / "pares_A_LOCAL.csv", dtype=str, keep_default_na=False)
    fB = AQ / "pares_B_LOCAL.csv"
    B = pd.read_csv(fB, dtype=str, keep_default_na=False)[["id_nota", "id_victima", "codigo_B"]] if fB.exists() else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_B"])
    sel = set(zip(*[seleccion_B(F)[c] for c in ("id_nota", "id_victima")]))
    B = B[[k in sel for k in zip(B.id_nota, B.id_victima)]]
    X = F.merge(B, on=["id_nota", "id_victima"], how="left").fillna({"codigo_B": ""})
    fJ = AQ / "adjudicacion_LOCAL.csv"
    J = pd.read_csv(fJ, dtype=str, keep_default_na=False) if fJ.exists() else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_adjudicado"])
    X = X.merge(J[["id_nota", "id_victima", "codigo_adjudicado"]], on=["id_nota", "id_victima"], how="left").fillna({"codigo_adjudicado": ""})

    def final(r):
        if r.estado != "leida": return "", "no_leida"
        if not r.codigo_B: return r.codigo_A, "solo_A"
        if r.codigo_A == r.codigo_B: return r.codigo_A, "acuerdo_AB"
        if r.codigo_adjudicado: return r.codigo_adjudicado, "adjudicado"
        if (r.codigo_A == "1") != (r.codigo_B == "1"): return "por_adjudicar", "desacuerdo_binario"
        return "sin_codigo_final", "desacuerdo_no_binario"
    ff = [final(r) for r in X.itertuples()]
    X["codigo"] = [f[0] for f in ff]; X["fuente_final"] = [f[1] for f in ff]
    X.to_csv(AQ / "pares_final_LOCAL.csv", index=False)
    D = X[X.fuente_final == "desacuerdo_binario"]
    D[["id_nota", "id_victima", "medio", "url", "codigo_A", "codigo_B"]].to_csv(AQ / "por_adjudicar_LOCAL.csv", index=False)
    print("fuente del código final:", X.fuente_final.value_counts().to_dict())
    print("códigos finales (leídos):", X[X.estado == "leida"].codigo.value_counts().to_dict(), "| por adjudicar:", len(D))
    # celdas
    cel = pd.read_csv(AQ / "celdas_LOCAL.csv", dtype=str, keep_default_na=False)
    cel = cel.rename(columns={"id_caso": "id_victima"})[["id_victima", "medio", "obs_estricta"]]
    ev = pares_primera()
    ncand = ev.groupby(["id_caso", "medio"]).size()
    g = X.groupby(["id_victima", "medio"])
    uno = g.apply(lambda d: bool(((d.codigo == "1") & (d.ventana == "dentro")).any()), include_groups=False)
    # sin decidir: candidatas sin bajar o sin texto, códigos sin final, X, un 1 sin fecha, o candidatas que no se leyeron
    # porque la celda tenía un 1 provisional de A que al final no quedó en 1
    pend = g.apply(lambda d: bool((d.estado.isin(["sin_bajar_tope", "no_leida_celda_con_1"]) | d.estado.str.startswith("sin_texto") |
                                   d.codigo.isin(["X", "por_adjudicar", "sin_codigo_final"]) |
                                   ((d.codigo == "1") & (d.ventana == "sin_fecha"))).any()), include_groups=False)
    out = []
    for c in cel.itertuples():
        k = (c.id_victima, c.medio); n = int(ncand.get(k, 0))
        if uno.get(k, False): cod = "1"
        elif str(c.obs_estricta) in ("0", "False", "0.0"): cod = "NA_sin_archivo"
        elif n == 0: cod = "0_sin_candidatas"
        elif pend.get(k, False): cod = "NA_pendiente"
        else: cod = "0_leido"
        out.append({"id_victima": c.id_victima, "medio": c.medio, "codigo_celda": cod, "n_candidatas_primera": n})
    Cc = pd.DataFrame(out)
    Cc.to_csv(AQ / "celdas_finales_LOCAL.csv", index=False)
    print(pd.crosstab(Cc.medio, Cc.codigo_celda, margins=True).to_string())
