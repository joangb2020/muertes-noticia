# Modelos sencillos (Erdős-Rényi bipartito, una probabilidad por medio), captura y recaptura (independencia,
# cota de Chao, Darroch) y razón de momios entre medios.
suppressMessages({library(igraph); library(bipartite)})
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
D <- paste0(CACHE, "/")
cm <- readRDS(paste0(D, "cache_M.rds")); M <- cm$M; vn <- cm$vn; med <- cm$med
Z <- M; Z[is.na(Z)] <- 0; k <- colSums(Z); nm <- nrow(Z); nv <- ncol(Z)
q <- function(x) sprintf("%.1f (%g a %g)", mean(x), quantile(x, .025), quantile(x, .975))
set.seed(11)
cat("== Erdos-Renyi bipartito (p unica sobre 4 598 celdas) ==\n")
p <- sum(Z) / length(Z); cat("p =", p, " notas por medio esperadas", p * nv, "\n")
s0 <- s6 <- numeric(2000); mx <- mn <- numeric(2000)
for (b in 1:2000) { X <- matrix(rbinom(length(Z), 1, p), nm); kk <- colSums(X); s0[b] <- sum(kk == 0); s6[b] <- sum(kk >= 6); mx[b] <- max(rowSums(X)); mn[b] <- min(rowSums(X)) }
cat("sin nota", q(s0), " seis o mas", q(s6), " max notas medio", q(mx), " min", q(mn), "\n")
p2 <- sum(Z) / sum(!is.na(M)); cat("(variante p sobre observadas", round(p2, 4), ": sin nota esperada", round(sum((1 - p2)^11 * rep(1, nv)), 1), ")\n")
cat("== Una probabilidad por medio ==\n")
pm <- rowSums(Z) / nv
for (b in 1:2000) { X <- matrix(rbinom(length(Z), 1, rep(pm, nv)), nm); kk <- colSums(X); s0[b] <- sum(kk == 0); s6[b] <- sum(kk >= 6) }
cat("sin nota", q(s0), " seis o mas", q(s6), "\n")
cat("Observado: sin nota", sum(k == 0), " seis o mas", sum(k >= 6), " notas por medio", min(rowSums(Z)), "a", max(rowSums(Z)), "\n")
cat("== Razon de momios entre pares de medios ==\n")
ors <- c(); for (i in 1:(nm - 1)) for (j in (i + 1):nm) { a <- sum(Z[i, ] & Z[j, ]); b <- sum(Z[i, ] & !Z[j, ]); c_ <- sum(!Z[i, ] & Z[j, ]); d <- sum(!Z[i, ] & !Z[j, ])
  ors <- c(ors, (a + .5) * (d + .5) / ((b + .5) * (c_ + .5))) }
cat("mediana OR (418, +0,5):", round(median(ors), 2), "\n")
ors2 <- c(); Zp <- Z[, k > 0]; for (i in 1:(nm - 1)) for (j in (i + 1):nm) { a <- sum(Zp[i, ] & Zp[j, ]); b <- sum(Zp[i, ] & !Zp[j, ]); c_ <- sum(!Zp[i, ] & Zp[j, ]); d <- sum(!Zp[i, ] & !Zp[j, ])
  ors2 <- c(ors2, (a + .5) * (d + .5) / ((b + .5) * (c_ + .5))) }
cat("mediana OR (354 con nota, +0,5):", round(median(ors2), 2), "\n")
cat("== Captura y recaptura con las 354 ==\n")
f <- table(factor(k[k > 0], levels = 1:11)); cat("frecuencias f1..f11:", f, "\n")
t <- 11; f1 <- f[1]; f2 <- f[2]
cat("Chao (Mh, cota inferior) f1^2/(2 f2):", round(f1^2 / (2 * f2), 1), "  con (t-1)/t:", round((t - 1) / t * f1^2 / (2 * f2), 1), "  sesgo corregido:", round((t - 1) / t * f1 * (f1 - 1) / (2 * (f2 + 1)), 1), "\n")
# tabla 2^11 de historias
H <- as.matrix(expand.grid(rep(list(0:1), 11))); colnames(H) <- med
key <- function(X) as.vector(X %*% 2^(0:10))
cnt <- tabulate(key(t(Zp)) + 1, nbins = 2048); hk <- key(H) + 1; y <- cnt[hk]
s <- rowSums(H); dat <- data.frame(y = y, H, s = s); dd <- dat[s > 0, ]
fit_t <- glm(y ~ ., family = poisson, data = dd[, c("y", med)]); n0t <- exp(sum(coef(fit_t)[1])); cat("Mt (independencia) faltantes:", round(n0t, 1), "\n")
# Darroch Mth: log mu = u + sum u_j w_j + tau * s^2/2 ; en s = 0 el termino es 0
dd2 <- dd; dd2$q <- dd2$s^2 / 2; fit_d <- glm(as.formula(paste("y ~", paste(med, collapse = "+"), "+ q")), family = poisson, data = dd2)
cat("Mth Darroch faltantes:", round(exp(coef(fit_d)[1]), 1), " (tau =", round(coef(fit_d)["q"], 3), ")\n")
# Mh Darroch (sin efecto de medio), por si la cifra es de Mh
fd <- data.frame(y = as.vector(f), s = 1:11); fd$q <- fd$s^2 / 2
fit_h <- glm(y ~ s + q + offset(lchoose(11, s)), family = poisson, data = fd); cat("Mh Darroch faltantes:", round(exp(coef(fit_h)[1]), 1), "\n")
fit_h0 <- glm(y ~ s + offset(lchoose(11, s)), family = poisson, data = fd); cat("M0 faltantes:", round(exp(coef(fit_h0)[1]), 1), "\n")
cat("== Modularidad ==\n")
g <- graph_from_biadjacency_matrix(Zp)
set.seed(3); ml <- max(replicate(20, modularity(cluster_louvain(g)))); cat("Louvain (modularidad unipartita, max de 20):", round(ml, 4), "\n")
set.seed(3); ms <- computeModules(Zp); cat("bipartite::computeModules (Beckett):", round(ms@likelihood, 4), "\n")
saveRDS(list(louvain = ml, beckett = ms@likelihood), paste0(D, "cache_modularidad_obs.rds"))
