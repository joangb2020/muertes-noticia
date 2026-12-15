# M5 bloques estocásticos bipartitos (paquete sbm, Bernoulli, selección por ICL). El paquete admite NA en la matriz:
# las celdas sin observar quedan fuera de la verosimilitud variacional.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages(library(sbm))
d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
ajusta_sbm <- function(Y) estimateBipartiteSBM(Y, model = "bernoulli", dimLabels = c("victima", "medio"),
                                              estimOptions = list(verbosity = 0, plot = FALSE, nbCores = 1))
f <- file.path(CACHE, "fit_sbm.rds")
if (file.exists(f)) fit <- readRDS(f) else { set.seed(5); fit <- ajusta_sbm(d$Y); saveRDS(fit, f) }
cat("bloques (víctimas, medios):", fit$nbBlocks, "\n")
print(round(fit$connectParam$mean, 3))
cl <- fit$memberships
print(table(cl$victima)); print(split(d$medios, cl$medio))
ic <- fit$storedModels
print(ic[order(-ic$ICL), ][1:6, ])
saveRDS(list(bloques = fit$nbBlocks, pi = fit$connectParam$mean, cl_medio = cl$medio, cl_victima = cl$victima,
             ICL = fit$ICL, loglik = fit$loglik, guardados = ic), file.path(CACHE, "res_sbm.rds"))
# bondad de ajuste: pertenencias del máximo a posteriori fijas
P0 <- fit$connectParam$mean[cl$victima, cl$medio]
obs <- estad(ifelse(d$M, 0L, d$Y), d)
Parr <- array(P0, c(I, J, B))
S <- gof_desde_P(Parr, d, 7)
saveRDS(list(obs = obs, sims = list(M5 = S)), file.path(CACHE, "gof_sbm.rds"))
print(round(valores_p(S, obs), 3))
if (Sys.getenv("MOD_SOLO_GOF") == "si") quit(save = "no")
# validación cruzada
fo <- pliegues(d); pred <- rep(NA_real_, length(d$Y))
for (k in 1:10) {
  Yk <- d$Y; Yk[which(fo == k)] <- NA
  set.seed(k); fk <- ajusta_sbm(Yk)
  Pk <- fk$connectParam$mean[fk$memberships$victima, fk$memberships$medio]
  pred[fo %in% k] <- Pk[fo %in% k]
  cat("pliegue", k, fk$nbBlocks, "\n")
}
saveRDS(list(pred = pred), file.path(CACHE, paste0(CVPRE, "cv_sbm.rds")))
ok <- !is.na(d$Y)
print(round(metricas(pred[ok], d$Y[ok]), 4))
