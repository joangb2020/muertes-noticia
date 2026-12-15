# replicas que remuestrean hechos completos con reemplazo; en cada una se reajusta M5 con ICL.
# Uso: Rscript analisis/bloques/02_boot_m5.R desde hasta   (replica b usa set.seed(1000 + b))
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
a <- as.integer(commandArgs(TRUE)); m0 <- readRDS(file.path(C5, "m5_original.rds"))
out <- list()
for (b in a[1]:a[2]) {
  set.seed(1000 + b); f <- remuestra()
  t0 <- Sys.time(); fit <- ajusta_sbm(d$Y[f, ]); s <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
  clv <- fit$memberships$victima; clm <- fit$memberships$medio
  pr <- !duplicated(f)                         # victimas presentes (primera copia)
  out[[as.character(b)]] <- list(b = b, kv = fit$nbBlocks[1], km = fit$nbBlocks[2],
    ari_v = ari(m0$cl_victima[f[pr]], clv[pr]), ari_m = ari(m0$cl_medio, clm),
    presentes = sum(pr), cl_medio = clm, seg = s)
  cat(format(Sys.time(), "%H:%M:%S"), "replica", b, fit$nbBlocks, round(s, 1), "\n")
  if (b %% 10 == 0) saveRDS(out, file.path(C5, sprintf("boot_m5_%03d_%03d.rds", a[1], a[2])))
}
saveRDS(out, file.path(C5, sprintf("boot_m5_%03d_%03d.rds", a[1], a[2])))
cat("FIN\n")
