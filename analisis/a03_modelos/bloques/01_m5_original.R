# reajuste de M5 (semilla 5, como en analisis/modelos/02_sbm.R) y comparacion con el ajuste guardado de analisis/modelos.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
t0 <- Sys.time(); set.seed(5); fit <- ajusta_sbm(d$Y); t1 <- Sys.time()
cat("segundos por ajuste:", round(as.numeric(difftime(t1, t0, units = "secs")), 1), "\n")
cat("bloques:", fit$nbBlocks, " ICL:", fit$ICL, "\n")
ref <- readRDS(file.path(CACHE0, "res_sbm.rds"))
cat("ARI victimas frente a analisis/modelos:", ari(fit$memberships$victima, ref$cl_victima),
    " ARI medios frente a analisis/modelos:", ari(fit$memberships$medio, ref$cl_medio), "\n")
print(split(d$medios, fit$memberships$medio)); print(table(fit$memberships$victima))
saveRDS(list(cl_victima = fit$memberships$victima, cl_medio = fit$memberships$medio, bloques = fit$nbBlocks,
             pi = fit$connectParam$mean, ICL = fit$ICL), file.path(C5, "m5_original.rds"))
write.csv(data.frame(medio = d$medios, bloque_original = fit$memberships$medio), file.path(DIR_BLOQUES, "A_m5_medios_original.csv"), row.names = FALSE)
