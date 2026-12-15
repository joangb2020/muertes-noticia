# como BM_bernoulli_covariates trata las NA como ceros, se rellenan con 0 y se agrega una segunda
# covariable de celda, el indicador de celda sin observar. Su coeficiente se va muy negativo, la probabilidad ajustada en
# esas celdas tiende a cero y su aporte a la verosimilitud tiende a cero: aproximadamente quedan fuera del ajuste.
# Uso: Rscript analisis/bloques/11_indicador_na.R m2|grados
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
tipo <- commandArgs(TRUE)[1]; m0 <- readRDS(file.path(C5, sprintf("B_%s.rds", tipo)))
Y0 <- d$Y; Y0[d$M] <- 0L; Mi <- d$M * 1
t0 <- Sys.time(); set.seed(57); fit <- ajusta_sbm(Y0, list(m0$X, Mi)); seg <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
cat(tipo, "segundos", round(seg, 1), "bloques", fit$nbBlocks, "coeficientes", fit$covarParam, "ICL", fit$ICL, "\n")
sm <- fit$storedModels; print(sm[order(-sm$ICL), ][1:6, ])
print(split(d$medios, fit$memberships$medio)); print(table(fit$memberships$victima))
P <- fit$expectation; cat("probabilidad ajustada maxima en celdas sin observar:", max(P[d$M]), "\n")
clv <- fit$memberships$victima; clm <- fit$memberships$medio; ok <- !d$M
tab <- expand.grid(bloque_victimas = sort(unique(clv)), bloque_medios = sort(unique(clm)))
for (k in seq_len(nrow(tab))) {
  s <- outer(clv == tab$bloque_victimas[k], clm == tab$bloque_medios[k]) & ok
  tab$celdas_obs[k] <- sum(s); tab$notas[k] <- sum(d$Y[s]); tab$esperado_sin_bloques[k] <- round(sum(m0$P0[s]), 1)
  tab$razon_obs_esp[k] <- round(tab$notas[k] / sum(m0$P0[s]), 2)
}
print(tab)
write.csv(tab, file.path(DIR_BLOQUES, sprintf("B_%s_indicadorNA_tabla_bloques.csv", tipo)), row.names = FALSE)
write.csv(data.frame(medio = d$medios, bloque = clm), file.path(DIR_BLOQUES, sprintf("B_%s_indicadorNA_medios.csv", tipo)), row.names = FALSE)
saveRDS(list(cl_victima = clv, cl_medio = clm, bloques = fit$nbBlocks, coef = fit$covarParam, ICL = fit$ICL, X = m0$X,
             P0 = m0$P0, seg = seg, guardados = sm), file.path(C5, sprintf("B_%s_indicadorNA.rds", tipo)))
cat("FIN\n")
