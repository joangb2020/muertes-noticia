# Reanálisis, paso 03: la cercanía regional con su unidad y su especificación.
# (1) Unidad: aristas (celdas con nota de El Heraldo y Vanguardia) y víctimas distintas, con las dos máscaras.
# (2) Modelo: logit condicional por víctima (se condiciona en el número de notas de cada víctima entre sus celdas
#     observadas, lo que elimina el efecto de víctima), con efectos fijos de medio:
#       P(Y_i = y_i | sum_j y_ij = k_i) = exp(sum_j y_ij eta_ij) / e_{k_i}(exp(eta_i1), ..., exp(eta_in_i)),
#       eta_ij = beta * r_ij + gamma_j,   r_ij = 1 si j es un diario regional con sede y la víctima i es de su región.
#     e_k es el polinomio simétrico elemental de grado k sobre las celdas observadas de la víctima. Es la verosimilitud
#     condicional exacta (la de survival::clogit con method = "exact"); aquí se programa con la recursión de los polinomios
#     simétricos para poder remuestrear; el ajuste principal se compara con survival::clogit exacto.
# (3) Sensibilidad: por año; efectos de medio por año (lo que fija el nulo); dejando fuera cada medio; tres definiciones de
#     región (región de Indepaz, departamento de la sede, 250 km de la ciudad sede); un término por diario; máscara
#     simétrica de El Heraldo (principal) y actual.
# (4) Intervalos: Wald de la verosimilitud condicional exacta, y percentiles de remuestreo por hechos (cada copia de un hecho
#     es un estrato propio; 1 000 réplicas en la especificación principal y 100 en las de sensibilidad, semilla 20261212)
#     y por víctimas como comparación (200 y 100).
# Solo agregados. Uso: Rscript 03_cercania.R   Salida: tablas/03_cercania_*.csv, salidas/03_cercania.txt
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))
suppressMessages(library(survival))
d <- carga_nucleo(); V <- d$V; Yact <- d$Y; Ysim <- mascara_simetrica(Yact, V)
SEDE_DEP <- c(heraldo = "Atlántico", vanguardia = "Santander")
SEDE_COORD <- list(heraldo = c(lat = 10.9639, lon = -74.7964), vanguardia = c(lat = 7.1193, lon = -73.1227))   # Barranquilla, Bucaramanga
hav <- function(lat1, lon1, lat2, lon2) { r <- pi / 180; a <- sin((lat2 - lat1) * r / 2)^2 + cos(lat1 * r) * cos(lat2 * r) * sin((lon2 - lon1) * r / 2)^2; 2 * 6371 * asin(sqrt(a)) }
V$lat <- as.numeric(V$lat); V$lon <- as.numeric(V$lon)
cat("víctimas sin coordenadas:", sum(is.na(V$lat) | is.na(V$lon)), "\n")
R_def <- list(
  region = sapply(MEDIOS11, function(m) if (m %in% names(SEDE_REGION)) V$region == SEDE_REGION[[m]] else rep(FALSE, nrow(V))),
  departamento = sapply(MEDIOS11, function(m) if (m %in% names(SEDE_DEP)) V$departamento == SEDE_DEP[[m]] else rep(FALSE, nrow(V))),
  km250 = sapply(MEDIOS11, function(m) if (m %in% names(SEDE_COORD)) hav(V$lat, V$lon, SEDE_COORD[[m]][["lat"]], SEDE_COORD[[m]][["lon"]]) <= 250 else rep(FALSE, nrow(V))))
for (k in names(R_def)) { R_def[[k]][is.na(R_def[[k]])] <- FALSE; storage.mode(R_def[[k]]) <- "double" }
cat("celdas r = 1 por definición (de 418 x 2):", vapply(R_def, function(R) sum(R[, c("heraldo", "vanguardia")]), 0), "\n")

# ---------------------------------------------------------------- (1) unidad: aristas y víctimas
unidad <- function(Y, nombre) {
  y <- t(Y); u <- !is.na(y) & y == 1; reg <- R_def$region == 1
  h <- u[, "heraldo"]; v <- u[, "vanguardia"]
  data.frame(mascara = nombre, aristas_heraldo = sum(h), aristas_vanguardia = sum(v), aristas_total = sum(h) + sum(v),
             aristas_en_su_region = sum(h & reg[, "heraldo"]) + sum(v & reg[, "vanguardia"]),
             pct_aristas_en_su_region = (sum(h & reg[, "heraldo"]) + sum(v & reg[, "vanguardia"])) / (sum(h) + sum(v)),
             victimas_con_nota_en_alguno = sum(h | v), victimas_con_nota_en_los_dos = sum(h & v),
             victimas_con_nota_de_su_regional = sum((h & reg[, "heraldo"]) | (v & reg[, "vanguardia"])),
             pct_victimas_con_nota_de_su_regional = sum((h & reg[, "heraldo"]) | (v & reg[, "vanguardia"])) / sum(h | v),
             victimas_caribe = sum(reg[, "heraldo"]), victimas_nororiente = sum(reg[, "vanguardia"]))
}
U <- rbind(unidad(Ysim, "simetrica"), unidad(Yact, "actual"))
print(t(U))

# ---------------------------------------------------------------- (2) logit condicional exacto, rápido
# Datos en arreglos víctima por medio: y (0/1), O (observada), R (término de cercanía, uno o varios).
prepara <- function(Y, R_list, anio_medio = FALSE, fuera = character(0), filas = rep(TRUE, nrow(V))) {
  y <- t(Y)[filas, , drop = FALSE]; O <- !is.na(y); y[!O] <- 0
  if (length(fuera)) O[, fuera] <- FALSE
  k <- rowSums(y * O); n <- rowSums(O); inf <- k > 0 & k < n
  med <- setdiff(MEDIOS11[colSums(O[inf, , drop = FALSE]) > 0], character(0))
  ref <- med[1]
  # efectos de medio (o de medio por año) como columnas de diseño por celda
  an <- V$anio[filas]
  X <- list()
  for (nm in names(R_list)) X[[nm]] <- R_list[[nm]][filas, , drop = FALSE]
  if (!anio_medio) { for (m in setdiff(med, ref)) { Z <- matrix(0, nrow(y), 11, dimnames = list(NULL, MEDIOS11)); Z[, m] <- 1; X[[paste0("g_", m)]] <- Z } }
  else for (a in sort(unique(an))) for (m in med) { if (a == min(an) && m == ref) next
    Z <- matrix(0, nrow(y), 11, dimnames = list(NULL, MEDIOS11)); Z[an == a, m] <- 1
    if (sum(Z[inf, ] * O[inf, ]) > 0) X[[paste0("g_", m, "_", a)]] <- Z }
  list(y = y[inf, , drop = FALSE], O = O[inf, , drop = FALSE], k = k[inf], X = lapply(X, function(Z) Z[inf, , drop = FALSE]),
       hecho = V$id_hecho[filas][inf], victima = V$id_victima[filas][inf])
}
loglik <- function(b, D, idx = seq_len(nrow(D$y))) {
  eta <- 0; for (p in seq_along(D$X)) eta <- eta + b[p] * D$X[[p]][idx, , drop = FALSE]
  y <- D$y[idx, , drop = FALSE]; O <- D$O[idx, , drop = FALSE]; k <- D$k[idx]
  W <- exp(eta) * O; K <- max(k); E <- matrix(0, nrow(W), K + 1); E[, 1] <- 1
  for (j in seq_len(ncol(W))) { w <- W[, j]; if (!any(w > 0)) next
    for (kk in min(j, K):1) E[, kk + 1] <- E[, kk + 1] + w * E[, kk] }
  sum(rowSums(y * eta * O)) - sum(log(E[cbind(seq_along(k), k + 1)]))
}
ajusta <- function(D, idx = seq_len(nrow(D$y)), inicio = NULL, hess = TRUE) {
  p <- length(D$X); b0 <- if (is.null(inicio)) rep(0, p) else inicio
  o <- optim(b0, function(b) -loglik(b, D, idx), method = "BFGS", control = list(maxit = 500, reltol = 1e-12))
  H <- if (hess) optimHess(o$par, function(b) -loglik(b, D, idx)) else NULL
  se <- if (hess) sqrt(diag(solve(H))) else rep(NA_real_, p)
  list(b = setNames(o$par, names(D$X)), se = setNames(se, names(D$X)), ll = -o$value, conv = o$convergence)
}
fila <- function(nombre, D, term = names(D$X)[1], boot = 0, semilla = 20261212, boot_v = min(boot, 200)) {
  f <- ajusta(D); b <- f$b[[term]]; se <- f$se[[term]]
  out <- data.frame(especificacion = nombre, termino = term, OR = exp(b), li_wald = exp(b - 1.96 * se), ls_wald = exp(b + 1.96 * se),
                    p_wald = 2 * pnorm(-abs(b / se)), victimas_informativas = nrow(D$y), celdas = sum(D$O), celdas_termino_1 = sum(D$X[[term]] * D$O),
                    unos_termino_1 = sum(D$X[[term]] * D$O * D$y), convergencia = f$conv, li_boot_hechos = NA_real_, ls_boot_hechos = NA_real_,
                    li_boot_victimas = NA_real_, ls_boot_victimas = NA_real_, R_boot = boot)
  if (boot > 0) {
    set.seed(semilla); hs <- unique(as.character(D$hecho)); fil_h <- split(seq_len(nrow(D$y)), as.character(D$hecho))
    # (corregido: los hechos se indexan por nombre, no por posición)
    bh <- replicate(boot, { s <- sample(hs, length(hs), TRUE); idx <- unlist(fil_h[s], use.names = FALSE)
      tryCatch(ajusta(D, idx, inicio = f$b, hess = FALSE)$b[[term]], error = function(e) NA_real_) })
    bv <- replicate(boot_v, { idx <- sample.int(nrow(D$y), nrow(D$y), TRUE); tryCatch(ajusta(D, idx, inicio = f$b, hess = FALSE)$b[[term]], error = function(e) NA_real_) })
    out$li_boot_hechos <- exp(quantile(bh, .025, na.rm = TRUE)); out$ls_boot_hechos <- exp(quantile(bh, .975, na.rm = TRUE))
    out$li_boot_victimas <- exp(quantile(bv, .025, na.rm = TRUE)); out$ls_boot_victimas <- exp(quantile(bv, .975, na.rm = TRUE))
    out$ee_boot_hechos <- sd(bh, na.rm = TRUE); out$ee_boot_victimas <- sd(bv, na.rm = TRUE)
  }
  out
}
res <- list()
for (msc in c("simetrica", "actual")) {
  Y <- if (msc == "simetrica") Ysim else Yact
  D <- prepara(Y, list(misma_region = R_def$region))
  res[[length(res) + 1]] <- cbind(mascara = msc, fila("principal: región, efectos de medio", D, boot = 1000))
  # control contra survival::clogit exacto
  dd <- data.frame(v = rep(seq_len(nrow(D$y)), 11), medio = rep(colnames(D$y), each = nrow(D$y)), y = c(D$y), o = c(D$O), r = c(D$X$misma_region))
  dd <- dd[dd$o, ]; ce <- clogit(y ~ r + factor(medio) + strata(v), data = dd, method = "exact")
  cat(msc, ": OR propio", round(exp(ajusta(D)$b[["misma_region"]]), 4), " OR clogit exacto", round(exp(coef(ce)[["r"]]), 4), "\n")
  res[[length(res) + 1]] <- cbind(mascara = msc, fila("efectos de medio por año", prepara(Y, list(misma_region = R_def$region), anio_medio = TRUE), boot = 100))
  for (a in c(2024, 2025)) res[[length(res) + 1]] <- cbind(mascara = msc, fila(paste("solo", a), prepara(Y, list(misma_region = R_def$region), filas = V$anio == a), boot = 100))
  res[[length(res) + 1]] <- cbind(mascara = msc, fila("departamento de la sede", prepara(Y, list(mismo_dep = R_def$departamento)), boot = 100))
  res[[length(res) + 1]] <- cbind(mascara = msc, fila("250 km de la ciudad sede", prepara(Y, list(km250 = R_def$km250)), boot = 100))
  Rh <- R_def$region; Rh[, "vanguardia"] <- 0; Rv <- R_def$region; Rv[, "heraldo"] <- 0
  Dd <- prepara(Y, list(region_heraldo = Rh, region_vanguardia = Rv))
  res[[length(res) + 1]] <- cbind(mascara = msc, fila("un término por diario", Dd, "region_heraldo", boot = 100))
  res[[length(res) + 1]] <- cbind(mascara = msc, fila("un término por diario", Dd, "region_vanguardia", boot = 100))
  for (m in MEDIOS11) res[[length(res) + 1]] <- cbind(mascara = msc, fila(paste("sin", m), prepara(Y, list(misma_region = R_def$region), fuera = m)))
}
T3 <- do.call(rbind, lapply(res, function(x) { for (c in c("ee_boot_hechos", "ee_boot_victimas")) if (!c %in% names(x)) x[[c]] <- NA_real_; x }))
write.csv(U, file.path(DIR_RE, "tablas", "03_cercania_unidad.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(T3, file.path(DIR_RE, "tablas", "03_cercania_modelos.csv"), row.names = FALSE, fileEncoding = "UTF-8")
op <- options(width = 250); print(format(T3, digits = 3), row.names = FALSE)
