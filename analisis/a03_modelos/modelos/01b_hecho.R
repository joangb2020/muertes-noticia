# M4h, la cobertura se decide por hecho. Red hecho por medio (398 x 11; una celda vale 1 si alguna víctima del hecho
# tiene nota en ese medio, NA si todas las celdas del hecho están sin observar), sociabilidad del hecho y covariables;
# las víctimas heredan la fila de su hecho. Se simula a nivel de hecho, se copia a las víctimas y se aplica la máscara
# de las celdas sin observar de cada víctima.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages(library(lme4))
d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
hv <- as.integer(factor(d$X$hecho)); H <- max(hv)
agrega <- function(Y) {
  Yh <- matrix(NA_integer_, H, J)
  for (j in 1:J) { s <- tapply(Y[, j], hv, function(x) if (all(is.na(x))) NA_integer_ else as.integer(any(x == 1, na.rm = TRUE))); Yh[, j] <- s }
  Yh
}
pri <- match(seq_len(H), hv)
Xh <- d$X[pri, ]; Xh$colectivo <- as.integer(tabulate(hv)[seq_len(H)] > 1)
Xh$firmante <- as.integer(tapply(d$X$firmante, hv, max)); Xh$mujer <- as.integer(tapply(d$X$mujer, hv, max))
largo_h <- function(Yh) {
  Lh <- data.frame(k = rep(seq_len(H), J), j = rep(seq_len(J), each = H), y = as.vector(Yh))
  Lh <- cbind(Lh, Xh[Lh$k, c("firmante", "colectivo", "mujer", "sexo_nd", "pdet", "rural", "a2025")])
  Lh$hecho <- factor(Lh$k); Lh$medio <- factor(d$medios[Lh$j], levels = d$medios); Lh
}
f4h <- y ~ 0 + medio + pdet + rural + firmante + a2025 + colectivo + mujer + sexo_nd + (1 | hecho)
Lh <- largo_h(agrega(d$Y))
fit <- glmer(f4h, Lh[!is.na(Lh$y), ], binomial, control = glmerControl(optimizer = "bobyqa"), nAGQ = 10)
saveRDS(fit, file.path(CACHE, "fit_M4h.rds"))
print(summary(fit)$coefficients[-(1:11), , drop = FALSE]); print(VarCorr(fit)); print(c(AIC = AIC(fit), BIC = BIC(fit)))
X <- model.matrix(delete.response(terms(lme4::nobars(f4h))), Lh)
bb <- fixef(fit)[colnames(X)]; bb[is.na(bb)] <- 0
E <- matrix(X %*% bb, H, J)
su <- as.data.frame(VarCorr(fit))$sdcor[1]; uh <- ranef(fit)$hecho[as.character(seq_len(H)), 1]
set.seed(11); Pm <- array(NA_real_, c(H, J, B)); Pc <- Pm
for (b in 1:B) { Pm[, , b] <- plogis(E + rnorm(H, 0, su)); Pc[, , b] <- plogis(E + uh) }
sim_h <- function(Parr, semilla) {
  set.seed(semilla)
  t(sapply(seq_len(B), function(b) { P <- Parr[, , b]; Rh <- matrix(rbinom(length(P), 1, P), H); estad(Rh[hv, ], d) }))
}
obs <- estad(ifelse(d$M, 0L, d$Y), d)
sims <- list(M4h = sim_h(Pm, 7), `M4h condicional` = sim_h(Pc, 7))
for (m in names(sims)) { cat(m, "\n"); print(rbind(media = round(colMeans(sims[[m]]), 2), p = round(valores_p(sims[[m]], obs), 3))) }
saveRDS(list(obs = obs, sims = sims), file.path(CACHE, "gof_hecho.rds"))
if (Sys.getenv("MOD_SOLO_GOF") == "si") quit(save = "no")
# validación cruzada: se agrega solo con las celdas de entrenamiento; la celda de prueba recibe la probabilidad de su hecho
fo <- pliegues(d); pred <- rep(NA_real_, length(d$Y))
for (k in 1:10) {
  Yk <- d$Y; Yk[which(fo == k)] <- NA
  Lk <- largo_h(agrega(Yk))
  fk <- glmer(f4h, Lk[!is.na(Lk$y), ], binomial, control = glmerControl(optimizer = "bobyqa"))
  Pk <- matrix(predict(fk, newdata = Lk, type = "response", allow.new.levels = TRUE), H, J)[hv, ]
  pred[fo %in% k] <- Pk[fo %in% k]
}
saveRDS(list(pred = pred), file.path(CACHE, paste0(CVPRE, "cv_hecho.rds")))
ok <- !is.na(d$Y); print(round(metricas(pred[ok], d$Y[ok]), 4))
