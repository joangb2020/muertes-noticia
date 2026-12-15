# estabilidad de la particion condicionada a los grados (covariable M2 fija, la del ajuste completo;
# se remuestrean hechos completos y se reajusta el modelo de bloques con covariable). Replica b usa set.seed(2000 + b).
# Uso: Rscript analisis/bloques/07_boot_grados.R m2 desde hasta
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
a <- commandArgs(TRUE); tipo <- a[1]; r <- as.integer(a[2:3]); m0 <- readRDS(file.path(C5, sprintf("B_%s.rds", tipo)))
out <- list(); arch <- file.path(C5, sprintf("boot_%s_%03d_%03d.rds", tipo, r[1], r[2]))
for (b in r[1]:r[2]) {
  set.seed(2000 + b); f <- remuestra()
  t0 <- Sys.time()
  if (grepl("indicadorNA", tipo)) {            # NA como 0 mas el indicador de celda sin observar (ver s5_11)
    Y0 <- d$Y[f, ]; Y0[d$M[f, ]] <- 0L
    fit <- try(ajusta_sbm(Y0, list(m0$X[f, ], d$M[f, ] * 1)))
  } else fit <- try(ajusta_sbm(d$Y[f, ], list(m0$X[f, ])))
  s <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
  if (inherits(fit, "try-error")) { cat("replica", b, "fallo\n"); next }
  clv <- fit$memberships$victima; clm <- fit$memberships$medio; pr <- !duplicated(f)
  out[[as.character(b)]] <- list(b = b, kv = fit$nbBlocks[1], km = fit$nbBlocks[2],
    ari_v = ari(m0$cl_victima[f[pr]], clv[pr]), ari_m = ari(m0$cl_medio, clm), presentes = sum(pr), cl_medio = clm,
    beta = fit$covarParam, seg = s)
  cat(format(Sys.time(), "%H:%M:%S"), "replica", b, fit$nbBlocks, round(s, 1), "\n")
  saveRDS(out, arch)
}
cat("FIN\n")
