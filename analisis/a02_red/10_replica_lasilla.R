# Reanálisis, paso 10 (añadido, baja prioridad): la réplica de cuatro años con ocho medios (articulo_2026-12/captura,
# r11_marco8.R) rehecha con La Silla Vacía sin observar cuando la ventana [t - 3, t + 21] de la víctima empieza antes de
# octubre de 2023 (regla de la serie de tiempo, g02_observabilidad.py, línea 34: su catálogo de 2022 tiene una dirección y el sitio
# reescribió su archivo en septiembre de 2023). Mismos estimadores (bateria de r_bateria.R, sin cambios), mismos
# tratamientos y mismas semillas que r11_marco8.R. Lee la matriz del marco (solo lectura) y no escribe nada por víctima.
# Compara con m8_tabla_estimadores.csv (versión anterior). Uso: Rscript 10_replica_lasilla.R
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_bateria.R")
DIR_RE <- "<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis"
D8 <- file.path(DAT, "marco8")
M <- as.matrix(read.csv(file.path(D8, "matriz_marco8.csv"), row.names = 1, check.names = FALSE, na.strings = "NA"))
an <- read.csv(file.path(D8, "anio_marco8.csv"), row.names = 1)[rownames(M), "anio"]
vv <- read.csv("<raiz_de_trabajo>/articulo_2026-12/datos_nuevos/LOCAL/marco8_2022_2025/victimas_marco8_despues.csv",
               colClasses = "character")
fe <- as.Date(vv$fecha[match(rownames(M), vv$id_victima)]); stopifnot(!anyNA(fe))
corte <- format(fe - 3, "%Y-%m") < "2023-10"
print(table(estado = ifelse(is.na(M[, "lasilla"]), "sin observar", M[, "lasilla"]), anio = an))
cat("celdas de La Silla que pasan a sin observar:", sum(corte & !is.na(M[, "lasilla"])), "; de ellas con nota:", sum(corte & M[, "lasilla"] %in% 1),
    "; núcleo 2024 y 2025 afectado:", sum(corte & an >= 2024), "\n")
M2 <- M; M2[corte, "lasilla"] <- NA
ids <- c("chao", "cobertura", "Mt", "Mth Darroch", "MthD_BIC", "MthD_AIC", "huggins_mt", "rasch_ht", "lcmcr")
out <- list(); sem <- 1100
for (g in c("2022", "2023", "2024", "2025", "todos")) {
  sel <- if (g == "todos") rep(TRUE, nrow(M2)) else an == as.integer(g)
  Mg <- M2[sel, ]; O <- !is.na(Mg); Y0 <- Mg; Y0[is.na(Y0)] <- 0
  sin <- rowSums(Y0) == 0; todo <- rowSums(!O) == 0
  r <- bateria(Y0, semilla = sem); sem <- sem + 1
  r$tratamiento <- "i"; r$verdad <- sum(sin); r$cota <- sum(sin & todo); r$universo <- nrow(Mg)
  out[[length(out) + 1]] <- cbind(grupo = g, r[r$id %in% ids, ])
  # ii: con La Silla sin observar en 2022 y casi todo 2023, casi ninguna víctima de esos años tiene los ocho observados
  r <- tryCatch(bateria(Y0[todo, , drop = FALSE], semilla = sem), error = function(e) NULL); sem <- sem + 1
  cat(g, ": víctimas con los ocho observados:", sum(todo), if (is.null(r)) "(tratamiento ii no estimable)" else "", "\n")
  if (!is.null(r)) { r$tratamiento <- "ii"; r$verdad <- sum(sin & todo); r$cota <- sum(sin & todo); r$universo <- sum(todo)
    out[[length(out) + 1]] <- cbind(grupo = g, r[r$id %in% ids, ]) }
  r <- bateria(Y0, O = O, semilla = sem); sem <- sem + 1
  r$tratamiento <- "iii"; r$verdad <- sum(sin); r$cota <- sum(sin & todo); r$universo <- nrow(Mg)
  out[[length(out) + 1]] <- cbind(grupo = g, r[r$id %in% ids, ])
  cat(g, "listo\n")
}
T <- do.call(rbind, out); rownames(T) <- NULL; T$error <- T$f0 - T$verdad
T0 <- read.csv(file.path(RES, "m8_tabla_estimadores.csv"))
K <- merge(T0[, c("grupo", "tratamiento", "id", "f0", "verdad", "cota", "error")], T[, c("grupo", "tratamiento", "id", "f0", "lo", "hi", "verdad", "cota", "error")],
           by = c("grupo", "tratamiento", "id"), suffixes = c("_antes", "_lasilla"))
K$ic_cubre <- K$lo <= K$verdad_lasilla & K$hi >= K$verdad_lasilla
write.csv(K, file.path(DIR_RE, "tablas", "10_replica_lasilla_comparacion.csv"), row.names = FALSE)
op <- options(width = 200); print(K[order(K$tratamiento, K$id, K$grupo), ], digits = 3, row.names = FALSE)
