# V2, paso 2: el nulo de márgenes fijos de F9 (máscara simétrica) con dos muestreadores y un nulo conjunto coherente.
# Muestreadores: "curveball" (curveball_pasos = c04_paso en C++; 3 000 pasos de calentamiento y 30 entre réplicas, como
# F9/01_nulo_familia.R) y "lazos" (lazos_pasos = el bucle de c04_dc_cadena en C++: en cada paso tres propuestas 2 x 2 y una
# de lazo sin cuerdas de grado 3 o más; ENTRE pasos entre réplicas y 20 * ENTRE de calentamiento).
# En cada réplica, como en F9: ocho subcadenas (víctima, hecho, nueve medios, nueve medios con hechos de una víctima; por
# año) y las mismas estadísticas (estad_todo, copia de F9/01). ADEMÁS, de la MISMA matriz por víctima se derivan la matriz
# por hecho (un hecho tiene nota en un medio si alguna de sus víctimas la tiene), la de nueve medios y la de nueve medios con
# hechos de una víctima, y se calculan sus estadísticas (prefijo d_): ese es el nulo conjunto coherente (una sola red simulada
# produce todos los estadísticos).
# Inicios: cadena 1 desde lo observado; 2 a 4 desde matrices lejanas construidas con los movimientos de lazos (que conectan
# todo el conjunto): 2 = mínima coincidencia con lo observado, 3 y 4 = máximo y mínimo de una dirección al azar. Los mismos
# inicios para los dos muestreadores (si el curveball no conectara el conjunto en estos datos, cadenas que empiezan en
# componentes distintas darían distribuciones distintas).
# Uso: Rscript v2_02_cadena.R <curveball|lazos> <B por cadena> <cadenas, p. ej. 1,2,3,4> [ENTRE de lazos, 1000]
# Salida: cache/v2_<muestreador>_c<k>.rds (solo agregados). Se salta una cadena cuyo archivo ya existe (para retomar).
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
a <- commandArgs(TRUE)
muest <- a[1]; Bc <- as.integer(a[2]); cadenas <- as.integer(strsplit(a[3], ",")[[1]])
ENTRE_L <- if (length(a) >= 4) as.integer(a[4]) else 1000L
stopifnot(muest %in% c("curveball", "lazos"))
QUEMADO <- if (muest == "curveball") 3000L else 20L * ENTRE_L; ENTRE <- if (muest == "curveball") 30L else ENTRE_L
SEMILLA_BASE <- 20261212 + if (muest == "lazos") 500000 else 0

# ---------------------------------------------------------------- datos, como F9/01_nulo_familia.R (máscara simétrica)
d <- carga_nucleo(); V <- d$V; Y <- mascara_simetrica(d$Y, V)
tipo <- unname(TIPO_MEDIO[rownames(Y)]); anios <- c(2024, 2025)
sin_reg <- tipo != "regional con sede"; una <- V$victimas_hecho == 1
partes <- list()
for (k in seq_along(anios)) { s <- V$anio == anios[k]
  partes[[paste0("v", k)]] <- Y[, s, drop = FALSE]
  partes[[paste0("h", k)]] <- c04_colapsa(Y[, s, drop = FALSE], V$id_hecho[s])
  partes[[paste0("s", k)]] <- Y[sin_reg, s, drop = FALSE]
  partes[[paste0("u", k)]] <- Y[sin_reg, s & una, drop = FALSE] }
O <- lapply(partes, function(P) !is.na(P)); X0 <- lapply(partes, function(P) { Z <- c04_z0(P); storage.mode(Z) <- "integer"; Z })
ut11 <- upper.tri(diag(11))
ordv <- c(which(V$anio == 2024), which(V$anio == 2025)); stopifnot(identical(ordv, seq_len(nrow(V))))
atr <- list(hecho = V$id_hecho, region = V$region, rol = V$rol, sector = V$sector)
eq_de <- function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] }
eqs <- lapply(atr, eq_de)
reg_s <- V$region; reg_u <- V$region[una]; eq_s <- list(region = eq_de(reg_s)); eq_u <- list(region = eq_de(reg_u))
en_region <- matrix(0, 11, nrow(V), dimnames = list(rownames(Y), NULL))
for (m in names(SEDE_REGION)) en_region[m, ] <- V$region == SEDE_REGION[[m]]
nac <- tipo != "regional con sede"; dist <- V$dist_bogota_km

estad_todo <- function(X) {                                        # copia literal de F9/01_nulo_familia.R, líneas 42-52
  Xv <- cbind(X$v1, X$v2); Xh <- cbind(X$h1, X$h2); Xs <- cbind(X$s1, X$s2); Xu <- cbind(X$u1, X$u2)
  ev <- c04_estad(Xv, tipo); eh <- c04_estad(Xh, tipo)
  hv <- homof_rapida(Xv, eqs); q <- barber_k(Xv, 5)
  cerc <- sum(Xv * en_region); dn <- sum(Xv[nac, ] %*% dist) / sum(Xv[nac, ])
  esc <- c(setNames(ev, paste0("v_", names(ev))), setNames(eh, paste0("h_", names(eh))), setNames(hv, paste0("hom_", names(hv))),
           hom_region_sin_reg = unname(homof_rapida(Xs, eq_s)), hom_region_una = unname(homof_rapida(Xu, eq_u)),
           Q1 = unname(q["Q1"]), Qmax = unname(q["Qmax"]), cercania = cerc, nac_dist = dn)
  cc <- function(M) { C <- tcrossprod(M); C[ut11] }
  list(esc = esc, coc = cbind(v = cc(Xv), v1 = cc(X$v1), v2 = cc(X$v2), h = cc(Xh), h1 = cc(X$h1), h2 = cc(X$h2)))
}
# matriz por hecho derivada de la matriz por víctima: G[k] víctima por hecho, en el orden de c04_colapsa (unique)
G <- lapply(seq_along(anios), function(k) { s <- V$anio == anios[k]; h <- V$id_hecho[s]; hs <- unique(h)
  M <- outer(h, hs, "=="); storage.mode(M) <- "integer"; M })
deriva_h <- function(Xk, k) { Z <- (Xk %*% G[[k]] > 0) * 1L; dimnames(Z) <- NULL; Z }
for (k in 1:2) stopifnot(identical(unname(deriva_h(X0[[paste0("v", k)]], k)), unname(X0[[paste0("h", k)]])))
estad_derivado <- function(X) {
  h1 <- deriva_h(X$v1, 1); h2 <- deriva_h(X$v2, 2); Xh <- cbind(h1, h2); Xv <- cbind(X$v1, X$v2); Xs <- Xv[sin_reg, , drop = FALSE]
  eh <- c04_estad(Xh, tipo)
  esc <- c(setNames(eh, paste0("d_h_", names(eh))), d_hom_region_sin_reg = unname(homof_rapida(Xs, eq_s)),
           d_hom_region_una = unname(homof_rapida(Xs[, una, drop = FALSE], eq_u)))
  cc <- function(M) { C <- tcrossprod(M); C[ut11] }
  list(esc = esc, coc = cbind(d_h = cc(Xh), d_h1 = cc(h1), d_h2 = cc(h2)))
}
obs <- estad_todo(X0); obs_d <- estad_derivado(X0)
stopifnot(isTRUE(all.equal(unname(obs$esc[grep("^h_", names(obs$esc))]), unname(obs_d$esc[grep("^d_h_", names(obs_d$esc))]))))
F9obs <- readRDS(file.path(CACHE_F9, "nulo_simetrica_c1.rds"))$obs$esc
stopifnot(isTRUE(all.equal(obs$esc, F9obs)))                      # lo observado es el de F9

# ---------------------------------------------------------------- lazos de cada parte e inicios (en caché)
f_lz <- file.path(CACHE_NULO, "v2_lazos.rds")
if (!file.exists(f_lz)) { t0 <- Sys.time(); LZ <- lapply(O, function(o) { L <- c04_dc_lazos(o); list(A = aplana(L), cuenta = attr(L, "cuenta")) })
  saveRDS(LZ, f_lz); cat("lazos enumerados en", round(as.numeric(Sys.time() - t0, units = "secs")), "s\n") }
LZ <- readRDS(f_lz)
cat("lazos de grado 3 o más por parte:", vapply(LZ, function(z) sum(z$cuenta[-(1:2), "lazos"]), 0), "\n")
f_ini <- file.path(CACHE_NULO, "v2_inicios.rds")
if (!file.exists(f_ini)) {
  set.seed(20261299); INI <- list(`1` = X0)
  Wr <- lapply(X0, function(Z) matrix(rnorm(length(Z)), nrow(Z)))
  for (ci in 2:4) INI[[as.character(ci)]] <- lapply(names(X0), function(p) {
    W <- if (ci == 2) X0[[p]] + 0 else Wr[[p]]; sg <- if (ci == 3) 1L else -1L
    paso_lazos(X0[[p]], O[[p]], LZ[[p]]$A, 200000L, W = W, signo = sg)$X })
  for (ci in 2:4) names(INI[[as.character(ci)]]) <- names(X0)
  saveRDS(INI, f_ini)
}
INI <- readRDS(f_ini)
for (ci in names(INI)) cat("inicio", ci, ": proporción de unos compartidos con lo observado por parte:",
  round(vapply(names(X0), function(p) sum(INI[[ci]][[p]] * X0[[p]]) / sum(X0[[p]]), 0), 2), "\n")

avanza <- function(Xp, p, pasos) if (muest == "curveball") paso_curveball(Xp, O[[p]], pasos) else paso_lazos(Xp, O[[p]], LZ[[p]]$A, pasos)$X
for (ci in cadenas) {
  f_out <- file.path(CACHE_NULO, sprintf("v2_%s_c%d.rds", muest, ci))
  if (file.exists(f_out)) { cat("cadena", ci, "ya existe; se salta\n"); next }
  t0 <- Sys.time(); semilla <- SEMILLA_BASE + 1000 * ci; set.seed(semilla)
  X <- INI[[as.character((ci - 1) %% 4 + 1)]]                     # cadenas 5 en adelante: se reutilizan los cuatro inicios
  for (p in names(X)) X[[p]] <- avanza(X[[p]], p, QUEMADO)
  esc <- matrix(NA_real_, Bc, length(obs$esc), dimnames = list(NULL, names(obs$esc)))
  escd <- matrix(NA_real_, Bc, length(obs_d$esc), dimnames = list(NULL, names(obs_d$esc)))
  coc <- array(NA_integer_, c(55, 6, Bc), dimnames = list(NULL, colnames(obs$coc), NULL))
  cocd <- array(NA_integer_, c(55, 3, Bc), dimnames = list(NULL, colnames(obs_d$coc), NULL))
  for (b in seq_len(Bc)) {
    for (p in names(X)) X[[p]] <- avanza(X[[p]], p, ENTRE)
    r <- estad_todo(X); esc[b, ] <- r$esc; coc[, , b] <- r$coc
    r <- estad_derivado(X); escd[b, ] <- r$esc; cocd[, , b] <- r$coc
    if (b %% 1000 == 0) cat(format(Sys.time(), "%H:%M:%S"), muest, "cadena", ci, "replica", b, "\n")
  }
  ok <- all(vapply(names(X), function(p) all(rowSums(X[[p]]) == rowSums(X0[[p]])) && all(colSums(X[[p]]) == colSums(X0[[p]])) &&
                     all(X[[p]][!O[[p]]] == 0), TRUE))
  if (!ok) stop("la cadena cambió un margen o una celda sin observar")
  seg <- as.numeric(Sys.time() - t0, units = "secs")
  saveRDS(list(muestreador = muest, cadena = ci, semilla = semilla, B = Bc, quemado = QUEMADO, entre = ENTRE, obs = obs, obs_d = obs_d,
               esc = esc, coc = coc, escd = escd, cocd = cocd, margenes_ok = ok, segundos = seg), f_out)
  cat("cadena", ci, "lista en", round(seg), "s; márgenes y máscara intactos:", ok, "\n")
}
cat("FIN\n")
