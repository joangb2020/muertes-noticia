# comprobacion: el modelo M5 sin covariables, ignora de verdad las NA? Mismo ajuste con las NA rellenadas con 0 y con 1.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
set.seed(5); f <- ajusta_sbm(d$Y); cat("con NA: bloques", f$nbBlocks, "loglik", f$loglik, "ICL", f$ICL, "\n")
for (r in 0:1) { Yr <- d$Y; Yr[d$M] <- r; set.seed(5); g <- ajusta_sbm(Yr)
  cat("relleno", r, ": bloques", g$nbBlocks, "loglik", g$loglik, "ICL", g$ICL, "ARI medios", ari(f$memberships$medio, g$memberships$medio),
      "ARI victimas", ari(f$memberships$victima, g$memberships$victima), "\n") }
