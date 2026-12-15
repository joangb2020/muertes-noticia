# C4. Una red del nulo de lazos para la Figura 1b: la red observada barajada con los mismos grados y las mismas celdas
# sin observar (máscara de la red).
#
# Desde la red observada de cada año se dan 60 000 pasos de la cadena de lazos (lazos_pasos, con los lazos de la caché
# resultados/cache/nulo/v2_lazos.rds), semilla 2026121524 (2024) y 2026121525 (2025). Se comprueba que los grados de
# víctima, los de medio por año y las celdas sin observar quedan intactos.
# Salida: resultados/para_figuras/red_barajada_estados.csv, una fila por celda (11 medios por 418 posiciones), sin
# identificadores: posicion (orden por grado observado de mayor a menor), anio, grado, medio, estado en la base
# (nota, cero, sin observar con la máscara de la base), estado observado y estado barajado (con la máscara de la red).
# Uso: Rscript analisis/a02_red/23_red_barajada.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
source(file.path(COMUN, "red_datos.R"))
PASOS <- 60000L; SEMILLAS <- c(2026121524, 2026121525)
LZ <- readRDS(file.path(CACHE_NULO, "v2_lazos.rds"))
Xb <- RD$X
for (k in 1:2) {
  cols <- which(RD$anio == c(2024, 2025)[k]); set.seed(SEMILLAS[k])
  Xk <- paso_lazos(RD$X[, cols], RD$O[, cols], LZ[[paste0("v", k)]]$A, PASOS)$X
  stopifnot(all(rowSums(Xk) == rowSums(RD$X[, cols])), all(colSums(Xk) == colSums(RD$X[, cols])), all(Xk[!RD$O[, cols]] == 0))
  Xb[, cols] <- Xk
}
base <- carga_nucleo()$Y                                     # máscara de la base (255 sin observar)
estado <- function(x, o) ifelse(!o, "sin observar", ifelse(x == 1, "nota", "cero"))
grado <- colSums(RD$X)
orden <- order(-grado, RD$anio, seq_along(grado))           # posición: por grado observado, sin identificadores
filas <- do.call(rbind, lapply(seq_along(orden), function(p) { i <- orden[p]
  data.frame(posicion = p, anio = RD$anio[i], grado = unname(grado[i]), medio = rownames(RD$X), row.names = NULL,
             estado_base = estado(c04_z0(base[, i]), !is.na(base[, i])), estado_observado = estado(RD$X[, i], RD$O[, i]),
             estado_barajado = estado(Xb[, i], RD$O[, i])) }))
write.csv(filas, file.path(PARA_FIGURAS, "red_barajada_estados.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("celdas:", nrow(filas), "; que cambian al barajar:", sum(filas$estado_observado != filas$estado_barajado),
    "; NODF observado y barajado:", round(c04_nodf(RD$X)[["nodf"]], 2), round(c04_nodf(Xb)[["nodf"]], 2), "\n")
print(table(filas$estado_base)); print(table(filas$estado_observado))
