# figura: matriz victimas x medios ordenada por bloques (variante M2 con indicador de celdas sin observar), coloreada
# por el residuo frente al modelo sin bloques (nota observada menos probabilidad ajustada por la covariable sola).
# Victimas como filas sin identificador; celdas sin observar en gris. PNG 300 ppp, fondo blanco, sin titulo interno.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
m <- readRDS(file.path(C5, "B_m2_indicadorNA.rds"))
Rz <- d$Y - m$P0; Rz[d$M] <- NA
oj <- order(m$cl_medio, -colSums(d$Y, na.rm = TRUE)); oi <- order(m$cl_victima, -rowSums(d$Y, na.rm = TRUE))
Z <- t(Rz[oi, oj])                                  # image() dibuja columnas como filas
pal <- colorRampPalette(c("#2166ac", "#f7f7f7", "#b2182b"))(101)
png(file.path(DIR_BLOQUES, "figura_bloques_condicionados_m2.png"), width = 7, height = 8, units = "in", res = 300, bg = "white")
par(mar = c(7, 2, 1, 5))
image(seq_len(ncol(Rz)), seq_len(nrow(Rz)), Z, col = pal, zlim = c(-1, 1), axes = FALSE, xlab = "", ylab = "")
yy <- which(is.na(Z), arr.ind = TRUE); rect(yy[, 1] - 0.5, yy[, 2] - 0.5, yy[, 1] + 0.5, yy[, 2] + 0.5, col = "grey70", border = NA)
corte <- which(diff(m$cl_medio[oj]) != 0) + 0.5; abline(v = corte, lwd = 2)
axis(1, at = seq_len(ncol(Rz)), labels = d$medios[oj], las = 2, tick = FALSE, cex.axis = 0.8)
mtext("Víctimas (filas sin identificador, ordenadas por número de medios)", side = 2, line = 0.5, cex = 0.8)
par(xpd = TRUE); lg <- seq(-1, 1, length.out = 101); x0 <- ncol(Rz) + 1.2
for (k in 1:100) rect(x0, nrow(Rz) * (k - 1) / 100, x0 + 0.4, nrow(Rz) * k / 100, col = pal[k], border = NA)
text(x0 + 0.5, c(0, nrow(Rz) / 2, nrow(Rz)), c("-1", "0", "1"), adj = 0, cex = 0.7)
text(x0 + 0.2, -nrow(Rz) * 0.04, "residuo", cex = 0.7)
dev.off(); cat("FIN\n")
