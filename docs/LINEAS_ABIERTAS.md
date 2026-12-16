# Líneas abiertas

Este documento responde: ¿qué se puede hacer a partir de aquí, con qué datos que ya existen y cuál sería el primer paso?
Las líneas van de la más cercana al artículo a la más independiente. Cada una cabe en un trabajo de un semestre y las dos
primeras, juntas, dan para un artículo metodológico.

| Línea | Pregunta | Qué ya está | Qué falta |
|---|---|---|---|
| [1](#1-un-modelo-que-separe-cobertura-y-hallazgo) | ¿Cuánto del cero es falta de cobertura y cuánto, falta de hallazgo? | La matriz, la logística mixta y el diseño de la muestra | Una muestra leída por personas y el modelo |
| [2](#2-captura-y-recaptura-cuando-las-listas-dependen-del-hecho) | ¿Cómo estimar las ausencias si las víctimas de un hecho entran juntas a las listas? | Siete estimadores con un recuento conocido para compararlos | Un estimador con dependencia por hecho |
| [3](#3-contrastes-de-red-con-celdas-sin-observar) | ¿Qué estadísticos de red detectan estructura cuando hay celdas prohibidas? | La cadena de ciclos en C++ y 20 000 redes | Un estudio de potencia |
| [4](#4-lista-y-masacres-con-un-mismo-instrumento) | ¿Las masacres reciben más cobertura por su tamaño o por la forma de buscarlas? | Dos redes sobre los mismos medios y 300 celdas leídas con ambos protocolos | Un protocolo único |
| [5](#5-la-cobertura-en-el-tiempo) | ¿Cómo se propaga una noticia entre medios? | Fechas de las notas y datos de 2022 a 2026 | Un modelo de eventos |
| [6](#6-los-medios-regionales) | ¿Qué cambia al incluir más prensa local? | Ocho medios adicionales ya leídos | Diarios del Suroccidente |

## 1. Un modelo que separe cobertura y hallazgo

En la matriz, un cero puede significar que el medio no cubrió la muerte o que la búsqueda no encontró la nota. El modelo
natural tiene una cobertura latente por celda y un instrumento que la registra con sensibilidad $Se$:

$$
\operatorname{logit}\Pr(z_{ij}=1)=\gamma_j+\theta_i+\eta_{h(i)}+\beta r_{ij},\qquad
\Pr(y_{ij}=1\mid z_{ij}=1)=Se,\quad \Pr(y_{ij}=1\mid z_{ij}=0)=0 .
$$

Aquí $z_{ij}$ es la cobertura, $y_{ij}$ lo que registró el protocolo, $\theta_i$ el efecto de la víctima, $\eta_{h(i)}$ el
de su hecho y $r_{ij}$ la cercanía regional. Con la matriz sola, $Se$ y la cola inferior de $\theta_i$ se confunden. Una
submuestra de celdas leídas con otro instrumento los separa, como en los modelos de ocupación.

- **Qué ya está.** El diseño de la lectura humana con su aplicación y su guion de cálculo, probados con respuestas
  sintéticas: [`estudios/2026-12-11/LECTURA_HUMANA.md`](estudios/2026-12-11/LECTURA_HUMANA.md) y
  [`../analisis/a08_lectura_humana/`](../analisis/a08_lectura_humana/LEEME.md). La logística mixta, en
  [`../analisis/a10_sensibilidad/01_validacion_hechos_penalizada.R`](../analisis/a10_sensibilidad/01_validacion_hechos_penalizada.R).
- **Primer paso.** Simular redes con $Se$ conocida y ver cuántas celdas leídas por personas hacen falta para recuperarla.
- **Cuidado.** El supuesto de que no hay falsos positivos también se debe revisar con esa muestra.

## 2. Captura y recaptura cuando las listas dependen del hecho

Los estimadores de sistemas múltiples se aplican a listas de víctimas sin saber cuántas faltan. Aquí se conocen las 64, y
por eso se puede medir el error. Los siete estimadores dan entre 6,1 y 96,3. Ninguno incorpora que las víctimas de un mismo
hecho suelen tener nota en los mismos medios.

- **Qué ya está.** Los siete estimadores con sus intervalos, una simulación y el efecto de usar menos listas:
  [`../analisis/a04_captura/RESULTADOS_CAPTURA.md`](../analisis/a04_captura/RESULTADOS_CAPTURA.md) y
  [`../analisis/a04_captura/RESULTADOS_CUATRO_ANIOS.md`](../analisis/a04_captura/RESULTADOS_CUATRO_ANIOS.md).
- **Primer paso.** Repetir la simulación de `r07_simulacion.R` con hechos de varias víctimas y medir la cobertura de los
  intervalos.
- **Cuidado.** En el núcleo solo 12 hechos reúnen a varias víctimas. Las masacres dan más información sobre ese efecto.

## 3. Contrastes de red con celdas sin observar

El muestreo de matrices binarias con márgenes fijos se conoce bien cuando todas las celdas están permitidas. Con celdas
prohibidas, Curveball puede quedar atrapado y hace falta una cadena que invierta ciclos de cualquier longitud.

- **Qué ya está.** La cadena, su verificación exacta y la comparación con Curveball:
  [`estudios/2026-12-11/NULO_DE_LA_RED.md`](estudios/2026-12-11/NULO_DE_LA_RED.md),
  [`../analisis/comun/nucleos.cpp`](../analisis/comun/nucleos.cpp) y
  [`../analisis/a10_sensibilidad/05_cadena_uniforme_prohibidas.R`](../analisis/a10_sensibilidad/05_cadena_uniforme_prohibidas.R).
- **Primer paso.** Sembrar en redes simuladas una homofilia de tamaño conocido y estimar la potencia de cada estadístico
  con distintas proporciones de celdas sin observar.
- **Producto posible.** Un paquete de R con la cadena y los contrastes.

## 4. Lista y masacres con un mismo instrumento

Las odds de nota localizada de una masacre son 2,69 veces las de un hecho de la lista, pero la lista se busca por nombre y
las masacres, por municipio y fecha. En las 300 celdas leídas con ambos protocolos la búsqueda por masacre localiza más.

- **Qué ya está.** Las dos redes y la comparación de protocolos:
  [`estudios/2026-12-11/MASACRES.md`](estudios/2026-12-11/MASACRES.md) y
  [`../analisis/a05_masacres/masacres_parte3/`](../analisis/a05_masacres/masacres_parte3/LEEME.md).
- **Primer paso.** Buscar los hechos de la lista por municipio y fecha, sin usar el nombre, y repetir el contraste.

## 5. La cobertura en el tiempo

El artículo une a cada víctima con los medios que tienen nota y no usa el orden en que aparecieron. Con las fechas se
puede estudiar quién publica primero y si una nota nacional atrae a las demás.

- **Qué ya está.** La fecha de publicación de cada nota en la base y los resultados por año:
  [`estudios/2026-12-12/TODOS_LOS_ANIOS.md`](estudios/2026-12-12/TODOS_LOS_ANIOS.md).
- **Primer paso.** Describir, por víctima, el orden y la demora de los medios; después, un modelo de eventos relacionales.
- **Cuidado.** Algunas fechas vienen del mapa del sitio y otras del cuerpo de la nota (columna `fuente_fecha`).

## 6. Los medios regionales

Los once medios incluyen dos diarios regionales, del Caribe y del Nororiente. Al sumar ocho medios regionales y locales, el
recuento baja de 64 a 53. Ningún diario del Suroccidente, la región con más víctimas, está en el núcleo.

- **Qué ya está.** La lectura de los ocho medios adicionales:
  [`estudios/2026-12-11/MARCO_AMPLIADO.md`](estudios/2026-12-11/MARCO_AMPLIADO.md) y
  [`estudios/2026-12-11/CONTRASTE_DE_MARCO.md`](estudios/2026-12-11/CONTRASTE_DE_MARCO.md).
- **Primer paso.** Ver qué diarios del Cauca, Nariño y el Valle publican mapas del sitio con fechas, y cuánto cubren.

## Para publicar

[`bibliografia/REVISTAS.md`](bibliografia/REVISTAS.md) compara revistas por encaje, acceso abierto y cobro, y
[`bibliografia/MAPA_DE_LITERATURA.md`](bibliografia/MAPA_DE_LITERATURA.md) ubica el trabajo entre los estudios previos.
