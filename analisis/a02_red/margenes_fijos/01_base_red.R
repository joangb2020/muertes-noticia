# Conteos de la base, cifra central, grados, sexo inferido, hechos, mapa, componentes y suma de medios.
# Lee datos/base; deja la matriz medio por víctima en resultados/cache/cache_M.rds. Salida: texto con conteos.
suppressMessages(library(igraph))
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
B <- paste0(BASE, "/")
v <- read.csv(paste0(B, "victimas_v10.csv"), stringsAsFactors = FALSE, encoding = "UTF-8")
ce <- read.csv(paste0(B, "celdas_v10.csv"), stringsAsFactors = FALSE, encoding = "UTF-8")
me <- read.csv(paste0(B, "medios_v10.csv"), stringsAsFactors = FALSE, encoding = "UTF-8")
pc <- function(a, b) sprintf("%.1f %%", 100 * a / b)
cat("Registros de la lista (todos los anios):", nrow(v), "\n")
vn <- v[v$anio %in% c(2024, 2025), ]
cat("Victimas nucleo:", nrow(vn), "\n"); print(table(vn$rol))
c2 <- ce[ce$marco == "once medios" & ce$anio %in% c(2024, 2025), ]
cat("Celdas:", nrow(c2), " con nota:", sum(c2$z_corte == 1, na.rm = TRUE), " ceros:", sum(c2$z_corte == 0, na.rm = TRUE),
    " sin observar:", sum(is.na(c2$z_corte)), pc(sum(is.na(c2$z_corte)), nrow(c2)), "\n")
stopifnot(all(c2$id_victima %in% vn$id_victima), length(unique(c2$id_victima)) == 418)
# matriz
med <- sort(unique(c2$medio)); vic <- vn$id_victima
M <- matrix(NA_real_, length(med), length(vic), dimnames = list(med, vic))
M[cbind(match(c2$medio, med), match(c2$id_victima, vic))] <- c2$z_corte
k <- colSums(M == 1, na.rm = TRUE); nas <- colSums(is.na(M))
cat("\n== Cifra central ==\n")
cat("Sin nota (cota alta):", sum(k == 0), pc(sum(k == 0), 418), "\n")
cat("Sin nota con once medios observados (cota baja):", sum(k == 0 & nas == 0), pc(sum(k == 0 & nas == 0), 418), "\n")
cat("Sin nota con al menos un NA:", sum(k == 0 & nas > 0), "\n")
dec <- is.na(M[, k == 0, drop = FALSE])
cat("Celdas NA que deciden la cota:", sum(dec), "\n"); print(rowSums(dec)[rowSums(dec) > 0])
ht <- c2[c2$id_victima %in% vic[k == 0] & is.na(c2$z_corte), ]
print(table(ht$codigo_celda, ht$medio))
# sin Heraldo 2024: NA de heraldo 2024 no cuentan como posible nota
Mh <- M; h24 <- vn$anio == 2024; Mh["heraldo", h24] <- 0
nas_h <- colSums(is.na(Mh))
cat("Cota baja si las NA de El Heraldo 2024 se ignoran:", sum(k == 0 & nas_h == 0), pc(sum(k == 0 & nas_h == 0), 418), "\n")
# Alternativa: excluir Heraldo 2024 del todo (k sin heraldo para 2024)
cat("\n== Distribucion de grados ==\n")
cat("0:", sum(k == 0), " 1:", sum(k == 1), " 2-5:", sum(k >= 2 & k <= 5), " >=6:", sum(k >= 6), " >=5:", sum(k >= 5), "\n")
cat("Media de grado (todas):", round(mean(k), 3), "\n"); print(table(k))
cat("\n== Por medio ==\n")
for (m in med) { x <- M[m, ]; cat(sprintf("%-16s nota %4d  obs %4d  %5.1f %%  NA %3d\n", m, sum(x == 1, na.rm = TRUE), sum(!is.na(x)), 100 * mean(x, na.rm = TRUE), sum(is.na(x)))) }
tres <- c("colombiainforma", "las2orillas", "verdadabierta")
x3 <- M[tres, ]; cat("Tres alternativos juntos: nota", sum(x3 == 1, na.rm = TRUE), " obs", sum(!is.na(x3)), pc(sum(x3 == 1, na.rm = TRUE), sum(!is.na(x3))), "\n")
cat("Densidad sobre lo observado:", pc(sum(M == 1, na.rm = TRUE), sum(!is.na(M))), "\n")
cat("NA de heraldo:", sum(is.na(M["heraldo", ])), pc(sum(is.na(M["heraldo", ])), sum(is.na(M))), "\n")
cat("\n== Hechos ==\n")
hv <- table(vn$id_hecho); cat("Hechos:", length(hv), " con 1 victima:", sum(hv == 1), " con 2+:", sum(hv >= 2), " victimas en 2+:", sum(hv[hv >= 2]), "\n")
cat("\n== Sexo inferido ==\n"); print(table(vn$sexo_inferido, useNA = "always"))
for (s in unique(vn$sexo_inferido)) { i <- vn$sexo_inferido == s; cat(s, " n", sum(i), " media medios", round(mean(k[i]), 3), " sin nota", sum(k[i] == 0), pc(sum(k[i] == 0), sum(i)), "\n") }
i <- vn$sexo_inferido %in% c("M", "F"); tt <- table(vn$sexo_inferido[i], k[i] == 0); print(tt)
cat("Fisher M vs F sin nota p =", signif(fisher.test(tt)$p.value, 3), "\n")
cat("chi2 (sin correccion) p =", signif(suppressWarnings(chisq.test(tt, correct = FALSE))$p.value, 3), "\n")
cat("Wilcoxon grados M vs F p =", signif(suppressWarnings(wilcox.test(k[vn$sexo_inferido == "M"], k[vn$sexo_inferido == "F"]))$p.value, 3), "\n")
t3 <- table(vn$sexo_inferido, k == 0); cat("chi2 tres grupos sin nota p =", signif(suppressWarnings(chisq.test(t3))$p.value, 3), "\n")
cat("Kruskal grados tres grupos p =", signif(kruskal.test(k ~ factor(vn$sexo_inferido))$p.value, 3), "\n")
cat("\n== Mapa ==\n")
dd <- sort(table(vn$departamento), decreasing = TRUE); print(head(dd, 5))
cat("Media nacional de medios con nota:", round(mean(k), 2), "\n")
md <- tapply(k, vn$departamento, mean); nd <- table(vn$departamento)
o <- order(md); print(data.frame(n = as.integer(nd[names(md)[o]]), media = round(md[o], 2)))
cat("Por region, cota alta sin nota:\n"); print(round(100 * tapply(k == 0, vn$region, mean), 1)); print(table(vn$region))
cat("\n== Componentes y articulacion ==\n")
ed <- which(M == 1, arr.ind = TRUE)
g <- graph_from_data_frame(data.frame(a = paste0("m:", med[ed[, 1]]), b = paste0("v:", vic[ed[, 2]])), directed = FALSE)
cc <- components(g); cat("Componentes:", cc$no, " tamanos:", cc$csize, " victimas en el mayor:", sum(grepl("^v:", names(cc$membership)[cc$membership == which.max(cc$csize)])), "\n")
ap <- names(articulation_points(g)); cat("Puntos de articulacion:", length(ap), " medios:", sum(grepl("^m:", ap)), " victimas:", sum(grepl("^v:", ap)), "\n")
uno <- k == 1; cat("Victimas con un solo medio por medio:\n"); print(sort(rowSums(M[, uno] == 1, na.rm = TRUE), decreasing = TRUE))
cat("\n== Sumar medios ==\n")
Z0 <- M; Z0[is.na(Z0)] <- 0; Z1 <- M; Z1[is.na(Z1)] <- 1
res <- matrix(NA, 11, 2)
for (s in 1:11) { cb <- combn(11, s); f0 <- f1 <- numeric(ncol(cb))
  for (j in seq_len(ncol(cb))) { r <- cb[, j]; f0[j] <- mean(colSums(Z0[r, , drop = FALSE]) > 0); f1[j] <- mean(colSums(Z1[r, , drop = FALSE]) > 0) }
  res[s, ] <- c(mean(f0), mean(f1)) }
cat("Subconjuntos:", 2^11 - 1, "\n"); print(round(100 * res, 2))
cat("Ganancia del ultimo medio (puntos):", round(100 * (res[11, ] - res[10, ]), 2), "\n")
tot <- sort(rowSums(M == 1, na.rm = TRUE), decreasing = TRUE); top5 <- names(tot)[1:5]
cat("Top5:", top5, " victimas con nota en top5:", sum(colSums(Z0[top5, ]) > 0), " resto suma:", sum(k > 0) - sum(colSums(Z0[top5, ]) > 0), pc(sum(colSums(Z0[top5, ]) > 0), 418), "\n")
cat("\n== Tres lecturas ==\n")
for (col in c("z_corte_cerrada", "z_corte_dirigida", "z_corte")) {
  Mx <- matrix(NA_real_, length(med), length(vic), dimnames = list(med, vic)); Mx[cbind(match(c2$medio, med), match(c2$id_victima, vic))] <- c2[[col]]
  kx <- colSums(Mx == 1, na.rm = TRUE); nx <- colSums(is.na(Mx))
  cc_ <- sub("z_corte", "codigo_celda", col)
  cat(col, " sin nota:", sum(kx == 0), " cota baja:", sum(kx == 0 & nx == 0), " celdas con nota:", sum(Mx == 1, na.rm = TRUE),
      " ceros por corte:", sum(c2[[cc_]] == "0_corte"), " celdas que deciden:", sum(is.na(Mx[, kx == 0])), " un solo medio:", sum(kx == 1), "\n") }
saveRDS(list(M = M, vn = vn, med = med), file.path(CACHE, "cache_M.rds"))
