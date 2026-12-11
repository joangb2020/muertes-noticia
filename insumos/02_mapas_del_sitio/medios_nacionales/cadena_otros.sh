#!/bin/sh
# cadena_otros.sh <medios separados por coma> [<patron de log que hay que esperar> <log>]: cuerpos de 2026 y luego de 2023 de
# sitios sin proceso de mapas en curso (un solo proceso de Python para esos sitios, que se intercalan).
ms=$1
PY="${PY:-python}"
cd "/d/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/medios_nacionales"
I=../../intermedios/medios_nacionales
L=$I/logs
etq=$(echo $ms | tr ',' '_')
if [ -n "$2" ]; then until grep -q -E "$2" "$3"; do sleep 30; done; fi
until [ -f $I/celdas_2026_provisional.csv ]; do sleep 30; done
$PY -I -X utf8 n04_cuerpos.py 2026 --provisional --medios=$ms >> $L/cuerpos_2026_$etq.log 2>&1
until [ -f $I/celdas_2023_provisional.csv ]; do sleep 30; done
$PY -I -X utf8 n04_cuerpos.py 2023 --provisional --medios=$ms >> $L/cuerpos_2023_$etq.log 2>&1
echo "cadena $ms terminada" >> $L/cadenas.log
