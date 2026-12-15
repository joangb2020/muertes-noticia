# Reanálisis, paso 01: el nulo de márgenes fijos del capítulo 4 (curveball restringido a celdas observadas, una cadena por año,
# copia literal de c04_paso) con TODOS los estadísticos de la familia calculados sobre LAS MISMAS réplicas.
# Ocho subcadenas avanzan a la vez en cada réplica: víctima como nodo (2024, 2025), hecho como nodo (2024, 2025), nueve
# medios sin regionales con sede (2024, 2025) y nueve medios solo con víctimas de hechos de una víctima (2024, 2025).
# Cada réplica guarda: los estadísticos de c04_estad con víctima y con hecho, la homofilia (hecho, región, rol, sector),
# la homofilia por región de las dos redes de nueve medios, la modularidad de Barber (Louvain, semilla 1 y mejor de 5),
# la cercanía regional (aristas de El Heraldo y Vanguardia hacia su región), la distancia media a Bogotá de las aristas de
# los nueve medios nacionales y la co-cobertura de los 55 pares de medios (unida y por año, con víctima y con hecho).
# Calentamiento 3 000 pasos y 30 pasos entre réplicas (los del capítulo 4). Al final de cada cadena se comprueba que
# los márgenes por año y las celdas sin observar quedaron intactos.
# Uso: Rscript 01_nulo_familia.R <simetrica|actual> <B por cadena> <cadenas> [primera cadena]
# Salida: resultados/cache/nulo/f9/nulo_<mascara>_c<k>.rds (CACHE_F9; solo agregados: ningún objeto por víctima).
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))
a <- commandArgs(TRUE)
mascara <- if (length(a) >= 1) a[1] else "simetrica"; Bc <- if (length(a) >= 2) as.integer(a[2]) else 5000
ncad <- if (length(a) >= 3) as.integer(a[3]) else 4; c0 <- if (length(a) >= 4) as.integer(a[4]) else 1
QUEMADO <- 3000; ENTRE <- 30; SEMILLA_BASE <- 20261211 + if (mascara == "actual") 100000 else 0
dir.create(CACHE_F9, showWarnings = FALSE)

d <- carga_nucleo(); V <- d$V; Y <- d$Y
if (mascara == "simetrica") Y <- mascara_simetrica(Y, V) else stopifnot(mascara == "actual")
tipo <- unname(TIPO_MEDIO[rownames(Y)]); anios <- c(2024, 2025)
sin_reg <- tipo != "regional con sede"; una <- V$victimas_hecho == 1
partes <- list()
for (k in seq_along(anios)) { s <- V$anio == anios[k]
  partes[[paste0("v", k)]] <- Y[, s, drop = FALSE]
  partes[[paste0("h", k)]] <- c04_colapsa(Y[, s, drop = FALSE], V$id_hecho[s])
  partes[[paste0("s", k)]] <- Y[sin_reg, s, drop = FALSE]
  partes[[paste0("u", k)]] <- Y[sin_reg, s & una, drop = FALSE] }
O <- lapply(partes, function(P) !is.na(P)); X0 <- lapply(partes, c04_z0)
ut11 <- upper.tri(diag(11))
# atributos alineados con las columnas unidas (2024 y luego 2025: V ya está ordenada por año)
ordv <- c(which(V$anio == 2024), which(V$anio == 2025)); stopifnot(identical(ordv, seq_len(nrow(V))))
atr <- list(hecho = V$id_hecho, region = V$region, rol = V$rol, sector = V$sector)
eq_de <- function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] }
eqs <- lapply(atr, eq_de)
reg_s <- V$region; reg_u <- V$region[una]; eq_s <- list(region = eq_de(reg_s)); eq_u <- list(region = eq_de(reg_u))
en_region <- matrix(0, 11, nrow(V), dimnames = list(rownames(Y), NULL))
for (m in names(SEDE_REGION)) en_region[m, ] <- V$region == SEDE_REGION[[m]]
nac <- tipo != "regional con sede"; dist <- V$dist_bogota_km

estad_todo <- function(X) {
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
obs <- estad_todo(X0)
# control: la homofilia rápida es la de c04_homof
stopifnot(isTRUE(all.equal(unname(obs$esc[paste0("hom_", names(atr))]), unname(c04_homof(cbind(X0$v1, X0$v2), atr)))))
cat("Observado (", mascara, "):\n"); print(round(obs$esc, 4))

for (ci in c0 - 1 + seq_len(ncad)) {
  t0 <- Sys.time(); semilla <- SEMILLA_BASE + 1000 * ci; set.seed(semilla)
  X <- X0
  for (s in seq_len(QUEMADO)) for (p in names(X)) X[[p]] <- c04_paso(X[[p]], O[[p]])
  esc <- matrix(NA_real_, Bc, length(obs$esc), dimnames = list(NULL, names(obs$esc)))
  coc <- array(NA_integer_, c(55, 6, Bc), dimnames = list(NULL, colnames(obs$coc), NULL))
  for (b in seq_len(Bc)) {
    for (s in seq_len(ENTRE)) for (p in names(X)) X[[p]] <- c04_paso(X[[p]], O[[p]])
    r <- estad_todo(X); esc[b, ] <- r$esc; coc[, , b] <- r$coc
    if (b %% 1000 == 0) cat(format(Sys.time(), "%H:%M:%S"), "cadena", ci, "replica", b, "\n")
  }
  ok <- all(vapply(names(X), function(p) all(rowSums(X[[p]]) == rowSums(X0[[p]])) && all(colSums(X[[p]]) == colSums(X0[[p]])) &&
                     all(X[[p]][!O[[p]]] == 0), TRUE))
  if (!ok) stop("la cadena cambió un margen o una celda sin observar")
  seg <- as.numeric(Sys.time() - t0, units = "secs")
  saveRDS(list(mascara = mascara, cadena = ci, semilla = semilla, B = Bc, quemado = QUEMADO, entre = ENTRE, obs = obs,
               esc = esc, coc = coc, margenes_ok = ok, segundos = seg),
          file.path(CACHE_F9, sprintf("nulo_%s_c%d.rds", mascara, ci)))
  cat("cadena", ci, "lista en", round(seg), "s; márgenes y máscara intactos:", ok, "\n")
}
