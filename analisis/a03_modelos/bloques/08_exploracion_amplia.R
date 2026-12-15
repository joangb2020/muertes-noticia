# el ICL con exploracion forzada mas amplia (exploreMin = 8) y desde 3 x 3 bloques, para ver
# que la eleccion de un modelo pequeno no se debe a que la busqueda se detuvo pronto. Uso: Rscript s5_08_exploracion_amplia.R m2|grados
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
tipo <- commandArgs(TRUE)[1]; m0 <- readRDS(file.path(C5, sprintf("B_%s.rds", tipo)))
for (op in list(list(exploreMin = 8), list(explorationDirection = c(3, 3)))) {
  t0 <- Sys.time(); set.seed(56)
  fit <- try(estimateBipartiteSBM(d$Y, model = "bernoulli", dimLabels = c("victima", "medio"), covariates = list(m0$X),
    estimOptions = c(list(verbosity = 0, plot = FALSE, nbCores = 1, fast = FALSE), op)))
  cat(names(op), op[[1]], "segundos", round(as.numeric(difftime(Sys.time(), t0, units = "secs")), 1), "\n")
  if (inherits(fit, "try-error")) next
  cat("elige", fit$nbBlocks, "ICL", fit$ICL, "\n")
  sm <- fit$storedModels; print(sm[order(-sm$ICL), ][1:8, ])
}
cat("FIN\n")
