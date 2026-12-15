# Estudio complementario: el marco ampliado (11 de diciembre de 2026)

Este documento responde: ¿cuántas de las 64 víctimas sin nota localizada en los once medios tienen nota en otros medios,
y en cuáles? Qué se preguntó, cómo se hizo, qué salió, límites y guiones. Solo agregados; casillas de 1 a 4 como «<5».
Guiones y tablas: `analisis/a01_base_y_cifra/marco_ampliado/` (`f00` a `f09`). La base de `datos/` no se cambió.

## Cómo se hizo

Se suman al marco de once medios, en este orden declarado: las celdas de El Heraldo sin archivo leídas tras una
coincidencia de GDELT; los medios nacionales y regionales del catálogo de GDELT; el corpus temático de Media Cloud y los
medios locales de GDELT; la capa regional de la base (ocho medios: tres diarios regionales, cuatro periódicos locales y
Radio Nacional, de alcance nacional, con su propio protocolo: candidatas de primera pasada y extra, sin búsqueda ampliada,
sin archivo de Internet ni confirmación por el cuerpo, solo celdas dentro del alcance de cada medio); y una última tanda:
notas recuperadas del archivo de Internet, mapas del sitio de 17 medios locales de las zonas con más víctimas sin nota (6
con mapa útil) y el corpus de violencia de Media Cloud de enero a julio de 2024 (71 297 notas). La lectura usó el
protocolo de lectura de la base (lector de reglas, `qwen3:8b` con la instrucción `b_v3` y adjudicación ciega); la búsqueda
de candidatas no es la misma en cada paso. Ninguna persona leyó estas notas. Red: 260 peticiones con la librería del
proyecto, solo HTML y mapas XML; 70 llamadas a Media Cloud.

Cada paso cambia a la vez los medios, la búsqueda y el material leído: la escalera es una sucesión de **escenarios
acumulados de fuentes y búsqueda**, no de marcos de medios. El contraste que separa los medios de la búsqueda (con el
mismo protocolo en las dos capas, sumar la capa regional a los once deja 13 víctimas menos sin nota; la búsqueda completa
frente a la común pesa 21) está en [CONTRASTE_DE_MARCO.md](CONTRASTE_DE_MARCO.md).

## Qué salió

| Paso | Marco | Ganan nota | Sin nota | % de 418 |
|---|---|---|---|---|
| 0 | Once medios, base de este repositorio | | 64 | 15,3 |
| 1 | + celdas de El Heraldo sin archivo, leídas | <5 | 63 | 15,1 |
| 2 | + medios nacionales y regionales del catálogo de GDELT | 16 | 47 | 11,2 |
| 3 | + corpus temático de Media Cloud y medios locales de GDELT | <5 | 43 | 10,3 |
| 4 | + capa regional de la base (8 medios, con su propio protocolo) | <5 | 40 | 9,6 |
| 5 | + archivo de Internet, mapas de medios locales, corpus de violencia | <5 | **38** | **9,1** |

| Supuesto sobre la cifra final | Sin nota | % |
|---|---|---|
| Lectura actual | 38 | 9,1 |
| Si las X fueran nota | 35 | 8,4 |
| Si además fueran nota los ceros de solo titular y las candidatas no bajadas | 24 | 5,7 |
| Con las celdas sin observar de los once contadas como nota | 16 | 3,8 |
| Páginas que se declaran gratuitas leídas con cuerpo (regla de pago) | 35 | 8,4 |

| Tipo de medio que da la nota | Víctimas | Escalera acumulada |
|---|---|---|
| Dentro del marco (celdas sin archivo) | <5 | 63 |
| Nacionales fuera del marco | 8 | 55 |
| Regionales | 11 | 44 |
| Solo locales pequeños | 6 | 38 |

Perfil de las 38: 13,2 % sin nota en municipios PDET frente a 4,5 % fuera; ninguna murió en un hecho con varias víctimas;
se concentran fuera de las capitales y en el Nororiente.

## Límites

- **Cambia el estimando**: 64 es «sin nota en once medios»; 38 es «sin nota en once medios, los ocho medios de la capa
  regional y lo que hallan dos catálogos externos y seis mapas locales», un escenario acumulado de fuentes y búsqueda. No
  es la misma cantidad medida mejor.
- Los catálogos externos ven solo una parte de cada medio (GDELT del 3 % al 89 % de cada medio del marco); no hallar una
  nota en ellos no es un cero, así que el marco ampliado no tiene cota inferior propia. Los 35 y 24 de la segunda tabla
  son escenarios de lectura, no cotas; los dos 35 no son las mismas víctimas.
- El orden de los pasos es el de los cruces; la atribución por tipo de medio sigue una prioridad declarada (dentro del
  marco, nacional fuera, regional, local) y no es el aporte marginal de cada tipo.
- La revisión de los ceros no se suma a esta escalera: las víctimas que rescata ya están entre las 26
  ([CONTRASTE_DE_MARCO.md](CONTRASTE_DE_MARCO.md)).
- 5 de las 26 víctimas que ganan nota lo hacen con notas de pago leídas solo por titular.
- El emparejamiento sobre catálogos externos y mapas locales usa el instrumento sin la regla de cobertura ni los márgenes
  de fecha de la base.
- Lectura automática; ninguna persona la revisó.
