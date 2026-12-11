# Estudio complementario: el marco ampliado (11 de diciembre de 2026)

Este documento responde: ¿cuántas de las 64 víctimas sin nota localizada en los once medios tienen nota en otros medios,
y en cuáles? Qué se preguntó, cómo se hizo, qué salió, límites y guiones. Solo agregados; casillas de 1 a 4 como «<5».
Guiones y tablas: `analisis/ronda_2026-12-11/marco_ampliado/` (`f00` a `f09`). La base de `datos/` no se cambió.

## Cómo se hizo

Se suman al marco de once medios, en este orden declarado: las celdas de El Heraldo sin archivo leídas tras una
coincidencia de GDELT; los medios nacionales y regionales del catálogo de GDELT; el corpus temático de Media Cloud y los
medios locales de GDELT; la capa regional de la base (ocho medios con el protocolo completo); y una última tanda: notas
recuperadas del archivo de Internet, mapas del sitio de 17 medios locales de las zonas con más víctimas sin nota (6 con
mapa útil) y el corpus de violencia de Media Cloud de enero a julio de 2024 (71 297 notas). Toda la lectura con el
protocolo de la base: lector de reglas, `qwen3:8b` con la instrucción `b_v3` y adjudicación ciega. Ninguna persona leyó
estas notas. Red: 260 peticiones con la librería del proyecto, solo HTML y mapas XML; 70 llamadas a Media Cloud.

## Qué salió

| Paso | Marco | Ganan nota | Sin nota | % de 418 |
|---|---|---|---|---|
| 0 | Once medios, base de este repositorio | | 64 | 15,3 |
| 1 | + celdas de El Heraldo sin archivo, leídas | <5 | 63 | 15,1 |
| 2 | + medios nacionales y regionales del catálogo de GDELT | 16 | 47 | 11,2 |
| 3 | + corpus temático de Media Cloud y medios locales de GDELT | <5 | 43 | 10,3 |
| 4 | + capa regional de la base (8 medios, protocolo completo) | <5 | 40 | 9,6 |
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

- **Cambia el estimando**: 64 es «sin nota en once medios»; 38 es «sin nota en once medios, ocho regionales y lo que
  hallan dos catálogos externos y seis mapas locales». No es la misma cantidad medida mejor.
- Los catálogos externos ven solo una parte de cada medio (GDELT del 3 % al 89 % de cada medio del marco); no hallar una
  nota en ellos no es un cero, así que el marco ampliado no tiene cota inferior propia.
- El orden de los pasos es el de los cruces; la atribución por tipo de medio no depende del orden.
- 5 de las 26 víctimas que ganan nota lo hacen con notas de pago leídas solo por titular.
- El emparejamiento sobre catálogos externos y mapas locales usa el instrumento sin la regla de cobertura ni los márgenes
  de fecha de la base.
- Lectura automática; ninguna persona la revisó.
