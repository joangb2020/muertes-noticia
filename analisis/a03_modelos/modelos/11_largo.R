# cadena larga de B2h (60 000 iteraciones, 10 000 de calentamiento, una de cada 25) para subir el tamaño
# efectivo mínimo. Uso: Rscript analisis/modelos/11_largo.R <cadena>
MODO_HECHO <- "ninguno"
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "05b_bayes_hecho.R"))
k <- as.integer(commandArgs(TRUE)[1]); yh <- as.vector(agrega(d$Y))
g <- gibbs(yh, Xd, ivh, seq_len(H), c(87, 1), con_hecho = FALSE, n_iter = 60000, n_warm = 10000, thin = 25, semilla = 500 + k, I = H, peso = nvh)
saveRDS(g, file.path(CACHE, paste0("bayes_B2h_largo_", k, ".rds")))
