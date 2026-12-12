# m09b_resolucion.R: ¿cuántas redes nulas hacen falta? Con las 20 000 redes de m09 (red n24, máscara simétrica), se toman
# 200 submuestras al azar de B redes (B = 500, 1 000, 2 000, 5 000; semilla 20261221) y en cada una se recalculan los p de
# los 17 contrastes y la corrección de Holm; se cuenta en qué parte de las submuestras pasa cada contraste. También: cada una
# de las cuatro cadenas de 5 000 por separado. El p mínimo bilateral alcanzable con B redes es 2 / (B + 1).
# Salida: tablas/m09b_resolucion.csv
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
F14 <- file.path(MN, "<carpeta_de_estudios>/masacres")
L <- lapply(sort(list.files(file.path(F14, "cache_LOCAL"), "^nulo_n24_simetrica_c[0-9]+\\.rds$", full.names = TRUE)), readRDS)
R <- do.call(rbind, lapply(L, `[[`, "R")); obs <- L[[1]]$obs; cad <- rep(seq_along(L), vapply(L, function(x) nrow(x$R), 0L))
cc <- grep("^coc", colnames(R)); nesc <- length(obs) - 55
mu <- colMeans(R[, cc]); sdv <- apply(R[, cc], 2, sd)
z2 <- function(v) sum(((v - mu) / pmax(sdv, 1e-9))^2)
g2 <- function(v) { m <- pmax(mu, 1e-9); 2 * sum(ifelse(v > 0, v * log(v / m), 0) - (v - m)) }
Rf <- cbind(R[, seq_len(nesc)], sumz2 = apply(R[, cc], 1, z2), G2 = apply(R[, cc], 1, g2))
of <- c(obs[seq_len(nesc)], sumz2 = z2(obs[cc + 0]), G2 = g2(obs[cc + 0]))
claves <- c("nodf", "nodf_fil", "nodf_col", "asort", "c4", "solo_alt", "jac_com_alt", "Qmax", "hom_region", "hom_region_sin_reg",
            "hom_departamento", "hom_municipio", "hom_victimas", "hom_capital", "cercania", "sumz2", "G2")
Rf <- Rf[, claves]; of <- of[claves]
pasa <- function(idx) { p <- vapply(claves, function(k) p_mc(Rf[idx, k], of[[k]]), 0); p.adjust(p, "holm") < 0.05 }
set.seed(20261221); out <- list()
for (B in c(500, 1000, 2000, 5000)) {
  M <- replicate(200, pasa(sample.int(nrow(Rf), B)))
  out[[length(out) + 1]] <- data.frame(redes = B, submuestras = 200, contraste = claves, pasa_holm_pct = 100 * rowMeans(M), p_minimo = 2 / (B + 1))
}
for (i in seq_along(L)) out[[length(out) + 1]] <- data.frame(redes = 5000, submuestras = paste("cadena", i), contraste = claves,
                                                         pasa_holm_pct = 100 * pasa(which(cad == i)), p_minimo = 2 / 5001)
T <- do.call(rbind, out); T <- T[T$contraste %in% c("cercania", "hom_departamento", "hom_region") | T$pasa_holm_pct > 0, ]
write.csv(T, file.path(F14, "tablas/m09b_resolucion.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(T, row.names = FALSE)
