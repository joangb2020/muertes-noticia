# Paso 8 de E14: sensibilidad al enlace. Se quitan (pasan a cero) las celdas con nota menos seguras:
# las decididas por el adjudicador (desacuerdo entre los dos codificadores) y las halladas por el archivo de Internet.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_bateria.R")
M <- lee_matriz(); Y0 <- M; Y0[is.na(Y0)] <- 0
V <- as.matrix(read.csv(file.path(DAT, "via_celdas.csv"), row.names = 1, check.names = FALSE, colClasses = "character"))
V <- V[rownames(M), colnames(M)]
stopifnot(all((Y0 == 1) == (!is.na(V) & V != "")))
adj <- !is.na(V) & grepl("adjudicado", V)
wb <- !is.na(V) & V == "wayback"
variantes <- list(base = Y0 * 0 == 1, sin_adjudicadas = adj, sin_wayback = wb, sin_ambas = adj | wb)
out <- list(); sem <- 80
for (nm in names(variantes)) {
  Y <- Y0; Y[variantes[[nm]]] <- 0
  r <- bateria(Y, ic = FALSE, semilla = sem); sem <- sem + 1
  r$variante <- nm; r$celdas_quitadas <- sum(variantes[[nm]])
  r$n_capturadas <- sum(rowSums(Y) > 0); r$verdad <- sum(rowSums(Y) == 0)
  out[[nm]] <- r
}
D <- do.call(rbind, out); rownames(D) <- NULL
D$error_N <- D$f0 - D$verdad
write.csv(D, file.path(RES, "p8_enlace_LOCAL.csv"), row.names = FALSE)
print(D[, c("variante", "id", "f0", "verdad", "error_N")], digits = 3)
print(unique(D[, c("variante", "celdas_quitadas", "n_capturadas", "verdad")]))
writeLines(format(Sys.time()), file.path(CAP, "registros", "r08_terminado.txt"))
