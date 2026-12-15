# G2, paso g02: co-cobertura dentro del hecho, homofilia por región y cercanía regional frente al nulo de márgenes fijos,
# año por año, con la máscara de cada año.
# Nulo: la cadena de lazos sin cuerdas del capítulo 4 (c04_dc_lazos y c04_dc_cadena, copia literal por eval desde
# entrega_v13/calculo/c04/nulo_dos_cadenas.R, como en F9 paso 04), que conserva el número de notas de cada medio y de cada
# víctima dentro del año y la posición de cada celda sin observar, y comunica todo el conjunto (a diferencia del curveball).
# Una cadena por año: 2 000 redes, calentamiento 5 000 pasos, 100 pasos entre redes (valores por omisión de c04_dc_cadena).
# Estadísticos (los del núcleo, F9): homofilia por hecho y por región (c04_homof: parte del peso de co-cobertura entre pares
# de víctimas que va a pares del mismo hecho o de la misma región) y cercanía (aristas de Vanguardia hacia el Nororiente y de
# El Heraldo hacia el Caribe, donde se observa). «Todo el periodo»: los estadísticos sobre la red unida de los años, con la
# réplica b de cada año (el nulo conserva los márgenes de cada año).
# Uso: Rscript g02_nulo_por_anio.R <P5|P8|M11obs|NUCLEO> [B]
# Entrada: datos_LOCAL/celdas_G2_LOCAL.csv (g01). Salida: cache/g02_<marco>.rds y tablas/g02_nulo_<marco>.csv (solo agregados).
G2 <- "<raiz_de_trabajo>/<carpeta_de_estudios_2>/todos_los_anios"
MN <- "<raiz_de_trabajo>"
src <- readLines(file.path(MN, "entrega_v13/calculo/c04/nulo_dos_cadenas.R"), encoding = "UTF-8")
ini <- grep("^c04_dc_lazos <- function", src); fin <- grep("^c04_dc_version <-", src) - 1
eval(parse(text = src[ini:fin]))                                   # c04_dc_lazos y c04_dc_cadena, sin cambios
p_mc <- function(sim, obs, colas = 2) {                            # copia literal de entrega_v13/R/utilidades.R (vía F9 comun.R)
  sim <- sim[is.finite(sim)]; B <- length(sim); a <- (1 + sum(sim >= obs)) / (B + 1)
  if (colas == 1) a else min(1, 2 * min(a, (1 + sum(sim <= obs)) / (B + 1)))
}
SEDE_REGION <- c(heraldo = "Caribe", vanguardia = "Nororiente")
a <- commandArgs(TRUE); marco <- if (length(a)) a[1] else "P5"; B <- if (length(a) >= 2) as.integer(a[2]) else 2000
dir.create(file.path(G2, "cache"), showWarnings = FALSE)
ARCH <- if (length(a) >= 3) a[3] else "datos_LOCAL/celdas_G2_LOCAL.csv"   # g14b: panel aparte de años anteriores
C <- read.csv(file.path(G2, ARCH), stringsAsFactors = FALSE, encoding = "UTF-8")
C <- C[C$marco == marco, ]
anios <- sort(unique(C$anio))
arma <- function(d) {
  vs <- unique(d$id_victima); ms <- sort(unique(d$medio))
  Y <- matrix(NA_real_, length(ms), length(vs), dimnames = list(ms, vs))
  Y[cbind(match(d$medio, ms), match(d$id_victima, vs))] <- d$yy
  Y <- Y[rowSums(!is.na(Y)) > 0, , drop = FALSE]
  at <- d[!duplicated(d$id_victima), ]; at <- at[match(vs, at$id_victima), ]
  list(Y = Y, hecho = at$id_hecho, region = at$region)
}
estad <- function(X, hecho, region) {
  X[is.na(X)] <- 0; S <- crossprod(X); u <- upper.tri(S); s <- S[u]; tot <- sum(s)
  eh <- outer(hecho, hecho, "==")[u]; er <- outer(region, region, "==")[u]
  cer <- 0; ar <- 0
  for (m in intersect(names(SEDE_REGION), rownames(X))) { cer <- cer + sum(X[m, ] * (region == SEDE_REGION[[m]])); ar <- ar + sum(X[m, ]) }
  c(hom_hecho = sum(s[eh]) / tot, hom_region = sum(s[er]) / tot, cercania = cer, aristas_regionales = ar)
}
res <- list(); reps <- list(); info <- list()
for (an in anios) {
  t0 <- Sys.time(); d <- arma(C[C$anio == an, ])
  cad <- c04_dc_cadena(d$Y, B, semilla = 20261212 + an)
  obs <- estad(d$Y, d$hecho, d$region)
  sim <- t(vapply(cad$reps, function(X) estad(X, d$hecho, d$region), numeric(4)))
  reps[[as.character(an)]] <- list(reps = cad$reps, hecho = d$hecho, region = d$region)
  for (k in c("hom_hecho", "hom_region", "cercania")) {
    sk <- sim[, k]
    res[[length(res) + 1]] <- data.frame(marco = marco, periodo = as.character(an), estadistico = k, observado = obs[[k]],
      nulo_media = mean(sk), nulo_de = sd(sk), z = if (sd(sk) > 0) (obs[[k]] - mean(sk)) / sd(sk) else NA_real_,
      p = if (sd(sk) > 0) p_mc(sk, obs[[k]]) else NA_real_, B = B, aristas_regionales = obs[["aristas_regionales"]],
      medios = nrow(d$Y), victimas = ncol(d$Y), celdas_obs = sum(!is.na(d$Y)), notas = sum(d$Y, na.rm = TRUE),
      victimas_hecho_multiple = sum(duplicated(d$hecho) | duplicated(d$hecho, fromLast = TRUE)), stringsAsFactors = FALSE)
  }
  info[[as.character(an)]] <- c(segundos = as.numeric(Sys.time() - t0, units = "secs"), cad$pasos,
                                lazos_grado3_o_mas = sum(cad$lazos[-(1:2), "lazos"]))
  cat(marco, an, "listo en", round(info[[as.character(an)]][["segundos"]]), "s; aceptadas grado 2:", cad$pasos[2], "lazo:", cad$pasos[4], "\n")
}
# todo el periodo: red unida, réplica b de cada año
une <- function(lst) do.call(cbind, lst)
filas_m <- sort(unique(unlist(lapply(anios, function(an) rownames(reps[[as.character(an)]]$reps[[1]])))))
completa <- function(X) { Z <- matrix(NA_real_, length(filas_m), ncol(X), dimnames = list(filas_m, NULL)); Z[rownames(X), ] <- X; Z }
Xo <- une(lapply(anios, function(an) completa(arma(C[C$anio == an, ])$Y)))
hh <- unlist(lapply(anios, function(an) reps[[as.character(an)]]$hecho)); rr <- unlist(lapply(anios, function(an) reps[[as.character(an)]]$region))
obs <- estad(Xo, hh, rr)
sim <- t(vapply(seq_len(B), function(b) estad(une(lapply(anios, function(an) completa(reps[[as.character(an)]]$reps[[b]]))), hh, rr), numeric(4)))
for (k in c("hom_hecho", "hom_region", "cercania")) {
  sk <- sim[, k]
  res[[length(res) + 1]] <- data.frame(marco = marco, periodo = "todo", estadistico = k, observado = obs[[k]], nulo_media = mean(sk),
    nulo_de = sd(sk), z = (obs[[k]] - mean(sk)) / sd(sk), p = p_mc(sk, obs[[k]]), B = B, aristas_regionales = obs[["aristas_regionales"]],
    medios = length(filas_m), victimas = ncol(Xo), celdas_obs = sum(!is.na(Xo)), notas = sum(Xo, na.rm = TRUE),
    victimas_hecho_multiple = sum(duplicated(hh) | duplicated(hh, fromLast = TRUE)), stringsAsFactors = FALSE)
}
R <- do.call(rbind, res)
R$pct_aristas_su_region <- ifelse(R$estadistico == "cercania", 100 * R$observado / R$aristas_regionales, NA)
R$pct_aristas_su_region_nulo <- ifelse(R$estadistico == "cercania", 100 * R$nulo_media / R$aristas_regionales, NA)
saveRDS(list(marco = marco, B = B, tabla = R, info = info), file.path(G2, "cache", sprintf("g02_%s.rds", marco)))
Rs <- R; m5 <- function(x) ifelse(x >= 1 & x <= 4, "<5", as.character(x))
for (k in c("aristas_regionales", "victimas_hecho_multiple", "observado")) {
  if (k == "observado") Rs[[k]] <- ifelse(Rs$estadistico == "cercania", m5(Rs[[k]]), as.character(signif(Rs[[k]], 5))) else Rs[[k]] <- m5(Rs[[k]]) }
write.csv(Rs, file.path(G2, "tablas", sprintf("g02_nulo_%s.csv", marco)), row.names = FALSE, fileEncoding = "UTF-8")
op <- options(width = 250); print(format(R[, c("periodo", "estadistico", "observado", "nulo_media", "nulo_de", "z", "p", "aristas_regionales",
  "pct_aristas_su_region", "pct_aristas_su_region_nulo", "medios", "victimas", "victimas_hecho_multiple")], digits = 4), row.names = FALSE)
print(do.call(rbind, info))
