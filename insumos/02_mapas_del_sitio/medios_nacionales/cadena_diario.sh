#!/bin/sh
# cadena_diario.sh <medio>: orden de trabajo de un sitio con mapa diario, un solo proceso de Python a la vez por sitio
# (el candado de prensa_web no es justo entre dos procesos del mismo sitio). Prioridad de la tarea: 2026 completo, luego
# 2023, luego pendientes de 2024 y 2025, luego 2022.
#   1. espera a que terminen sus mapas de 2023 y a que exista el emparejamiento provisional de 2026;
#   2. cuerpos de 2026 del sitio; 3. candidatas pendientes de la v9; 4. si el emparejamiento de 2023 aun no existe (espera los
#   mapas de 2023 de todos los medios), mapas de 2022 mientras tanto; 5. cuerpos de 2023; 6. mapas de 2022 si faltaban (la cache
#   hace que la segunda corrida no repita peticiones).
m=$1
PY="${PY:-python}"
cd "/d/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/medios_nacionales"
I=../../intermedios/medios_nacionales
L=$I/logs
until grep -q -E "$m 2023 (filas|TOPE)" $L/mapas_$m.log && [ -f $I/celdas_2026_provisional.csv ]; do sleep 30; done
$PY -I -X utf8 n04_cuerpos.py 2026 --provisional --medios=$m >> $L/cuerpos_2026_$m.log 2>&1
$PY -I -X utf8 n04_cuerpos.py pend --medios=$m >> $L/cuerpos_pend_$m.log 2>&1
if [ ! -f $I/celdas_2023_provisional.csv ]; then $PY -I -X utf8 n01_mapas.py $m 2022 >> $L/mapas_${m}_2022.log 2>&1; fi
until [ -f $I/celdas_2023_provisional.csv ]; do sleep 30; done
$PY -I -X utf8 n04_cuerpos.py 2023 --provisional --medios=$m >> $L/cuerpos_2023_$m.log 2>&1
$PY -I -X utf8 n01_mapas.py $m 2022 >> $L/mapas_${m}_2022.log 2>&1
echo "cadena $m terminada" >> $L/cadenas.log
