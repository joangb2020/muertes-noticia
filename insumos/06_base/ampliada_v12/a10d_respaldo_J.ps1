# a10d_respaldo_J.ps1: respaldo en J de la base ampliada, guiones, bitácoras, intermedios de la ampliación y adjudicación.
# robocopy /E sin /MIR: copia lo nuevo o cambiado y no borra nada en J. Uso: powershell -File a10d_respaldo_J.ps1
$D = "D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia"
$J = "J:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia"
$rutas = @(
  "02_datos\base_v12_ampliada",
  "02_datos\scripts\ampliada_v12",
  "02_datos\bitacoras",
  "02_datos\intermedios\ampliada_v12",
  "02_datos\intermedios\wayback_heraldo_v12",
  "02_datos\intermedios\codificacion_v10\adjudicacion_clave",
  "02_datos\intermedios\codificacion_v10\adjudicacion_LOCAL",
  "02_datos\intermedios\codificacion_v10\b_crudo_LOCAL",
  "02_datos\intermedios\corpus_v10\texto_LOCAL",
  "04_analisis\v12\base_ampliada"
)
foreach ($r in $rutas) {
  if (Test-Path "$D\$r") {
    robocopy "$D\$r" "$J\$r" /E /R:1 /W:1 /NFL /NDL /NJH /NP | Out-Null
    "{0}: codigo robocopy {1}" -f $r, $LASTEXITCODE
  }
}
# sueltos de codificacion_v10 (pares_*.csv, verdad_*.csv que reescribe c07b)
robocopy "$D\02_datos\intermedios\codificacion_v10" "$J\02_datos\intermedios\codificacion_v10" *.* /R:1 /W:1 /NFL /NDL /NJH /NP | Out-Null
"codificacion_v10 (sueltos): codigo robocopy $LASTEXITCODE"
