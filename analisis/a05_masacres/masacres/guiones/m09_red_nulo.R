# m09_red_nulo.R: la red masacres por medios frente al nulo de márgenes fijos, espejo de F9 (01_nulo_familia y
# 02_familia_tabla). Curveball restringido a celdas observadas, una cadena por año (copia literal de c04_paso por comun.R de
# F9), calentamiento 3 000 pasos y 30 entre redes, cuatro cadenas de 5 000 (20 000 redes); todas las estadísticas sobre las
# mismas redes; al final de cada cadena se comprueba que márgenes por año y celdas sin observar quedaron intactos.
# Familia de contrastes declarada en AVANCE.md antes de correr (FM17):
#   NODF total, entre medios y entre masacres; asortatividad; ciclos de cuatro; masacres solo con alternativos; Jaccard de
#   capas comercial y alternativa; modularidad de Barber (Louvain, mejor de 5); homofilia de la co-cobertura por región,
#   por región sin los dos regionales, por departamento, por municipio (hechos encadenados), por número de víctimas (3, 4,
#   5 o más) y por municipio capital; cercanía regional (aristas de El Heraldo y Vanguardia hacia su región); suma de z² de
#   los 55 pares de medios frente al nulo; G² de Poisson de los pares.
# Uso: Rscript m09_red_nulo.R <n24|n4> <simetrica|actual> [B por cadena] [cadenas]
#   n24 = 2024 y 2025 (red principal, comparable con el núcleo); n4 = 2022 a 2025 (con la regla de catálogo de F8).
# Salidas: cache_LOCAL/nulo_<red>_<mascara>_c<k>.rds (solo agregados), tablas/m09_familia_<red>_<mascara>.csv,
#   salidas/m09_<red>_<mascara>.txt
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
F14 <- file.path(MN, "<carpeta_de_estudios>/masacres")
a <- commandArgs(TRUE)
red <- if (length(a) >= 1) a[1] else "n24"; mascara <- if (length(a) >= 2) a[2] else "simetrica"
Bc <- if (length(a) >= 3) as.integer(a[3]) else 5000; ncad <- if (length(a) >= 4) as.integer(a[4]) else 4
QUEMADO <- 3000; ENTRE <- 30; SEMILLA_BASE <- 20261411 + (if (mascara == "actual") 100000 else 0) + (if (red == "n4") 50000 else 0)
for (d in c("cache_LOCAL", "datos_LOCAL/salidas_LOCAL")) dir.create(file.path(F14, d), showWarnings = FALSE)
anios <- if (red == "n24") c(2024, 2025) else c(2022, 2023, 2024, 2025)

C <- read.csv(file.path(F14, "datos_LOCAL/base_celdas_masacres_LOCAL.csv"), stringsAsFactors = FALSE)
A <- read.csv(file.path(F14, "datos_LOCAL/masacres_atributos_LOCAL.csv"), stringsAsFactors = FALSE, encoding = "UTF-8")
A <- A[A$anio %in% anios, ]; A <- A[order(A$anio, A$id_masacre), ]
C <- C[C$anio %in% anios, ]
ycol <- if (mascara == "simetrica") "y_sim" else "y_act"
Y <- matrix(NA_real_, 11, nrow(A), dimnames = list(MEDIOS11, A$id_masacre))
ij <- cbind(match(C$medio, MEDIOS11), match(C$id_masacre, A$id_masacre)); stopifnot(!anyNA(ij))
Y[ij] <- C[[ycol]]
tipo <- unname(TIPO_MEDIO[MEDIOS11]); sin_reg <- tipo != "regional con sede"
partes <- list(); for (k in seq_along(anios)) { s <- A$anio == anios[k]
  partes[[paste0("m", k)]] <- Y[, s, drop = FALSE]; partes[[paste0("s", k)]] <- Y[sin_reg, s, drop = FALSE] }
O <- lapply(partes, function(P) !is.na(P)); X0 <- lapply(partes, c04_z0)
mk <- paste0("m", seq_along(anios)); sk <- paste0("s", seq_along(anios))
eq_de <- function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] }
A$cat_v <- ifelse(is.na(A$n_victimas), "sd", ifelse(A$n_victimas >= 5, "5+", as.character(A$n_victimas)))
A$mun_dep <- paste(A$mun_n, A$dep_n)
eqs <- list(region = eq_de(A$region), departamento = eq_de(A$dep_n), municipio = eq_de(A$mun_dep), victimas = eq_de(A$cat_v),
            capital = eq_de(A$capital_dep))
eq_s <- list(region = eq_de(A$region))
en_region <- matrix(0, 11, nrow(A), dimnames = list(MEDIOS11, NULL))
for (m in names(SEDE_REGION)) en_region[m, ] <- A$region == SEDE_REGION[[m]]
ut11 <- upper.tri(diag(11))

estad_todo <- function(X) {
  Xm <- do.call(cbind, X[mk]); Xs <- do.call(cbind, X[sk])
  e <- c04_estad(Xm, tipo); h <- homof_rapida(Xm, eqs); q <- barber_k(Xm, 5)
  C2 <- tcrossprod(Xm)
  c(e, setNames(h, paste0("hom_", names(h))), hom_region_sin_reg = unname(homof_rapida(Xs, eq_s)),
    Qmax = unname(q["Qmax"]), cercania = sum(Xm * en_region), coc = C2[ut11])
}
obs <- estad_todo(X0)
nesc <- length(obs) - 55
cat("Observado (", red, mascara, "): masacres", nrow(A), "celdas observadas", sum(!is.na(Y)), "unos", sum(Y == 1, na.rm = TRUE), "\n")
print(round(obs[seq_len(nesc)], 4))
for (ci in seq_len(ncad)) {
  f <- file.path(F14, "cache_LOCAL", sprintf("nulo_%s_%s_c%d.rds", red, mascara, ci))
  if (file.exists(f)) next
  t0 <- Sys.time(); semilla <- SEMILLA_BASE + 1000 * ci; set.seed(semilla); X <- X0
  for (s in seq_len(QUEMADO)) for (p in names(X)) X[[p]] <- c04_paso(X[[p]], O[[p]])
  R <- matrix(NA_real_, Bc, length(obs), dimnames = list(NULL, names(obs)))
  for (b in seq_len(Bc)) {
    for (s in seq_len(ENTRE)) for (p in names(X)) X[[p]] <- c04_paso(X[[p]], O[[p]])
    R[b, ] <- estad_todo(X)
    if (b %% 1000 == 0) cat(format(Sys.time(), "%H:%M:%S"), "cadena", ci, "réplica", b, "\n")
  }
  ok <- all(vapply(names(X), function(p) all(rowSums(X[[p]]) == rowSums(X0[[p]])) && all(colSums(X[[p]]) == colSums(X0[[p]])) &&
                     all(X[[p]][!O[[p]]] == 0), TRUE))
  if (!ok) stop("la cadena cambió un margen o una celda sin observar")
  saveRDS(list(red = red, mascara = mascara, cadena = ci, semilla = semilla, R = R, obs = obs, ok = ok,
               segundos = as.numeric(Sys.time() - t0, units = "secs")), f)
  cat("cadena", ci, "lista en", round(as.numeric(Sys.time() - t0, units = "secs")), "s; márgenes y máscara intactos:", ok, "\n")
}

# ---------------------------------------------------------------- tabla de la familia
L <- lapply(sort(list.files(file.path(F14, "cache_LOCAL"), sprintf("^nulo_%s_%s_c[0-9]+\\.rds$", red, mascara), full.names = TRUE)), readRDS)
R <- do.call(rbind, lapply(L, `[[`, "R")); cad <- rep(seq_along(L), vapply(L, function(x) nrow(x$R), 0L))
cc <- grep("^coc", colnames(R)); mu <- colMeans(R[, cc]); sdv <- apply(R[, cc], 2, sd)
z2 <- function(v) sum(((v - mu) / pmax(sdv, 1e-9))^2)
g2 <- function(v) { m <- pmax(mu, 1e-9); 2 * sum(ifelse(v > 0, v * log(v / m), 0) - (v - m)) }
extra <- function(M) cbind(sumz2 = apply(M[, cc, drop = FALSE], 1, z2), G2 = apply(M[, cc, drop = FALSE], 1, g2))
Rf <- cbind(R[, seq_len(nesc)], extra(R))
of <- c(obs[seq_len(nesc)], extra(matrix(obs, 1, dimnames = list(NULL, names(obs))))[1, ])
FAM <- c(nodf = "NODF total", nodf_fil = "NODF entre medios", nodf_col = "NODF entre masacres", asort = "Asortatividad de grado",
         c4 = "Ciclos de cuatro", solo_alt = "Masacres solo con alternativos", jac_com_alt = "Jaccard de capas comercial y alternativa",
         Qmax = "Modularidad (Louvain, mejor de cinco)", hom_region = "Homofilia por región",
         hom_region_sin_reg = "Homofilia por región sin los dos regionales", hom_departamento = "Homofilia por departamento",
         hom_municipio = "Homofilia por municipio", hom_victimas = "Homofilia por número de víctimas",
         hom_capital = "Homofilia por municipio capital", cercania = "Cercanía regional (aristas en su región)",
         sumz2 = "Suma de z² de pares de medios", G2 = "G² de pares de medios")
Rf <- Rf[, names(FAM)]; of <- of[names(FAM)]
p_obs <- vapply(names(FAM), function(k) p_mc(Rf[, k], of[[k]]), 0)
# p de cada red nula frente a las demás (para Westfall y Young por mínimo p, pasos descendentes)
Bt <- nrow(Rf)
pnull <- apply(Rf, 2, function(v) { r1 <- rank(-v, ties.method = "max"); r2 <- rank(v, ties.method = "max"); pmin(1, 2 * pmin(r1, r2) / (Bt + 1)) })
o <- order(p_obs); m <- length(p_obs); wy <- numeric(m)
for (j in seq_len(m)) { set <- o[j:m]; mn <- apply(pnull[, set, drop = FALSE], 1, min, na.rm = TRUE); wy[o[j]] <- mean(mn <= p_obs[o[j]] + 1e-12) }
for (j in 2:m) wy[o[j]] <- max(wy[o[j]], wy[o[j - 1]])
p_cad <- sapply(names(FAM), function(k) vapply(seq_along(L), function(i) p_mc(Rf[cad == i, k], of[[k]]), 0))
rhat <- function(v) { W <- mean(tapply(v, cad, var)); Bv <- var(tapply(v, cad, mean)) * length(v) / length(L); n <- length(v) / length(L)
  sqrt(((n - 1) / n * W + Bv / n) / W) }
T <- data.frame(clave = names(FAM), contraste = unname(FAM), observado = unname(of), nulo_media = colMeans(Rf, na.rm = TRUE),
                nulo_de = apply(Rf, 2, sd, na.rm = TRUE), p = unname(p_obs),
                p_cadena_min = apply(matrix(p_cad, ncol = m), 2, min), p_cadena_max = apply(matrix(p_cad, ncol = m), 2, max),
                rhat = vapply(names(FAM), function(k) rhat(Rf[, k]), 0))
T$z <- (T$observado - T$nulo_media) / T$nulo_de
T$p_bonferroni <- pmin(1, T$p * m); T$p_holm <- p.adjust(T$p, "holm"); T$p_wy <- wy
T$pasa_bonferroni <- T$p_bonferroni < 0.05; T$pasa_holm <- T$p_holm < 0.05; T$pasa_wy <- T$p_wy < 0.05
T$redes <- Bt; T$masacres <- nrow(A); T$red <- red; T$mascara <- mascara
glob_obs <- sum(T$p < 0.05); glob_null <- rowSums(pnull < 0.05)
T$prueba_global_obs <- glob_obs; T$prueba_global_p95 <- quantile(glob_null, .95); T$prueba_global_max <- max(glob_null)
T$prueba_global_p <- (1 + sum(glob_null >= glob_obs)) / (Bt + 1)
T <- T[order(T$p), ]
write.csv(T, file.path(F14, "datos_LOCAL/salidas_LOCAL", sprintf("m09_familia_%s_%s_LOCAL.csv", red, mascara)), row.names = FALSE, fileEncoding = "UTF-8")
# versión pública: el estadístico discreto «masacres solo con alternativos» es un conteo de masacres; si está entre 1 y 4 se
# enmascara (y su z, que no es interpretable para un conteo tan pequeño)
Tp <- T; k <- Tp$clave == "solo_alt" & Tp$observado >= 1 & Tp$observado <= 4
Tp$observado <- as.character(signif(Tp$observado, 6)); Tp$observado[k] <- "<5"; Tp$z[Tp$clave == "solo_alt"] <- NA
write.csv(Tp, file.path(F14, "tablas", sprintf("m09_familia_%s_%s.csv", red, mascara)), row.names = FALSE, fileEncoding = "UTF-8")
sink(file.path(F14, "datos_LOCAL/salidas_LOCAL", sprintf("m09_%s_%s.txt", red, mascara)))
cat("Red", red, "máscara", mascara, "| masacres", nrow(A), "| redes nulas", Bt, "| márgenes intactos en todas las cadenas:", all(vapply(L, `[[`, TRUE, "ok")), "\n")
op <- options(width = 250); print(format(T[, c("contraste", "observado", "nulo_media", "nulo_de", "z", "p", "p_cadena_min", "p_cadena_max",
                                              "rhat", "p_holm", "p_wy", "pasa_bonferroni", "pasa_holm", "pasa_wy")], digits = 4), row.names = FALSE)
cat("Prueba global: contrastes con p < 0,05 =", glob_obs, "; en las redes nulas: media", mean(glob_null), "p95", quantile(glob_null, .95), "máx", max(glob_null), "\n")
sink(); cat(readLines(file.path(F14, "datos_LOCAL/salidas_LOCAL", sprintf("m09_%s_%s.txt", red, mascara))), sep = "\n")
