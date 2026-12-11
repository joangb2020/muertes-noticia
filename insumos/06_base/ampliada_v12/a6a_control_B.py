# a6a_control_B.py: control previo del codificador B antes de la ampliación (copia de dirigida_v12\d6a_control_B.py; salida en ampliada_v12).
#   1. La huella de la instrucción b_v3 y el resumen del modelo qwen3:8b deben ser los del cierre (297fab8f1f y 500a1f067a9f).
#      Si no, sale con error y B no corre.
#   2. Ollama cambió de 0.40.18 (cierre) a 0.40.19: se vuelven a pedir N pares que B ya codificó en el cierre (muestra con semilla
#      fija entre los pares de 2024 y 2025 con salida cruda guardada) y se compara la salida nueva con la guardada, sin guardar nada
#      en b_crudo_LOCAL. Informa cuántos repiten el mismo código y cuántos la misma salida completa.
# Salida: intermedios\ampliada_v12\control_B.json. Uso: python -I d6a_control_B.py [N]
import sys, json, hashlib, pathlib, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as dv
sys.path.insert(0, str(dv.CV))
import pandas as pd
import b_modelo as B
import c04_codificador_B as c04
from cv_comun import cargar_victimas, norm

HUELLA, DIGEST = "297fab8f1f", "500a1f067a9f"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
ver = B.cargar_version("b_v3"); dig = B.digest_modelo("qwen3:8b")
with urllib.request.urlopen(B.OLLAMA + "/api/version", timeout=30) as r:
    ollama = json.load(r).get("version")
sal = {"huella_b_v3": ver["huella"], "digest_qwen3_8b": dig, "ollama": ollama, "huella_y_modelo_del_cierre": ver["huella"] == HUELLA and dig == DIGEST}
if not sal["huella_y_modelo_del_cierre"]:
    print(json.dumps(sal)); sys.exit("la huella o el modelo no son los del cierre: B no corre")
V = cargar_victimas()
P = pd.concat([pd.read_csv(dv.COD / f"pares_{a}.csv", dtype=str, usecols=["id_nota", "id_victima", "codigo_B", "B_version", "B_huella", "leida"]) for a in dv.ANIOS]).fillna("")
P = P[(P.B_version == "b_v3") & (P.B_huella == HUELLA) & (P.codigo_B != "")].sample(n=n * 3, random_state=20261204)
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
    mismo_msg = hashlib.sha1(msg.encode()).hexdigest()[:12] == g["entrada"].get("mensaje_sha1")
    if not mismo_msg:
        filas.append({"mismo_mensaje": False}); continue
    js = B.llamar(ver, "qwen3:8b", msg)
    a = {k: v for k, v in js.items() if k != "_t"}; b = {k: v for k, v in g["salida"].items() if k != "_t"}
    filas.append({"mismo_mensaje": True, "mismo_codigo": c04.codigo_final_B(js) == c04.codigo_final_B(g["salida"]), "misma_salida": a == b,
                  "codigo_guardado": c04.codigo_final_B(g["salida"]), "segundos": js.get("_t", {}).get("segundos")})
F = pd.DataFrame(filas)
con = F[F.mismo_mensaje]
sal.update(pares_probados=len(F), mensaje_igual_al_guardado=int(F.mismo_mensaje.sum()), mismo_codigo=int(con.mismo_codigo.sum()),
           misma_salida_completa=int(con.misma_salida.sum()), codigos_guardados=con.codigo_guardado.value_counts().to_dict(),
           segundos_por_par_mediana=float(con.segundos.median()) if len(con) else None)
(dv.AMPLIADA / "control_B.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
