# G2, paso g01: cada conclusión descriptiva central por año y para todo el periodo, con el panel que corresponde a cada año.
# Entradas (solo lectura):
#   serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv  (celdas de los once medios con la regla de catálogo de F8, columna y)
#   02_datos/base_v12_ampliada/victimas_v10.csv        (capital_dep, divipola_mpio)
#   articulo_2026-12/datos_nuevos/B_territorio_2026-12-11/victimas_territorio_LOCAL.csv (pdet, cod de municipio)
# Paneles (los de F8, sin cambios):
#   P5  blu, colombiainforma, las2orillas, vanguardia, verdadabierta; 2022-01 a 2026-09 (comparable entre años)
#   P8  P5 + caracol, infobae, lasilla; 2023-10 a 2026-09 (comparable entre sus años; 2023 = solo el cuarto trimestre)
#   M11obs  los once con la regla de catálogo; cambia el conjunto observado con el año (NO comparable entre años)
#   NUCLEO  los once con la observabilidad de la base, 2024 y 2025 (control: 64 y 28 de 418)
# Medidas por panel y año: víctimas, sin nota localizada (entre lo observado) y su cota inferior (sin nota con todos los
# medios del panel observados), intervalo de Wilson, densidad, medios con nota por víctima, concentración (víctimas con
# nota en un solo medio, sobre las que tienen nota), brecha PDET y brecha de capitales (puntos de sin nota) con intervalo
# por remuestreo de municipios (2 000 réplicas, semilla 20261212 + año).
# Salidas: datos_LOCAL/victimas_G2_LOCAL.csv, datos_LOCAL/celdas_G2_LOCAL.csv (para el nulo, g02),
#          datos_LOCAL/g01_num_LOCAL.csv (sin enmascarar), tablas/g01_por_anio.csv (enmascarada: 1 a 4 como «<5»).
import os, numpy as np, pandas as pd
MN = '<raiz_de_trabajo>/'
G2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
os.makedirs(G2 + 'datos_LOCAL', exist_ok=True); os.makedirs(G2 + 'tablas', exist_ok=True)
c = pd.read_csv(MN + '<carpeta_de_estudios>/serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv', parse_dates=['fecha'])
v = pd.read_csv(MN + '02_datos/base_v12_ampliada/victimas_v10.csv', dtype={'divipola_mpio': str})
T = pd.read_csv(MN + 'articulo_2026-12/datos_nuevos/B_territorio_2026-12-11/victimas_territorio_LOCAL.csv', dtype=str)
c = c.merge(v[['id_victima', 'capital_dep']], on='id_victima', how='left').merge(T[['id_victima', 'pdet', 'cod']], on='id_victima', how='left')
assert c.pdet.notna().all() and c.capital_dep.notna().all()
c['pdet'] = c.pdet.astype(int)

P5 = ['blu', 'colombiainforma', 'las2orillas', 'vanguardia', 'verdadabierta']
P8 = P5 + ['caracol', 'infobae', 'lasilla']
ONCE = sorted(c.medio.unique()); assert len(ONCE) == 11

# --- control: núcleo con la observabilidad de la base
n = c[c.anio.isin([2024, 2025])]; g = n.groupby('id_victima')
assert (g.ngroups, int((g.z_corte.max().fillna(0) == 0).sum()), int(((g.z_corte.max().fillna(0) == 0) & (g.z_corte.count() == 11)).sum())) == (418, 64, 28)

cs = c[c.fecha < '2026-10-01'].copy()          # como F8: la lista termina el 2 de octubre de 2026
MARCOS = {'P5': (P5, '2022-01-01', 'y'), 'P8': (P8, '2023-10-01', 'y'), 'M11obs': (ONCE, '2022-01-01', 'y'),
          'NUCLEO': (ONCE, '2024-01-01', 'z_corte')}
filas = []; celdas = []
for marco, (meds, desde, col) in MARCOS.items():
    d = cs[cs.medio.isin(meds) & (cs.fecha >= desde)].copy()
    if marco == 'NUCLEO': d = c[c.medio.isin(meds) & c.anio.isin([2024, 2025])].copy()
    d['yy'] = d[col]
    celdas.append(d.assign(marco=marco)[['marco', 'id_victima', 'id_hecho', 'medio', 'anio', 'region', 'yy']])
    gg = d.groupby('id_victima')
    vv = pd.DataFrame({'n_obs': gg.yy.count(), 'unos': gg.yy.sum(min_count=1).fillna(0)})
    for k in ['anio', 'fecha', 'rol', 'region', 'id_hecho', 'victimas_hecho', 'pdet', 'capital_dep', 'cod']:
        vv[k] = gg[k].first()
    vv['k'] = len(meds); vv['marco'] = marco
    vv['sin'] = (vv.unos == 0).astype(int); vv['sin_cota'] = ((vv.unos == 0) & (vv.n_obs == vv.k)).astype(int)
    filas.append(vv.reset_index())
V = pd.concat(filas, ignore_index=True)
V.to_csv(G2 + 'datos_LOCAL/victimas_G2_LOCAL.csv', index=False)
pd.concat(celdas, ignore_index=True).to_csv(G2 + 'datos_LOCAL/celdas_G2_LOCAL.csv', index=False)

def wilson(x, n, z=1.96):
    p = x / n; den = 1 + z * z / n; cen = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (cen - h), 100 * (cen + h)

def brecha_boot(d, col, semilla, B=2000):
    # sin nota (grupo 1) menos sin nota (grupo 0), en puntos; remuestreo de municipios
    rng = np.random.default_rng(semilla)
    e = pd.DataFrame({'cod': d.cod.values, 's1': (d.sin * (d[col] == 1)).values, 'n1': (d[col] == 1).astype(int).values,
                      's0': (d.sin * (d[col] == 0)).values, 'n0': (d[col] == 0).astype(int).values})
    m = e.groupby('cod')[['s1', 'n1', 's0', 'n0']].sum()
    A = m[['s1', 'n1', 's0', 'n0']].to_numpy(float)
    idx = rng.integers(0, len(A), size=(B, len(A)))
    S = A[idx].sum(1)
    with np.errstate(invalid='ignore', divide='ignore'):
        b = 100 * (S[:, 0] / S[:, 1] - S[:, 2] / S[:, 3])
    b = b[np.isfinite(b)]
    return np.percentile(b, [2.5, 97.5]) if len(b) > 100 else (np.nan, np.nan)

def resume(d, semilla):
    n = len(d); a = int(d.sin.sum()); b = int(d.sin_cota.sum()); la, ua = wilson(a, n)
    con = d[d.unos > 0]
    o = {'victimas': n, 'sin_nota': a, 'pct_sin_nota': 100 * a / n, 'ic_inf': la, 'ic_sup': ua,
         'cota_inferior': b, 'pct_cota_inferior': 100 * b / n,
         'celdas_obs': int(d.n_obs.sum()), 'frac_obs': d.n_obs.sum() / d.k.sum(), 'notas': int(d.unos.sum()),
         'densidad': d.unos.sum() / d.n_obs.sum(), 'medios_por_victima': d.unos.mean(),
         'con_nota': len(con), 'un_solo_medio': int((con.unos == 1).sum()),
         'pct_un_solo_medio': 100 * (con.unos == 1).mean() if len(con) else np.nan,
         'hechos_varias': int((d.victimas_hecho > 1).sum())}
    for col, nom in (('pdet', 'pdet'), ('capital_dep', 'capital')):
        g1 = d[d[col] == 1]; g0 = d[d[col] == 0]
        o[f'n_{nom}'] = len(g1); o[f'sin_{nom}'] = int(g1.sin.sum()); o[f'pct_sin_{nom}'] = 100 * g1.sin.mean() if len(g1) else np.nan
        o[f'n_no_{nom}'] = len(g0); o[f'sin_no_{nom}'] = int(g0.sin.sum()); o[f'pct_sin_no_{nom}'] = 100 * g0.sin.mean() if len(g0) else np.nan
        o[f'brecha_{nom}'] = o[f'pct_sin_{nom}'] - o[f'pct_sin_no_{nom}']
        lo, hi = brecha_boot(d, col, semilla); o[f'brecha_{nom}_inf'] = lo; o[f'brecha_{nom}_sup'] = hi
        # cota inferior por grupo (si todo lo no observado fuera nota)
        o[f'pct_cota_{nom}'] = 100 * g1.sin_cota.mean() if len(g1) else np.nan
        o[f'pct_cota_no_{nom}'] = 100 * g0.sin_cota.mean() if len(g0) else np.nan
    return o

def brecha_estrat(D, col, semilla, B=2000):
    # brecha de todo el periodo estratificada por año (media de las brechas anuales con pesos n1 n0 / (n1 + n0), como
    # Mantel y Haenszel para diferencias), para no mezclar años con distinto conjunto de medios; remuestreo de municipios
    def est(sub):
        num = den = 0.0
        for _, x in sub.groupby('anio'):
            n1 = (x[col] == 1).sum(); n0 = (x[col] == 0).sum()
            if n1 == 0 or n0 == 0: continue
            w = n1 * n0 / (n1 + n0); num += w * (x.sin[x[col] == 1].mean() - x.sin[x[col] == 0].mean()); den += w
        return 100 * num / den
    obs = est(D); rng = np.random.default_rng(semilla); grupos = [x for _, x in D.groupby('cod')]
    bs = [est(pd.concat([grupos[i] for i in rng.integers(0, len(grupos), len(grupos))])) for _ in range(B)]
    return obs, *np.percentile(bs, [2.5, 97.5])

out = []
for marco in MARCOS:
    D = V[V.marco == marco]
    for anio in sorted(D.anio.unique()):
        out.append({'marco': marco, 'periodo': str(anio), **resume(D[D.anio == anio], 20261212 + int(anio))})
    o = {'marco': marco, 'periodo': 'todo', **resume(D, 20261212)}
    for col, nom in (('pdet', 'pdet'), ('capital_dep', 'capital')):
        o[f'brecha_{nom}_estrat'], o[f'brecha_{nom}_estrat_inf'], o[f'brecha_{nom}_estrat_sup'] = brecha_estrat(D, col, 20261213, 500)
    out.append(o)
NUM = pd.DataFrame(out)
NUM.to_csv(G2 + 'datos_LOCAL/g01_num_LOCAL.csv', index=False)

# --- tabla para salir: conteos de 1 a 4 como «<5»; si un subgrupo queda en <5 se ocultan también el otro subgrupo y la
# brecha (sin despeje por resta)
def m5(x):
    x = int(x); return '<5' if 1 <= x <= 4 else str(x)
t = NUM.copy()
for nom in ('pdet', 'capital'):
    peq = t[f'sin_{nom}'].between(1, 4) | t[f'sin_no_{nom}'].between(1, 4)
    for col in (f'sin_{nom}', f'sin_no_{nom}', f'pct_sin_{nom}', f'pct_sin_no_{nom}', f'brecha_{nom}', f'brecha_{nom}_inf', f'brecha_{nom}_sup',
                f'pct_cota_{nom}', f'pct_cota_no_{nom}'):
        t[col] = t[col].astype(object); t.loc[peq, col] = '<5' if col.startswith('sin_') else np.nan
for col in ('victimas', 'sin_nota', 'cota_inferior', 'notas', 'con_nota', 'un_solo_medio', 'hechos_varias', 'n_pdet', 'n_no_pdet',
            'n_capital', 'n_no_capital', 'sin_pdet', 'sin_no_pdet', 'sin_capital', 'sin_no_capital'):
    t[col] = [m5(x) if not isinstance(x, str) else x for x in t[col]]
for a, p in (('sin_nota', 'pct_sin_nota'), ('cota_inferior', 'pct_cota_inferior'), ('un_solo_medio', 'pct_un_solo_medio')):
    t[p] = t[p].astype(object); t.loc[t[a] == '<5', p] = np.nan
t.round(3).to_csv(G2 + 'tablas/g01_por_anio.csv', index=False)

pd.set_option('display.width', 250); pd.set_option('display.max_columns', 60)
print(NUM[['marco', 'periodo', 'victimas', 'pct_sin_nota', 'pct_cota_inferior', 'densidad', 'medios_por_victima', 'pct_un_solo_medio']].round(3).to_string())
print(NUM[['marco', 'periodo', 'n_pdet', 'pct_sin_pdet', 'pct_sin_no_pdet', 'brecha_pdet', 'brecha_pdet_inf', 'brecha_pdet_sup',
           'n_capital', 'pct_sin_capital', 'pct_sin_no_capital', 'brecha_capital', 'brecha_capital_inf', 'brecha_capital_sup']].round(1).to_string())
print(NUM.loc[NUM.periodo == 'todo', ['marco'] + [c for c in NUM.columns if 'estrat' in c]].round(1).to_string())
