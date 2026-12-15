# C5. Exporta de la caché del nulo de lazos lo que dibujan las figuras 3 y 5.
#
# Lee las cuatro cadenas de lazos (resultados/cache/nulo/v2_lazos_c1..c4.rds; 5 000 redes cada una, semillas 20 762 212,
# 20 763 212, 20 764 212 y 20 765 212, 60 000 pasos de calentamiento y 3 000 entre redes; huellas en cifras/HUELLAS_CACHE.json) y escribe
#   resultados/para_figuras/nulo_lazos_estadisticos.csv  una fila por red: cadena, red y los estadísticos de la figura
#   resultados/para_figuras/nulo_lazos_observado.csv     el valor observado de cada estadístico
# Estadísticos: NODF total, entre víctimas y entre medios (víctima y hecho como nodo), homofilia por hecho y por región,
# cercanía regional. Sin aleatoriedad: solo lee la caché. Solo agregados (ningún dato por víctima).
# Uso: Rscript analisis/a02_red/24_exportar_nulo.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))

COLUMNAS <- c("v_nodf", "v_nodf_col", "v_nodf_fil", "h_nodf", "h_nodf_col", "h_nodf_fil", "hom_hecho", "hom_region",
              "cercania")
archivos <- sort(list.files(CACHE_NULO, pattern = "^v2_lazos_c[0-9]+\\.rds$", full.names = TRUE))
stopifnot(length(archivos) == 4)
partes <- lapply(archivos, function(a) {
  r <- readRDS(a)
  stopifnot(isTRUE(r$margenes_ok))
  data.frame(cadena = r$cadena, red = seq_len(r$B), r$esc[, COLUMNAS, drop = FALSE], check.names = FALSE)
})
nulo <- do.call(rbind, partes)
observado <- readRDS(archivos[1])$obs$esc[COLUMNAS]
write.csv(nulo, file.path(PARA_FIGURAS, "nulo_lazos_estadisticos.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(data.frame(estadistico = COLUMNAS, observado = unname(observado)),
          file.path(PARA_FIGURAS, "nulo_lazos_observado.csv"), row.names = FALSE, fileEncoding = "UTF-8")
parametros <- do.call(rbind, lapply(archivos, function(a) { r <- readRDS(a)
  data.frame(cadena = r$cadena, semilla = r$semilla, redes = r$B, calentamiento = r$quemado, entre = r$entre,
             margenes_ok = r$margenes_ok) }))
write.csv(parametros, file.path(PARA_FIGURAS, "nulo_lazos_parametros.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("redes exportadas:", nrow(nulo), "\n")
print(data.frame(estadistico = COLUMNAS, observado = round(unname(observado), 3),
                 media_nulo = round(colMeans(nulo[, COLUMNAS]), 3), de_nulo = round(apply(nulo[, COLUMNAS], 2, sd), 3)),
      row.names = FALSE)
