# recuperación de parámetros con la versión por hecho (la que se presenta). Datos simulados con el mismo
# diseño de hechos por medio, los mismos tamaños de hecho y la misma máscara; tres réplicas: Se = 0,98, 0,98 y 0,85.
MODO_HECHO <- "ninguno"
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "05b_bayes_hecho.R"))
mask <- is.na(as.vector(agrega(d$Y))); res <- list()
for (r in 1:3) {
  set.seed(950 + r); th <- c(rnorm(J, -1, 0.7), c(-0.1, -0.2, 0, 0, 0.7, 0.1, 0.05)); su <- 0.85; Se <- if (r == 3) 0.85 else 0.98
  u <- rnorm(H, 0, su); z <- as.integer(as.vector(Xd %*% th) + u[ivh] + rnorm(nrow(Xd)) > 0)
  y <- z * rbinom(length(z), 1, Se); y[mask] <- NA
  verdad <- sum(nvh[rowsum(z, ivh)[, 1] == 0])
  for (v in names(var_h)) {
    g <- gibbs(y, Xd, ivh, seq_len(H), var_h[[v]], con_hecho = FALSE, n_iter = 8000, n_warm = 2000, thin = 5, semilla = 400 + r, I = H, peso = nvh)
    q <- function(x) quantile(x, c(0.025, 0.975))
    cub <- mean(sapply(seq_along(th), function(k) { a <- q(g$th[, k]); th[k] >= a[1] & th[k] <= a[2] }))
    res[[length(res) + 1]] <- data.frame(replica = r, Se_verdad = Se, variante = v, cubre_coef = cub,
      su_ic = paste(round(q(g$su), 2), collapse = " a "), Se_media = round(mean(g$Se), 3), Se_ic = paste(round(q(g$Se), 3), collapse = " a "),
      sin_cob_verdad = verdad, sin_cob_media = round(mean(g$sin_cob), 1), sin_cob_ic = paste(round(q(g$sin_cob)), collapse = " a "),
      cubre_cifra = verdad >= q(g$sin_cob)[1] & verdad <= q(g$sin_cob)[2])
    print(res[[length(res)]])
  }
}
write.csv(do.call(rbind, res), file.path(DIR_MOD, "recuperacion_parametros_hecho.csv"), row.names = FALSE)
