# número de bloques del SBM bipartito. Reutiliza la carga de analisis/modelos (analisis/modelos/funciones.R) y el ajuste en
# caché de analisis/modelos (cache/fit_sbm.rds, semilla 5). (a) Tabla del ICL de los modelos que exploró el paquete sbm (su exploración
# solo recorre 2 bloques de víctimas con 1 a 7 de medios). (b) Para forzar combinaciones que el paquete no exploró
# (2x2, 3x4, 4x4, 3x3, 4x6, 6x4 ...): ajuste propio de bloques latentes Bernoulli por EM clasificatorio con las celdas sin
# observar fuera de la verosimilitud, 30 arranques (semillas fijas), e ICL con la fórmula habitual
# logL_c - Q1*Q2/2 log(n obs) - (Q1-1)/2 log(I) - (Q2-1)/2 log(J). El 2x4 se ajusta también así para comparar con el
# paquete. Bondad de ajuste: 500 redes con pertenencias fijas (como analisis/modelos/02_sbm.R). Solo agregados.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages(library(sbm))
OUT <- file.path(RESULTADOS, "sensibilidad"); dir.create(OUT, showWarnings = FALSE)
d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
fit <- readRDS(file.path(CACHE0, "fit_sbm.rds"))
ic <- fit$storedModels; print(ic)
write.csv(ic, file.path(OUT, "sbm_K_icl_explorados_paquete.csv"), row.names = FALSE)
obs <- estad(ifelse(d$M, 0L, d$Y), d)
O <- !d$M; Y0 <- ifelse(O, d$Y, 0L)

cem <- function(Q1, Q2, semilla) {
  set.seed(semilla)
  zr <- sample(rep(1:Q1, length.out = I)); zc <- sample(rep(1:Q2, length.out = J))
  for (it in 1:200) {
    pi <- function(zr, zc) { n1 <- rowsum(t(rowsum(Y0, zr, reorder = TRUE)), zc, reorder = TRUE); n <- rowsum(t(rowsum(O * 1, zr, reorder = TRUE)), zc, reorder = TRUE)
      p <- t((n1 + 0.5) / (n + 1)); p }   # Q1 x Q2, suavizado leve
    if (length(unique(zr)) < Q1 || length(unique(zc)) < Q2) return(NULL)
    P <- pi(zr, zc); L1 <- log(P); L0 <- log(1 - P)
    # filas: para cada víctima y bloque, suma sobre medios observados
    Zc <- outer(zc, 1:Q2, "==") * 1
    sr <- (Y0 %*% Zc) %*% t(L1) + ((O - Y0) %*% Zc) %*% t(L0) + matrix(log(tabulate(zr, Q1) / I), I, Q1, byrow = TRUE)
    zr2 <- max.col(sr, ties.method = "first")
    if (length(unique(zr2)) < Q1) return(NULL)
    P <- pi(zr2, zc); L1 <- log(P); L0 <- log(1 - P); Zr <- outer(zr2, 1:Q1, "==") * 1
    sc <- (t(Y0) %*% Zr) %*% L1 + (t(O - Y0) %*% Zr) %*% L0 + matrix(log(tabulate(zc, Q2) / J), J, Q2, byrow = TRUE)
    zc2 <- max.col(sc, ties.method = "first")
    if (length(unique(zc2)) < Q2) return(NULL)
    if (all(zr2 == zr) && all(zc2 == zc)) break
    zr <- zr2; zc <- zc2
  }
  n1 <- rowsum(t(rowsum(Y0, zr, reorder = TRUE)), zc, reorder = TRUE); n <- rowsum(t(rowsum(O * 1, zr, reorder = TRUE)), zc, reorder = TRUE)
  P <- t(n1 / n); P[!is.finite(P)] <- 0; Pc <- pmin(pmax(P, 1e-12), 1 - 1e-12)
  ll <- sum(t(n1) * log(Pc) + t(n - n1) * log(1 - Pc))
  llc <- ll + sum(tabulate(zr, Q1) * log(tabulate(zr, Q1) / I)) + sum(tabulate(zc, Q2) * log(tabulate(zc, Q2) / J))
  icl <- llc - Q1 * Q2 / 2 * log(sum(O)) - (Q1 - 1) / 2 * log(I) - (Q2 - 1) / 2 * log(J)
  list(zr = zr, zc = zc, P = P, ll = ll, icl = icl)
}
mejor_cem <- function(Q1, Q2, R = 30) {
  best <- NULL
  for (r in 1:R) { f <- cem(Q1, Q2, 1000 * Q1 + 10 * Q2 + r); if (!is.null(f) && (is.null(best) || f$icl > best$icl)) best <- f }
  best
}
combos <- list(c(1, 1), c(2, 2), c(2, 3), c(2, 4), c(2, 5), c(3, 3), c(3, 4), c(3, 5), c(4, 4), c(4, 5), c(5, 4), c(5, 5), c(6, 4), c(6, 6), c(8, 6))
filas <- list(); fits <- list()
for (o in combos) {
  f <- mejor_cem(o[1], o[2]); if (is.null(f)) { cat("sin ajuste", o, "\n"); next }
  fits[[paste(o, collapse = "x")]] <- f
  filas[[length(filas) + 1]] <- data.frame(bloques = paste(o, collapse = "x"), Q_victimas = o[1], Q_medios = o[2], ICL_propio = round(f$icl, 1),
                                           logverosimilitud = round(f$ll, 1), tam_bloques_victimas = paste(sort(tabulate(f$zr, o[1]), TRUE), collapse = "-"))
  cat(paste(o, collapse = "x"), "ICL", round(f$icl, 1), "\n")
}
tic <- do.call(rbind, filas); write.csv(tic, file.path(OUT, "sbm_K_icl_ajuste_propio.csv"), row.names = FALSE); print(tic)
saveRDS(fits, file.path(OUT, "sbm_K_fits_propios.rds"))
mejor_mas <- tic$bloques[tic$Q_victimas * tic$Q_medios > 8][which.max(tic$ICL_propio[tic$Q_victimas * tic$Q_medios > 8])]
objetivo <- unique(c("2x2", "2x4", "3x4", "4x4", mejor_mas, "6x6", "8x6"))
g <- list()
# el 2x4 del paquete (referencia de analisis/modelos)
cl <- fit$memberships
g[["2x4 paquete"]] <- fit$connectParam$mean[cl$victima, cl$medio]
for (k in objetivo) g[[paste(k, "propio")]] <- fits[[k]]$P[fits[[k]]$zr, fits[[k]]$zc]
filas <- list()
for (nm in names(g)) {
  S <- gof_desde_P(array(g[[nm]], c(I, J, B)), d, 7); pv <- valores_p(S, obs); mu <- colMeans(S)
  fila <- data.frame(modelo = nm, ICL = if (grepl("paquete", nm)) fit$ICL else tic$ICL_propio[tic$bloques == sub(" propio", "", nm)])
  for (s in c("sin_nota", "seis_o_mas", "sd_victimas", "nodf_proy", "suma_z2", "pares_extremos", "coincidencia_hecho")) {
    fila[[paste0(s, "_obs")]] <- round(obs[s], 3); fila[[paste0(s, "_sim")]] <- round(mu[s], 3); fila[[paste0(s, "_p")]] <- round(pv[s], 3) }
  fila$pasan_de_6 <- sum(pv[c("sin_nota", "seis_o_mas", "sd_victimas", "nodf_proy", "suma_z2", "pares_extremos")] >= 0.05)
  filas[[length(filas) + 1]] <- fila; cat(nm, "listo\n")
}
res <- do.call(rbind, filas)
write.csv(res, file.path(OUT, "sbm_gof_por_K.csv"), row.names = FALSE)
print(res[, c("modelo", "ICL", "sin_nota_sim", "sin_nota_p", "seis_o_mas_sim", "seis_o_mas_p", "nodf_proy_sim", "nodf_proy_p", "suma_z2_sim", "suma_z2_p", "pares_extremos_p", "pasan_de_6")])
