# La cadena de lazos muestrea de manera uniforme con celdas prohibidas: prueba en casos enumerables.
#
# Para cada caso se arma una matriz pequeña de medios por nodos con celdas prohibidas (sin observar, fijas en 0), se
# enumeran por fuerza bruta todas las matrices 0/1 con los mismos márgenes y la misma máscara, y se comprueba:
#   1. conexión exacta (búsqueda en anchura sobre el conjunto enumerado) con solo los intercambios de cuatro celdas
#      (2 x 2) y con los intercambios más los lazos sin cuerdas de grado 3 o más (c04_dc_lazos);
#   2. con la misma función de la cadena que usa el análisis (lazos_pasos de analisis/comun/nucleos.cpp, llamada con
#      paso_lazos de analisis/a02_red/nulo_lazos/v2_comun.R: tres propuestas 2 x 2 y una de lazo por paso), las
#      frecuencias de visita frente a la uniforme (ji cuadrado), con 40 pasos entre muestras (adelgazamiento) y 200 de
#      calentamiento; tasa de aceptación de cada tipo de propuesta.
# Casos: (a) el contraejemplo de grado 3 (3 medios por 3 nodos) ampliado con dos nodos sin prohibiciones y un cuarto
# medio, construido a mano para que los intercambios 2 x 2 no basten; (b) y (c) máscaras al azar de 4 medios por 7 nodos
# (semilla 2026121510), las dos primeras cuyo conjunto tiene entre 30 y 300 matrices y cuya máscara admite lazos de
# grado 3 o más (en ellas se informa si los intercambios 2 x 2 bastan o no). Semillas de la cadena: 2026121511 + caso.
# Por qué la propuesta es simétrica (nucleos.cpp, lazos_pasos): en la propuesta 2 x 2 (líneas 52 a 57) se elige el par
# ordenado de medios (a, b) con probabilidad 1/(m(m-1)), un 1 de a al azar entre sus d_a unos y un 1 de b entre sus d_b;
# el movimiento inverso elige el mismo par y los unos movidos, con la misma probabilidad 1/(m(m-1) d_a d_b) porque el
# intercambio conserva los grados de a y de b. En la de lazo (líneas 66 y 67) el ciclo y el nodo de cada tramo se eligen
# sin mirar la matriz, y el volteo es válido en los dos sentidos (líneas 73 y 78). Toda propuesta inválida deja la matriz
# igual. Con propuesta simétrica y aceptación de todo movimiento válido, la uniforme es estacionaria; si además la
# cadena es irreducible (punto 1) y aperiódica (hay rechazos), es la distribución límite.
# Salida: resultados/sensibilidad/k5_cadena_uniforme.csv. Uso: Rscript analisis/a10_sensibilidad/05_cadena_uniforme_prohibidas.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
SAL <- file.path(RESULTADOS, "sensibilidad"); dir.create(SAL, showWarnings = FALSE, recursive = TRUE)

clave <- function(X) paste(as.integer(X), collapse = "")
enumera <- function(X0, O) {                                       # todas las matrices con los márgenes y la máscara
  r <- rowSums(X0); cs <- colSums(X0); out <- character(0)
  opciones <- lapply(seq_len(nrow(X0)), function(i) { p <- which(O[i, ])
    if (r[i] == 0) list(integer(0)) else if (length(p) == r[i]) list(p) else combn(p, r[i], simplify = FALSE) })
  rec <- function(i, X) { if (i > nrow(X0)) { if (all(colSums(X) == cs)) out <<- c(out, clave(X)); return(invisible()) }
    for (s in opciones[[i]]) { Z <- X; Z[i, s] <- 1L; if (all(colSums(Z) <= cs)) rec(i + 1, Z) } }
  rec(1, matrix(0L, nrow(X0), ncol(X0))); out
}
vecinos <- function(X, O, L) {                                     # movimientos 2 x 2 y, si L no es NULL, de lazo
  m <- nrow(X); out <- character(0)
  for (a in 1:m) for (b in 1:m) if (a != b) for (i in which(X[a, ] == 1)) for (j in which(X[b, ] == 1))
    if (X[a, j] == 0 && X[b, i] == 0 && O[a, j] && O[b, i]) { Z <- X; Z[a, i] <- 0L; Z[b, i] <- 1L; Z[b, j] <- 0L; Z[a, j] <- 1L; out <- c(out, clave(Z)) }
  for (e in L) { f <- as.matrix(expand.grid(e$listas))
    for (r in seq_len(nrow(f))) { ia <- cbind(e$ciclo, f[r, ]); ib <- cbind(e$sig, f[r, ])
      if (all(X[ia] == 1) && all(X[ib] == 0)) { Z <- X; Z[ia] <- 0L; Z[ib] <- 1L; out <- c(out, clave(Z)) }
      if (all(X[ia] == 0) && all(X[ib] == 1)) { Z <- X; Z[ia] <- 1L; Z[ib] <- 0L; out <- c(out, clave(Z)) } } }
  unique(out)
}
alcanzables <- function(X0, O, L) {                                # búsqueda en anchura desde X0
  vistos <- clave(X0); cola <- list(X0); dims <- dim(X0)
  while (length(cola)) { X <- cola[[1]]; cola <- cola[-1]
    for (k in setdiff(vecinos(X, O, L), vistos)) { vistos <- c(vistos, k); cola[[length(cola) + 1]] <- matrix(as.integer(strsplit(k, "")[[1]]), dims[1]) } }
  vistos
}
caso <- function(nombre, X0, O, semilla, N = 0L, ENTRE = 40L) {
  storage.mode(X0) <- "integer"; X0[!O] <- 0L
  E <- enumera(X0, O); L <- c04_dc_lazos(O); A <- aplana(L)
  r2 <- length(alcanzables(X0, O, NULL)); rl <- length(alcanzables(X0, O, L))
  if (N == 0L) N <- 200L * length(E)
  set.seed(semilla); res <- paso_lazos(X0, O, A, 200L); X <- res$X; cnt <- c(0, 0, 0, 0); v <- character(N)
  for (b in seq_len(N)) { res <- paso_lazos(X, O, A, ENTRE); X <- res$X; cnt <- cnt + res$pasos; v[b] <- clave(X) }
  f <- table(factor(v, levels = E)); ct <- suppressWarnings(chisq.test(f))
  data.frame(caso = nombre, medios = nrow(X0), nodos = ncol(X0), celdas_prohibidas = sum(!O), matrices = length(E),
             alcanzables_solo_2x2 = r2, alcanzables_con_lazos = rl, lazos_grado3_o_mas = sum(attr(L, "cuenta")[, "lazos"]),
             muestras = N, pasos_entre_muestras = ENTRE, no_visitadas = sum(f == 0), fuera_del_conjunto = sum(!(v %in% E)),
             ji2 = unname(ct$statistic), gl = unname(ct$parameter), p = ct$p.value,
             frec_min = min(f), frec_max = max(f), esperada = N / length(E),
             aceptacion_2x2 = cnt[2] / cnt[1], aceptacion_lazo = if (cnt[3] > 0) cnt[4] / cnt[3] else NA_real_, semilla = semilla)
}

R <- list()
# (a) contraejemplo de grado 3 ampliado: medios 1 a 3 forman un lazo con dos nodos por tramo (nodos 1 y 2 observados solo
#     por los medios 1 y 2; 3 y 4 solo por 2 y 3; 5 y 6 solo por 1 y 3: a cada nodo le está prohibido el tercer medio);
#     cada medio tiene dos notas en esos seis nodos y cada nodo una. Los medios 4 y 5 ocupan los nodos 7 a 10 sin
#     prohibiciones (dos notas cada uno, una por nodo). Los intercambios 2 x 2 no cambian cuántos nodos de cada tramo
#     tiene cada medio; solo los lazos lo cambian. Con dos nodos por tramo la propuesta de lazo a veces es inválida, lo
#     que hace la cadena aperiódica (con un solo nodo por tramo el lazo se voltea en cada paso y la cadena tiene periodo 2).
O <- matrix(FALSE, 5, 10); O[1, c(1, 2, 5, 6)] <- TRUE; O[2, 1:4] <- TRUE; O[3, 3:6] <- TRUE; O[4:5, 7:10] <- TRUE
X0 <- matrix(0L, 5, 10); X0[1, c(1, 5)] <- 1L; X0[2, c(2, 3)] <- 1L; X0[3, c(4, 6)] <- 1L; X0[4, 7:8] <- 1L; X0[5, 9:10] <- 1L
R[[1]] <- caso("a: lazo de grado 3 ampliado", X0, O, 2026121511L)
# (b) y (c): máscaras al azar
set.seed(2026121510); hallados <- 0; intento <- 0
while (hallados < 2 && intento < 5000) { intento <- intento + 1
  O <- matrix(runif(28) < 0.6, 4, 7); X0 <- matrix(0L, 4, 7); X0[O] <- as.integer(runif(sum(O)) < 0.5)
  if (any(rowSums(X0) == 0) || any(colSums(X0) == 0)) next
  E <- enumera(X0, O); if (length(E) < 30 || length(E) > 300) next
  if (sum(attr(c04_dc_lazos(O), "cuenta")[, "lazos"]) == 0) next
  hallados <- hallados + 1; sem <- .Random.seed
  R[[length(R) + 1]] <- caso(paste0(c("b", "c")[hallados], ": máscara al azar, intento ", intento), X0, O, 2026121511L + hallados)
  .Random.seed <<- sem }
T <- do.call(rbind, R); op <- options(width = 250); print(T, digits = 4); options(op)
write.csv(T, file.path(SAL, "k5_cadena_uniforme.csv"), row.names = FALSE, fileEncoding = "UTF-8")
