# V2: funciones comunes. Lee (no modifica) reanalisis/comun.R y entrega_v13/calculo/c04/nulo_dos_cadenas.R.
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
V2 <- file.path(MN, "<carpeta_de_estudios>/verificaciones/nulo")
dir.create(file.path(V2, "cache"), showWarnings = FALSE); dir.create(file.path(V2, "tablas"), showWarnings = FALSE)
dir.create(file.path(V2, "salidas"), showWarnings = FALSE)
local({
  src <- readLines(file.path(MN, "entrega_v13/calculo/c04/nulo_dos_cadenas.R"), encoding = "UTF-8")
  ini <- grep("^c04_dc_lazos <- function", src); fin <- grep("^c04_dc_version <-", src) - 1
  eval(parse(text = src[ini:fin]), envir = globalenv())             # c04_dc_lazos y c04_dc_cadena, sin cambios
})
Rcpp::sourceCpp(file.path(V2, "v2_nucleos.cpp"), cacheDir = file.path(V2, "cache", "rcpp"))

# Lazos aplanados para lazos_pasos (índices desde 0)
aplana <- function(L) {
  if (length(L) == 0) return(list(eg = integer(0), eoff = integer(0), ciclo = integer(0), sig = integer(0), tstart = integer(0), tlen = integer(0), nodos = integer(0)))
  eg <- vapply(L, function(e) length(e$ciclo), 0L)
  listas <- unlist(lapply(L, `[[`, "listas"), recursive = FALSE); tlen <- lengths(listas)
  list(eg = as.integer(eg), eoff = as.integer(c(0, cumsum(eg))[seq_along(eg)]),
       ciclo = as.integer(unlist(lapply(L, `[[`, "ciclo")) - 1L), sig = as.integer(unlist(lapply(L, `[[`, "sig")) - 1L),
       tstart = as.integer(c(0, cumsum(tlen))[seq_along(tlen)]), tlen = as.integer(tlen), nodos = as.integer(unlist(listas) - 1L))
}
W0 <- function(X) matrix(0, nrow(X), ncol(X))
paso_lazos <- function(X, O, A, pasos, de_dos = 3L, W = NULL, signo = 0L) {
  if (is.null(W)) W <- W0(X)
  storage.mode(X) <- "integer"
  lazos_pasos(X, O, as.integer(pasos), as.integer(de_dos), A$eg, A$eoff, A$ciclo, A$sig, A$tstart, A$tlen, A$nodos, W, as.integer(signo))
}
paso_curveball <- function(X, O, pasos) { storage.mode(X) <- "integer"; curveball_pasos(X, O, as.integer(pasos)) }
