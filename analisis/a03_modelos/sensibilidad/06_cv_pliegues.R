# validación cruzada por hechos completos con 5 y 10 pliegues y tres semillas de partición
# (2026, la de analisis/modelos; 7; 99) para M1 (efecto de medio) y M2 (medio y sociabilidad de víctima). Carga, fórmulas, ajuste y
# pliegues() de analisis/modelos (analisis/modelos/funciones.R y analisis/modelos/01_glmm.R, mismas opciones). Solo agregados.
Sys.setenv(MOD_CORTE = "hecho")
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "funciones.R"))
suppressMessages(library(lme4))
OUT <- file.path(RESULTADOS, "sensibilidad"); dir.create(OUT, showWarnings = FALSE)
d <- cargar_datos(); L <- largo(d); Lo <- L[!is.na(L$y), ]
form <- list(M1 = y ~ 0 + medio, M2 = y ~ 0 + medio + (1 | id))
ajusta <- function(f, datos) {
  if (length(lme4::findbars(f)) == 0) glm(f, binomial, datos) else
    glmer(f, datos, binomial, control = glmerControl(optimizer = "bobyqa"), nAGQ = 10)
}
filas <- list()
for (K in c(5, 10)) for (sem in c(2026, 7, 99)) {
  fo <- pliegues(d, K = K, semilla = sem)
  pred <- matrix(NA_real_, length(d$Y), 2, dimnames = list(NULL, names(form)))
  for (k in 1:K) {
    tr <- Lo[fo[!is.na(L$y)] != k, ]; te <- which(fo == k)
    for (nm in names(form)) { m <- ajusta(form[[nm]], tr)
      pred[te, nm] <- if (inherits(m, "glmerMod")) predict(m, newdata = L[te, ], type = "response", allow.new.levels = TRUE) else predict(m, newdata = L[te, ], type = "response") }
  }
  ok <- !is.na(L$y)
  for (nm in names(form)) { mt <- metricas(pred[ok, nm], L$y[ok])
    filas[[length(filas) + 1]] <- data.frame(pliegues = K, semilla = sem, modelo = nm, t(round(mt, 4)), check.names = FALSE) }
  cat("K", K, "semilla", sem, format(Sys.time()), "\n"); print(do.call(rbind, tail(filas, 2)))
}
res <- do.call(rbind, filas)
write.csv(res, file.path(OUT, "cv_pliegues.csv"), row.names = FALSE)
print(aggregate(`AUC-ROC` ~ modelo, res, function(x) c(min = min(x), max = max(x))))
