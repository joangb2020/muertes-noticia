# C1 (parte en R). Pruebas del juguete y de las cadenas.
#
# 1. El NODF de cada una de las matrices enumeradas por 20_juguete.py, recalculado con c04_nodf (red_comun.R), debe
#    coincidir con el de la versión en Python (analisis/comun/nodf.py).
# 2. En el juguete (sin celdas sin observar) la cadena de lazos (lazos_pasos, nucleos.cpp) y la bola curva
#    (curveball_pasos) deben visitar las matrices con frecuencias compatibles con la uniforme (ji cuadrado).
# 3. En el contraejemplo construido de v2_01_verifica.R (3 medios por 3 nodos, un lazo de tres medios con celdas
#    prohibidas), hay dos matrices con los mismos márgenes: la bola curva no sale de la inicial y la cadena de lazos
#    visita las dos.
# Semillas: 2026121501 (lazos en el juguete), 2026121502 (bola curva en el juguete), 2026121503 y 2026121504
# (contraejemplo). 4 700 redes por cadena en el juguete (25 por matriz), 20 pasos entre redes, 200 de calentamiento.
# Salida: resultados/para_figuras/juguete_cadena.csv (prueba, valor). Uso: Rscript analisis/a02_red/20b_juguete_cadena.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))

clave <- function(X) { X[is.na(X)] <- 0; paste(as.integer(X), collapse = "") }
E <- read.csv(file.path(PARA_FIGURAS, "juguete_enumeracion.csv"), colClasses = c(celdas = "character"))
# celdas: víctima por víctima, cuatro medios cada una (orden por columnas de la matriz medios × víctimas)
a_matriz <- function(s) matrix(as.integer(strsplit(s, "")[[1]]), 4, 8)
nodf_r <- t(vapply(E$celdas, function(s) c04_nodf(a_matriz(s)), numeric(3)))
dif_nodf <- max(abs(nodf_r[, "nodf"] - E$nodf), abs(nodf_r[, "nodf_col"] - E$nodf_victimas), abs(nodf_r[, "nodf_fil"] - E$nodf_medios))

uniforme <- function(visitas, conjunto) {
  f <- table(factor(visitas, levels = conjunto))
  c(no_visitadas = sum(f == 0), fuera = sum(!(visitas %in% conjunto)), ji2_p = suppressWarnings(chisq.test(f)$p.value))
}
X0 <- a_matriz(E$celdas[E$observada == 1]); storage.mode(X0) <- "integer"; O <- matrix(TRUE, 4, 8)
L <- c04_dc_lazos(O); A <- aplana(L); N <- 25L * nrow(E); ENTRE <- 20L
set.seed(2026121501); X <- paso_lazos(X0, O, A, 200)$X; v_lz <- character(N)
for (b in seq_len(N)) { X <- paso_lazos(X, O, A, ENTRE)$X; v_lz[b] <- clave(X) }
set.seed(2026121502); X <- paso_curveball(X0, O, 200); v_cb <- character(N)
for (b in seq_len(N)) { X <- paso_curveball(X, O, ENTRE); v_cb[b] <- clave(X) }
# las claves de R recorren la matriz por columnas: igual que la columna celdas
u_lz <- uniforme(v_lz, E$celdas); u_cb <- uniforme(v_cb, E$celdas)

# contraejemplo (copia del primer caso de v2_01_verifica.R)
Y <- matrix(NA_real_, 3, 3); Y[1, 1] <- 1; Y[2, 1] <- 0; Y[2, 2] <- 1; Y[3, 2] <- 0; Y[3, 3] <- 1; Y[1, 3] <- 0
Oc <- !is.na(Y); Xc <- Y; Xc[!Oc] <- 0; storage.mode(Xc) <- "integer"
Lc <- c04_dc_lazos(Oc); Ac <- aplana(Lc); M <- 2000L
set.seed(2026121503); X <- Xc; v_clz <- character(M)
for (b in seq_len(M)) { X <- paso_lazos(X, Oc, Ac, 3)$X; v_clz[b] <- clave(X) }
set.seed(2026121504); X <- Xc; v_ccb <- character(M)
for (b in seq_len(M)) { X <- paso_curveball(X, Oc, 3); v_ccb[b] <- clave(X) }

R <- data.frame(prueba = c("matrices_juguete", "dif_max_nodf_python_r", "lazos_juguete_no_visitadas", "lazos_juguete_fuera",
                           "lazos_juguete_ji2_p", "bola_curva_juguete_no_visitadas", "bola_curva_juguete_ji2_p",
                           "contraejemplo_lazos_de_grado_3", "contraejemplo_distintas_lazos", "contraejemplo_distintas_bola_curva"),
                valor = c(nrow(E), dif_nodf, u_lz[["no_visitadas"]], u_lz[["fuera"]], u_lz[["ji2_p"]], u_cb[["no_visitadas"]],
                          u_cb[["ji2_p"]], sum(attr(Lc, "cuenta")[, "lazos"]), length(unique(c(clave(Xc), v_clz))),
                          length(unique(c(clave(Xc), v_ccb)))))
write.csv(R, file.path(PARA_FIGURAS, "juguete_cadena.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(R, row.names = FALSE)
