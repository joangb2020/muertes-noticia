# recuperación de parámetros del muestreador bayesiano con datos simulados con la misma estructura del núcleo
# (mismo diseño, mismos hechos, mismas 255 celdas sin observar). Tres réplicas con parámetros conocidos.
MODO_BAYES <- "ninguno"
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "05_bayes.R"))
X <- disenio(TRUE); H <- max(hv)
res <- list()
for (r in 1:3) {
  set.seed(900 + r)
  th <- c(rnorm(J, -1, 0.7), c(0.3, 0, -0.3, 0.2, 0.5, 0, -0.2))
  su <- 0.9; sh <- 0.5; Se <- if (r == 3) 0.85 else 0.98     # réplica 3: sensibilidad baja, para ver si B3 la detecta
  u <- rnorm(I, 0, su); h <- rnorm(H, 0, sh)
  z <- as.integer(as.vector(X %*% th) + u[iv] + h[hv][iv] + rnorm(nrow(X)) > 0)
  y <- z * rbinom(length(z), 1, Se); y[is.na(L$y)] <- NA
  verdad_sin <- sum(rowsum(z, iv)[, 1] == 0)
  for (v in c("B1", "B2", "B3")) {
    vv <- variantes[[v]]
    g <- gibbs(y, X, iv, hv, vv$Se, vv$hecho, n_iter = 4000, n_warm = 1500, thin = 5, semilla = 77 + r)
    q <- function(x) quantile(x, c(0.025, 0.975))
    cub <- sapply(seq_len(ncol(X)), function(k) { a <- q(g$th[, k]); th[k] >= a[1] & th[k] <= a[2] })
    res[[length(res) + 1]] <- data.frame(replica = r, variante = v, cubre_coef = mean(cub),
      su_media = mean(g$su), su_ic = paste(round(q(g$su), 2), collapse = " a "),
      sh_media = mean(g$sh), sh_ic = paste(round(q(g$sh), 2), collapse = " a "),
      Se_media = mean(g$Se), Se_ic = paste(round(q(g$Se), 3), collapse = " a "),
      sin_cob_verdad = verdad_sin, sin_cob_obs = sum(rowsum(ifelse(is.na(y), 0, y), iv)[, 1] == 0),
      sin_cob_media = mean(g$sin_cob), sin_cob_ic = paste(round(q(g$sin_cob)), collapse = " a "))
    print(res[[length(res)]])
  }
}
res <- do.call(rbind, res)
write.csv(res, file.path(DIR_MOD, "recuperacion_parametros.csv"), row.names = FALSE)
