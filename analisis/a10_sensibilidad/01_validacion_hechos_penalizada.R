# Validación por hechos completos con medios que quedan sin positivos en entrenamiento.
#
# Repite la validación de analisis/a03_modelos/modelos_dos_mascaras/guiones/01_modelos_mascara.R (máscara de la red,
# 10 pliegues por hechos con semilla 2026, log-verosimilitud predictiva de la fila retenida con Gauss y Hermite de 30
# nodos, remuestreo de hechos con semillas 20261215 y 20261214) para los modelos M1 (efecto fijo de medio), M2 (más
# heterogeneidad entre víctimas) y M2c (más cercanía regional), y responde:
#   1. cuántos positivos de cada medio quedan en entrenamiento en cada pliegue;
#   2. para el medio que queda sin positivos: qué intercepto estima cada ajuste sin penalizar, si el optimizador
#      convergió, y qué log-probabilidad recibe la fila retenida; cómo cambia con otro criterio de parada;
#   3. la ganancia M2 - M1 y M2c - M2 (suma y por víctima, intervalo por remuestreo de hechos) y las diferencias de AUC
#      agrupado con su intervalo pareado, con una regla común que da estimaciones finitas: penalización cuadrática
#      sobre los efectos de medio, gamma_j ~ N(0, s^2).
#
# Intensidad fijada antes de correr: s = 2,5 en escala logit (la previa normal débil por omisión para coeficientes de
# regresión logística de Gelman y otros, 2008, y de rstanarm); sensibilidad con s = 5 y s = 10. Con unos 380 celdas por
# medio, s = 2,5 mueve el efecto de un medio con positivos en centésimas; solo decide en el medio separado.
# La penalización no toca la cercanía ni la varianza entre víctimas. El ajuste penalizado es propio (máxima
# verosimilitud marginal penalizada con cuadratura de Gauss y Hermite de 30 nodos y BFGS con gradiente analítico).
#
# Uso: Rscript 01_validacion_hechos_penalizada.R   (con MN_REPO fijado o desde dentro del repositorio)
# Opcional: MN_CACHE_ORIGINAL = ruta del 01_simetrica_cv.rds original para comprobar pliegues y filas idénticos.
# Escribe: resultados/sensibilidad/k1_*.csv (solo conteos y agregados; casillas de 1 a 4 como «<5»).
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
suppressMessages(library(lme4))
SAL <- file.path(RESULTADOS, "sensibilidad"); dir.create(SAL, showWarnings = FALSE, recursive = TRUE)
TMP <- Sys.getenv("MN_TMP", file.path(CACHE, "sensibilidad")); dir.create(TMP, showWarnings = FALSE, recursive = TRUE)
hora <- function(...) cat(format(Sys.time(), "%H:%M:%S"), ..., "\n")
menor5 <- function(x) ifelse(x >= 1 & x <= 4, "<5", as.character(x))
escribe <- function(x, nombre) write.csv(x, file.path(SAL, nombre), row.names = FALSE, fileEncoding = "UTF-8")

# ---------------------------------------------------------------- datos (igual que s2_funciones.R, cargar_base)
v <- leer_base("victimas_v10.csv"); v <- v[v$anio %in% 2024:2025, ]
ce <- leer_base("celdas_v10.csv"); ce <- ce[ce$marco == "once medios" & ce$anio %in% 2024:2025, ]
medios <- c("blu", "caracol", "espectador", "heraldo", "vanguardia", "cambio", "infobae",
            "lasilla", "las2orillas", "colombiainforma", "verdadabierta")
I <- nrow(v); J <- length(medios)
Y <- matrix(NA_integer_, I, J, dimnames = list(v$id_victima, medios))
k <- cbind(match(ce$id_victima, v$id_victima), match(ce$medio, medios)); ok <- !is.na(k[, 1]) & !is.na(k[, 2])
Y[k[ok, ]] <- as.integer(ce$z_corte[ok])
stopifnot(sum(Y == 1, na.rm = TRUE) == 1075, sum(Y == 0, na.rm = TRUE) == 3268, sum(is.na(Y)) == 255)
fecha <- as.Date(v$fecha)
Y[v$anio == 2024 & fecha < as.Date("2024-09-06"), "heraldo"] <- NA          # máscara de la red
stopifnot(sum(Y == 1, na.rm = TRUE) == 1042, sum(Y == 0, na.rm = TRUE) == 3268, sum(is.na(Y)) == 288)
M <- is.na(Y); hecho <- as.character(v$id_hecho)
Rc <- matrix(0, I, J, dimnames = dimnames(Y))
Rc[, "heraldo"] <- as.numeric(v$region == "Caribe"); Rc[, "vanguardia"] <- as.numeric(v$region == "Nororiente"); Rc[is.na(Rc)] <- 0

# pliegues por hechos (s2_funciones.R, pliegues con S2_CORTE = hecho)
set.seed(2026); hs <- unique(hecho); fh <- setNames(sample(rep(seq_len(10), length.out = length(hs))), hs)
fo <- rep(NA_integer_, I * J); Fm <- matrix(fh[hecho], I, J); fo[!M] <- Fm[!M]
fv <- fh[hecho]                                                             # pliegue de cada víctima
orig <- Sys.getenv("MN_CACHE_ORIGINAL", "")
CO <- if (nzchar(orig) && file.exists(orig)) readRDS(orig) else NULL
if (!is.null(CO)) cat("pliegues idénticos a los del cálculo publicado:", identical(as.integer(CO$fo), fo), "\n")

# ---------------------------------------------------------------- 1. positivos por pliegue y medio
P1 <- do.call(rbind, lapply(1:10, function(kk) { tr <- fv != kk
  data.frame(pliegue = kk, medio = medios,
             positivos_entrenamiento = colSums(Y[tr, ] == 1, na.rm = TRUE), negativos_entrenamiento = colSums(Y[tr, ] == 0, na.rm = TRUE),
             positivos_prueba = colSums(Y[!tr, , drop = FALSE] == 1, na.rm = TRUE), negativos_prueba = colSums(Y[!tr, , drop = FALSE] == 0, na.rm = TRUE),
             row.names = NULL) }))
cat("\naristas por medio en el núcleo (máscara de la red):\n"); print(colSums(Y == 1, na.rm = TRUE))
sep <- P1[P1$positivos_entrenamiento == 0, ]
cat("pares pliegue y medio sin positivos en entrenamiento:", nrow(sep), "\n"); print(sep)
P1s <- P1; for (cc in c("positivos_entrenamiento", "positivos_prueba")) P1s[[cc]] <- menor5(P1s[[cc]])
escribe(P1s, "k1_positivos_por_pliegue_y_medio.csv")

# ---------------------------------------------------------------- cuadratura y log-verosimilitud de la fila (como el original)
gh <- local({ n <- 30; i <- seq_len(n - 1); Jm <- matrix(0, n, n); Jm[cbind(i, i + 1)] <- sqrt(i / 2); Jm[cbind(i + 1, i)] <- sqrt(i / 2)
  e <- eigen(Jm, symmetric = TRUE); list(x = e$values, w = e$vectors[1, ]^2 * sqrt(pi)) })
ll_fila <- function(yi, etai, s2) {
  o <- !is.na(yi); y <- yi[o]; e <- etai[o]
  if (s2 == 0) return(sum(dbinom(y, 1, plogis(e), log = TRUE)))
  li <- vapply(sqrt(2 * s2) * gh$x, function(t) sum(dbinom(y, 1, plogis(e + t), log = TRUE)), 0)
  mx <- max(li); mx + log(sum(gh$w * exp(li - mx)) / sqrt(pi))
}

# ---------------------------------------------------------------- ajuste penalizado propio
# parámetros: gamma (J), beta (si cercania), log sigma (si heterogeneidad). Penalización -sum(gamma^2) / (2 s^2).
ajusta_pen <- function(Ytr, cercania, hetero, s = 2.5, inicio = NULL) {
  O <- !is.na(Ytr); Y0 <- Ytr; Y0[!O] <- 0
  nodos <- if (hetero) gh$x else 0; pesos <- if (hetero) gh$w / sqrt(pi) else 1
  desarma <- function(p) list(g = p[1:J], b = if (cercania) p[J + 1] else 0, ls = if (hetero) p[length(p)] else -Inf)
  calc <- function(p) {
    q <- desarma(p); eta <- matrix(q$g, I, J, byrow = TRUE) + q$b * Rc; sg <- exp(q$ls)
    tq <- if (hetero) sqrt(2) * sg * nodos else 0
    Lq <- matrix(0, I, length(tq)); Rq <- vector("list", length(tq))
    for (a in seq_along(tq)) { Pa <- plogis(eta + tq[a])
      Lq[, a] <- rowSums(O * (Y0 * log(Pa) + (1 - Y0) * log1p(-Pa))); Rq[[a]] <- O * (Y0 - Pa) }
    A <- sweep(Lq, 2, log(pesos), "+"); mx <- apply(A, 1, max); ll <- mx + log(rowSums(exp(A - mx)))
    PI <- exp(A - ll)                                                   # pesos a posteriori de cada nodo
    gg <- numeric(J); gb <- 0; gs <- 0
    for (a in seq_along(tq)) { W <- PI[, a] * Rq[[a]]; gg <- gg + colSums(W); gb <- gb + sum(W * Rc); gs <- gs + sum(rowSums(W) * tq[a]) }
    pen <- if (is.finite(s)) sum(q$g^2) / (2 * s^2) else 0
    gr <- gg - (if (is.finite(s)) q$g / s^2 else 0)
    list(f = sum(ll) - pen, g = c(gr, if (cercania) gb, if (hetero) gs), ll = sum(ll))
  }
  if (is.null(inicio)) { pm <- colMeans(Ytr, na.rm = TRUE); inicio <- c(qlogis(pmin(pmax(pm, 0.01), 0.99)) - if (hetero) 0.5 else 0,
                                                                     if (cercania) 1, if (hetero) log(1.5)) }
  cache <- new.env()
  f <- function(p) { r <- calc(p); cache$g <- r$g; -r$f }
  g <- function(p) { -calc(p)$g }
  op <- optim(inicio, f, g, method = "BFGS", control = list(maxit = 2000, reltol = 1e-13))
  q <- desarma(op$par); r <- calc(op$par)
  list(g = setNames(q$g, medios), b = q$b, s2 = if (hetero) exp(2 * q$ls) else 0, conv = op$convergence, iter = op$counts[["function"]],
       grad_max = max(abs(r$g)), logver = r$ll, par = op$par)
}
eta_de <- function(fit) matrix(fit$g, I, J, byrow = TRUE) + fit$b * Rc

# comprobación del ajuste propio sin penalizar en todos los datos frente a lme4
L <- data.frame(i = rep(seq_len(I), J), j = rep(seq_len(J), each = I), y = as.vector(Y), id = rep(v$id_victima, J),
                medio = factor(rep(medios, each = I), levels = medios), cerc = as.vector(Rc))
form <- list(M1 = y ~ 0 + medio, M2 = y ~ 0 + medio + (1 | id), M2c = y ~ 0 + medio + cerc + (1 | id))
aj_lme4 <- function(nm, datos, opt = "bobyqa", ctl_glm = glm.control()) {
  av <- character(0)
  m <- withCallingHandlers(
    if (nm == "M1") glm(form[[nm]], binomial, datos, control = ctl_glm) else
      glmer(form[[nm]], datos, binomial, control = glmerControl(optimizer = opt), nAGQ = 10),
    warning = function(w) { av <<- c(av, conditionMessage(w)); invokeRestart("muffleWarning") })
  attr(m, "avisos") <- paste(av, collapse = " | "); m
}
lme_fit <- function(m) {                                                    # a la forma de ajusta_pen
  b <- if (inherits(m, "glmerMod")) fixef(m) else coef(m)
  g <- b[paste0("medio", medios)]; names(g) <- medios
  s2 <- if (inherits(m, "glmerMod")) sum(as.data.frame(VarCorr(m))$vcov) else 0
  list(g = g, b = if ("cerc" %in% names(b)) b[["cerc"]] else 0, s2 = s2)
}
hora("comprobación en todos los datos")
Lo <- L[!is.na(L$y), ]
for (nm in names(form)) { m <- aj_lme4(nm, Lo); p <- ajusta_pen(Y, nm == "M2c", nm != "M1", s = Inf)
  cat(sprintf("%-4s logver lme4 %.3f | propio sin penalizar (GH 30 no adaptativa) %.3f | varianza %.3f frente a %.3f\n",
              nm, as.numeric(logLik(m)), p$logver, lme_fit(m)$s2, p$s2)) }

# ---------------------------------------------------------------- 2 y 3. pliegues: lme4 (como se publicó) y penalizado
VARS <- c("publicado_lme4", "pen_s2.5", "pen_s5", "pen_s10")
SVAL <- c(pen_s2.5 = 2.5, pen_s5 = 5, pen_s10 = 10)
MODS <- c("M1", "M2", "M2c")
llf <- array(NA_real_, c(I, length(MODS), length(VARS)), dimnames = list(NULL, MODS, VARS))
pred <- array(NA_real_, c(I * J, length(MODS), length(VARS)), dimnames = list(NULL, MODS, VARS))
diag_sep <- list()
for (kk in 1:10) {
  tr <- fv != kk; te_v <- which(!tr); te <- which(fo == kk)
  Ytr <- Y; Ytr[!tr, ] <- NA
  Ltr <- Lo[fo[!is.na(L$y)] != kk, ]
  med_sep <- sep$medio[sep$pliegue == kk]
  for (nm in MODS) {
    m <- aj_lme4(nm, Ltr); fl <- lme_fit(m)
    fits <- list(publicado_lme4 = fl)
    for (vv in names(SVAL)) fits[[vv]] <- ajusta_pen(Ytr, nm == "M2c", nm != "M1", s = SVAL[[vv]])
    for (vv in VARS) { E <- eta_de(fits[[vv]])
      for (i in te_v) llf[i, nm, vv] <- ll_fila(Y[i, ], E[i, ], fits[[vv]]$s2)
      pred[te, nm, vv] <- plogis(as.vector(E)[te]) }
    if (length(med_sep)) {
      # mismo modelo con otro criterio de parada (glm más estricto; glmer con Nelder y Mead)
      m2 <- if (nm == "M1") aj_lme4(nm, Ltr, ctl_glm = glm.control(epsilon = 1e-14, maxit = 200)) else aj_lme4(nm, Ltr, opt = "Nelder_Mead")
      fl2 <- lme_fit(m2)
      fits$otro_criterio_lme4 <- fl2
      for (ms in med_sep) {
        vic <- te_v[which(Y[te_v, ms] == 1)]                                 # víctimas retenidas con la arista del medio
        for (vv in names(fits)) { E <- eta_de(fits[[vv]])
          diag_sep[[length(diag_sep) + 1]] <- data.frame(pliegue = kk, medio = ms, modelo = nm, variante = vv,
            intercepto_medio = unname(fits[[vv]]$g[ms]),
            convergencia = if (vv == "publicado_lme4") (if (nm == "M1") paste("glm converged =", m$converged, "; iteraciones", m$iter) else paste("glmer; gradiente relativo máximo", signif(tryCatch(max(abs(with(m@optinfo$derivs, solve(Hessian, gradient)))), error = function(e) NA), 3), "; avisos:", attr(m, "avisos"))) else
                           if (vv == "otro_criterio_lme4") (if (nm == "M1") paste("glm epsilon 1e-14 converged =", m2$converged, "; iteraciones", m2$iter) else paste("glmer Nelder_Mead; avisos:", attr(m2, "avisos"))) else
                           paste("BFGS código", fits[[vv]]$conv, "; gradiente máximo", signif(fits[[vv]]$grad_max, 3)),
            logp_celda_retenida = sum(dbinom(1, 1, plogis(E[vic, ms]), log = TRUE)),
            logver_fila_retenida = sum(vapply(vic, function(i) ll_fila(Y[i, ], E[i, ], fits[[vv]]$s2), 0)),
            victimas_retenidas_con_arista = length(vic), row.names = NULL) }
      }
    }
  }
  hora("pliegue", kk, if (length(med_sep)) paste("(medio sin positivos en entrenamiento:", paste(med_sep, collapse = ", "), ")"))
}
stopifnot(!anyNA(llf))
saveRDS(list(llf = llf, pred = pred, fo = fo), file.path(TMP, "k1_validacion_LOCAL.rds"))
if (!is.null(CO)) cat("filas publicadas reproducidas (máx. diferencia absoluta M1, M2, M2c):",
                      signif(max(abs(CO$llf[, MODS] - llf[, , "publicado_lme4"])), 3), "\n")
DS <- do.call(rbind, diag_sep); op <- options(width = 250); print(DS); options(op)
escribe(DS, "k1_medio_sin_positivos.csv")

# ---------------------------------------------------------------- ganancia, AUC e intervalos
y <- as.vector(Y); okc <- !is.na(y)
auc <- function(p, y) { if (length(unique(p)) == 1) return(0.5); r <- rank(p); n1 <- sum(y); n0 <- length(y) - n1; (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
vic_h <- split(seq_len(I), hecho); set.seed(20261215)
bsel <- replicate(1000, sample(names(vic_h), length(vic_h), TRUE), simplify = FALSE)
hecho_celda <- rep(hecho, J)[okc]; yk <- y[okc]; idx_h <- split(seq_along(yk), hecho_celda); set.seed(20261214)
bsa <- replicate(1000, unlist(idx_h[sample(names(idx_h), length(idx_h), TRUE)], use.names = FALSE), simplify = FALSE)
comps <- list(c("M2", "M1"), c("M2c", "M2"))
TT <- do.call(rbind, lapply(VARS, function(vv) do.call(rbind, lapply(comps, function(p) {
  d_i <- llf[, p[1], vv] - llf[, p[2], vv]
  bt <- vapply(bsel, function(s) sum(d_i[unlist(vic_h[s], use.names = FALSE)]), 0)
  Pk <- pred[okc, , vv]; a1 <- auc(Pk[, p[1]], yk); a2 <- auc(Pk[, p[2]], yk)
  ba <- vapply(bsa, function(s) auc(Pk[s, p[1]], yk[s]) - auc(Pk[s, p[2]], yk[s]), 0)
  am <- vapply(1:10, function(kk) { s <- okc & fo %in% kk; c(auc(pred[s, p[1], vv], y[s]), auc(pred[s, p[2], vv], y[s])) }, numeric(2))
  data.frame(variante = vv, comparacion = paste(p, collapse = " - "),
             ganancia_total = sum(d_i), li = quantile(bt, .025), ls = quantile(bt, .975),
             por_victima = sum(d_i) / I, por_victima_li = quantile(bt, .025) / I, por_victima_ls = quantile(bt, .975) / I,
             victimas_mejor = sum(d_i > 0),
             auc_agrupado_1 = a1, auc_agrupado_2 = a2, dif_auc = a1 - a2, dif_auc_li = quantile(ba, .025), dif_auc_ls = quantile(ba, .975),
             auc_media_pliegues_1 = mean(am[1, ]), auc_media_pliegues_2 = mean(am[2, ]), row.names = NULL) }))))
op <- options(width = 250); print(TT, digits = 4); options(op)
escribe(TT, "k1_ganancia_y_auc.csv")
hora("fin")
