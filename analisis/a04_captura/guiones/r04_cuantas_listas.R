# Paso 4 de E14: error según el número de medios k (tratamiento i).
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_comun.R")
t0 <- Sys.time()
M <- lee_matriz(); Y0 <- M; Y0[is.na(Y0)] <- 0
t <- ncol(Y0)
set.seed(4)
filas <- list()
for (k in 2:(t - 1)) {
  todos <- combn(t, k)
  idx <- if (ncol(todos) > 200) sort(sample.int(ncol(todos), 200)) else seq_len(ncol(todos))
  lcm_idx <- if (length(idx) > 25) sample(idx, 25) else idx
  for (s in idx) {
    S <- todos[, s]
    Ys <- Y0[, S, drop = FALSE]
    verdad <- sum(rowSums(Ys) == 0)
    Yc <- quita_vacias(Ys[rowSums(Ys) > 0, , drop = FALSE])
    ch <- f0_chao(Yc)
    ll <- NA; ll_mod <- NA
    if (ncol(Yc) >= 3) {
      rp <- tryCatch(rc_puntual(Yc), error = function(e) NULL)
      if (!is.null(rp)) {
        rp <- rp[is.finite(rp$AIC) & rp$conv == 0, ]
        if (nrow(rp)) { j <- which.min(rp$AIC); ll <- rp$f0[j]; ll_mod <- rp$metodo[j] }
      }
    } else if (ncol(Yc) == 2) {
      # Lincoln-Petersen (Chapman) como log-lineal de dos listas
      n1 <- sum(Yc[, 1]); n2 <- sum(Yc[, 2]); m <- sum(Yc[, 1] * Yc[, 2])
      ll <- (n1 + 1) * (n2 + 1) / (m + 1) - 1 - nrow(Yc); ll_mod <- "Lincoln-Petersen"
    }
    lc <- NA
    if (s %in% lcm_idx && ncol(Yc) >= 2) lc <- tryCatch(f0_lcmcr(Yc, semilla = s, burnin = 5000, muestras = 1000, adelg = 10)[1], error = function(e) NA)
    filas[[length(filas) + 1]] <- data.frame(k = k, subconjunto = paste(S, collapse = "-"), n = nrow(Yc),
      verdad = verdad, chao = ch, loglin = ll, loglin_modelo = ll_mod, lcmcr = lc)
  }
  cat("k", k, "listo", format(Sys.time() - t0), "\n")
}
D <- do.call(rbind, filas)
D$err_chao <- D$chao - D$verdad; D$err_loglin <- D$loglin - D$verdad; D$err_lcmcr <- D$lcmcr - D$verdad
D$rel_chao <- D$chao / D$verdad; D$rel_loglin <- D$loglin / D$verdad; D$rel_lcmcr <- D$lcmcr / D$verdad
write.csv(D, file.path(RES, "p4_subconjuntos.csv"), row.names = FALSE)
q <- function(x) { x <- x[is.finite(x)]; c(n = length(x), mediana = median(x), p25 = unname(quantile(x, .25)), p75 = unname(quantile(x, .75)),
                                           p10 = unname(quantile(x, .1)), p90 = unname(quantile(x, .9))) }
S <- do.call(rbind, lapply(split(D, D$k), function(d) {
  rbind(data.frame(k = d$k[1], metodo = "chao", t(q(d$rel_chao))),
        data.frame(k = d$k[1], metodo = "loglin", t(q(d$rel_loglin))),
        data.frame(k = d$k[1], metodo = "lcmcr", t(q(d$rel_lcmcr))))
}))
write.csv(S, file.path(RES, "p4_resumen_por_k.csv"), row.names = FALSE)
print(S, digits = 3)
print(table(D$k, D$loglin_modelo))
writeLines(format(Sys.time()), file.path(CAP, "registros", "r04_terminado.txt"))
