# C2. Escalera de nulos con la máscara de la red: peldaños 0 a 2 por muestreo exacto, y los peldaños 3 y «hecho» de la
# caché del nulo de lazos.
#
# Cada peldaño fija más de la red observada. Las celdas sin observar quedan vacías en todas las redes, y todo se hace
# por año (2024 y 2025 por separado), como en el nulo de márgenes fijos.
#   Peldaño 0, densidad: las aristas de cada año se reparten al azar entre las celdas observadas de ese año.
#   Peldaño 1, apertura del medio: las aristas de cada medio en cada año se reparten al azar entre sus celdas observadas
#              de ese año (grados de medio por año fijos).
#   Peldaño 2, propensión de la víctima: las aristas de cada víctima se reparten al azar entre sus celdas observadas
#              (grados de víctima fijos).
#   Peldaño 3, ambos grados: el nulo de lazos (20 000 redes de la caché, resultados/cache/nulo/v2_lazos_c*.rds).
#   Hecho como nodo: el mismo nulo de lazos con el hecho como nodo; solo para los dos NODF (es lo que trae la caché).
# Los peldaños 0 a 2 son muestreos exactos (permutaciones independientes, sin cadena): 2 000 redes por peldaño,
# semilla 2026121521. Estadísticos: NODF entre víctimas y entre medios, homofilia por hecho y por región y cercanía
# regional, con las funciones del nulo (analisis/comun/red_datos.R); sin Louvain. z = (observado - media) / de.
# Salida: resultados/para_figuras/escalera_peldanos.csv (peldano, peldano_nombre, estadistico, media, de, q025, q975,
# observado, z, redes). Uso: Rscript analisis/a02_red/21_escalera.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))
source(file.path(COMUN, "red_datos.R"))
SEMILLA <- 2026121521; B <- 2000L
X0 <- RD$X; O <- RD$O; anio <- RD$anio
obs <- estad_red(X0)

# Cada muestreador devuelve una matriz nueva con el mismo número de aristas que fija su peldaño.
peldano0 <- function() {
  X <- X0 * 0L
  for (a in unique(anio)) { celdas <- which(O & matrix(anio == a, nrow(O), ncol(O), byrow = TRUE))
    X[celdas[sample.int(length(celdas), sum(X0[celdas]))]] <- 1L }
  X
}
peldano1 <- function() {
  X <- X0 * 0L
  for (a in unique(anio)) { cols <- which(anio == a)
    for (j in seq_len(nrow(X0))) { libres <- cols[O[j, cols]]; k <- sum(X0[j, cols])
      if (k > 0) X[j, libres[sample.int(length(libres), k)]] <- 1L } }
  X
}
peldano2 <- function() {
  X <- X0 * 0L
  for (i in seq_len(ncol(X0))) { libres <- which(O[, i]); k <- sum(X0[, i])
    if (k > 0) X[libres[sample.int(length(libres), k)], i] <- 1L }
  X
}
resume <- function(sim, observado, peldano, nombre) {
  do.call(rbind, lapply(names(observado), function(e) { s <- sim[, e]
    data.frame(peldano = peldano, peldano_nombre = nombre, estadistico = e, media = mean(s), de = sd(s),
               q025 = unname(quantile(s, 0.025)), q975 = unname(quantile(s, 0.975)), observado = unname(observado[e]),
               z = if (sd(s) > 0) (observado[[e]] - mean(s)) / sd(s) else NA_real_, redes = length(s)) }))
}

set.seed(SEMILLA); t0 <- Sys.time()
filas <- list()
for (p in list(list(0L, "densidad", peldano0), list(1L, "apertura del medio", peldano1),
               list(2L, "propensión de la víctima", peldano2))) {
  sim <- t(vapply(seq_len(B), function(b) { X <- p[[3]](); stopifnot(all(X[!O] == 0)); estad_red(X) }, numeric(length(obs))))
  filas[[length(filas) + 1]] <- resume(sim, obs, p[[1]], p[[2]])
  cat("peldaño", p[[1]], "listo:", round(as.numeric(Sys.time() - t0, units = "secs")), "s\n")
}
# Peldaños 3 y hecho: caché del nulo de lazos
cache <- lapply(sort(list.files(CACHE_NULO, pattern = "^v2_lazos_c[0-9]+\\.rds$", full.names = TRUE)), readRDS)
esc <- do.call(rbind, lapply(cache, `[[`, "esc")); oc <- cache[[1]]$obs$esc
stopifnot(isTRUE(all.equal(unname(oc[names(obs)]), unname(obs))))         # el observado de la caché es el mismo
filas[[length(filas) + 1]] <- resume(esc[, names(obs)], obs, 3L, "ambos grados")
eh <- esc[, c("h_nodf_col", "h_nodf_fil")]; colnames(eh) <- c("v_nodf_col", "v_nodf_fil")
filas[[length(filas) + 1]] <- resume(eh, c(v_nodf_col = oc[["h_nodf_col"]], v_nodf_fil = oc[["h_nodf_fil"]]), 4L, "hecho como nodo")
T <- do.call(rbind, filas)
write.csv(T, file.path(PARA_FIGURAS, "escalera_peldanos.csv"), row.names = FALSE, fileEncoding = "UTF-8")
op <- options(width = 200); print(format(T, digits = 4), row.names = FALSE)
cat("segundos:", round(as.numeric(Sys.time() - t0, units = "secs")), "\n")
