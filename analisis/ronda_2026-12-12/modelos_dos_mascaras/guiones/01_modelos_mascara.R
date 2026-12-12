# G1, paso 01: la familia de modelos M0 a M4 y M4h, y el modelo nuevo M2 más cercanía regional (con y sin efecto de
# hecho), con una máscara de celdas sin observar dada. Reúne en un solo guion lo que hacían la etapa de modelos (s2_01_glmm.R,
# s2_01b_hecho.R, s2_06_cuadro.R, con S2_CORTE=hecho) y F9 (05_modelos_validacion.R), sin modificar ninguno:
#   (a) ajuste en todos los datos: AIC, BIC, log-verosimilitud y diagnóstico de convergencia (ajuste singular, mensajes
#       de lme4, gradiente relativo máximo y, para los modelos nuevos, reajuste con un segundo optimizador);
#   (b) bondad de ajuste: 500 redes simuladas por modelo (marginal: víctimas y hechos nuevos del efecto aleatorio), con
#       los estadísticos de S2 más la cercanía (aristas de El Heraldo y Vanguardia hacia víctimas de su región);
#   (c) validación por hechos completos en 10 pliegues (semilla 2026, los mismos hechos en cada pliegue con las dos
#       máscaras): AUC por pliegue, agrupado y pareado con remuestreo de hechos (1 000 réplicas, semilla 20261214);
#   (d) log-verosimilitud predictiva de la fila completa de cada víctima retenida (integrando su efecto aleatorio con
#       Gauss y Hermite de 30 nodos; con efecto de hecho, la varianza total) y del bloque completo de cada hecho retenido
#       (integral anidada: efecto del hecho afuera, efecto de cada víctima adentro). Diferencias pareadas con remuestreo
#       de hechos (1 000 réplicas, semilla 20261215).
# Cercanía: r_ij = 1 si el medio j es El Heraldo y la víctima es de la región Caribe, o Vanguardia y Nororiente (la
# definición principal de F9/03_cercania.R). M2c: logit p_ij = gamma_j + beta r_ij + theta_i. M2ch: más un efecto de hecho.
# Uso: Rscript 01_modelos_mascara.R <simetrica|actual>
# Salidas: tablas/01_<mascara>_*.csv, salidas/01_<mascara>.txt (registro), cache_LOCAL/01_<mascara>_*.rds
Sys.setenv(S2_DATOS = "", S2_CORTE = "hecho")
source("<raiz_de_trabajo>/<carpeta_modelos_previos>/s2_funciones.R")
suppressMessages(library(lme4))
G1 <- file.path(MN, "<carpeta_de_estudios_2>/modelos_dos_mascaras")
MASC <- commandArgs(TRUE)[1]; stopifnot(MASC %in% c("simetrica", "actual"))
dir.create(file.path(G1, "cache_LOCAL"), showWarnings = FALSE)
tab <- function(x, nombre) write.csv(x, file.path(G1, "tablas", paste0("01_", MASC, "_", nombre, ".csv")), row.names = FALSE, fileEncoding = "UTF-8")
hora <- function(...) cat(format(Sys.time(), "%H:%M:%S"), ..., "\n")

# ---------------------------------------------------------------- datos y máscara
d <- cargar_datos()
v <- read.csv(file.path(MN, "02_datos/base_v12_ampliada/victimas_v10.csv"), stringsAsFactors = FALSE, encoding = "UTF-8")
mv <- match(d$X$id, v$id_victima); stopifnot(!anyNA(mv))
fecha <- as.Date(v$fecha[mv]); region <- v$region[mv]
if (MASC == "simetrica") {
  k <- d$X$anio == 2024 & fecha < as.Date("2024-09-06")
  cat("El Heraldo, víctimas de 2024 antes del 6 de septiembre:", sum(k), "; unos que pasan a sin observar:", sum(d$Y[k, "heraldo"] == 1, na.rm = TRUE),
      "; ceros:", sum(d$Y[k, "heraldo"] == 0, na.rm = TRUE), "\n")
  d$Y[k, "heraldo"] <- NA
}
d$M <- is.na(d$Y)
cuenta <- c(unos = sum(d$Y == 1, na.rm = TRUE), ceros = sum(d$Y == 0, na.rm = TRUE), sin_observar = sum(d$M), observadas = sum(!d$M))
print(cuenta)
if (MASC == "simetrica") stopifnot(cuenta[["unos"]] == 1042, cuenta[["ceros"]] == 3268, cuenta[["sin_observar"]] == 288) else
  stopifnot(cuenta[["unos"]] == 1075, cuenta[["ceros"]] == 3268, cuenta[["sin_observar"]] == 255)
I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
Rc <- matrix(0, I, J, dimnames = dimnames(d$Y))
Rc[, "heraldo"] <- as.numeric(region == "Caribe"); Rc[, "vanguardia"] <- as.numeric(region == "Nororiente"); Rc[is.na(Rc)] <- 0
cat("celdas con r = 1:", sum(Rc), "; observadas:", sum(Rc[!d$M]), "; con nota:", sum(Rc[!d$M] * d$Y[!d$M]), "\n")
L <- largo(d); L$cerc <- as.vector(Rc); Lo <- L[!is.na(L$y), ]
cov <- "pdet + rural + firmante + a2025 + colectivo + mujer + sexo_nd"
form <- list(
  M0 = y ~ 1,
  M1 = y ~ 0 + medio,
  M2 = y ~ 0 + medio + (1 | id),
  M3 = as.formula(paste("y ~ 0 + medio +", cov, "+ (1 | id)")),
  M4 = as.formula(paste("y ~ 0 + medio +", cov, "+ (1 | id) + (1 | hecho)")),
  M4s = y ~ 0 + medio + (1 | id) + (1 | hecho),
  M2c = y ~ 0 + medio + cerc + (1 | id),
  M2ch = y ~ 0 + medio + cerc + (1 | id) + (1 | hecho))
ajusta <- function(f, datos, opt = "bobyqa") {
  if (length(lme4::findbars(f)) == 0) glm(f, binomial, datos) else
    glmer(f, datos, binomial, control = glmerControl(optimizer = opt), nAGQ = if (length(lme4::findbars(f)) == 1) 10 else 1)
}
# ajuste con registro de avisos
ajusta_reg <- function(f, datos, opt = "bobyqa") {
  av <- character(0)
  m <- withCallingHandlers(tryCatch(ajusta(f, datos, opt), error = function(e) { av <<- c(av, paste("ERROR:", conditionMessage(e))); NULL }),
                           warning = function(w) { av <<- c(av, conditionMessage(w)); invokeRestart("muffleWarning") })
  list(m = m, avisos = av)
}
diag_conv <- function(m, avisos) {
  if (is.null(m)) return(data.frame(singular = NA, grad_rel_max = NA, mensajes = paste(avisos, collapse = " | ")))
  if (!inherits(m, "glmerMod")) return(data.frame(singular = FALSE, grad_rel_max = NA, mensajes = paste(c(if (!m$converged) "glm no convergió", avisos), collapse = " | ")))
  dv <- m@optinfo$derivs
  gr <- tryCatch(max(abs(with(dv, solve(Hessian, gradient)))), error = function(e) NA_real_)
  data.frame(singular = isSingular(m), grad_rel_max = gr,
             mensajes = paste(c(m@optinfo$conv$lme4$messages, avisos), collapse = " | "))
}

# ---------------------------------------------------------------- (a) ajuste en todos los datos
hora("ajuste en todos los datos")
fr <- lapply(form, ajusta_reg, datos = Lo); fits <- lapply(fr, `[[`, "m")
IC <- do.call(rbind, lapply(names(fits), function(nm) { m <- fits[[nm]]
  vc <- if (inherits(m, "glmerMod")) as.data.frame(VarCorr(m)) else NULL
  cbind(data.frame(mascara = MASC, modelo = nm, AIC = AIC(m), BIC = BIC(m), logLik = as.numeric(logLik(m)), parametros = attr(logLik(m), "df"),
                   var_victima = if (is.null(vc)) NA else sum(vc$vcov[vc$grp == "id"]), var_hecho = if (is.null(vc)) NA else sum(vc$vcov[vc$grp == "hecho"]),
                   beta_cerc = if ("cerc" %in% names(if (inherits(m, "glmerMod")) fixef(m) else coef(m))) fixef(m)[["cerc"]] else NA,
                   ee_cerc = if (inherits(m, "glmerMod") && "cerc" %in% names(fixef(m))) sqrt(diag(vcov(m)))[["cerc"]] else NA),
        diag_conv(m, fr[[nm]]$avisos)) }))
IC$OR_cerc <- exp(IC$beta_cerc); IC$OR_cerc_li <- exp(IC$beta_cerc - 1.96 * IC$ee_cerc); IC$OR_cerc_ls <- exp(IC$beta_cerc + 1.96 * IC$ee_cerc)
# segundo optimizador para los modelos nuevos y M4 (dos efectos aleatorios, Laplace)
seg <- do.call(rbind, lapply(c("M2", "M4", "M2c", "M2ch"), function(nm) { r <- ajusta_reg(form[[nm]], Lo, "Nelder_Mead"); m2 <- r$m
  data.frame(modelo = nm, logLik_bobyqa = as.numeric(logLik(fits[[nm]])), logLik_NM = if (is.null(m2)) NA else as.numeric(logLik(m2)),
             beta_cerc_NM = if (!is.null(m2) && "cerc" %in% names(fixef(m2))) fixef(m2)[["cerc"]] else NA,
             var_victima_NM = if (is.null(m2)) NA else sum(as.data.frame(VarCorr(m2))$vcov[as.data.frame(VarCorr(m2))$grp == "id"]),
             avisos_NM = paste(r$avisos, collapse = " | ")) }))
op <- options(width = 250); print(IC[, setdiff(names(IC), "mensajes")], digits = 5); print(IC[, c("modelo", "mensajes")]); print(seg, digits = 6); options(op)
tab(IC, "ajuste"); tab(seg, "segundo_optimizador")

# ---------------------------------------------------------------- (b) bondad de ajuste
est <- function(R) { R0 <- R; R0[d$M] <- 0L; c(estad(R, d), cercania = sum(R0 * Rc)) }
obs <- est(ifelse(d$M, 0L, d$Y)); print(round(obs, 4))
eta_fijo <- function(m, LL = L) {
  X <- model.matrix(delete.response(terms(lme4::nobars(formula(m)))), LL)
  b <- if (inherits(m, "glmerMod")) fixef(m) else coef(m)
  b <- b[colnames(X)]; b[is.na(b)] <- 0
  matrix(X %*% b, I, J)
}
gof_P <- function(Parr, semilla = 7) { set.seed(semilla)
  t(sapply(seq_len(dim(Parr)[3]), function(b) { P <- Parr[, , b]; est(matrix(rbinom(length(P), 1, P), nrow(P))) })) }
hv <- as.integer(factor(d$X$hecho)); H <- max(hv)
sims <- list()
for (nm in setdiff(names(fits), "M4s")) {
  m <- fits[[nm]]; E <- eta_fijo(m); set.seed(11); P <- array(NA_real_, c(I, J, B))
  if (inherits(m, "glmerMod")) {
    vc <- as.data.frame(VarCorr(m)); su <- vc$sdcor[vc$grp == "id"]; sh <- if (any(vc$grp == "hecho")) vc$sdcor[vc$grp == "hecho"] else 0
    for (b in seq_len(B)) { u <- rnorm(I, 0, su); h <- rnorm(H, 0, sh)[hv]; P[, , b] <- plogis(E + u + h) }
  } else for (b in seq_len(B)) P[, , b] <- plogis(E)
  sims[[nm]] <- gof_P(P); hora("bondad de ajuste", nm)
}
# M4h (copia de s2_01b_hecho.R): red hecho por medio, las víctimas heredan la fila
agrega <- function(Y) { Yh <- matrix(NA_integer_, H, J)
  for (j in 1:J) Yh[, j] <- tapply(Y[, j], hv, function(x) if (all(is.na(x))) NA_integer_ else as.integer(any(x == 1, na.rm = TRUE))); Yh }
pri <- match(seq_len(H), hv); Xh <- d$X[pri, ]; Xh$colectivo <- as.integer(tabulate(hv)[seq_len(H)] > 1)
Xh$firmante <- as.integer(tapply(d$X$firmante, hv, max)); Xh$mujer <- as.integer(tapply(d$X$mujer, hv, max))
largo_h <- function(Yh) { Lh <- data.frame(k = rep(seq_len(H), J), j = rep(seq_len(J), each = H), y = as.vector(Yh))
  Lh <- cbind(Lh, Xh[Lh$k, c("firmante", "colectivo", "mujer", "sexo_nd", "pdet", "rural", "a2025")])
  Lh$hecho <- factor(Lh$k); Lh$medio <- factor(d$medios[Lh$j], levels = d$medios); Lh }
f4h <- as.formula(paste("y ~ 0 + medio +", cov, "+ (1 | hecho)"))
Lh <- largo_h(agrega(d$Y)); r4h <- ajusta_reg(f4h, Lh[!is.na(Lh$y), ]); fit4h <- r4h$m
cat("M4h: celdas hecho por medio observadas", sum(!is.na(Lh$y)), "unos", sum(Lh$y == 1, na.rm = TRUE), "\n")
IC4h <- cbind(data.frame(mascara = MASC, modelo = "M4h", AIC = AIC(fit4h), BIC = BIC(fit4h), logLik = as.numeric(logLik(fit4h)), parametros = attr(logLik(fit4h), "df"),
                         var_hecho = as.data.frame(VarCorr(fit4h))$vcov[1]), diag_conv(fit4h, r4h$avisos))
print(IC4h); tab(IC4h, "ajuste_M4h")
Xm <- model.matrix(delete.response(terms(lme4::nobars(f4h))), Lh); bb <- fixef(fit4h)[colnames(Xm)]; bb[is.na(bb)] <- 0
E4 <- matrix(Xm %*% bb, H, J); su4 <- as.data.frame(VarCorr(fit4h))$sdcor[1]
set.seed(11); Pm <- array(NA_real_, c(H, J, B)); for (b in 1:B) Pm[, , b] <- plogis(E4 + rnorm(H, 0, su4))
set.seed(7); sims[["M4h"]] <- t(sapply(seq_len(B), function(b) { P <- Pm[, , b]; Rh <- matrix(rbinom(length(P), 1, P), H); est(Rh[hv, ]) }))
GOF <- do.call(rbind, lapply(names(sims), function(m) { S <- sims[[m]]
  data.frame(mascara = MASC, modelo = m, estadistico = names(obs), observado = obs, media_sim = colMeans(S, na.rm = TRUE),
             q025 = apply(S, 2, quantile, 0.025, na.rm = TRUE), q975 = apply(S, 2, quantile, 0.975, na.rm = TRUE),
             p_dos_colas = valores_p(S, obs), B = nrow(S), row.names = NULL) }))
tab(GOF, "bondad_ajuste")
op <- options(width = 250)
print(reshape(GOF[GOF$estadistico %in% c("sin_nota", "seis_o_mas", "nodf_proy", "coincidencia_hecho", "suma_z2", "cercania"), c("modelo", "estadistico", "media_sim")],
              idvar = "modelo", timevar = "estadistico", direction = "wide"), digits = 4)
print(reshape(GOF[GOF$estadistico %in% c("sin_nota", "seis_o_mas", "nodf_proy", "coincidencia_hecho", "suma_z2", "cercania"), c("modelo", "estadistico", "p_dos_colas")],
              idvar = "modelo", timevar = "estadistico", direction = "wide"), digits = 3)
options(op)
pr <- d$pares; okp <- !d$M[pr[, 1], ] & !d$M[pr[, 2], ]
iguales <- rowSums((d$Y[pr[, 1], ] == d$Y[pr[, 2], ]) | !okp, na.rm = TRUE) == J
cat("pares de víctimas del mismo hecho:", nrow(pr), "; con patrón observado idéntico:", sum(iguales), "; hechos colectivos:", length(unique(d$X$hecho[pr[, 1]])), "\n")

# ---------------------------------------------------------------- (c) y (d) validación por hechos completos
fo <- pliegues(d)
if (MASC == "actual") { cvS2 <- readRDS(file.path(CACHE0, "hecho_cv_glmm.rds")); cat("pliegues idénticos a los de S2:", identical(fo, cvS2$fo), "\n") }
gh <- local({ n <- 30; i <- seq_len(n - 1); Jm <- matrix(0, n, n); Jm[cbind(i, i + 1)] <- sqrt(i / 2); Jm[cbind(i + 1, i)] <- sqrt(i / 2)
  e <- eigen(Jm, symmetric = TRUE); list(x = e$values, w = e$vectors[1, ]^2 * sqrt(pi)) })
# log p(fila i | eta, desplazamiento) integrando el efecto de la víctima con varianza s2 (vector de desplazamientos dh)
ll_fila_desp <- function(yi, etai, s2, dh = 0) {
  o <- !is.na(yi); y <- yi[o]; e <- etai[o]
  vapply(dh, function(h) {
    if (s2 == 0) return(sum(dbinom(y, 1, plogis(e + h), log = TRUE)))
    li <- vapply(sqrt(2 * s2) * gh$x, function(t) sum(dbinom(y, 1, plogis(e + h + t), log = TRUE)), 0)
    mx <- max(li); mx + log(sum(gh$w * exp(li - mx)) / sqrt(pi)) }, 0)
}
lse <- function(a, w) { mx <- max(a); mx + log(sum(w * exp(a - mx))) }
MOD_LL <- c("M0", "M1", "M2", "M3", "M4", "M4s", "M2c", "M2ch")
MOD_CV <- c("M0", "M1", "M2", "M3", "M4", "M2c", "M2ch")
pred <- matrix(NA_real_, length(d$Y), length(MOD_CV) + 1, dimnames = list(NULL, c(MOD_CV, "M4h")))
llf <- matrix(NA_real_, I, length(MOD_LL), dimnames = list(NULL, MOD_LL))
hechos <- unique(d$X$hecho); llb <- matrix(NA_real_, length(hechos), length(MOD_LL), dimnames = list(hechos, MOD_LL))
convCV <- list()
for (k in 1:10) {
  tr <- Lo[fo[!is.na(L$y)] != k, ]; te <- which(fo == k)
  te_v <- sort(unique(((te - 1) %% I) + 1)); te_h <- unique(d$X$hecho[te_v])
  for (nm in MOD_LL) {
    r <- ajusta_reg(form[[nm]], tr); m <- r$m
    convCV[[length(convCV) + 1]] <- cbind(data.frame(pliegue = k, modelo = nm), diag_conv(m, r$avisos))
    if (is.null(m)) next
    if (nm %in% MOD_CV) pred[te, nm] <- if (inherits(m, "glmerMod")) predict(m, newdata = L[te, ], type = "response", allow.new.levels = TRUE) else
      predict(m, newdata = L[te, ], type = "response")
    Eta <- eta_fijo(m)
    vc <- if (inherits(m, "glmerMod")) as.data.frame(VarCorr(m)) else data.frame(grp = character(0), vcov = numeric(0))
    su2 <- sum(vc$vcov[vc$grp == "id"]); sh2 <- sum(vc$vcov[vc$grp == "hecho"])
    for (i in te_v) llf[i, nm] <- ll_fila_desp(d$Y[i, ], Eta[i, ], su2 + sh2)
    for (h in te_h) { iv <- which(d$X$hecho == h)
      llb[h, nm] <- if (sh2 == 0) sum(vapply(iv, function(i) ll_fila_desp(d$Y[i, ], Eta[i, ], su2), 0)) else {
        dh <- sqrt(2 * sh2) * gh$x
        a <- Reduce(`+`, lapply(iv, function(i) ll_fila_desp(d$Y[i, ], Eta[i, ], su2, dh)))
        lse(a, gh$w / sqrt(pi)) } }
  }
  # M4h (copia de s2_01b_hecho.R): se agrega solo con las celdas de entrenamiento
  Yk <- d$Y; Yk[te] <- NA; Lk <- largo_h(agrega(Yk))
  r <- ajusta_reg(f4h, Lk[!is.na(Lk$y), ]); fk <- r$m
  convCV[[length(convCV) + 1]] <- cbind(data.frame(pliegue = k, modelo = "M4h"), diag_conv(fk, r$avisos))
  # (S2 ajustó M4h en los pliegues con nAGQ = 1; aquí con 10, como en el ajuste completo; diferencia despreciable)
  Pk <- matrix(predict(fk, newdata = Lk, type = "response", allow.new.levels = TRUE), H, J)[hv, ]
  pred[te, "M4h"] <- Pk[te]
  hora("pliegue", k)
}
saveRDS(list(pred = pred, fo = fo, y = as.vector(d$Y), llf = llf, llb = llb), file.path(G1, "cache_LOCAL", paste0("01_", MASC, "_cv.rds")))
CC <- do.call(rbind, convCV); tab(CC, "convergencia_pliegues")
cat("\n== convergencia en los pliegues: ajustes singulares y con mensajes, por modelo\n")
print(aggregate(cbind(singular = singular, con_mensaje = nchar(mensajes) > 0) ~ modelo, CC, sum))

# AUC
y <- as.vector(d$Y); ok <- !is.na(y)
auc <- function(p, y) { if (length(unique(p)) == 1) return(0.5); r <- rank(p); n1 <- sum(y); n0 <- length(y) - n1; (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0) }
porpl <- t(vapply(1:10, function(k) { s <- ok & fo %in% k; c(pliegue = k, celdas = sum(s), prevalencia = mean(y[s]),
  vapply(colnames(pred), function(m) auc(pred[s, m], y[s]), 0)) }, numeric(3 + ncol(pred))))
agr <- vapply(colnames(pred), function(m) auc(pred[ok, m], y[ok]), 0)
AUC <- data.frame(mascara = MASC, modelo = colnames(pred), auc_media_pliegues = colMeans(porpl[, colnames(pred)]), auc_agrupado = agr, row.names = NULL)
print(AUC, digits = 4); tab(as.data.frame(porpl), "auc_por_pliegue"); tab(AUC, "auc")
hecho_celda <- rep(d$X$hecho, J)[ok]; Pk <- pred[ok, ]; yk <- y[ok]
idx_h <- split(seq_along(yk), hecho_celda); set.seed(20261214)
bs <- t(replicate(1000, { s <- unlist(idx_h[sample(names(idx_h), length(idx_h), TRUE)], use.names = FALSE); vapply(colnames(Pk), function(m) auc(Pk[s, m], yk[s]), 0) }))
pares <- list(c("M1", "M0"), c("M2", "M1"), c("M3", "M2"), c("M4", "M2"), c("M4h", "M2"), c("M2c", "M2"), c("M2ch", "M2c"), c("M2ch", "M2"))
TA <- do.call(rbind, lapply(pares, function(pp) { dd <- bs[, pp[1]] - bs[, pp[2]]
  data.frame(mascara = MASC, comparacion = paste(pp, collapse = " - "), dif_auc = agr[[pp[1]]] - agr[[pp[2]]], li = quantile(dd, .025), ls = quantile(dd, .975), row.names = NULL) }))
print(TA, digits = 3); tab(TA, "auc_diferencias")

# log-verosimilitud predictiva de la fila y del bloque del hecho
stopifnot(!anyNA(llf), !anyNA(llb))
totf <- colSums(llf); totb <- colSums(llb)
cat("\n== log-verosimilitud predictiva, suma de filas (418 víctimas) y de bloques (", length(hechos), "hechos)\n"); print(round(rbind(fila = totf, bloque = totb), 1))
vic_h <- split(seq_len(I), d$X$hecho); set.seed(20261215)
bsel <- replicate(1000, sample(names(vic_h), length(vic_h), TRUE), simplify = FALSE)
btf <- t(vapply(bsel, function(s) colSums(llf[unlist(vic_h[s], use.names = FALSE), ]), numeric(ncol(llf))))
btb <- t(vapply(bsel, function(s) colSums(llb[s, , drop = FALSE]), numeric(ncol(llb))))
pp <- list(c("M1", "M0"), c("M2", "M1"), c("M3", "M2"), c("M4", "M3"), c("M4s", "M2"), c("M2c", "M2"), c("M2ch", "M2c"), c("M2ch", "M2"))
TL <- do.call(rbind, lapply(pp, function(p) {
  df <- btf[, p[1]] - btf[, p[2]]; db <- btb[, p[1]] - btb[, p[2]]
  data.frame(mascara = MASC, comparacion = paste(p, collapse = " - "),
             fila_dif = totf[[p[1]]] - totf[[p[2]]], fila_li = quantile(df, .025), fila_ls = quantile(df, .975),
             fila_victimas_mejor = sum(llf[, p[1]] > llf[, p[2]]),
             bloque_dif = totb[[p[1]]] - totb[[p[2]]], bloque_li = quantile(db, .025), bloque_ls = quantile(db, .975),
             bloque_hechos_mejor = sum(llb[, p[1]] > llb[, p[2]]), row.names = NULL) }))
op <- options(width = 250); print(TL, digits = 4); options(op)
tab(data.frame(mascara = MASC, modelo = names(totf), logver_fila = totf, logver_bloque = totb), "logver_total"); tab(TL, "logver_diferencias")
# dónde gana la cercanía: víctimas de la región de un diario regional frente al resto
regv <- rowSums(Rc) > 0
cat("M2c - M2 por fila: víctimas del Caribe o del Nororiente", round(sum(llf[regv, "M2c"] - llf[regv, "M2"]), 1), "(", sum(regv), "víctimas ); resto",
    round(sum(llf[!regv, "M2c"] - llf[!regv, "M2"]), 1), "\n")
gv <- rowSums(d$Y == 1, na.rm = TRUE); gr <- cut(gv, c(-1, 0, 1, 5, 11), labels = c("0", "1", "2 a 5", "6 o más"))
TG <- aggregate(cbind(M2_menos_M1 = llf[, "M2"] - llf[, "M1"], M2c_menos_M2 = llf[, "M2c"] - llf[, "M2"]) ~ gr, FUN = sum)
TG$victimas <- as.vector(table(gr)); print(TG); tab(TG, "logver_por_grado")
hora("fin")
