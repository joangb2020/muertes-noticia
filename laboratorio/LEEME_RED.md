# Laboratorio de la red

`Laboratorio_Muertes_Noticia_v4.html` es un solo archivo autocontenido (sin red ni bibliotecas externas) que se abre con
doble clic en Chrome o Edge. Acompaña la exposición del artículo corto (`articulo/corto/`): cada cifra que muestra como
texto sale del registro `cifras/cifras.csv` o se calcula en vivo con la matriz incrustada.

**Datos que lleva.** El archivo lleva incrustada la matriz del núcleo (418 víctimas por 11 medios) y una ficha por
víctima con el identificador interno y unos pocos atributos (rol, sector, año y mes del hecho, región, departamento y
víctimas del mismo hecho). No lleva nombres, municipio, día del hecho, coordenadas, titulares, textos ni direcciones de
notas. Como la base, cruzado con la lista pública permite identificar a las víctimas.

## Cómo se usa al presentar

Teclas 1 a 9 (o las pestañas) para cambiar de pieza; flechas para avanzar o retroceder. G corre una guía animada de la
pieza (Escape la detiene, espacio salta un paso). N muestra u oculta una línea «Para decir» en cada pieza, para quien
presenta; arranca oculta. P activa el modo presentación (letra mayor, sin notas). El botón «Tema» pasa a tema claro si el
proyector lava los colores. Pensado para 1280 por 720 y más; con 1280 conviene el modo P. Direcciones útiles: `#8` abre
la pieza 8; `#2d` la pieza 2 con 200 barajas hechas; `#1c` en tema claro; `#8n` con las notas visibles; `#1x` recorre
todos los controles como autoprueba.

**Ficha por víctima.** Al pasar el puntero sobre una víctima (piezas 1 y 2) la ficha muestra solo rol, sector, año,
región, número de víctimas del hecho y en qué medios tiene nota o quedó sin observar. La tecla F activa la ficha completa
(identificador interno, mes y departamento); arranca apagada y **no se activa al proyectar**: esa combinación permite
reconocer a la persona en la lista pública.

| Pieza | Qué es | Cómo se usa (una línea) |
|---|---|---|
| 1. La red viva | Red bipartita por fuerzas; las víctimas sin nota localizada en el anillo exterior; ficha al pasar el puntero; colores por rol, sector, año, región, tipo de hecho o número de medios | Apagar Caracol Radio y leer cuántas pasan al anillo; nota con el perfil descriptivo de las 64 |
| 2. Matriz y anidamiento | Matriz con la máscara de la red, NODF en vivo, barajas (Curveball dentro de cada año) que conservan los grados de víctima y los de medio dentro de cada año, y el contorno de las 20 000 redes del nulo del artículo | «Ordenar por grados», «200 barajas» y leer lo observado (56,21) frente al nulo (56,97) |
| 3. Medio a medio | Proyección de los 11 medios: víctimas compartidas, Jaccard y z frente a las barajas; conteos con la máscara de la red | Subir el umbral; pasar a z |
| 4. Las cotas | Intervalo de identificación de 28 a 64 al completar lo no observado; sorteo ilustrativo; nota con los escenarios de la Figura 4 | Mover el deslizador de 0 a 100 % |
| 5. Captura | Chao con las listas elegidas frente a las no vistas (celda sin observar como ausencia de captura); nota con los siete estimadores | «Las once», «Las cuatro mayores», «Dos al azar» |
| 6. ¿Y al azar? | Dos modelos de azar frente a la distribución observada de medios por víctima; abre con 200 sorteos de semilla fija | Cambiar de modelo; «Sortear 200 veces» |
| 7. NODF a mano | La matriz de juguete de la Figura 3 (4 medios por 8 víctimas), manipulable; enumeración en vivo de todas las matrices con los mismos grados | «Ver un par» (100 × 2/2); un clic en una celda; «Otra con los mismos grados» |
| 8. Holm y Bonferroni | Los 25 valores p de la Figura 5b (bigotes: p ± un error estándar de Monte Carlo por lotes; punteada: cota superior aproximada del 95 % cuando ninguna red llega) con la escalera de Holm, la raya de Bonferroni y el nivel α móvil | «Recorrer la escalera»: se detiene en el cuarto, 0,0023 frente a 0,05/22 |
| 9. Masacres | Porcentaje de hechos con nota por medio en las dos redes y razones de odds por capa (Figura 7) | Cambiar de capa; «Conteos» |

## Guía de cinco minutos

Ninguna pieza se quita; para cinco minutos basta este orden (las piezas 3, 5, 6 y 9 quedan para preguntas):

1. **Pieza 1** (40 s). Apagar Caracol Radio. «64 de 418 víctimas sin nota localizada bajo el protocolo: un recuento
   sobre la lista, no una estimación; 36 de ellas tienen algún medio sin observar.»
2. **Pieza 4** (45 s). Deslizador de 0 a 100 %. «Lo no observado deja la cifra entre 28 y 64: un intervalo de
   identificación, sin nivel de confianza; solo 40 de las 255 celdas sin observar pueden moverla.»
3. **Pieza 7** (45 s). «Ver un par», luego «Matriz del artículo». «Así se cuenta un par: 100 × 2/2. Esta matriz tiene
   el NODF máximo y aun así 24 de 188 con sus grados lo alcanzan: el NODF se juzga contra los grados.»
4. **Pieza 2** (60 s). «Ordenar por grados», «200 barajas». «Con los dos márgenes fijos y las mismas celdas sin
   observar, el observado, 56,21, queda algo por debajo del nulo, 56,97 (p de dos colas 0,019), y no pasa Holm.»
5. **Pieza 8** (60 s). «Bonferroni», luego «Holm» y «Recorrer la escalera». «Bonferroni exige 0,002 a todos; Holm relaja
   un paso por cada rechazo: pasan el hecho, la región y la cercanía; el cuarto, 0,0023 frente a 0,00227, queda al
   borde y no se usa como hallazgo.»
6. **Pieza 9 o pieza 2 del laboratorio del texto** (40 s). «El orden de los medios se repite con las masacres
   (Spearman 0,95); la razón de 2,69 mezcla tamaño del hecho, cobertura e instrumento.»

## De dónde sale cada cifra

- Matriz: `datos/base/celdas_v10.csv` (núcleo: marco «once medios», capa nacional, 2024 y 2025; `z_corte`) y
  `datos/base/victimas_v10.csv`. El recuento (piezas 1, 4, 5 y 6) usa el régimen de observación de la base: 1 075 aristas
  (pares víctima y medio con nota; no son notas), 3 268 ceros, 255 sin observar. La red (piezas 2 y 3) usa la máscara de
  la red de `analisis/comun/red_comun.R` (`mascara_simetrica`: El Heraldo sin observar para las víctimas de 2024 con
  hecho anterior al 6 de septiembre): 1 042 aristas y 288 sin observar. Con ella el NODF total es 56,21, como en el
  artículo; con el régimen de la base daría 56,74.
- Pieza 2: el contorno gris y su banda son las 20 000 redes de `resultados/para_figuras/nulo_lazos_estadisticos.csv`
  (`v_nodf`); la banda del 95 % se toma de `figuras/salida/fig03_datos.csv` y el constructor comprueba que coincide. Las
  barajas en vivo usan Curveball dentro de cada año (la variante de sensibilidad del artículo); su media queda cerca de
  la del nulo del artículo (56,98 con 200 barajas de semilla fija), no idéntica, porque el artículo muestrea con la
  cadena de ciclos alternados.
- Pieza 7: `resultados/para_figuras/juguete_matriz.csv`; la enumeración se hace en el navegador y el constructor la
  comprueba contra `juguete_enumeracion.csv` y el registro (188, 55,38, 60,19, 24).
- Pieza 8: `figuras/salida/fig05b_datos.csv` (valor p, bigotes de un error estándar por lotes y `pasa_holm`); el
  constructor recalcula Holm y Bonferroni y comprueba que dan los mismos tres. Corridas del nulo (0,0021 a 0,0023) y
  Bonferroni con los 37 estadísticos, del registro.
- Pieza 9: `figuras/salida/fig07_datos.csv` (por medio). La casilla de hechos de la lista con nota en Las2orillas viene
  agrupada en la tabla de origen (de uno a cuatro hechos): se muestra como «menos de 5» y se dibuja hueca en su máximo
  posible. Los conteos de masacres por medio van exactos, como en la Figura 7. Razones de odds, del registro.
- Pieza 6: las cifras de la logística del artículo (17,1 y 71,7) salen del registro.
- Textos fijos: marcadores `{{c:clave}}` de `construir/plantilla_red.html` sustituidos por el texto del registro.
- Pieza 3 (víctimas compartidas, Jaccard, z), piezas 1, 4, 5 y 6: conteos y cálculos en vivo de la matriz, sin cifra
  propia en el artículo salvo 64, 28, 255 y Chao 52,3.

## Cómo se rehace

Desde la raíz del repositorio (Python 3 sin paquetes; Node 18 o posterior y Chrome para la prueba):

    python -I -X utf8 laboratorio/construir/construir_laboratorio_red.py     (arma el HTML; aborta si una cifra de control no cuadra)
    python -I -X utf8 laboratorio/construir/verificar_red.py [--nombres LISTA_LOCAL.csv]   (cifras, privacidad y estilo)
    node laboratorio/construir/prueba_red.js [carpeta de capturas] [perfil temporal de Chrome]   (clics, teclas, desborde y capturas)

La lista local de nombres no está en el repositorio; sin ella `verificar_red.py` omite esa comprobación y lo dice.
`prueba_red.js` busca Chrome en su ruta habitual de Windows o en la variable de entorno `CHROME`.
El diseño y el código de las piezas están en `construir/plantilla_red.html`.
