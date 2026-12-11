# Reanálisis, paso 02: la familia de contrastes desde las réplicas de 01_nulo_familia.R (todas las estadísticas sobre las mismas
# redes). Para cada contraste: observado, media y desviación del nulo, z, p bilateral de Monte Carlo (p_mc del proyecto),
# p de cada cadena, error de Monte Carlo (desviación de los p de las cadenas sobre la raíz del número de cadenas, y el
# binomial), R-hat entre cadenas y autocorrelación de retardo 1. Correcciones: Bonferroni, Holm y Westfall y Young por
# mínimo p con pasos descendentes (Westfall y Young, 1993, algoritmo 2.8), y la prueba global del número de rechazos.
# Familias declaradas por escrito antes de correr: Fam24 (la de c04_mult), Fam25 (Fam24 más la cercanía regional) y Fam25G
# (Fam25 con las seis sumas de z² cambiadas por la desviación G² de Poisson por par).
# Uso: Rscript 02_familia_tabla.R <simetrica|actual>
# Salida: tablas/familia_<mascara>.csv, tablas/familia_<mascara>_resumen.csv, salidas/02_familia_<mascara>.txt
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
a <- commandArgs(TRUE); mascara <- if (length(a)) a[1] else "simetrica"
arch <- sort(list.files(file.path(DIR_RE, "cache"), pattern = paste0("^nulo_", mascara, "_c[0-9]+\\.rds$"), full.names = TRUE))
R <- lapply(arch, readRDS); nc <- length(R); stopifnot(nc >= 1)
obs <- R[[1]]$obs; Bc <- vapply(R, function(r) r$B, 0); B <- sum(Bc); cad <- rep(seq_len(nc), Bc)
esc <- do.call(rbind, lapply(R, `[[`, "esc")); coc <- array(unlist(lapply(R, `[[`, "coc")), c(55, 6, B))
dimnames(coc) <- list(NULL, colnames(obs$coc), NULL)
cat("máscara", mascara, ": cadenas", nc, ", réplicas", B, ", semillas", paste(vapply(R, `[[`, 0, "semilla"), collapse = " "),
    ", márgenes intactos en todas:", all(vapply(R, `[[`, TRUE, "margenes_ok")), "\n")

# ---------------------------------------------------------------- las sumas sobre los 55 pares (z², G², z² con esperado >= 5)
sumas <- function(k) {
  S <- coc[, k, ]; o <- obs$coc[, k]; mu <- rowMeans(S); sdv <- apply(S, 1, sd); ok <- sdv > 0
  z2 <- function(x) sum(((x - mu) / sdv)[ok]^2)
  g2 <- function(x) { e <- mu[ok]; x <- x[ok]; 2 * sum(ifelse(x > 0, x * log(x / e), 0) - (x - e)) }
  z2_5 <- function(x) sum(((x - mu) / sdv)[ok & mu >= 5]^2)
  list(z2 = c(obs = z2(o), sim = apply(S, 2, z2)), g2 = c(obs = g2(o), sim = apply(S, 2, g2)),
       z25 = c(obs = z2_5(o), sim = apply(S, 2, z2_5)), n_pares = sum(ok), n_e5 = sum(ok & mu >= 5), n_e1 = sum(ok & mu < 1))
}
SU <- lapply(setNames(colnames(obs$coc), colnames(obs$coc)), sumas)

# ---------------------------------------------------------------- la tabla de contrastes
fam <- list(
  nodf_v = c("v_nodf", "NODF total, víctima como nodo"), nodf_col_v = c("v_nodf_col", "NODF entre víctimas"),
  nodf_fil_v = c("v_nodf_fil", "NODF entre medios"), asort_v = c("v_asort", "Asortatividad de grado, víctima"),
  c4_v = c("v_c4", "Ciclos de cuatro, víctima"), alt_v = c("v_solo_alt", "Víctimas con nota solo en alternativos"),
  jac_v = c("v_jac_com_alt", "Jaccard de capas comercial y alternativa"), pares_v = c("z2:v", "Suma de z² de pares de medios, víctima"),
  nodf_h = c("h_nodf", "NODF total, hecho como nodo"), asort_h = c("h_asort", "Asortatividad de grado, hecho"),
  c4_h = c("h_c4", "Ciclos de cuatro, hecho"), alt_h = c("h_solo_alt", "Hechos con nota solo en alternativos"),
  pares_h = c("z2:h", "Suma de z² de pares de medios, hecho"),
  pares_anio_v1 = c("z2:v1", "Suma de z² de pares, víctima, 2024"), pares_anio_v2 = c("z2:v2", "Suma de z² de pares, víctima, 2025"),
  pares_anio_h1 = c("z2:h1", "Suma de z² de pares, hecho, 2024"), pares_anio_h2 = c("z2:h2", "Suma de z² de pares, hecho, 2025"),
  hom_hecho = c("hom_hecho", "Homofilia por hecho"), hom_region = c("hom_region", "Homofilia por región"),
  hom_rol = c("hom_rol", "Homofilia por rol"), hom_sector = c("hom_sector", "Homofilia por sector"),
  hom_region_sin_reg = c("hom_region_sin_reg", "Homofilia por región sin regionales con sede"),
  hom_region_una = c("hom_region_una", "Homofilia por región sin regionales, hechos de una víctima"),
  modularidad = c("Qmax", "Modularidad de Barber (Louvain, mejor de cinco)"),
  cercania = c("cercania", "Cercanía regional (aristas de los dos regionales hacia su región)"))
extra <- list(modularidad_semilla1 = c("Q1", "Modularidad de Barber (Louvain, semilla 1)"),
              nac_dist = c("nac_dist", "Distancia media a Bogotá de las aristas de los nueve nacionales"),
              g2_v = c("g2:v", "G² de pares, víctima"), g2_h = c("g2:h", "G² de pares, hecho"), g2_v1 = c("g2:v1", "G² de pares, víctima, 2024"),
              g2_v2 = c("g2:v2", "G² de pares, víctima, 2025"), g2_h1 = c("g2:h1", "G² de pares, hecho, 2024"), g2_h2 = c("g2:h2", "G² de pares, hecho, 2025"),
              z25_v = c("z25:v", "Suma de z², pares con media nula de 5 o más, víctima"), z25_h = c("z25:h", "Suma de z², pares con media nula de 5 o más, hecho"),
              solo_com_v = c("v_solo_com", "Víctimas con nota solo en comerciales"), solo_reg_v = c("v_solo_reg", "Víctimas con nota solo en regionales"))
toma <- function(cl) {
  if (grepl(":", cl)) { p <- strsplit(cl, ":")[[1]]; x <- SU[[p[2]]][[p[1]]]; list(obs = unname(x[1]), sim = unname(x[-1])) }
  else list(obs = unname(obs$esc[[cl]]), sim = esc[, cl])
}
rhat <- function(x, g) { m <- tapply(x, g, mean); v <- tapply(x, g, var); n <- min(table(g)); W <- mean(v); Bv <- n * var(m)
  if (W == 0) return(NA_real_); sqrt(((n - 1) / n * W + Bv / n) / W) }
fila <- function(id, def) {
  t <- toma(def[1]); s <- t$sim; o <- t$obs
  pc <- vapply(seq_len(nc), function(k) p_mc(s[cad == k], o), 0)
  p <- p_mc(s, o)
  data.frame(id = id, contraste = def[2], observado = o, nulo_media = mean(s), nulo_de = sd(s), z = (o - mean(s)) / sd(s),
             n_mayor_igual = sum(s >= o), n_menor_igual = sum(s <= o), B = length(s), p = p,
             p_min_cadenas = min(pc), p_max_cadenas = max(pc), ee_mc_cadenas = if (nc > 1) sd(pc) / sqrt(nc) else NA_real_,
             ee_mc_binomial = 2 * sqrt(max(min(p / 2, 0.5), 1 / (B + 1)) * (1 - min(p / 2, 0.5)) / B),
             rhat = rhat(s, cad), acf1 = mean(vapply(seq_len(nc), function(k) { x <- s[cad == k]; if (sd(x) == 0) NA_real_ else acf(x, 1, plot = FALSE)$acf[2] }, 0), na.rm = TRUE),
             stringsAsFactors = FALSE)
}
T1 <- do.call(rbind, Map(fila, names(fam), fam)); T2 <- do.call(rbind, Map(fila, names(extra), extra))

# ---------------------------------------------------------------- p de cada réplica (para Westfall y Young y la prueba global)
p_rep <- function(def) { s <- toma(def[1])$sim; n <- length(s)
  ge <- n - rank(s, ties.method = "min") + 1; le <- rank(s, ties.method = "max")   # cuántas réplicas >= y <= cada una (incluida)
  pmin(1, 2 * pmin(ge, le) / n) }
westfall_young <- function(ids, defs) {
  P <- vapply(defs, p_rep, numeric(B)); po <- T_all$p[match(ids, T_all$id)]
  o <- order(po); Pq <- P[, o, drop = FALSE]
  q <- t(apply(Pq, 1, function(r) rev(cummin(rev(r)))))           # mínimo sucesivo desde el final
  if (length(ids) == 1) q <- t(q)
  adj <- vapply(seq_along(o), function(k) (1 + sum(q[, k] <= po[o][k] + 1e-12)) / (B + 1), 0)
  adj <- cummax(pmax(adj, po[o]))   # nunca por debajo del p sin ajustar (las réplicas no tienen el +1 del observado)
  out <- numeric(length(ids)); out[o] <- pmin(1, adj)
  nrech <- rowSums(P <= 0.05); obs_rech <- sum(po <= 0.05)
  list(adj = out, global_obs = obs_rech, global_p = (1 + sum(nrech >= obs_rech)) / (B + 1), global_media = mean(nrech),
       global_q95 = unname(quantile(nrech, .95)), global_max = max(nrech))
}
T_all <- rbind(T1, T2)
familias <- list(Fam24 = names(fam)[names(fam) != "cercania"], Fam25 = names(fam),
                 Fam25G = c(setdiff(names(fam), c("pares_v", "pares_h", "pares_anio_v1", "pares_anio_v2", "pares_anio_h1", "pares_anio_h2")),
                          "g2_v", "g2_h", "g2_v1", "g2_v2", "g2_h1", "g2_h2"))
defs_all <- c(fam, extra)
res <- list(); glob <- list()
for (f in names(familias)) {
  ids <- familias[[f]]; m <- length(ids); p <- T_all$p[match(ids, T_all$id)]
  wy <- westfall_young(ids, defs_all[ids])
  res[[f]] <- data.frame(familia = f, id = ids, m = m, p = p, p_bonferroni = pmin(1, m * p), p_holm = p.adjust(p, "holm"),
                         p_westfall_young = wy$adj, pasa_bonferroni = m * p <= 0.05, pasa_holm = p.adjust(p, "holm") <= 0.05,
                         pasa_wy = wy$adj <= 0.05, stringsAsFactors = FALSE)
  glob[[f]] <- data.frame(familia = f, m = m, umbral_bonferroni = 0.05 / m, p_min_alcanzable = 2 / (B + 1), rechazos_05 = wy$global_obs,
                          esperados_05_nulo_mc = wy$global_media, q95_rechazos_nulo = wy$global_q95, max_rechazos_nulo = wy$global_max,
                          p_global_rechazos = wy$global_p, pasan_bonferroni = sum(res[[f]]$pasa_bonferroni), pasan_holm = sum(res[[f]]$pasa_holm),
                          pasan_wy = sum(res[[f]]$pasa_wy))
}
RES <- do.call(rbind, res); GLOB <- do.call(rbind, glob)
pares_info <- do.call(rbind, lapply(names(SU), function(k) data.frame(red = k, pares_con_varianza = SU[[k]]$n_pares, pares_media_5_o_mas = SU[[k]]$n_e5, pares_media_menor_1 = SU[[k]]$n_e1)))
dir.create(file.path(DIR_RE, "tablas"), showWarnings = FALSE)
write.csv(T_all, file.path(DIR_RE, "tablas", sprintf("familia_%s_contrastes.csv", mascara)), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(RES, file.path(DIR_RE, "tablas", sprintf("familia_%s_correcciones.csv", mascara)), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(GLOB, file.path(DIR_RE, "tablas", sprintf("familia_%s_global.csv", mascara)), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(pares_info, file.path(DIR_RE, "tablas", sprintf("familia_%s_pares_info.csv", mascara)), row.names = FALSE, fileEncoding = "UTF-8")
op <- options(width = 250, digits = 4)
print(T_all[, c("id", "observado", "nulo_media", "nulo_de", "z", "n_mayor_igual", "n_menor_igual", "p", "p_min_cadenas", "p_max_cadenas", "ee_mc_cadenas", "rhat", "acf1")], row.names = FALSE)
for (f in names(familias)) { cat("\n==", f, "\n"); print(res[[f]][, -1], row.names = FALSE) }
cat("\n"); print(GLOB, row.names = FALSE); cat("\n"); print(pares_info, row.names = FALSE)
