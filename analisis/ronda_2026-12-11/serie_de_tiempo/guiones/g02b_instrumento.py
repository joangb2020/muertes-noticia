# g02b: ¿el instrumento es el mismo en todos los años? Por medio y año (once medios):
#  - parte de los pares leídos que solo tuvieron el titular (notas de pago: el cuerpo no se usa, INSUMOS 7.4)
#  - celdas con nota, ceros por corte, ceros sin candidatas y celdas sin decidir sobre las observadas según la base
#  - unos que llegaron por tandas de lectura que solo tuvo el núcleo 2024 y 2025 (columna lectura_dirigida)
# Salida: tablas/g02b_instrumento_medio_anio.csv. Solo conteos agregados.
import os, pandas as pd, numpy as np
BASE = '<raiz_de_trabajo>/02_datos/base_v12_ampliada'
DIR_ST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = pd.read_csv(BASE + '/celdas_v10.csv', low_memory=False)
c = c[c.marco == 'once medios']
p = pd.read_csv(BASE + '/pares_v10.csv', usecols=['medio', 'anio', 'fuente_texto', 'codigo_final'], low_memory=False)
p = p[p.medio.isin(c.medio.unique())]
leidos = p[p.fuente_texto.isin(['html_v10', 'solo_titular', 'wayback_html'])]
sol = leidos.groupby(['medio', 'anio']).fuente_texto.apply(lambda s: (s == 'solo_titular').mean()).rename('frac_solo_titular')
nle = leidos.groupby(['medio', 'anio']).size().rename('pares_leidos')
g = c.groupby(['medio', 'anio'])
t = pd.DataFrame({
    'celdas': g.size(),
    'con_nota': g.codigo_celda.apply(lambda s: (s == '1').sum()),
    'cero_leido': g.codigo_celda.apply(lambda s: (s == '0_leido').sum()),
    'cero_sin_candidatas': g.codigo_celda.apply(lambda s: (s == '0_sin_candidatas').sum()),
    'cero_corte': g.codigo_celda.apply(lambda s: (s == '0_corte').sum()),
    'sin_observar': g.z_corte.apply(lambda s: s.isna().sum()),
    # unos que no eran uno en la base cerrada y llegaron con una tanda que solo tuvo el núcleo
    'unos_tandas_solo_nucleo': g.apply(lambda d: ((d.codigo_celda == '1') & (d.codigo_celda_cerrada != '1') & d.lectura_dirigida.isin(
        ['colateral', 'bloque_B', 'nucleo_completo', 'regla_volumen', 'mapa_recuperado', 'titular_laopinion', 'bloque_D'])).sum(),
        include_groups=False),
    'unos_colateral_nuevos': g.apply(lambda d: ((d.codigo_celda == '1') & (d.codigo_celda_cerrada != '1') &
                                                (d.lectura_dirigida == 'colateral')).sum(), include_groups=False),
    'unos_wayback': g.apply(lambda d: ((d.codigo_celda == '1') & (d.lectura_dirigida == 'wayback_heraldo')).sum(), include_groups=False),
}).join(nle).join(sol).reset_index()
obs = t.celdas - t.sin_observar
t['tasa_nota_obs'] = (t.con_nota / obs.replace(0, np.nan)).round(3)
t['frac_solo_titular'] = t.frac_solo_titular.round(3)
t.to_csv(DIR_ST + '/tablas/g02b_instrumento_medio_anio.csv', index=False)
pd.set_option('display.width', 250)
print(t[t.medio.isin(['espectador', 'cambio', 'blu', 'vanguardia', 'caracol', 'infobae'])].to_string())
e = t[t.medio == 'espectador']
print('Espectador: correlacion solo titular y tasa de nota por año:', round(np.corrcoef(e.frac_solo_titular, e.tasa_nota_obs)[0, 1], 3))
print('unos de tandas solo del nucleo por año:', t.groupby('anio').unos_tandas_solo_nucleo.sum().to_dict(),
      'unos por año:', t.groupby('anio').con_nota.sum().to_dict())
