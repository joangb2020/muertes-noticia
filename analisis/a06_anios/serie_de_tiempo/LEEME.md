# La red como serie de tiempo, 2022 a 2026

Responde: ¿cambió con el tiempo la cobertura de los asesinatos de líderes y firmantes, y qué parte del periodo se puede comparar de verdad cuando el archivo de cada medio y el instrumento no son iguales en todos los años?

## Guiones (`guiones/`)

| Guion | Qué hace |
|---|---|
| `g01_volumen_catalogo.py` | Volumen del catálogo (mapas del sitio) por medio y mes. |
| `g02_observabilidad.py` | Observabilidad por medio y trimestre, regla de catálogo y marco de análisis. |
| `g02b_instrumento.py` | ¿Es el instrumento el mismo en todos los años? Indicadores por medio y año. |
| `g03_series.py` | Series por mes, trimestre, semestre y año en tres marcos, con cotas y bandas por remuestreo. |
| `g04_modelos.R` | Modelos por celda y por víctima: tendencia, efectos de año, barrido de quiebre y tendencia por medio. |
| `g05_red_ventanas.R` | La red por ventanas semestrales con el nulo de márgenes fijos (curveball restringido). |
| `g06_primera_nota.R` | Días desde el hecho hasta la primera nota, con censura en 21 días. |
| `g07_coyuntura.R` | Coyuntura: ventana electoral y meses. |
| `g08_figuras.py` | Cuatro figuras (PNG y PDF). |

## Entradas

La base `02_datos/base_v12_ampliada` (solo lectura) y los catálogos de mapas del sitio ya bajados; los años 2024 y 2025 vienen de carpetas de pruebas anteriores, marcadas como `<mapas_del_sitio_2024>` y `<mapas_del_sitio_2025>`. Rutas absolutas cambiadas por `<raiz_de_trabajo>`. Los archivos intermedios por víctima o por celda se escriben en `datos_LOCAL/` (`celdas_serie_LOCAL.csv`, `victimas_serie_LOCAL.csv`, `series_num_LOCAL.csv`) y no están en el repositorio.

## Tablas (`tablas/`) y figuras (`figuras/`)

- Catálogo y observabilidad: `g01_volumen_catalogo.csv`, `g02_regla_catalogo.csv`, `g02_observabilidad_trimestre.csv`, `g02b_instrumento_medio_anio.csv`.
- Series: `g03_series_anio.csv`, `g03_series_semestre.csv`, `g03_series_trimestre.csv`.
- Modelos: `g04_contrastes.csv`, `g04_efectos_anio.csv`, `g04_barrido_quiebre.csv`, `g04_sin_nota_victima.csv`, `g04_tendencia_por_medio.csv`.
- Red por ventanas: `g05_red_ventanas.csv`.
- Primera nota: `g06_contrastes.csv`, `g06_km_curvas.csv`, `g06_km_diaria.csv`.
- Coyuntura: `g07_coyuntura.csv`, `g07_meses.csv`.
- Figuras: `serie_1_observabilidad`, `serie_2_serie_principal`, `serie_3_red_por_ventanas`, `serie_4_primera_nota`, en `figuras/png` y `figuras/pdf`.

Conteos de 1 a 4 como «<5».

## ¿Se puede repetir desde el repositorio?

No. Se necesitan la base de trabajo y los catálogos de mapas del sitio locales. Una vez existen `datos_LOCAL/` y las tablas, los guiones `g04` a `g08` no usan la red.
