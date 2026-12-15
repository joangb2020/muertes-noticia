# Captura y recaptura: qué matriz entra y qué cambia con la máscara de la red.
#
# El tratamiento «i» de analisis/a04_captura (r03_estimadores.R con r_bateria.R) lee matriz_nucleo.csv, que g01_matriz.py
# arma con z_corte de la base (1 075 unos, 3 268 ceros, 255 sin observar: el régimen de la base, con las 33 aristas de
# El Heraldo antes del 6 de septiembre de 2024), pone las celdas sin observar en cero (bateria(): Y[is.na(Y)] <- 0) y
# usa las once columnas como once ocasiones completas (frecs(): t = ncol(Y)). Este guion lo comprueba recalculando con
# esa matriz Chao, M0 y Mt, y da los mismos tres con la máscara de la red (1 042 unos; 288 sin observar, también a
# cero), con las mismas funciones (copia de r_comun.R: f0_chao, ic_chao; Rcapture::closedp.t y closedpCI.t).
#
# Uso: Rscript 02_captura_matriz.R  (Rcapture en la biblioteca de MN_RLIB_CAPTURA si no está en la ordinaria)
# Escribe: resultados/sensibilidad/k2_captura_matriz.csv
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
lib <- Sys.getenv("MN_RLIB_CAPTURA", ""); if (nzchar(lib)) .libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages(library(Rcapture))
SAL <- file.path(RESULTADOS, "sensibilidad"); dir.create(SAL, showWarnings = FALSE, recursive = TRUE)

v <- leer_base("victimas_v10.csv"); v <- v[v$anio %in% 2024:2025, ]
ce <- leer_base("celdas_v10.csv"); ce <- ce[ce$marco == "once medios" & ce$anio %in% 2024:2025, ]
medios <- sort(unique(ce$medio))
Y <- matrix(NA_real_, nrow(v), length(medios), dimnames = list(v$id_victima, medios))
Y[cbind(match(ce$id_victima, v$id_victima), match(ce$medio, medios))] <- as.numeric(ce$z_corte)
stopifnot(sum(Y == 1, na.rm = TRUE) == 1075, sum(is.na(Y)) == 255)
Yred <- Y; Yred[v$anio == 2024 & as.Date(v$fecha) < as.Date("2024-09-06"), "heraldo"] <- NA
stopifnot(sum(Yred == 1, na.rm = TRUE) == 1042, sum(is.na(Yred)) == 288)

# copia de r_comun.R
frecs <- function(Y) { k <- rowSums(Y); k <- k[k > 0]; t <- ncol(Y); list(n = length(k), f = tabulate(k, nbins = t), t = t) }
f0_chao <- function(Y) { q <- frecs(Y); f1 <- q$f[1]; f2 <- q$f[2]; A <- (q$t - 1) / q$t
  if (f2 > 0) A * f1^2 / (2 * f2) else A * f1 * (f1 - 1) / 2 }
ic_chao <- function(Y) { q <- frecs(Y); f1 <- q$f[1]; f2 <- max(q$f[2], 1); A <- (q$t - 1) / q$t
  f0 <- f0_chao(Y); r <- f1 / f2; v <- f2 * (A / 2 * r^2 + A^2 * r^3 + A^2 / 4 * r^4)
  C <- exp(1.96 * sqrt(log(1 + v / f0^2))); c(f0, f0 / C, f0 * C) }

calcula <- function(Ym, nombre) {
  Y0 <- Ym; Y0[is.na(Y0)] <- 0                                              # como bateria(): sin observar = sin captura
  Yc <- Y0[rowSums(Y0) > 0, colSums(Y0) > 0, drop = FALSE]; n <- nrow(Yc); q <- frecs(Yc)
  ch <- ic_chao(Yc)
  r <- suppressWarnings(closedp.t(Yc)$results)
  ci0 <- suppressWarnings(closedpCI.t(Yc, m = "M0")$CI); cit <- suppressWarnings(closedpCI.t(Yc, m = "Mt")$CI)
  data.frame(matriz = nombre, unos = sum(Y0), ocasiones = ncol(Yc), detectadas = n, f1 = q$f[1], f2 = q$f[2],
             metodo = c("Chao", "M0", "Mt"),
             f0 = c(ch[1], r["M0", "abundance"] - n, r["Mt", "abundance"] - n),
             li = c(ch[2], ci0[1, "infCL"] - n, cit[1, "infCL"] - n), ls = c(ch[3], ci0[1, "supCL"] - n, cit[1, "supCL"] - n),
             intervalo = c("log-normal de Chao", "perfil de verosimilitud", "perfil de verosimilitud"),
             contiene_64 = NA, row.names = NULL)
}
T <- rbind(calcula(Y, "base (tratamiento i publicado)"), calcula(Yred, "máscara de la red"))
T$contiene_64 <- T$li <= 64 & T$ls >= 64
op <- options(width = 200); print(T, digits = 4); options(op)
# víctimas detectadas con alguna celda sin observar en la red
det <- rowSums(Yred == 1, na.rm = TRUE) > 0
cat("víctimas detectadas:", sum(det), "; con alguna celda sin observar (red):", sum(det & rowSums(is.na(Yred)) > 0),
    "; (base):", sum(det & rowSums(is.na(Y)) > 0), "\n")
write.csv(T, file.path(SAL, "k2_captura_matriz.csv"), row.names = FALSE, fileEncoding = "UTF-8")
