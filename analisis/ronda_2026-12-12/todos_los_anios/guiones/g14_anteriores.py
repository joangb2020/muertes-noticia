# G2, paso g14 (parte 2): panel aparte de años anteriores a 2022 (cinco medios, primera pasada) y puente con 2022 a 2026.
# Entradas: datos_LOCAL/anteriores/<anio>/celdas_finales_LOCAL.csv (g13), mapas_LOCAL/<anio>/ (volumen por mes, para la regla
# de catálogo de F8 con la mediana de referencia de 2024 y 2025 que F8 ya calculó), lista de Indepaz en disco, municipios PDET
# (articulo_2026-12/datos_nuevos/publicos/crudos/pdet_municipios_ART.csv).
# Puente: los años 2022 a 2026 de la base con SOLO la primera pasada (una celda es 1 si algún par de tipo instrumento o extra
# tiene código final 1 dentro de la ventana; si no, 0 donde la celda está observada con la regla de F8), para comparar con
# el mismo instrumento que los años anteriores. Nada de esto modifica la base.
# Salidas: tablas/g14_anteriores.csv (agregada, 1 a 4 como «<5»), datos_LOCAL/g14_victimas_LOCAL.csv.
import os, sys, numpy as np, pandas as pd
MN = '<raiz_de_trabajo>/'
G2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
P5 = ['blu', 'colombiainforma', 'las2orillas', 'vanguardia', 'verdadabierta']
ANIOS = [int(a) for a in sys.argv[1:]] or [2021]
pdet = set(pd.read_csv(MN + 'articulo_2026-12/datos_nuevos/publicos/crudos/pdet_municipios_ART.csv', dtype=str).CodigoMunicipio.str.zfill(5))
L = pd.read_csv(MN + '02_datos/intermedios/victimas_2016_2026.csv', dtype={'divipola_mpio': str, 'id_hecho': str})
L['cod'] = L.divipola_mpio.str.zfill(5); L['pdet'] = L.cod.isin(pdet).astype(int); L['fecha'] = pd.to_datetime(L.fecha)
RC = pd.read_csv(MN + '<carpeta_de_estudios>/serie_de_tiempo/tablas/g02_regla_catalogo.csv')
REF = RC.groupby('medio').mediana_ref_2024_2025.first()
COMPLETOS = ('las2orillas', 'colombiainforma', 'verdadabierta')


def regla_catalogo(anio):
    """Meses de ese año (y vecinos) con menos del 20 % de la mediana mensual de 2024 y 2025 (regla de F8)."""
    sin = set(); vol = []
    for m in P5:
        f = G2 + f'mapas_LOCAL/{anio}/{m}.csv'
        if not os.path.exists(f): continue
        t = pd.read_csv(f, dtype=str, keep_default_na=False)
        mes = pd.to_datetime(t.fecha, errors='coerce').dt.to_period('M').astype(str)
        if m == 'blu':   # Blu fecha por última modificación: el volumen se mide por la pieza mensual del mapa
            mes = t.pieza.str[:7]
        s = mes.value_counts()
        for x in pd.period_range(f'{anio - 1}-12', f'{anio + 1}-01', freq='M').astype(str):
            n = int(s.get(x, 0)); vol.append((m, x, n, REF[m], round(n / REF[m], 3)))
            if n < 0.2 * REF[m] and m not in COMPLETOS: sin.add((m, x))
    return sin, pd.DataFrame(vol, columns=['medio', 'mes', 'direcciones', 'mediana_ref_2024_2025', 'razon'])


filas, vols = [], []
for anio in ANIOS:
    C = pd.read_csv(G2 + f'datos_LOCAL/anteriores/{anio}/celdas_finales_LOCAL.csv', dtype=str)
    sin, vol = regla_catalogo(anio); vols.append(vol.assign(anio=anio))
    v = L[L.anio == anio].set_index('id')
    C = C[C.id_victima.isin(v.index)].copy()
    t = v.loc[C.id_victima, 'fecha'].values
    ini = (pd.to_datetime(t) - pd.Timedelta(days=3)).to_period('M').astype(str); fin = (pd.to_datetime(t) + pd.Timedelta(days=21)).to_period('M').astype(str)
    C['sin_cat'] = [any((m, x) in sin for x in pd.period_range(a, b, freq='M').astype(str)) for m, a, b in zip(C.medio, ini, fin)]
    C['y'] = np.where(C.codigo_celda == '1', 1.0, np.where(C.codigo_celda.str.startswith('0') & ~C.sin_cat, 0.0, np.nan))
    C['anio'] = anio; C['fuente'] = f'primera pasada ({anio})'
    filas.append(C[['id_victima', 'medio', 'anio', 'codigo_celda', 'y', 'fuente']])

# puente: 2022 a 2026 con solo la primera pasada
P = pd.read_csv(MN + '02_datos/base_v12_ampliada/pares_v10.csv', dtype=str, keep_default_na=False,
                usecols=['id_victima', 'medio', 'anio', 'capa', 'tipo', 'codigo_final', 'fuera_ventana'])
P = P[(P.capa == 'nacional') & P.medio.isin(P5) & P.tipo.isin(['instrumento', 'extra']) & (P.codigo_final == '1') & (P.fuera_ventana != '1')]
uno1 = set(zip(P.id_victima, P.medio))
F8 = pd.read_csv(MN + '<carpeta_de_estudios>/serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv', parse_dates=['fecha'])
F8 = F8[F8.medio.isin(P5) & (F8.fecha < '2026-10-01')].copy()
F8['y1'] = [1.0 if (i, m) in uno1 else (0.0 if pd.notna(y) else np.nan) for i, m, y in zip(F8.id_victima, F8.medio, F8.y)]
puente = F8.assign(codigo_celda='', fuente='base, solo primera pasada')[['id_victima', 'medio', 'anio', 'codigo_celda', 'y1', 'fuente']].rename(columns={'y1': 'y'})
completo = F8.assign(codigo_celda='', fuente='base completa (P5)')[['id_victima', 'medio', 'anio', 'codigo_celda', 'y', 'fuente']]
X = pd.concat(filas + [puente, completo], ignore_index=True)
# dos paneles: P5 (los cinco, donde están los cinco) y P4 (sin Vanguardia, la sensibilidad P4 de F8; único posible en 2019)
con_v = X[X.medio == 'vanguardia'].groupby(['fuente', 'anio']).size().index
X5 = X[[k in set(con_v) for k in zip(X.fuente, X.anio)]].assign(panel='P5')
X = pd.concat([X5, X[X.medio != 'vanguardia'].assign(panel='P4')], ignore_index=True)
X.to_csv(G2 + 'datos_LOCAL/g14_celdas_LOCAL.csv', index=False)
pd.concat(vols).to_csv(G2 + 'tablas/g14_volumen_catalogo_anteriores.csv', index=False)


def wilson(x, n, z=1.96):
    p = x / n; den = 1 + z * z / n; cen = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (cen - h), 100 * (cen + h)


out = []
for (fu, pan, a), d in X.groupby(['fuente', 'panel', 'anio']):
    K = d.medio.nunique()
    g = d.groupby('id_victima')
    vv = pd.DataFrame({'n_obs': g.y.count(), 'unos': g.y.sum(min_count=1).fillna(0)})
    vv['pdet'] = L.set_index('id').loc[vv.index, 'pdet'].values
    n = len(vv); s = int((vv.unos == 0).sum()); cb = int(((vv.unos == 0) & (vv.n_obs == K)).sum()); lo, hi = wilson(s, n)
    con = vv[vv.unos > 0]
    p1, p0 = vv[vv.pdet == 1], vv[vv.pdet == 0]
    out.append({'fuente': fu, 'panel': pan, 'periodo': str(a), 'victimas': n, 'sin_nota': s, 'pct_sin_nota': 100 * s / n, 'ic_inf': lo, 'ic_sup': hi,
                'cota_inferior': cb, 'pct_cota_inferior': 100 * cb / n, 'frac_obs': vv.n_obs.sum() / (K * n),
                'densidad': vv.unos.sum() / vv.n_obs.sum(), 'medios_por_victima': vv.unos.mean(),
                'pct_un_solo_medio': 100 * (con.unos == 1).mean() if len(con) else np.nan,
                'pct_sin_pdet': 100 * (p1.unos == 0).mean(), 'pct_sin_no_pdet': 100 * (p0.unos == 0).mean(),
                'brecha_pdet': 100 * ((p1.unos == 0).mean() - (p0.unos == 0).mean())})
O = pd.DataFrame(out).sort_values(['panel', 'fuente', 'periodo'])
pd.set_option('display.width', 250); print(O.round(3).to_string())
print(pd.concat(vols).pivot_table(index='mes', columns='medio', values='razon').round(2).to_string())
m5 = lambda x: '<5' if 1 <= int(x) <= 4 else str(int(x))
Om = O.copy()
for k in ('victimas', 'sin_nota', 'cota_inferior'): Om[k] = Om[k].map(m5)
Om[Om.fuente.str.startswith('primera pasada')].round(3).to_csv(G2 + 'tablas/g14_anteriores.csv', index=False)
Om.round(3).to_csv(G2 + 'tablas/g14_puente.csv', index=False)
