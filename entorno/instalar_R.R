# Instala los paquetes de R de entorno/paquetes_R.txt en la versión de referencia.
# Uso: Rscript entorno/instalar_R.R   (desde la raíz del repositorio; necesita red; en Windows, Rtools 4.5 para Rcpp)
# Con el paquete remotes instala la versión exacta; sin él instala la versión vigente de CRAN y avisa si difiere.
options(repos = c(CRAN = "https://cloud.r-project.org"))
lineas <- readLines(file.path("entorno", "paquetes_R.txt"), encoding = "UTF-8")
lineas <- trimws(lineas[!grepl("^\\s*(#|R version|$)", lineas)])
partes <- strsplit(lineas, "\\s+")
version <- setNames(vapply(partes, `[`, "", 2), vapply(partes, `[`, "", 1))
exacta <- requireNamespace("remotes", quietly = TRUE)
for (p in names(version)) {
  tiene <- if (requireNamespace(p, quietly = TRUE)) as.character(packageVersion(p)) else NA
  if (!is.na(tiene) && package_version(tiene) == package_version(version[[p]])) next
  if (exacta) remotes::install_version(p, version = version[[p]], upgrade = "never") else install.packages(p)
  tiene <- if (requireNamespace(p, quietly = TRUE)) as.character(packageVersion(p)) else NA
  if (is.na(tiene) || package_version(tiene) != package_version(version[[p]]))
    message("AVISO: ", p, " quedó en ", tiene, "; la versión de referencia es ", version[[p]])
}
