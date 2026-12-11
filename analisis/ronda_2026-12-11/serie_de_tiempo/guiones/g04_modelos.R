# g04: ¿cambió algo en el tiempo? Modelos por celda (binomial, efectos fijos de medio, errores agrupados por hecho) y por
# víctima (sin nota), en el panel largo P5 (2022-01 a 2026-09) y el panel ancho P8 (2023-10 a 2026-09), con la
# sensibilidad del instrumento común (y_comun) y del P6 (con El Espectador).
# Entradas: datos_LOCAL/celdas_serie_LOCAL.csv y victimas_serie_LOCAL.csv. Salidas: tablas/g04_*.csv (solo coeficientes y
# contrastes). Semilla fija (no hay azar salvo en nada; se deja por regla).
set.seed(20261211)
suppressPackageStartupMessages({ library(sandwich); library(lmtest); library(splines) })
DIR_ST <- "<raiz_de_trabajo>/<carpeta_de_estudios>/serie_de_tiempo"
c0 <- read.csv(file.path(DIR_ST, "datos_LOCAL/celdas_serie_LOCAL.csv"), encoding = "UTF-8")
c0$fecha <- as.Date(c0$fecha)
c0 <- c0[c0$fecha < as.Date("2026-10-01"), ]
c0$t <- as.numeric(c0$fecha - as.Date("2022-01-01")) / 365.25          # años desde 2022-01-01
c0$anio_f <- factor(c0$anio)
c0$multi <- as.integer(c0$victimas_hecho > 1)
c0$mes_n <- as.integer(format(c0$fecha, "%m"))
c0$s1 <- sin(2 * pi * c0$mes_n / 12); c0$c1 <- cos(2 * pi * c0$mes_n / 12)
c0$region <- factor(c0$region); c0$rol <- factor(c0$rol, levels = c("Líder", "Firmante"))
c0$lvol <- log1p(c0$vol_mes)

P5 <- c("blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta")
MARCOS <- list(
  P5  = list(m = P5, desde = "2022-01-01", y = "y"),
  P5c = list(m = P5, desde = "2022-01-01", y = "y_comun"),
  P4  = list(m = setdiff(P5, "vanguardia"), desde = "2022-01-01", y = "y"),   # sin el medio que mueve la serie
  P6  = list(m = c(P5, "espectador"), desde = "2022-01-01", y = "y"),
  P8  = list(m = c(P5, "caracol", "infobae", "lasilla"), desde = "2023-10-01", y = "y"),
  P8c = list(m = c(P5, "caracol", "infobae", "lasilla"), desde = "2023-10-01", y = "y_comun"),
  P7s = list(m = setdiff(c(P5, "caracol", "lasilla"), ""), desde = "2023-10-01", y = "y"))   # P8 sin Infobae

ajusta <- function(f, d) {
  m <- glm(f, family = binomial, data = d)
  V <- vcovCL(m, cluster = ~id_hecho, type = "HC0")
  list(m = m, V = V)
}
wald <- function(a, terms) {   # Wald agrupado por hecho para un conjunto de coeficientes
  b <- coef(a$m); b <- b[!is.na(b)]; i <- intersect(grep(terms, names(b), value = TRUE), rownames(a$V))
  if (!length(i)) return(c(chi2 = NA, gl = 0, p = NA))
  x <- as.numeric(t(b[i]) %*% solve(a$V[i, i, drop = FALSE]) %*% b[i])
  c(chi2 = x, gl = length(i), p = pchisq(x, length(i), lower.tail = FALSE))
}
or_ic <- function(a, nm) { b <- unname(coef(a$m)[nm]); s <- sqrt(a$V[nm, nm]); c(or = exp(b), inf = exp(b - 1.96 * s), sup = exp(b + 1.96 * s), p = 2 * pnorm(-abs(b / s))) }

res_contr <- list(); res_anio <- list(); res_quiebre <- list(); res_vict <- list()
for (nm in names(MARCOS)) {
  M <- MARCOS[[nm]]
  d <- c0[c0$medio %in% M$m & c0$fecha >= as.Date(M$desde), ]
  d$yy <- d[[M$y]]; d <- d[!is.na(d$yy), ]
  d$medio <- factor(d$medio); d$anio_f <- droplevels(d$anio_f)
  base <- "yy ~ medio + rol + region + multi"
  a0 <- ajusta(as.formula(base), d)
  aL <- ajusta(as.formula(paste(base, "+ t")), d)
  aA <- ajusta(as.formula(paste(base, "+ anio_f")), d)
  aS <- ajusta(as.formula(paste(base, "+ ns(t, df = 4)")), d)
  aE <- ajusta(as.formula(paste(base, "+ ns(t, df = 4) + s1 + c1")), d)
  aV <- ajusta(as.formula(paste(base, "+ ns(t, df = 4) + lvol:medio")), d)
  aU <- ajusta(yy ~ medio + anio_f, d)                                       # sin composición
  aR <- ajusta(as.formula(paste(base, "+ anio_f + anio_f:rol")), d)          # año por rol
  aT <- ajusta(as.formula(paste(base, "+ anio_f + anio_f:tipo")), d)         # año por tipo de medio
  aW <- ajusta(as.formula(paste(base, "+ ns(t, df = 4) + ventana_electoral")), d)
  tL <- or_ic(aL, "t")
  res_contr[[nm]] <- data.frame(marco = nm, celdas = nrow(d), notas = sum(d$yy), victimas = length(unique(d$id_victima)),
    hechos = length(unique(d$id_hecho)),
    or_tendencia_anual = tL[["or"]], or_inf = tL[["inf"]], or_sup = tL[["sup"]], p_tendencia = tL[["p"]],
    chi2_anio = wald(aA, "^anio_f")[["chi2"]], gl_anio = wald(aA, "^anio_f")[["gl"]], p_anio = wald(aA, "^anio_f")[["p"]],
    chi2_spline = wald(aS, "^ns\\(t")[["chi2"]], p_spline = wald(aS, "^ns\\(t")[["p"]],
    chi2_estacion = wald(aE, "^(s1|c1)$")[["chi2"]], p_estacion = wald(aE, "^(s1|c1)$")[["p"]],
    p_anio_por_rol = wald(aR, "(^anio_f.*:rol|^rol.*:anio_f)")[["p"]], p_anio_por_tipo = wald(aT, "(^anio_f.*:tipo|^tipo.*:anio_f)")[["p"]],
    or_ventana_electoral = or_ic(aW, "ventana_electoral")[["or"]], p_ventana_electoral = or_ic(aW, "ventana_electoral")[["p"]],
    p_spline_con_volumen = wald(aV, "^ns\\(t")[["p"]],
    aic_nada = AIC(a0$m), aic_lineal = AIC(aL$m), aic_anio = AIC(aA$m), aic_spline = AIC(aS$m))
  # efectos por año: con y sin composición (cambia la cobertura o cambia quién muere)
  for (lab in c("ajustado", "sin_composicion")) {
    a <- if (lab == "ajustado") aA else aU
    for (k in grep("^anio_f", names(coef(a$m)), value = TRUE)) {
      o <- or_ic(a, k)
      res_anio[[length(res_anio) + 1]] <- data.frame(marco = nm, modelo = lab, anio = sub("anio_f", "", k),
                                                     or = o[["or"]], inf = o[["inf"]], sup = o[["sup"]], p = o[["p"]])
    }
  }
  # barrido de quiebre: un escalón en cada frontera de trimestre, recortando 15 % por cada lado
  qs <- seq(as.Date(M$desde), as.Date("2026-07-01"), by = "quarter")
  rango <- range(d$t); cand <- qs[(as.numeric(qs - as.Date("2022-01-01")) / 365.25) > rango[1] + 0.15 * diff(rango) &
                                   (as.numeric(qs - as.Date("2022-01-01")) / 365.25) < rango[2] - 0.15 * diff(rango)]
  for (q in as.list(cand)) {
    d$esc <- as.integer(d$fecha >= q)
    a <- ajusta(as.formula(paste(base, "+ t + esc")), d)   # escalón sobre la tendencia lineal
    o <- or_ic(a, "esc"); z <- log(o[["or"]]) / sqrt(a$V["esc", "esc"])
    res_quiebre[[length(res_quiebre) + 1]] <- data.frame(marco = nm, quiebre = format(q), or_escalon = o[["or"]],
                                                         inf = o[["inf"]], sup = o[["sup"]], wald = z^2)
  }
  # por víctima: sin nota (cota alta: sin uno entre lo observado), logística con los mismos controles
  g <- aggregate(cbind(yy, n = 1) ~ id_victima + id_hecho + anio_f + t + rol + region + multi, data = d, FUN = sum)
  g$sin <- as.integer(g$yy == 0)
  b <- glm(sin ~ anio_f + rol + region + multi + n, family = binomial, data = g)
  Vb <- vcovCL(b, cluster = ~id_hecho, type = "HC0")
  bl <- glm(sin ~ t + rol + region + multi + n, family = binomial, data = g)
  Vl <- vcovCL(bl, cluster = ~id_hecho, type = "HC0")
  i <- grep("^anio_f", names(coef(b)))
  x <- as.numeric(t(coef(b)[i]) %*% solve(Vb[i, i]) %*% coef(b)[i])
  res_vict[[nm]] <- data.frame(marco = nm, victimas = nrow(g), sin_nota = sum(g$sin),
    or_tendencia_anual = exp(coef(bl)["t"]), inf = exp(coef(bl)["t"] - 1.96 * sqrt(Vl["t", "t"])),
    sup = exp(coef(bl)["t"] + 1.96 * sqrt(Vl["t", "t"])), p_tendencia = 2 * pnorm(-abs(coef(bl)["t"] / sqrt(Vl["t", "t"]))),
    chi2_anio = x, gl = length(i), p_anio = pchisq(x, length(i), lower.tail = FALSE))
}
T1 <- do.call(rbind, res_contr); T2 <- do.call(rbind, res_anio); T3 <- do.call(rbind, res_quiebre); T4 <- do.call(rbind, res_vict)
T3$supera_andrews_5 <- T3$wald > 8.85   # valor crítico sup-Wald, una restricción, recorte 15 % (Andrews, 1993)
write.csv(T1, file.path(DIR_ST, "tablas/g04_contrastes.csv"), row.names = FALSE)
write.csv(T2, file.path(DIR_ST, "tablas/g04_efectos_anio.csv"), row.names = FALSE)
write.csv(T3, file.path(DIR_ST, "tablas/g04_barrido_quiebre.csv"), row.names = FALSE)
write.csv(T4, file.path(DIR_ST, "tablas/g04_sin_nota_victima.csv"), row.names = FALSE)
# ¿quién cambia? Tendencia por medio, cada uno en las celdas que tiene observadas (regla de catálogo incluida), desde
# 2022-01 o desde que su archivo es usable, con los mismos controles.
T5 <- do.call(rbind, lapply(sort(unique(c0$medio)), function(md) {
  d <- c0[c0$medio == md & !is.na(c0$y), ]
  if (sum(d$y) < 10) return(NULL)
  a <- ajusta(y ~ rol + region + multi + t, d); o <- or_ic(a, "t")
  data.frame(medio = md, desde = format(min(d$fecha)), celdas = nrow(d), notas = sum(d$y), tasa = mean(d$y),
             or_anual = o[["or"]], inf = o[["inf"]], sup = o[["sup"]], p = o[["p"]])
}))
write.csv(T5, file.path(DIR_ST, "tablas/g04_tendencia_por_medio.csv"), row.names = FALSE)
print(format(T5, digits = 3))
options(width = 250)
print(format(T1, digits = 3)); print(format(T2, digits = 3)); print(format(T4, digits = 3))
print(do.call(rbind, lapply(split(T3, T3$marco), function(x) x[which.max(x$wald), ])))
