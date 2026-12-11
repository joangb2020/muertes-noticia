# a10_heraldo_B.py: codificador B sobre los pares de El Heraldo de 2024 leídos en el archivo de Internet.
# Pasos (uno por llamada, todos reanudables o idempotentes):
#   preparar  copia el texto limpio de las 145 páginas de E2 (wayback_heraldo_v12\texto_LOCAL) a corpus_v10\texto_LOCAL, sin pisar
#             nada (si un archivo existe y es distinto, se detiene), y escribe la lista de B (lista_B.csv de E2, 133 pares) en
#             intermedios\ampliada_v12\heraldo_E4\lista_B_heraldo.csv.
#   control   control previo de B como a6a_control_B.py (huella b_v3 297fab8f1f y modelo 500a1f067a9f; N pares ya codificados vueltos a
#             pedir sin guardar). Salida heraldo_E4\control_B.json (no pisa el control de E1).
#   B         c04_codificador_B.py sin editar, --version b_v3, una cola; hasta tres intentos si quedan pares con problemas.
#             Salida heraldo_E4\pares_B_heraldo.csv, log en ampliada_v12\logs\B_heraldo.log, tiempos en heraldo_E4\B_tiempos.csv.
# Uso: python -I a10_heraldo_B.py preparar | control [N] | B
import sys, csv, json, time, shutil, hashlib, filecmp, subprocess, pathlib, urllib.request, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av
sys.path.insert(0, str(av.CV))
import pandas as pd

WB = av.INT / "wayback_heraldo_v12"
OUT = av.AMPLIADA / "heraldo_E4"; OUT.mkdir(exist_ok=True)
paso = sys.argv[1] if len(sys.argv) > 1 else ""

if paso == "preparar":
    dst = av.CORPUS / "texto_LOCAL"
    nuevos = iguales = 0
    for f in sorted((WB / "texto_LOCAL").rglob("*.json.gz")):
        g = dst / f.parent.name / f.name
        if g.exists():
            if not filecmp.cmp(f, g, shallow=False):
                sys.exit(f"{f.name} ya existe en el corpus con otro contenido: no se pisa")
            iguales += 1; continue
        g.parent.mkdir(exist_ok=True)
        shutil.copy2(f, g); nuevos += 1
    L = pd.read_csv(WB / "lista_B.csv", dtype=str, keep_default_na=False)
    P = pd.read_csv(WB / "pares_candidatos.csv", dtype=str, keep_default_na=False)
    L = L.merge(P[["id_nota", "id_victima", "tipo", "medio", "codigo_A"]], on=["id_nota", "id_victima"], how="left", validate="1:1")
    assert L.tipo.notna().all() and (L.medio == "heraldo").all()
    L["procedencia"] = "wayback_heraldo"
    L[["id_nota", "id_victima", "tipo", "procedencia", "medio", "prioritario_B"]].to_csv(OUT / "lista_B_heraldo.csv", index=False)
    sin_texto = [n for n in set(L.id_nota) if not (dst / n[:2] / f"{n}.json.gz").exists()]
    print(json.dumps({"texto_copiado": nuevos, "texto_ya_igual": iguales, "pares_a_B": len(L), "notas_a_B": L.id_nota.nunique(),
                      "notas_sin_texto": len(sin_texto), "codigo_A": L.codigo_A.value_counts().to_dict(),
                      "tipo": L.tipo.value_counts().to_dict()}, indent=1))

elif paso == "control":
    import b_modelo as B
    import c04_codificador_B as c04
    from cv_comun import cargar_victimas, norm
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    ver = B.cargar_version("b_v3"); dig = B.digest_modelo("qwen3:8b")
    with urllib.request.urlopen(B.OLLAMA + "/api/version", timeout=30) as r:
        ollama = json.load(r).get("version")
    sal = {"huella_b_v3": ver["huella"], "digest_qwen3_8b": dig, "ollama": ollama,
           "huella_y_modelo_del_cierre": ver["huella"] == av.HUELLA_B and dig == av.DIGEST_B}
    if not sal["huella_y_modelo_del_cierre"]:
        print(json.dumps(sal)); sys.exit("la huella o el modelo no son los del cierre: B no corre")
    V = cargar_victimas()
    P = pd.concat([pd.read_csv(av.COD / f"pares_{a}.csv", dtype=str, usecols=["id_nota", "id_victima", "codigo_B", "B_version", "B_huella"]) for a in av.ANIOS]).fillna("")
    P = P[(P.B_version == "b_v3") & (P.B_huella == av.HUELLA_B) & (P.codigo_B != "")].sample(n=n * 3, random_state=20261205)
    filas = []
    for r in P.itertuples():
        if len(filas) >= n:
            break
        fa = B.archivo_crudo(ver, "qwen3:8b", r.id_nota, r.id_victima)
        if not fa.exists():
            continue
        g = json.loads(fa.read_text(encoding="utf-8"))
        nota = c04.texto_nota(r.id_nota); vic = V.loc[r.id_victima]
        nota = dict(nota, medio_nombre=c04.NOMBRE_MEDIO.get(nota.get("medio", ""), nota.get("medio", "")))
        claves = [t for t in norm(vic["nombre"]).split() if len(t) > 3] + [norm(vic["municipio"])] + c04.VERBOS
        msg, _ = B.mensaje_usuario(nota, vic, c04.otras_victimas(V, vic), claves, ver["plantilla"])
        if hashlib.sha1(msg.encode()).hexdigest()[:12] != g["entrada"].get("mensaje_sha1"):
            filas.append({"mismo_mensaje": False}); continue
        js = B.llamar(ver, "qwen3:8b", msg)
        a = {k: v for k, v in js.items() if k != "_t"}; b = {k: v for k, v in g["salida"].items() if k != "_t"}
        filas.append({"mismo_mensaje": True, "mismo_codigo": c04.codigo_final_B(js) == c04.codigo_final_B(g["salida"]), "misma_salida": a == b,
                      "codigo_guardado": c04.codigo_final_B(g["salida"]), "codigo_nuevo": c04.codigo_final_B(js),
                      "id_nota": r.id_nota, "id_victima": r.id_victima, "segundos": js.get("_t", {}).get("segundos")})
    F = pd.DataFrame(filas); con = F[F.mismo_mensaje]
    F.to_csv(OUT / f"control_B_detalle_{dt.datetime.now():%H%M}.csv", index=False)
    sal["cambios_de_codigo"] = [f"{a} a {b}" for a, b in zip(con.codigo_guardado, con.codigo_nuevo) if a != b]
    sal.update(pares_probados=len(F), mensaje_igual_al_guardado=int(F.mismo_mensaje.sum()), mismo_codigo=int(con.mismo_codigo.sum()),
               misma_salida_completa=int(con.misma_salida.sum()), codigos_guardados=con.codigo_guardado.value_counts().to_dict(),
               segundos_por_par_mediana=float(con.segundos.median()) if len(con) else None)
    (OUT / "control_B.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(sal, indent=1, ensure_ascii=False))

elif paso == "B":
    import b_modelo as B
    ver = B.cargar_version("b_v3"); dig = B.digest_modelo("qwen3:8b")
    if ver["huella"] != av.HUELLA_B or dig != av.DIGEST_B:
        sys.exit(f"huella {ver['huella']} o modelo {dig} distintos de los del cierre: B no corre")
    ent = OUT / "lista_B_heraldo.csv"; sal = OUT / "pares_B_heraldo.csv"; ft = OUT / "B_tiempos.csv"
    n = len(pd.read_csv(ent, dtype=str))
    for intento in range(3):
        gpu = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu", "--format=csv,noheader"],
                             capture_output=True, text=True).stdout.strip()
        t0 = time.time(); ini = dt.datetime.now().isoformat(timespec="seconds")
        with open(av.AMPLIADA / "logs" / "B_heraldo.log", "a", encoding="utf-8") as log:
            log.write(f"== {ini} {ent.name} -> {sal.name}; intento {intento}; GPU antes: {gpu}\n"); log.flush()
            r = subprocess.run([av.PY, "-I", "-u", str(av.CV / "c04_codificador_B.py"), str(ent), str(sal), "--version", "b_v3"],
                               stdout=log, stderr=subprocess.STDOUT, cwd=str(av.CV))
        seg = round(time.time() - t0, 1)
        out = pd.read_csv(sal, dtype=str).fillna("") if sal.exists() else pd.DataFrame(columns=["codigo_B", "B_problemas"])
        malos = int(((out.codigo_B == "") | (out.B_problemas != "")).sum())
        nuevo = not ft.exists()
        with open(ft, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuevo: w.writerow(["lista", "intento", "inicio", "segundos", "codigo_salida", "pares", "con_problemas", "gpu_antes"])
            w.writerow(["heraldo", intento, ini, seg, r.returncode, n, malos, gpu])
        print(f"{dt.datetime.now():%H:%M:%S} heraldo: intento {intento}, {seg} s, {n} pares, con problemas {malos}, salida {r.returncode}", flush=True)
        if r.returncode != 0:
            sys.exit("FALLO")
        if malos == 0:
            break
    print(out.codigo_B.value_counts().to_dict())
else:
    sys.exit(__doc__ or "uso: preparar | control [N] | B")
