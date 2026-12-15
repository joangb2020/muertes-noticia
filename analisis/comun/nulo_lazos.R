# Cadena de lazos sin cuerdas para el nulo de márgenes fijos con celdas prohibidas.
# Copia literal de c04_dc_lazos y c04_dc_cadena (entrega_v13/calculo/c04/nulo_dos_cadenas.R, líneas 14 a 77), sin cambios.
# c04_dc_lazos(O) enumera los lazos de grado 3 o más que admite la máscara O; c04_dc_cadena es la versión en R de la cadena
# (la rápida está en nucleos.cpp, función lazos_pasos). Rao et al. (1996); Aoki y Takemura (2005).

# Lazos sin cuerdas de grado 3 o más que admite la máscara O (medios por nodos; TRUE = celda observada). Para cada conjunto S de
# g medios, un nodo sirve si observa exactamente dos medios de S; un lazo es un ciclo que pasa por los g medios usando, entre
# cada dos medios seguidos, un nodo que observa justo esos dos. Devuelve una entrada por ciclo de medios, con la lista de
# nodos de cada tramo, y la cuenta de lazos por grado. La búsqueda es exhaustiva: recorre todos los grados hasta el número de medios.
c04_dc_lazos <- function(O) {
  m <- nrow(O); entradas <- list(); cuenta <- matrix(0, m, 2, dimnames = list(seq_len(m), c("ciclos", "lazos")))
  for (g in seq_len(m)[-(1:2)]) {
    S_todos <- utils::combn(m, g)
    for (s in seq_len(ncol(S_todos))) {
      S <- S_todos[, s]; cand <- which(colSums(O[S, , drop = FALSE]) == 2)
      if (length(cand) < g) next
      pos <- which(O[S, cand, drop = FALSE], arr.ind = TRUE)            # dos filas por nodo, en orden
      p1 <- pos[seq(1, nrow(pos), 2), 1]; p2 <- pos[seq(2, nrow(pos), 2), 1]
      A <- matrix(FALSE, g, g); A[cbind(p1, p2)] <- TRUE; A <- A | t(A)
      if (any(rowSums(A) < 2)) next
      nodos_de <- function(a, b) cand[p1 == min(a, b) & p2 == max(a, b)]
      camino <- integer(g); camino[1] <- 1L; usado <- rep(FALSE, g); usado[1] <- TRUE
      buscar <- function(k) {                                            # ciclos que pasan por los g medios, cada uno una vez
        if (k > g) {
          if (A[camino[g], 1] && camino[2] < camino[g]) {
            sig <- c(camino[-1], camino[1]); listas <- lapply(seq_len(g), function(i) nodos_de(camino[i], sig[i]))
            entradas[[length(entradas) + 1]] <<- list(ciclo = S[camino], sig = S[sig], listas = listas)
            cuenta[g, "ciclos"] <<- cuenta[g, "ciclos"] + 1; cuenta[g, "lazos"] <<- cuenta[g, "lazos"] + prod(lengths(listas))
          }
          return(invisible(NULL))
        }
        for (v in which(A[camino[k - 1], ] & !usado)) { camino[k] <<- v; usado[v] <<- TRUE; buscar(k + 1); usado[v] <<- FALSE }
      }
      buscar(2)
    }
  }
  attr(entradas, "cuenta") <- cuenta
  entradas
}
# La segunda cadena. En cada paso: de_dos propuestas de grado 2 (se eligen dos medios a y b, una nota de a en el nodo i y una
# de b en el nodo j; si las celdas cruzadas están observadas y valen 0, la nota de a pasa a j y la de b a i) y una propuesta de
# lazo de grado 3 o más (un ciclo de medios al azar y un nodo al azar por tramo; se voltea si alterna). Las dos propuestas son
# simétricas y conservan el número de notas de cada medio y de cada nodo y la posición de cada NA.
c04_dc_cadena <- function(Y, B, semilla, quemado = 5000, entre = 100, de_dos = 3) {
  set.seed(semilla); O <- !is.na(Y); X <- Y; X[!O] <- 0; m <- nrow(X)
  L <- c04_dc_lazos(O); nL <- length(L); n <- c(propuestas2 = 0, aceptadas2 = 0, propuestas_lazo = 0, aceptadas_lazo = 0)
  reps <- vector("list", B)
  for (t in seq_len(quemado + B * entre)) {
    for (u in seq_len(de_dos)) {
      ab <- sample.int(m, 2); a <- ab[1]; b <- ab[2]; ia <- which(X[a, ] == 1); ib <- which(X[b, ] == 1)
      if (length(ia) && length(ib)) {
        i <- ia[sample.int(length(ia), 1)]; j <- ib[sample.int(length(ib), 1)]
        if (X[a, j] == 0 && X[b, i] == 0 && O[a, j] && O[b, i]) { X[a, i] <- 0; X[b, i] <- 1; X[b, j] <- 0; X[a, j] <- 1; n[2] <- n[2] + 1 }
      }
    }
    n[1] <- n[1] + de_dos
    if (nL) {
      e <- L[[sample.int(nL, 1)]]; f <- vapply(e$listas, function(l) l[sample.int(length(l), 1)], 0L)
      ia <- cbind(e$ciclo, f); ib <- cbind(e$sig, f); va <- X[ia]; vb <- X[ib]
      if (all(va == 1) && all(vb == 0)) { X[ia] <- 0; X[ib] <- 1; n[4] <- n[4] + 1 }
      else if (all(va == 0) && all(vb == 1)) { X[ia] <- 1; X[ib] <- 0; n[4] <- n[4] + 1 }
      n[3] <- n[3] + 1
    }
    if (t > quemado && (t - quemado) %% entre == 0) { Xk <- X; Xk[!O] <- NA; reps[[(t - quemado) / entre]] <- Xk }
  }
  Y0 <- Y; Y0[!O] <- 0                                                   # control: márgenes y máscara intactos
  if (!all(rowSums(X) == rowSums(Y0)) || !all(colSums(X) == colSums(Y0)) || any(X[!O] != 0)) stop("c04_dc_cadena(): la cadena cambió un margen o una celda NA")
  list(reps = reps, pasos = n, lazos = attr(L, "cuenta"))
}
