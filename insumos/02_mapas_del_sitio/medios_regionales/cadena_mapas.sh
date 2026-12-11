#!/bin/bash
# cadena_mapas.sh <medio> [<medio> ...]: corre r01_mapas.py para cada medio, uno tras otro (un proceso por sitio).
PY=__import__("sys").executable
D="D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos"
cd "$D/scripts/medios_regionales"
for m in "$@"; do
  "$PY" -I r01_mapas.py "$m" >| "$D/intermedios/medios_regionales/logs/mapas_$m.log" 2>&1
done
