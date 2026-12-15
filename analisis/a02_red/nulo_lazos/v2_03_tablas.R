# V2, paso 3: tablas. Lee las réplicas de v2_02_cadena.R (curveball y lazos) y, como referencia, las de F9 (curveball, solo
# lectura). Las funciones de las sumas sobre pares, de la fila de cada contraste, del p de cada réplica y de Westfall y Young
# son copia de F9/02_familia_tabla.R (líneas 21-28, 58-70, 74-88); aquí se aplican a varios «nulos»:
#   F9          : las 20 000 redes de F9 (curveball, ocho subcadenas emparejadas por índice de réplica)
#   cb_emp      : curveball de V2, mismo diseño emparejado que F9, inicios dispersos
#   lz_emp      : cadena de lazos de V2, diseño emparejado
#   cb_der      : curveball de V2, nulo conjunto coherente: hecho, nueve medios y nueve medios con hechos de una víctima
#                 DERIVADOS de la misma red por víctima en cada réplica
#   lz_der      : lo mismo con la cadena de lazos
# Uso: Rscript v2_03_tablas.R     Salidas: tablas/v2_03_*.csv y la consola (salidas/v2_03_tablas.txt)
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a02_red", "nulo_lazos", "v2_comun.R"))
lee <- function(patron, dir) { a <- sort(list.files(dir, pattern = patron, full.names = TRUE)); stopifnot(length(a) >= 1); lapply(a, readRDS) }
arma <- function(R, derivado = FALSE) {
  obs <- R[[1]]$obs; Bc <- vapply(R, function(r) r$B, 0); B <- sum(Bc)
  esc <- do.call(rbind, lapply(R, `[[`, "esc")); coc <- array(unlist(lapply(R, `[[`, "coc")), c(55, 6, B))
  dimnames(coc) <- list(NULL, colnames(obs$coc), NULL); oesc <- obs$esc; ococ <- obs$coc
  if (derivado) {                                                  # se cambian las del hecho y las de nueve medios por las derivadas
    escd <- do.call(rbind, lapply(R, `[[`, "escd")); cocd <- array(unlist(lapply(R, `[[`, "cocd")), c(55, 3, B))
    for (k in grep("^h_", colnames(esc), value = TRUE)) esc[, k] <- escd[, paste0("d_", k)]
    esc[, "hom_region_sin_reg"] <- escd[, "d_hom_region_sin_reg"]; esc[, "hom_region_una"] <- escd[, "d_hom_region_una"]
    coc[, "h", ] <- cocd[, 1, ]; coc[, "h1", ] <- cocd[, 2, ]; coc[, "h2", ] <- cocd[, 3, ]
  }
  list(obs = list(esc = oesc, coc = ococ), esc = esc, coc = coc, B = B, cad = rep(seq_along(R), Bc), nc = length(R),
       semillas = vapply(R, `[[`, 0, "semilla"), ok = all(vapply(R, `[[`, TRUE, "margenes_ok")))
}
NUL <- list(F9 = arma(lee("^nulo_simetrica_c[0-9]+\\.rds$", CACHE_F9)))
for (m in c("curveball", "lazos")) { R <- lee(sprintf("^v2_%s_c[0-9]+\\.rds$", m), file.path(CACHE_NULO))
  k <- if (m == "curveball") "cb" else "lz"; NUL[[paste0(k, "_emp")]] <- arma(R); NUL[[paste0(k, "_der")]] <- arma(R, TRUE) }
for (n in names(NUL)) cat(n, ": réplicas", NUL[[n]]$B, ", cadenas", NUL[[n]]$nc, ", márgenes intactos:", NUL[[n]]$ok, "\n")
stopifnot(isTRUE(all.equal(NUL$F9$obs$esc, NUL$cb_emp$obs$esc)))

# ---------------------------------------------------------------- copia de F9/02_familia_tabla.R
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
defs_all <- c(fam, extra)
familias <- list(F24 = names(fam)[names(fam) != "cercania"], F25 = names(fam),
                 F25G = c(setdiff(names(fam), c("pares_v", "pares_h", "pares_anio_v1", "pares_anio_v2", "pares_anio_h1", "pares_anio_h2")),
                          "g2_v", "g2_h", "g2_v1", "g2_v2", "g2_h1", "g2_h2"))
# bloques por matriz simulada en el diseño emparejado (para las familias restringidas a una misma matriz)
bloque <- function(id) { cl <- defs_all[[id]][1]
  if (grepl(":h", cl) || grepl("^h_", cl)) "hecho" else if (id == "hom_region_sin_reg") "nueve" else if (id == "hom_region_una") "nueve_una" else "victima" }

analiza <- function(N) {
  obs <- N$obs; esc <- N$esc; coc <- N$coc; B <- N$B; cad <- N$cad; nc <- N$nc
  sumas <- function(k) {
    S <- coc[, k, ]; o <- obs$coc[, k]; mu <- rowMeans(S); sdv <- apply(S, 1, sd); ok <- sdv > 0
    z2 <- function(x) sum(((x - mu) / sdv)[ok]^2)
    g2 <- function(x) { e <- mu[ok]; x <- x[ok]; 2 * sum(ifelse(x > 0, x * log(x / e), 0) - (x - e)) }
    z2_5 <- function(x) sum(((x - mu) / sdv)[ok & mu >= 5]^2)
    list(z2 = c(obs = z2(o), sim = apply(S, 2, z2)), g2 = c(obs = g2(o), sim = apply(S, 2, g2)), z25 = c(obs = z2_5(o), sim = apply(S, 2, z2_5)))
  }
  SU <- lapply(setNames(colnames(obs$coc), colnames(obs$coc)), sumas)
  toma <- function(cl) {
    if (grepl(":", cl)) { p <- strsplit(cl, ":")[[1]]; x <- SU[[p[2]]][[p[1]]]; list(obs = unname(x[1]), sim = unname(x[-1])) }
    else list(obs = unname(obs$esc[[cl]]), sim = esc[, cl])
  }
  rhat <- function(x, g) { m <- tapply(x, g, mean); v <- tapply(x, g, var); n <- min(table(g)); W <- mean(v); Bv <- n * var(m)
    if (W == 0) return(NA_real_); sqrt(((n - 1) / n * W + Bv / n) / W) }
  lotes <- function(x, L = 20) { n <- length(x) %/% L; colMeans(matrix(x[seq_len(n * L)], n)) }   # medias de 20 lotes seguidos
  fila <- function(id, def) {
    t <- toma(def[1]); s <- t$sim; o <- t$obs; p <- p_mc(s, o)
    pc <- vapply(seq_len(nc), function(k) p_mc(s[cad == k], o), 0)
    ge <- as.numeric(s >= o); le <- as.numeric(s <= o)
    ee_cola <- function(ind) sd(lotes(ind)) / sqrt(20)                 # error de Monte Carlo de la proporción en la cola, por lotes
    cola <- if (mean(ge) <= mean(le)) ge else le
    ess <- if (sd(s) > 0) var(s) / (sd(lotes(s)) / sqrt(20))^2 else NA_real_
    q <- quantile(s, c(0.001, 0.005, 0.025, 0.975, 0.995, 0.999), names = FALSE)
    data.frame(id = id, contraste = def[2], observado = o, nulo_media = mean(s), ee_media = sd(lotes(s)) / sqrt(20), nulo_de = sd(s),
               z = (o - mean(s)) / sd(s), n_mayor_igual = sum(ge), n_menor_igual = sum(le), B = length(s), p = p,
               p_min_cadenas = min(pc), p_max_cadenas = max(pc), ee_p_lotes = 2 * ee_cola(cola), ess = ess,
               cota95_p_si_cero = if (min(sum(ge), sum(le)) == 0 && is.finite(ess)) min(1, 2 * 3 / ess) else NA_real_,
               q001 = q[1], q005 = q[2], q025 = q[3], q975 = q[4], q995 = q[5], q999 = q[6],
               rhat = rhat(s, cad), stringsAsFactors = FALSE)
  }
  T_all <- do.call(rbind, Map(fila, names(defs_all), defs_all))
  p_rep <- function(def) { s <- toma(def[1])$sim; n <- length(s)
    ge <- n - rank(s, ties.method = "min") + 1; le <- rank(s, ties.method = "max"); pmin(1, 2 * pmin(ge, le) / n) }
  westfall_young <- function(ids) {
    P <- vapply(defs_all[ids], p_rep, numeric(B)); po <- T_all$p[match(ids, T_all$id)]
    o <- order(po); Pq <- P[, o, drop = FALSE]
    q <- if (length(ids) == 1) Pq else t(apply(Pq, 1, function(r) rev(cummin(rev(r)))))
    adj <- vapply(seq_along(o), function(k) (1 + sum(q[, k] <= po[o][k] + 1e-12)) / (B + 1), 0)
    adj <- cummax(pmax(adj, po[o])); out <- numeric(length(ids)); out[o] <- pmin(1, adj)
    nrech <- rowSums(P <= 0.05); obs_rech <- sum(po <= 0.05)
    list(adj = out, global_obs = obs_rech, global_p = (1 + sum(nrech >= obs_rech)) / (B + 1), global_media = mean(nrech), global_de = sd(nrech),
         global_q95 = unname(quantile(nrech, .95)), global_q99 = unname(quantile(nrech, .99)), global_max = max(nrech),
         cor_media = { C <- suppressWarnings(cor(P)); mean(C[upper.tri(C)], na.rm = TRUE) })
  }
  res <- list(); glob <- list()
  for (f in names(familias)) {
    ids <- familias[[f]]; m <- length(ids); p <- T_all$p[match(ids, T_all$id)]; wy <- westfall_young(ids)
    # bloques por matriz: Westfall y Young dentro de cada bloque al nivel 0,05 * m_b / m (Bonferroni entre bloques)
    bl <- vapply(ids, bloque, ""); wyb <- numeric(m); umb <- numeric(m)
    for (b in unique(bl)) { j <- which(bl == b); wyb[j] <- westfall_young(ids[j])$adj; umb[j] <- 0.05 * length(j) / m }
    res[[f]] <- data.frame(familia = f, id = ids, bloque = bl, m = m, p = p, p_bonferroni = pmin(1, m * p), p_holm = p.adjust(p, "holm"),
                           p_westfall_young = wy$adj, p_wy_bloque = wyb, umbral_bloque = umb,
                           pasa_bonferroni = m * p <= 0.05, pasa_holm = p.adjust(p, "holm") <= 0.05, pasa_wy = wy$adj <= 0.05,
                           pasa_wy_bloques = wyb <= umb, stringsAsFactors = FALSE)
    glob[[f]] <- data.frame(familia = f, m = m, rechazos_05 = wy$global_obs, nulo_media = wy$global_media, nulo_de = wy$global_de,
                            nulo_q95 = wy$global_q95, nulo_q99 = wy$global_q99, nulo_max = wy$global_max, p_global = wy$global_p,
                            cor_media_p_replica = wy$cor_media, pasan_bonferroni = sum(res[[f]]$pasa_bonferroni), pasan_holm = sum(res[[f]]$pasa_holm),
                            pasan_wy = sum(res[[f]]$pasa_wy), pasan_wy_bloques = sum(res[[f]]$pasa_wy_bloques))
  }
  # prueba global dentro de la matriz por víctima sola (la única matriz con varios estadísticos de F24 en una red)
  idv <- familias$F24[vapply(familias$F24, bloque, "") == "victima"]; wv <- westfall_young(idv)
  glob[["F24_solo_victima"]] <- data.frame(familia = "F24, solo la matriz por víctima", m = length(idv), rechazos_05 = wv$global_obs, nulo_media = wv$global_media,
                            nulo_de = wv$global_de, nulo_q95 = wv$global_q95, nulo_q99 = wv$global_q99, nulo_max = wv$global_max, p_global = wv$global_p,
                            cor_media_p_replica = wv$cor_media, pasan_bonferroni = NA, pasan_holm = NA, pasan_wy = sum(wv$adj <= 0.05), pasan_wy_bloques = NA)
  list(T = T_all, RES = do.call(rbind, res), GLOB = do.call(rbind, glob))
}
A <- lapply(NUL, analiza)
for (n in names(A)) { A[[n]]$T$nulo <- n; A[[n]]$RES$nulo <- n; A[[n]]$GLOB$nulo <- n }
TT <- do.call(rbind, lapply(A, `[[`, "T")); RR <- do.call(rbind, lapply(A, `[[`, "RES")); GG <- do.call(rbind, lapply(A, `[[`, "GLOB"))
write.csv(TT, file.path(V2, "tablas", "v2_03_contrastes.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(RR, file.path(V2, "tablas", "v2_03_correcciones.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(GG, file.path(V2, "tablas", "v2_03_global.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ---------------------------------------------------------------- control: con las redes de F9 se reproduce F9
f9 <- read.csv(file.path(DIR_RE, "tablas", "familia_simetrica_correcciones.csv"))
x <- merge(f9, A$F9$RES, by = c("familia", "id"))
cat("control F9: máx. diferencia en p, Holm y Westfall y Young:", max(abs(x$p.x - x$p.y)), max(abs(x$p_holm.x - x$p_holm.y)),
    max(abs(x$p_westfall_young.x - x$p_westfall_young.y)), "\n")

# ---------------------------------------------------------------- comparación de muestreadores (marginales)
cmp_mu <- function(a, b) {
  ta <- A[[a]]$T; tb <- A[[b]]$T; stopifnot(identical(ta$id, tb$id))
  data.frame(id = ta$id, observado = ta$observado, media_a = ta$nulo_media, media_b = tb$nulo_media,
             dif_en_ee = (ta$nulo_media - tb$nulo_media) / sqrt(ta$ee_media^2 + tb$ee_media^2), de_a = ta$nulo_de, de_b = tb$nulo_de,
             p_a = ta$p, ee_p_a = ta$ee_p_lotes, p_b = tb$p, ee_p_b = tb$ee_p_lotes, dif_p_en_ee = (ta$p - tb$p) / sqrt(ta$ee_p_lotes^2 + tb$ee_p_lotes^2),
             q001_a = ta$q001, q001_b = tb$q001, q999_a = ta$q999, q999_b = tb$q999, rhat_a = ta$rhat, rhat_b = tb$rhat)
}
C1 <- cmp_mu("lz_emp", "cb_emp"); C2 <- cmp_mu("cb_emp", "F9"); C3 <- cmp_mu("lz_der", "cb_der")
write.csv(C1, file.path(V2, "tablas", "v2_03_lazos_frente_curveball.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(C2, file.path(V2, "tablas", "v2_03_curveball_v2_frente_F9.csv"), row.names = FALSE, fileEncoding = "UTF-8")
# excedencias en las colas: proporción de réplicas de los lazos más allá de los cuantiles 0,5 %, 0,1 %, 99,5 % y 99,9 % del curveball
colas <- do.call(rbind, lapply(names(defs_all), function(id) {
  sim_de <- function(n) { N <- NUL[[n]]; cl <- defs_all[[id]][1]; if (grepl(":", cl)) NULL else N$esc[, cl] }
  a <- sim_de("lz_emp"); b <- sim_de("cb_emp"); if (is.null(a)) return(NULL)
  qb <- quantile(b, c(0.001, 0.005, 0.995, 0.999), names = FALSE)
  data.frame(id = id, lazos_bajo_q001_cb = mean(a <= qb[1]), lazos_bajo_q005_cb = mean(a <= qb[2]), lazos_sobre_q995_cb = mean(a >= qb[3]),
             lazos_sobre_q999_cb = mean(a >= qb[4]), curveball_bajo_q005 = mean(b <= qb[2]), curveball_sobre_q995 = mean(b >= qb[3]))
}))
write.csv(colas, file.path(V2, "tablas", "v2_03_colas.csv"), row.names = FALSE, fileEncoding = "UTF-8")

op <- options(width = 250, digits = 4)
cat("\n== lazos frente a curveball (diseño emparejado), F25 y extras\n"); print(C1, row.names = FALSE)
cat("\n== curveball de V2 (inicios dispersos) frente a F9\n"); print(C2[, c("id", "media_a", "media_b", "dif_en_ee", "p_a", "p_b", "dif_p_en_ee", "rhat_a")], row.names = FALSE)
cat("\n== colas\n"); print(colas, row.names = FALSE)
cat("\n== contrastes por nulo (p, ee, rhat)\n")
print(reshape(TT[, c("id", "nulo", "p")], idvar = "id", timevar = "nulo", direction = "wide"), row.names = FALSE)
cat("\n== z por nulo\n"); print(reshape(TT[, c("id", "nulo", "z")], idvar = "id", timevar = "nulo", direction = "wide"), row.names = FALSE)
cat("\n== R-hat (inicios dispersos) por nulo\n"); print(reshape(TT[, c("id", "nulo", "rhat")], idvar = "id", timevar = "nulo", direction = "wide"), row.names = FALSE)
cat("\n== correcciones: quiénes pasan\n")
for (f in names(familias)) { cat("\n--", f, "\n"); r <- RR[RR$familia == f, ]
  print(reshape(r[, c("id", "nulo", "p_westfall_young")], idvar = "id", timevar = "nulo", direction = "wide"), row.names = FALSE)
  print(aggregate(cbind(pasa_bonferroni, pasa_holm, pasa_wy, pasa_wy_bloques) ~ nulo, data = r, FUN = sum)) }
cat("\n== prueba global\n"); print(GG, row.names = FALSE)
cat("FIN\n")
