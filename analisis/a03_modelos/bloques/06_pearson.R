# razon chi cuadrado de Pearson sobre grados de libertad aproximados (plug-in) con los ajustes guardados de analisis/modelos.
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
suppressMessages(library(lme4))
I <- nrow(d$Y); J <- ncol(d$Y); ok <- !d$M; n <- sum(ok); y <- d$Y[ok]
fits <- readRDS(file.path(CACHE0, "fits_glmm.rds"))
b1 <- coef(fits$M1)[paste0("medio", d$medios)]
P1 <- matrix(plogis(b1), I, J, byrow = TRUE)
b2 <- fixef(fits$M2)[paste0("medio", d$medios)]; u <- ranef(fits$M2)$id[d$X$id, 1]
P2 <- plogis(outer(u, b2, "+"))
lat <- readRDS(file.path(CACHE0, "fit_lat_propio.rds"))
P_de <- function(f) { dz <- sqrt(pmax(outer(rowSums(f$z^2), rowSums(f$w^2), "+") - 2 * f$z %*% t(f$w), 1e-10)); plogis(f$b + outer(f$a, f$c, "+") - dz) }
cat("componentes del latente:", names(lat), "\n")
L <- lapply(lat, P_de)
mods <- c(list(`M1 efecto de medio` = P1, `M2 sociabilidad (plug-in de los efectos predichos)` = P2),
          setNames(L, paste0("M6 latente d = ", sapply(lat, `[[`, "D"))))
# parametros: fijos (sin los efectos de victima) y todos los estimados (con efectos de victima y posiciones)
pf <- c(11, 12, rep(1 + J + J, length(L)))
pf[3:length(pf)] <- 1 + J + J * sapply(lat, `[[`, "D")
pt <- c(11, 11 + I, 1 + I + J + (I + J) * sapply(lat, `[[`, "D"))
X2 <- sapply(mods, function(P) { p <- P[ok]; sum((y - p)^2 / (p * (1 - p))) })
T <- data.frame(modelo = names(mods), chi2_pearson = round(X2, 1), n_celdas = n,
  gl_fijos = n - pf, razon_gl_fijos = round(X2 / (n - pf), 3), gl_todos = n - pt, razon_gl_todos = round(X2 / (n - pt), 3))
T$reduccion_pct_frente_a_M1 <- round(100 * (1 - X2 / X2[1]), 1)
print(T, row.names = FALSE)
write.csv(T, file.path(DIR_BLOQUES, "C_pearson.csv"), row.names = FALSE)
