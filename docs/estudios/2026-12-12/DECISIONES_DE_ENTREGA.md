# Decisiones de la entrega del 15 de diciembre de 2026

Este documento responde: ¿qué documento es el de entrega, qué quedó en él y qué en la versión extensa, en qué orden se dan
las cifras centrales, cómo se tratan las 22 celdas de la revisión de los ceros y la regla de pago, y en qué estado está la
validación por lectura humana? Las cifras son las de `articulo/anteriores/informe_15/informe_15.pdf`; cada una remite a la sección del
informe o al documento que la explica.

## 1. El documento de entrega y la versión extensa

El documento de entrega es **`articulo/anteriores/informe_15/informe_15.pdf`** (66 páginas), compilado desde
`articulo/anteriores/informe_15/fuente/informe_15.tex`, con las cifras como macros generadas por guion (`fuente/cifras_*.tex`) y las
partes del cuerpo y del suplemento en `fuente/A/` y `fuente/S/` (las macros las generan los guiones de `articulo/anteriores/informe_15/guiones_de_cifras/`). Es un solo documento: cuerpo con referencias (páginas
4 a 28) y material suplementario (páginas 29 a 66).

**En el cuerpo:** datos e instrumento; el estimando; la cifra central con sus cotas, los escenarios de error de lectura, el
contraste de marco, los escenarios acumulados de fuentes y búsqueda y los medios locales; la red frente a sus grados; la
heterogeneidad entre víctimas (con los modelos de las dos máscaras y el modelo con cercanía) y la captura y recaptura; una
sección de masacres con la lectura más profunda; una sección corta del texto de las notas; todos los años; discusión,
conclusiones (una por hallazgo, con su alcance y su límite) y declaraciones.

**En el suplemento:** las cuentas del proyecto paso a paso; el instrumento con detalle; los ceros; el marco ampliado y la
búsqueda; los contrastes contra el nulo uno por uno; la sensibilidad de cada decisión; la familia completa de modelos; la
captura y recaptura; el texto; las masacres; la presencia de grupos armados, las imágenes y todos los años, resumidos.

**Qué quedó solo en la versión extensa.** El apartado bayesiano; las figuras de grados, territorio, cercanía, captura,
imágenes, serie de tiempo y de la familia de masacres frente al nulo; el diagrama del instrumento; el capítulo largo del
texto de las notas y el de grupos armados. Los tres PDF de `articulo/` (`articulo_A.pdf`, `suplemento.pdf` e
`informe_completo.pdf`, con su fuente en `articulo/anteriores/fuente/`) son esa versión extensa: se conservan como material
complementario y no se borran.

**Bradley y Terry** queda como una mención: un recuadro breve en las cuentas del suplemento con la fórmula y lo que estima.
El orden en que los medios publican su primera nota es un dato secundario: no tiene figura, no está en el resumen, ni en la
discusión, ni en las conclusiones.

## 2. El orden de las cifras: 64, 53, 38

Las tres cifras miden cosas distintas y se dan siempre en este orden (informe, secciones 4.1 y 4.4, y conclusiones):

1. **64 víctimas (15,3 %) sin nota localizada bajo el protocolo** en los once medios: es la cifra del protocolo. Va con sus
   cotas: resolver las 255 celdas sin observar deja entre 28 y 64 (de 6,7 % a 15,3 %), y los escenarios de error de lectura,
   entre 53 y 68.
2. **53 (12,7 %), con cota 17,** al sumar los ocho medios de la capa regional de la base, cada capa con su protocolo: es la
   ampliación limpia del marco, con su propia cota por lo no observado. Con el mismo protocolo en las dos capas, sumar medios
   quita 13 víctimas (de 85 a 72); en los once medios solos, pasar del protocolo corto al de la base quita 21: la búsqueda
   pesa más que el marco.
3. **38 (9,1 %),** el último paso de los escenarios acumulados de fuentes y búsqueda (catálogos externos, medios locales y
   archivo de Internet): **es un escenario, sin cota inferior propia** y con otro estimando, porque en un catálogo externo no
   hallar una nota no equivale a un cero. Nunca se presenta como la cifra corregida.

Detalle: [`../ronda_2026-12-11/CONTRASTE_DE_MARCO.md`](../ronda_2026-12-11/CONTRASTE_DE_MARCO.md) y
[`../ronda_2026-12-11/MARCO_AMPLIADO.md`](../ronda_2026-12-11/MARCO_AMPLIADO.md).

## 3. Las 22 celdas de la revisión de los ceros y la regla de pago: escenarios, la base no cambia

- **Las 22 celdas.** La búsqueda del nombre en el cuerpo de las notas ya descargadas halló nota dentro de la ventana en 22 de
  las 3 268 celdas en cero (0,7 %). Tres de esas víctimas están entre las 64: si se contaran, la cifra bajaría a **61**. Las
  tres están entre las 26 que ganan nota en el marco ampliado, de modo que el escenario acumulado sigue en 38
  ([`../ronda_2026-12-11/REVISION_DE_CEROS.md`](../ronda_2026-12-11/REVISION_DE_CEROS.md)).
- **La regla de pago.** Las notas de pago se leen solo por titular y entradilla. Si las páginas que se declaran gratuitas se
  leyeran con cuerpo, el último paso de los escenarios acumulados quedaría en **35**. El escenario en que los X fueran nota
  también da 35, en parte con otras víctimas.

En esta entrega las dos son escenarios declarados. **La base no se toca**: las cifras del informe salen de la base ampliada
tal como está en `datos/base/`, con sus huellas. Después de la entrega, las dos correcciones se integran en una sola versión
nueva de la base y se recalcula todo.

## 4. La validación por lectura humana: diseñada, no aplicada

En ningún documento se afirma una lectura humana que no se hizo. Lo que existe es la revisión a mano de cinco pares con nota,
como ilustración (informe, sección 10.1), y la herramienta de validación lista, con el diseño corregido:

- búsqueda independiente en las páginas de los once medios para 15 de las 64 víctimas, **desde tres días antes del hecho**
  hasta 45 días después, hecha antes de ver cualquier candidata de esa víctima;
- cada nota hallada se clasifica por su fecha: **dentro de la ventana del estudio (de t−3 a t+21)**, que es la única que
  cuenta para la cifra, o **posterior**, que se informa aparte;
- relectura a ciegas de la nota de las víctimas con nota en un solo medio y de lo descartado para las 64; las correcciones
  se unen por víctima;
- **plan de 9 h 36 min**: la búsqueda independiente (4 h 08), la tanda de positivos frágiles (2 h 41) y la primera parte de
  la tanda de descartes de las víctimas sin nota (2 h 47).

Detalle en [`../ronda_2026-12-11/LECTURA_HUMANA.md`](../ronda_2026-12-11/LECTURA_HUMANA.md). Mientras no se haga, las cifras
del informe son las del instrumento automático.
