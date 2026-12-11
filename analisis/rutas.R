# Rutas relativas a la raíz del repositorio.
# La raíz es la variable de entorno MN_REPO (correr_calculos.py la fija); si no está, la carpeta desde la que se corre,
# que debe ser la raíz: Rscript analisis/red/01_base_red.R
RAIZ <- normalizePath(Sys.getenv("MN_REPO", "."), winslash = "/")
BASE <- file.path(RAIZ, "datos", "base")
TERRITORIO <- file.path(RAIZ, "datos", "territorio")
RESULTADOS <- file.path(RAIZ, "resultados")
CACHE <- file.path(RESULTADOS, "cache")
dir.create(CACHE, showWarnings = FALSE, recursive = TRUE)
leer_base <- function(archivo) read.csv(file.path(BASE, archivo), stringsAsFactors = FALSE, encoding = "UTF-8")
