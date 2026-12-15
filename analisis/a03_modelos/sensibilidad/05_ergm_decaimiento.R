# decaimiento de gwb1degree en el ERGM E2 de analisis/modelos (analisis/modelos/04_ergm.R: misma red, mismas covariables, mismo
# control; aquí se evalúan solo sus definiciones red_de, COV, cov_txt, ctrl, a_matriz). Argumento: el decaimiento.
# 0,5 se lee de la caché de analisis/modelos (fit_ergm_E2.rds). Se guardan coeficientes, AIC y 200 redes simuladas (víctimas sin
# nota y con seis o más). Tope: el guion lo corta un timeout externo si el ajuste pasa de unos 5 minutos.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages({library(network); library(ergm)})
OUT <- file.path(RESULTADOS, "sensibilidad"); dir.create(OUT, showWarnings = FALSE)
set.seed(1); d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y)
ex <- parse(file.path(RAIZ, "analisis", "a03_modelos", "modelos", "04_ergm.R"))
for (e in ex) if (is.call(e) && identical(e[[1]], as.name("<-")) && as.character(e[[2]])[1] %in% c("COV", "red_de", "cov_txt", "ctrl", "a_matriz")) eval(e)
dec <- as.numeric(commandArgs(TRUE)[1])
red <- red_de(d$Y); stopifnot(network.naedgecount(red) == 255)
t0 <- Sys.time()
if (dec == 0.5) fit <- readRDS(file.path(CACHE0, "fit_ergm_E2.rds")) else {
  setTimeLimit(elapsed = 300, transient = TRUE)
  fit <- tryCatch(ergm(as.formula(paste('red ~ b2sociality(nodes = TRUE) +', cov_txt, sprintf('+ gwb1degree(%s, fixed = TRUE)', dec))), control = ctrl),
                  error = function(e) { message("cortado o fallido: ", conditionMessage(e)); NULL })
  setTimeLimit(elapsed = Inf)
  if (is.null(fit)) { write.csv(data.frame(decaimiento = dec, segundos_ajuste = round(as.numeric(difftime(Sys.time(), t0, units = "secs"))), estado = "cortado a los 5 minutos o fallido"),
                                file.path(OUT, sprintf("ergm_dec%s.csv", dec)), row.names = FALSE); quit(save = "no") }
  saveRDS(fit, file.path(OUT, sprintf("ergm_fit_ergm_dec%s.rds", dec))) }
seg <- as.numeric(difftime(Sys.time(), t0, units = "secs"))
cf <- summary(fit)$coefficients
sn <- simulate(fit, nsim = 200, seed = 7, control = control.simulate.ergm(MCMC.interval = 4096, MCMC.burnin = 50000))
S <- t(sapply(sn, function(n) estad(a_matriz(n), d)))
obs <- estad(ifelse(d$M, 0L, d$Y), d); pv <- valores_p(S, obs)
g <- grep("gwb1deg", rownames(cf))
res <- data.frame(decaimiento = dec, segundos_ajuste = round(seg), AIC = AIC(fit), BIC = BIC(fit),
                  coef_gwb1degree = cf[g, 1], ee_gwb1degree = cf[g, 2],
                  coef_colectivo = cf["b1cov.colectivo", 1], ee_colectivo = cf["b1cov.colectivo", 2],
                  coef_rural = cf["b1cov.rural", 1], ee_rural = cf["b1cov.rural", 2], coef_pdet = cf["b1cov.pdet", 1], ee_pdet = cf["b1cov.pdet", 2],
                  sin_nota_sim = mean(S[, "sin_nota"]), sin_nota_q025 = quantile(S[, "sin_nota"], .025), sin_nota_q975 = quantile(S[, "sin_nota"], .975), sin_nota_p = pv["sin_nota"],
                  seis_sim = mean(S[, "seis_o_mas"]), seis_p = pv["seis_o_mas"], nodf_proy_sim = mean(S[, "nodf_proy"]), nodf_proy_p = pv["nodf_proy"],
                  suma_z2_sim = mean(S[, "suma_z2"]), suma_z2_p = pv["suma_z2"])
print(res)
write.csv(res, file.path(OUT, sprintf("ergm_dec%s.csv", dec)), row.names = FALSE)
