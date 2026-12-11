# Compila los tres PDF con pdflatex y bibtex. Uso: powershell -File compilar.ps1
Set-Location $PSScriptRoot
foreach ($n in 'articulo_A', 'suplemento', 'informe_completo') {
  pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
  bibtex $n | Out-Null
  pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
  pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
  $log = Get-Content "$n.log" -Raw
  $pag = if ($log -match 'Output written on .*\((\d+) pages') { $Matches[1] } else { '?' }
  "{0}: paginas {1}; errores {2}; indefinidas {3}" -f $n, $pag, ([regex]::Matches($log, '(?m)^! ')).Count, ([regex]::Matches($log, 'undefined')).Count
}
pdflatex -interaction=nonstopmode -halt-on-error "articulo_A.tex" | Out-Null
pdflatex -interaction=nonstopmode -halt-on-error "articulo_A.tex" | Out-Null
