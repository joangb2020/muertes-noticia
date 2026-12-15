# Funciones comunes: datos del núcleo, estadísticos de red, métricas de predicción.
# Solo identificadores internos; la base no se modifica.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
DIR_MOD <- file.path(RESULTADOS, "modelos")
dir.create(DIR_MOD, showWarnings = FALSE)
# variante de datos: "" núcleo; "cota_inf" celdas sin observar como nota; "a2024", "a2025" un solo año
VARIANTE <- Sys.getenv("MOD_DATOS", "")
CACHE0 <- file.path(DIR_MOD, "cache")
CACHE <- if (VARIANTE == "") CACHE0 else file.path(DIR_MOD, paste0("cache_", VARIANTE))
dir.create(CACHE, showWarnings = FALSE)

cargar_datos <- function() {
  d <- cargar_base()
  if (VARIANTE == "") {
    # referencia del proyecto: media y desviación de la coocurrencia de cada par de medios bajo el nulo de márgenes
    # fijos (analisis/red/02_nulo_margenes_fijos.R, 2 000 redes, orden alfabético de medios)
    x <- readRDS(file.path(RESULTADOS, "cache", "cache_nulo_victima_2000.rds"))
    pr <- which(upper.tri(matrix(0, 11, 11)), arr.ind = TRUE)
    nul <- x$nul[, 6:60]; mu <- colMeans(nul); s <- apply(nul, 2, sd)
    MU <- matrix(NA, 11, 11, dimnames = list(x$med, x$med)); SD <- MU
    MU[pr] <- mu; SD[pr] <- s; MU[pr[, 2:1]] <- mu; SD[pr[, 2:1]] <- s
    MU <- MU[d$medios, d$medios]; SD <- SD[d$medios, d$medios]
    d$ref <- list(mu = MU[upper.tri(MU)], sd = SD[upper.tri(SD)])
    return(d)
  }
  if (VARIANTE == "cota_inf") { d$Y[is.na(d$Y)] <- 1L; d$M[] <- FALSE; return(d) }
  an <- as.integer(sub("a", "", VARIANTE)); k <- d$X$anio == an
  d$Y <- d$Y[k, ]; d$M <- d$M[k, ]; d$X <- d$X[k, ]; d$X$a2025 <- 0L
  d$pares <- do.call(rbind, lapply(split(seq_len(nrow(d$Y)), d$X$hecho), function(ix) if (length(ix) > 1) t(combn(ix, 2)) else NULL))
  d
}
cargar_base <- function() {
  f <- file.path(CACHE0, "datos.rds")
  if (file.exists(f)) return(readRDS(f))
  v <- leer_base("victimas_v10.csv")
  v <- v[v$anio %in% 2024:2025, ]
  ce <- leer_base("celdas_v10.csv")
  ce <- ce[ce$marco == "once medios" & ce$anio %in% 2024:2025, ]
  # covariables del municipio de cada víctima (PDET y ruralidad), por código DIVIPOLA
  cm <- read.csv(file.path(TERRITORIO, "covariables_municipio.csv"), stringsAsFactors = FALSE)
  te <- data.frame(id_victima = v$id_victima, cm[match(v$divipola_mpio, cm$divipola_mpio), c("pdet", "ruralidad")],
                   stringsAsFactors = FALSE)
  medios <- c("blu", "caracol", "espectador", "heraldo", "vanguardia", "cambio", "infobae",
              "lasilla", "las2orillas", "colombiainforma", "verdadabierta")
  tipo_medio <- c(blu = "radio", caracol = "radio", espectador = "diario", heraldo = "diario", vanguardia = "diario",
                  cambio = "nativo digital", infobae = "nativo digital", lasilla = "alternativo",
                  las2orillas = "alternativo", colombiainforma = "alternativo", verdadabierta = "alternativo")
  Y <- matrix(NA_integer_, nrow(v), length(medios), dimnames = list(v$id_victima, medios))
  k <- cbind(match(ce$id_victima, v$id_victima), match(ce$medio, medios))
  ok <- !is.na(k[, 1]) & !is.na(k[, 2])
  Y[k[ok, ]] <- as.integer(ce$z_corte[ok])
  stopifnot(sum(Y == 1, na.rm = TRUE) == 1075, sum(Y == 0, na.rm = TRUE) == 3268, sum(is.na(Y)) == 255)
  t2 <- te[match(v$id_victima, te$id_victima), ]
  stopifnot(!any(is.na(t2$id_victima)))
  rur <- substr(t2$ruralidad, 1, 1)
  X <- data.frame(id = v$id_victima, hecho = as.character(v$id_hecho), anio = v$anio,
                  firmante = as.integer(v$rol == "Firmante"),
                  colectivo = as.integer(v$victimas_hecho > 1),
                  mujer = as.integer(v$sexo_inferido == "F"),
                  sexo_nd = as.integer(v$sexo_inferido == "ND"),
                  pdet = as.integer(t2$pdet == 1),
                  rural = as.integer(rur == "4"),      # cabecera menor, mayoría fuera de cabecera
                  a2025 = as.integer(v$anio == 2025),
                  stringsAsFactors = FALSE)
  X$rural[is.na(X$rural)] <- 0L
  # pares de víctimas de un mismo hecho (para la coincidencia dentro de hechos colectivos)
  pares <- do.call(rbind, lapply(split(seq_len(nrow(v)), X$hecho), function(ix) if (length(ix) > 1) t(combn(ix, 2)) else NULL))
  d <- list(Y = Y, X = X, medios = medios, tipo = tipo_medio[medios], pares = pares, M = is.na(Y))
  saveRDS(d, f)
  d
}

# datos en formato largo (una fila por celda)
largo <- function(d) {
  I <- nrow(d$Y); J <- ncol(d$Y)
  L <- data.frame(i = rep(seq_len(I), J), j = rep(seq_len(J), each = I), y = as.vector(d$Y))
  L <- cbind(L, d$X[L$i, c("id", "hecho", "firmante", "colectivo", "mujer", "sexo_nd", "pdet", "rural", "a2025")])
  L$medio <- factor(d$medios[L$j], levels = d$medios)
  L$tipo <- factor(d$tipo[L$j])
  L
}

# ---------------------------------------------------------------- estadísticos de red (con la máscara de celdas sin observar)
# R: matriz 0/1 (I x J) ya enmascarada con NA o 0 en las celdas sin observar
nodf <- function(A) {
  A <- A[order(-rowSums(A)), order(-colSums(A)), drop = FALSE]
  f <- function(B) {
    g <- rowSums(B); O <- tcrossprod(B); n <- nrow(B); s <- 0; np <- n * (n - 1) / 2
    gi <- matrix(g, n, n); gj <- t(gi)
    ok <- upper.tri(O) & gi > gj & gj > 0
    sum(O[ok] / gj[ok]) * 100 / np
  }
  (f(A) * nrow(A) * (nrow(A) - 1) / 2 + f(t(A)) * ncol(A) * (ncol(A) - 1) / 2) /
    (nrow(A) * (nrow(A) - 1) / 2 + ncol(A) * (ncol(A) - 1) / 2)
}
z_proy <- function(R0, obs) {
  # proyección medio a medio: coocurrencias frente a lo esperado si los dos medios fueran independientes dentro de las
  # víctimas con las dos celdas observadas (aproximación normal de la hipergeométrica)
  C <- crossprod(R0); N <- crossprod(obs * 1)
  G1 <- crossprod(R0, obs * 1)          # G1[j,k]: unos de j entre las víctimas con k observada
  E <- G1 * t(G1) / pmax(N, 1)
  V <- E * (1 - G1 / pmax(N, 1)) * (1 - t(G1) / pmax(N, 1)) * N / pmax(N - 1, 1)
  z <- (C - E) / sqrt(pmax(V, 1e-9))
  z[upper.tri(z)]
}
estad <- function(R, d) {
  obs <- !d$M
  R0 <- R; R0[d$M] <- 0L
  gv <- rowSums(R0); gm <- colSums(R0)
  z <- z_proy(R0, obs)
  pr <- d$pares
  ok <- obs[pr[, 1], ] & obs[pr[, 2], ]
  conc <- mean(rowSums((R0[pr[, 1], ] == R0[pr[, 2], ]) | !ok) == ncol(R0))
  out <- c(sin_nota = sum(gv == 0), seis_o_mas = sum(gv >= 6), sd_victimas = sd(gv), sd_medios = sd(gm),
    nodf = nodf(R0), suma_z2 = sum(z^2), pares_extremos = sum(abs(z) > 3), coincidencia_hecho = conc)
  if (!is.null(d$ref)) {
    # definiciones del proyecto: NODF sin víctimas de grado cero; z de cada par frente al nulo de márgenes fijos de la red
    # observada (media y desviación fijas, las del nulo de analisis/red)
    cc <- crossprod(R0); cc <- cc[upper.tri(cc)]; zp <- (cc - d$ref$mu) / d$ref$sd
    out <- c(out, nodf_proy = nodf(R0[gv > 0, , drop = FALSE]), suma_z2_proy = sum(zp^2), pares_z2_proy = sum(abs(zp) > 2))
  }
  out
}
ETIQ <- c(sin_nota = "Víctimas sin nota", seis_o_mas = "Víctimas con seis medios o más",
          sd_victimas = "DE del grado de víctimas", sd_medios = "DE del grado de medios", nodf = "Anidamiento NODF",
          suma_z2 = "Suma de z² (medio a medio)", pares_extremos = "Pares de medios con |z| > 3",
          coincidencia_hecho = "Coincidencia dentro del hecho")

# simula B redes a partir de una lista/arreglo de matrices de probabilidad (I x J x B) y devuelve sus estadísticos
gof_desde_P <- function(Parr, d, semilla = 1) {
  set.seed(semilla)
  B <- dim(Parr)[3]
  t(sapply(seq_len(B), function(b) {
    P <- Parr[, , b]
    R <- matrix(rbinom(length(P), 1, P), nrow(P))
    estad(R, d)
  }))
}
valores_p <- function(S, obs) {
  B <- nrow(S)
  sapply(names(obs), function(k) {
    x <- S[, k]; x <- x[is.finite(x)]; n <- length(x)
    ps <- (1 + sum(x >= obs[k])) / (n + 1); pi <- (1 + sum(x <= obs[k])) / (n + 1)
    min(1, 2 * min(ps, pi))
  })
}

# ---------------------------------------------------------------- métricas de predicción
precision_promedio <- function(p, y) {
  o <- order(-p); y <- y[o]; tp <- cumsum(y); prec <- tp / seq_along(y); rec <- tp / sum(y)
  sum(diff(c(0, rec)) * prec)
}
metricas <- function(p, y) {
  p <- pmin(pmax(p, 1e-6), 1 - 1e-6)
  c(Brier = mean((p - y)^2), `Log-loss` = -mean(y * log(p) + (1 - y) * log(1 - p)),
    `AUC-ROC` = if (length(unique(p)) == 1) 0.5 else as.numeric(pROC::auc(pROC::roc(y, p, quiet = TRUE, direction = "<"))),
    `AUC-PR` = precision_promedio(p, y))
}
# corte de la validación cruzada: por celdas al azar (por defecto) o por hechos completos (MOD_CORTE=hecho: todas las
# celdas de todas las víctimas de un hecho van al mismo pliegue)
CORTE <- Sys.getenv("MOD_CORTE", "celda"); CVPRE <- if (CORTE == "hecho") "hecho_" else ""
pliegues <- function(d, K = 10, semilla = 2026) {
  set.seed(semilla)
  idx <- which(!d$M)
  f <- integer(length(d$Y)); f[] <- NA
  if (CORTE == "hecho") {
    hs <- unique(d$X$hecho); fh <- setNames(sample(rep(seq_len(K), length.out = length(hs))), hs)
    fv <- fh[d$X$hecho]; F <- matrix(fv, nrow(d$Y), ncol(d$Y))
    f[idx] <- F[idx]
  } else f[idx] <- sample(rep(seq_len(K), length.out = length(idx)))
  f
}
