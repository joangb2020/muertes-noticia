# Reanálisis, paso 11: figura de la distribución nula (20 000 redes, máscara simétrica) y el observado en seis contrastes:
# homofilia por hecho, por región, cercanía regional, G² de pares de medios, NODF entre víctimas y NODF entre medios.
# Coma decimal, sin título dentro de la imagen. Salida: figuras/nulos_familia.png y .pdf. Uso: Rscript 11_figura_nulos.R
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "comun", "red_comun.R"))
suppressMessages(library(ggplot2))
arch <- sort(list.files(CACHE_F9, pattern = "^nulo_simetrica_c[0-9]+\\.rds$", full.names = TRUE))
R <- lapply(arch, readRDS); esc <- do.call(rbind, lapply(R, `[[`, "esc")); obs <- R[[1]]$obs
coc <- array(unlist(lapply(R, `[[`, "coc")), c(55, 6, nrow(esc))); S <- coc[, 1, ]; mu <- rowMeans(S); ok <- apply(S, 1, sd) > 0
g2 <- function(x) { e <- mu[ok]; x <- x[ok]; 2 * sum(ifelse(x > 0, x * log(x / e), 0) - (x - e)) }
T <- read.csv(file.path(DIR_RE, "tablas", "familia_simetrica_contrastes.csv"))
pz <- function(id) { r <- T[T$id == id, ]; paste0("z = ", formatC(r$z, format = "f", digits = 1, decimal.mark = ","), "; p = ", formatC(r$p, format = "f", digits = 4, decimal.mark = ",")) }
paneles <- list(
  list("Homofilia por hecho", esc[, "hom_hecho"], obs$esc[["hom_hecho"]], pz("hom_hecho")),
  list("Homofilia por región", esc[, "hom_region"], obs$esc[["hom_region"]], pz("hom_region")),
  list("Cercanía regional (aristas en su región)", esc[, "cercania"], obs$esc[["cercania"]], pz("cercania")),
  list("G² de pares de medios", apply(S, 2, g2), g2(obs$coc[, 1]), pz("g2_v")),
  list("NODF entre víctimas", esc[, "v_nodf_col"], obs$esc[["v_nodf_col"]], pz("nodf_col_v")),
  list("NODF entre medios", esc[, "v_nodf_fil"], obs$esc[["v_nodf_fil"]], pz("nodf_fil_v")))
d <- do.call(rbind, lapply(paneles, function(p) data.frame(panel = paste0(p[[1]], "\n", p[[4]]), x = p[[2]])))
o <- do.call(rbind, lapply(paneles, function(p) data.frame(panel = paste0(p[[1]], "\n", p[[4]]), x = p[[3]])))
d$panel <- factor(d$panel, unique(d$panel)); o$panel <- factor(o$panel, levels(d$panel))
g <- ggplot(d, aes(x)) + geom_histogram(bins = 50, fill = "#b4b4b4", colour = NA) +
  geom_vline(data = o, aes(xintercept = x), colour = "#c0392b", linewidth = 0.9) +
  facet_wrap(~panel, scales = "free", ncol = 3) +
  scale_x_continuous(labels = function(v) format(v, decimal.mark = ",", big.mark = " ", trim = TRUE)) +
  labs(x = "Valor en 20 000 redes con los mismos grados (gris) y en la red observada (rojo)", y = "Redes") +
  theme_minimal(base_size = 10) + theme(panel.grid.minor = element_blank(), strip.text = element_text(hjust = 0))
dir.create(file.path(RAIZ, "analisis", "a02_red", "figuras"), showWarnings = FALSE)
ggsave(file.path(DIR_RE, "figuras", "nulos_familia.png"), g, width = 9, height = 5.6, dpi = 200, bg = "white")
ggsave(file.path(DIR_RE, "figuras", "nulos_familia.pdf"), g, width = 9, height = 5.6, device = cairo_pdf)
cat("listo\n")
