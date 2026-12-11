#!/bin/sh
# cadena_v10b.sh: orquestacion vigente desde la busqueda ampliada (busqueda ampliada) y la decision de las 04:25 (tope 16 500,
# muestra de prioridades 4 y 5 de 300 URL por anio).
# Reemplaza a cadena_v10.sh, que se detuvo porque candidatas_a_leer_<anio>.csv paso a incluir las ampliadas como prioridad 6
# (todas sus prioridades) y la habria bajado entera.
#   cuerpos (en serie, freno global --presupuesto=16100; tope del frente 16 500 desde las 04:25): 2026 v10 1 a 5 y ampliadas <= 3
#   -> base v10 1 a 5 de 2023 y de 2022 -> ampliadas <= 3 de 2023 y de 2022 -> correr.py --solo-corte y muestra 4-5 (300 URL por
#   anio) de 2023 y de 2022. La muestra de 2026 la regenera el frente del instrumento: rama aparte que espera el archivo nuevo.
#   preparacion (sin cuerpos): Infobae 2025 (n06) al terminar el hueco; 2022: tras Caracol 2022, regenerar y reintentar,
#     provisional v9, comparacion y correr.py 2022.
#   cierre: cobertura y provisional de los tres anios, union de cuerpos por anio y de pendientes, resumen.
PY="${PY:-python}"
S="/d/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts"
cd "$S/medios_nacionales"
L=../../intermedios/medios_nacionales/logs
V=$L/v10.log
P=--presupuesto=16100
DIARIOS="espectador caracol infobae vanguardia heraldo"
OTROS="blu cambio pulzo lasilla las2orillas colombiainforma verdadabierta"
marca() { echo "$1 $(date +%H:%M:%S)" >> $V; }
v10() { ( cd "$S/instrumento_v10" && $PY -I correr.py $1 >> "$S/medios_nacionales/$L/correr_v10_$1.log" 2>&1 ); }
marca "v10b inicio"
( until grep -q "hueco filas" $L/mapas_infobae_2025.log 2>/dev/null; do sleep 30; done
  $PY -I -X utf8 n06_infobae_2025.py >> $L/infobae_2025.log 2>&1; marca "rinf n06" ) &
( until grep -q "caracol 2022 filas" $L/mapas_caracol_2022.log 2>/dev/null; do sleep 30; done
  for m in $DIARIOS; do $PY -I -X utf8 n01_mapas.py $m 2022 --reintentar >> $L/regenera_2022.log 2>&1; done
  for m in $OTROS; do $PY -I -X utf8 n01_mapas.py $m 2022 >> $L/regenera_2022.log 2>&1; done
  marca "r2022 mapas"
  $PY -I -X utf8 n02_emparejar.py 2022 > $L/emparejar_2022_final.log 2>&1
  $PY -I -X utf8 n02b_comparar_referencia.py 2022 >> $V 2>&1
  v10 2022; marca "r2022 correr" ) &
c() { $PY -I -X utf8 n04_cuerpos.py $1 $2 $P >> $L/cuerpos_${1}_${2#--}.log 2>&1; marca "c$1 ${2#--}"; }
lista() { $PY -I -X utf8 n04b_muestra_lista.py $1 >> $V 2>&1; }
solo_corte() { ( cd "$S/instrumento_v10" && $PY -I correr.py $1 --solo-corte >> "$S/medios_nacionales/$L/correr_v10_$1.log" 2>&1 ); marca "r$1 solo-corte"; }
( until lista 2026; do sleep 60; done; c 2026 --muestra45 ) &
( c 2026 --v10; c 2026 --ampliadas
  c 2023 --v10
  until grep -q "r2022 correr" $V; do sleep 30; done
  c 2022 --v10
  c 2023 --ampliadas; c 2022 --ampliadas
  solo_corte 2023; if lista 2023; then c 2023 --muestra45; else marca "m2023 muestra sin el diseno nuevo: no se baja"; fi
  solo_corte 2022; if lista 2022; then c 2022 --muestra45; else marca "m2022 muestra sin el diseno nuevo: no se baja"; fi ) &
wait
for a in 2026 2023 2022; do $PY -I -X utf8 n01b_cobertura.py $a > /dev/null 2>&1; $PY -I -X utf8 n02_emparejar.py $a > /dev/null 2>&1; done
for a in 2026 2023 2022; do $PY -I -X utf8 n04_cuerpos.py $a --provisional --unir >> $L/unir.log 2>&1; done
$PY -I -X utf8 n04_cuerpos.py pend --unir >> $L/unir.log 2>&1
$PY -I -X utf8 n05_resumen.py > $L/final_resumen.txt 2>&1
marca "cierre terminado"
