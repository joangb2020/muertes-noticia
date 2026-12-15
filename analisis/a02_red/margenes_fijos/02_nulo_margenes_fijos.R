# Nulo de márgenes fijos (curveball entre filas de medios, dentro de cada año, solo en columnas observadas en
# ambas filas: conserva el grado de cada medio por año, el grado de cada víctima y las celdas sin observar).
# Uso: Rscript analisis/red/02_nulo_margenes_fijos.R <nodo: victima|hecho> <B> <semilla>
suppressMessages(library(igraph))
args <- commandArgs(TRUE); nodo <- if (length(args) >= 1) args[1] else "victima"
B <- if (length(args) >= 2) as.integer(args[2]) else 1000; semilla <- if (length(args) >= 3) as.integer(args[3]) else 20261210
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "rutas.R"))
D <- paste0(CACHE, "/")
cm <- readRDS(paste0(D, "cache_M.rds")); M <- cm$M; vn <- cm$vn; med <- cm$med
anio <- vn$anio
if (nodo == "hecho") {
  h <- vn$id_hecho; hs <- unique(h)
  M <- sapply(hs, function(x) { s <- M[, h == x, drop = FALSE]
    apply(s, 1, function(r) if (any(r == 1, na.rm = TRUE)) 1 else if (any(is.na(r))) NA else 0) })
  colnames(M) <- hs; anio <- vn$anio[match(hs, h)]
}
cat("nodo", nodo, " dim", dim(M), " unos", sum(M == 1, na.rm = TRUE), " NA", sum(is.na(M)), "\n")
alt <- c("colombiainforma", "las2orillas", "lasilla", "verdadabierta")
nodf <- function(Z) {
  pn <- function(A) { d <- rowSums(A); O <- A %*% t(A); n <- nrow(A); s <- 0
    for (i in 1:(n - 1)) for (j in (i + 1):n) { a <- d[i]; b <- d[j]
      if (a != b && min(a, b) > 0) s <- s + 100 * O[i, j] / min(a, b) }
    c(s, n * (n - 1) / 2) }
  pnv <- function(A) { d <- rowSums(A); O <- tcrossprod(A); mn <- outer(d, d, pmin); ok <- outer(d, d, "!=") & mn > 0
    U <- upper.tri(O); c(sum(100 * O[U & ok] / mn[U & ok]), nrow(A) * (nrow(A) - 1) / 2) }
  Z <- Z[, colSums(Z) > 0, drop = FALSE]  # sin víctimas de grado cero
  r <- pnv(Z); cl <- pnv(t(Z)); c(total = (r[1] + cl[1]) / (r[2] + cl[2]), filas = r[1] / r[2], columnas = cl[1] / cl[2]) }
estad <- function(Z) {
  ed <- which(Z == 1, arr.ind = TRUE)
  g <- graph_from_data_frame(data.frame(a = paste0("m", ed[, 1]), b = paste0("v", ed[, 2])), directed = FALSE)
  co <- tcrossprod(Z); k <- colSums(Z)
  solo_alt <- sum(k > 0 & colSums(Z[alt, , drop = FALSE]) == k)
  km <- rowSums(Z); asort <- cor(km[ed[, 1]], k[ed[, 2]])  # correlacion de grados sobre aristas
  c(nodf(Z), asort = asort, solo_alt = solo_alt, co[upper.tri(co)])
}
Z0 <- M; Z0[is.na(Z0)] <- 0
obs <- estad(Z0)
curveball <- function(Z, obsm, cols, ntr) {
  n <- nrow(Z)
  for (t in 1:ntr) { p <- sample.int(n, 2); a <- p[1]; b <- p[2]
    cc <- cols[obsm[a, cols] & obsm[b, cols]]
    za <- Z[a, cc]; zb <- Z[b, cc]; d <- which(za != zb)
    if (length(d) > 1) { na <- sum(za[d]); nw <- sample(length(d)); sel <- d[nw[seq_len(na)]]
      za[d] <- 0; za[sel] <- 1; zb[d] <- 1 - za[d]; Z[a, cc] <- za; Z[b, cc] <- zb } }
  Z }
obsm <- !is.na(M)
set.seed(semilla)
nul <- matrix(NA, B, length(obs)); t0 <- Sys.time()
for (b in 1:B) { Z <- Z0
  for (y in unique(anio)) Z <- curveball(Z, obsm, which(anio == y), 400)
  stopifnot(all(rowSums(Z[, anio == 2024]) == rowSums(Z0[, anio == 2024])), all(colSums(Z) == colSums(Z0)), all(Z[!obsm] == 0))
  nul[b, ] <- estad(Z) }
cat("tiempo", format(Sys.time() - t0), "\n")
saveRDS(list(obs = obs, nul = nul, med = med), paste0(D, "cache_nulo_", nodo, "_", B, ".rds"))
pv <- function(o, x, lado) { if (lado == "menor") (1 + sum(x <= o)) / (B + 1) else if (lado == "mayor") (1 + sum(x >= o)) / (B + 1)
  else min(1, 2 * min((1 + sum(x <= o)), (1 + sum(x >= o))) / (B + 1)) }
mcse <- function(x) sd(x) / sqrt(length(x))
for (j in 1:5) { nm <- c("NODF total", "NODF entre medios (filas)", "NODF entre victimas (columnas)", "asortatividad", "solo alternativos")[j]
  cat(sprintf("%-32s obs %.4f  nulo %.4f (eeMC %.4f, de %.4f)  p bilateral %.3f  p menor %.3f  p mayor %.3f\n", nm, obs[j], mean(nul[, j]), mcse(nul[, j]), sd(nul[, j]),
      pv(obs[j], nul[, j], "dos"), pv(obs[j], nul[, j], "menor"), pv(obs[j], nul[, j], "mayor"))) }
if (nodo == "victima") {
  ip <- 6:ncol(nul); mu <- colMeans(nul[, ip]); s <- apply(nul[, ip], 2, sd)
  z <- (obs[ip] - mu) / s
  pr <- which(upper.tri(matrix(0, 11, 11)), arr.ind = TRUE)
  nmz <- paste(med[pr[, 1]], med[pr[, 2]], sep = "-")
  cat("Pares con co-cobertura > 0:", sum(obs[ip] > 0), "de", length(ip), "\n")
  cat("Pares |z|>2:", sum(abs(z) > 2, na.rm = TRUE), "\n"); o <- order(z); print(data.frame(par = nmz[o], obs = obs[ip][o], nulo = round(mu[o], 2), z = round(z[o], 2)))
  S <- sum(z^2, na.rm = TRUE); Sn <- apply(nul[, ip], 1, function(r) sum(((r - mu) / s)^2, na.rm = TRUE))
  cat(sprintf("Suma z2 obs %.2f  nulo media %.2f (eeMC %.2f)  p %.4f\n", S, mean(Sn), mcse(Sn), (1 + sum(Sn >= S)) / (B + 1)))
}
