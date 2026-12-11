# diferencias.py: v9 frente a v10 en 2024 y 2025. Uso: python -I diferencias.py
# Separa dos efectos: (a) lista de víctimas nueva (418 en vez de 419; mismo nombre, lugar y fecha en las otras 418) con las reglas de
# la v9, y (b) reglas v10. Cruza con la verdad leída disponible hoy, sin recodificar: códigos por par de la v9 ("doble" = adjudicado
# de los dos codificadores automáticos; "A" = codificador de reglas). Ninguna de esas lecturas es humana.
# Salidas en intermedios\instrumento_v10\: diferencias_<anio>.csv (una fila por celda, sin nombres ni URL), verdad_hoy_<anio>.csv,
# diferencias_resumen.json y diferencias_tablas.md (tablas para el informe).
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import instrumento as I, verdad as V, datos as D, correr as C

ONCE = [m for m in I.MEDIOS if m != "pulzo"]       # el marco de once medios de la v9
REN = {"nota localizada": "nota localizada", "ausencia en ventana cubierta": "ausencia", "lectura ambigua": "ambigua",
       "ventana no observada": "no observada", "nota en ventana incompleta": "nota en ventana incompleta", "positivo R por leer": "positivo R por leer"}


def tabla(s, filas, cols):
    t = pd.crosstab(s[filas], s[cols], margins=True, margins_name="total")
    return t


def md(t, titulo):
    t = t.copy(); t.index = [str(i) for i in t.index]
    cab = "| " + " | ".join([titulo] + [str(c) for c in t.columns]) + " |"
    sep = "|" + "---|" * (len(t.columns) + 1)
    filas = ["| " + " | ".join([i] + [f"{int(v):,}".replace(",", " ") if isinstance(v, (int, np.integer, float)) and not pd.isna(v) else str(v) for v in r]) + " |"
             for i, r in zip(t.index, t.values)]
    return "\n".join([cab, sep] + filas)


def cifra_cruda(cel, vic, col_z):
    g = cel[cel.medio.isin(ONCE)].groupby("id_caso")[col_z].apply(lambda s: int((s == 1).any()))
    g = g.reindex(vic.id_caso).fillna(0)
    return int((g == 0).sum()), len(g)


def main():
    out, textos = {}, []
    ent = pd.read_csv(D.V9 / "entrega" / "data" / "celdas.csv").rename(columns={"id": "id_caso"})
    ent["z_v9"] = ent.z_relectura.combine_first(ent.z_validacion).combine_first(ent.z_reglas)
    for anio in (2025, 2024):
        vic = D.casos_v10(anio)
        v9o = pd.read_csv(D.ORIG_V9[anio]["estados"])[["id_caso", "medio", "estado", "regla", "y"]]
        v9n, _ = C.correr_v9(anio, casos=vic)        # reglas de la v9 sobre la lista nueva
        v10 = pd.read_csv(D.SAL / f"celdas_{anio}.csv")
        ev = pd.read_csv(D.SAL / f"evidencia_{anio}.csv")
        d = v10.merge(v9n[["id_caso", "medio", "estado", "regla", "y"]].rename(columns={"estado": "estado_v9_lista_nueva", "regla": "regla_v9n", "y": "y_v9n"}),
                      on=["id_caso", "medio"], how="left")
        d = d.merge(v9o.rename(columns={"estado": "estado_v9", "regla": "regla_v9", "y": "y_v9"}), on=["id_caso", "medio"], how="left")
        d = d.merge(ent[ent.anio == anio][["id_caso", "medio", "z_v9", "z_relectura", "z_validacion", "z_reglas", "estado"]].rename(columns={"estado": "estado_v9_entrega"}),
                    on=["id_caso", "medio"], how="left")
        d = d.merge(vic[["id_caso", "rol", "region"]], on="id_caso", how="left")
        for c in ("estado_v9", "estado_v9_lista_nueva", "estado_instrumento"): d[c] = d[c].map(REN).fillna(d[c])
        # motivo dominante de la v10 en la celda
        mot = ev[ev.tipo == "instrumento"].groupby(["id_caso", "medio"]).motivo.agg(lambda s: ";".join(sorted({m for m in s.fillna("") if m})))
        d = d.merge(mot.rename("motivos_v10").reset_index(), on=["id_caso", "medio"], how="left")
        # verdad leída disponible hoy con la función única
        cod = D.codigos_v9(anio); cod["url_canonica"] = cod.url.map(I.url_canonica)
        cand = ev[ev.tipo.isin(["instrumento", "extra", "ampliada"])][["id_caso", "medio", "url_canonica", "tipo", "prioridad_ampliada"]]
        # nunca 1 sin nombre en las ampliadas: el nombre se busca en el cuerpo en caché (confirmar_por_cuerpo)
        amp = set(map(tuple, cand[cand.tipo == "ampliada"][["id_caso", "url_canonica"]].values))
        import validar_ampliada as VA
        nom = vic.set_index("id_caso")
        cod["nombre_en_cuerpo"] = 0
        for k in cod.index[[(i, u) in amp and str(c).strip() in ("1", "1.0") for i, u, c in zip(cod.id_caso, cod.url_canonica, cod.codigo)]]:
            t, _ = VA.cuerpo(cod.url[k])
            if t and cod.id_caso[k] in nom.index:
                cod.loc[k, "nombre_en_cuerpo"] = int(I.confirmar_por_cuerpo(t, nom.nombre[cod.id_caso[k]])["resultado"] == "nombre")
        cel = d[["id_caso", "medio", "obs_estricta", "estado_instrumento"]].copy()
        cel["estado_instrumento"] = cel.estado_instrumento.map({"ambigua": "lectura ambigua"}).fillna(cel.estado_instrumento)
        va = V.verdad_celdas(cel, cand, cod, prioridad_fuentes=("doble", "A"))
        v1 = V.verdad_celdas(cel, cand, cod, prioridad_fuentes=("doble", "A"), tipos_requeridos={"instrumento", "extra"})
        v3 = V.verdad_celdas(cel, cand, cod, prioridad_fuentes=("doble", "A"), prioridad_max_ampliada=3)
        d = d.merge(v3[["id_caso", "medio", "estado_verdad"]].rename(columns={"estado_verdad": "estado_verdad_ampliada_hasta_p3"}), on=["id_caso", "medio"])
        d = d.merge(v1[["id_caso", "medio", "estado_verdad", "z"]].rename(columns={"estado_verdad": "estado_verdad_primera_pasada", "z": "z_primera_pasada"}),
                    on=["id_caso", "medio"])
        vd = V.verdad_celdas(cel, cand, cod, fuentes_validas={"doble"})
        d = d.merge(va.add_suffix("_hoy").rename(columns={"id_caso_hoy": "id_caso", "medio_hoy": "medio"}), on=["id_caso", "medio"])
        d = d.merge(vd[["id_caso", "medio", "estado_verdad", "z"]].rename(columns={"estado_verdad": "estado_verdad_solo_doble", "z": "z_solo_doble"}), on=["id_caso", "medio"])
        d["cambia_lista"] = d.estado_v9 != d.estado_v9_lista_nueva
        d["cambia_reglas"] = d.estado_v9_lista_nueva != d.estado_instrumento
        keep = ["id_caso", "medio", "rol", "region", "crisis", "estado_v9", "estado_v9_lista_nueva", "estado_instrumento", "regla_v9", "regla", "y_v9", "y", "y_np",
                "incierta", "motivos_v10", "n_candidatas", "n_candidatas_instrumento", "n_candidatas_extra", "n_previas", "z_v9", "estado_verdad_hoy", "z_hoy",
                "n_leidas_hoy", "n_pendientes_hoy", "n_x_hoy", "fuente_z_hoy", "estado_verdad_solo_doble", "z_solo_doble", "estado_verdad_primera_pasada", "z_primera_pasada", "n_ampliadas", "n_ampliadas_p12",
                "cambia_lista", "cambia_reglas"]
        d[keep].to_csv(D.SAL / f"diferencias_{anio}.csv", index=False)
        d[["id_caso", "medio", "estado_verdad_hoy", "z_hoy", "n_candidatas_hoy", "n_leidas_hoy", "n_pendientes_hoy", "n_x_hoy", "fuente_z_hoy",
           "estado_verdad_solo_doble", "z_solo_doble", "estado_verdad_primera_pasada", "z_primera_pasada"]].to_csv(D.SAL / f"verdad_hoy_{anio}.csv", index=False)
        o = d[d.medio.isin(ONCE)]
        r = {"celdas_once_medios": len(o), "victimas": int(vic.id_caso.nunique()),
             "cambian_por_lista": int(o.cambia_lista.sum()), "cambian_por_reglas": int(o.cambia_reglas.sum()),
             "estados_v9": o.estado_v9.value_counts().to_dict(), "estados_v10": o.estado_instrumento.value_counts().to_dict(),
             "verdad_hoy": o.estado_verdad_hoy.value_counts().to_dict(), "verdad_hoy_primera_pasada": o.estado_verdad_primera_pasada.value_counts().to_dict(),
             "verdad_hoy_ampliada_hasta_p3": o.estado_verdad_ampliada_hasta_p3.value_counts().to_dict(), "verdad_solo_doble": o.estado_verdad_solo_doble.value_counts().to_dict()}
        sin9, n9 = cifra_cruda(o, vic, "z_v9")
        sinh, nh = cifra_cruda(o, vic, "z_hoy")
        sind, nd = cifra_cruda(o, vic, "z_solo_doble")
        sin1, _ = cifra_cruda(o, vic, "z_primera_pasada")
        gv = o.groupby("id_caso")
        sin_nota = gv.z_hoy.apply(lambda s: not (s == 1).any())
        pend = gv.estado_verdad_hoy.apply(lambda s: s.isin(["candidatas_pendientes", "ambigua"]).any())
        r["cifra_cruda"] = {"v9_entrega_lista_nueva": [sin9, n9], "v10_hoy_doble_y_A": [sinh, nh], "v10_hoy_solo_doble": [sind, nd], "v10_hoy_solo_primera_pasada": [sin1, nh],
                            "v10_sin_nota_con_celdas_pendientes": int((sin_nota & pend).sum()),
                            "v10_sin_nota_todo_resuelto": int((sin_nota & ~pend).sum())}
        # notas leídas con 1 en la v9 que la v10 ya no propone como candidatas de esa víctima (pérdida por las reglas nuevas)
        uno = cod[cod.codigo.astype(str).str.strip().isin(["1", "1.0"])][["id_caso", "url_canonica", "fuente"]]
        uno = uno.groupby(["id_caso", "url_canonica"]).fuente.agg(lambda s: "doble" if "doble" in set(s) else "A").reset_index()
        todas = set(zip(ev.id_caso, ev.url_canonica))
        perd = uno[[(i, u) not in todas for i, u in zip(uno.id_caso, uno.url_canonica)]]
        perd = perd[perd.id_caso.isin(vic.id_caso)]
        r["pares_leidos_con_1_que_la_v10_no_propone"] = {"pares": len(perd), "victimas": int(perd.id_caso.nunique()), "por_fuente": perd.fuente.value_counts().to_dict(),
                                                         "de_ellos_con_otra_nota_1_en_v10": int(perd.id_caso.isin(o[o.z_hoy == 1].id_caso).sum())}
        perd.drop(columns=["url_canonica"]).assign(url_md5=[__import__("hashlib").md5(u.encode()).hexdigest() for u in perd.url_canonica]).to_csv(D.SAL / f"perdidas_con_1_{anio}.csv", index=False)
        r["urls_pendientes_de_leer"] = int(len(set(ev[ev.tipo.isin(["instrumento", "extra"])].url.map(I.url_canonica)) - set(cod.url_canonica)))
        out[anio] = r
        t1 = tabla(o, "estado_v9", "estado_instrumento")
        textos.append(f"### {anio}: estado de la v9 (filas) frente a la v10 (columnas), once medios\n\n" + md(t1, "v9 \\ v10"))
        ch = o[o.cambia_reglas]
        textos.append(f"### {anio}: celdas que cambian por las reglas, por regla de la v9 (lista nueva)\n\n" + md(tabla(ch.assign(regla_v9n=ch.regla_v9.fillna("ninguna")), "regla_v9n", "estado_instrumento"), "regla v9"))
        textos.append(f"### {anio}: celdas que cambian por las reglas, por medio\n\n" + md(tabla(ch, "medio", "estado_instrumento"), "medio"))
        textos.append(f"### {anio}: celdas que cambian por las reglas, por rol y región\n\n" + md(tabla(ch, "region", "estado_instrumento"), "región") + "\n\n" + md(tabla(ch, "rol", "estado_instrumento"), "rol"))
        textos.append(f"### {anio}: verdad por celda hoy (función única; códigos doble y A de la v9) frente al estado v10\n\n" + md(tabla(o, "estado_instrumento", "estado_verdad_hoy"), "estado v10"))
        print(anio, json.dumps(r, ensure_ascii=False, default=int), flush=True)
    (D.SAL / "diferencias_resumen.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=int), encoding="utf-8")
    (D.SAL / "diferencias_tablas.md").write_text("\n\n".join(textos) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
