# v4_00_explora.R: inspecciona las cachés del capítulo 6 de entrega_v14 (solo lectura) para ubicar la corrida publicada de
# Bradley y Terry y las columnas disponibles. No escribe nada fuera de la salida estándar.
setwd("<raiz_de_trabajo>/entrega_v14")
for (f in list.files("cache", "^c06_t4_.*rds$", full.names = TRUE)) {
  x <- readRDS(f); cat("\n==", f, as.character(file.mtime(f)), "\n")
  print(x$tabla[, intersect(names(x$tabla), c("medio", "fuerza", "inf", "sup", "gana", "pierde", "prop_gana"))], row.names = FALSE)
  cat("hechos", x$hechos, "comparaciones_total", x$comparaciones_total, "comparaciones", x$comparaciones, "empates", x$empates, "\n")
}
cc <- readRDS("cache/c06_corpus_cde619584a.rds")
cat("\ncorpus:", names(cc), "\n"); cat("pares:", names(cc$pares), "\n"); cat("notas:", names(cc$notas), "\n")
cat(nrow(cc$pares), nrow(cc$notas), "\n")
