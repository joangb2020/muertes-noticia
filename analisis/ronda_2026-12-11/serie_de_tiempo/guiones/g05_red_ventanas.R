# g05: la red por ventanas (semestres) en el panel largo P5 y el panel ancho P8.
# Funciones copiadas sin cambios de entrega_v13/calculo/c04/calculo.R (c04_paso, c04_cadena, c04_z0, c04_nodf, c04_barber):
# nulo de márgenes fijos por curveball restringido a las celdas observadas, dentro de cada ventana; conserva el grado de
# cada medio y de cada víctima y la posición de cada celda sin observar. NA como 0 dentro de cada estadístico.
# Cercanía regional: parte de las aristas de Vanguardia (sede en Santander, región Nororiente) que van a víctimas del
# Nororiente, frente al nulo (como H1 de H_medios_regionales, con un solo medio regional en estos paneles).
# Salida: tablas/g05_red_ventanas.csv (solo estadísticos agregados). Semillas fijas.
DIR_ST <- "<raiz_de_trabajo>/<carpeta_de_estudios>/serie_de_tiempo"
c04_paso <- function(X, O) {
  ab <- sample.int(nrow(X), 2); a <- ab[1]; b <- ab[2]
  solo_a <- which(X[a, ] == 1 & X[b, ] == 0 & O[b, ]); solo_b <- which(X[b, ] == 1 & X[a, ] == 0 & O[a, ])
  if (length(solo_a) == 0 || length(solo_b) == 0) return(X)
  P <- c(solo_a, solo_b); nuevo_a <- P[sample.int(length(P), length(solo_a))]
  X[a, P] <- 0; X[b, P] <- 0; X[a, nuevo_a] <- 1; X[b, setdiff(P, nuevo_a)] <- 1
  X
}
c04_cadena <- function(Y, B, semilla, quemado = 3000, entre = 30) {
  set.seed(semilla); O <- !is.na(Y); X <- Y; X[!O] <- 0
  for (s in seq_len(quemado)) X <- c04_paso(X, O)
  lapply(seq_len(B), function(k) { for (s in seq_len(entre)) X <<- c04_paso(X, O); Xk <- X; Xk[!O] <- NA; Xk })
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
c04_barber <- function(Z) {
  X <- c04_z0(Z); X <- X[, colSums(X) > 0, drop = FALSE]
  g <- igraph::graph_from_biadjacency_matrix(X); set.seed(1)
  cl <- igraph::membership(igraph::cluster_louvain(g)); mm <- cl[seq_len(nrow(X))]; mv <- cl[-seq_len(nrow(X))]
  m <- sum(X); c(Q = sum((X - outer(rowSums(X), colSums(X)) / m) * outer(mm, mv, "==")) / m, n = length(unique(cl)))
}
estad <- function(Z, region) {
  X <- c04_z0(Z); e <- which(X == 1, arr.ind = TRUE)
  v <- X["vanguardia", ]
  st <- c(c04_nodf(Z)[["nodf"]], cor(colSums(X)[e[, 2]], rowSums(X)[e[, 1]]),
          if (sum(v)) sum(v[region == "Nororiente"]) / sum(v) else NA)
  names(st) <- c("nodf", "asort", "vang_propia")
  st
}
p_mc <- function(sim, obs) { sim <- sim[!is.na(sim)]; B <- length(sim)
  min(1, 2 * min((1 + sum(sim >= obs - 1e-12)) / (B + 1), (1 + sum(sim <= obs + 1e-12)) / (B + 1))) }

c0 <- read.csv(file.path(DIR_ST, "datos_LOCAL/celdas_serie_LOCAL.csv"), encoding = "UTF-8")
c0$fecha <- as.Date(c0$fecha); c0 <- c0[c0$fecha < as.Date("2026-10-01"), ]
c0$sem <- paste0(format(c0$fecha, "%Y"), "S", ifelse(as.integer(format(c0$fecha, "%m")) <= 6, 1, 2))
P5 <- c("blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta")
P8 <- c(P5, "caracol", "infobae", "lasilla")
B <- 500
salida <- list(); k <- 0
for (marco in c("P5", "P8")) {
  meds <- if (marco == "P5") P5 else P8
  d <- c0[c0$medio %in% meds, ]
  if (marco == "P8") { d <- d[d$fecha >= as.Date("2023-10-01"), ]; d$sem[d$sem == "2023S2"] <- "2024S1" }  # T4 de 2023 va con 2024S1
  for (w in sort(unique(d$sem))) {
    k <- k + 1
    x <- d[d$sem == w, ]
    vic <- sort(unique(x$id_victima))
    Y <- matrix(NA_real_, length(meds), length(vic), dimnames = list(meds, vic))
    Y[cbind(match(x$medio, meds), match(x$id_victima, vic))] <- x$y
    reg <- x$region[match(vic, x$id_victima)]
    obs <- estad(Y, reg); Q <- c04_barber(Y)
    sims <- c04_cadena(Y, B, semilla = 20261211 + k)
    S <- t(vapply(sims, estad, obs, region = reg))
    X0 <- c04_z0(Y); grado <- colSums(X0)
    salida[[k]] <- data.frame(marco = marco, ventana = ifelse(marco == "P8" & w == "2024S1", "2023T4-2024S1", w),
      victimas = length(vic), firmantes = sum(x$rol[match(vic, x$id_victima)] == "Firmante"),
      celdas_obs = sum(!is.na(Y)), notas = sum(X0), densidad = sum(X0) / sum(!is.na(Y)),
      grado_medio = mean(grado), pct_sin_nota = 100 * mean(grado == 0), con_3_o_mas = sum(grado >= 3),
      nodf = obs[["nodf"]], nodf_nulo = mean(S[, "nodf"]), nodf_p = p_mc(S[, "nodf"], obs[["nodf"]]),
      asort = obs[["asort"]], asort_nulo = mean(S[, "asort"], na.rm = TRUE), asort_p = p_mc(S[, "asort"], obs[["asort"]]),
      modularidad = Q[["Q"]], comunidades = Q[["n"]],
      vang_aristas = sum(X0["vanguardia", ]), vang_propia = obs[["vang_propia"]],
      vang_propia_nulo = mean(S[, "vang_propia"], na.rm = TRUE), vang_propia_p = p_mc(S[, "vang_propia"], obs[["vang_propia"]]),
      victimas_nororiente = sum(reg == "Nororiente"))
    cat(marco, w, "listo\n")
  }
}
R <- do.call(rbind, salida)
write.csv(R, file.path(DIR_ST, "tablas/g05_red_ventanas.csv"), row.names = FALSE)
options(width = 250); print(format(R, digits = 3))
