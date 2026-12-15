# Batería de estimadores para una matriz de capturas (filas = víctimas con alguna nota o todas; 0/1).
# ic = TRUE calcula intervalos (bootstrap, perfil, delta, posterior); ic = FALSE solo puntos.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_comun.R")

ETIQ <- c(
  chao = "Chao, cota inferior", zelterman = "Zelterman", cobertura = "Cobertura de muestra (Lee y Chao)",
  jack1 = "Jackknife de orden 1", jack2 = "Jackknife de orden 2",
  M0 = "Log-lineal M0", Mt = "Log-lineal Mt", `Mh Chao` = "Log-lineal Mh Chao (cota inferior)",
  `Mh Poisson` = "Log-lineal Mh Poisson", `Mh Darroch` = "Log-lineal Mh Darroch",
  `Mth Chao` = "Log-lineal Mth Chao (= Rasch condicional, cota inferior)", `Mth Poisson` = "Log-lineal Mth Poisson",
  `Mth Darroch` = "Log-lineal Mth Darroch (= Rasch condicional, Darroch y otros 1993)",
  Mt_BIC = "Mt + pares por BIC", Mt_AIC = "Mt + pares por AIC",
  MthD_BIC = "Mth Darroch + pares por BIC", MthD_AIC = "Mth Darroch + pares por AIC",
  huggins_mt = "Mt condicional (Huggins)", rasch_ht = "Rasch con efecto aleatorio normal (verosimilitud truncada)",
  lcmcr = "Clases latentes bayesianas (LCMCR, K = 10)")

bateria <- function(Y, O = NULL, ic = TRUE, semilla = 1, loglin = TRUE, pares = TRUE, lcm = TRUE,
                    lcm_largo = TRUE, B = 500) {
  Y[is.na(Y)] <- 0
  Yc <- Y[rowSums(Y) > 0, , drop = FALSE]
  out <- list()
  add <- function(id, v, extra = "") out[[id]] <<- data.frame(id = id, f0 = v[1], lo = v[2], hi = v[3], nota = extra)
  na3 <- function(x) c(x, NA, NA)
  if (is.null(O)) {
    add("chao", if (ic) ic_chao(Yc) else na3(f0_chao(Yc)), "IC log-normal de Chao")
    for (nm in c("zelterman", "cobertura", "jack1", "jack2")) {
      fun <- switch(nm, zelterman = f0_zelterman, cobertura = f0_cobertura, jack1 = f0_jack1, jack2 = f0_jack2)
      add(nm, if (ic) boot_pseudo(Yc, fun, B = B, semilla = semilla) else na3(fun(Yc)),
          if (ic) "bootstrap de seudopoblación" else "")
    }
    if (loglin) {
      rp <- rc_puntual(Yc)
      for (i in seq_len(nrow(rp))) {
        nm <- rp$metodo[i]
        v <- if (ic) { ci <- rc_ic(Yc, nm); c(rp$f0[i], ci[2], ci[3]) } else na3(rp$f0[i])
        add(nm, v, sprintf("AIC %.1f; BIC %.1f; IC de perfil", rp$AIC[i], rp$BIC[i]))
      }
      if (pares) {
        for (b in c("Mt", "Darroch")) for (cr in c("BIC", "AIC")) {
          s <- tryCatch(selecciona_pares(Yc, b, cr), error = function(e) NULL)
          id <- paste0(if (b == "Mt") "Mt" else "MthD", "_", cr)
          if (is.null(s)) { add(id, c(NA, NA, NA), "falló"); next }
          v <- if (ic) ic_pares(s) else na3(s$f0)
          if (ic) v[1] <- s$f0
          add(id, v, paste0("pares: ", length(s$pares)))
        }
      }
    }
  }
  h1 <- tryCatch(huggins(if (is.null(O)) Yc else Y, O, rasch = FALSE), error = function(e) NULL)
  if (!is.null(h1)) add("huggins_mt", if (ic) c(h1$f0, h1$lo, h1$hi) else na3(h1$f0), "IC delta log-normal")
  h2 <- tryCatch(huggins(if (is.null(O)) Yc else Y, O, rasch = TRUE), error = function(e) NULL)
  if (!is.null(h2)) add("rasch_ht", if (ic) c(h2$f0, h2$lo, h2$hi) else na3(h2$f0),
                        sprintf("sigma %.2f%s", h2$sigma, if (h2$en_borde) " (en el borde)" else ""))
  if (lcm && is.null(O)) {
    v <- if (lcm_largo) f0_lcmcr(Yc, semilla = semilla, burnin = 20000, muestras = 5000, adelg = 20)
         else f0_lcmcr(Yc, semilla = semilla, burnin = 5000, muestras = 1000, adelg = 10)
    add("lcmcr", if (ic) v else na3(v[1]), "mediana e intervalo de credibilidad 95 %")
  }
  r <- do.call(rbind, out); rownames(r) <- NULL
  r$metodo <- ETIQ[r$id]
  r
}

combina <- function(a, b) {
  m <- merge(a, b, by = "id", suffixes = c(".a", ".b"))
  data.frame(id = m$id, f0 = m$f0.a + m$f0.b,
             lo = m$f0.a + m$f0.b - sqrt((m$f0.a - m$lo.a)^2 + (m$f0.b - m$lo.b)^2),
             hi = m$f0.a + m$f0.b + sqrt((m$hi.a - m$f0.a)^2 + (m$hi.b - m$f0.b)^2),
             nota = "suma de estratos; IC por suma de semianchos en cuadratura", metodo = ETIQ[m$id])
}
