# Paso 3 de E14: estimadores vistos solo con las capturadas. N verdadero = 418.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_bateria.R")
t0 <- Sys.time()
M <- lee_matriz(); cv <- lee_cov()
stopifnot(nrow(M) == 418, sum(M == 1, na.rm = TRUE) == 1075, sum(is.na(M)) == 255)
O <- !is.na(M)
Y0 <- M; Y0[is.na(Y0)] <- 0

verdad <- function(Y) sum(rowSums(Y, na.rm = TRUE) == 0)
res <- list()

# i: sin observar como cero
r <- bateria(Y0, semilla = 11); r$tratamiento <- "i"; r$n_capturadas <- sum(rowSums(Y0) > 0)
r$verdad <- 64; r$cota <- 28; res$i <- r
cat("i listo", format(Sys.time() - t0), "\n")

# ii: 2024 sin El Heraldo (diez listas), 2025 con once; sin observar como cero; suma
a24 <- rownames(cv)[cv$anio == 2024]; a25 <- rownames(cv)[cv$anio == 2025]
Y24 <- Y0[a24, colnames(Y0) != "heraldo"]; Y25 <- Y0[a25, ]
r24 <- bateria(Y24, semilla = 12); r25 <- bateria(Y25, semilla = 13)
r <- combina(r24, r25); r$tratamiento <- "ii"
r$n_capturadas <- sum(rowSums(Y24) > 0) + sum(rowSums(Y25) > 0)
r$verdad <- verdad(Y24) + verdad(Y25)
M24 <- M[a24, colnames(M) != "heraldo"]; M25 <- M[a25, ]
cota_ii <- sum(rowSums(M24, na.rm = TRUE) == 0 & rowSums(is.na(M24)) == 0) +
  sum(rowSums(M25, na.rm = TRUE) == 0 & rowSums(is.na(M25)) == 0)
r$cota <- cota_ii; res$ii <- r
r24$tratamiento <- "ii_2024"; r25$tratamiento <- "ii_2025"
write.csv(rbind(r24, r25), file.path(RES, "p3_trat_ii_por_anio_LOCAL.csv"), row.names = FALSE)
cat("ii listo", format(Sys.time() - t0), "\n")

# iii: la celda sin observar se omite (la lista no operó para esa víctima)
r <- bateria(Y0, O = O, semilla = 14); r$tratamiento <- "iii"; r$n_capturadas <- sum(rowSums(Y0) > 0)
r$verdad <- 64; r$cota <- 28; res$iii <- r
cat("iii listo", format(Sys.time() - t0), "\n")

# regionales: 19 listas; fuera de alcance (E) y sin observar
R <- read.csv(file.path(DAT, "matriz_regional.csv"), row.names = 1, check.names = FALSE, colClasses = "character")
R <- R[rownames(M), ]
R <- as.matrix(R); R[is.na(R)] <- "NA"
Runo <- matrix(as.numeric(R == "1"), nrow(R), dimnames = list(rownames(R), colnames(R)))
OR <- cbind(O, R == "1" | R == "0")
stopifnot(sum(Runo) == 175, sum(OR[, colnames(R)]) == 718, !anyNA(OR))
Y19 <- cbind(Y0, Runo)
v19 <- verdad(Y19)
cota19 <- sum(rowSums(Y19) == 0 & rowSums(!OR) == 0)
r <- bateria(Y19, semilla = 15, loglin = FALSE); r$tratamiento <- "reg_i"
r$n_capturadas <- sum(rowSums(Y19) > 0); r$verdad <- v19; r$cota <- cota19; res$reg_i <- r
r <- bateria(Y19, O = OR, semilla = 16); r$tratamiento <- "reg_iii"
r$n_capturadas <- sum(rowSums(Y19) > 0); r$verdad <- v19; r$cota <- cota19; res$reg_iii <- r
cat("regionales listo", format(Sys.time() - t0), "\n")

T <- do.call(rbind, res); rownames(T) <- NULL
T$error <- T$f0 - T$verdad
T$N_estimado <- T$n_capturadas + T$f0
T$ic_cubre_verdad <- !is.na(T$lo) & T$lo <= T$verdad & T$hi >= T$verdad
T$en_rango <- T$f0 >= T$cota & T$f0 <= T$verdad
write.csv(T, file.path(RES, "p3_tabla_estimadores.csv"), row.names = FALSE)
print(T[, c("tratamiento", "id", "f0", "lo", "hi", "verdad", "cota", "error", "ic_cubre_verdad", "nota")], digits = 3)
writeLines(format(Sys.time()), file.path(CAP, "registros", "r03_terminado.txt"))
