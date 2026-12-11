# g07: coyuntura, sin forzar el dato.
#  (a) Ventana electoral de la base (2021-11-13 a 2022-06-19 y 2025-11-08 a 2026-06-21, reglas_v9.py): ya está en g04;
#      aquí se repite con año como factor para no confundirla con la tendencia.
#  (b) ¿Los meses con más víctimas en la lista tienen menos cobertura por víctima? Covariable: log del número de víctimas
#      de la lista en el mes del hecho (todas, no solo del panel).
#  (c) ¿Los picos de víctimas coinciden con hechos de varias víctimas? Correlación mensual entre víctimas y parte en
#      hechos múltiples; efecto del hecho múltiple en la celda.
# Salida: tablas/g07_coyuntura.csv y tablas/g07_meses.csv (conteos mensuales enmascarados).
suppressPackageStartupMessages({ library(sandwich) })
DIR_ST <- "<raiz_de_trabajo>/<carpeta_de_estudios>/serie_de_tiempo"
c0 <- read.csv(file.path(DIR_ST, "datos_LOCAL/celdas_serie_LOCAL.csv"), encoding = "UTF-8")
c0$fecha <- as.Date(c0$fecha); c0 <- c0[c0$fecha < as.Date("2026-10-01"), ]
c0$multi <- as.integer(c0$victimas_hecho > 1); c0$anio_f <- factor(c0$anio)
vm <- unique(c0[, c("id_victima", "mes", "multi", "id_hecho")])
nmes <- table(vm$mes); c0$lnmes <- log(as.numeric(nmes[c0$mes]))
P5 <- c("blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta")
P8 <- c(P5, "caracol", "infobae", "lasilla")
fila <- function(m, V, nm, marco, que) { b <- unname(coef(m)[nm]); s <- sqrt(V[nm, nm])
  data.frame(marco = marco, efecto = que, or = exp(b), inf = exp(b - 1.96 * s), sup = exp(b + 1.96 * s), p = 2 * pnorm(-abs(b / s))) }
out <- list()
for (marco in c("P5", "P8")) {
  d <- c0[c0$medio %in% (if (marco == "P5") P5 else P8) & !is.na(c0$y) & c0$fecha >= as.Date(if (marco == "P5") "2022-01-01" else "2023-10-01"), ]
  m1 <- glm(y ~ medio + rol + region + multi + anio_f + ventana_electoral, binomial, d); V1 <- vcovCL(m1, cluster = ~id_hecho, type = "HC0")
  m2 <- glm(y ~ medio + rol + region + multi + anio_f + lnmes, binomial, d); V2 <- vcovCL(m2, cluster = ~id_hecho, type = "HC0")
  out[[length(out) + 1]] <- fila(m1, V1, "ventana_electoral", marco, "ventana electoral (con año como factor)")
  out[[length(out) + 1]] <- fila(m1, V1, "multi", marco, "hecho con varias víctimas")
  out[[length(out) + 1]] <- fila(m2, V2, "lnmes", marco, "log de víctimas de la lista en el mes (con año como factor)")
}
R <- do.call(rbind, out)
# (c) serie mensual: víctimas, en hechos múltiples, hechos
M <- do.call(rbind, lapply(split(vm, vm$mes), function(x) data.frame(mes = x$mes[1], victimas = nrow(x), hechos = length(unique(x$id_hecho)),
                                                                     en_hecho_multiple = sum(x$multi))))
ct <- cor.test(M$victimas, M$en_hecho_multiple / M$victimas, method = "spearman", exact = FALSE)
ct2 <- cor.test(M$victimas, M$hechos, method = "spearman", exact = FALSE)
R <- rbind(R, data.frame(marco = "lista", efecto = "Spearman mensual: víctimas y parte en hechos múltiples", or = unname(ct$estimate), inf = NA, sup = NA, p = ct$p.value),
           data.frame(marco = "lista", efecto = "Spearman mensual: víctimas y hechos", or = unname(ct2$estimate), inf = NA, sup = NA, p = ct2$p.value))
# los cinco meses con más víctimas: parte en hechos múltiples frente al resto
top <- M$mes[order(-M$victimas)][1:5]
R <- rbind(R, data.frame(marco = "lista", efecto = paste("parte en hechos múltiples: cinco meses con más víctimas frente al resto (", paste(sort(top), collapse = ", "), ")"),
           or = sum(M$en_hecho_multiple[M$mes %in% top]) / sum(M$victimas[M$mes %in% top]), inf = sum(M$en_hecho_multiple[!M$mes %in% top]) / sum(M$victimas[!M$mes %in% top]), sup = NA,
           p = fisher.test(matrix(c(sum(M$en_hecho_multiple[M$mes %in% top]), sum(M$victimas[M$mes %in% top]) - sum(M$en_hecho_multiple[M$mes %in% top]),
                                    sum(M$en_hecho_multiple[!M$mes %in% top]), sum(M$victimas[!M$mes %in% top]) - sum(M$en_hecho_multiple[!M$mes %in% top])), 2))$p.value))
write.csv(R, file.path(DIR_ST, "tablas/g07_coyuntura.csv"), row.names = FALSE)
m5 <- function(x) ifelse(x >= 1 & x <= 4, "<5", as.character(x))
M2 <- M; M2$en_hecho_multiple <- m5(M2$en_hecho_multiple)
write.csv(M2, file.path(DIR_ST, "tablas/g07_meses.csv"), row.names = FALSE)
options(width = 250); print(format(R, digits = 3))
