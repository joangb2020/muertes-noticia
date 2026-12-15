# Compila los tres PDF (artículo, suplemento, informe completo) con pdflatex y bibtex.
# Uso: powershell -File compilar.ps1   (desde cualquier carpeta)
$ErrorActionPreference = 'Continue'
Set-Location $PSScriptRoot
function Invoke-Pdf($n) { pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null }
foreach ($n in 'articulo_A', 'suplemento') { Invoke-Pdf $n }
foreach ($n in 'articulo_A', 'suplemento') { bibtex $n | Out-Null; Invoke-Pdf $n }
foreach ($n in 'articulo_A', 'suplemento') { Invoke-Pdf $n }
foreach ($n in 'articulo_A', 'suplemento') { Invoke-Pdf $n }
Invoke-Pdf 'informe_completo'; bibtex 'informe_completo' | Out-Null
foreach ($k in 1..3) { Invoke-Pdf 'informe_completo' }
foreach ($n in 'articulo_A', 'suplemento', 'informe_completo') {
  $log = Get-Content "$n.log" -Raw
  $err = ([regex]::Matches($log, '(?m)^! ')).Count
  $und = ([regex]::Matches($log, 'undefined')).Count
  $over = ([regex]::Matches($log, 'Overfull')).Count
  $pag = if ($log -match 'Output written on .*\((\d+) pages') { $Matches[1] } else { '?' }
  "{0}: paginas {1}; errores {2}; indefinidas {3}; overfull {4}" -f $n, $pag, $err, $und, $over
}
