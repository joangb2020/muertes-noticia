# WAIC (condicional en la sociabilidad de cada hecho) de los bayesianos por hecho, a partir de las
# muestras guardadas. Verosimilitud de cada celda de hecho observada: Se * Phi(eta) si hay nota, 1 - Se * Phi(eta) si no.
MODO_HECHO <- "ninguno"
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "05b_bayes_hecho.R"))
yh <- as.vector(agrega(d$Y)); ok <- !is.na(yh); y <- yh[ok]
arch <- c(B1h = "bayes_B1h.rds", B2h = "bayes_B2h.rds", B3h = "bayes_B3h.rds", `B2h previa 0,90` = "bayes_previa_18_2.rds",
          `B2h previa 0,80` = "bayes_previa_16_4.rds")
res <- do.call(rbind, lapply(names(arch), function(nm) {
  ch <- readRDS(file.path(CACHE, arch[nm])); th <- rbind(ch[[1]]$th, ch[[2]]$th); U <- rbind(ch[[1]]$u, ch[[2]]$u); Se <- c(ch[[1]]$Se, ch[[2]]$Se)
  ss <- round(seq(1, nrow(th), length.out = 1000))
  LL <- sapply(ss, function(s) { p <- Se[s] * pnorm(as.vector(Xd[ok, ] %*% th[s, ]) + U[s, ivh[ok]]); p <- pmin(pmax(p, 1e-12), 1 - 1e-12)
    ifelse(y == 1, log(p), log(1 - p)) })
  mx <- apply(LL, 1, max); lppd <- sum(mx + log(rowMeans(exp(LL - mx)))); pw <- sum(apply(LL, 1, var))
  data.frame(modelo = nm, lppd = lppd, p_waic = pw, WAIC = -2 * (lppd - pw), ee_aprox = 2 * sqrt(length(y) * var(-(mx + log(rowMeans(exp(LL - mx)))) + apply(LL, 1, var))))
}))
print(res, digits = 5); write.csv(res, file.path(DIR_MOD, "waic_bayes_hecho.csv"), row.names = FALSE)
