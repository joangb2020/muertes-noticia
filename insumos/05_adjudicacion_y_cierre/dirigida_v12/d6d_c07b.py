# d6d_c07b.py: c07b_pares.py (sin editar) para los grupos que la lectura dirigida toca: 2024 y 2025 nacionales y los cinco años
# regionales (La Opinión). Reescribe pares_<grupo>.csv, codigos_v10, candidatas_v10 y verdad_v10 de esos grupos.
# Control: en los pares que no son de esta tanda, ninguna columna de pares_<grupo>.csv cambia frente al respaldo.
# Salida: intermedios\dirigida_v12\c07b.json y logs\c07b_<grupo>.log. Uso: python -I d6d_c07b.py
import sys, json, subprocess, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv

GRUPOS = [("2024", False), ("2025", False)] + [(a, True) for a in ("2022", "2023", "2024", "2025", "2026")]
S = pd.read_csv(dv.DIRIGIDA / "pares_dirigida.csv", dtype=str)
LO = pd.read_csv(dv.DIRIGIDA / "pares_laopinion.csv", dtype=str)
tanda = set(zip(S.id_nota, S.id_victima)) | set(zip(LO.id_nota, LO.id_victima))
sal = {}
for anio, reg in GRUPOS:
    suf = "_regional" if reg else ""
    r = subprocess.run([dv.PY, "-I", "-u", str(dv.CV / "c07b_pares.py"), anio] + (["--fuente", "regional"] if reg else []),
                       capture_output=True, text=True, cwd=str(dv.CV))
    (dv.DIRIGIDA / "logs" / f"c07b_{anio}{suf}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"c07b falló en {anio}{suf}")
    P1 = pd.read_csv(dv.COD / f"pares_{anio}{suf}.csv", dtype=str, keep_default_na=False)
    P0 = pd.read_csv(dv.RESPALDO / "codificacion_v10" / f"pares_{anio}{suf}.csv", dtype=str, keep_default_na=False)
    k1 = list(zip(P1.id_nota, P1.id_victima)); k0 = list(zip(P0.id_nota, P0.id_victima))
    m1 = pd.Series([k in tanda for k in k1], index=P1.index); m0 = pd.Series([k in tanda for k in k0], index=P0.index)
    a = P0[~m0].reset_index(drop=True); b = P1[~m1].reset_index(drop=True)
    iguales = a.equals(b)
    g = P1[m1]
    d = {"pares": len(P1), "pares_de_esta_tanda": int(m1.sum()), "resto_identico_al_respaldo": bool(iguales),
         "tanda_leida": g.leida.value_counts().to_dict(), "tanda_fuente_codigo": g.fuente_codigo.replace("", "(sin leer)").value_counts().to_dict(),
         "tanda_codigo_final": g.codigo_final.replace("", "(sin código)").value_counts().to_dict(),
         "tanda_fuera_de_ventana_con_1": int(((g.fuera_ventana == "1") & (g.codigo_final == "1")).sum()),
         "tanda_AxB": {f"A={x} B={y}": int(n) for (x, y), n in g[(g.codigo_B != "")].groupby(["codigo_A", "codigo_B"]).size().items()}}
    if not iguales:
        d["columnas_del_resto_que_cambian"] = {c: int((a[c] != b[c]).sum()) for c in a.columns if len(a) == len(b) and (a[c] != b[c]).any()}
    sal[f"{anio}{suf}"] = d
    print(anio + suf, json.dumps(d, ensure_ascii=False), flush=True)
(dv.DIRIGIDA / "c07b.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
