#!/bin/bash
# cadena_cuerpos.sh <medio> [...] [--extra]: corre r06_cuerpos.py para cada medio, uno tras otro (un proceso por sitio).
PY=__import__("sys").executable
D="D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos"
cd "$D/scripts/medios_regionales"
EXTRA=""
for a in "$@"; do [ "$a" = "--extra" ] && EXTRA="--extra"; done
for m in "$@"; do
  [ "$m" = "--extra" ] && continue
  "$PY" -I r06_cuerpos.py "$m" $EXTRA >> "$D/intermedios/medios_regionales/logs/cuerpos_$m.log" 2>&1
done
