# cuadro de bondad de ajuste por modelo (valores p de Monte Carlo de dos colas, (1 + conteo) / (B + 1)) y tabla de
# predicción fuera de muestra (10 pliegues por celdas). Lee lo que haya en caché.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
d <- cargar_datos()
SUF <- if (VARIANTE == "") "" else paste0("_", VARIANTE)
CUENTA <- c("sin_nota", "seis_o_mas", "sd_victimas", "sd_medios", "nodf_proy", "suma_z2_proy", "pares_z2_proy", "coincidencia_hecho")
CUENTA_SIN_REF <- c("sin_nota", "seis_o_mas", "sd_victimas", "sd_medios", "nodf", "suma_z2", "pares_extremos", "coincidencia_hecho")
lee <- function(f) { f <- file.path(CACHE, f); if (file.exists(f)) readRDS(f) else NULL }
g <- Filter(Negate(is.null), lapply(c("gof_glmm.rds", "gof_hecho.rds", "gof_sbm.rds", "gof_lat.rds", "gof_lat_propio.rds", "gof_ergm.rds", "gof_bayes.rds", "gof_bayes_hecho.rds"), lee))
obs <- g[[1]]$obs
sims <- do.call(c, lapply(g, `[[`, "sims"))
nombres <- c(M0 = "M0 Erdős-Rényi bipartito (una probabilidad)", M1 = "M1 Efecto de medio",
             M2 = "M2 Medio y sociabilidad de víctima", M3 = "M3 M2 con covariables de víctima",
             M4 = "M4 M3 con efecto de hecho", M4h = "M4h Cobertura decidida por hecho", M5 = "M5 Bloques estocásticos (ICL)",
             `M6 E1` = "M6 Espacio latente, distancia d = 1", `M6 E2` = "M6 Espacio latente, distancia d = 2",
             `M6 BL2` = "M6 Espacio latente, bilineal d = 2",
             `M6p d1` = "M6 Espacio latente con sociabilidad, d = 1 (máximo a posteriori)", `M6p d2` = "M6 Espacio latente con sociabilidad, d = 2 (máximo a posteriori)",
             `ERGM E1` = "M7 ERGM: medio y covariables", `ERGM E2` = "M7 ERGM: más gwb1degree",
             `ERGM E3` = "M7 ERGM: más gwb1degree y gwb1dsp",
             B0 = "B0 Bayesiano, sociabilidad sola", B1 = "B1 Bayesiano, covariables y hecho (Se = 1)",
             B2 = "B2 Bayesiano con detección, Se informada por el catálogo externo",
             B3 = "B3 Bayesiano con detección, Se sin información",
             B1h = "B1h Bayesiano por hecho (Se = 1)", B2h = "B2h Bayesiano por hecho con detección, Se informada por el catálogo externo",
             B3h = "B3h Bayesiano por hecho con detección, Se sin información")
# (c): estadísticos que el modelo reproduce por construcción o en esperanza con sus propios parámetros; no cuentan como acierto
con_medio <- function(m) !m %in% c("M0")
con_socv <- function(m) grepl("^M2|^M3|^M4|^B|^M6|^ERGM E2|^ERGM E3", m)
marca_c <- function(m, e) {
  base <- sub(" condicional", "", m); cond <- grepl("condicional", m) || grepl("^M6 E|^M6 BL", m)
  (e == "sd_medios" && con_medio(base)) || (e == "sd_victimas" && con_socv(base)) ||
    (cond && con_socv(base) && e %in% c("sin_nota", "seis_o_mas", "sd_victimas")) ||
    (grepl("^M4h|^B[0-9]h", base) && e == "coincidencia_hecho")
}
filas <- do.call(rbind, lapply(names(sims), function(m) {
  S <- sims[[m]]; p <- valores_p(S, obs)
  # estabilidad del valor p: cinco lotes independientes de 100 redes (equivale a cinco semillas)
  lotes <- split(seq_len(nrow(S)), rep(1:5, length.out = nrow(S)))
  pl <- sapply(lotes, function(ix) valores_p(S[ix, , drop = FALSE], obs))
  data.frame(modelo = m, estadistico = names(obs), observado = obs, media_sim = colMeans(S, na.rm = TRUE),
             q025 = apply(S, 2, quantile, 0.025, na.rm = TRUE), q975 = apply(S, 2, quantile, 0.975, na.rm = TRUE),
             p_dos_colas = p, p_lote_min = apply(pl, 1, min), p_lote_max = apply(pl, 1, max), B = nrow(S),
             c = sapply(names(obs), function(e) marca_c(m, e)))
}))
filas$borde <- filas$p_lote_min <= 0.05 & filas$p_lote_max > 0.05
filas$condicional <- grepl("condicional", filas$modelo)
filas$base <- sub(" condicional", "", filas$modelo)
filas$etiqueta <- ifelse(filas$base %in% names(nombres), nombres[filas$base], filas$base)
filas$etiqueta <- ifelse(filas$condicional, paste(filas$etiqueta, "(condicional)"), filas$etiqueta)
write.csv(filas, file.path(DIR_MOD, paste0("tabla_gof_larga", SUF, ".csv")), row.names = FALSE)
fmt <- function(x, k = 3) formatC(x, format = "f", digits = k, decimal.mark = ",")
filas$celda <- paste0(ifelse(filas$p_dos_colas < 0.002 * 1.01, "≤ 0,004", fmt(filas$p_dos_colas)), ifelse(filas$c, " (c)", ""), ifelse(filas$borde, " *", ""))
ancho <- reshape(filas[, c("etiqueta", "estadistico", "celda")], idvar = "etiqueta", timevar = "estadistico", direction = "wide")
names(ancho) <- sub("celda.", "", names(ancho))
fc <- filas[filas$estadistico %in% (if (is.null(d$ref)) CUENTA_SIN_REF else CUENTA), ]
cuenta <- aggregate(cbind(pasa = (p_dos_colas > 0.05 & !c), evaluables = !c) ~ etiqueta, fc, sum)
ancho <- merge(ancho, cuenta, by = "etiqueta", sort = FALSE)
write.csv(ancho, file.path(DIR_MOD, paste0("tabla_gof_p", SUF, ".csv")), row.names = FALSE)
print(ancho[, c("etiqueta", "pasa", "evaluables")])
print(filas[filas$estadistico %in% c("sin_nota", "seis_o_mas", "sd_victimas", "coincidencia_hecho") & !filas$condicional,
            c("modelo", "estadistico", "media_sim", "q025", "q975", "p_dos_colas", "p_lote_min", "p_lote_max", "c")], digits = 3)

# ---------------------------------------------------------------- predicción fuera de muestra
ok <- !is.na(d$Y); y <- d$Y[ok]
hv_c <- matrix(d$X$hecho, nrow(d$Y), ncol(d$Y))[ok]
auc_rapido <- function(p, y) { r <- rank(p); n1 <- sum(y); n0 <- length(y) - n1; (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
lee_cv <- function(pre) {
  cv <- list()
  x <- lee(paste0(pre, "cv_glmm.rds")); if (!is.null(x)) for (m in colnames(x$pred)) cv[[m]] <- x$pred[, m]
  x <- lee(paste0(pre, "cv_hecho.rds")); if (!is.null(x)) cv[["M4h"]] <- x$pred
  x <- lee(paste0(pre, "cv_sbm.rds")); if (!is.null(x)) cv[["M5"]] <- x$pred
  for (nm in c("E1", "E2", "BL2")) { x <- lee(paste0(pre, "cv_lat_", nm, ".rds")); if (!is.null(x) && x$hasta == 10) cv[[paste("M6", nm)]] <- x$pred }
  for (nm in c("E1", "E2", "E3")) { x <- lee(paste0(pre, "cv_ergm_", nm, ".rds")); if (!is.null(x) && x$hasta == 10) cv[[paste("ERGM", nm)]] <- x$pred }
  x <- lee(paste0(pre, "cv_lat_propio.rds")); if (!is.null(x)) for (m in names(x)) cv[[m]] <- x[[m]]
  x <- lee(paste0(pre, "cv_bayes.rds")); if (!is.null(x)) for (m in names(x)) cv[[m]] <- x[[m]]
  x <- lee(paste0(pre, "cv_bayes_hecho.rds")); if (!is.null(x)) for (m in names(x)) cv[[m]] <- x[[m]]
  Filter(function(p) all(!is.na(p[ok])), cv)
}
# intervalo del 95 % por remuestreo de hechos (200 réplicas; las celdas de un hecho entran o salen juntas)
set.seed(99); hs <- unique(hv_c); idx_h <- split(seq_along(y), hv_c)
boots <- replicate(200, unlist(idx_h[sample(hs, length(hs), replace = TRUE)], use.names = FALSE), simplify = FALSE)
tabla_pred <- function(cv, corte) {
  if (!length(cv)) return(NULL)
  do.call(rbind, lapply(names(cv), function(m) {
    p <- pmin(pmax(cv[[m]][ok], 1e-6), 1 - 1e-6); me <- metricas(p, y)
    bs <- sapply(boots, function(ix) c(auc_rapido(p[ix], y[ix]), precision_promedio(p[ix], y[ix]),
                                       -mean(y[ix] * log(p[ix]) + (1 - y[ix]) * log(1 - p[ix])), mean((p[ix] - y[ix])^2)))
    q <- apply(bs, 1, quantile, c(0.025, 0.975))
    data.frame(corte = corte, modelo = m, etiqueta = ifelse(m %in% names(nombres), nombres[m], m),
               `AUC-ROC` = me[["AUC-ROC"]], auc_lo = q[1, 1], auc_hi = q[2, 1], `AUC-PR` = me[["AUC-PR"]], pr_lo = q[1, 2], pr_hi = q[2, 2],
               `Log-loss` = me[["Log-loss"]], ll_lo = q[1, 3], ll_hi = q[2, 3], Brier = me[["Brier"]], br_lo = q[1, 4], br_hi = q[2, 4],
               check.names = FALSE)
  }))
}
tp <- rbind(tabla_pred(lee_cv(""), "celdas al azar"), tabla_pred(lee_cv("hecho_"), "hechos completos"))
if (is.null(tp)) quit(save = "no")
write.csv(tp, file.path(DIR_MOD, "tabla_prediccion.csv"), row.names = FALSE)
print(tp[, c("corte", "modelo", "AUC-ROC", "auc_lo", "auc_hi", "AUC-PR", "Log-loss", "Brier")], digits = 3)
cat("prevalencia en las celdas observadas:", round(mean(y), 4), "\n")
if (length(unique(tp$corte)) == 2) {
  w <- merge(tp[tp$corte == "celdas al azar", c("modelo", "AUC-ROC")], tp[tp$corte == "hechos completos", c("modelo", "AUC-ROC")], by = "modelo")
  names(w) <- c("modelo", "auc_celdas", "auc_hechos"); w$inflado <- w$auc_celdas - w$auc_hechos
  write.csv(w, file.path(DIR_MOD, "tabla_inflado_auc.csv"), row.names = FALSE); print(w, digits = 3)
}

# ---------------------------------------------------------------- posiciones latentes de los medios (E2) con incertidumbre
x <- lee("posiciones_medios_E2.rds")
if (!is.null(x)) {
  Z <- x$Z; md <- x$medios
  pos <- do.call(rbind, lapply(seq_along(md), function(j) {
    z1 <- Z[, j, 1]; z2 <- Z[, j, 2]; so <- x$soc[, j]
    data.frame(medio = md[j], z1 = mean(z1), z1_lo = quantile(z1, 0.025), z1_hi = quantile(z1, 0.975),
               z2 = mean(z2), z2_lo = quantile(z2, 0.025), z2_hi = quantile(z2, 0.975),
               dist_origen = mean(sqrt(z1^2 + z2^2)), dist_lo = quantile(sqrt(z1^2 + z2^2), 0.025), dist_hi = quantile(sqrt(z1^2 + z2^2), 0.975),
               sociabilidad = mean(so), soc_lo = quantile(so, 0.025), soc_hi = quantile(so, 0.975))
  }))
  # distancia de cada medio al centroide de los demás, por extracción
  dcen <- sapply(seq_along(md), function(j) { c1 <- rowMeans(Z[, -j, 1]); c2 <- rowMeans(Z[, -j, 2]); sqrt((Z[, j, 1] - c1)^2 + (Z[, j, 2] - c2)^2) })
  pos$dist_resto <- colMeans(dcen); pos$dist_resto_lo <- apply(dcen, 2, quantile, 0.025); pos$dist_resto_hi <- apply(dcen, 2, quantile, 0.975)
  write.csv(pos, file.path(DIR_MOD, "posiciones_medios_E2.csv"), row.names = FALSE)
  print(pos[order(-pos$dist_resto), ], digits = 3)
}
