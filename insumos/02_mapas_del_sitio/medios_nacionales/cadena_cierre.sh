#!/bin/sh
# cadena_cierre.sh: ultimo tramo (desde las 07:10). Baja la muestra 4-5 de 2023 (diseno nuevo: 300 URL sorteadas mas 136 del
# corte que ya estan bajadas; n04b la rechazaba por pasar de 400), espera a que terminen el corte 3 de 2022 (relanzado en un
# proceso nuevo porque la conexion del anterior quedo colgada con http 0 desde las 06:47) y la muestra de 2022, y hace el cierre:
# cobertura y provisional de los tres anios, union de cuerpos por anio y de pendientes, resumen y la marca "cierre terminado".
PY="${PY:-python}"
cd "/d/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/medios_nacionales"
L=../../intermedios/medios_nacionales/logs
V=$L/v10.log
marca() { echo "$1 $(date +%H:%M:%S)" >> $V; }
$PY -I -X utf8 n04_cuerpos.py 2023 --muestra45 --presupuesto=16100 >> $L/cuerpos_2023_muestra45.log 2>&1; marca "c2023 muestra45"
until grep -q -E "2022ampl (listo|PRESUPUESTO)" $L/cuerpos_2022_ampliadas_b.log && grep -q -E "2022muestra (listo|PRESUPUESTO)" $L/cuerpos_2022_muestra45.log; do sleep 30; done
marca "c2022 ampliadas y muestra45"
for a in 2026 2023 2022; do $PY -I -X utf8 n01b_cobertura.py $a > /dev/null 2>&1; $PY -I -X utf8 n02_emparejar.py $a > /dev/null 2>&1; done
for a in 2026 2023 2022; do $PY -I -X utf8 n04_cuerpos.py $a --provisional --unir >> $L/unir.log 2>&1; done
$PY -I -X utf8 n04_cuerpos.py pend --unir >> $L/unir.log 2>&1
$PY -I -X utf8 n05_resumen.py > $L/final_resumen.txt 2>&1
marca "cierre terminado"
