# ERGM bipartito (paquete ergm). Las celdas sin observar van como NA: ergm las trata como faltantes (MCMLE con
# imputación condicional). E1: efectos de medio y covariables de víctima (independiente de díadas, equivale a una
# logística); E2: E1 más gwb1degree (dispersión de la sociabilidad de víctimas); E3: E2 más gwb1dsp (víctimas que
# comparten medios). Con once medios, gwb2degree no se separa de los efectos de medio y no se usa.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages({library(network); library(ergm)})
set.seed(1); d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
args <- commandArgs(TRUE); modo <- if (length(args)) args[1] else "todo"
COV <- c("pdet", "rural", "firmante", "a2025", "colectivo", "mujer", "sexo_nd")
red_de <- function(Y) {
  r <- network(Y, matrix.type = "bipartite", bipartite = nrow(Y), directed = FALSE, ignore.eval = FALSE)
  r %v% "medio" <- c(rep(NA, nrow(Y)), d$medios)
  for (k in COV) r %v% k <- c(d$X[[k]], rep(0, ncol(Y)))
  r
}
cov_txt <- paste(sprintf('b1cov("%s")', COV), collapse = " + ")
specs <- list(
  E1 = paste('~ b2sociality(nodes = TRUE) +', cov_txt),
  E2 = paste('~ b2sociality(nodes = TRUE) +', cov_txt, '+ gwb1degree(0.5, fixed = TRUE)'),
  E3 = paste('~ b2sociality(nodes = TRUE) +', cov_txt, '+ gwb1degree(0.5, fixed = TRUE) + gwb1dsp(0.5, fixed = TRUE)'))
# E3 no convergió (11 iteraciones de MCMLE en unos 10 minutos, ecuaciones fuera de la región de tolerancia): se deja fuera
if (Sys.getenv("MOD_E3") != "si") specs$E3 <- NULL
ctrl <- control.ergm(seed = 41, MCMLE.maxit = 40, MCMC.samplesize = 4000, MCMC.interval = 2048, parallel = 0)
a_matriz <- function(n) { A <- as.matrix(n); if (nrow(A) == I + J) A[1:I, I + 1:J] else A }
if (modo %in% c("todo", "ajuste")) {
  red <- red_de(d$Y); stopifnot(network.naedgecount(red) == 255)
  fits <- list()
  for (nm in names(specs)) {
    f <- file.path(CACHE, paste0("fit_ergm_", nm, ".rds"))
    if (file.exists(f)) { fits[[nm]] <- readRDS(f); next }
    t0 <- Sys.time()
    fit <- tryCatch(ergm(as.formula(paste("red", specs[[nm]])), control = ctrl), error = function(e) { message(nm, ": ", conditionMessage(e)); NULL })
    if (is.null(fit)) next
    saveRDS(fit, f); fits[[nm]] <- fit; cat(nm, "ajustado en", format(Sys.time() - t0), "\n")
    print(summary(fit)$coefficients[, 1:2])
  }
  obs <- estad(ifelse(d$M, 0L, d$Y), d); sims <- list()
  for (nm in names(fits)) {
    sn <- simulate(fits[[nm]], nsim = B, seed = 7, control = control.simulate.ergm(MCMC.interval = 4096, MCMC.burnin = 50000))
    S <- t(sapply(sn, function(n) estad(a_matriz(n), d)))
    sims[[paste0("ERGM ", nm)]] <- S; print(nm); print(round(valores_p(S, obs), 3))
  }
  aic <- sapply(fits, function(f) c(AIC = AIC(f), BIC = BIC(f)))
  print(aic)
  saveRDS(list(obs = obs, sims = sims, aic = aic), file.path(CACHE, "gof_ergm.rds"))
}
if (modo %in% c("todo", "cv")) {
  nm <- if (length(args) > 1) args[2] else "E2"
  fo <- pliegues(d); pred <- rep(NA_real_, length(d$Y))
  for (k in 1:10) {
    Yk <- d$Y; Yk[which(fo == k)] <- NA; rk <- red_de(Yk)
    fk <- ergm(as.formula(paste("rk", specs[[nm]])), control = control.ergm(seed = 100 + k, MCMLE.maxit = 30, parallel = 0))
    Y0 <- Yk; Y0[is.na(Y0)] <- 0L; r0 <- red_de(Y0)
    pm <- predict(fk, newdata = r0, conditional = TRUE, output = "matrix")
    Pk <- if (nrow(pm) == I + J) pm[1:I, I + 1:J] else pm
    pred[fo %in% k] <- Pk[fo %in% k]; cat("pliegue", k, format(Sys.time()), "\n")
    saveRDS(list(pred = pred, hasta = k), file.path(CACHE, paste0(CVPRE, "cv_ergm_", nm, ".rds")))
  }
  ok <- !is.na(d$Y); print(round(metricas(pred[ok], d$Y[ok]), 4))
}
