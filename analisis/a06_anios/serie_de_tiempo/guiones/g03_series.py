# g03: series por mes, trimestre, semestre y año en tres marcos, con cotas y bandas.
# Entrada: datos_LOCAL/celdas_serie_LOCAL.csv (g02). Semilla fija para el bootstrap.
# Marcos:
#   P6  panel largo: blu, colombiainforma, espectador, las2orillas, vanguardia, verdadabierta; 2022-01 a 2026-09
#       (medios con al menos 75 % de celdas observadas en cada trimestre del periodo)
#   P10 panel ancho: P6 + cambio, caracol, infobae, lasilla; 2023-10 a 2026-09 (al menos 50 % en cada trimestre)
#   P7  sensibilidad: P6 + cambio; 2022-01 a 2026-09
#   M11 marco completo: los once, toda celda observada; 2022-01 a 2026-09 (NO comparable: cambia el conjunto de medios)
# Salidas: datos_LOCAL/victimas_serie_LOCAL.csv (una fila por víctima y marco), datos_LOCAL/series_num_LOCAL.csv (sin
# enmascarar, para figuras y modelos) y tablas/g03_series_<periodo>.csv (enmascaradas: conteos de 1 a 4 como «<5»).
import os, numpy as np, pandas as pd
DIR_ST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(20261211)
c = pd.read_csv(DIR_ST + '/datos_LOCAL/celdas_serie_LOCAL.csv', parse_dates=['fecha'])
c = c[c.fecha < '2026-10-01'].copy()          # la lista termina el 2026-10-02; octubre de 2026 trae dos días

# Marcos definitivos (ver LEEME.md). El Espectador y Cambio quedan fuera de los paneles principales:
# la parte de sus candidatas leídas solo por el titular (notas de pago) cambia entre años (g02b), y con ella la
# probabilidad de hallar el nombre: su serie mezcla cobertura e instrumento.
P5 = ['blu', 'colombiainforma', 'las2orillas', 'vanguardia', 'verdadabierta']
MARCOS = {   # nombre: (medios, desde, columna de valor)
    'P5': (P5, '2022-01-01', 'y'),
    'P5c': (P5, '2022-01-01', 'y_comun'),
    'P6': (P5 + ['espectador'], '2022-01-01', 'y'),
    'P7': (P5 + ['espectador', 'cambio'], '2022-01-01', 'y'),
    'P8': (P5 + ['caracol', 'infobae', 'lasilla'], '2023-10-01', 'y'),
    'P8c': (P5 + ['caracol', 'infobae', 'lasilla'], '2023-10-01', 'y_comun'),
    'P10': (P5 + ['caracol', 'infobae', 'lasilla', 'espectador', 'cambio'], '2023-10-01', 'y'),
    'M11': (sorted(c.medio.unique()), '2022-01-01', 'y'),
}

# --- control: el marco completo con la observabilidad de la base reproduce el núcleo (64 y 28 de 418)
n = c[(c.anio.isin([2024, 2025]))]
g = n.groupby('id_victima')
alta = (g.z_corte.max().fillna(0) == 0).sum(); baja = ((g.z_corte.max().fillna(0) == 0) & (g.z_corte.count() == 11)).sum()
print('control nucleo: victimas', g.ngroups, 'sin nota', alta, 'cota inferior', baja)
assert (g.ngroups, alta, baja) == (418, 64, 28)

filas = []
for marco, (meds, desde, ycol) in MARCOS.items():
    d = c[c.medio.isin(meds) & (c.fecha >= desde)].copy()
    d['y'] = d[ycol]
    k = len(meds)
    g = d.groupby('id_victima')
    vv = pd.DataFrame({'n_obs': g.y.count(), 'unos': g.y.sum(min_count=1).fillna(0)})
    for col in ['fecha', 'anio', 'rol', 'region', 'id_hecho', 'victimas_hecho', 'ventana_electoral', 'sector', 'figura_publica']:
        vv[col] = g[col].first()
    vv['k'] = k
    vv['sin_nota_alta'] = (vv.unos == 0).astype(int)                       # sin nota entre lo observado
    vv['sin_nota_baja'] = ((vv.unos == 0) & (vv.n_obs == k)).astype(int)   # sin nota con todos sus medios observados
    for tipo in ['comercial', 'alternativo', 'regional con sede']:
        dt = d[d.tipo == tipo].groupby('id_victima').y
        vv['unos_' + tipo] = dt.sum(min_count=1).reindex(vv.index).fillna(0)
        vv['obs_' + tipo] = dt.count().reindex(vv.index).fillna(0)
    vv['marco'] = marco
    filas.append(vv.reset_index())
V = pd.concat(filas, ignore_index=True)
V.to_csv(DIR_ST + '/datos_LOCAL/victimas_serie_LOCAL.csv', index=False)

def wilson(x, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = x / n; den = 1 + z * z / n; cen = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return cen - half, cen + half

def boot_ratio(num, den, B=1000):
    if len(num) < 2: return (np.nan, np.nan)
    idx = rng.integers(0, len(num), size=(B, len(num)))
    r = num[idx].sum(1) / np.maximum(den[idx].sum(1), 1)
    return tuple(np.percentile(r, [2.5, 97.5]))

V['mes'] = pd.to_datetime(V.fecha).dt.to_period('M').astype(str)
V['trimestre'] = pd.to_datetime(V.fecha).dt.to_period('Q').astype(str)
V['semestre'] = V.anio.astype(str) + 'S' + np.where(pd.to_datetime(V.fecha).dt.month <= 6, '1', '2')
V['anio_s'] = V.anio.astype(str)

def resume(d):
    n = len(d); a = int(d.sin_nota_alta.sum()); b = int(d.sin_nota_baja.sum())
    la, ua = wilson(a, n); lb, ub = wilson(b, n)
    dl, du = boot_ratio(d.unos.to_numpy(), d.n_obs.to_numpy())
    ml, mu = boot_ratio(d.unos.to_numpy(), np.ones(n))
    out = {'victimas': n, 'firmantes': int((d.rol == 'Firmante').sum()),
           'hechos': d.id_hecho.nunique(),
           'en_hecho_multiple': int((d.victimas_hecho > 1).sum()),
           'sin_nota_alta': a, 'pct_sin_nota_alta': 100 * a / n if n else np.nan, 'ic_alta_inf': 100 * la, 'ic_alta_sup': 100 * ua,
           'sin_nota_baja': b, 'pct_sin_nota_baja': 100 * b / n if n else np.nan, 'ic_baja_inf': 100 * lb, 'ic_baja_sup': 100 * ub,
           'medios_con_nota_media': d.unos.mean(), 'mcn_inf': ml, 'mcn_sup': mu,
           'celdas_obs': int(d.n_obs.sum()), 'celdas': int(d.k.sum()), 'notas': int(d.unos.sum()),
           'densidad': d.unos.sum() / d.n_obs.sum() if d.n_obs.sum() else np.nan, 'dens_inf': dl, 'dens_sup': du,
           'frac_obs': d.n_obs.sum() / d.k.sum()}
    for tipo in ['comercial', 'alternativo', 'regional con sede']:
        o = d['obs_' + tipo].sum()
        out['densidad_' + tipo] = d['unos_' + tipo].sum() / o if o else np.nan
    for rol in ['Líder', 'Firmante']:
        e = d[d.rol == rol]
        out['n_' + rol] = len(e)
        out['pct_sin_nota_alta_' + rol] = 100 * e.sin_nota_alta.mean() if len(e) else np.nan
        out['densidad_' + rol] = e.unos.sum() / e.n_obs.sum() if e.n_obs.sum() else np.nan
    return pd.Series(out)

num = []
for per in ['mes', 'trimestre', 'semestre', 'anio_s']:
    t = V.groupby(['marco', per]).apply(resume, include_groups=False).reset_index().rename(columns={per: 'periodo'})
    t.insert(1, 'escala', per)
    num.append(t)
    # total del marco
NUM = pd.concat(num, ignore_index=True)
tot = V.groupby('marco').apply(resume, include_groups=False).reset_index(); tot['escala'] = 'total'; tot['periodo'] = 'todo'
NUM = pd.concat([NUM, tot], ignore_index=True)
NUM.to_csv(DIR_ST + '/datos_LOCAL/series_num_LOCAL.csv', index=False)

# --- tablas para salir: enmascaradas
def m5(x):
    x = int(x); return '<5' if 1 <= x <= 4 else str(x)
CONT = ['victimas', 'firmantes', 'hechos', 'en_hecho_multiple', 'sin_nota_alta', 'sin_nota_baja', 'notas', 'n_Líder', 'n_Firmante']
for per, nombre in [('trimestre', 'trimestre'), ('semestre', 'semestre'), ('anio_s', 'anio')]:
    t = NUM[NUM.escala == per].copy()
    for col in CONT:
        t[col] = t[col].map(m5)
    for a, b in [('sin_nota_alta', 'pct_sin_nota_alta'), ('sin_nota_baja', 'pct_sin_nota_baja')]:
        t.loc[t[a] == '<5', [b, 'ic_' + b.split('_')[-1] + '_inf', 'ic_' + b.split('_')[-1] + '_sup']] = np.nan
    # porcentaje por rol solo con 20 víctimas o más
    for rol in ['Líder', 'Firmante']:
        nn = NUM.loc[NUM.escala == per, 'n_' + rol]
        t.loc[nn.values < 20, ['pct_sin_nota_alta_' + rol, 'densidad_' + rol]] = np.nan
    t = t.drop(columns=['escala']).round(3)
    t.to_csv(DIR_ST + f'/tablas/g03_series_{nombre}.csv', index=False)

pd.set_option('display.width', 250)
show = NUM[NUM.escala.isin(['anio_s', 'total'])][['marco', 'periodo', 'victimas', 'pct_sin_nota_alta', 'pct_sin_nota_baja',
                                                   'medios_con_nota_media', 'densidad', 'frac_obs', 'densidad_comercial',
                                                   'densidad_alternativo', 'densidad_regional con sede',
                                                   'pct_sin_nota_alta_Firmante', 'densidad_Firmante', 'densidad_Líder']]
print(show.round(3).to_string())
