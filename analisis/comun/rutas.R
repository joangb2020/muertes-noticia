# Rutas del repositorio para los guiones de R.
#
# La raíz es la variable de entorno MN_REPO (reproducir.py la fija). Si no está, se busca hacia arriba, desde la carpeta
# del guion que se corre (o desde la carpeta de trabajo), la primera que contenga reproducir.py. Ningún guion escribe
# rutas absolutas: todas salen de aquí.

raiz_repositorio <- function() {
  desde_entorno <- Sys.getenv("MN_REPO", "")
  if (nzchar(desde_entorno)) return(normalizePath(desde_entorno, winslash = "/"))
  archivo <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  candidatos <- c(if (length(archivo)) dirname(normalizePath(archivo[1], winslash = "/")), getwd())
  for (inicio in candidatos) {
    d <- inicio
    repeat {
      if (file.exists(file.path(d, "reproducir.py"))) return(normalizePath(d, winslash = "/"))
      arriba <- dirname(d)
      if (identical(arriba, d)) break
      d <- arriba
    }
  }
  stop("No se encontró la raíz del repositorio: fije MN_REPO o corra desde dentro del repositorio.")
}

RAIZ <- raiz_repositorio()
COMUN <- file.path(RAIZ, "analisis", "comun")
BASE <- file.path(RAIZ, "datos", "base")
TERRITORIO <- file.path(RAIZ, "datos", "territorio")
RESULTADOS <- file.path(RAIZ, "resultados")
CACHE <- file.path(RESULTADOS, "cache")
CACHE_NULO <- file.path(CACHE, "nulo")
PARA_FIGURAS <- file.path(RESULTADOS, "para_figuras")
for (d in c(CACHE, PARA_FIGURAS)) dir.create(d, showWarnings = FALSE, recursive = TRUE)

# Lee un CSV de la base congelada.
leer_base <- function(archivo) read.csv(file.path(BASE, archivo), stringsAsFactors = FALSE, encoding = "UTF-8")
