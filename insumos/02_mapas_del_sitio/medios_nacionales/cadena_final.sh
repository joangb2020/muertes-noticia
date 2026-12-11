#!/bin/sh
# cadena_final.sh: cierre del frente, cuando terminaron las cadenas por sitio (cadena_diario.sh x 4, cadena_otros.sh x 2),
# la cadena de mapas mensuales de 2022 y el hueco de Infobae 2025.
#   1. reintento de dias diarios con error o mapa vacio (un proceso por sitio) y regeneracion de todos los mapas desde la cache
#      (agrega las columnas publicacion y lastmod con hora; las piezas ya bajadas no se vuelven a pedir);
#   2. emparejamiento provisional (reglas v9), comparacion con el modulo de la revision y candidatas extra de 2026, 2023 y 2022;
#   2b. Infobae 2025 completo (n06_infobae_2025.py);
#   3. cuerpos: lo que falte de cada anio (la cache no repite peticiones; se re-extraen todas las filas), candidatas extra y
#      pendientes de la v9; union por anio; resumen.
PY="${PY:-python}"
cd "/d/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/scripts/medios_nacionales"
I=../../intermedios/medios_nacionales
L=$I/logs
n_hechas() { grep -c "terminada" $L/cadenas.log 2>/dev/null || echo 0; }
until [ "$(n_hechas)" -ge 6 ] && grep -q -E "lasilla 2022 (filas|TOPE)" $L/mapas_mensuales_2022.log && grep -q "hueco filas" $L/mapas_infobae_2025.log 2>/dev/null; do sleep 60; done
echo "final: inicio $(date)" >> $L/final.log
# 1. reintentos y regeneracion
for m in espectador caracol infobae vanguardia; do
  ( $PY -I -X utf8 n01_mapas.py $m 2026 2023 2022 --reintentar >> $L/final_mapas_$m.log 2>&1 ) &
done
( $PY -I -X utf8 n01_mapas.py heraldo 2026 2023 2022 --reintentar >> $L/final_mapas_heraldo.log 2>&1
  for m in blu cambio pulzo lasilla las2orillas colombiainforma verdadabierta; do $PY -I -X utf8 n01_mapas.py $m 2026 2023 2022 >> $L/final_mapas_otros.log 2>&1; done ) &
wait
echo "final: mapas regenerados $(date)" >> $L/final.log
# 2. emparejamiento provisional, comparacion y candidatas extra
for a in 2026 2023 2022; do
  $PY -I -X utf8 n02_emparejar.py $a > $L/emparejar_${a}_final.log 2>&1
  $PY -I -X utf8 n01b_cobertura.py $a > /dev/null 2>&1
  $PY -I -X utf8 n02b_comparar_referencia.py $a >> $L/final.log 2>&1
  $PY -I -X utf8 n03_candidatas_extra.py $a >> $L/final.log 2>&1
done
# n01b reescribe cobertura_medios sin las columnas de celdas: n02 las vuelve a poner
for a in 2026 2023 2022; do $PY -I -X utf8 n02_emparejar.py $a > $L/emparejar_${a}_final.log 2>&1; done
echo "final: emparejamiento $(date)" >> $L/final.log
# 2b. Infobae 2025 completo (hueco del piloto rellenado): mapa, cobertura, celdas provisionales y cuerpos de candidatas nuevas
$PY -I -X utf8 n06_infobae_2025.py >> $L/final_infobae_2025.log 2>&1
echo "final: infobae 2025 $(date)" >> $L/final.log
# 3. cuerpos: un proceso por anio y tipo, sitios intercalados (ya no hay procesos de mapas)
for a in 2026 2023 2022; do
  $PY -I -X utf8 n04_cuerpos.py $a --provisional >> $L/final_cuerpos_$a.log 2>&1
  $PY -I -X utf8 n04_cuerpos.py $a --extra >> $L/final_cuerpos_$a.log 2>&1
  $PY -I -X utf8 n04_cuerpos.py $a --provisional --unir >> $L/final_cuerpos_$a.log 2>&1
done
$PY -I -X utf8 n04_cuerpos.py pend >> $L/final_cuerpos_pend.log 2>&1
$PY -I -X utf8 n04_cuerpos.py pend --unir >> $L/final_cuerpos_pend.log 2>&1
$PY -I -X utf8 n05_resumen.py > $L/final_resumen.txt 2>&1
echo "final: terminado $(date)" >> $L/final.log
