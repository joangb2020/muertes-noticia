# v4_01_bradley_terry.R (12 de diciembre de 2026)
# Reestimación de las fuerzas de precedencia de Bradley y Terry (sección S «Quién publica primero»).
# Entradas (solo lectura):
#   entrega_v14/cache/c06_corpus_cde619584a.rds   corpus del capítulo 6 (la misma caché que produjo la cifra publicada)
#   entrega_v14/cache/c06_t4_cb42742fa1.rds       resultado publicado (Caracol 1,54; 239 hechos; 1 305 y 150)
#   entrega_v14/calculo/c06/funciones.R           hora_utc(), precedencia() y bradley_terry() originales
#   02_datos/base_v12_ampliada/victimas_v10.csv   hecho de cada víctima (solo para agrupar; no sale nada por víctima)
# Salidas (solo agregados, por medio): texto_tiempo/tablas/bt_*.csv y bt_resumen.txt
# Uso: Rscript v4_01_bradley_terry.R
suppressWarnings(suppressMessages({ library(openssl) }))
MN <- "<raiz_de_trabajo>"
SAL <- file.path(MN, "<carpeta_de_estudios>/verificaciones/texto_tiempo/tablas")
f <- new.env(); sys.source(file.path(MN, "entrega_v14/calculo/c06/funciones.R"), envir = f)
cc <- readRDS(file.path(MN, "entrega_v14/cache/c06_corpus_cde619584a.rds"))
pub <- readRDS(file.path(MN, "entrega_v14/cache/c06_t4_cb42742fa1.rds"))
V <- read.csv(file.path(MN, "02_datos/base_v12_ampliada/victimas_v10.csv"), colClasses = "character", encoding = "UTF-8")
V$clave <- as.character(md5(V$id_victima))
P <- cc$pares; P$hid <- V$id_hecho[match(P$clave, V$clave)]
N <- cc$notas; N$t_utc <- f$hora_utc(N$ts)
cat("pares sin hecho:", sum(is.na(P$hid)), "\n")
P <- P[!is.na(P$hid), ]
pr <- f$precedencia(P, N, 2024:2025, "nacional")
W0 <- pr$W
cat("hechos", pr$hechos, "comparaciones (todas)", nrow(W0), "empates <1 h", pr$empates, "\n")

# ---------------------------------------------------------------- 1. réplica del cálculo publicado
orig <- local({ W <- W0[abs(W0$dif_h) >= 1, ]; g <- ifelse(W$dif_h > 0, W$a, W$b); p <- ifelse(W$dif_h > 0, W$b, W$a)
  meds <- sort(unique(c(g, p))); list(est = f$bradley_terry(g, p, meds), n = nrow(W)) })
cmp <- data.frame(medio = names(orig$est), replica = round(orig$est, 4), publicada = round(pub$tabla$fuerza[match(names(orig$est), pub$tabla$medio)], 4))
cat("\nRéplica del algoritmo publicado frente a la caché publicada:\n"); print(cmp, row.names = FALSE)
cat("comparaciones sin empate:", orig$n, "\n")

# ---------------------------------------------------------------- 2. estimadores correctos
# Notación: comparación c entre medios g (gana: publicó antes) y p (pierde), con peso w_c (1 sin ponderar).
# (a) MAP con la previa declarada: log posterior = sum_c w_c log sigma(l_g - l_p) + sum_j [log sigma(l_j) + log sigma(-l_j)]
#     (una victoria y una derrota de cada medio frente a un rival fijo de fuerza 0). Sin restricción adicional: la previa
#     identifica el nivel. Se maximiza directamente (BFGS con gradiente exacto), sin renormalizar.
# (b) Máxima verosimilitud pura: sum_c w_c log sigma(l_g - l_p) con la restricción sum_j l_j = 0. Existe solo si el grafo
#     dirigido de victorias es fuertemente conexo (Ford, 1957); los medios sin ninguna victoria tienen fuerza -infinito y
#     se excluyen (se dice cuáles).
# (c) Davidson (1970) para empates: P(g antes) = pi_g / (pi_g + pi_p + nu sqrt(pi_g pi_p)), P(empate) = nu sqrt(.)/(.),
#     con la misma previa débil en las fuerzas.
sig <- function(x) 1 / (1 + exp(-x))
ajusta <- function(g, p, w, meds, previa = TRUE, tie_a = NULL, tie_b = NULL, tie_w = NULL, ref = NULL) {
  k <- length(meds); ig <- match(g, meds); ip <- match(p, meds)
  davidson <- !is.null(tie_a) && length(tie_a) > 0
  if (davidson) { ta <- match(tie_a, meds); tb <- match(tie_b, meds) }
  libres <- if (is.null(ref)) seq_len(k) else setdiff(seq_len(k), match(ref, meds))
  full <- function(th) { l <- numeric(k); l[libres] <- th[seq_along(libres)]; l }
  nll <- function(th) {
    l <- full(th); d <- l[ig] - l[ip]
    if (!davidson) { v <- -sum(w * log(sig(d))) } else {
      lnu <- th[length(th)]; nu <- exp(lnu)
      # log P(gana) = l_g - log(e^l_g + e^l_p + nu e^{(l_g+l_p)/2})
      den <- function(a, b) log(exp(l[a]) + exp(l[b]) + nu * exp((l[a] + l[b]) / 2))
      v <- -sum(w * (l[ig] - den(ig, ip))) - sum(tie_w * (lnu + (l[ta] + l[tb]) / 2 - den(ta, tb)))
    }
    if (previa) v <- v - sum(log(sig(l)) + log(sig(-l)))
    v
  }
  th0 <- c(rep(0, length(libres)), if (davidson) log(0.5))
  o <- optim(th0, nll, method = "BFGS", control = list(maxit = 2000, reltol = 1e-14))
  o2 <- optim(o$par, nll, method = "BFGS", control = list(maxit = 2000, reltol = 1e-15))
  l <- full(o2$par); names(l) <- meds
  list(l = l, nu = if (davidson) exp(o2$par[length(o2$par)]) else NA, conv = o2$convergence, nll = o2$value)
}
centra <- function(l) l - mean(l)

prepara <- function(W, ventana_min) {
  emp <- abs(W$dif_h) * 60 <= ventana_min & (ventana_min > 0 | W$dif_h == 0)
  D <- W[!emp, ]; E <- W[emp, ]
  D$gana <- ifelse(D$dif_h > 0, D$a, D$b); D$pierde <- ifelse(D$dif_h > 0, D$b, D$a)
  list(D = D, E = E)
}
# la regla publicada es «menos de una hora» (abs < 1): para 60 minutos se usa exactamente esa
prepara_pub <- function(W) { D <- W[abs(W$dif_h) >= 1, ]; E <- W[abs(W$dif_h) < 1, ]
  D$gana <- ifelse(D$dif_h > 0, D$a, D$b); D$pierde <- ifelse(D$dif_h > 0, D$b, D$a); list(D = D, E = E) }
pesos_hecho <- function(D, W) {   # cada hecho pesa lo mismo: 1 / (pares del hecho en la tabla completa, empates incluidos),
  # reescalado para que la suma de pesos sea el número de comparaciones decididas (así la previa pesa lo mismo que sin ponderar)
  npar <- table(W$hid); w <- 1 / as.numeric(npar[D$hid]); w * length(w) / sum(w) }

meds_all <- sort(unique(c(W0$a, W0$b)))
S <- prepara_pub(W0); D <- S$D
meds <- sort(unique(c(D$gana, D$pierde)))
gan <- table(factor(D$gana, meds)); per <- table(factor(D$pierde, meds))
cat("\nVictorias y derrotas por medio (regla publicada):\n"); print(rbind(gana = gan, pierde = per))
sin_vict <- names(gan)[gan == 0]
cat("medios sin ninguna victoria (MLE pura no existe para ellos):", sin_vict, "\n")

map <- ajusta(D$gana, D$pierde, rep(1, nrow(D)), meds, previa = TRUE)
meds8 <- setdiff(meds, sin_vict); D8 <- D[D$gana %in% meds8 & D$pierde %in% meds8, ]
# conexión fuerte del grafo de victorias entre los 8
A <- matrix(0, length(meds8), length(meds8), dimnames = list(meds8, meds8))
for (i in seq_len(nrow(D8))) A[D8$gana[i], D8$pierde[i]] <- 1
R <- A; for (it in 1:10) R <- (R + R %*% A > 0) * 1
cat("grafo de victorias entre los", length(meds8), "medios con victorias fuertemente conexo:", all(R + diag(length(meds8)) > 0), "\n")
mle <- ajusta(D8$gana, D8$pierde, rep(1, nrow(D8)), meds8, previa = FALSE, ref = meds8[1])
cat("convergencia MAP", map$conv, " MLE", mle$conv, "\n")

# ---------------------------------------------------------------- 3. remuestreo de hechos (500 réplicas, semilla 5)
boot <- function(fun, B = 500, semilla = 5) {
  hs <- unique(W0$hid); set.seed(semilla)
  t(replicate(B, { s <- sample(hs, length(hs), replace = TRUE)
    Wb <- do.call(rbind, lapply(seq_along(s), function(i) { x <- W0[W0$hid == s[i], ]; x$hid <- paste0(x$hid, "_", i); x }))
    fun(Wb) }))
}
idx_h <- split(seq_len(nrow(W0)), W0$hid)
boot_rapido <- function(fun, B = 500, semilla = 5) {
  hs <- names(idx_h); set.seed(semilla)
  t(replicate(B, { s <- sample.int(length(hs), length(hs), replace = TRUE)
    rows <- unlist(idx_h[s], use.names = FALSE); rep_id <- rep(seq_along(s), lengths(idx_h[s]))
    Wb <- W0[rows, ]; Wb$hid <- paste0(Wb$hid, "_", rep_id); fun(Wb) }))
}
f_map <- function(Wb, ventana = NULL, ponderar = FALSE) {
  Sb <- if (is.null(ventana)) prepara_pub(Wb) else prepara(Wb, ventana); Db <- Sb$D
  w <- if (ponderar) pesos_hecho(Db, Wb) else rep(1, nrow(Db))
  r <- ajusta(Db$gana, Db$pierde, w, meds, previa = TRUE)$l
  r[!meds %in% c(Db$gana, Db$pierde)] <- NA
  centra_na(r)
}
centra_na <- function(l) l - mean(l, na.rm = TRUE)
f_mle <- function(Wb) {
  Db <- prepara_pub(Wb)$D; Db <- Db[Db$gana %in% meds8 & Db$pierde %in% meds8, ]
  gb <- table(factor(Db$gana, meds8)); if (any(gb == 0)) return(setNames(rep(NA, length(meds8)), meds8))
  centra(ajusta(Db$gana, Db$pierde, rep(1, nrow(Db)), meds8, previa = FALSE, ref = meds8[1])$l)
}
t0 <- Sys.time()
B_map <- boot_rapido(f_map); B_mle <- boot_rapido(f_mle)
cat("\nremuestreo principal en", round(as.numeric(difftime(Sys.time(), t0, units = "secs"))), "s; réplicas MLE sin solución:", sum(is.na(B_mle[, 1])), "\n")
q <- function(B, m) c(quantile(B[, m], .025, na.rm = TRUE), quantile(B[, m], .975, na.rm = TRUE))
pubt <- pub$tabla
tab <- data.frame(medio = meds,
  publicada = pubt$fuerza[match(meds, pubt$medio)], pub_inf = pubt$inf[match(meds, pubt$medio)], pub_sup = pubt$sup[match(meds, pubt$medio)],
  map_centrada = centra(map$l), map_inf = sapply(meds, function(m) q(B_map, m)[1]), map_sup = sapply(meds, function(m) q(B_map, m)[2]),
  mle_centrada8 = NA, mle_inf = NA, mle_sup = NA, gana = as.integer(gan), pierde = as.integer(per))
ml <- centra(mle$l); tab$mle_centrada8[match(meds8, tab$medio)] <- ml
tab$mle_inf[match(meds8, tab$medio)] <- sapply(meds8, function(m) q(B_mle, m)[1]); tab$mle_sup[match(meds8, tab$medio)] <- sapply(meds8, function(m) q(B_mle, m)[2])
# la publicada viene centrada sobre los 10 medios (media geométrica de p igual a 1); la MLE se centra sobre los 8 con victorias:
# para comparar el orden de los 8 se centra también la MAP sobre esos 8
tab$map_centrada8 <- NA; tab$map_centrada8[match(meds8, tab$medio)] <- map$l[meds8] - mean(map$l[meds8])
tab <- tab[order(-tab$map_centrada), ]
num <- sapply(tab, is.numeric); tab[num] <- lapply(tab[num], function(x) round(x, 3))
write.csv(tab, file.path(SAL, "bt_fuerzas_reestimadas.csv"), row.names = FALSE)
cat("\nFuerzas (centradas):\n"); print(tab, row.names = FALSE)
sup_cb <- mean(B_map[, "caracol"] > B_map[, "blu"], na.rm = TRUE)
sup_otros <- min(sapply(setdiff(meds, c("caracol", "blu")), function(m) mean(B_map[, "caracol"] > B_map[, m], na.rm = TRUE)))
cat("MAP: Caracol supera a Blu en", round(sup_cb, 3), "de las réplicas; a cada uno de los demás en al menos", round(sup_otros, 3), "\n")
cat("MLE (8): Caracol supera a Blu en", round(mean(B_mle[, "caracol"] > B_mle[, "blu"], na.rm = TRUE), 3), "de las réplicas; a cada uno de los demás en al menos",
    round(min(sapply(setdiff(meds8, c("caracol", "blu")), function(m) mean(B_mle[, "caracol"] > B_mle[, m], na.rm = TRUE))), 3), "\n")
cat("MLE (8): Blu supera a cada uno de los otros seis en al menos",
    round(min(sapply(setdiff(meds8, c("caracol", "blu")), function(m) mean(B_mle[, "blu"] > B_mle[, m], na.rm = TRUE))), 3), "de las réplicas\n")
cat("diferencia máxima |MAP - publicada| (centradas sobre 10):", round(max(abs(centra(map$l) - pubt$fuerza[match(meds, pubt$medio)])), 4), "\n")
cat("orden publicado:", pubt$medio, "\norden MAP:      ", names(sort(-map$l)), "\norden MLE (8):  ", names(sort(-mle$l)), "\n")

# ---------------------------------------------------------------- 4. sensibilidad: ventana de empate y ponderación por hecho
sens <- list()
for (v in c(0, 30, 60, 120)) {
  Sv <- prepara(W0, v); Dv <- Sv$D; Ev <- Sv$E
  a <- ajusta(Dv$gana, Dv$pierde, rep(1, nrow(Dv)), meds, previa = TRUE)
  dv <- ajusta(Dv$gana, Dv$pierde, rep(1, nrow(Dv)), meds, previa = TRUE, tie_a = Ev$a, tie_b = Ev$b, tie_w = rep(1, nrow(Ev)))
  wv <- pesos_hecho(Dv, W0); aw <- ajusta(Dv$gana, Dv$pierde, wv, meds, previa = TRUE)
  sens[[length(sens) + 1]] <- data.frame(ventana_min = v, empates = nrow(Ev), comparaciones_decididas = nrow(Dv), medio = meds,
    excluye_empates = centra(a$l), davidson = centra(dv$l), davidson_nu = dv$nu, ponderada_hecho = centra(aw$l))
}
sens <- do.call(rbind, sens); num <- sapply(sens, is.numeric); sens[num] <- lapply(sens[num], function(x) round(x, 3))
write.csv(sens, file.path(SAL, "bt_sensibilidad_ventana_ponderacion.csv"), row.names = FALSE)
cat("\nSensibilidad (fuerzas centradas):\n"); print(sens, row.names = FALSE)
# intervalos de la ponderada por hecho y de Davidson a 60 minutos
B_w <- boot_rapido(function(Wb) f_map(Wb, ventana = NULL, ponderar = TRUE), B = 500, semilla = 6)
f_dav <- function(Wb) { Sb <- prepara_pub(Wb); Db <- Sb$D; Eb <- Sb$E
  r <- ajusta(Db$gana, Db$pierde, rep(1, nrow(Db)), meds, previa = TRUE, tie_a = Eb$a, tie_b = Eb$b, tie_w = rep(1, nrow(Eb)))$l
  r[!meds %in% c(Db$gana, Db$pierde, Eb$a, Eb$b)] <- NA; centra_na(r) }
B_d <- boot_rapido(f_dav, B = 500, semilla = 7)
Sp <- prepara_pub(W0)
dav60 <- ajusta(Sp$D$gana, Sp$D$pierde, rep(1, nrow(Sp$D)), meds, previa = TRUE, tie_a = Sp$E$a, tie_b = Sp$E$b, tie_w = rep(1, nrow(Sp$E)))
w60 <- ajusta(Sp$D$gana, Sp$D$pierde, pesos_hecho(Sp$D, W0), meds, previa = TRUE)
ic <- data.frame(medio = meds,
  ponderada_hecho = centra(w60$l), pond_inf = sapply(meds, function(m) q(B_w, m)[1]), pond_sup = sapply(meds, function(m) q(B_w, m)[2]),
  davidson_menos_1h = centra(dav60$l), dav_inf = sapply(meds, function(m) q(B_d, m)[1]), dav_sup = sapply(meds, function(m) q(B_d, m)[2]))
ic <- ic[order(-ic$ponderada_hecho), ]; num <- sapply(ic, is.numeric); ic[num] <- lapply(ic[num], function(x) round(x, 3))
write.csv(ic, file.path(SAL, "bt_intervalos_ponderada_davidson.csv"), row.names = FALSE)
cat("\nPonderada por hecho y Davidson (regla de menos de una hora), con intervalos de 500 remuestreos de hechos:\n"); print(ic, row.names = FALSE)
cat("nu de Davidson (regla publicada):", round(dav60$nu, 4), "\n")
cat("Ponderada: Caracol supera a Blu en", round(mean(B_w[, "caracol"] > B_w[, "blu"], na.rm = TRUE), 3), "de las réplicas\n")
cat("Davidson: Caracol supera a Blu en", round(mean(B_d[, "caracol"] > B_d[, "blu"], na.rm = TRUE), 3), "de las réplicas\n")
# tamaño de hechos
kh <- table(table(W0$hid)); cat("\npares por hecho (distribución):\n"); print(kh)
cat("listo\n")
