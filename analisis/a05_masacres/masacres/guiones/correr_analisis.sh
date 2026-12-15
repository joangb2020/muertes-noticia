# correr_analisis.sh: rehace todo el análisis desde la lectura (sin red y sin el modelo local). Orden:
#   m06 unir (adjudicación), m07 unión y kappa, m08 base, m09 nulo (cuatro corridas) y m09b resolución, m10 cercanía,
#   m11 contraste, m12 masacres fuera de la lista, m16 escenarios, m13 figuras, m14 cifras, m15 comprobación de privacidad.
# Los registros van a datos_LOCAL/logs_LOCAL (imprimen conteos sin máscara).
# Uso (Git Bash): bash guiones/correr_analisis.sh   desde la carpeta masacres
set -e
PY="python"
RS="Rscript"
LG=datos_LOCAL/logs_LOCAL
"$PY" -I -X utf8 -W ignore guiones/m06_lotes_adjudicacion.py unir >| $LG/m06_unir.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m07_union.py >| $LG/m07_union.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m08_base.py >| $LG/m08_base.log 2>&1
rm -f cache_LOCAL/nulo_*.rds
for r in n24 n4; do for m in simetrica actual; do "$RS" guiones/m09_red_nulo.R $r $m 5000 4 >| $LG/m09_${r}_${m}.log 2>&1; done; done
"$RS" guiones/m09b_resolucion.R >| $LG/m09b_resolucion.log 2>&1
"$RS" guiones/m10_cercania.R 0 >| $LG/m10_cercania.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m11_contraste.py >| $LG/m11_contraste.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m12_fuera_de_lista.py >| $LG/m12_fuera_de_lista.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m16_escenarios.py >| $LG/m16_escenarios.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m13_figuras.py >| $LG/m13_figuras.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m14_cifras.py >| $LG/m14_cifras.log 2>&1
"$PY" -I -X utf8 -W ignore guiones/m15_privacidad.py >| $LG/m15_privacidad.log 2>&1
echo TERMINADO
