# Sensibilidad de LCMCR a la previa de concentración del proceso de Dirichlet (gamma(a, b) sobre alfa) y a K.
# Núcleo (once medios, tratamiento i, verdad 64) y marco de ocho medios con los cuatro años (tratamiento i).
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_comun.R")
M <- lee_matriz(); Y0 <- M; Y0[is.na(Y0)] <- 0
M8 <- as.matrix(read.csv(file.path(DAT, "marco8", "matriz_marco8.csv"), row.names = 1, check.names = FALSE, na.strings = "NA"))
Y8 <- M8; Y8[is.na(Y8)] <- 0
datos <- list(nucleo = list(Y = Y0, verdad = 64), marco8_cuatro_anios = list(Y = Y8, verdad = sum(rowSums(Y8) == 0)))
previas <- list(c(0.25, 0.25), c(1, 1), c(1, 10), c(1, 0.1), c(10, 1))
out <- list()
for (dn in names(datos)) for (pv in previas) for (K in c(10, 30)) for (s in 1:2) {
  N <- f0_lcmcr(datos[[dn]]$Y, semilla = 7000 + s + 10 * K, K = K, burnin = 30000, muestras = 4000, adelg = 25,
                todo = TRUE, a_alpha = pv[1], b_alpha = pv[2])
  out[[length(out) + 1]] <- data.frame(datos = dn, a_alpha = pv[1], b_alpha = pv[2], media_previa_alfa = pv[1] / pv[2],
    K = K, semilla = s, mediana = median(N), lo = quantile(N, .025), hi = quantile(N, .975),
    verdad = datos[[dn]]$verdad)
  cat(dn, pv, K, s, median(N), "\n")
}
D <- do.call(rbind, out); rownames(D) <- NULL
write.csv(D, file.path(RES, "lcmcr_previas.csv"), row.names = FALSE)
print(D, digits = 3)
writeLines(format(Sys.time()), file.path(CAP, "registros", "r11b_terminado.txt"))
