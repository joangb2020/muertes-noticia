# G2, paso g05 (parte 3): medios locales y regionales en todos los años, 2022 a 2026, sin descargas nuevas.
# Fuentes (solo lectura):
#   - capa regional de la base (celdas_v10.csv, capa = regional: ocho medios del proyecto con alcance propio; protocolo
#     completo de la base); observabilidad por medio y año en medios_v10.csv;
#   - Pulzo (capa nacional, fuera del marco; mapa útil solo en 2022 y 2023);
#   - marco ampliado de F2 fuera del núcleo: notas recuperadas del archivo de Internet para víctimas de 2022 y 2023
#     (marco_ampliado/f08_codigos_finales.csv, periodo 2022_2023; lectura automática A y B con adjudicación).
#   - G2 g01: víctimas sin nota en los once medios con la regla de catálogo de F8 (M11obs), en P5 y en P8.
# Medidas por año: víctimas dentro del alcance de algún regional, parte con nota regional, densidad por medio regional;
# escalera del año: sin nota en los once (M11obs) -> + capa regional -> + Pulzo -> + archivo de Internet (F2).
# Salidas: tablas/g05_locales_anio.csv, tablas/g05_regionales_medio_anio.csv, tablas/g05_escalera_anio.csv (1 a 4 como «<5»).
import os, numpy as np, pandas as pd
MN = '<raiz_de_trabajo>/'
G2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
C = pd.read_csv(MN + '02_datos/base_v12_ampliada/celdas_v10.csv', dtype=str, keep_default_na=False)
V = pd.read_csv(MN + '02_datos/base_v12_ampliada/victimas_v10.csv', dtype=str, keep_default_na=False)
VG = pd.read_csv(G2 + 'datos_LOCAL/victimas_G2_LOCAL.csv', dtype={'id_victima': str})
F2 = pd.read_csv(MN + '<carpeta_de_estudios>/marco_ampliado/f08_codigos_finales.csv', dtype=str, keep_default_na=False)
V = V[V.fecha < '2026-10-01']
anio = dict(zip(V.id_victima, V.anio.astype(int)))

def m5(x):
    x = int(x); return '<5' if 1 <= x <= 4 else str(x)

R = C[(C.capa == 'regional') & C.id_victima.isin(anio)].copy(); R['anio'] = R.id_victima.map(anio)
R['uno'] = R.codigo_celda == '1'; R['obs'] = R.codigo_celda.isin(['1', '0_leido', '0_sin_candidatas', '0_corte'])
Rd = R[R.alcance == 'dentro']
# por medio regional y año
t = Rd.groupby(['medio', 'anio']).agg(celdas_dentro=('uno', 'size'), observadas=('obs', 'sum'), con_nota=('uno', 'sum')).reset_index()
t['densidad'] = (t.con_nota / t.observadas.where(t.observadas > 0)).round(3)
tm = t.copy()
for k in ('celdas_dentro', 'observadas', 'con_nota'): tm[k] = tm[k].map(m5)
tm.to_csv(G2 + 'tablas/g05_regionales_medio_anio.csv', index=False)

# por víctima
gv = Rd.groupby('id_victima').agg(reg_dentro=('uno', 'size'), reg_obs=('obs', 'sum'), reg_unos=('uno', 'sum'))
pul = C[(C.medio == 'pulzo') & C.id_victima.isin(anio)].set_index('id_victima').codigo_celda
f2 = F2[(F2.periodo == '2022_2023') & (F2.codigo_final == '1')].id_victima.unique()
out, esc = [], []
for a in range(2022, 2027):
    ids = [i for i, y in anio.items() if y == a]
    g = gv.reindex(ids)
    dentro = g.reg_dentro.notna(); obs = g.reg_obs.fillna(0) > 0; con = g.reg_unos.fillna(0) > 0
    M = VG[(VG.marco == 'M11obs') & (VG.anio == a)].set_index('id_victima')
    P5 = VG[(VG.marco == 'P5') & (VG.anio == a)].set_index('id_victima')
    sinM = set(M.index[M.sin == 1]); sinP5 = set(P5.index[P5.sin == 1])
    conreg = set(g.index[con])
    o = {'anio': a, 'victimas': len(ids), 'en_alcance_regional': int(dentro.sum()), 'con_celda_regional_observada': int(obs.sum()),
         'con_nota_regional': int(con.sum()), 'pct_con_nota_regional_de_observadas': round(100 * con.sum() / obs.sum(), 1),
         'sin_nota_once': len(sinM), 'de_ellas_con_nota_regional': len(sinM & conreg),
         'sin_nota_P5': len(sinP5), 'de_ellas_con_nota_regional_P5': len(sinP5 & conreg),
         'con_nota_regional_y_sin_nota_once_pct_de_con_regional': round(100 * len(sinM & conreg) / max(len(conreg), 1), 1)}
    # sin Radio Nacional (alcance en todo el país): solo los siete medios con sede regional o local
    gs = Rd[(Rd.medio != 'radionacional') & Rd.id_victima.isin(ids)].groupby('id_victima').agg(o_=('obs', 'sum'), u_=('uno', 'sum'))
    cons = set(gs.index[gs.u_ > 0])
    o.update({'en_alcance_sede_local': len(gs), 'con_obs_sede_local': int((gs.o_ > 0).sum()), 'con_nota_sede_local': len(cons),
              'pct_con_nota_sede_local_de_observadas': round(100 * len(cons) / max(int((gs.o_ > 0).sum()), 1), 1),
              'sin_nota_once_con_nota_sede_local': len(sinM & cons)})
    out.append(o)
    # escalera del año
    s0 = sinM; s1 = s0 - conreg
    pz = set(pul.reindex(ids)[pul.reindex(ids) == '1'].index); s2 = s1 - pz
    s3 = s2 - set(f2)
    esc.append({'anio': a, 'victimas': len(ids), 'once_medios_M11obs': len(s0), 'mas_capa_regional': len(s1), 'mas_pulzo': len(s2),
                'mas_archivo_internet_F2': len(s3), 'pct_final': round(100 * len(s3) / len(ids), 1),
                'pulzo_observado': int(a in (2022, 2023))})
O = pd.DataFrame(out); E = pd.DataFrame(esc)
pd.set_option('display.width', 250)
print(O.to_string()); print(E.to_string()); print(t.to_string())
Om = O.copy()
for k in ('en_alcance_regional', 'con_celda_regional_observada', 'con_nota_regional', 'sin_nota_once', 'de_ellas_con_nota_regional',
          'sin_nota_P5', 'de_ellas_con_nota_regional_P5', 'en_alcance_sede_local', 'con_obs_sede_local', 'con_nota_sede_local', 'sin_nota_once_con_nota_sede_local'):
    Om[k] = Om[k].map(m5)
# el porcentaje no debe dejar despejar un conteo enmascarado
Om['con_nota_regional_y_sin_nota_once_pct_de_con_regional'] = [
    '<5 casos' if c == '<5' else p for c, p in zip(Om['de_ellas_con_nota_regional'], Om['con_nota_regional_y_sin_nota_once_pct_de_con_regional'])]
Om.to_csv(G2 + 'tablas/g05_locales_anio.csv', index=False)
Em = E.copy()
for k in ('once_medios_M11obs', 'mas_capa_regional', 'mas_pulzo', 'mas_archivo_internet_F2'): Em[k] = Em[k].map(m5)
Em.to_csv(G2 + 'tablas/g05_escalera_anio.csv', index=False)
# tipo de medio local frente a nacional entre las víctimas con nota regional: cuántas tienen nota SOLO regional, por año
