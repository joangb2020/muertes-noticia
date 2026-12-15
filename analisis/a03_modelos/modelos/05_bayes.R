# modelo bayesiano de sociabilidad con detección imperfecta, versión mejorada (muestreador de Gibbs propio, probit
# con aumento de datos). Cobertura verdadera z_ij = 1(y*_ij > 0), y*_ij = a_j + x_i'b + u_i + h_hecho(i) + e_ij;
# lo observado es y_ij = z_ij d_ij con d_ij ~ Bernoulli(Se). Celdas sin observar: z imputada desde el modelo.
# Variantes: B1 Se = 1; B2 Se ~ Beta(87, 1) (catálogo externo: 86 celdas con nota hallada fuera, 0 perdidas por el
# instrumento); B3 Se ~ Beta(1, 1) (sin información externa: muestra que la red sola no identifica Se); B0 sin covariables
# ni hecho, Se = 1.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
d <- cargar_datos(); L <- largo(d); I <- nrow(d$Y); J <- ncol(d$Y)
args <- commandArgs(TRUE); modo <- if (exists("MODO_BAYES")) MODO_BAYES else if (length(args)) args[1] else "todo"
COV <- c("pdet", "rural", "firmante", "a2025", "colectivo", "mujer", "sexo_nd")

gibbs <- function(y, X, iv, hv, Se_prior = NULL, con_hecho = TRUE, n_iter = 6000, n_warm = 2000, thin = 4, semilla = 1,
                  guarda_z = FALSE, I = max(iv), peso = rep(1, max(iv))) {
  set.seed(semilla)
  n <- length(y); p <- ncol(X); H <- max(hv); hc <- hv[iv]
  obs <- !is.na(y); y1 <- obs & y == 1; y0 <- obs & y == 0
  prec0 <- diag(c(rep(1 / 9, J), rep(1, p - J)), p)            # a_j ~ N(0, 3^2); b ~ N(0, 1) en escala probit
  V <- solve(crossprod(X) + prec0); cV <- chol(V)
  th <- rep(0, p); u <- rep(0, I); h <- rep(0, H); su2 <- 1; sh2 <- if (con_hecho) 0.25 else 0
  Se <- if (is.null(Se_prior)) 1 else 0.9
  nI <- tabulate(iv, I); nH <- tabulate(hc, H)
  keep <- seq(n_warm + thin, n_iter, by = thin); S <- length(keep)
  out <- list(th = matrix(NA, S, p, dimnames = list(NULL, colnames(X))), su = numeric(S), sh = numeric(S), Se = numeric(S),
              sin_cob = numeric(S), sin_cob_obs = numeric(S), u = matrix(NA, S, I), h = matrix(NA, S, H))
  z <- as.integer(y1)
  s <- 0
  for (it in seq_len(n_iter)) {
    eta <- as.vector(X %*% th) + u[iv] + h[hc]
    pz <- pnorm(eta)
    # cobertura verdadera de las celdas con cero observado y de las celdas sin observar
    if (Se < 1) { q <- pz * (1 - Se) / (pz * (1 - Se) + 1 - pz); z[y0] <- rbinom(sum(y0), 1, q[y0]) } else z[y0] <- 0L
    z[!obs] <- rbinom(sum(!obs), 1, pz[!obs])
    # y* truncada según z (inversa de la acumulada)
    lo <- ifelse(z == 1, pnorm(-eta), 0); hi <- ifelse(z == 1, 1, pnorm(-eta))
    U <- pmin(pmax(lo + runif(n) * (hi - lo), 1e-12), 1 - 1e-12)
    ys <- eta + qnorm(U)
    # coeficientes de medio y covariables
    r <- ys - u[iv] - h[hc]
    th <- as.vector(V %*% crossprod(X, r)) + as.vector(crossprod(cV, rnorm(p)))
    xb <- as.vector(X %*% th)
    # sociabilidad de víctima
    r <- ys - xb - h[hc]; pr <- nI + 1 / su2
    u <- rnorm(I, as.vector(rowsum(r, iv)) / pr, sqrt(1 / pr))
    if (con_hecho) {
      r <- ys - xb - u[iv]; pr <- nH + 1 / sh2
      h <- rnorm(H, as.vector(rowsum(r, hc)) / pr, sqrt(1 / pr))
      sh2 <- 1 / rgamma(1, 2 + H / 2, 0.5 + sum(h^2) / 2)        # sigma_h^2 ~ GI(2; 0,5)
    }
    su2 <- 1 / rgamma(1, 2 + I / 2, 1 + sum(u^2) / 2)            # sigma_u^2 ~ GI(2; 1)
    if (!is.null(Se_prior)) {
      m <- obs & z == 1
      Se <- rbeta(1, Se_prior[1] + sum(y1), Se_prior[2] + sum(m & y == 0))
    }
    if (it %in% keep) {
      s <- s + 1
      out$th[s, ] <- th; out$su[s] <- sqrt(su2); out$sh[s] <- sqrt(sh2); out$Se[s] <- Se
      zi <- rowsum(z, iv)[, 1]
      out$sin_cob[s] <- sum(peso[zi == 0])                                       # víctimas sin cobertura verdadera en los once
      zo <- z; zo[y0] <- 0L; out$sin_cob_obs[s] <- sum(peso[rowsum(zo, iv)[, 1] == 0])   # solo imputando las celdas sin observar
      out$u[s, ] <- u; out$h[s, ] <- h
    }
  }
  out
}

disenio <- function(cov = TRUE) {
  X <- model.matrix(~ 0 + medio, L)
  if (cov) X <- cbind(X, as.matrix(L[, COV]))
  X
}
iv <- L$i; hv <- as.integer(factor(d$X$hecho))
variantes <- list(B0 = list(cov = FALSE, hecho = FALSE, Se = NULL), B1 = list(cov = TRUE, hecho = TRUE, Se = NULL),
                  B2 = list(cov = TRUE, hecho = TRUE, Se = c(87, 1)), B3 = list(cov = TRUE, hecho = TRUE, Se = c(1, 1)))

if (modo %in% c("todo", "ajuste")) {
  res <- list()
  for (nm in names(variantes)) {
    f <- file.path(CACHE, paste0("bayes_", nm, ".rds"))
    if (file.exists(f)) { res[[nm]] <- readRDS(f); next }
    vv <- variantes[[nm]]; X <- disenio(vv$cov)
    t0 <- Sys.time()
    ch <- lapply(1:2, function(c) gibbs(L$y, X, iv, hv, vv$Se, vv$hecho, semilla = 10 * c))
    cat(nm, format(Sys.time() - t0), "\n")
    saveRDS(ch, f); res[[nm]] <- ch
  }
  # convergencia (R hat dividido y tamaño efectivo, paquete posterior)
  library(posterior)
  conv <- do.call(rbind, lapply(names(res), function(nm) {
    ch <- res[[nm]]
    pars <- cbind(ch[[1]]$th, su = ch[[1]]$su, sh = ch[[1]]$sh, Se = ch[[1]]$Se, sin_cob = ch[[1]]$sin_cob)
    pars2 <- cbind(ch[[2]]$th, su = ch[[2]]$su, sh = ch[[2]]$sh, Se = ch[[2]]$Se, sin_cob = ch[[2]]$sin_cob)
    t(sapply(colnames(pars), function(k) {
      a <- cbind(pars[, k], pars2[, k]); if (sd(a) == 0) return(c(rhat = NA, ess_bulk = NA, ess_tail = NA))
      c(rhat = rhat(a), ess_bulk = ess_bulk(a), ess_tail = ess_tail(a))
    })) |> as.data.frame() |> transform(variante = nm, par = colnames(pars))
  }))
  saveRDS(conv, file.path(CACHE, "bayes_conv.rds"))
  print(conv[order(-conv$rhat), ][1:15, ])
  # resúmenes
  resumen <- do.call(rbind, lapply(names(res), function(nm) {
    ch <- res[[nm]]; m <- rbind(cbind(ch[[1]]$th, su = ch[[1]]$su, sh = ch[[1]]$sh, Se = ch[[1]]$Se, sin_cob = ch[[1]]$sin_cob, sin_cob_obs = ch[[1]]$sin_cob_obs),
                                cbind(ch[[2]]$th, su = ch[[2]]$su, sh = ch[[2]]$sh, Se = ch[[2]]$Se, sin_cob = ch[[2]]$sin_cob, sin_cob_obs = ch[[2]]$sin_cob_obs))
    data.frame(variante = nm, par = colnames(m), media = colMeans(m), q025 = apply(m, 2, quantile, 0.025),
               q975 = apply(m, 2, quantile, 0.975), p_pos = colMeans(m > 0))
  }))
  write.csv(resumen, file.path(DIR_MOD, "bayes_resumen.csv"), row.names = FALSE)
  print(resumen[resumen$par %in% c(COV, "su", "sh", "Se", "sin_cob", "sin_cob_obs"), ], digits = 3)
  # bondad de ajuste: redes observadas simuladas desde la posterior; marginal (víctimas y hechos nuevos) y condicional
  obs <- estad(ifelse(d$M, 0L, d$Y), d); sims <- list(); B <- 500
  for (nm in names(res)) {
    ch <- res[[nm]]; vv <- variantes[[nm]]; X <- disenio(vv$cov)
    th <- rbind(ch[[1]]$th, ch[[2]]$th); su <- c(ch[[1]]$su, ch[[2]]$su); sh <- c(ch[[1]]$sh, ch[[2]]$sh)
    Se <- c(ch[[1]]$Se, ch[[2]]$Se); U <- rbind(ch[[1]]$u, ch[[2]]$u); Hh <- rbind(ch[[1]]$h, ch[[2]]$h)
    ss <- round(seq(1, nrow(th), length.out = B)); set.seed(3)
    Pm <- array(NA_real_, c(I, J, B)); Pc <- Pm
    for (b in seq_len(B)) {
      s <- ss[b]; xb <- as.vector(X %*% th[s, ])
      um <- rnorm(I, 0, su[s]); hm <- rnorm(max(hv), 0, sh[s])
      Pm[, , b] <- matrix(Se[s] * pnorm(xb + um[iv] + hm[hv][iv]), I, J)
      Pc[, , b] <- matrix(Se[s] * pnorm(xb + U[s, iv] + Hh[s, hv][iv]), I, J)
    }
    sims[[nm]] <- gof_desde_P(Pm, d, 7); sims[[paste0(nm, " condicional")]] <- gof_desde_P(Pc, d, 7)
    print(nm); print(round(valores_p(sims[[nm]], obs), 3))
  }
  saveRDS(list(obs = obs, sims = sims), file.path(CACHE, "gof_bayes.rds"))
}

if (modo %in% c("todo", "cv")) {
  fo <- pliegues(d); cvres <- list()
  for (nm in c("B0", "B1", "B2")) {
    vv <- variantes[[nm]]; X <- disenio(vv$cov); pred <- rep(NA_real_, length(d$Y))
    for (k in 1:10) {
      yk <- L$y; yk[which(fo == k)] <- NA
      g <- gibbs(yk, X, iv, hv, vv$Se, vv$hecho, n_iter = 3000, n_warm = 1000, thin = 4, semilla = 200 + k)
      te <- which(fo == k)
      pk <- sapply(seq_along(g$su), function(s) g$Se[s] * pnorm(as.vector(X[te, , drop = FALSE] %*% g$th[s, ]) + g$u[s, iv[te]] +
                                                                  (if (vv$hecho) g$h[s, hv[iv[te]]] else 0)))
      pred[te] <- rowMeans(pk)
    }
    cvres[[nm]] <- pred; cat(nm, "cv listo\n")
    saveRDS(cvres, file.path(CACHE, paste0(CVPRE, "cv_bayes.rds")))
  }
  ok <- !is.na(d$Y); print(round(t(sapply(cvres, function(p) metricas(p[ok], d$Y[ok]))), 4))
}
