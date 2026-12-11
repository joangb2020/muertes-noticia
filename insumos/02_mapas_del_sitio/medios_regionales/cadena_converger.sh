#!/bin/bash
# cadena_converger.sh: alterna emparejamiento (r05) y cuerpos (r06) hasta que no queden candidatas de prioridad 1 a 5 dentro del
# alcance sin cuerpo (la fecha de la pagina cambia la fecha de la nota y con ella las candidatas). Las fechas de pagina conocidas
# viven en el registro acumulado paginas_fechas_regionales.csv, que solo crece: el proceso converge. Despues de cada r05 corre r06,
# asi las tablas de cuerpos quedan exactamente con las candidatas finales. Maximo 5 vueltas.
PY=__import__("sys").executable
D="D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos"
cd "$D/scripts/medios_regionales"
cuerpos() { (./cadena_cuerpos.sh choco7dias periodicodelmeta & ./cadena_cuerpos.sh proclama & ./cadena_cuerpos.sh radionacional & ./cadena_cuerpos.sh minuto30 & ./cadena_cuerpos.sh laopinion & ./cadena_cuerpos.sh laultima lanacion & wait) >/dev/null 2>&1; }
for v in 1 2 3 4 5; do
  "$PY" -I r05_emparejar.py 2024 2025 2026 2023 2022 >| "$D/intermedios/medios_regionales/logs/emparejar_final.log" 2>&1
  falta=$("$PY" -I r09_pendientes.py)
  echo "vuelta $v: $falta"
  cuerpos
  [ "${falta%% *}" = "0" ] && break
done
falta=$("$PY" -I r09_pendientes.py); echo "final: $falta"
