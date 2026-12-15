# Modularidad de Barber de la partición de Louvain (observada y 300 redes nulas), modelo de una probabilidad
# por medio y razón de momios mediana entre medios.
suppressMessages(library(igraph))
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
D <- paste0(CACHE, "/")
cm <- readRDS(paste0(D, "cache_M.rds")); M <- cm$M; vn <- cm$vn; anio <- vn$anio
Z0 <- M; Z0[is.na(Z0)] <- 0; obsm <- !is.na(M)
barber <- function(Z, semilla) { X <- Z[, colSums(Z) > 0]; g <- graph_from_biadjacency_matrix(X); set.seed(semilla)
  cl <- membership(cluster_louvain(g)); mm <- cl[1:nrow(X)]; mv <- cl[-(1:nrow(X))]; m <- sum(X)
  B <- X - outer(rowSums(X), colSums(X)) / m; c(Q = sum(B * outer(mm, mv, "==")) / m, n = length(unique(cl))) }
qs <- sapply(1:20, function(s) barber(Z0, s)); cat("Barber Q observada, 20 semillas: ", round(range(qs[1, ]), 4), " max", round(max(qs[1, ]), 4), " semilla 1:", round(qs[1, 1], 4), " comunidades", qs[2, 1], "\n")
curveball <- function(Z, cols, ntr) { n <- nrow(Z)
  for (t in 1:ntr) { p <- sample.int(n, 2); a <- p[1]; b <- p[2]; cc <- cols[obsm[a, cols] & obsm[b, cols]]
    za <- Z[a, cc]; zb <- Z[b, cc]; d <- which(za != zb)
    if (length(d) > 1) { na <- sum(za[d]); sel <- d[sample(length(d))[seq_len(na)]]; za[d] <- 0; za[sel] <- 1; zb[d] <- 1 - za[d]; Z[a, cc] <- za; Z[b, cc] <- zb } }
  Z }
set.seed(99); qn <- numeric(300)
nulas <- lapply(1:300, function(b) { Z <- Z0; for (y in unique(anio)) Z <- curveball(Z, which(anio == y), 400); Z })  # primero todas las nulas
qn <- vapply(nulas, function(Z) barber(Z, 1)[1], 0)  # luego Louvain (que fija su semilla)
qmax <- vapply(nulas[1:60], function(Z) max(sapply(1:5, function(s) barber(Z, s)[1])), 0)
cat("Q nulo, max de 5 semillas (60 nulas):", round(mean(qmax), 4), "\n")
o <- qs[1, 1]
cat(sprintf("Q nulo media %.4f (eeMC %.4f; 95 %%: %.4f a %.4f); p bilateral %.3f; p mayor %.3f\n", mean(qn), sd(qn) / sqrt(300), quantile(qn, .025), quantile(qn, .975),
    min(1, 2 * min(1 + sum(qn >= o), 1 + sum(qn <= o)) / 301), (1 + sum(qn >= o)) / 301))
# modelo por medio con probabilidad sobre celdas observadas y NA fijas en cero
pm <- rowSums(Z0) / rowSums(obsm); set.seed(12); s0 <- s6 <- numeric(2000)
for (b in 1:2000) { X <- matrix(rbinom(length(Z0), 1, rep(pm, ncol(Z0))), nrow(Z0)) * obsm; kk <- colSums(X); s0[b] <- sum(kk == 0); s6[b] <- sum(kk >= 6) }
cat("Por medio (p sobre observadas, NA en cero): sin nota", mean(s0), quantile(s0, c(.025, .975)), " seis o mas", mean(s6), quantile(s6, c(.025, .975)), "\n")
pm2 <- rowSums(Z0) / ncol(Z0); cat("Por medio, esperanza exacta con p = notas/418:", round(sum(apply(1 - pm2 * matrix(1, nrow(Z0), ncol(Z0)), 2, prod)), 2), "\n")
# OR mediana sin correccion
k <- colSums(Z0); for (sub in list(all = rep(TRUE, ncol(Z0)), con = k > 0)) { X <- Z0[, sub]; o <- c()
  for (i in 1:10) for (j in (i + 1):11) { a <- sum(X[i, ] & X[j, ]); b <- sum(X[i, ] & !X[j, ]); c_ <- sum(!X[i, ] & X[j, ]); d <- sum(!X[i, ] & !X[j, ]); o <- c(o, a * d / (b * c_)) }
  cat("OR mediana sin correccion (", sum(sub), "victimas):", round(median(o[is.finite(o)]), 2), " con infinitos:", round(median(o), 2), "\n") }
