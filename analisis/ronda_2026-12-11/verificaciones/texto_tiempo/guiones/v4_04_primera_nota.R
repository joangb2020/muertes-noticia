# v4_04_primera_nota.R (12 de diciembre de 2026)
# Reconciliación de «27,8 % el mismo día; 79,3 % antes del día 21» (F8, g06_primera_nota.R) con la definición de la red y
# con el corte de lectura en el primer positivo. Lee (solo lectura) la tabla LOCAL de celdas de F8 y los pares de la base
# ampliada. Escribe solo agregados en texto_tiempo/tablas/primera_nota_v4.csv. Conteos de 1 a 4 se informan como «<5».
F8 <- "<raiz_de_trabajo>/<carpeta_de_estudios>/serie_de_tiempo"
BASE <- "<raiz_de_trabajo>/02_datos/base_v12_ampliada"
SAL <- "<raiz_de_trabajo>/<carpeta_de_estudios>/verificaciones/texto_tiempo/tablas"
c0 <- read.csv(file.path(F8, "datos_LOCAL/celdas_F8_LOCAL.csv"), encoding = "UTF-8")
c0$fecha <- as.Date(c0$fecha); c0 <- c0[c0$fecha < as.Date("2026-10-01") & !is.na(c0$y), ]
p <- read.csv(file.path(BASE, "pares_v10.csv"), encoding = "UTF-8", colClasses = "character")[,
  c("id_victima", "medio", "tipo", "leida", "codigo_final", "dias_desde_hecho", "fuera_ventana", "fuente_fecha")]
p$dias <- suppressWarnings(as.numeric(p$dias_desde_hecho))
P8 <- c("blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta", "caracol", "infobae", "lasilla")
d <- c0[c0$medio %in% P8 & c0$fecha >= as.Date("2023-10-01"), ]
pp <- p[paste(p$id_victima, p$medio) %in% paste(d$id_victima, d$medio), ]
pos <- pp[pp$codigo_final == "1" & !is.na(pp$dias), ]
pm <- aggregate(dias ~ id_victima + medio, pos, min); names(pm)[3] <- "d1"
d <- merge(d, pm, by = c("id_victima", "medio"), all.x = TRUE)
out <- list(); add <- function(k, v) out[[length(out) + 1]] <<- data.frame(indicador = k, valor = as.character(v))
add("victimas P8 (2023-10 a 2026-09, celdas observadas)", length(unique(d$id_victima)))
add("celdas P8 observadas", nrow(d)); add("celdas con nota (y = 1)", sum(d$y == 1))
add("celdas con nota sin fecha del par", sum(d$y == 1 & is.na(d$d1)))
add("celdas con nota cuyo primer positivo fechado cae fuera de -3 a +21", sum(d$y == 1 & !is.na(d$d1) & (d$d1 < -3 | d$d1 > 21)))
add("celdas con nota y primer positivo en -3 a -1 (se cuentan como día 0)", sum(d$y == 1 & !is.na(d$d1) & d$d1 < 0 & d$d1 >= -3))
# ---- réplica de g06: víctima, primera nota entre sus medios P8
d$dia <- ifelse(d$y == 1, pmin(pmax(d$d1, 0), 21), NA)
dv <- d[!(d$y == 1 & is.na(d$d1)), ]
v <- do.call(rbind, lapply(split(dv, dv$id_victima), function(x) { e <- any(x$y == 1)
  data.frame(id_victima = x$id_victima[1], ev = e, dia = if (e) min(x$dia[x$y == 1]) else NA) }))
nv <- nrow(v); nn <- sum(v$ev)
add("víctimas en la curva", nv); add("víctimas con nota fechada", nn)
for (k in c(0, 1, 3, 21)) {
  add(paste0("% de todas las víctimas con nota hasta el día ", k), round(100 * sum(v$ev & v$dia <= k) / nv, 1))
  add(paste0("% de las víctimas con nota, hasta el día ", k), round(100 * sum(v$ev & v$dia <= k) / nn, 1))
}
# ---- corte de lectura: candidatas de la misma celda no leídas (o leídas sin código) con fecha anterior al primer positivo
pp$sin_leer <- pp$leida != "1" | is.na(pp$codigo_final) | pp$codigo_final %in% c("", "X", "M")
cand <- pp[pp$sin_leer & !is.na(pp$dias) & pp$dias >= -3 & pp$dias <= 21, ]
cm <- aggregate(dias ~ id_victima + medio, cand, min); names(cm)[3] <- "d_cand"
d <- merge(d, cm, by = c("id_victima", "medio"), all.x = TRUE)
antes <- d$y == 1 & !is.na(d$d1) & !is.na(d$d_cand) & d$d_cand < d$d1
add("celdas con nota y alguna candidata sin leer o sin código, en ventana", sum(d$y == 1 & !is.na(d$d_cand)))
add("celdas con nota y una candidata sin leer o sin código ANTERIOR al primer positivo", sum(antes))
add("de ellas, que pasarían al día 0", sum(antes & pmax(d$d_cand, 0) == 0 & pmax(d$d1, 0) > 0))
add("celdas en cero (y = 0) con candidatas sin leer o sin código en ventana", sum(d$y == 0 & !is.na(d$d_cand)))
# cota: si todas esas candidatas anteriores fueran notas sobre la víctima
d$dia_opt <- ifelse(antes, pmin(pmax(d$d_cand, 0), 21), d$dia)
dv2 <- d[!(d$y == 1 & is.na(d$d1)), ]
v2 <- do.call(rbind, lapply(split(dv2, dv2$id_victima), function(x) { e <- any(x$y == 1)
  data.frame(ev = e, dia = if (e) min(x$dia_opt[x$y == 1]) else NA) }))
for (k in c(0, 1, 3)) add(paste0("cota superior: % de todas las víctimas hasta el día ", k, " si las candidatas anteriores sin leer fueran notas"),
                          round(100 * sum(v2$ev & v2$dia <= k) / nv, 1))
add("víctimas cuyo día de primera nota podría adelantarse", sum(v2$ev & v$ev & v2$dia < v$dia))
# fuente de la fecha
add("pares positivos P8 por fuente de fecha", paste(names(table(pos$fuente_fecha, useNA = "ifany")), table(pos$fuente_fecha, useNA = "ifany"), sep = ":", collapse = "; "))
R <- do.call(rbind, out)
# privacidad: conteos de 1 a 4 como «<5»
es_conteo <- !grepl("%", R$indicador) & !grepl("fuente", R$indicador)
x <- suppressWarnings(as.numeric(R$valor)); R$valor[es_conteo & !is.na(x) & x >= 1 & x <= 4] <- "<5"
write.csv(R, file.path(SAL, "primera_nota_v4.csv"), row.names = FALSE)
options(width = 200); print(R, row.names = FALSE)
