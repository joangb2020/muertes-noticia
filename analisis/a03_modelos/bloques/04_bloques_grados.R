# bloques condicionados a los grados. estimateBipartiteSBM (sbm) con una covariable de celda, Bernoulli,
# que el paquete pasa a blockmodels::BM_bernoulli_covariates_fast (LBM). logit p(v,m) = alfa(bloque v, bloque m) + beta x(v,m).
# Uso: Rscript analisis/bloques/04_bloques_grados.R m2|grados
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
suppressMessages(library(lme4))
tipo <- commandArgs(TRUE)[1]
I <- nrow(d$Y); J <- ncol(d$Y)
R0 <- d$Y; R0[d$M] <- 0L; gv <- rowSums(R0); gm <- colSums(R0); tot <- sum(R0)
if (tipo == "m2") {
  # M2 de analisis/modelos: y ~ 0 + medio + (1 | id); logit ajustado condicional = efecto del medio + sociabilidad estimada de la victima
  m2 <- readRDS(file.path(CACHE0, "fits_glmm.rds"))$M2
  b <- fixef(m2); b <- b[paste0("medio", d$medios)]
  u <- ranef(m2)$id[d$X$id, 1]
  X <- outer(u, b, "+")
} else {
  # log del esperado por grados; a las victimas de grado cero se les suma 0,5 a su grado para que el log sea finito
  X <- log(outer(pmax(gv, 0.5), gm) / tot)
}
dimnames(X) <- dimnames(d$Y)
cat("covariable", tipo, ": rango", round(range(X), 2), " victimas grado cero:", sum(gv == 0), "\n")
t0 <- Sys.time(); set.seed(55); fit <- ajusta_sbm(d$Y, list(X)); seg <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
cat("segundos:", round(seg, 1), " bloques (victimas, medios):", fit$nbBlocks, " beta:", fit$covarParam, "\n")
print(fit$storedModels[order(-fit$storedModels$ICL), ][1:6, ])
clv <- fit$memberships$victima; clm <- fit$memberships$medio
print(split(d$medios, clm))

# comprobacion del trato de las NA: el mismo ajuste con las NA rellenadas con 0 y con 1
if (tipo == "m2") {
  for (r in 0:1) {
    Yr <- d$Y; Yr[d$M] <- r; set.seed(55); fr <- ajusta_sbm(Yr, list(X))
    cat("relleno", r, ": bloques", fr$nbBlocks, " beta", fr$covarParam, " ICL", fr$ICL,
        " ARI medios", ari(clm, fr$memberships$medio), " ARI victimas", ari(clv, fr$memberships$victima), "\n")
  }
  cat("con NA: ICL", fit$ICL, "\n")
}

# probabilidad ajustada y razon observado sobre esperado por bloque (esperado = suma de las probabilidades ajustadas por
# un modelo sin bloques: el de la covariable sola, logit p = a + beta0 x, ajustado por glm sobre las celdas observadas)
ok <- !d$M
g0 <- glm(y ~ x, binomial, data.frame(y = d$Y[ok], x = X[ok]))
P0 <- matrix(plogis(coef(g0)[1] + coef(g0)[2] * X), I, J)
Pf <- fit$expectation
tab <- expand.grid(bloque_victimas = sort(unique(clv)), bloque_medios = sort(unique(clm)))
tab$celdas_obs <- NA; tab$notas <- NA; tab$esperado_sin_bloques <- NA; tab$razon_obs_esp <- NA
for (k in seq_len(nrow(tab))) {
  s <- outer(clv == tab$bloque_victimas[k], clm == tab$bloque_medios[k]) & ok
  tab$celdas_obs[k] <- sum(s); tab$notas[k] <- sum(d$Y[s]); tab$esperado_sin_bloques[k] <- round(sum(P0[s]), 1)
  tab$razon_obs_esp[k] <- round(tab$notas[k] / sum(P0[s]), 2)
}
print(tab)
write.csv(tab, file.path(DIR_BLOQUES, sprintf("B_%s_tabla_bloques.csv", tipo)), row.names = FALSE)
write.csv(data.frame(medio = d$medios, bloque = clm), file.path(DIR_BLOQUES, sprintf("B_%s_medios.csv", tipo)), row.names = FALSE)

# composicion agregada de los bloques de victimas (rol, anio, region, PDET); casillas de 1 a 4 como "<5"
v <- leer_base("victimas_v10.csv")
v <- v[match(d$X$id, v$id_victima), ]
comp <- function(var, nom) {
  t <- table(var, clv); m <- matrix(as.character(t), nrow(t)); m[t >= 1 & t <= 4] <- "<5"
  data.frame(variable = nom, valor = rownames(t), m, check.names = FALSE, row.names = NULL)
}
C <- rbind(comp(v$rol, "rol"), comp(d$X$anio, "anio"), comp(v$region, "region"), comp(ifelse(d$X$pdet == 1, "PDET", "no PDET"), "pdet"))
names(C)[-(1:2)] <- paste0("bloque_", sort(unique(clv)))
tam <- table(clv); print(tam); print(C)
write.csv(C, file.path(DIR_BLOQUES, sprintf("B_%s_composicion_victimas.csv", tipo)), row.names = FALSE)
saveRDS(list(cl_victima = clv, cl_medio = clm, bloques = fit$nbBlocks, beta = fit$covarParam, ICL = fit$ICL,
             pi = fit$connectParam$mean, X = X, P = Pf, P0 = P0, seg = seg, guardados = fit$storedModels),
        file.path(C5, sprintf("B_%s.rds", tipo)))
cat("FIN\n")
