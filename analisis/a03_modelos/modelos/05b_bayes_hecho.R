# modelo bayesiano mejorado, con la cobertura decidida por hecho (como la unidad «hecho» del modelo anterior del
# documento) y ahora con covariables y con la sensibilidad Se informada por el catálogo externo. Red hecho por medio
# (398 x 11), sociabilidad del hecho, detección imperfecta por celda de hecho. Cadenas largas (2 x 24 000, se guarda
# una de cada 10 tras 4 000 de calentamiento). Bondad de ajuste copiando la fila del hecho a sus víctimas.
MODO_BAYES <- "ninguno"
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "05_bayes.R"))
args <- commandArgs(TRUE); modo2 <- if (exists("MODO_HECHO")) MODO_HECHO else if (length(args)) args[1] else "ajuste"
hvv <- as.integer(factor(d$X$hecho)); H <- max(hvv); pri <- match(seq_len(H), hvv); nvh <- tabulate(hvv, H)
agrega <- function(Y) sapply(1:J, function(j) as.vector(tapply(Y[, j], hvv, function(x) if (all(is.na(x))) NA_integer_ else as.integer(any(x == 1, na.rm = TRUE)))))
Xh <- d$X[pri, ]; Xh$colectivo <- as.integer(nvh > 1)
Xh$firmante <- as.integer(tapply(d$X$firmante, hvv, max)); Xh$mujer <- as.integer(tapply(d$X$mujer, hvv, max))
ivh <- rep(seq_len(H), J); medio_h <- factor(d$medios[rep(1:J, each = H)], levels = d$medios)
Xd <- cbind(model.matrix(~ 0 + medio_h), as.matrix(Xh[ivh, COV])); colnames(Xd) <- c(paste0("medio", d$medios), COV)
var_h <- list(B1h = NULL, B2h = c(87, 1), B3h = c(1, 1))
if (modo2 == "ajuste") {
  yh <- as.vector(agrega(d$Y))
  cat("celdas de hecho: unos", sum(yh == 1, na.rm = TRUE), "ceros", sum(yh == 0, na.rm = TRUE), "NA", sum(is.na(yh)), "\n")
  res <- list()
  for (nm in names(var_h)) {
    f <- file.path(CACHE, paste0("bayes_", nm, ".rds"))
    if (file.exists(f)) { res[[nm]] <- readRDS(f); next }
    t0 <- Sys.time()
    ch <- lapply(1:2, function(c) gibbs(yh, Xd, ivh, seq_len(H), var_h[[nm]], con_hecho = FALSE, n_iter = 24000, n_warm = 4000,
                                        thin = 10, semilla = 50 + c, I = H, peso = nvh))
    saveRDS(ch, f); res[[nm]] <- ch; cat(nm, format(Sys.time() - t0), "\n")
  }
  library(posterior)
  conv <- do.call(rbind, lapply(names(res), function(nm) {
    ch <- res[[nm]]
    pp <- lapply(ch, function(x) cbind(x$th, su = x$su, Se = x$Se, sin_cob = x$sin_cob))
    t(sapply(colnames(pp[[1]]), function(k) { a <- cbind(pp[[1]][, k], pp[[2]][, k]); if (sd(a) == 0) c(rhat = NA, ess_bulk = NA, ess_tail = NA) else
      c(rhat = rhat(a), ess_bulk = ess_bulk(a), ess_tail = ess_tail(a)) })) |> as.data.frame() |> transform(variante = nm, par = colnames(pp[[1]]))
  }))
  saveRDS(conv, file.path(CACHE, "bayes_hecho_conv.rds")); print(conv, digits = 3)
  resumen <- do.call(rbind, lapply(names(res), function(nm) {
    m <- do.call(rbind, lapply(res[[nm]], function(x) cbind(x$th, su = x$su, Se = x$Se, sin_cob = x$sin_cob, sin_cob_obs = x$sin_cob_obs)))
    data.frame(variante = nm, par = colnames(m), media = colMeans(m), q025 = apply(m, 2, quantile, 0.025),
               q975 = apply(m, 2, quantile, 0.975), p_pos = colMeans(m > 0))
  }))
  write.csv(resumen, file.path(DIR_MOD, "bayes_hecho_resumen.csv"), row.names = FALSE); print(resumen, digits = 3)
  obs <- estad(ifelse(d$M, 0L, d$Y), d); sims <- list(); B <- 500
  for (nm in names(res)) {
    ch <- res[[nm]]; th <- rbind(ch[[1]]$th, ch[[2]]$th); su <- c(ch[[1]]$su, ch[[2]]$su); Se <- c(ch[[1]]$Se, ch[[2]]$Se)
    U <- rbind(ch[[1]]$u, ch[[2]]$u); ss <- round(seq(1, nrow(th), length.out = B)); set.seed(3)
    Sm <- matrix(NA, B, length(obs)); Sc <- Sm
    for (b in seq_len(B)) {
      s <- ss[b]; xb <- as.vector(Xd %*% th[s, ])
      Pm <- matrix(Se[s] * pnorm(xb + rnorm(H, 0, su[s])[ivh]), H, J); Pc <- matrix(Se[s] * pnorm(xb + U[s, ivh]), H, J)
      Sm[b, ] <- estad(matrix(rbinom(H * J, 1, Pm), H)[hvv, ], d); Sc[b, ] <- estad(matrix(rbinom(H * J, 1, Pc), H)[hvv, ], d)
    }
    colnames(Sm) <- colnames(Sc) <- names(obs)
    sims[[nm]] <- Sm; sims[[paste0(nm, " condicional")]] <- Sc
    cat(nm, "\n"); print(rbind(media = round(colMeans(Sm), 2), p = round(valores_p(Sm, obs), 3)))
  }
  saveRDS(list(obs = obs, sims = sims), file.path(CACHE, "gof_bayes_hecho.rds"))
}
if (modo2 == "cv") {
  fo <- pliegues(d); cvres <- list()
  for (nm in c("B1h", "B2h")) {
    pred <- rep(NA_real_, length(d$Y))
    for (k in 1:10) {
      Yk <- d$Y; Yk[which(fo == k)] <- NA; yk <- as.vector(agrega(Yk))
      g <- gibbs(yk, Xd, ivh, seq_len(H), var_h[[nm]], con_hecho = FALSE, n_iter = 4000, n_warm = 1000, thin = 5,
                 semilla = 300 + k, I = H, peso = nvh)
      Ph <- Reduce(`+`, lapply(seq_along(g$su), function(s) g$Se[s] * pnorm(as.vector(Xd %*% g$th[s, ]) + g$u[s, ivh]))) / length(g$su)
      Pv <- matrix(Ph, H, J)[hvv, ]
      pred[fo %in% k] <- Pv[fo %in% k]
    }
    cvres[[nm]] <- pred; saveRDS(cvres, file.path(CACHE, paste0(CVPRE, "cv_bayes_hecho.rds"))); cat(nm, "cv listo\n")
  }
  ok <- !is.na(d$Y); print(round(t(sapply(cvres, function(p) metricas(p[ok], d$Y[ok]))), 4))
}
