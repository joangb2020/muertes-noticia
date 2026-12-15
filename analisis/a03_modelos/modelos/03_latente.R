# M6 espacio latente bipartito (latentnet::ergmm, distancia euclídea d = 1 y 2 y bilineal d = 2, con sociabilidad
# aleatoria de cada nodo). Las celdas sin observar van como NA en la red y quedan fuera de la
# verosimilitud. Bondad de ajuste con 500 extracciones de la posterior (probabilidades calculadas aquí desde la muestra).
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages({library(network); library(latentnet)})
set.seed(1); d <- cargar_datos(); I <- nrow(d$Y); J <- ncol(d$Y); B <- 500
red_de <- function(Y) network(Y, matrix.type = "bipartite", bipartite = nrow(Y), directed = FALSE, ignore.eval = FALSE)
args <- commandArgs(TRUE); modo <- if (length(args)) args[1] else "todo"
specs <- list(E2 = "euclidean(d = 2) + rsociality", E1 = "euclidean(d = 1) + rsociality", BL2 = "bilinear(d = 2) + rsociality")
ctrl <- ergmm.control(burnin = 6000, interval = 5, sample.size = 1200)
P_de_muestra <- function(fit, s, tipo) {
  Z <- fit$sample$Z[s, , , drop = TRUE]; if (is.null(dim(Z))) Z <- matrix(Z, ncol = 1)
  soc <- fit$sample$sociality[s, ]; b <- fit$sample$beta[s, 1]
  Zv <- Z[1:I, , drop = FALSE]; Zm <- Z[I + 1:J, , drop = FALSE]
  lat <- if (tipo == "bilinear") Zv %*% t(Zm) else -sqrt(pmax(outer(rowSums(Zv^2), rowSums(Zm^2), "+") - 2 * Zv %*% t(Zm), 0))
  plogis(b + lat + outer(soc[1:I], soc[I + 1:J], "+"))
}
if (modo %in% c("todo", "ajuste")) {
  red <- red_de(d$Y)
  stopifnot(network.naedgecount(red) == 255)
  for (nm in names(specs)) {
    f <- file.path(CACHE, paste0("fit_lat_", nm, ".rds"))
    if (file.exists(f)) next
    t0 <- Sys.time()
    fit <- ergmm(as.formula(paste("red ~", specs[[nm]])), control = ctrl, seed = 31)
    saveRDS(fit, f); cat(nm, "ajustado en", format(Sys.time() - t0), "\n")
  }
  fits <- lapply(names(specs), function(nm) readRDS(file.path(CACHE, paste0("fit_lat_", nm, ".rds")))); names(fits) <- names(specs)
  fits <- fits[c("E1", "E2", "BL2")]
  bic <- sapply(fits, function(f) bic.ergmm(f)$overall); print(bic)
  # convergencia: tamaño efectivo y Geweke de la log-verosimilitud y del intercepto
  conv <- sapply(fits, function(f) c(ess_lpY = coda::effectiveSize(f$sample$lpY), ess_beta = coda::effectiveSize(f$sample$beta[, 1]),
                                     geweke_beta = coda::geweke.diag(coda::mcmc(f$sample$beta[, 1]))$z))
  print(round(conv, 2))
  obs <- estad(ifelse(d$M, 0L, d$Y), d); sims <- list()
  for (nm in names(fits)) {
    fit <- fits[[nm]]; tipo <- if (grepl("bilinear", specs[[nm]])) "bilinear" else "euclidean"
    ss <- round(seq(1, nrow(fit$sample$beta), length.out = B))
    Parr <- array(NA_real_, c(I, J, B)); for (b in seq_len(B)) Parr[, , b] <- P_de_muestra(fit, ss[b], tipo)
    sims[[paste0("M6 ", nm)]] <- gof_desde_P(Parr, d, 7)
    Pm <- apply(Parr, 1:2, mean); saveRDS(Pm, file.path(CACHE, paste0("Pmedia_lat_", nm, ".rds")))
    print(round(valores_p(sims[[paste0("M6 ", nm)]], obs), 3))
  }
  saveRDS(list(obs = obs, sims = sims, bic = bic, conv = conv), file.path(CACHE, "gof_lat.rds"))
  # posiciones de los medios (muestra de la posterior; latentnet la alinea por Procrustes)
  Zm <- fits$E2$sample$Z[, I + 1:J, ]
  saveRDS(list(Z = Zm, medios = d$medios, soc = fits$E2$sample$sociality[, I + 1:J]), file.path(CACHE, "posiciones_medios_E2.rds"))
}
if (modo %in% c("todo", "cv")) {
  nm <- if (length(args) > 1) args[2] else "E2"
  tipo <- if (grepl("bilinear", specs[[nm]])) "bilinear" else "euclidean"
  fo <- pliegues(d); pred <- rep(NA_real_, length(d$Y))
  ctrl_cv <- ergmm.control(burnin = 3000, interval = 5, sample.size = 500)
  for (k in 1:10) {
    Yk <- d$Y; Yk[which(fo == k)] <- NA; red <- red_de(Yk)
    fk <- ergmm(as.formula(paste("red ~", specs[[nm]])), control = ctrl_cv, seed = 100 + k)
    ss <- round(seq(1, nrow(fk$sample$beta), length.out = 100))
    Pk <- Reduce(`+`, lapply(ss, function(s) P_de_muestra(fk, s, tipo))) / length(ss)
    pred[fo %in% k] <- Pk[fo %in% k]; cat("pliegue", k, format(Sys.time()), "\n")
    saveRDS(list(pred = pred, hasta = k), file.path(CACHE, paste0(CVPRE, "cv_lat_", nm, ".rds")))
  }
  ok <- !is.na(d$Y); print(round(metricas(pred[ok], d$Y[ok]), 4))
}
