#!/bin/sh
# cadena_v10.sh: orden de trabajo desde el regla del protocolo: los cuerpos se bajan con las candidatas
# del instrumento v10 (02_datos/scripts/instrumento_v10/correr.py), no con el emparejamiento provisional v9; los cuerpos de 2024 y
# 2025 los baja el frente de corpus. La libreria ya reparte turnos por sitio (candado v2), asi que pueden convivir procesos del
# mismo sitio. Ramas (cada una registra en logs/v10.log):
#   r2026: regenera los mapas de 2026 desde la cache (columnas publicacion y lastmod con hora) y reintenta dias con error o vacios
#          -> correr.py 2026 -> cuerpos v10 de 2026 (los nuevos; la primera pasada se lanza aparte).
#   rcar:  mapas de Caracol 2022.
#   rinf:  tras Infobae 2023: mapas de Infobae 2022 -> hueco de Infobae 2025 (n01c) -> n06 (mapa 2025 completo y cobertura).
#   r2023: tras Infobae 2023: regenera y reintenta 2023 -> emparejamiento provisional v9 -> correr.py 2023 -> cuerpos v10.
#   r2022: tras los mapas diarios de 2022: regenera y reintenta 2022 -> provisional v9 -> correr.py 2022 -> cuerpos v10.
#   cierre: une cuerpos por anio, une pendientes de la v9, resumen.
PY="${PY:-python}"
S="/d/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts"
cd "$S/medios_nacionales"
L=../../intermedios/medios_nacionales/logs
V=$L/v10.log
DIARIOS="espectador caracol infobae vanguardia heraldo"
OTROS="blu cambio pulzo lasilla las2orillas colombiainforma verdadabierta"
marca() { echo "$1 $(date +%H:%M:%S)" >> $V; }
regenera() {   # $1 = anio
  for m in $DIARIOS; do $PY -I -X utf8 n01_mapas.py $m $1 --reintentar >> $L/regenera_$1.log 2>&1; done
  for m in $OTROS; do $PY -I -X utf8 n01_mapas.py $m $1 >> $L/regenera_$1.log 2>&1; done
}
v10() {        # $1 = anio
  ( cd "$S/instrumento_v10" && $PY -I correr.py $1 >> "$S/medios_nacionales/$L/correr_v10_$1.log" 2>&1 )
}
( regenera 2026; marca "r2026 mapas"; v10 2026; marca "r2026 correr";
  until grep -q -E "2026v10 listo" $L/cuerpos_2026_v10.log 2>/dev/null; do sleep 30; done
  $PY -I -X utf8 n04_cuerpos.py 2026 --v10 >> $L/cuerpos_2026_v10b.log 2>&1; marca "r2026 cuerpos" ) &
( until grep -q "2026_provisional listo" $L/cuerpos_2026_caracol.log; do sleep 30; done   # no mas de seis procesos a la vez
  $PY -I -X utf8 n01_mapas.py caracol 2022 >> $L/mapas_caracol_2022.log 2>&1; marca "rcar mapas" ) &
( until grep -q -E "infobae 2023 (filas|TOPE)" $L/mapas_infobae.log; do sleep 30; done
  $PY -I -X utf8 n01_mapas.py infobae 2022 >> $L/mapas_infobae_2022.log 2>&1; marca "rinf mapas2022"
  $PY -I -X utf8 n01c_infobae_2025.py completar >> $L/mapas_infobae_2025.log 2>&1; marca "rinf hueco2025"
  $PY -I -X utf8 n06_infobae_2025.py >> $L/infobae_2025.log 2>&1; marca "rinf n06" ) &
( until grep -q -E "infobae 2023 (filas|TOPE)" $L/mapas_infobae.log; do sleep 30; done
  regenera 2023; marca "r2023 mapas"
  $PY -I -X utf8 n02_emparejar.py 2023 > $L/emparejar_2023_final.log 2>&1
  $PY -I -X utf8 n02b_comparar_referencia.py 2023 >> $V 2>&1
  v10 2023; marca "r2023 correr"
  $PY -I -X utf8 n04_cuerpos.py 2023 --v10 >> $L/cuerpos_2023_v10.log 2>&1; marca "r2023 cuerpos" ) &
( until grep -q "espectador 2022 filas" $L/mapas_espectador_2022.log && grep -q "vanguardia 2022 filas" $L/mapas_vanguardia_2022.log \
        && grep -q "rcar mapas" $V 2>/dev/null && grep -q "rinf mapas2022" $V 2>/dev/null; do sleep 30; done
  regenera 2022; marca "r2022 mapas"
  $PY -I -X utf8 n02_emparejar.py 2022 > $L/emparejar_2022_final.log 2>&1
  $PY -I -X utf8 n02b_comparar_referencia.py 2022 >> $V 2>&1
  v10 2022; marca "r2022 correr"
  $PY -I -X utf8 n04_cuerpos.py 2022 --v10 >> $L/cuerpos_2022_v10.log 2>&1; marca "r2022 cuerpos" ) &
wait
for a in 2026 2023 2022; do $PY -I -X utf8 n01b_cobertura.py $a > /dev/null 2>&1; $PY -I -X utf8 n02_emparejar.py $a > /dev/null 2>&1; done
for a in 2026 2023 2022; do $PY -I -X utf8 n04_cuerpos.py $a --provisional --unir >> $L/unir.log 2>&1; done
$PY -I -X utf8 n04_cuerpos.py pend --unir >> $L/unir.log 2>&1
$PY -I -X utf8 n05_resumen.py > $L/final_resumen.txt 2>&1
marca "cierre terminado"
