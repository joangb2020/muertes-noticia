# Compila informe_15.pdf (pdflatex, bibtex, tres pasadas más) y resume el log.
$ErrorActionPreference = 'Continue'
Set-Location $PSScriptRoot
$n = 'informe_15'
pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
bibtex $n | Out-Null
pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
pdflatex -interaction=nonstopmode -halt-on-error "$n.tex" | Out-Null
$log = Get-Content "$n.log" -Raw
$err = ([regex]::Matches($log, '(?m)^! ')).Count
$und = ([regex]::Matches($log, 'undefined')).Count
$over = ([regex]::Matches($log, 'Overfull')).Count
$pag = if ($log -match 'Output written on .*\((\d+) pages') { $Matches[1] } else { '?' }
"{0}: paginas {1}; errores {2}; indefinidas {3}; overfull {4}" -f $n, $pag, $err, $und, $over
