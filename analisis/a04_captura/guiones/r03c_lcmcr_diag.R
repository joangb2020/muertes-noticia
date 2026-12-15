# Diagnóstico de LCMCR (tratamiento i): semillas, K y largo de cadena; y una versión sin las dos listas de menos de cinco capturas.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_comun.R")
M <- lee_matriz(); Y0 <- M; Y0[is.na(Y0)] <- 0
Yc <- Y0[rowSums(Y0) > 0, ]
out <- list()
for (K in c(2, 5, 10, 20)) for (s in 1:3) {
  N <- f0_lcmcr(Yc, semilla = 100 * K + s, K = K, burnin = 50000, muestras = 5000, adelg = 50, todo = TRUE)
  out[[length(out) + 1]] <- data.frame(variante = "once listas", K = K, semilla = s, mediana = median(N),
    lo = quantile(N, .025), hi = quantile(N, .975), media_primera_mitad = mean(N[1:2500]), media_segunda_mitad = mean(N[2501:5000]))
  cat(K, s, median(N), "\n")
}
pocas <- colSums(Yc) < 5
Y9 <- Yc[, !pocas]; Y9 <- Y9[rowSums(Y9) > 0, ]
for (s in 1:3) {
  N <- f0_lcmcr(Y9, semilla = 900 + s, K = 10, burnin = 50000, muestras = 5000, adelg = 50, todo = TRUE)
  out[[length(out) + 1]] <- data.frame(variante = "sin las dos listas pequeñas", K = 10, semilla = s, mediana = median(N),
    lo = quantile(N, .025), hi = quantile(N, .975), media_primera_mitad = mean(N[1:2500]), media_segunda_mitad = mean(N[2501:5000]))
}
D <- do.call(rbind, out); rownames(D) <- NULL
write.csv(D, file.path(RES, "p3_lcmcr_diagnostico.csv"), row.names = FALSE)
print(D, digits = 3)
writeLines(format(Sys.time()), file.path(CAP, "registros", "r03c_terminado.txt"))
