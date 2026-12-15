# M6 espacio latente bipartito con estimador propio (máximo a posteriori con previas normales, gradiente analítico),
# porque latentnet no terminó un ajuste en el tiempo disponible. logit p_ij = b + a_i + c_j - ||z_i - w_j||, con
# a_i ~ N(0, 1), z_i y w_j ~ N(0, 2^2 I), c_j ~ N(0, 3^2). d = 1 y d = 2. Celdas sin observar fuera de la verosimilitud.
# Incertidumbre de las posiciones de los medios: remuestreo de hechos (100 réplicas), alineadas por Procrustes.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
args <- commandArgs(TRUE); modo <- if (length(args)) args[1] else "ajuste"
desarma <- function(th, n, D) list(b = th[1], a = th[1 + 1:n], c = th[1 + n + 1:J],
                                   z = matrix(th[1 + n + J + 1:(n * D)], n, D), w = matrix(th[1 + n + J + n * D + 1:(J * D)], J, D))
ajusta_lat <- function(Y, D, ini = NULL, sa = 1, sz = 2, sc = 3) {
  n <- nrow(Y); O <- !is.na(Y); Y0 <- ifelse(O, Y, 0)
  if (is.null(ini)) { set.seed(D); ini <- c(-1, rep(0, n), rep(0, J), rnorm(n * D, 0, 0.5), rnorm(J * D, 0, 0.5)) }
  fn <- function(th) {
    p <- desarma(th, n, D); dz <- sqrt(pmax(outer(rowSums(p$z^2), rowSums(p$w^2), "+") - 2 * p$z %*% t(p$w), 1e-10))
    eta <- p$b + outer(p$a, p$c, "+") - dz
    ll <- sum((Y0 * eta - log1p(exp(eta)))[O])
    -(ll - sum(p$a^2) / (2 * sa^2) - sum(p$z^2, p$w^2) / (2 * sz^2) - sum(p$c^2) / (2 * sc^2) - p$b^2 / 200)
  }
  gr <- function(th) {
    p <- desarma(th, n, D); dz <- sqrt(pmax(outer(rowSums(p$z^2), rowSums(p$w^2), "+") - 2 * p$z %*% t(p$w), 1e-10))
    eta <- p$b + outer(p$a, p$c, "+") - dz
    R <- (Y0 - plogis(eta)) * O; Q <- R / dz
    gz <- -(p$z * rowSums(Q) - Q %*% p$w); gw <- (t(Q) %*% p$z - p$w * colSums(Q))
    -c(sum(R) - p$b / 100, rowSums(R) - p$a / sa^2, colSums(R) - p$c / sc^2, as.vector(gz - p$z / sz^2), as.vector(gw - p$w / sz^2))
  }
  o <- optim(ini, fn, gr, method = "L-BFGS-B", control = list(maxit = 3000))
  c(list(par = o$par, valor = o$value, conv = o$convergence, D = D, n = n), desarma(o$par, n, D))
}
P_de <- function(f) {
  dz <- sqrt(pmax(outer(rowSums(f$z^2), rowSums(f$w^2), "+") - 2 * f$z %*% t(f$w), 1e-10))
  plogis(f$b + outer(f$a, f$c, "+") - dz)
}
procrustes <- function(X, R) { Xc <- scale(X, scale = FALSE); Rc <- scale(R, scale = FALSE); s <- svd(t(Rc) %*% Xc)
  Xc %*% (s$v %*% t(s$u)) + matrix(colMeans(R), nrow(X), ncol(X), byrow = TRUE) }
if (modo == "ajuste") {
  fits <- list(); obs <- estad(ifelse(d$M, 0L, d$Y), d); sims <- list()
  for (D in 1:2) {
    f <- ajusta_lat(d$Y, D); f2 <- ajusta_lat(d$Y, D, ini = { set.seed(100 + D); c(-1, rep(0, I + J), rnorm((I + J) * D, 0, 0.5)) })
    cat("d =", D, "valor", round(f$valor, 2), "otro arranque", round(f2$valor, 2), "conv", f$conv, f2$conv, "\n")
    if (f2$valor < f$valor) f <- f2
    fits[[D]] <- f
    P <- P_de(f); ll <- sum((d$Y * log(P) + (1 - d$Y) * log(1 - P))[!d$M]); k <- 1 + I + J + (I + J) * D
    cat("logverosimilitud", round(ll, 1), "parámetros", k, "\n")
    # condicional: posiciones y sociabilidades estimadas; marginal: víctimas nuevas remuestreando (a_i, z_i) ajustados
    set.seed(7); sims[[paste0("M6p d", D, " condicional")]] <- gof_desde_P(array(P, c(I, J, B)), d, 7)
    Pm <- array(NA_real_, c(I, J, B))
    for (b in 1:B) { ix <- sample(I, I, TRUE); g <- f; g$a <- f$a[ix]; g$z <- f$z[ix, , drop = FALSE]; Pm[, , b] <- P_de(g) }
    sims[[paste0("M6p d", D)]] <- gof_desde_P(Pm, d, 7)
    for (m in paste0("M6p d", D, c("", " condicional"))) { cat(m, "\n"); print(round(rbind(media = colMeans(sims[[m]]), p = valores_p(sims[[m]], obs)), 3)) }
  }
  saveRDS(fits, file.path(CACHE, "fit_lat_propio.rds"))
  saveRDS(list(obs = obs, sims = sims), file.path(CACHE, "gof_lat_propio.rds"))
  if (Sys.getenv("MOD_SOLO_GOF") == "si") quit(save = "no")
  # remuestreo de hechos para las posiciones de los medios (d = 2)
  f <- fits[[2]]; hs <- unique(d$X$hecho); set.seed(123); W <- array(NA, c(100, J, 2)); Cj <- matrix(NA, 100, J)
  for (r in 1:100) {
    hb <- sample(hs, length(hs), TRUE); ix <- unlist(lapply(hb, function(h) which(d$X$hecho == h)))
    ini <- c(f$b, f$a[ix], f$c, as.vector(f$z[ix, ]), as.vector(f$w))
    fr <- ajusta_lat(d$Y[ix, ], 2, ini = ini)
    W[r, , ] <- procrustes(fr$w, f$w); Cj[r, ] <- fr$c
  }
  saveRDS(list(W = W, C = Cj, w = f$w, c = f$c, medios = d$medios), file.path(CACHE, "posiciones_medios_propio.rds"))
  dcen <- sapply(1:J, function(j) sqrt((W[, j, 1] - rowMeans(W[, -j, 1]))^2 + (W[, j, 2] - rowMeans(W[, -j, 2]))^2))
  d0 <- sapply(1:J, function(j) sqrt((f$w[j, 1] - mean(f$w[-j, 1]))^2 + (f$w[j, 2] - mean(f$w[-j, 2]))^2))
  pos <- data.frame(medio = d$medios, tipo = d$tipo, w1 = f$w[, 1], w1_lo = apply(W[, , 1], 2, quantile, 0.025), w1_hi = apply(W[, , 1], 2, quantile, 0.975),
                    w2 = f$w[, 2], w2_lo = apply(W[, , 2], 2, quantile, 0.025), w2_hi = apply(W[, , 2], 2, quantile, 0.975),
                    dist_resto = d0, dist_lo = apply(dcen, 2, quantile, 0.025), dist_hi = apply(dcen, 2, quantile, 0.975),
                    efecto_medio = f$c, ef_lo = apply(Cj, 2, quantile, 0.025), ef_hi = apply(Cj, 2, quantile, 0.975))
  write.csv(pos, file.path(DIR_MOD, "posiciones_medios_propio.csv"), row.names = FALSE); print(pos[order(-pos$dist_resto), ], digits = 3)
}
if (modo == "cv") {
  fo <- pliegues(d); res <- list()
  for (D in 1:2) {
    pred <- rep(NA_real_, length(d$Y))
    for (k in 1:10) { Yk <- d$Y; Yk[which(fo == k)] <- NA; fk <- ajusta_lat(Yk, D); P <- P_de(fk); pred[fo %in% k] <- P[fo %in% k] }
    res[[paste0("M6p d", D)]] <- pred
  }
  saveRDS(res, file.path(CACHE, paste0(CVPRE, "cv_lat_propio.rds")))
  ok <- !is.na(d$Y); print(round(t(sapply(res, function(p) metricas(p[ok], d$Y[ok]))), 4))
}
