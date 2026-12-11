# Reanálisis, paso 04: ¿muestrea el curveball restringido (c04_paso) de forma uniforme con celdas sin observar fijas?
# (a) Contraejemplo enumerable: 3 medios, 3 nodos, cada nodo observado por dos medios (un lazo sin cuerdas de grado 3).
#     Hay dos matrices con esos márgenes; el curveball no puede pasar de una a otra (no es irreducible).
# (b) Casos pequeños enumerables al azar (4 medios por 7 nodos, máscara al azar): se enumeran todas las matrices con los
#     márgenes y la máscara, se corre el curveball 200 000 pasos y se compara la frecuencia de cada matriz con la uniforme
#     (ji cuadrado), y se cuenta si alguna matriz del conjunto nunca se visitó. Se registra si la máscara tiene lazos sin
#     cuerdas de grado 3 o más (c04_dc_lazos, copiado de nulo_dos_cadenas.R).
# (c) Datos reales, máscara simétrica: la cadena de lazos sin cuerdas (c04_dc_cadena, copia literal, que sí conecta el
#     conjunto) con 2 000 réplicas frente a las 20 000 del curveball, en los estadísticos de la víctima como nodo y la cercanía.
# Uso: Rscript 04_mezcla_nulo.R   Semillas anotadas abajo.
source("<raiz_de_trabajo>/<carpeta_de_estudios>/reanalisis/comun.R")
src <- readLines(file.path(MN, "entrega_v13/calculo/c04/nulo_dos_cadenas.R"), encoding = "UTF-8")
ini <- grep("^c04_dc_lazos <- function", src); fin <- grep("^c04_dc_version <-", src) - 1
eval(parse(text = src[ini:fin]))                                   # c04_dc_lazos y c04_dc_cadena, sin cambios
clave <- function(X) paste(as.integer(X), collapse = "")
enumera <- function(Y) {                                           # todas las matrices 0/1 con los márgenes y la máscara de Y
  O <- !is.na(Y); Y0 <- Y; Y0[!O] <- 0; r <- rowSums(Y0); cs <- colSums(Y0)
  opciones <- lapply(seq_len(nrow(Y)), function(i) { p <- which(O[i, ]); if (r[i] == 0) list(integer(0)) else if (length(p) == r[i]) list(p) else combn(p, r[i], simplify = FALSE) })
  out <- character(0)
  rec <- function(i, X) { if (i > nrow(Y)) { if (all(colSums(X) == cs)) out <<- c(out, clave(X)); return(invisible()) }
    for (s in opciones[[i]]) { Z <- X; Z[i, s] <- 1; if (all(colSums(Z) <= cs)) rec(i + 1, Z) } }
  rec(1, matrix(0, nrow(Y), ncol(Y))); out
}
corre_curveball <- function(Y, pasos, semilla) { set.seed(semilla); O <- !is.na(Y); X <- Y; X[!O] <- 0
  v <- character(pasos); for (t in seq_len(pasos)) { X <- c04_paso(X, O); v[t] <- clave(X) }; v }
cat("== (a) contraejemplo de grado 3\n")
Y <- matrix(NA_real_, 3, 3); Y[1, 1] <- 1; Y[2, 1] <- 0; Y[2, 2] <- 1; Y[3, 2] <- 0; Y[3, 3] <- 1; Y[1, 3] <- 0
E <- enumera(Y); v <- corre_curveball(Y, 10000, 1)
cat("matrices con esos márgenes y máscara:", length(E), "; visitadas por el curveball en 10 000 pasos:", length(unique(v)), "\n")
cat("lazos sin cuerdas de grado 3 o más:", sum(attr(c04_dc_lazos(!is.na(Y)), "cuenta")[, "lazos"]), "\n")
cat("\n== (b) casos pequeños al azar (4 x 7, 25 % sin observar), semillas 1 a 30\n")
res <- list()
for (s in 1:30) {
  set.seed(1000 + s); Y <- matrix(rbinom(28, 1, 0.4), 4, 7); Y[matrix(runif(28) < 0.25, 4, 7)] <- NA
  E <- enumera(Y); if (length(E) < 3) next
  v <- corre_curveball(Y, 200000, 2000 + s)[seq(1000, 200000, 20)]
  f <- table(factor(v, levels = E)); ch <- suppressWarnings(chisq.test(f))
  nl <- sum(attr(c04_dc_lazos(!is.na(Y)), "cuenta")[, "lazos"])
  res[[length(res) + 1]] <- data.frame(semilla = s, matrices = length(E), no_visitadas = sum(f == 0), lazos_grado3_o_mas = nl,
                                       ji2 = unname(ch$statistic), gl = unname(ch$parameter), p = ch$p.value)
}
T <- do.call(rbind, res); print(T, row.names = FALSE)
cat("casos:", nrow(T), "; con lazos de grado 3 o más:", sum(T$lazos_grado3_o_mas > 0), "; con matrices no visitadas:", sum(T$no_visitadas > 0),
    "; de ellos con lazos:", sum(T$no_visitadas > 0 & T$lazos_grado3_o_mas > 0), "; p < 0,01 entre los que lo visitan todo:", sum(T$p[T$no_visitadas == 0] < 0.01), "\n")
write.csv(T, file.path(DIR_RE, "tablas", "04_mezcla_enumerable.csv"), row.names = FALSE)

cat("\n== (c) datos reales, máscara simétrica: cadena de lazos sin cuerdas frente al curveball\n")
d <- carga_nucleo(); V <- d$V; Y <- mascara_simetrica(d$Y, V); tipo <- unname(TIPO_MEDIO[rownames(Y)])
en_region <- matrix(0, 11, nrow(V)); for (m in names(SEDE_REGION)) en_region[match(m, rownames(Y)), ] <- V$region == SEDE_REGION[[m]]
atr <- list(hecho = V$id_hecho, region = V$region)
eq <- lapply(atr, function(x) { M <- outer(x, x, "=="); M[upper.tri(M)] })
partes <- lapply(c(2024, 2025), function(a) Y[, V$anio == a, drop = FALSE])
lz <- lapply(partes, function(P) attr(c04_dc_lazos(!is.na(P)), "cuenta"))
cat("lazos sin cuerdas de grado 3 o más por año:", vapply(lz, function(x) sum(x[-(1:2), "lazos"]), 0), "\n")
t0 <- Sys.time()
cad <- lapply(seq_along(partes), function(k) c04_dc_cadena(partes[[k]], 2000, semilla = 20261411 + 10 * k))
est <- t(vapply(seq_len(2000), function(b) { X <- cbind(cad[[1]]$reps[[b]], cad[[2]]$reps[[b]]); X[is.na(X)] <- 0
  e <- c04_estad(X, tipo); h <- homof_rapida(X, eq)
  c(v_nodf = e[["nodf"]], v_nodf_fil = e[["nodf_fil"]], v_solo_alt = e[["solo_alt"]], hom_hecho = h[["hecho"]], hom_region = h[["region"]], cercania = sum(X * en_region)) }, numeric(6)))
cat("segundos:", round(as.numeric(Sys.time() - t0, units = "secs")), "; aceptadas grado 2 y lazos:", paste(Reduce(`+`, lapply(cad, `[[`, "pasos")), collapse = " "), "\n")
arch <- list.files(file.path(DIR_RE, "cache"), pattern = "^nulo_simetrica_c[0-9]+\\.rds$", full.names = TRUE)
cb <- do.call(rbind, lapply(arch, function(f) readRDS(f)$esc)); ob <- readRDS(arch[1])$obs$esc
cmp <- do.call(rbind, lapply(colnames(est), function(k) { a <- est[, k]; b <- cb[, k]
  ee <- function(x, l = 20) { n <- length(x) %/% l; sd(colMeans(matrix(x[seq_len(n * l)], n))) / sqrt(l) }
  data.frame(estadistico = k, observado = ob[[k]], media_lazos = mean(a), ee_lazos = ee(a), media_curveball = mean(b), ee_curveball = ee(b),
             dif_en_errores = (mean(a) - mean(b)) / sqrt(ee(a)^2 + ee(b)^2), de_lazos = sd(a), de_curveball = sd(b),
             p_lazos = p_mc(a, ob[[k]]), p_curveball = p_mc(b, ob[[k]]), ks_p = suppressWarnings(ks.test(a, b)$p.value)) }))
print(format(cmp, digits = 4), row.names = FALSE)
write.csv(cmp, file.path(DIR_RE, "tablas", "04_mezcla_lazos_frente_curveball.csv"), row.names = FALSE)
