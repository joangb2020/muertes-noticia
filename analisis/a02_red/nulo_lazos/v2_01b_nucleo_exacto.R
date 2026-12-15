# V2, paso 1b: el núcleo de transición EXACTO de cada cadena en los mismos casos pequeños de v2_01_verifica.R.
# La ji cuadrado de v2_01 sobre réplicas seguidas está inflada por la autocorrelación (las réplicas no son independientes),
# así que no sirve para juzgar la uniformidad. Aquí, sin simulación:
#   K2 = una propuesta 2 x 2 de c04_dc_cadena; KL = una propuesta de lazo; un paso de c04_dc_cadena es P = K2^3 KL.
#   Kc = un paso de c04_paso (curveball restringido).
# Para cada uno se comprueba que es estocástico por filas y por columnas (doblemente estocástico: la uniforme es
# estacionaria) y simétrico (reversible respecto a la uniforme), y se cuentan las clases comunicantes de P y de Kc.
# Después se valida cada implementación contra su núcleo exacto con las TRANSICIONES de un paso simuladas (dado el estado
# actual, el siguiente es multinomial con la fila exacta: la prueba no sufre por la autocorrelación): G de razón de
# verosimilitud sumada sobre estados. Implementaciones: c04_dc_cadena literal de R (entre = 1), lazos_pasos en C++ y
# curveball_pasos en C++; c04_paso literal de R también.
# Uso: Rscript v2_01b_nucleo_exacto.R    Salidas: tablas/v2_01b_*.csv y la consola
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
clave <- function(X) { X[is.na(X)] <- 0; paste(as.integer(X), collapse = "") }
de_clave <- function(k, m, n) matrix(as.integer(strsplit(k, "")[[1]]), m, n)
enumera <- function(Y) {
  O <- !is.na(Y); Y0 <- Y; Y0[!O] <- 0; r <- rowSums(Y0); cs <- colSums(Y0)
  opciones <- lapply(seq_len(nrow(Y)), function(i) { p <- which(O[i, ]); if (r[i] == 0) list(integer(0)) else if (length(p) == r[i]) list(p) else combn(p, r[i], simplify = FALSE) })
  out <- character(0)
  rec <- function(i, X) { if (i > nrow(Y)) { if (all(colSums(X) == cs)) out <<- c(out, clave(X)); return(invisible()) }
    for (s in opciones[[i]]) { Z <- X; Z[i, s] <- 1; if (all(colSums(Z) <= cs)) rec(i + 1, Z) } }
  rec(1, matrix(0, nrow(Y), ncol(Y))); out
}
nucleos <- function(E, O, L) {
  m <- nrow(O); n <- ncol(O); N <- length(E); K2 <- KL <- Kc <- matrix(0, N, N); nL <- length(L)
  for (s in seq_len(N)) { X <- de_clave(E[s], m, n)
    for (a in 1:m) for (b in 1:m) if (a != b) { pab <- 1 / (m * (m - 1))
      ia <- which(X[a, ] == 1); ib <- which(X[b, ] == 1)
      if (length(ia) == 0 || length(ib) == 0) K2[s, s] <- K2[s, s] + pab else
        for (i in ia) for (j in ib) { pr <- pab / length(ia) / length(ib)
          if (X[a, j] == 0 && X[b, i] == 0 && O[a, j] && O[b, i]) { Z <- X; Z[a, i] <- 0; Z[b, i] <- 1; Z[b, j] <- 0; Z[a, j] <- 1
            t <- match(clave(Z), E); K2[s, t] <- K2[s, t] + pr } else K2[s, s] <- K2[s, s] + pr }
      sa <- which(X[a, ] == 1 & X[b, ] == 0 & O[b, ]); sb <- which(X[b, ] == 1 & X[a, ] == 0 & O[a, ])
      if (length(sa) == 0 || length(sb) == 0) Kc[s, s] <- Kc[s, s] + pab else {
        P <- c(sa, sb); S <- combn(length(P), length(sa)); if (!is.matrix(S)) S <- matrix(S, nrow = length(sa))
        for (c in seq_len(ncol(S))) { Z <- X; Z[a, P] <- 0; Z[b, P] <- 0; Z[a, P[S[, c]]] <- 1; Z[b, P[-S[, c]]] <- 1
          t <- match(clave(Z), E); Kc[s, t] <- Kc[s, t] + pab / ncol(S) } }
    }
    if (nL == 0) KL[s, s] <- 1 else for (e in L) { G <- as.matrix(expand.grid(e$listas)); pr <- 1 / nL / nrow(G)
      for (r in seq_len(nrow(G))) { f <- G[r, ]; ia <- cbind(e$ciclo, f); ib <- cbind(e$sig, f); Z <- NULL
        if (all(X[ia] == 1) && all(X[ib] == 0)) { Z <- X; Z[ia] <- 0; Z[ib] <- 1 } else if (all(X[ia] == 0) && all(X[ib] == 1)) { Z <- X; Z[ia] <- 1; Z[ib] <- 0 }
        t <- if (is.null(Z)) s else match(clave(Z), E); KL[s, t] <- KL[s, t] + pr } }
  }
  stopifnot(!anyNA(K2), !anyNA(Kc), !anyNA(KL))
  list(K2 = K2, KL = KL, Kc = Kc, P = K2 %*% K2 %*% K2 %*% KL)
}
clases <- function(K) { g <- igraph::graph_from_adjacency_matrix((K > 1e-14) * 1, mode = "directed"); igraph::components(g, mode = "strong")$no }
prueba_G <- function(desde, hacia, K) {                            # transiciones simuladas frente a las filas exactas
  G <- 0; gl <- 0
  for (s in unique(desde)) { h <- hacia[desde == s]; p <- K[s, ]; sop <- which(p > 1e-14)
    if (any(!(h %in% sop))) return(c(G = Inf, gl = NA, p = 0))
    o <- tabulate(match(h, sop), length(sop)); e <- length(h) * p[sop]
    G <- G + 2 * sum(ifelse(o > 0, o * log(o / e), 0)); gl <- gl + length(sop) - 1 }
  c(G = G, gl = gl, p = if (gl > 0) pchisq(G, gl, lower.tail = FALSE) else NA_real_)
}

casos <- list(); k <- 0
Y <- matrix(NA_real_, 3, 3); Y[1, 1] <- 1; Y[2, 1] <- 0; Y[2, 2] <- 1; Y[3, 2] <- 0; Y[3, 3] <- 1; Y[1, 3] <- 0
k <- k + 1; casos[[k]] <- list(nombre = "contraejemplo 3x3", Y = Y)
Y <- matrix(NA_real_, 4, 4); for (i in 1:4) { Y[i, i] <- 1; Y[i, (i %% 4) + 1] <- 0 }
k <- k + 1; casos[[k]] <- list(nombre = "contraejemplo 4x4 (grado 4)", Y = Y)
for (fam in list(list(m = 4, n = 7, p = 0.25, s = 1:30, base = 1000), list(m = 5, n = 6, p = 0.40, s = 1:40, base = 3000),
                 list(m = 5, n = 7, p = 0.35, s = 1:30, base = 5000), list(m = 6, n = 6, p = 0.45, s = 1:30, base = 7000))) {
  for (s in fam$s) { set.seed(fam$base + s); Y <- matrix(rbinom(fam$m * fam$n, 1, 0.4), fam$m, fam$n)
    Y[matrix(runif(fam$m * fam$n) < fam$p, fam$m, fam$n)] <- NA
    k <- k + 1; casos[[k]] <- list(nombre = sprintf("%dx%d, %d %% sin observar, semilla %d", fam$m, fam$n, round(100 * fam$p), fam$base + s), Y = Y) }
}
filas <- list(); t0 <- Sys.time()
for (cc in casos) {
  Y <- cc$Y; O <- !is.na(Y); m <- nrow(Y); n <- ncol(Y)
  E <- enumera(Y); if (length(E) < 2 || length(E) > 250) next
  L <- c04_dc_lazos(O); A <- aplana(L); K <- nucleos(E, O, L)
  chk <- function(M) c(filas = max(abs(rowSums(M) - 1)), columnas = max(abs(colSums(M) - 1)), simetria = max(abs(M - t(M))))
  c2 <- chk(K$K2); cl <- chk(K$KL); cP <- chk(K$P); cc_ <- chk(K$Kc)
  # transiciones de un paso desde estados al azar (uniformes), con cada implementación
  N <- if (length(E) <= 80) 150 * length(E) else 0; set.seed(31 + length(filas))
  desde <- sample.int(length(E), N, replace = TRUE)
  hR <- hC <- hcb <- hcbR <- integer(N)
  for (u in seq_len(N)) { X <- de_clave(E[desde[u]], m, n); Yi <- X + 0; Yi[!O] <- NA
    hR[u] <- match(clave(c04_dc_cadena(Yi, 1, semilla = 1e6 + u, quemado = 0, entre = 1)$reps[[1]]), E)
    hC[u] <- match(clave(paso_lazos(X, O, A, 1)$X), E)
    hcb[u] <- match(clave(paso_curveball(X, O, 1)), E)
    hcbR[u] <- match(clave(c04_paso(X + 0, O)), E) }
  if (N > 0) { gR <- prueba_G(desde, hR, K$P); gC <- prueba_G(desde, hC, K$P); gcb <- prueba_G(desde, hcb, K$Kc); gcbR <- prueba_G(desde, hcbR, K$Kc) } else
    gR <- gC <- gcb <- gcbR <- c(G = NA, gl = NA, p = NA_real_)
  filas[[length(filas) + 1]] <- data.frame(caso = cc$nombre, matrices = length(E), lazos3 = sum(attr(L, "cuenta")[, "lazos"]),
    clases_paso_lazos = clases(K$P), clases_curveball = clases(K$Kc),
    lazos_err_filas = cP[["filas"]], lazos_err_columnas = cP[["columnas"]], K2_err_simetria = c2[["simetria"]], KL_err_simetria = cl[["simetria"]],
    curveball_err_columnas = cc_[["columnas"]], curveball_err_simetria = cc_[["simetria"]], transiciones = N,
    p_G_lazosR = gR[["p"]], p_G_lazosC = gC[["p"]], p_G_curveballC = gcb[["p"]], p_G_curveballR = gcbR[["p"]])
  cat(format(Sys.time(), "%H:%M:%S"), cc$nombre, "listo\n")
}
T <- do.call(rbind, filas)
op <- options(width = 250); print(format(T, digits = 3), row.names = FALSE)
cat("\nsegundos:", round(as.numeric(Sys.time() - t0, units = "secs")), "\n")
cat("casos:", nrow(T), "; con lazos de grado 3 o más:", sum(T$lazos3 > 0), "\n")
cat("máximo error: filas", max(T$lazos_err_filas), "; columnas (paso de lazos)", max(T$lazos_err_columnas), "; simetría K2", max(T$K2_err_simetria),
    "; simetría KL", max(T$KL_err_simetria), "; columnas curveball", max(T$curveball_err_columnas), "; simetría curveball", max(T$curveball_err_simetria), "\n")
cat("clases comunicantes: paso de lazos con más de una en", sum(T$clases_paso_lazos > 1), "casos; curveball con más de una en", sum(T$clases_curveball > 1), "casos\n")
for (v in c("p_G_lazosR", "p_G_lazosC", "p_G_curveballC", "p_G_curveballR"))
  cat(v, ": p < 0,01 en", sum(T[[v]] < 0.01, na.rm = TRUE), "de", sum(!is.na(T[[v]])), "; KS contra la uniforme p =", signif(suppressWarnings(ks.test(T[[v]][!is.na(T[[v]])], "punif")$p.value), 3), "\n")
write.csv(T, file.path(V2, "tablas", "v2_01b_nucleo_exacto.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("FIN\n")
