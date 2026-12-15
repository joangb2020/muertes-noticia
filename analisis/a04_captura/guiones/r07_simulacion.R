# Paso 7 de E14: calibración por simulación con el modelo de Rasch ajustado a la matriz completa (418).
# Uso: Rscript r07_simulacion.R <desde> <hasta>   (simulaciones; semilla = número de simulación)
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_bateria.R")
a <- commandArgs(trailingOnly = TRUE)
desde <- if (length(a)) as.integer(a[1]) else 1; hasta <- if (length(a) > 1) as.integer(a[2]) else 500
t0 <- Sys.time()
M <- lee_matriz(); O <- !is.na(M); Y0 <- M; Y0[is.na(Y0)] <- 0
n <- nrow(M); t <- ncol(M)

# ajuste de Rasch con efecto aleatorio normal, verosimilitud marginal completa (celdas sin observar omitidas)
f_aj <- file.path(RES, "p7_rasch_completo.rds")
if (!file.exists(f_aj)) {
  YO <- Y0 * O; NO <- (1 - Y0) * O
  nll <- function(par) {
    lp <- outer(par[1:t], exp(par[t + 1]) * GH$u, "+")
    LL <- YO %*% plogis(lp, log.p = TRUE) + NO %*% plogis(-lp, log.p = TRUE)
    -sum(log(exp(LL) %*% GH$w))
  }
  op <- nlminb(c(qlogis(pmax(colMeans(Y0), .01)) - 1, 0), nll)
  par <- op$par; sig <- exp(par[t + 1])
  lp <- outer(par[1:t], sig * GH$u, "+")
  P0i <- as.vector(exp((O * 1) %*% plogis(-lp, log.p = TRUE)) %*% GH$w)
  # distribución esperada del número de medios con nota (con la máscara de cada víctima)
  pk <- sapply(seq_len(n), function(i) {
    oj <- which(O[i, ])
    sapply(seq_along(GH$u), function(q) {
      p <- plogis(par[oj] + sig * GH$u[q])
      d <- 1; for (pp in p) d <- c(d * (1 - pp), 0) + c(0, d * pp)
      c(d, rep(0, t + 1 - length(d)))
    }) %*% GH$w
  })
  esp_k <- rowSums(pk)
  obs_k <- tabulate(rowSums(Y0) + 1, nbins = t + 1)
  aj <- list(par = par, sigma = sig, conv = op$convergence, f0_esperado = sum(P0i),
             esp_k = esp_k, obs_k = obs_k, nll = op$objective)
  saveRDS(aj, f_aj)
  cat("Rasch completo: sigma", sig, "f0 esperado", sum(P0i), "\n")
}
aj <- readRDS(f_aj)

filas <- list()
for (s in desde:hasta) {
  set.seed(1000 + s)
  u <- rnorm(n, 0, aj$sigma)
  P <- plogis(outer(u, aj$par[1:t], "+"))
  Ys <- matrix(rbinom(n * t, 1, P), n, t, dimnames = dimnames(M))
  Ys[!O] <- 0
  verdad <- sum(rowSums(Ys) == 0)
  extra <- s <= 100
  r <- tryCatch(bateria(Ys, ic = FALSE, semilla = s, pares = extra, lcm = extra, lcm_largo = FALSE),
                error = function(e) NULL)
  if (is.null(r)) next
  filas[[length(filas) + 1]] <- data.frame(sim = s, id = r$id, f0 = r$f0, verdad = verdad)
  if (s %% 25 == 0) cat("sim", s, format(Sys.time() - t0), "\n")
}
D <- do.call(rbind, filas)
write.csv(D, file.path(RES, sprintf("p7_sim_%03d_%03d.csv", desde, hasta)), row.names = FALSE)
writeLines(format(Sys.time()), file.path(CAP, "registros", sprintf("r07_%03d_%03d_terminado.txt", desde, hasta)))
