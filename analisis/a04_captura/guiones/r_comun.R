# Funciones comunes de E14 (estimadores de sistemas múltiples). Sin datos personales.
if (nzchar(Sys.getenv("MN_RLIB_CAPTURA"))) .libPaths(c(Sys.getenv("MN_RLIB_CAPTURA"), .libPaths()))   # biblioteca aparte, si se usa
suppressPackageStartupMessages({
  library(Rcapture)
  library(LCMCR)
})

MN <- "<raiz_de_trabajo>"
CAP <- file.path(MN, "articulo_2026-12/captura")
DAT <- file.path(CAP, "datos")
RES <- file.path(CAP, "resultados")
dir.create(RES, showWarnings = FALSE)

lee_matriz <- function() {
  m <- read.csv(file.path(DAT, "matriz_nucleo.csv"), row.names = 1, check.names = FALSE,
                na.strings = "NA")
  as.matrix(m)
}
lee_cov <- function() read.csv(file.path(DAT, "covariables.csv"), row.names = 1, stringsAsFactors = FALSE)

# ---------------------------------------------------------------- frecuencias
frecs <- function(Y) {
  k <- rowSums(Y)
  k <- k[k > 0]
  t <- ncol(Y)
  f <- tabulate(k, nbins = t)
  list(n = length(k), f = f, t = t, nj = colSums(Y[rowSums(Y) > 0, , drop = FALSE]))
}

# ------------------------------------------------------- estimadores de frecuencia
f0_chao <- function(Y) {
  q <- frecs(Y); f1 <- q$f[1]; f2 <- q$f[2]; A <- (q$t - 1) / q$t
  if (f2 > 0) A * f1^2 / (2 * f2) else A * f1 * (f1 - 1) / 2
}
ic_chao <- function(Y) {
  q <- frecs(Y); f1 <- q$f[1]; f2 <- max(q$f[2], 1); A <- (q$t - 1) / q$t
  f0 <- f0_chao(Y); r <- f1 / f2
  v <- f2 * (A / 2 * r^2 + A^2 * r^3 + A^2 / 4 * r^4)
  C <- exp(1.96 * sqrt(log(1 + v / f0^2)))
  c(f0, f0 / C, f0 * C)
}
f0_zelterman <- function(Y) {
  q <- frecs(Y); lam <- 2 * q$f[2] / q$f[1]
  q$n / (1 - exp(-lam)) - q$n
}
f0_jack1 <- function(Y) { q <- frecs(Y); (q$t - 1) / q$t * q$f[1] }
f0_jack2 <- function(Y) {
  q <- frecs(Y); t <- q$t
  (2 * t - 3) / t * q$f[1] - (t - 2)^2 / (t * (t - 1)) * q$f[2]
}
# Cobertura de muestra para Mh (Lee y Chao 1994, extensión a listas de Chao y Lee 1992)
f0_cobertura <- function(Y) {
  q <- frecs(Y); k <- seq_len(q$t)
  C <- 1 - q$f[1] / sum(k * q$f)
  N0 <- q$n / C
  nj <- q$nj; s2 <- (sum(nj)^2 - sum(nj^2)) / 2
  g2 <- max(N0 * sum(k * (k - 1) * q$f) / (2 * s2) - 1, 0)
  q$n / C + q$f[1] / C * g2 - q$n
}

# bootstrap de seudopoblación (n capturadas + f0 filas de ceros)
boot_pseudo <- function(Y, fun, B = 500, semilla = 1) {
  set.seed(semilla)
  Yc <- Y[rowSums(Y) > 0, , drop = FALSE]; n <- nrow(Yc)
  f0 <- fun(Yc); Np <- n + round(f0)
  P <- rbind(Yc, matrix(0, Np - n, ncol(Yc)))
  Ns <- replicate(B, {
    s <- P[sample.int(Np, Np, replace = TRUE), , drop = FALSE]
    s <- s[rowSums(s) > 0, , drop = FALSE]
    nrow(s) + fun(s)
  })
  c(f0, quantile(Ns, 0.025, na.rm = TRUE) - n, quantile(Ns, 0.975, na.rm = TRUE) - n)
}

# ------------------------------------------------------------- log-lineales
modelos_rc <- list(
  M0 = list(m = "M0", h = NULL), Mt = list(m = "Mt", h = NULL),
  `Mh Chao` = list(m = "Mh", h = "Chao"), `Mh Poisson` = list(m = "Mh", h = "Poisson"),
  `Mh Darroch` = list(m = "Mh", h = "Darroch"),
  `Mth Chao` = list(m = "Mth", h = "Chao"), `Mth Poisson` = list(m = "Mth", h = "Poisson"),
  `Mth Darroch` = list(m = "Mth", h = "Darroch"))

quita_vacias <- function(Y) Y[, colSums(Y) > 0, drop = FALSE]

rc_puntual <- function(Y) {
  Yc <- quita_vacias(Y[rowSums(Y) > 0, , drop = FALSE])
  r <- suppressWarnings(closedp.t(Yc)$results)
  keep <- c("M0", "Mt", "Mh Chao (LB)", "Mh Poisson2", "Mh Darroch",
            "Mth Chao (LB)", "Mth Poisson2", "Mth Darroch")
  r <- r[keep, , drop = FALSE]
  rownames(r) <- names(modelos_rc)
  data.frame(metodo = rownames(r), f0 = r[, "abundance"] - nrow(Yc), AIC = r[, "AIC"],
             BIC = r[, "BIC"], conv = r[, "infoFit"], row.names = NULL)
}

rc_ic <- function(Y, nombre) {
  Yc <- quita_vacias(Y[rowSums(Y) > 0, , drop = FALSE]); n <- nrow(Yc)
  mm <- modelos_rc[[nombre]]
  r <- tryCatch(suppressWarnings(closedpCI.t(Yc, m = mm$m, h = mm$h)), error = function(e) NULL)
  if (is.null(r)) return(c(NA, NA, NA))
  c(r$CI[1, "abundance"] - n, r$CI[1, "infCL"] - n, r$CI[1, "supCL"] - n)
}

# tabla de historias en el orden de Rcapture
tabla_hist <- function(Yc) {
  t <- ncol(Yc); H <- histpos.t(t)
  cod <- function(M) as.vector(M %*% 2^((ncol(M) - 1):0))
  y <- tabulate(match(cod(Yc), cod(H)), nbins = nrow(H))
  list(H = H, y = y)
}

# selección hacia adelante de pares por AIC o BIC, sobre Mt o Mth Darroch
selecciona_pares <- function(Y, base = c("Mt", "Darroch"), crit = c("BIC", "AIC"), min_co = 5) {
  base <- match.arg(base); crit <- match.arg(crit)
  Yc <- quita_vacias(Y[rowSums(Y) > 0, , drop = FALSE]); n <- nrow(Yc); t <- ncol(Yc)
  th <- tabla_hist(Yc); H <- th$H; y <- th$y
  k <- rowSums(H)
  X0 <- H
  if (base == "Darroch") X0 <- cbind(X0, dar = k^2 / 2)
  pares <- combn(t, 2)
  co <- apply(pares, 2, function(p) sum(Yc[, p[1]] * Yc[, p[2]]))
  pares <- pares[, co >= min_co, drop = FALSE]
  pen <- if (crit == "BIC") log(n) else 2
  ajusta <- function(X) glm.fit(cbind(1, X), y, family = poisson())
  ic <- function(fit) fit$deviance + pen * fit$rank
  fit <- ajusta(X0); best <- ic(fit); elegidos <- integer(0)
  repeat {
    cand <- setdiff(seq_len(ncol(pares)), elegidos)
    if (!length(cand)) break
    vals <- sapply(cand, function(j) {
      Xn <- cbind(X0, sapply(c(elegidos, j), function(e) H[, pares[1, e]] * H[, pares[2, e]]))
      f <- suppressWarnings(ajusta(Xn)); if (!f$converged) Inf else ic(f)
    })
    if (min(vals) < best - 1e-8) { best <- min(vals); elegidos <- c(elegidos, cand[which.min(vals)]) } else break
  }
  P <- if (length(elegidos)) sapply(elegidos, function(e) H[, pares[1, e]] * H[, pares[2, e]]) else NULL
  Xf <- cbind(X0, P)
  f <- ajusta(Xf)
  nombres <- if (length(elegidos)) apply(pares[, elegidos, drop = FALSE], 2, function(p) paste(colnames(Yc)[p], collapse = ":")) else character(0)
  list(f0 = exp(f$coefficients[1]), pares = nombres, mX = cbind(H, P), h = if (base == "Darroch") "Darroch" else NULL,
       Yc = Yc, n = n)
}
ic_pares <- function(sel) {
  r <- tryCatch(suppressWarnings(closedpCI.t(sel$Yc, mX = sel$mX, h = sel$h, mname = "sel")),
                error = function(e) NULL)
  if (is.null(r)) return(c(sel$f0, NA, NA))
  c(r$CI[1, "abundance"] - sel$n, r$CI[1, "infCL"] - sel$n, r$CI[1, "supCL"] - sel$n)
}

# --------------------------------------- Huggins (Mt) y Rasch con efecto aleatorio
gh <- function(nq = 40) {
  i <- seq_len(nq - 1); b <- sqrt(i / 2)
  J <- matrix(0, nq, nq); J[cbind(i, i + 1)] <- b; J[cbind(i + 1, i)] <- b
  e <- eigen(J, symmetric = TRUE)
  list(u = sqrt(2) * e$values, w = e$vectors[1, ]^2)
}
GH <- gh(40)

# Y: capturadas (0/1, NA como 0 si O lo marca); O: matriz lógica de listas que operaron (NULL = todas)
huggins <- function(Y, O = NULL, rasch = TRUE) {
  Y <- Y[rowSums(Y, na.rm = TRUE) > 0, , drop = FALSE]
  if (is.null(O)) O <- matrix(TRUE, nrow(Y), ncol(Y)) else O <- O[rownames(Y), , drop = FALSE]
  Y[is.na(Y)] <- 0
  okc <- colSums(Y) > 0; Y <- Y[, okc, drop = FALSE]; O <- O[, okc, drop = FALSE]
  n <- nrow(Y); t <- ncol(Y); Om <- O * 1
  YO <- Y * Om; NO <- (1 - Y) * Om
  u <- if (rasch) GH$u else 0; w <- if (rasch) GH$w else 1
  comp <- function(par) {
    b <- par[1:t]; s <- if (rasch) exp(par[t + 1]) else 0
    lp <- outer(b, s * u, "+")
    lpos <- plogis(lp, log.p = TRUE); lneg <- plogis(-lp, log.p = TRUE)
    LL <- YO %*% lpos + NO %*% lneg
    L0 <- Om %*% lneg
    Pi <- as.vector(exp(LL) %*% w); P0 <- as.vector(exp(L0) %*% w)
    list(Pi = Pi, P0 = pmin(P0, 1 - 1e-12))
  }
  nll <- function(par) { cc <- comp(par); -sum(log(cc$Pi) - log1p(-cc$P0)) }
  Nf <- function(par) sum(1 / (1 - comp(par)$P0))
  p0 <- c(qlogis(pmin(pmax(colMeans(Y), 0.01), 0.99)) - 1, if (rasch) log(1))
  lo <- c(rep(-15, t), if (rasch) log(0.05)); hi <- c(rep(10, t), if (rasch) log(8))
  op <- nlminb(p0, nll, lower = lo, upper = hi)
  par <- op$par
  N <- Nf(par)
  Hs <- tryCatch(optimHess(par, nll), error = function(e) NULL)
  g <- sapply(seq_along(par), function(j) { e <- 1e-4; d <- rep(0, length(par)); d[j] <- e; (Nf(par + d) - Nf(par - d)) / (2 * e) })
  P0 <- comp(par)$P0
  v <- sum(P0 / (1 - P0)^2)
  if (!is.null(Hs)) { Vi <- tryCatch(solve(Hs), error = function(e) NULL); if (!is.null(Vi)) v <- v + as.numeric(t(g) %*% Vi %*% g) else v <- NA }
  f0 <- N - n
  C <- exp(1.96 * sqrt(log(1 + v / f0^2)))
  list(f0 = f0, lo = f0 / C, hi = f0 * C, sigma = if (rasch) exp(par[t + 1]) else 0,
       en_borde = rasch && (par[t + 1] >= log(8) - 1e-3), conv = op$convergence, par = par)
}

# ---------------------------------------------------------------- LCMCR
f0_lcmcr <- function(Y, semilla = 1, K = 10, burnin = 10000, muestras = 1000, adelg = 10, todo = FALSE,
                     a_alpha = 0.25, b_alpha = 0.25) {
  Yc <- quita_vacias(Y[rowSums(Y) > 0, , drop = FALSE]); n <- nrow(Yc)
  df <- as.data.frame(lapply(as.data.frame(Yc), function(x) factor(x, levels = c(0, 1))))
  names(df) <- paste0("L", seq_len(ncol(df)))
  s <- capture.output(obj <- lcmCR(df, tabular = FALSE, K = K, a_alpha = a_alpha, b_alpha = b_alpha,
                                   seed = semilla, buffer_size = 10000, thinning = adelg))
  s <- capture.output(N <- lcmCR_PostSampl(obj, burnin = burnin, samples = muestras, thinning = adelg, output = FALSE))
  if (todo) return(N - n)
  c(median(N) - n, quantile(N, 0.025) - n, quantile(N, 0.975) - n)
}
