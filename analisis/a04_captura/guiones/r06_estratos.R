# Paso 6 de E14: estratificar por rol, año y tamaño del hecho; sumar; comparar con el error sin estratos.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_bateria.R")
t0 <- Sys.time()
M <- lee_matriz(); cv <- lee_cov(); Y0 <- M; Y0[is.na(Y0)] <- 0
ids <- c("chao", "jack1", "Mth Darroch", "MthD_BIC", "rasch_ht", "lcmcr")
corre <- function(Y, sem) {
  r <- bateria(Y, ic = FALSE, semilla = sem, lcm_largo = TRUE, B = 0)
  r[r$id %in% ids, c("id", "f0")]
}
base <- corre(Y0, 61); base$estrato <- "sin estratos"; base$variable <- "ninguna"; base$verdad <- 64
cv$tamano <- ifelse(cv$varias == 1, "varias", "una")
out <- list(base)
sem <- 62
for (v in c("rol", "anio", "tamano")) {
  for (g in sort(unique(cv[[v]]))) {
    sel <- rownames(cv)[cv[[v]] == g]
    r <- corre(Y0[sel, ], sem); sem <- sem + 1
    r$estrato <- g; r$variable <- v; r$verdad <- sum(rowSums(Y0[sel, ]) == 0); r$tamano_estrato <- length(sel)
    out[[length(out) + 1]] <- r
  }
  cat(v, "listo", format(Sys.time() - t0), "\n")
}
D <- do.call(rbind, lapply(out, function(d) { if (is.null(d$tamano_estrato)) d$tamano_estrato <- 418; d }))
D$error <- D$f0 - D$verdad
write.csv(D, file.path(RES, "p6_estratos_LOCAL.csv"), row.names = FALSE)
# suma por variable
S <- aggregate(cbind(f0, verdad) ~ variable + id, data = D[D$variable != "ninguna", ], FUN = sum)
S <- rbind(S, data.frame(variable = "ninguna", id = base$id, f0 = base$f0, verdad = 64))
S$error <- S$f0 - S$verdad
S <- S[order(S$id, S$variable), ]
write.csv(S, file.path(RES, "p6_suma_estratos.csv"), row.names = FALSE)
print(S, digits = 3)
print(unique(D[, c("variable", "estrato", "tamano_estrato", "verdad")]))
writeLines(format(Sys.time()), file.path(CAP, "registros", "r06_terminado.txt"))
