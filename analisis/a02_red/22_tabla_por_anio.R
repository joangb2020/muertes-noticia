# C3. Tabla 2: estadísticos de la red por año (2024, 2025) y del núcleo, con la máscara de la red, y su nulo.
#
# Descriptivos (sin aleatoriedad): víctimas, hechos, celdas observadas, aristas, densidad con máscara, grado medio de
# víctima y su desviación, víctimas sin nota localizada, asortatividad de grado (la de c04_estad), NODF entre víctimas y
# entre medios, homofilia por hecho y por región y cercanía regional.
# Nulo por año: cadena de lazos sobre la red de ese año (los lazos de la caché resultados/cache/nulo/v2_lazos.rds,
# partes v1 y v2), una cadena por año desde la red observada, 2 000 redes, 1 000 pasos entre redes y 20 000 de
# calentamiento, semillas 2026121522 (2024) y 2026121523 (2025); siempre las 2 000 redes, sin tope de tiempo (el
# resultado no depende de la velocidad de la máquina). Nulo del núcleo: las 20 000 redes de la caché (v2_lazos_c1..c4.rds), sin cálculo nuevo.
# Salida: resultados/para_figuras/tabla_por_anio.csv (columna, medida, valor, nulo_media, nulo_de, z, redes).
# Uso: Rscript analisis/a02_red/22_tabla_por_anio.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
source(file.path(COMUN, "red_datos.R"))
B <- 2000L; ENTRE <- 1000L; QUEMADO <- 20000L
SEMILLAS <- c(`2024` = 2026121522, `2025` = 2026121523)
LZ <- readRDS(file.path(CACHE_NULO, "v2_lazos.rds"))

sub_red <- function(cols) {
  eq_de <- function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] }
  V <- RD$V[cols, ]
  list(X = RD$X[, cols, drop = FALSE], O = RD$O[, cols, drop = FALSE], V = V,
       eqs = list(hecho = eq_de(V$id_hecho), region = eq_de(V$region)), en_region = RD$en_region[, cols, drop = FALSE])
}
descriptivos <- function(S) {
  X <- S$X; g <- colSums(X); e <- which(X == 1, arr.ind = TRUE)
  c(victimas = ncol(X), hechos = length(unique(S$V$id_hecho)), celdas_observadas = sum(S$O), aristas = sum(X),
    densidad = sum(X) / sum(S$O), grado_medio_victima = mean(g), grado_de_victima = sd(g), sin_nota = sum(g == 0),
    asortatividad = cor(colSums(X)[e[, 2]], rowSums(X)[e[, 1]]))
}
filas_de <- function(columna, S, sim) {
  d <- descriptivos(S); o <- estad_red(S$X, S$eqs, S$en_region)
  f1 <- data.frame(columna = columna, medida = names(d), valor = unname(d), nulo_media = NA_real_, nulo_de = NA_real_,
                   z = NA_real_, redes = NA_integer_)
  f2 <- data.frame(columna = columna, medida = names(o), valor = unname(o),
                   nulo_media = if (is.null(sim)) NA_real_ else colMeans(sim[, names(o), drop = FALSE]),
                   nulo_de = if (is.null(sim)) NA_real_ else apply(sim[, names(o), drop = FALSE], 2, sd),
                   z = NA_real_, redes = if (is.null(sim)) NA_integer_ else nrow(sim))
  f2$z <- (f2$valor - f2$nulo_media) / f2$nulo_de
  rbind(f1, f2)
}

filas <- list(); tiempos <- c()
for (k in 1:2) {
  a <- c(2024, 2025)[k]; cols <- which(RD$anio == a); S <- sub_red(cols)
  A <- LZ[[paste0("v", k)]]$A
  t0 <- Sys.time(); set.seed(SEMILLAS[[as.character(a)]])
  X <- paso_lazos(S$X, S$O, A, QUEMADO)$X
  sim <- matrix(NA_real_, B, 5, dimnames = list(NULL, names(estad_red(S$X, S$eqs, S$en_region))))
  for (b in seq_len(B)) {
    X <- paso_lazos(X, S$O, A, ENTRE)$X; sim[b, ] <- estad_red(X, S$eqs, S$en_region)
  }
  stopifnot(all(rowSums(X) == rowSums(S$X)), all(colSums(X) == colSums(S$X)), all(X[!S$O] == 0))
  tiempos[as.character(a)] <- as.numeric(Sys.time() - t0, units = "secs")
  stopifnot(!anyNA(sim))
  filas[[k]] <- filas_de(as.character(a), S, sim)
  cat(a, ": nulo de", B, "redes en", round(tiempos[[as.character(a)]]), "s\n")
}
cache <- lapply(sort(list.files(CACHE_NULO, pattern = "^v2_lazos_c[0-9]+\\.rds$", full.names = TRUE)), readRDS)
esc <- do.call(rbind, lapply(cache, `[[`, "esc"))
filas[[3]] <- filas_de("nucleo", sub_red(seq_len(ncol(RD$X))), esc)
T <- do.call(rbind, filas)
write.csv(T, file.path(PARA_FIGURAS, "tabla_por_anio.csv"), row.names = FALSE, fileEncoding = "UTF-8")
op <- options(width = 200); print(format(T, digits = 4), row.names = FALSE)
