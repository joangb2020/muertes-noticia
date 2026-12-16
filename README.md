# ¿Qué muertes son noticia?

**La cobertura en prensa digital de los líderes sociales y firmantes de paz asesinados en Colombia, vista como una red
bipartita de 418 víctimas por 11 medios (2024 y 2025).**

📄 [Artículo (15 páginas)](articulo/corto/redes%20-%20proyecto%20-%20joan%20bofill.pdf) ·
📘 [Documento extendido](articulo/extendido/documento_extendido.pdf) ·
🧪 [Cómo reproducirlo](docs/REPRODUCIR.md) ·
🧭 [Líneas abiertas](docs/LINEAS_ABIERTAS.md) ·
🗂️ [Índice de la documentación](docs/INDICE.md)

![Matriz de 11 medios por 418 víctimas: verde, nota localizada; gris, cero; ámbar, sin observar](figuras/salida/fig01.png)

*Cada columna es una víctima y cada fila, un medio. Las 64 columnas de la derecha, sin ninguna celda verde, son las
víctimas sin nota localizada bajo el protocolo.*

## La pregunta

Muchas bases sobre violencia política se construyen con prensa y heredan lo que la prensa omite. Para medir esa omisión
hace falta una lista de víctimas que no dependa solo de ella. Aquí se toma la
[lista de Indepaz](https://indepaz.org.co/lideres-sociales-defensores-de-dd-hh-y-firmantes-de-acuerdo-asesinados-en-2024/)
y se busca a cada víctima en los archivos de once medios. El resultado es una matriz con tres estados: nota localizada,
cero y sin observar, cuando el archivo del medio no cubre la fecha.

## Qué se encontró

| | Resultado | Dónde verlo |
|---|---|---|
| **64 de 418** | víctimas (15,3 %) sin nota localizada bajo el protocolo. Al completar las celdas sin observar, el recuento va de 28 a 64. | Secciones 2.1 y 3.3 |
| **56,21 frente a 56,97** | NODF observado y media de 20 000 redes con los mismos grados. Buena parte de la forma triangular de la matriz viene de los grados. | Secciones 2.2 y 3.4 |
| **3 de 25** | contrastes pasan Holm y Bonferroni: las víctimas de un mismo hecho comparten medios, y lo mismo ocurre, en menor medida, con las de una misma región; además, los dos diarios regionales cubren más a las víctimas de su región. | Sección 3.4 |
| **9,1** | razón de odds de la cercanía regional, de 5,0 a 17,6 al remuestrear hechos. | Sección 3.5 |
| **De 6,1 a 96,3** | víctimas ausentes según siete estimadores de captura y recaptura, con 64 conocidas. Los que suponen homogeneidad se quedan muy cortos. | Sección 3.6 |
| **2,69** | veces las odds de nota de una masacre frente a un hecho de la lista, a igual año, departamento y medio. Parte puede venir de la búsqueda. | Sección 3.7 |

## Cómo se hizo

```mermaid
flowchart LR
    A["Lista de Indepaz<br/>418 víctimas, 398 hechos"] --> C["Pares candidatos<br/>21 477"]
    B["Mapas del sitio<br/>de 11 medios"] --> C
    C --> D["Lectura automática<br/>17 539 pares leídos"]
    D --> E["Doble lectura: 4 286<br/>Adjudicación: 390"]
    E --> F["Matriz de 4 598 celdas<br/>1 075 con nota · 3 268 en cero · 255 sin observar"]
    F --> G["Nulo de márgenes fijos<br/>con celdas prohibidas"]
    F --> H["Logística mixta"]
    F --> I["Captura y recaptura"]
```

La cadena de ciclos que muestrea el nulo respeta las celdas sin observar. Está escrita en C++
([`analisis/comun/nucleos.cpp`](analisis/comun/nucleos.cpp)) y se comprobó contra casos pequeños enumerados por completo.

## Por dónde empezar

| Si hay... | Conviene |
|---|---|
| 5 minutos | Leer el resumen y mirar las siete figuras, más abajo. |
| 20 minutos | Descargar y abrir en el navegador el [laboratorio de la red](laboratorio/LEEME_RED.md), una página interactiva que no requiere instalar nada: permite barajar la matriz, seguir el NODF paso a paso y recorrer la escalera de Holm. |
| Una hora | Leer el [artículo](articulo/corto/redes%20-%20proyecto%20-%20joan%20bofill.pdf) y, para cualquier duda, las [preguntas y respuestas](docs/PREGUNTAS_Y_RESPUESTAS.md), más de cien, con las difíciles primero. |
| Una tarde | Correr `python reproducir.py rapido` y seguir una cifra desde el PDF hasta su guion. |
| Un semestre | Escoger una de las [líneas abiertas](docs/LINEAS_ABIERTAS.md). |

## Reproducir

```bash
pip install -r entorno/requirements.txt     # Python 3.14
Rscript entorno/instalar_R.R                # R 4.6 (en Windows, con Rtools 4.5)

python reproducir.py verificar   # segundos: huellas, cifras ancla e identidad de cifras
python reproducir.py rapido      # minutos: recuentos, tablas, figuras, artículo y pruebas
python reproducir.py completo    # horas: además, simulaciones, modelos y parte de la sensibilidad
```

El modo rápido reutiliza las simulaciones guardadas del nulo. Ninguna cifra del artículo se escribe a mano: cada una es
una macro de [`cifras/cifras.tex`](cifras/cifras.tex) que sale de un guion, y `comprobar.py` avisa si alguna deja de
coincidir. La recolección y la lectura de las notas requieren insumos que no se distribuyen; el alcance de cada etapa está
en [`docs/REPRODUCIR.md`](docs/REPRODUCIR.md).

## Las figuras

| | |
|---|---|
| **Figura 2.** El NODF en un ejemplo y en la red ![Figura 2](figuras/salida/fig03.png) | **Figura 3.** Construcción de la base ![Figura 3](figuras/salida/fig02.png) |
| **Figura 4.** El recuento y su sensibilidad ![Figura 4](figuras/salida/fig04.png) | **Figura 5.** Estadísticos frente a cuatro nulos y 25 contrastes ![Figura 5](figuras/salida/fig05.png) |
| **Figura 6.** Ajuste de los modelos, captura y recaptura ![Figura 6](figuras/salida/fig06.png) | **Figura 7.** Masacres y hechos de la lista ![Figura 7](figuras/salida/fig07.png) |

## Qué hay en cada carpeta

| Carpeta | Contenido |
|---|---|
| [`articulo/`](articulo/) | `corto/`, el artículo vigente; `extendido/`, su respaldo con los cálculos completos; `anteriores/`, versiones previas |
| [`analisis/`](analisis/LEEME.md) | Los cálculos por tema: base y cifra, red, modelos, captura, masacres, años, texto y grupos, lectura humana (diseño), cifras y sensibilidad |
| [`datos/`](DATOS.md) | La base congelada con sus huellas, las covariables de municipio y el ejemplo pequeño |
| [`insumos/`](docs/COMO_SE_HIZO_LA_BASE.md) | El código que construyó la base, en el orden en que corre |
| [`cifras/`](cifras/) | El registro único de cifras |
| [`figuras/`](figuras/LEEME.md) y [`resultados/`](resultados/) | Guiones y salidas |
| `laboratorio/` | Dos páginas interactivas: [la red](laboratorio/LEEME_RED.md) y [el texto de las notas](laboratorio/LEEME_TEXTO.md). Como el video, no va en el comprimido de la entrega |
| [`video/`](video/LEEME.md) | Un video de tres minutos y medio y el código que lo arma |
| [`docs/`](docs/INDICE.md) | Documentación, ordenada por pregunta |
| [`pruebas/`](pruebas/) | Pruebas automáticas (`python -m pytest pruebas`) |

## Límites

- La lectura de las notas es automática. Su error frente a una lectura humana no se ha medido, aunque el diseño para
  hacerlo está listo ([`analisis/a08_lectura_humana/`](analisis/a08_lectura_humana/LEEME.md)).
- El recuento vale para esta lista, estos medios y este protocolo. Con él no se estima el total de asesinatos.
- «Sin nota localizada» describe el resultado de la búsqueda. El medio pudo publicar una nota que el protocolo no encontró.

El detalle está en [`docs/LIMITES_Y_VALIDEZ.md`](docs/LIMITES_Y_VALIDEZ.md).

## Privacidad, licencia y cita

El repositorio es público. No lleva nombres de víctimas, direcciones de las notas leídas ni su texto. La tabla de víctimas
conserva fecha, municipio, región, coordenadas de la cabecera municipal y sexo inferido porque los cálculos los usan; cruzada
con la [lista pública de Indepaz](https://indepaz.org.co/lideres-sociales-defensores-de-dd-hh-y-firmantes-de-acuerdo-asesinados-en-2024/),
permite identificar a las personas. Dos campos no vienen de la lista y pueden tener errores: el sexo, que se deduce del nombre, y
el estado «sin nota localizada», que sale de una lectura automática. Se pide usar la tabla para análisis agregados
([`DATOS.md`](DATOS.md)).

El código tiene licencia MIT ([`LICENSE`](LICENSE)). Esa licencia no cubre los datos: los que provienen de la lista son de Indepaz. La forma de citar el trabajo está en
[`CITATION.cff`](CITATION.cff).
