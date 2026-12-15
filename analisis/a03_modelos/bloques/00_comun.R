# DIR_BLOQUES. Comun: carga de datos y ajuste de M5 reutilizando analisis/modelos (funciones.R, 02_sbm.R). Solo identificadores internos.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages(library(sbm))
DIR_BLOQUES <- file.path(RESULTADOS, "bloques"); dir.create(DIR_BLOQUES, showWarnings = FALSE)
C5 <- file.path(DIR_BLOQUES, "cache"); dir.create(C5, showWarnings = FALSE)
d <- cargar_datos()
# misma especificacion que M5 en analisis/modelos
ajusta_sbm <- function(Y, cov = list()) estimateBipartiteSBM(Y, model = "bernoulli", dimLabels = c("victima", "medio"),
  covariates = cov, estimOptions = list(verbosity = 0, plot = FALSE, nbCores = 1, fast = FALSE))
# fast = FALSE: con covariables usa blockmodels::BM_bernoulli_covariates (la version rapida fallo con la covariable cruda: ver 04a_prueba_opciones.R);
# sin covariables la opcion no se usa y el ajuste es el mismo de analisis/modelos
# remuestreo de hechos completos con reemplazo: devuelve los indices de fila (cada hecho arrastra a sus victimas)
filas_hecho <- split(seq_len(nrow(d$Y)), d$X$hecho)
remuestra <- function() { h <- sample(names(filas_hecho), length(filas_hecho), replace = TRUE); unlist(filas_hecho[h], use.names = FALSE) }
ari <- function(a, b) mclust::adjustedRandIndex(a, b)
# para cada medio: si sigue en el mismo bloque que todos sus companeros del bloque original y que proporcion de ellos lo acompana
junto_medios <- function(cl0, cl) {
  sapply(seq_along(cl0), function(j) {
    comp <- setdiff(which(cl0 == cl0[j]), j)
    if (length(comp) == 0) return(c(todos = NA, prop = NA, solo_sigue_solo = as.numeric(sum(cl == cl[j]) == 1)))
    c(todos = as.numeric(all(cl[comp] == cl[j])), prop = mean(cl[comp] == cl[j]), solo_sigue_solo = NA)
  })
}
