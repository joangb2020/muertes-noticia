# m10_cercania.R: cercanía regional de los dos diarios regionales con sede (El Heraldo, Caribe; Vanguardia, Nororiente) en
# la red de masacres, con el modelo de F9 (03_cercania.R): logit condicional por masacre (se condiciona en el número de
# notas de cada masacre entre sus celdas observadas, lo que elimina el efecto de la masacre), efectos fijos de medio y un
# término r = 1 si el medio es un regional con sede y la masacre es de su región. Verosimilitud condicional exacta por la
# recursión de polinomios simétricos (funciones copiadas de F9), comprobada contra survival::clogit exacto. Intervalos de
# Wald y por remuestreo de masacres (1 000 réplicas, semilla 20261212). Unidad descriptiva: aristas.
# Uso: Rscript m10_cercania.R   Salidas: tablas/m10_cercania_unidad.csv, tablas/m10_cercania_modelos.csv, salidas/m10_cercania.txt
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
suppressMessages(library(survival)); NBOOT <- if (length(commandArgs(TRUE))) as.integer(commandArgs(TRUE)[1]) else 0
F14 <- file.path(MN, "<carpeta_de_estudios>/masacres")
C <- read.csv(file.path(F14, "datos_LOCAL/base_celdas_masacres_LOCAL.csv"), stringsAsFactors = FALSE)
A0 <- read.csv(file.path(F14, "datos_LOCAL/masacres_atributos_LOCAL.csv"), stringsAsFactors = FALSE, encoding = "UTF-8")
sink(file.path(F14, "datos_LOCAL/salidas_LOCAL/m10_cercania.txt"), split = TRUE)

matriz <- function(anios, ycol) {
  A <- A0[A0$anio %in% anios, ]; A <- A[order(A$anio, A$id_masacre), ]; Cc <- C[C$anio %in% anios, ]
  Y <- matrix(NA_real_, 11, nrow(A), dimnames = list(MEDIOS11, A$id_masacre))
  Y[cbind(match(Cc$medio, MEDIOS11), match(Cc$id_masacre, A$id_masacre))] <- Cc[[ycol]]
  R <- sapply(MEDIOS11, function(m) if (m %in% names(SEDE_REGION)) as.numeric(A$region == SEDE_REGION[[m]]) else rep(0, nrow(A)))
  list(A = A, Y = Y, R = R)
}
unidad <- function(M, nombre) {
  y <- t(M$Y); u <- !is.na(y) & y == 1; reg <- M$R == 1; h <- u[, "heraldo"]; v <- u[, "vanguardia"]
  en <- sum(h & reg[, "heraldo"]) + sum(v & reg[, "vanguardia"])
  data.frame(red = nombre, aristas_heraldo = sum(h), aristas_vanguardia = sum(v), aristas_en_su_region = en,
             pct_aristas_en_su_region = en / (sum(h) + sum(v)), masacres_caribe = sum(reg[, "heraldo"]), masacres_nororiente = sum(reg[, "vanguardia"]),
             pct_masacres_de_su_region = (sum(reg[, "heraldo"] & !is.na(y[, "heraldo"])) + sum(reg[, "vanguardia"] & !is.na(y[, "vanguardia"]))) /
               (sum(!is.na(y[, "heraldo"])) + sum(!is.na(y[, "vanguardia"]))))
}
prepara <- function(M, fuera = character(0)) {
  y <- t(M$Y); O <- !is.na(y); y[!O] <- 0; if (length(fuera)) O[, fuera] <- FALSE
  k <- rowSums(y * O); n <- rowSums(O); inf <- k > 0 & k < n
  med <- MEDIOS11[colSums(O[inf, , drop = FALSE]) > 0]; ref <- med[1]
  X <- list(misma_region = M$R)
  for (m in setdiff(med, ref)) { Z <- matrix(0, nrow(y), 11, dimnames = list(NULL, MEDIOS11)); Z[, m] <- 1; X[[paste0("g_", m)]] <- Z }
  list(y = y[inf, , drop = FALSE], O = O[inf, , drop = FALSE], k = k[inf], X = lapply(X, function(Z) Z[inf, , drop = FALSE]),
       hecho = M$A$id_masacre[inf])
}
loglik <- function(b, D, idx = seq_len(nrow(D$y))) {
  eta <- 0; for (p in seq_along(D$X)) eta <- eta + b[p] * D$X[[p]][idx, , drop = FALSE]
  y <- D$y[idx, , drop = FALSE]; O <- D$O[idx, , drop = FALSE]; k <- D$k[idx]
  W <- exp(eta) * O; K <- max(k); E <- matrix(0, nrow(W), K + 1); E[, 1] <- 1
  for (j in seq_len(ncol(W))) { w <- W[, j]; if (!any(w > 0)) next
    for (kk in min(j, K):1) E[, kk + 1] <- E[, kk + 1] + w * E[, kk] }
  sum(rowSums(y * eta * O)) - sum(log(E[cbind(seq_along(k), k + 1)]))
}
ajusta <- function(D, idx = seq_len(nrow(D$y)), inicio = NULL, hess = TRUE) {
  p <- length(D$X); b0 <- if (is.null(inicio)) rep(0, p) else inicio
  o <- optim(b0, function(b) -loglik(b, D, idx), method = "BFGS", control = list(maxit = 500, reltol = 1e-12))
  H <- if (hess) optimHess(o$par, function(b) -loglik(b, D, idx)) else NULL
  se <- if (hess) sqrt(diag(solve(H))) else rep(NA_real_, p)
  list(b = setNames(o$par, names(D$X)), se = setNames(se, names(D$X)), ll = -o$value, conv = o$convergence)
}
fila <- function(nombre, D, boot = 0, semilla = 20261212) {
  f <- ajusta(D); b <- f$b[["misma_region"]]; se <- f$se[["misma_region"]]
  out <- data.frame(especificacion = nombre, OR = exp(b), li_wald = exp(b - 1.96 * se), ls_wald = exp(b + 1.96 * se), p_wald = 2 * pnorm(-abs(b / se)),
                    masacres_informativas = nrow(D$y), celdas = sum(D$O), celdas_r1 = sum(D$X$misma_region * D$O),
                    unos_r1 = sum(D$X$misma_region * D$O * D$y), li_boot = NA_real_, ls_boot = NA_real_, R_boot = boot)
  if (boot > 0) { set.seed(semilla); n <- nrow(D$y)
    bb <- replicate(boot, tryCatch(ajusta(D, sample.int(n, n, TRUE), inicio = f$b, hess = FALSE)$b[["misma_region"]], error = function(e) NA_real_))
    out$li_boot <- exp(quantile(bb, .025, na.rm = TRUE)); out$ls_boot <- exp(quantile(bb, .975, na.rm = TRUE)) }
  out
}
U <- list(); res <- list()
for (red in c("n24", "n4")) for (msc in c("simetrica", "actual")) {
  anios <- if (red == "n24") c(2024, 2025) else 2022:2025
  M <- matriz(anios, if (msc == "simetrica") "y_sim" else "y_act"); nm <- paste(red, msc)
  U[[nm]] <- unidad(M, nm)
  D <- prepara(M)
  res[[length(res) + 1]] <- cbind(red = red, mascara = msc, fila("principal: región, efectos de medio", D, boot = if (msc == "simetrica") NBOOT else 0))
  dd <- data.frame(v = rep(seq_len(nrow(D$y)), 11), medio = rep(colnames(D$y), each = nrow(D$y)), y = c(D$y), o = c(D$O), r = c(D$X$misma_region))
  dd <- dd[dd$o, ]; ce <- clogit(y ~ r + factor(medio) + strata(v), data = dd, method = "exact")
  cat(nm, ": OR propio", round(exp(ajusta(D)$b[["misma_region"]]), 4), " OR clogit exacto", round(exp(coef(ce)[["r"]]), 4), "\n")
  if (msc == "simetrica") for (m in MEDIOS11) res[[length(res) + 1]] <- cbind(red = red, mascara = msc, fila(paste("sin", m), prepara(M, fuera = m)))
}
UU <- do.call(rbind, U); TT <- do.call(rbind, res)
print(UU, row.names = FALSE); op <- options(width = 250); print(format(TT, digits = 3), row.names = FALSE)
write.csv(UU, file.path(F14, "tablas/m10_cercania_unidad.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(TT, file.path(F14, "datos_LOCAL/salidas_LOCAL/m10_cercania_modelos_LOCAL.csv"), row.names = FALSE, fileEncoding = "UTF-8")
TP <- TT; TP$unos_r1 <- NULL; TP$celdas_r1 <- NULL
write.csv(TP, file.path(F14, "tablas/m10_cercania_modelos.csv"), row.names = FALSE, fileEncoding = "UTF-8")
# ---------------------------------------------------------------- segunda vuelta: perfil, Firth y descriptivo
# Intervalo por verosimilitud perfilada (el de Wald no sirve cerca de la separación) y estimación puntual con la penalización
# de Firth sobre la verosimilitud condicional (determinante de la información numérica). Descriptivo, sumando los dos
# regionales: proporción de celdas observadas con nota en las masacres de su región y fuera de ella, y la de los demás medios
# en esas mismas masacres (solo proporciones y totales de 5 o más: ninguna casilla de 1 a 4).
penal <- function(b, D) { H <- optimHess(b, function(x) -loglik(x, D)); d <- determinant(H, logarithm = TRUE); if (d$sign <= 0) return(-Inf); 0.5 * d$modulus[1] }
ajusta2 <- function(D, fijo = NA, firth = FALSE, inicio = NULL) {
  p <- length(D$X); b0 <- if (is.null(inicio)) rep(0, p) else inicio
  f <- function(bb) { b <- if (is.na(fijo)) bb else c(fijo, bb); -(loglik(b, D) + if (firth) penal(b, D) else 0) }
  st <- if (is.na(fijo)) b0 else b0[-1]
  o <- optim(st, f, method = "BFGS", control = list(maxit = 300, reltol = 1e-10))
  list(par = if (is.na(fijo)) o$par else c(fijo, o$par), ll = -o$value)
}
perfil <- function(D, rango = c(-1, 8)) {
  m <- ajusta2(D); b1 <- m$par[1]
  dev <- function(b) 2 * (m$ll - ajusta2(D, fijo = b, inicio = m$par)$ll) - qchisq(.95, 1)
  lo <- tryCatch(uniroot(dev, c(rango[1], b1))$root, error = function(e) NA)
  hi <- tryCatch(uniroot(dev, c(b1, rango[2]))$root, error = function(e) NA)
  c(OR = exp(b1), lo = exp(lo), hi = if (is.na(hi)) Inf else exp(hi))
}
PF <- list(); DE <- list()
for (red in c("n24", "n4")) {
  anios <- if (red == "n24") c(2024, 2025) else 2022:2025
  M <- matriz(anios, "y_sim"); D <- prepara(M)
  pr <- perfil(D); fi <- exp(ajusta2(D, firth = TRUE, inicio = ajusta2(D)$par)$par[1])
  PF[[red]] <- data.frame(red = red, OR = pr[["OR"]], perfil_lo = pr[["lo"]], perfil_hi = pr[["hi"]], firth = fi)
  y <- t(M$Y); R <- M$R; reg <- names(SEDE_REGION); otros <- setdiff(MEDIOS11, reg)
  en <- R[, reg] == 1; ob <- !is.na(y[, reg]); u <- ob & !is.na(y[, reg]) & y[, reg] == 1
  ms <- rowSums(en) > 0       # masacres de la región de algún regional
  DE[[red]] <- data.frame(red = red, regionales_celdas_su_region = sum(en & ob), regionales_pct_su_region = 100 * sum(en & u) / sum(en & ob),
                          regionales_celdas_fuera = sum(!en & ob), regionales_pct_fuera = 100 * sum(!en & u) / sum(!en & ob),
                          otros_pct_masacres_de_esas_regiones = 100 * mean(y[ms, otros] == 1, na.rm = TRUE),
                          otros_pct_masacres_de_fuera = 100 * mean(y[!ms, otros] == 1, na.rm = TRUE))
}
PF <- do.call(rbind, PF); DE <- do.call(rbind, DE); print(PF); print(DE)
write.csv(PF, file.path(F14, "tablas/m10_cercania_perfil.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(DE, file.path(F14, "tablas/m10_cercania_descriptivo.csv"), row.names = FALSE, fileEncoding = "UTF-8")

sink()
