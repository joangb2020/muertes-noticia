# prueba de opciones porque BM_bernoulli_covariates_fast fallo (solve singular) con la covariable M2 cruda.
# Uso: Rscript analisis/bloques/04a_prueba_opciones.R rapido_centrado|lento
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
suppressMessages(library(lme4))
op <- commandArgs(TRUE)[1]
m2 <- readRDS(file.path(CACHE0, "fits_glmm.rds"))$M2
b <- fixef(m2)[paste0("medio", d$medios)]; u <- ranef(m2)$id[d$X$id, 1]
X <- outer(u, b, "+"); X <- (X - mean(X)) / sd(X)
fast <- op != "lento"
t0 <- Sys.time(); set.seed(55)
fit <- try(estimateBipartiteSBM(d$Y, model = "bernoulli", dimLabels = c("victima", "medio"), covariates = list(X),
  estimOptions = list(verbosity = 0, plot = FALSE, nbCores = 1, fast = fast)))
cat(op, "segundos:", round(as.numeric(difftime(Sys.time(), t0, units = "secs")), 1), "\n")
if (!inherits(fit, "try-error")) { cat("bloques", fit$nbBlocks, "beta", fit$covarParam, "\n"); print(fit$storedModels[order(-fit$storedModels$ICL), ][1:5, ]) }
