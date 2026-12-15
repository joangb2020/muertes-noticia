# g01: volumen del catálogo (mapas del sitio) por medio y mes, 2021-12 a 2026-10.
# Solo cuenta direcciones por fecha del mapa; no lee texto. Salida: tablas/g01_volumen_catalogo.csv
import csv, os, sys, collections
csv.field_size_limit(10**9)
P = '<raiz_de_trabajo>/..'
FUENTES = {
    2022: P + '/MuertesNoticia/02_datos/crudos/mapas/2022',
    2023: P + '/MuertesNoticia/02_datos/crudos/mapas/2023',
    2024: '<mapas_del_sitio_2024>',
    2025: '<mapas_del_sitio_2025>',
    2026: P + '/MuertesNoticia/02_datos/crudos/mapas/2026',
}
INFOBAE25 = P + '/MuertesNoticia/02_datos/crudos/mapas/2025/infobae.csv'
MEDIOS = ['blu', 'cambio', 'caracol', 'colombiainforma', 'espectador', 'heraldo', 'infobae',
          'las2orillas', 'lasilla', 'pulzo', 'vanguardia', 'verdadabierta']
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tablas')
os.makedirs(OUT, exist_ok=True)

def periodo(anio):
    # 29 dic del año anterior a 21 ene del siguiente (INSUMOS 4.2)
    return f'{anio-1}-12-29', f'{anio+1}-01-21'

filas = []
for anio, carpeta in FUENTES.items():
    ini, fin = periodo(anio)
    for m in MEDIOS:
        f = os.path.join(carpeta, m + '.csv')
        if anio == 2025 and m == 'infobae':
            f = INFOBAE25
        if not os.path.exists(f):
            continue
        cuenta = collections.Counter()
        urls = set()
        with open(f, encoding='utf-8', newline='') as h:
            for r in csv.DictReader(h):
                fe = (r.get('fecha') or '')[:10]
                if not fe or fe < ini or fe > fin:
                    continue
                u = r.get('url')
                if u in urls:
                    continue
                urls.add(u)
                cuenta[fe[:7]] += 1
        for mes, n in sorted(cuenta.items()):
            # cada mes se asigna al año de víctimas cuyo periodo principal lo contiene
            if mes[:4] != str(anio):
                continue
            filas.append({'anio_catalogo': anio, 'medio': m, 'mes': mes, 'direcciones': n})
        print(anio, m, sum(v for k, v in cuenta.items() if k[:4] == str(anio)), file=sys.stderr)

with open(os.path.join(OUT, 'g01_volumen_catalogo.csv'), 'w', encoding='utf-8', newline='') as h:
    w = csv.DictWriter(h, fieldnames=['anio_catalogo', 'medio', 'mes', 'direcciones'])
    w.writeheader(); w.writerows(filas)
