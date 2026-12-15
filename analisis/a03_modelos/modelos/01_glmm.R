# M0 a M4 (Bernoulli, efecto de medio, sociabilidad de víctima, covariables, efecto de hecho).
# Celdas sin observar fuera de la verosimilitud. Bondad de ajuste con 500 redes simuladas (marginal: víctimas y hechos
# nuevos sacados de la distribución del efecto aleatorio; condicional: con los efectos estimados) y validación cruzada
# por celdas en 10 pliegues.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages(library(lme4))
d <- cargar_datos(); L <- largo(d); Lo <- L[!is.na(L$y), ]
I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
form <- list(
  M0 = y ~ 1,
  M1 = y ~ 0 + medio,
  M2 = y ~ 0 + medio + (1 | id),
  M3 = y ~ 0 + medio + pdet + rural + firmante + a2025 + colectivo + mujer + sexo_nd + (1 | id),
  M4 = y ~ 0 + medio + pdet + rural + firmante + a2025 + colectivo + mujer + sexo_nd + (1 | id) + (1 | hecho))
ajusta <- function(f, datos) {
  if (length(lme4::findbars(f)) == 0) glm(f, binomial, datos) else
    glmer(f, datos, binomial, control = glmerControl(optimizer = "bobyqa"), nAGQ = if (length(lme4::findbars(f)) == 1) 10 else 1)
}
fits <- lapply(form, ajusta, datos = Lo)
saveRDS(fits, file.path(CACHE, "fits_glmm.rds"))
ic <- sapply(fits, function(m) c(AIC = AIC(m), BIC = BIC(m), logLik = as.numeric(logLik(m)), k = attr(logLik(m), "df")))
print(round(ic, 1))

# ---------------------------------------------------------------- simulación
obs <- estad(ifelse(d$M, 0L, d$Y), d)
print(obs)
eta_fijo <- function(m) {
  X <- model.matrix(delete.response(terms(lme4::nobars(formula(m)))), L)
  b <- if (inherits(m, "glmerMod")) fixef(m) else coef(m)
  b <- b[colnames(X)]; b[is.na(b)] <- 0
  matrix(X %*% b, I, J)
}
sims <- list()
for (nm in names(fits)) {
  m <- fits[[nm]]; E <- eta_fijo(m); set.seed(11)
  P <- array(NA_real_, c(I, J, B)); Pc <- P
  if (inherits(m, "glmerMod")) {
    vc <- as.data.frame(VarCorr(m)); su <- vc$sdcor[vc$grp == "id"]; sh <- if (any(vc$grp == "hecho")) vc$sdcor[vc$grp == "hecho"] else 0
    re <- ranef(m); uhat <- re$id[d$X$id, 1]; hhat <- if (sh > 0) re$hecho[d$X$hecho, 1] else 0
    hv <- as.integer(factor(d$X$hecho))
    for (b in seq_len(B)) {
      u <- rnorm(I, 0, su); h <- rnorm(max(hv), 0, sh)[hv]
      P[, , b] <- plogis(E + u + h)
      Pc[, , b] <- plogis(E + uhat + hhat)
    }
    sims[[paste0(nm, " condicional")]] <- gof_desde_P(Pc, d, 7)
  } else for (b in seq_len(B)) P[, , b] <- plogis(E)
  sims[[nm]] <- gof_desde_P(P, d, 7)
  cat(nm, "listo\n")
}
saveRDS(list(obs = obs, sims = sims), file.path(CACHE, "gof_glmm.rds"))

if (Sys.getenv("MOD_SOLO_GOF") == "si") quit(save = "no")
# ---------------------------------------------------------------- validación cruzada por celdas
fo <- pliegues(d)
pred <- matrix(NA_real_, length(d$Y), length(form), dimnames = list(NULL, names(form)))
for (k in 1:10) {
  tr <- Lo[fo[!is.na(L$y)] != k, ]
  te <- which(fo == k)
  for (nm in names(form)) {
    m <- tryCatch(ajusta(form[[nm]], tr), error = function(e) NULL)
    if (is.null(m)) next
    pred[te, nm] <- if (inherits(m, "glmerMod")) predict(m, newdata = L[te, ], type = "response", allow.new.levels = TRUE) else
      predict(m, newdata = L[te, ], type = "response")
  }
  cat("pliegue", k, "\n")
}
saveRDS(list(pred = pred, y = L$y, fo = fo), file.path(CACHE, paste0(CVPRE, "cv_glmm.rds")))
yy <- L$y[!is.na(L$y)]
print(round(t(apply(pred[!is.na(L$y), ], 2, metricas, y = yy)), 4))
