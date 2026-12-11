# g06: días desde el hecho hasta la primera nota, con censura en 21 días (fin de la ventana).
# Unidad 1: la víctima (primera nota en cualquiera de los medios del panel). Unidad 2: la celda víctima por medio (primera
# nota de ese medio), para comparar tipos de medio. Paneles P5 (2022-01 a 2026-09) y P8 (2023-10 a 2026-09).
# Día de la nota: dias_desde_hecho del par (fecha de publicación de la página en hora de Bogotá menos la fecha de la lista);
# los días -3 a -1 (errores de fecha de la lista o del mapa) cuentan como día 0. Celdas sin nota: censuradas en 21.
# Salidas: tablas/g06_km_*.csv (curvas agregadas), tablas/g06_contrastes.csv. Solo agregados.
suppressPackageStartupMessages(library(survival))
DIR_ST <- "<raiz_de_trabajo>/<carpeta_de_estudios>/serie_de_tiempo"
BASE <- "<raiz_de_trabajo>/02_datos/base_v12_ampliada"
c0 <- read.csv(file.path(DIR_ST, "datos_LOCAL/celdas_serie_LOCAL.csv"), encoding = "UTF-8")
c0$fecha <- as.Date(c0$fecha); c0 <- c0[c0$fecha < as.Date("2026-10-01") & !is.na(c0$y), ]
p <- read.csv(file.path(BASE, "pares_v10.csv"), encoding = "UTF-8")[, c("id_victima", "medio", "codigo_final", "dias_desde_hecho")]
p <- p[as.character(p$codigo_final) == "1" & !is.na(p$dias_desde_hecho), ]
pm <- aggregate(dias_desde_hecho ~ id_victima + medio, data = p, FUN = min)
c0 <- merge(c0, pm, by = c("id_victima", "medio"), all.x = TRUE)
# celda con nota y sin fecha de par: se deja fuera de las curvas (se cuenta)
sin_fecha <- sum(c0$y == 1 & is.na(c0$dias_desde_hecho))
c0$dia <- ifelse(c0$y == 1, pmin(pmax(c0$dias_desde_hecho, 0), 21), 21)
c0$ev <- as.integer(c0$y == 1)
c0 <- c0[!(c0$y == 1 & is.na(c0$dias_desde_hecho)), ]
P5 <- c("blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta")
P8 <- c(P5, "caracol", "infobae", "lasilla")
curva <- function(f, d, marco, unidad) {
  s <- survfit(f, data = d); ss <- summary(s, times = c(0, 1, 2, 3, 5, 7, 14, 21), extend = TRUE)
  st <- if (is.null(ss$strata)) rep("todos", length(ss$time)) else sub("^[^=]*=", "", as.character(ss$strata))
  data.frame(marco = marco, unidad = unidad, grupo = st, dia = ss$time, en_riesgo = ss$n.risk,
             pct_con_nota = round(100 * (1 - ss$surv), 1), inf = round(100 * (1 - ss$upper), 1), sup = round(100 * (1 - ss$lower), 1))
}
K <- list(); C <- list()
for (marco in c("P5", "P8")) {
  meds <- if (marco == "P5") P5 else P8
  d <- c0[c0$medio %in% meds & c0$fecha >= as.Date(if (marco == "P5") "2022-01-01" else "2023-10-01"), ]
  # víctima: primera nota entre sus medios observados
  v <- do.call(rbind, lapply(split(d, d$id_victima), function(x) {
    e <- any(x$ev == 1); data.frame(id_victima = x$id_victima[1], id_hecho = x$id_hecho[1], anio = x$anio[1], rol = x$rol[1],
                                    dia = if (e) min(x$dia[x$ev == 1]) else 21, ev = as.integer(e)) }))
  v$anio <- factor(v$anio)
  K[[length(K) + 1]] <- curva(Surv(dia, ev) ~ 1, v, marco, "victima")
  K[[length(K) + 1]] <- curva(Surv(dia, ev) ~ rol, v, marco, "victima")
  K[[length(K) + 1]] <- curva(Surv(dia, ev) ~ anio, v, marco, "victima")
  K[[length(K) + 1]] <- curva(Surv(dia, ev) ~ tipo, d, marco, "celda")
  # entre las víctimas con nota: día de la primera nota por año (mediana) y contraste de Kruskal-Wallis
  vn <- v[v$ev == 1, ]
  med <- tapply(vn$dia, vn$anio, median); q3 <- tapply(vn$dia, vn$anio, quantile, 0.75)
  dia0 <- tapply(vn$dia == 0, vn$anio, mean)
  kw <- kruskal.test(dia ~ anio, data = vn)
  # Cox con año como tendencia, por víctima, errores agrupados por hecho (el evento mezcla si hay nota y cuándo)
  v$t <- as.numeric(as.character(v$anio)) - 2022
  cx <- coxph(Surv(dia, ev) ~ t + rol + cluster(id_hecho), data = v)
  # Cox entre las víctimas con nota (solo el cuándo)
  cn <- coxph(Surv(dia, ev) ~ t + rol + cluster(id_hecho), data = transform(v[v$ev == 1, ]))
  lr_rol <- survdiff(Surv(dia, ev) ~ rol, data = v); lr_tipo <- survdiff(Surv(dia, ev) ~ tipo, data = d)
  C[[marco]] <- data.frame(marco = marco, victimas = nrow(v), con_nota = sum(v$ev),
    mediana_dia_por_anio = paste(names(med), med, sep = ":", collapse = "; "),
    p75_dia_por_anio = paste(names(q3), q3, sep = ":", collapse = "; "),
    pct_dia0_por_anio = paste(names(dia0), round(100 * dia0), sep = ":", collapse = "; "),
    kw_p_anio = kw$p.value,
    hr_anual_todos = exp(coef(cx)[["t"]]), hr_p_todos = summary(cx)$coefficients["t", "Pr(>|z|)"],
    hr_anual_con_nota = exp(coef(cn)[["t"]]), hr_inf_con_nota = exp(confint(cn)["t", 1]), hr_sup_con_nota = exp(confint(cn)["t", 2]),
    hr_p_con_nota = summary(cn)$coefficients["t", "Pr(>|z|)"],
    logrank_rol_p = pchisq(lr_rol$chisq, length(lr_rol$n) - 1, lower.tail = FALSE),
    logrank_tipo_p = pchisq(lr_tipo$chisq, length(lr_tipo$n) - 1, lower.tail = FALSE),
    celdas_con_nota_sin_fecha_global = sin_fecha)
}
KM <- do.call(rbind, K); CT <- do.call(rbind, C)
write.csv(KM, file.path(DIR_ST, "tablas/g06_km_curvas.csv"), row.names = FALSE)
write.csv(CT, file.path(DIR_ST, "tablas/g06_contrastes.csv"), row.names = FALSE)
# curva diaria completa para la figura (agregada)
dd <- list()
for (marco in c("P5", "P8")) {
  meds <- if (marco == "P5") P5 else P8
  d <- c0[c0$medio %in% meds & c0$fecha >= as.Date(if (marco == "P5") "2022-01-01" else "2023-10-01"), ]
  v <- do.call(rbind, lapply(split(d, d$id_victima), function(x) { e <- any(x$ev == 1)
    data.frame(anio = x$anio[1], rol = x$rol[1], dia = if (e) min(x$dia[x$ev == 1]) else 21, ev = as.integer(e)) }))
  for (g in c("rol", "anio")) {
    s <- survfit(as.formula(paste("Surv(dia, ev) ~", g)), data = v)
    ss <- summary(s, times = 0:21, extend = TRUE)
    dd[[length(dd) + 1]] <- data.frame(marco = marco, unidad = "victima", por = g, grupo = sub("^[^=]*=", "", as.character(ss$strata)),
                                       dia = ss$time, pct = 100 * (1 - ss$surv), inf = 100 * (1 - ss$upper), sup = 100 * (1 - ss$lower), n = ss$n.risk)
  }
  s <- survfit(Surv(dia, ev) ~ tipo, data = d); ss <- summary(s, times = 0:21, extend = TRUE)
  dd[[length(dd) + 1]] <- data.frame(marco = marco, unidad = "celda", por = "tipo", grupo = sub("^[^=]*=", "", as.character(ss$strata)),
                                     dia = ss$time, pct = 100 * (1 - ss$surv), inf = 100 * (1 - ss$upper), sup = 100 * (1 - ss$lower), n = ss$n.risk)
}
write.csv(do.call(rbind, dd), file.path(DIR_ST, "tablas/g06_km_diaria.csv"), row.names = FALSE)
options(width = 250); print(format(CT, digits = 3)); print(KM[KM$dia %in% c(0, 1, 3, 7, 21), ])
