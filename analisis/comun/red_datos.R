# Datos de la red con la máscara de la red y estadísticos ligeros (sin Louvain), para los cálculos C2 a C4.
#
# Construye, igual que analisis/a02_red/nulo_lazos/v2_02_cadena.R: la matriz medios × víctimas del núcleo con la máscara
# de la red (mascara_simetrica), su parte por año (v1 = 2024, v2 = 2025), la máscara O, los pares de víctimas del mismo
# hecho y de la misma región, y la matriz de cercanía (celdas de El Heraldo y Vanguardia con víctimas de su región).
# estad_red(X) devuelve los cinco estadísticos de la escalera con las mismas funciones del nulo de lazos:
# NODF entre víctimas y entre medios (c04_nodf), homofilia por hecho y por región (homof_rapida) y cercanía.
if (!exists("carga_nucleo")) source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))

RD <- local({
  d <- carga_nucleo(); V <- d$V; Y <- mascara_simetrica(d$Y, V)
  ordv <- c(which(V$anio == 2024), which(V$anio == 2025)); stopifnot(identical(ordv, seq_len(nrow(V))))
  eq_de <- function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] }
  en_region <- matrix(0, nrow(Y), ncol(Y), dimnames = dimnames(Y))
  for (m in names(SEDE_REGION)) en_region[m, ] <- V$region == SEDE_REGION[[m]]
  list(V = V, Y = Y, O = !is.na(Y), X = { Z <- c04_z0(Y); storage.mode(Z) <- "integer"; Z },
       anio = V$anio, eqs = list(hecho = eq_de(V$id_hecho), region = eq_de(V$region)), en_region = en_region)
})

estad_red <- function(X, eqs = RD$eqs, en_region = RD$en_region) {
  n <- c04_nodf(X); h <- homof_rapida(X, eqs)
  c(v_nodf_col = unname(n["nodf_col"]), v_nodf_fil = unname(n["nodf_fil"]), hom_hecho = unname(h["hecho"]),
    hom_region = unname(h["region"]), cercania = sum(X * en_region))
}
