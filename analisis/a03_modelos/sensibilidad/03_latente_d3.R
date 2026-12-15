# dimensión del espacio latente, d = 3, con el estimador propio de analisis/modelos (analisis/modelos/03b_latente_propio.R:
# se toman sus funciones desarma, ajusta_lat y P_de sin cambios, evaluando solo esas definiciones del guion). Bondad de
# ajuste marginal (500 redes, víctimas nuevas remuestreando sociabilidad y posición, semilla 7 como en analisis/modelos) y validación
# cruzada por hechos completos en 10 pliegues (pliegues() de analisis/modelos, semilla 2026). d = 1 y 2 se toman de la caché de analisis/modelos.
Sys.setenv(MOD_CORTE = "hecho")
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
OUT <- file.path(RESULTADOS, "sensibilidad"); dir.create(OUT, showWarnings = FALSE)
d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
ex <- parse(file.path(RAIZ, "analisis", "a03_modelos", "modelos", "03b_latente_propio.R"))
for (e in ex) if (is.call(e) && identical(e[[1]], as.name("<-")) && as.character(e[[2]]) %in% c("desarma", "ajusta_lat", "P_de")) eval(e)
D <- 3
t0 <- Sys.time()
f <- ajusta_lat(d$Y, D); f2 <- ajusta_lat(d$Y, D, ini = { set.seed(100 + D); c(-1, rep(0, I + J), rnorm((I + J) * D, 0, 0.5)) })
cat("d = 3 valor", round(f$valor, 2), "otro arranque", round(f2$valor, 2), "conv", f$conv, f2$conv, format(Sys.time() - t0), "\n")
if (f2$valor < f$valor) f <- f2
P <- P_de(f); ll <- sum((d$Y * log(P) + (1 - d$Y) * log(1 - P))[!d$M]); k <- 1 + I + J + (I + J) * D
obs <- estad(ifelse(d$M, 0L, d$Y), d)
Pm <- array(NA_real_, c(I, J, B)); set.seed(7)
for (b in 1:B) { ix <- sample(I, I, TRUE); g <- f; g$a <- f$a[ix]; g$z <- f$z[ix, , drop = FALSE]; Pm[, , b] <- P_de(g) }
S_d3 <- gof_desde_P(Pm, d, 7)
prev <- readRDS(file.path(CACHE0, "gof_lat_propio.rds"))
sims <- list(`d = 1` = prev$sims[["M6p d1"]], `d = 2` = prev$sims[["M6p d2"]], `d = 3` = S_d3)
gof <- do.call(rbind, lapply(names(sims), function(nm) { S <- sims[[nm]]; o <- obs[intersect(names(obs), colnames(S))]
  data.frame(d = nm, estadistico = names(o), obs = round(o, 3), media_sim = round(colMeans(S)[names(o)], 3), p = round(valores_p(S, o), 3)) }))
write.csv(gof, file.path(OUT, "latente_gof.csv"), row.names = FALSE); print(gof)
cat("logverosimilitud d=3", round(ll, 1), "parametros", k, "\n")
# validación cruzada por hechos completos
fo <- pliegues(d); pred <- rep(NA_real_, length(d$Y))
for (kk in 1:10) { Yk <- d$Y; Yk[which(fo == kk)] <- NA; fk <- ajusta_lat(Yk, D); Pk <- P_de(fk); pred[fo %in% kk] <- Pk[fo %in% kk]; cat("pliegue", kk, format(Sys.time()), "\n") }
ok <- !is.na(d$Y)
cvp <- readRDS(file.path(CACHE0, "hecho_cv_lat_propio.rds"))
met <- rbind(`d = 1` = metricas(cvp[["M6p d1"]][ok], d$Y[ok]), `d = 2` = metricas(cvp[["M6p d2"]][ok], d$Y[ok]), `d = 3` = metricas(pred[ok], d$Y[ok]))
# intervalo del AUC por remuestreo de hechos (200 réplicas), como en analisis/modelos
set.seed(99); hs <- unique(d$X$hecho); yv <- d$Y[ok]; hv <- matrix(d$X$hecho, I, J)[ok]
bo <- sapply(1:200, function(r) { hb <- sample(hs, length(hs), TRUE); ix <- unlist(lapply(hb, function(h) which(hv == h)))
  sapply(list(cvp[["M6p d1"]][ok], cvp[["M6p d2"]][ok], pred[ok]), function(p) as.numeric(pROC::auc(pROC::roc(yv[ix], p[ix], quiet = TRUE, direction = "<")))) })
met <- cbind(met, AUC_lo = apply(bo, 1, quantile, 0.025), AUC_hi = apply(bo, 1, quantile, 0.975), logverosimilitud_d3 = c(NA, NA, ll))
write.csv(round(met, 4), file.path(OUT, "latente_cv_hechos.csv")); print(round(met, 4))
