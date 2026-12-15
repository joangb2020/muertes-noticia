# Laboratorio del texto (`Laboratorio_Texto_Red_v2.html`)

Página autocontenida (sin red ni bibliotecas externas) con cinco piezas sobre el texto de las 1 142 notas localizadas
bajo el protocolo, de 2024 y 2025, con 80 palabras o más de cuerpo. Se abre con doble clic. Es material de apoyo de
la exposición: el artículo corto casi no trata el texto de las notas, y estas cifras son las del análisis de texto
del informe largo (`articulo/anteriores/informe_15`, sección del texto).

**Acceso restringido.** Lleva agregados por medio, por rol de la víctima y por año, y un punto por nota (sin
identificador ni medio). No debe salir del repositorio de acceso por invitación.

## Teclas

`1` a `5` o flechas: pieza. `N`: muestra u oculta la línea «Para decir» de cada pieza (oculta al abrir). `G`: muestra
en grande la línea «Para decir» de la pieza. `P`: modo presentar (letra mayor, sin las notas de lectura). `T`: tema
oscuro o claro.

## Piezas

| Pieza | Qué muestra | Cómo se usa al presentar | De dónde salen las cifras |
|---|---|---|---|
| 1. Red de palabras | 148 términos y 828 aristas (coocurrencia por encima de lo esperado, hipergeométrica con Bonferroni sobre 12 720 pares), seis comunidades de Leiden; brecha de vocabulario del conflicto entre notas de firmantes y de líderes con tres definiciones (34,0 frente a 16,0; 27,1 frente a 16,8; 30,2 frente a 21,0); con la primera, 18 puntos (de 13 a 23 remuestreando los 308 grupos de hechos). Abre con peso mínimo 0,80. | Pasar el puntero por «grupos armados»; buscar un término; subir el deslizador de peso mínimo. | `construir/datos_texto/red_terminos.json`; `analisis/a07_texto_y_grupos/texto_tiempo/tablas/vocabulario_A_v4.json` y `vocabulario_B_v4.json`. Transitividad, densidad y aristas entre comunidades se recalculan en el constructor. |
| 2. Frente al azar | Modularidad 0,482 y transitividad 0,499 frente a dos nulos: 500 matrices nota por término con los mismos márgenes (media 0,314 y máximo 0,335; transitividad 0,124 y máximo 0,153; ninguna llega a lo observado: p de una cola 1/501, la resolución de 500 matrices) y 500 recableos con los mismos grados (media 0,255, máximo 0,271; se dibuja media ± 2 desviaciones estándar porque solo se guardaron media, desviación y máximo). Además, recableos y redes al azar calculados en el navegador. | Señalar la distancia entre la línea observada y las filas; decir lo que el nulo no descarta: varias notas de un mismo hecho. | `analisis/a07_texto_y_grupos/texto_tiempo/tablas/red_palabras_v4.json` (matriz nula); `red_terminos.json` (recableo, una nota por hecho, acuerdo entre semillas). |
| 3. Mapa de las notas | Un punto por nota (LSA de 100 dimensiones y UMAP); vecinos que comparten hecho, bloque de notas, rol, año, medio o capa de medios frente a 999 permutaciones: 40,9 % del mismo hecho frente a 0,8 % (54 veces); el mismo medio, 1,5 veces. Los bloques de notas no son las comunidades de términos de la pieza 1. | Cambiar el color a «rol»; apagar categorías en la leyenda. | `construir/datos_texto/mapa_notas.json`. |
| 4. Palabras distintivas | Razón de odds logarítmica con previa de Dirichlet en tres contrastes; tono pleno si pasa Bonferroni con el error prudente. La familia es cada contraste (2 736 o 2 873 términos); umbral \|z\| de 4,28 o 4,30, el que deja 0,05 / m en las dos colas. Pasan 22, 35 y 5. Se dibujan hasta 12 términos por lado, los de mayor z prudente. Contrastes: firmantes frente a líderes (fuera, 11 notas de rol mixto), independientes frente a comerciales (fuera, las 217 de regionales) y regionales frente a comerciales (fuera, las 76 de independientes). | Cambiar de contraste; pasar el puntero por una barra. | `construir/datos_texto/palabras_distintivas.json`; el constructor recalcula los umbrales. |
| 5. Quién mata en el texto | Titular (4,5 % con agente) y cuerpo (45,6 % nombra un grupo armado; 25,1 % con señal de atribución cerca), con intervalos del 95 % por remuestreo de hechos (2 000 remuestras), y por rol, capa de medios, año, días desde el hecho y medio. Se omite la barra cuando una casilla tiene de 1 a 4 notas en uno de los dos lados (las que nombran o las que no). Medios con menos de 30 notas omitidos (Cambio, Las2orillas y Verdad Abierta). | «Nombrar no es atribuir». | `construir/datos_texto/quien_mata.json`. |

Todas las comparaciones son descriptivas (asociación entre grupos de notas, no efectos del rol ni del medio).

Capas de medios, como en el artículo: comerciales de alcance nacional (Caracol Radio, Infobae, Blu Radio, El Espectador
y Cambio; 849 notas), regionales (El Heraldo y Vanguardia; 217) e independientes (La Silla Vacía, Las2orillas, Colombia
Informa y Verdad Abierta; 76).

## Guía de cinco minutos (los dos laboratorios)

Recorrido común de los dos laboratorios. Las frases de las piezas de la red están en `LEEME_RED.md`;
aquí, el orden y la frase de las piezas del texto.

1. Red, pieza 1 (40 s): 64 de 418 víctimas sin nota localizada bajo el protocolo; un recuento, no una estimación.
2. Red, pieza 4 (40 s): deslizador de 0 a 100 %; intervalo de identificación de 28 a 64.
3. Red, pieza 7 (45 s): cómo se cuenta un par del NODF; el máximo no es raro con esos grados.
4. Red, pieza 2 (50 s): NODF observado frente al nulo con los dos márgenes fijos.
5. Red, pieza 8 (60 s): escalera de Holm frente a Bonferroni; el cuarto contraste queda al borde.
6. Texto, pieza 2 (40 s): «Ninguna de las 500 redes del nulo con los mismos márgenes llega a la modularidad observada,
   0,482; lo que el nulo no descarta es que varias notas cuenten el mismo hecho.»
   O bien texto, pieza 5: «El cuerpo nombra un grupo armado en cerca de la mitad de las notas; el titular lleva agente
   en menos del 5 %: nombrar no es atribuir.»
7. Red, pieza 9, si queda tiempo (20 s): la segunda red, de masacres.

## Cómo se rehace

Desde la raíz del repositorio:

```
python -I -X utf8 laboratorio/construir/construir_laboratorio_texto.py      # escribe laboratorio/Laboratorio_Texto_Red_v2.html y comprueba las cifras de control
python -I -X utf8 laboratorio/construir/verificar_texto_privacidad.py [--nombres RUTA_DE_LA_LISTA_LOCAL_DE_NOMBRES]
node laboratorio/construir/prueba_texto.js [carpeta_de_capturas]           # Chrome sin ventana: capturas, desbordes, ratón y teclado
```

El constructor lee los datos del repositorio por ruta relativa (`../..`); con `--repo RUTA` se corre desde otra
carpeta. `prueba_texto.js` usa las variables `CHROME` y `PERFIL` (perfil temporal, se borra al terminar). `--nombres` es opcional: la lista
de nombres no está en el repositorio; sin ella la verificación revisa municipios, direcciones, fechas e
identificadores, pero no nombres.

Los cuatro archivos de `construir/datos_texto/` son copias depuradas de los agregados del análisis de texto (sin el
medio de cada nota del mapa, sin el contraste con la codificación automática y sin un término que coincide con
municipios). El análisis que los produce necesita el corpus local de las notas, que no se distribuye.
