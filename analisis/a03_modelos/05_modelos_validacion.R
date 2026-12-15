# Reanálisis, paso 05: validación fuera de muestra de los modelos M0 a M4 por hechos completos (10 pliegues, los del estudio de modelos previo).
# (a) AUC de M0 a M4 y M4h por pliegue y agrupado, desde las predicciones guardadas por el estudio de modelos previo (solo lectura de
#     articulo_2026-12/datos_nuevos/<carpeta_modelos_previos>/cache/hecho_cv_glmm.rds y hecho_cv_hecho.rds): explica el 0,442.
#     Diferencias pareadas de AUC agrupado con remuestreo de hechos (1 000 réplicas, pliegues fijos, semilla 20261214).
# (b) Log-verosimilitud predictiva de la fila completa de cada víctima retenida: se reajustan M1, M2 y M4 sin covariables
#     (efecto de víctima y de hecho) en cada pliegue y se integra el efecto aleatorio de la víctima nueva con cuadratura de
#     Gauss y Hermite (30 nodos): log p(y_i) = log int prod_j p_ij(t)^y (1 - p_ij(t))^(1 - y) phi(t; 0, s2) dt.
#     Diferencias pareadas por víctima, con intervalo por remuestreo de hechos.
# Uso: Rscript 05_modelos_validacion.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))
suppressMessages(library(lme4))
DIR_MOD <- file.path(MN, "articulo_2026-12/datos_nuevos/<carpeta_modelos_previos>/cache")
cv <- readRDS(file.path(DIR_MOD, "hecho_cv_glmm.rds")); cvh <- readRDS(file.path(DIR_MOD, "hecho_cv_hecho.rds")); d <- readRDS(file.path(DIR_MOD, "datos.rds"))
P <- cbind(cv$pred, M4h = cvh$pred); y <- cv$y; fo <- cv$fo; ok <- !is.na(y)
auc <- function(p, y) { if (length(unique(p)) == 1) return(0.5); r <- rank(p); n1 <- sum(y); n0 <- length(y) - n1; (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
porpl <- t(vapply(1:10, function(k) { s <- ok & fo == k; c(pliegue = k, celdas = sum(s), prevalencia = mean(y[s]), media_M0 = mean(P[s, "M0"]),
  vapply(colnames(P), function(m) auc(P[s, m], y[s]), 0)) }, numeric(4 + ncol(P))))
cat("== AUC por pliegue (hechos completos)\n"); print(round(porpl, 3))
cat("correlación entre la predicción constante de M0 y la prevalencia del pliegue:", round(cor(porpl[, "media_M0"], porpl[, "prevalencia"]), 3), "\n")
agr <- vapply(colnames(P), function(m) auc(P[ok, m], y[ok]), 0)
cat("AUC agrupado:", paste(names(agr), round(agr, 3), collapse = "; "), "\nAUC medio de los pliegues:", paste(colnames(P), round(colMeans(porpl[, colnames(P)]), 3), collapse = "; "), "\n")
# pareadas por remuestreo de hechos
hecho_celda <- rep(d$X$hecho, ncol(d$Y))[ok]; Pk <- P[ok, ]; yk <- y[ok]
idx_h <- split(seq_along(yk), hecho_celda); set.seed(20261214)
bs <- t(replicate(1000, { s <- unlist(idx_h[sample(names(idx_h), length(idx_h), TRUE)], use.names = FALSE); vapply(colnames(Pk), function(m) auc(Pk[s, m], yk[s]), 0) }))
pares <- list(c("M2", "M1"), c("M3", "M2"), c("M4", "M2"), c("M4h", "M2"), c("M4h", "M4"), c("M1", "M0"))
TA <- do.call(rbind, lapply(pares, function(pp) { dd <- bs[, pp[1]] - bs[, pp[2]]
  data.frame(comparacion = paste(pp, collapse = " - "), dif_auc = agr[[pp[1]]] - agr[[pp[2]]], li = quantile(dd, .025), ls = quantile(dd, .975), row.names = NULL) }))
print(TA, digits = 3)
write.csv(as.data.frame(porpl), file.path(DIR_RE, "tablas", "05_auc_por_pliegue.csv"), row.names = FALSE)
write.csv(TA, file.path(DIR_RE, "tablas", "05_auc_diferencias_pareadas.csv"), row.names = FALSE)

# ---------------------------------------------------------------- (b) verosimilitud predictiva de la fila
gh <- local({ n <- 30; i <- seq_len(n - 1); J <- matrix(0, n, n); J[cbind(i, i + 1)] <- sqrt(i / 2); J[cbind(i + 1, i)] <- sqrt(i / 2)
  e <- eigen(J, symmetric = TRUE); list(x = e$values, w = e$vectors[1, ]^2 * sqrt(pi)) })
I <- nrow(d$Y); J <- ncol(d$Y)
L <- data.frame(i = rep(seq_len(I), J), j = rep(seq_len(J), each = I), y = as.vector(d$Y), id = rep(d$X$id, J), hecho = rep(d$X$hecho, J),
                medio = factor(rep(d$medios, each = I), levels = d$medios), fo = fo)
Lo <- L[!is.na(L$y), ]
form <- list(M1 = y ~ 0 + medio, M2 = y ~ 0 + medio + (1 | id), M4s = y ~ 0 + medio + (1 | id) + (1 | hecho))
ll_fila <- matrix(NA_real_, I, length(form) + 1, dimnames = list(NULL, c("M0", names(form))))
pf <- unique(fo[!is.na(fo)])
for (k in sort(pf)) {
  tr <- Lo[Lo$fo != k, ]; te_v <- unique(Lo$i[Lo$fo == k])
  p0 <- mean(tr$y)
  for (i in te_v) { yi <- d$Y[i, ]; o <- !is.na(yi); ll_fila[i, "M0"] <- sum(dbinom(yi[o], 1, p0, log = TRUE)) }
  for (nm in names(form)) {
    m <- if (nm == "M1") glm(form[[nm]], binomial, tr) else glmer(form[[nm]], tr, binomial, control = glmerControl(optimizer = "bobyqa"), nAGQ = if (nm == "M2") 10 else 1)
    b <- if (nm == "M1") coef(m) else fixef(m); eta <- b[paste0("medio", d$medios)]
    s2 <- if (nm == "M1") 0 else sum(as.data.frame(VarCorr(m))$vcov)
    for (i in te_v) { yi <- d$Y[i, ]; o <- !is.na(yi)
      if (s2 == 0) { ll_fila[i, nm] <- sum(dbinom(yi[o], 1, plogis(eta[o]), log = TRUE)); next }
      t <- sqrt(2 * s2) * gh$x
      li <- vapply(t, function(tt) sum(dbinom(yi[o], 1, plogis(eta[o] + tt), log = TRUE)), 0)
      mx <- max(li); ll_fila[i, nm] <- mx + log(sum(gh$w * exp(li - mx)) / sqrt(pi)) }
  }
  cat("pliegue", k, format(Sys.time(), "%H:%M:%S"), "\n")
}
tot <- colSums(ll_fila); cat("\n== log-verosimilitud predictiva de fila, suma sobre las 418 víctimas\n"); print(round(tot, 1))
vic_h <- split(seq_len(I), d$X$hecho); set.seed(20261215)
bt <- t(replicate(1000, { s <- unlist(vic_h[sample(names(vic_h), length(vic_h), TRUE)], use.names = FALSE); colSums(ll_fila[s, ]) }))
pp <- list(c("M1", "M0"), c("M2", "M1"), c("M4s", "M2"))
TL <- do.call(rbind, lapply(pp, function(p) { dd <- bt[, p[1]] - bt[, p[2]]
  data.frame(comparacion = paste(p, collapse = " - "), dif_logver = tot[[p[1]]] - tot[[p[2]]], li = quantile(dd, .025), ls = quantile(dd, .975),
             victimas_mejor = sum(ll_fila[, p[1]] > ll_fila[, p[2]]), row.names = NULL) }))
print(TL, digits = 4)
# por grado observado: dónde gana M2
gv <- rowSums(d$Y == 1, na.rm = TRUE); gr <- cut(gv, c(-1, 0, 1, 5, 11), labels = c("0", "1", "2 a 5", "6 o más"))
TG <- aggregate(cbind(M2_menos_M1 = ll_fila[, "M2"] - ll_fila[, "M1"]) ~ gr, FUN = sum); print(TG)
write.csv(data.frame(modelo = names(tot), logver_fila = tot), file.path(DIR_RE, "tablas", "05_logver_fila_total.csv"), row.names = FALSE)
write.csv(TL, file.path(DIR_RE, "tablas", "05_logver_fila_diferencias.csv"), row.names = FALSE)
write.csv(TG, file.path(DIR_RE, "tablas", "05_logver_fila_por_grado.csv"), row.names = FALSE)
