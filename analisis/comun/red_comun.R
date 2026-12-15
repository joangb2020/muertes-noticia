# Red: funciones y datos comunes (núcleo 2024 y 2025, once medios). Solo lee la base.
# Las funciones del nulo y de los estadísticos son copia literal de entrega_v13/calculo/c04/calculo.R (c04_paso, c04_z0,
# c04_nodf, c04_estad, c04_homof, c04_colapsa) y de entrega_v13/R/utilidades.R (p_mc), traídas al repositorio.
# p_mc es de dos colas: p = min(1, 2 min[(1 + c>=)/(B + 1), (1 + c<=)/(B + 1)]); su menor valor es 2/(B + 1).
if (!exists("RAIZ")) source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
BASE_DIR <- BASE
DIR_RE <- file.path(RAIZ, "analisis", "a01_base_y_cifra")          # tablas/ del reanálisis (red y cifra)
CACHE_F9 <- file.path(CACHE_NULO, "f9")                              # nulo de bola curva del reanálisis (sensibilidad)
dir.create(CACHE_F9, showWarnings = FALSE, recursive = TRUE)
MEDIOS11 <- c("espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
              "colombiainforma", "verdadabierta")
TIPO_MEDIO <- c(espectador = "comercial", caracol = "comercial", infobae = "comercial", blu = "comercial", cambio = "comercial",
                heraldo = "regional con sede", vanguardia = "regional con sede", lasilla = "alternativo", las2orillas = "alternativo",
                colombiainforma = "alternativo", verdadabierta = "alternativo")
SEDE_REGION <- c(heraldo = "Caribe", vanguardia = "Nororiente")
FECHA_HERALDO <- as.Date("2024-09-06")

# ---------------------------------------------------------------- copia literal de c04 (calculo.R, líneas 14-59)
c04_paso <- function(X, O) {
  ab <- sample.int(nrow(X), 2); a <- ab[1]; b <- ab[2]
  solo_a <- which(X[a, ] == 1 & X[b, ] == 0 & O[b, ]); solo_b <- which(X[b, ] == 1 & X[a, ] == 0 & O[a, ])
  if (length(solo_a) == 0 || length(solo_b) == 0) return(X)
  P <- c(solo_a, solo_b); nuevo_a <- P[sample.int(length(P), length(solo_a))]
  X[a, P] <- 0; X[b, P] <- 0; X[a, nuevo_a] <- 1; X[b, setdiff(P, nuevo_a)] <- 1
  X
}
c04_z0 <- function(Z) { Z[is.na(Z)] <- 0; Z }
c04_nodf <- function(Z) {
  Z <- c04_z0(Z); Z <- Z[, colSums(Z) > 0, drop = FALSE]
  par <- function(A) { d <- rowSums(A); n <- nrow(A); O <- tcrossprod(A)
    usa <- outer(d, d, ">") & matrix(d > 0, n, n, byrow = TRUE)
    c(s = sum((O / matrix(pmax(d, 1), n, n, byrow = TRUE))[usa]) * 100, np = n * (n - 1) / 2) }
  r <- par(Z); k <- par(t(Z))
  c(nodf_col = unname(k["s"] / k["np"]), nodf_fil = unname(r["s"] / r["np"]), nodf = unname((r["s"] + k["s"]) / (r["np"] + k["np"])))
}
c04_estad <- function(Z, tipo) {
  X <- c04_z0(Z); e <- which(X == 1, arr.ind = TRUE); C <- tcrossprod(X)
  alt <- colSums(X[tipo == "alternativo", , drop = FALSE]) > 0; com <- colSums(X[tipo == "comercial", , drop = FALSE]) > 0
  reg <- colSums(X[tipo == "regional con sede", , drop = FALSE]) > 0
  c(c04_nodf(Z), asort = cor(colSums(X)[e[, 2]], rowSums(X)[e[, 1]]), c4 = sum(choose(C[upper.tri(C)], 2)),
    solo_alt = sum(alt & !com & !reg), solo_com = sum(com & !alt & !reg), solo_reg = sum(reg & !com & !alt),
    jac_com_alt = sum(com & alt) / sum(com | alt))
}
c04_homof <- function(Z, atr) {
  S <- crossprod(c04_z0(Z)); S[lower.tri(S, diag = TRUE)] <- 0
  vapply(atr, function(a) sum(S * outer(a, a, "==")) / sum(S), 0)
}
c04_colapsa <- function(Y, grupo) {
  hs <- unique(grupo)
  H <- vapply(hs, function(h) { Z <- Y[, grupo == h, drop = FALSE]
    apply(Z, 1, function(r) if (all(is.na(r))) NA_real_ else as.numeric(any(r == 1, na.rm = TRUE))) }, numeric(nrow(Y)))
  matrix(H, nrow(Y), dimnames = list(rownames(Y), hs))
}
p_mc <- function(sim, obs, colas = 2) {
  sim <- sim[is.finite(sim)]; B <- length(sim); a <- (1 + sum(sim >= obs)) / (B + 1)
  if (colas == 1) a else min(1, 2 * min(a, (1 + sum(sim <= obs)) / (B + 1)))
}

# ---------------------------------------------------------------- homofilia rápida (igual a c04_homof; se comprueba)
homof_rapida <- function(X, eqs) {   # eqs: lista de vectores lógicos sobre los pares de la parte triangular superior
  S <- crossprod(X); s <- S[upper.tri(S)]; tot <- sum(s)
  vapply(eqs, function(e) sum(s[e]) / tot, 0)
}
# ---------------------------------------------------------------- modularidad de Barber de la partición de Louvain
# Igual que c04_barber (Louvain de igraph sobre la bipartita; Barber evaluada en esa partición), pero con k corridas de
# semillas 1..k: devuelve la de la semilla 1 (definición del código) y la máxima (mismo esfuerzo en observado y nulo).
# Guarda y restaura el estado del generador para no tocar la cadena.
barber_k <- function(X, k = 5) {
  X <- X[, colSums(X) > 0, drop = FALSE]; g <- igraph::graph_from_biadjacency_matrix(X)
  m <- sum(X); B0 <- X - outer(rowSums(X), colSums(X)) / m; nr <- nrow(X)
  viejo <- if (exists(".Random.seed", envir = globalenv())) get(".Random.seed", envir = globalenv()) else NULL
  q <- vapply(seq_len(k), function(s) { set.seed(s); cl <- igraph::membership(igraph::cluster_louvain(g))
    sum(B0 * outer(cl[seq_len(nr)], cl[-seq_len(nr)], "==")) / m }, 0)
  if (!is.null(viejo)) assign(".Random.seed", viejo, envir = globalenv())
  c(Q1 = q[1], Qmax = max(q))
}

# ---------------------------------------------------------------- datos del núcleo (418 víctimas, 11 medios)
carga_nucleo <- function() {
  V <- read.csv(file.path(BASE_DIR, "victimas_v10.csv"), encoding = "UTF-8", stringsAsFactors = FALSE)
  V <- V[V$anio %in% c(2024, 2025), ]
  V$fecha <- as.Date(V$fecha); V <- V[order(V$anio, V$fecha, V$id_victima), ]
  C <- read.csv(file.path(BASE_DIR, "celdas_v10.csv"), encoding = "UTF-8", colClasses = c(codigo_celda = "character"), stringsAsFactors = FALSE)
  C <- C[C$capa == "nacional" & C$medio %in% MEDIOS11 & C$anio %in% c(2024, 2025), ]
  Y <- matrix(NA_real_, length(MEDIOS11), nrow(V), dimnames = list(MEDIOS11, V$id_victima))
  cod <- matrix(NA_character_, length(MEDIOS11), nrow(V), dimnames = list(MEDIOS11, V$id_victima))
  ij <- cbind(match(C$medio, MEDIOS11), match(C$id_victima, V$id_victima)); stopifnot(!anyNA(ij))
  cod[ij] <- C$codigo_celda
  Y[cod == "1"] <- 1; Y[cod %in% c("0_leido", "0_corte", "0_sin_candidatas")] <- 0
  stopifnot(!anyNA(cod), all(cod %in% c("1", "0_leido", "0_corte", "0_sin_candidatas", "NA_sin_archivo", "NA_pendiente")))
  list(V = V, Y = Y, cod = cod)
}
# Máscara simétrica de El Heraldo: todas sus celdas de víctimas de 2024 con hecho anterior al 6 de septiembre, sin observar.
mascara_simetrica <- function(Y, V) {
  k <- V$anio == 2024 & V$fecha < FECHA_HERALDO
  Y["heraldo", k] <- NA; Y
}
