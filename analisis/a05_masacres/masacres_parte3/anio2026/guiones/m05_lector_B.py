# m05_lector_B.py: lector B (modelo de lenguaje local) para el par nota y masacre. Ciego al lector A: recibe el texto limpio
# de la nota y la ficha de la masacre (municipio, departamento, fecha, número de víctimas, nombres de las víctimas de la
# lista de líderes y firmantes que murieron en ella) con las otras masacres de la lista en el mismo departamento a 30 días o
# menos; no ve el código de A, la regla ni la celda.
# Modelo y parámetros: los de la base (b_modelo.py): qwen3:8b por Ollama local, razonamiento apagado, temperatura 0, semilla
# 20261127, top_k 1, contexto 16 384, salida con esquema JSON fijo. Instrucción propia: prompts/b_masacre_v1_*.
# Qué pares lee (fijado antes de correr): los que tienen texto de cuerpo (o titular y entradilla de pago) y no heredan código
# de la base por nombre, y además: (a) todos los que A codificó 1, M, X o pendiente; (b) los que A codificó 0 con regla de
# lugar (P1, P2, D); (c) una muestra del 10 % de los S que A codificó 0 (por huella del par, estable al crecer el conjunto).
# Orden: 2024 y 2025 primero (grupos a, b, c), luego 2022 y 2023. (Una primera corrida con una muestra del 25 % de los S
# sobre el texto anterior a la bajada dejó salidas de pares que ya no están en la selección: no se usan.)
# Candado: crea ..\OLLAMA_EN_USO.lock con el rótulo F14; si existe y es de otro frente, espera. Lo borra al terminar.
# Salidas crudas por par en datos_LOCAL/b_crudo/ (pueden traer nombres: no salen); unión en datos_LOCAL/lectura_B_LOCAL.csv.
# Uso: python -I m05_lector_B.py [--max N] [--prueba]
import sys, pathlib, json, time, hashlib, os
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios_2>/masacres_parte3/anio2026"
sys.path.insert(0, str(AQUI / "guiones")); sys.path.insert(0, str(MN / "02_datos/scripts/codificacion_v10"))
import m_texto as T
import b_modelo as BM

MODELO = "qwen3:8b"
CANDADO = MN / "<carpeta_de_estudios>/OLLAMA_EN_USO.lock"
ROTULO = "masacres (lector B de masacres)"
CRUDO = AQUI / "datos_LOCAL/b_crudo"; CRUDO.mkdir(parents=True, exist_ok=True)
MEDIO = {"espectador": "El Espectador", "caracol": "Caracol Radio", "infobae": "Infobae", "blu": "Blu Radio", "cambio": "Cambio",
         "heraldo": "El Heraldo", "vanguardia": "Vanguardia", "lasilla": "La Silla Vacía", "las2orillas": "Las2orillas",
         "colombiainforma": "Colombia Informa", "verdadabierta": "Verdad Abierta"}
PROMPTS = AQUI / "prompts"
VER = {"version": "b_masacre_v1", "sistema": (PROMPTS / "b_masacre_v1_sistema.md").read_text(encoding="utf-8"),
       "esquema": json.loads((PROMPTS / "b_masacre_v1_esquema.json").read_text(encoding="utf-8"))}
VER["huella"] = hashlib.sha1((VER["sistema"] + json.dumps(VER["esquema"], sort_keys=True) + json.dumps(BM.OPCIONES, sort_keys=True)).encode()).hexdigest()[:10]


def seleccion():
    A = pd.read_csv(AQUI / "datos_LOCAL/lectura_A_LOCAL.csv", keep_default_na=False)
    A = A[(A.fuente_codigo == "lector_A") & ~A.fuente_texto.isin(["titular_del_mapa", "slug_del_archivo"])].copy()
    P26 = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv")          # 2026: solo masacres hasta el corte de la lista de líderes
    A = A[A.id_masacre.isin(P26[P26.fecha <= "2026-10-02"].id_masacre)]
    a = A.codigo_A.isin(["1", "M", "X", "pendiente"])
    b = (A.codigo_A == "0") & A.regla.isin(["P1", "P2", "D"])
    s = (A.codigo_A == "0") & (A.regla == "S")
    # muestra estable del 10 % de los S en 0: SHA-1 del par (id_nota, id_masacre) con semilla 20261211, primeros 8 hex < 0,10
    h = [int(hashlib.sha1(f"20261211|{n}|{m}".encode()).hexdigest()[:8], 16) / 16 ** 8 for n, m in zip(A.id_nota, A.id_masacre)]
    muestra = s & (np.array(h) < 0.10)
    A["grupo_B"] = np.where(a, "a", np.where(b, "b", np.where(muestra, "c_muestra_S", "")))
    A["n_S0"] = int(s.sum())
    return A[A.grupo_B != ""]


def fichas():
    P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv", parse_dates=["fecha"]).set_index("id_masacre")
    VM = pd.read_csv(AQUI / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str)
    NO = pd.read_csv(MN / "02_datos/intermedios/victimas_nombres_LOCAL.csv", dtype=str, keep_default_na=False).set_index("id")
    nombres = {k: [NO.loc[v, "nombre"] for v in g.id_victima if v in NO.index] for k, g in VM.groupby("id_masacre")}
    return P, nombres


def mensaje(nota, idm, P, nombres):
    c = P.loc[idm]
    claves = [c.mun_n]
    lin, info = BM._nota_lineas(nota, claves)
    otras = P[(P.dep_n == c.dep_n) & (P.index != idm) & ((P.fecha - c.fecha).dt.days.abs() <= 30)]
    if len(otras):
        lin += ["", "OTRAS MASACRES DE LA LISTA EN EL MISMO DEPARTAMENTO, 30 DÍAS ANTES O DESPUÉS (NO son la masacre a codificar):"]
        for o in otras.itertuples():
            nv = f"{int(o.n_victimas)} víctimas" if pd.notna(o.n_victimas) else "número de víctimas sin dato"
            lin.append(f"- {o.mun}, {o.dep}, {o.fecha.date()}, {nv}")
    nv = f"{int(c.n_victimas)}" if pd.notna(c.n_victimas) else "sin dato"
    lin += ["", "MASACRE A CODIFICAR (ficha de la lista de Indepaz)", f"Municipio: {c.mun} (departamento de {c.dep})",
            f"Fecha del hecho: {c.fecha.date()}", f"Número de víctimas según la lista: {nv}"]
    if nombres.get(idm):
        lin.append("Víctimas conocidas (de la lista de líderes sociales y firmantes de paz): " + "; ".join(nombres[idm]))
    lin += ["", f"Codifica la relación entre esta nota y la masacre de {c.mun} ({c.dep}) del {c.fecha.date()}."]
    return "\n".join(lin), info


def tomar_candado():
    avisado = False
    while True:
        try:
            fd = os.open(CANDADO, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{ROTULO}\npid {os.getpid()}\ndesde {time.strftime('%Y-%m-%d %H:%M:%S')}\n".encode("utf-8")); os.close(fd)
            return
        except FileExistsError:
            txt = CANDADO.read_text(encoding="utf-8", errors="ignore")
            if txt.startswith(ROTULO):
                return
            if not avisado:
                print("candado de otro frente; espero:", txt.splitlines()[0] if txt else "", flush=True); avisado = True
            time.sleep(60)


def soltar_candado():
    try:
        if CANDADO.read_text(encoding="utf-8", errors="ignore").startswith(ROTULO): CANDADO.unlink()
    except FileNotFoundError:
        pass


def main():
    MAX = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 9
    S = seleccion()
    print("pares para B:", len(S), S.grupo_B.value_counts().to_dict(), "| S en 0 (marco de la muestra):", int(S.n_S0.iloc[0]) if len(S) else 0, flush=True)
    P, nombres = fichas()
    E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
    info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
    S["orden"] = np.where(S.anio.isin([2024, 2025]), 0, 1)
    S = S.sort_values(["orden", "grupo_B", "url_c", "id_masacre"])
    solo_unir = "--solo-unir" in sys.argv          # une las salidas ya hechas sin llamar al modelo (ni tomar el candado)
    digest = BM.digest_modelo(MODELO)
    print("modelo", MODELO, "huella", digest, "| instrucción", VER["version"], VER["huella"], flush=True)
    hechos, t0 = 0, time.time()
    if not solo_unir: tomar_candado()
    try:
        for r in S.itertuples():
            f = CRUDO / f"{r.id_nota[:16]}_{r.id_masacre}.json"
            if f.exists(): continue
            if hechos >= MAX or solo_unir: break
            u = info.loc[(r.url_c, r.fuente)]
            t = T.texto(u.url, r.id_nota, r.medio, r.fuente, u.wb_timestamp)
            if t is None: continue
            nota = {"titulo": t["titulo"], "descripcion": t["descripcion"], "parrafos": t["parrafos"], "medio_nombre": MEDIO.get(r.medio, r.medio),
                    "fecha_publicacion": t["fecha_pagina"] or r.fecha_lectura, "solo_titular": t["de_pago"]}
            usuario, inf = mensaje(nota, r.id_masacre, P, nombres)
            js = BM.llamar(VER, MODELO, usuario)
            js["_meta"] = dict(inf, version=VER["version"], huella=VER["huella"], modelo=MODELO, digest=digest, grupo_B=r.grupo_B)
            f.write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8")
            hechos += 1
            if hechos % 25 == 0:
                print(f"  {hechos} pares, {time.time() - t0:.0f} s ({(time.time() - t0) / hechos:.1f} s por par)", flush=True)
    finally:
        if not solo_unir: soltar_candado()
    # unión
    filas = []
    for r in S.itertuples():
        f = CRUDO / f"{r.id_nota[:16]}_{r.id_masacre}.json"
        if not f.exists(): continue
        js = json.loads(f.read_text(encoding="utf-8"))
        prob = BM.validar(js, VER["esquema"])
        filas.append({"id_masacre": r.id_masacre, "medio": r.medio, "id_nota": r.id_nota, "url_c": r.url_c, "grupo_B": r.grupo_B,
                      "codigo_B": "" if prob else js.get("codigo", ""), "B_problema": "; ".join(prob),
                      **{f"B_{k}": (json.dumps(js.get(k), ensure_ascii=False) if isinstance(js.get(k), list) else js.get(k, ""))
                         for k in ("mismo_municipio", "fecha_coincide", "muertos_en_nota", "es_otra_masacre", "recuento", "fosa",
                                   "hecho_encadenado", "responsable", "ambito", "voces", "nombra_victimas", "parrafo")},
                      "B_version": VER["version"], "B_huella": VER["huella"], "B_digest": js.get("_meta", {}).get("digest", ""),
                      "B_segundos": js.get("_t", {}).get("segundos", "")})
    O = pd.DataFrame(filas)
    O.to_csv(AQUI / "datos_LOCAL/lectura_B_LOCAL.csv", index=False)
    print("pares con B:", len(O), "de", len(S), "| esta corrida:", hechos, f"({time.time() - t0:.0f} s)")
    if len(O): print(O.codigo_B.value_counts().to_dict(), "| problemas:", int((O.B_problema != "").sum()))


if __name__ == "__main__":
    main()
