# V2, paso 1: verificación de la cadena de lazos y del curveball restringido en casos pequeños con máscara.
# (1) Los lazos sin cuerdas que enumera c04_dc_lazos son TODOS los ciclos inducidos de longitud 2g (g >= 3) del grafo de
#     celdas observadas: se cuentan por fuerza bruta (todo subconjunto de g medios y g nodos cuyo subgrafo inducido es un
#     solo ciclo) y se comparan.
# (2) Componentes exactas del grafo de movimientos sobre el conjunto enumerado de matrices con esos márgenes y esa máscara:
#     (a) solo intercambios 2 x 2 (lo que alcanza el curveball: cada intercambio del curveball entre dos medios es una
#     sucesión de intercambios 2 x 2 entre esos medios, y al revés); (b) intercambios 2 x 2 más lazos de c04_dc_lazos.
# (3) Simulación desde tres inicios distintos (la primera, la del medio y la última matriz enumerada): la cadena de lazos
#     literal de R (c04_dc_cadena), su traducción a C++ (lazos_pasos) y el curveball en C++ (curveball_pasos, traducción de
#     c04_paso). Se cuenta cuántas matrices del conjunto (o de la componente del inicio, para el curveball) no se visitan y
#     se contrasta la uniformidad (ji cuadrado sobre réplicas espaciadas) y la distancia de variación total.
# Uso: Rscript v2_01_verifica.R    Salidas: tablas/v2_01_*.csv, salidas/v2_01_verifica.txt (vía la consola)
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
clave <- function(X) { X[is.na(X)] <- 0; paste(as.integer(X), collapse = "") }
de_clave <- function(k, m, n) matrix(as.integer(strsplit(k, "")[[1]]), m, n)
enumera <- function(Y) {                                           # copia de F9/04_mezcla_nulo.R
  O <- !is.na(Y); Y0 <- Y; Y0[!O] <- 0; r <- rowSums(Y0); cs <- colSums(Y0)
  opciones <- lapply(seq_len(nrow(Y)), function(i) { p <- which(O[i, ]); if (r[i] == 0) list(integer(0)) else if (length(p) == r[i]) list(p) else combn(p, r[i], simplify = FALSE) })
  out <- character(0)
  rec <- function(i, X) { if (i > nrow(Y)) { if (all(colSums(X) == cs)) out <<- c(out, clave(X)); return(invisible()) }
    for (s in opciones[[i]]) { Z <- X; Z[i, s] <- 1; if (all(colSums(Z) <= cs)) rec(i + 1, Z) } }
  rec(1, matrix(0, nrow(Y), ncol(Y))); out
}
# (1) ciclos inducidos por fuerza bruta
ciclos_inducidos <- function(O) {
  m <- nrow(O); n <- ncol(O); tot <- 0
  for (g in 3:min(m, n)) {
    S <- combn(m, g); T <- combn(n, g)
    for (s in seq_len(ncol(S))) for (t in seq_len(ncol(T))) {
      A <- O[S[, s], T[, t], drop = FALSE]
      if (all(rowSums(A) == 2) && all(colSums(A) == 2)) {       # 2-regular: unión de ciclos; ¿uno solo?
        vis <- c(TRUE, rep(FALSE, g - 1)); fila <- 1; prev_col <- 0; pasos <- 0
        repeat { cols <- which(A[fila, ]); c1 <- if (cols[1] != prev_col) cols[1] else cols[2]
          filas <- which(A[, c1]); f2 <- if (filas[1] != fila) filas[1] else filas[2]
          prev_col <- c1; fila <- f2; pasos <- pasos + 1; if (vis[fila]) break; vis[fila] <- TRUE }
        if (all(vis) && pasos == g) tot <- tot + 1
      }
    }
  }
  tot
}
# (2) vecinos por intercambio 2 x 2 y por lazos
vecinos <- function(X, O, L, con_lazos) {
  m <- nrow(X); out <- character(0)
  for (a in 1:m) for (b in 1:m) if (a < b) {
    I <- which(X[a, ] == 1 & X[b, ] == 0 & O[b, ]); J <- which(X[b, ] == 1 & X[a, ] == 0 & O[a, ])
    for (i in I) for (j in J) { Z <- X; Z[a, i] <- 0; Z[b, i] <- 1; Z[b, j] <- 0; Z[a, j] <- 1; out <- c(out, clave(Z)) }
  }
  if (con_lazos) for (e in L) {
    G <- as.matrix(expand.grid(e$listas))
    for (r in seq_len(nrow(G))) { f <- G[r, ]; ia <- cbind(e$ciclo, f); ib <- cbind(e$sig, f)
      if (all(X[ia] == 1) && all(X[ib] == 0)) { Z <- X; Z[ia] <- 0; Z[ib] <- 1; out <- c(out, clave(Z)) }
      else if (all(X[ia] == 0) && all(X[ib] == 1)) { Z <- X; Z[ia] <- 1; Z[ib] <- 0; out <- c(out, clave(Z)) } }
  }
  unique(out)
}
componentes <- function(E, O, L, con_lazos) {
  m <- nrow(O); n <- ncol(O); idx <- seq_along(E); comp <- idx
  raiz <- function(i) { while (comp[i] != i) i <- comp[i]; i }
  for (k in idx) { X <- de_clave(E[k], m, n); v <- match(vecinos(X, O, L, con_lazos), E)
    if (anyNA(v)) stop("un movimiento salió del conjunto enumerado")
    for (w in v) { r1 <- raiz(k); r2 <- raiz(w); if (r1 != r2) comp[r2] <- r1 } }
  vapply(idx, raiz, 0)
}
uniformidad <- function(v, E) { f <- table(factor(v, levels = E))
  if (length(E) < 2) return(c(no_visitadas = sum(f == 0), ji2_p = NA_real_, vt = 0))
  c(no_visitadas = sum(f == 0), ji2_p = suppressWarnings(chisq.test(f)$p.value), vt = 0.5 * sum(abs(f / length(v) - 1 / length(E)))) }

casos <- list(); k <- 0
Y <- matrix(NA_real_, 3, 3); Y[1, 1] <- 1; Y[2, 1] <- 0; Y[2, 2] <- 1; Y[3, 2] <- 0; Y[3, 3] <- 1; Y[1, 3] <- 0
k <- k + 1; casos[[k]] <- list(nombre = "contraejemplo 3x3", Y = Y)
Y <- matrix(NA_real_, 4, 4); for (i in 1:4) { Y[i, i] <- 1; Y[i, (i %% 4) + 1] <- 0 }
k <- k + 1; casos[[k]] <- list(nombre = "contraejemplo 4x4 (grado 4)", Y = Y)
Y <- cbind(matrix(c(1, 0, NA, NA, 1, 0, 0, NA, 1), 3, 3, byrow = TRUE), matrix(c(1, 0, 1, 0, 1, 1), 3, 2))
k <- k + 1; casos[[k]] <- list(nombre = "grado 3 con más columnas", Y = Y)
for (fam in list(list(m = 4, n = 7, p = 0.25, s = 1:30, base = 1000), list(m = 5, n = 6, p = 0.40, s = 1:40, base = 3000),
                 list(m = 5, n = 7, p = 0.35, s = 1:30, base = 5000), list(m = 6, n = 6, p = 0.45, s = 1:30, base = 7000))) {
  for (s in fam$s) { set.seed(fam$base + s); Y <- matrix(rbinom(fam$m * fam$n, 1, 0.4), fam$m, fam$n)
    Y[matrix(runif(fam$m * fam$n) < fam$p, fam$m, fam$n)] <- NA
    k <- k + 1; casos[[k]] <- list(nombre = sprintf("%dx%d, %d %% sin observar, semilla %d", fam$m, fam$n, round(100 * fam$p), fam$base + s), Y = Y) }
}
filas <- list(); filas_sim <- list(); t0 <- Sys.time()
for (cc in casos) {
  Y <- cc$Y; O <- !is.na(Y); m <- nrow(Y); n <- ncol(Y)
  E <- enumera(Y); if (length(E) < 2 || length(E) > 600) next
  L <- c04_dc_lazos(O); A <- aplana(L); nl <- sum(attr(L, "cuenta")[, "lazos"])
  nb <- ciclos_inducidos(O)
  c2 <- componentes(E, O, L, FALSE); cl <- componentes(E, O, L, TRUE)
  filas[[length(filas) + 1]] <- data.frame(caso = cc$nombre, medios = m, nodos = n, sin_observar = sum(!O), matrices = length(E),
    lazos_c04 = nl, ciclos_inducidos_fuerza_bruta = nb, componentes_solo_2x2 = length(unique(c2)), componentes_2x2_y_lazos = length(unique(cl)))
  N <- max(2000, 25 * length(E)); inis <- unique(c(1, ceiling(length(E) / 2), length(E)))
  for (q in seq_along(inis)) {
    X0 <- de_clave(E[inis[q]], m, n); Yi <- X0 + 0; Yi[!O] <- NA
    r1 <- c04_dc_cadena(Yi, N, semilla = 100 * q + 1, quemado = 200, entre = 3)
    v1 <- vapply(r1$reps, clave, "")
    X <- X0; storage.mode(X) <- "integer"; set.seed(100 * q + 2); X <- paso_lazos(X, O, A, 200)$X
    v2 <- character(N); for (b in seq_len(N)) { X <- paso_lazos(X, O, A, 3)$X; v2[b] <- clave(X) }
    X <- X0; storage.mode(X) <- "integer"; set.seed(100 * q + 3); X <- paso_curveball(X, O, 200)
    v3 <- character(N); for (b in seq_len(N)) { X <- paso_curveball(X, O, 3); v3[b] <- clave(X) }
    Ec <- E[c2 == c2[inis[q]]]                                     # componente del inicio para el curveball
    u1 <- uniformidad(v1, E); u2 <- uniformidad(v2, E); u3 <- uniformidad(v3, Ec)
    filas_sim[[length(filas_sim) + 1]] <- data.frame(caso = cc$nombre, matrices = length(E), inicio = inis[q], replicas = N,
      lazosR_no_visitadas = u1[["no_visitadas"]], lazosR_ji2_p = u1[["ji2_p"]], lazosR_vt = u1[["vt"]],
      lazosC_no_visitadas = u2[["no_visitadas"]], lazosC_ji2_p = u2[["ji2_p"]], lazosC_vt = u2[["vt"]],
      curveball_matrices_componente = length(Ec), curveball_fuera_de_componente = sum(!(v3 %in% Ec)),
      curveball_no_visitadas_componente = u3[["no_visitadas"]], curveball_ji2_p = u3[["ji2_p"]], curveball_vt = u3[["vt"]])
  }
}
T1 <- do.call(rbind, filas); T2 <- do.call(rbind, filas_sim)
op <- options(width = 250); print(T1, row.names = FALSE); print(format(T2, digits = 3), row.names = FALSE)
cat("\nsegundos:", round(as.numeric(Sys.time() - t0, units = "secs")), "\n")
cat("casos:", nrow(T1), "; con lazos de grado 3 o más:", sum(T1$lazos_c04 > 0),
    "; c04_dc_lazos = fuerza bruta en todos:", all(T1$lazos_c04 == T1$ciclos_inducidos_fuerza_bruta),
    "; casos donde el 2x2 (curveball) parte el conjunto:", sum(T1$componentes_solo_2x2 > 1),
    "; casos donde 2x2 y lazos dejan más de una componente:", sum(T1$componentes_2x2_y_lazos > 1), "\n")
cat("simulaciones:", nrow(T2), "; lazos R con matrices sin visitar:", sum(T2$lazosR_no_visitadas > 0), "; lazos C++ sin visitar:", sum(T2$lazosC_no_visitadas > 0),
    "; ji2 p < 0,01: lazos R", sum(T2$lazosR_ji2_p < 0.01), ", lazos C++", sum(T2$lazosC_ji2_p < 0.01), ", curveball (en su componente)", sum(T2$curveball_ji2_p < 0.01),
    "; curveball fuera de su componente:", sum(T2$curveball_fuera_de_componente), "; curveball sin visitar dentro de su componente:", sum(T2$curveball_no_visitadas_componente > 0), "\n")
cat("p de ji2 (uniforme bajo H0, se espera ~1 % bajo 0,01): lazos R mín", signif(min(T2$lazosR_ji2_p), 3), "; C++ mín", signif(min(T2$lazosC_ji2_p), 3),
    "; curveball mín", signif(min(T2$curveball_ji2_p, na.rm = TRUE), 3), "\n")
cat("KS de los p de ji2 contra la uniforme: lazos R", signif(ks.test(T2$lazosR_ji2_p, "punif")$p.value, 3), "; lazos C++", signif(ks.test(T2$lazosC_ji2_p, "punif")$p.value, 3), "\n")
write.csv(T1, file.path(V2, "tablas", "v2_01_casos.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(T2, file.path(V2, "tablas", "v2_01_simulaciones.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("FIN\n")
