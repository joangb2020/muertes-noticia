# Reanálisis, paso 00: comprueba que la matriz armada desde la base reproduce el núcleo (418 víctimas, 1 075 unos, 3 268 ceros,
# 255 sin observar, 64 sin nota) y cuenta las celdas de El Heraldo de 2024 antes del 6 de septiembre (control de la revisión metodológica: 33 con nota,
# 0 en cero, 110 sin observar). Solo agregados. Uso: Rscript 00_control_datos.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))
d <- carga_nucleo(); Y <- d$Y; V <- d$V
cat("victimas", ncol(Y), " hechos", length(unique(V$id_hecho)), " unos", sum(Y == 1, na.rm = TRUE), " ceros", sum(Y == 0, na.rm = TRUE),
    " sin observar", sum(is.na(Y)), " sin nota", sum(colSums(Y == 1, na.rm = TRUE) == 0), "\n")
k <- V$anio == 2024 & V$fecha < FECHA_HERALDO
h <- Y["heraldo", k]
cat("Heraldo 2024 antes del 6-sep: victimas", sum(k), " con nota", sum(h == 1, na.rm = TRUE), " cero", sum(h == 0, na.rm = TRUE), " sin observar", sum(is.na(h)), "\n")
cat("  de las con nota, Caribe:", sum(h == 1 & V$region[k] == "Caribe", na.rm = TRUE), "\n")
h2 <- Y["heraldo", !k]
cat("Heraldo resto: con nota", sum(h2 == 1, na.rm = TRUE), " cero", sum(h2 == 0, na.rm = TRUE), " sin observar", sum(is.na(h2)), "\n")
Ys <- mascara_simetrica(Y, V)
cat("Mascara simetrica: unos", sum(Ys == 1, na.rm = TRUE), " ceros", sum(Ys == 0, na.rm = TRUE), " sin observar", sum(is.na(Ys)),
    " sin nota", sum(colSums(Ys == 1, na.rm = TRUE) == 0), "\n")
cat("grado de los medios (actual):\n"); print(rowSums(Y == 1, na.rm = TRUE))
cat("grado de los medios (simetrica):\n"); print(rowSums(Ys == 1, na.rm = TRUE))
cat("regiones:\n"); print(table(V$region)); cat("roles:\n"); print(table(V$rol)); cat("sectores (num. categorias):", length(unique(V$sector)), "\n")
cat("codigos por clase:\n"); print(table(d$cod))
