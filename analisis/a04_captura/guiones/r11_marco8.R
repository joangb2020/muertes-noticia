# Réplica de cuatro años: estimadores principales en el marco de ocho medios, por año y con los cuatro juntos.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_bateria.R")
t0 <- Sys.time()
D8 <- file.path(DAT, "marco8")
M <- as.matrix(read.csv(file.path(D8, "matriz_marco8.csv"), row.names = 1, check.names = FALSE, na.strings = "NA"))
an <- read.csv(file.path(D8, "anio_marco8.csv"), row.names = 1)[rownames(M), "anio"]
stopifnot(nrow(M) == 877, ncol(M) == 8)
ids <- c("chao", "cobertura", "Mt", "Mth Darroch", "MthD_BIC", "MthD_AIC", "huggins_mt", "rasch_ht", "lcmcr")
out <- list(); sem <- 1100
for (g in c("2022", "2023", "2024", "2025", "todos")) {
  sel <- if (g == "todos") rep(TRUE, nrow(M)) else an == as.integer(g)
  Mg <- M[sel, ]; O <- !is.na(Mg); Y0 <- Mg; Y0[is.na(Y0)] <- 0
  sin <- rowSums(Y0) == 0; todo <- rowSums(!O) == 0
  # i: sin observar como cero
  r <- bateria(Y0, semilla = sem); sem <- sem + 1
  r$tratamiento <- "i"; r$verdad <- sum(sin); r$cota <- sum(sin & todo); r$universo <- nrow(Mg)
  out[[length(out) + 1]] <- cbind(grupo = g, r[r$id %in% ids, ])
  # ii: solo víctimas con los ocho observados
  Y2 <- Y0[todo, ]
  r <- bateria(Y2, semilla = sem); sem <- sem + 1
  r$tratamiento <- "ii"; r$verdad <- sum(sin & todo); r$cota <- sum(sin & todo); r$universo <- sum(todo)
  out[[length(out) + 1]] <- cbind(grupo = g, r[r$id %in% ids, ])
  # iii: verosimilitud que omite la celda sin observar
  r <- bateria(Y0, O = O, semilla = sem); sem <- sem + 1
  r$tratamiento <- "iii"; r$verdad <- sum(sin); r$cota <- sum(sin & todo); r$universo <- nrow(Mg)
  out[[length(out) + 1]] <- cbind(grupo = g, r[r$id %in% ids, ])
  cat(g, "listo", format(Sys.time() - t0), "\n")
}
T <- do.call(rbind, out); rownames(T) <- NULL
T$error <- T$f0 - T$verdad
T$ic_cubre_verdad <- !is.na(T$lo) & T$lo <= T$verdad & T$hi >= T$verdad
T$en_rango <- T$f0 >= T$cota & T$f0 <= T$verdad
write.csv(T, file.path(RES, "m8_tabla_estimadores.csv"), row.names = FALSE)
print(T[, c("grupo", "tratamiento", "id", "f0", "lo", "hi", "verdad", "cota", "error")], digits = 3)
writeLines(format(Sys.time()), file.path(CAP, "registros", "r11_terminado.txt"))
