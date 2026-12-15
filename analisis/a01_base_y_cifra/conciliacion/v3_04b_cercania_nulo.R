# v3_04b_cercania_nulo.R: V3, punto 4 (parte 2). Para cada escenario de error de v3_04a_escenarios.py (matriz del
# núcleo, máscara simétrica de El Heraldo, la principal):
#   - cercanía regional: aristas de El Heraldo y Vanguardia hacia su región (unidad del artículo) y razón de odds del logit
#     condicional exacto por víctima con efectos de medio (mismas funciones que F9/03_cercania.R, copiadas aquí);
#   - contrastes del nulo de márgenes fijos: cercanía (conteo de aristas hacia su región), homofilia por hecho y por región
#     sobre la red con víctima como nodo; curveball restringido a celdas observadas, una cadena por año (c04_paso de
#     comun.R), 3 000 pasos de calentamiento y 30 entre réplicas, 2 000 redes por escenario (basta para el rango; el
#     artículo usa 20 000). Valor p bilateral de Monte Carlo (p_mc de comun.R) y z.
# Lee v3_escenarios_celdas_LOCAL.csv; escribe v3_04b_cercania_nulo.csv (solo agregados).
# Uso: Rscript v3_04b_cercania_nulo.R [B=2000]
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
AQUI <- "<raiz_de_trabajo>/<carpeta_de_estudios>/verificaciones/conciliacion"
a <- commandArgs(TRUE); Bn <- if (length(a)) as.integer(a[1]) else 2000L
QUEMADO <- 3000; ENTRE <- 30
d <- carga_nucleo(); V <- d$V
W <- read.csv(file.path(AQUI, "v3_escenarios_celdas_LOCAL.csv"), colClasses = "character", encoding = "UTF-8")
escs <- setdiff(names(W), c("id_victima", "medio"))
R_reg <- sapply(MEDIOS11, function(m) if (m %in% names(SEDE_REGION)) V$region == SEDE_REGION[[m]] else rep(FALSE, nrow(V)))
storage.mode(R_reg) <- "double"
en_region <- t(R_reg)

# ---------------------------------------------------------------- logit condicional exacto (copia de 03_cercania.R)
prepara <- function(Y, R_list) {
  y <- t(Y); O <- !is.na(y); y[!O] <- 0
  k <- rowSums(y * O); n <- rowSums(O); inf <- k > 0 & k < n
  med <- MEDIOS11[colSums(O[inf, , drop = FALSE]) > 0]; ref <- med[1]
  X <- list(); for (nm in names(R_list)) X[[nm]] <- R_list[[nm]]
  for (m in setdiff(med, ref)) { Z <- matrix(0, nrow(y), 11, dimnames = list(NULL, MEDIOS11)); Z[, m] <- 1; X[[paste0("g_", m)]] <- Z }
  list(y = y[inf, , drop = FALSE], O = O[inf, , drop = FALSE], k = k[inf], X = lapply(X, function(Z) Z[inf, , drop = FALSE]))
}
loglik <- function(b, D) {
  eta <- 0; for (p in seq_along(D$X)) eta <- eta + b[p] * D$X[[p]]
  y <- D$y; O <- D$O; k <- D$k
  W <- exp(eta) * O; K <- max(k); E <- matrix(0, nrow(W), K + 1); E[, 1] <- 1
  for (j in seq_len(ncol(W))) { w <- W[, j]; if (!any(w > 0)) next
    for (kk in min(j, K):1) E[, kk + 1] <- E[, kk + 1] + w * E[, kk] }
  sum(rowSums(y * eta * O)) - sum(log(E[cbind(seq_along(k), k + 1)]))
}
ajusta <- function(D) {
  o <- optim(rep(0, length(D$X)), function(b) -loglik(b, D), method = "BFGS", control = list(maxit = 500, reltol = 1e-12))
  H <- optimHess(o$par, function(b) -loglik(b, D)); se <- sqrt(diag(solve(H)))
  list(b = o$par[1], se = se[1], conv = o$convergence, n = nrow(D$y), celdas = sum(D$O))
}

res <- list()
for (ie in seq_along(escs)) {
  e <- escs[ie]; t0 <- Sys.time()
  cod <- matrix(NA_character_, 11, nrow(V), dimnames = list(MEDIOS11, V$id_victima))
  cod[cbind(match(W$medio, MEDIOS11), match(W$id_victima, V$id_victima))] <- W[[e]]
  stopifnot(!anyNA(cod))
  Y <- matrix(NA_real_, 11, nrow(V), dimnames = dimnames(cod)); Y[cod == "1"] <- 1; Y[startsWith(cod, "0")] <- 0
  Y <- mascara_simetrica(Y, V)
  # unidad
  u <- !is.na(Y) & Y == 1
  ar <- sum(u[c("heraldo", "vanguardia"), ]); ar_reg <- sum(u[c("heraldo", "vanguardia"), ] & en_region[c("heraldo", "vanguardia"), ] == 1)
  f <- ajusta(prepara(Y, list(misma_region = R_reg)))
  # nulo
  set.seed(20261212 + ie)
  partes <- list(v1 = Y[, V$anio == 2024, drop = FALSE], v2 = Y[, V$anio == 2025, drop = FALSE])
  O <- lapply(partes, function(P) !is.na(P)); X0 <- lapply(partes, c04_z0); X <- X0
  atr <- list(hecho = V$id_hecho, region = V$region)
  eqs <- lapply(atr, function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] })
  est <- function(X) { Xv <- cbind(X$v1, X$v2); c(cercania = sum(Xv * en_region), homof_rapida(Xv, eqs)) }
  obs <- est(X0)
  for (s in seq_len(QUEMADO)) for (p in names(X)) X[[p]] <- c04_paso(X[[p]], O[[p]])
  sim <- matrix(NA_real_, Bn, length(obs), dimnames = list(NULL, names(obs)))
  for (b in seq_len(Bn)) { for (s in seq_len(ENTRE)) for (p in names(X)) X[[p]] <- c04_paso(X[[p]], O[[p]]); sim[b, ] <- est(X) }
  ok <- all(vapply(names(X), function(p) all(rowSums(X[[p]]) == rowSums(X0[[p]])) && all(colSums(X[[p]]) == colSums(X0[[p]])) && all(X[[p]][!O[[p]]] == 0), TRUE))
  stopifnot(ok)
  fila <- data.frame(escenario = e, aristas_HV = ar, aristas_HV_en_su_region = ar_reg, pct_en_su_region = round(100 * ar_reg / ar, 1),
                     OR_cercania = round(exp(f$b), 2), OR_li_wald = round(exp(f$b - 1.96 * f$se), 2), OR_ls_wald = round(exp(f$b + 1.96 * f$se), 2),
                     victimas_informativas = f$n, convergencia = f$conv, redes = Bn)
  for (st in names(obs)) {
    fila[[paste0(st, "_obs")]] <- round(obs[[st]], 4); fila[[paste0(st, "_nulo")]] <- round(mean(sim[, st]), 4)
    fila[[paste0(st, "_z")]] <- round((obs[[st]] - mean(sim[, st])) / sd(sim[, st]), 2); fila[[paste0(st, "_p")]] <- signif(p_mc(sim[, st], obs[[st]], 2), 3)
  }
  res[[ie]] <- fila
  cat(e, "listo en", round(as.numeric(Sys.time() - t0, units = "secs")), "s\n"); flush.console()
}
T <- do.call(rbind, res)
write.csv(T, file.path(AQUI, "v3_04b_cercania_nulo.csv"), row.names = FALSE, fileEncoding = "UTF-8")
op <- options(width = 300); print(T, row.names = FALSE)
