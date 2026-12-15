# Biblioteca de R para Rcapture y LCMCR: la de la variable MN_RLIB_CAPTURA si está, si no la primera de .libPaths()
lib <- Sys.getenv("MN_RLIB_CAPTURA", .libPaths()[1])
dir.create(lib, showWarnings = FALSE, recursive = TRUE)
.libPaths(c(lib, .libPaths()))
options(repos = c(CRAN = "https://cloud.r-project.org"))
pk <- c("Rcapture", "LCMCR")
for (p in pk) {
  if (!requireNamespace(p, quietly = TRUE)) {
    tryCatch(install.packages(p, lib = lib, type = "binary"),
             error = function(e) message("binario fallo: ", conditionMessage(e)))
    if (!requireNamespace(p, quietly = TRUE)) {
      tryCatch(install.packages(p, lib = lib, type = "source"),
               error = function(e) message("fuente fallo: ", conditionMessage(e)))
    }
  }
  cat(p, requireNamespace(p, quietly = TRUE), "\n")
}
writeLines("terminado", file.path("<raiz_de_trabajo>/articulo_2026-12/captura/registros", "r00_terminado.txt"))
