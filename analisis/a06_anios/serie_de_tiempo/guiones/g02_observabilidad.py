# g02: observabilidad por medio y trimestre, regla de catálogo y marco de análisis (LOCAL).
# Entradas (solo lectura): base_v12_ampliada (celdas, víctimas, medios) y tablas/g01_volumen_catalogo.csv.
# Salidas:
#   datos_LOCAL/celdas_serie_LOCAL.csv   una fila por víctima y medio nacional, con y (0, 1 o vacío) tras la regla de catálogo
#   tablas/g02_observabilidad_trimestre.csv  medio por trimestre: celdas, observadas según la base y tras la regla
#   tablas/g02_regla_catalogo.csv           medio por mes: volumen, mediana de referencia, razón y marca
# Regla de catálogo (adicional a la base, no la modifica): una celda queda sin observar si algún mes que toca su ventana
# [t-3, t+21] tiene en el catálogo del medio menos del 20 % de la mediana mensual del medio en 2024 y 2025 (la misma
# proporción que la regla de volumen diario de la base), y La Silla Vacía queda sin observar para ventanas que empiezan
# antes del 1 de octubre de 2023 (su mapa está ordenado por última modificación y en septiembre de 2023 reescribió casi
# todo su archivo: 52 576 direcciones con fecha de ese mes; antes de agosto de 2023 el catálogo tiene menos de 30 al mes).
import os, pandas as pd, numpy as np
BASE = '<raiz_de_trabajo>/02_datos/base_v12_ampliada'
DIR_ST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(DIR_ST + '/datos_LOCAL', exist_ok=True)

c = pd.read_csv(BASE + '/celdas_v10.csv', low_memory=False)
v = pd.read_csv(BASE + '/victimas_v10.csv')
m = pd.read_csv(BASE + '/medios_v10.csv')
vol = pd.read_csv(DIR_ST + '/tablas/g01_volumen_catalogo.csv')

ONCE = m.loc[m.marco == 'once medios', 'medio'].tolist()
c = c[c.medio.isin(ONCE)].copy()
assert len(ONCE) == 11 and len(c) == 1010 * 11

# --- regla de catálogo por medio y mes
meses = pd.period_range('2021-12', '2026-11', freq='M').astype(str)
filas = []
for med in ONCE:
    s = vol[vol.medio == med].groupby('mes').direcciones.sum()
    s = s.reindex(meses, fill_value=0)
    ref = s[(s.index >= '2024-01') & (s.index <= '2025-12')].median()
    for mes, n in s.items():
        corte_silla = (med == 'lasilla' and mes < '2023-10')
        # los tres listados completos de WordPress quedan fuera de la regla de volumen, como en la base (INSUMOS 4.4):
        # su volumen bajo es producción baja, no un catálogo incompleto
        completo = med in ('las2orillas', 'colombiainforma', 'verdadabierta')
        bajo = (n < 0.2 * ref) and not completo
        filas.append({'medio': med, 'mes': mes, 'direcciones': int(n), 'mediana_ref_2024_2025': ref,
                      'razon': round(n / ref, 3) if ref else np.nan,
                      'sin_catalogo': bool(bajo or corte_silla)})
regla = pd.DataFrame(filas)
regla.to_csv(DIR_ST + '/tablas/g02_regla_catalogo.csv', index=False)
flag = {(r.medio, r.mes): r.sin_catalogo for r in regla.itertuples()}

# --- marco por celda
v['fecha'] = pd.to_datetime(v.fecha)
c = c.merge(v[['id_victima', 'fecha', 'rol', 'region', 'sector', 'id_hecho', 'victimas_hecho', 'ventana_electoral',
               'figura_publica', 'departamento', 'dist_bogota_km']], on='id_victima', how='left')
ini = (c.fecha - pd.Timedelta(days=3)).dt.to_period('M').astype(str)
fin = (c.fecha + pd.Timedelta(days=21)).dt.to_period('M').astype(str)
def marca(med, a, b):
    ms = pd.period_range(a, b, freq='M').astype(str)
    return any(flag.get((med, x), True) for x in ms)
c['sin_catalogo'] = [marca(med, a, b) for med, a, b in zip(c.medio, ini, fin)]
c['obs_base'] = c.z_corte.notna()
c['y'] = np.where(c.obs_base & ~c.sin_catalogo, c.z_corte, np.nan)
# celdas que la base da por observadas y la regla de catálogo quita
c['quitada_por_catalogo'] = c.obs_base & c.sin_catalogo
# instrumento común: los unos nuevos (no eran uno en la base cerrada) que llegaron por tandas que solo tuvo el núcleo
# 2024 y 2025 pasan a cero (sensibilidad; ver g02b)
TANDAS = ['colateral', 'bloque_B', 'nucleo_completo', 'regla_volumen', 'mapa_recuperado', 'titular_laopinion', 'bloque_D']
c['uno_tanda_nucleo'] = (c.codigo_celda == '1') & (c.codigo_celda_cerrada != '1') & c.lectura_dirigida.isin(TANDAS)
c['y_comun'] = np.where(c.uno_tanda_nucleo & c.y.notna(), 0.0, c.y)
c['trimestre'] = c.fecha.dt.to_period('Q').astype(str)
c['mes'] = c.fecha.dt.to_period('M').astype(str)
tipo = dict(zip(m.medio, m.tipo))
c['tipo'] = c.medio.map(tipo).replace({'independiente o alternativo': 'alternativo',
                                        'regional con sede (marco nacional)': 'regional con sede'})
# volumen del catálogo del mes del hecho (covariable de producción del medio)
volm = regla.set_index(['medio', 'mes']).direcciones
c['vol_mes'] = [volm.get((a, b), 0) for a, b in zip(c.medio, c.mes)]
cols = ['id_victima', 'id_hecho', 'medio', 'tipo', 'anio', 'fecha', 'mes', 'trimestre', 'rol', 'region', 'sector',
        'departamento', 'victimas_hecho', 'ventana_electoral', 'figura_publica', 'dist_bogota_km', 'codigo_celda',
        'z_corte', 'obs_base', 'sin_catalogo', 'quitada_por_catalogo', 'y', 'uno_tanda_nucleo', 'y_comun', 'vol_mes']
c[cols].to_csv(DIR_ST + '/datos_LOCAL/celdas_serie_LOCAL.csv', index=False)

# --- tabla de observabilidad medio por trimestre
g = c.groupby(['medio', 'trimestre'])
t = pd.DataFrame({'celdas': g.size(), 'obs_base': g.obs_base.sum(), 'obs_final': g.y.count(),
                  'quitadas_por_catalogo': g.quitada_por_catalogo.sum(), 'con_nota': g.y.sum()}).reset_index()
t['frac_obs_base'] = (t.obs_base / t.celdas).round(3)
t['frac_obs_final'] = (t.obs_final / t.celdas).round(3)
t.to_csv(DIR_ST + '/tablas/g02_observabilidad_trimestre.csv', index=False)
p = t.pivot(index='trimestre', columns='medio', values='frac_obs_final')
pd.set_option('display.width', 250)
print(p.round(2).to_string())
print('quitadas por catalogo:', int(c.quitada_por_catalogo.sum()), c[c.quitada_por_catalogo].groupby(['medio', 'anio']).size().to_dict())
print('de ellas con nota en la base:', int((c.quitada_por_catalogo & (c.z_corte == 1)).sum()))
