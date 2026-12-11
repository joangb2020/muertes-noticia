#!/bin/bash
# cadena_fechas.sh <medio>:<n> [...]: corre r03_fechas.py para cada medio, uno tras otro (un proceso por sitio).
PY=__import__("sys").executable
D="D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos"
cd "$D/scripts/medios_regionales"
for mn in "$@"; do
  m="${mn%%:*}"; n="${mn##*:}"
  "$PY" -I r03_fechas.py "$m" "$n" >| "$D/intermedios/medios_regionales/logs/fechas_$m.log" 2>&1
done
