# Paso 7 de E14, resumen: error observado frente al que predice el modelo de Rasch por simulación.
source("<raiz_de_trabajo>/articulo_2026-12/captura/guiones/r_comun.R")
aj <- readRDS(file.path(RES, "p7_rasch_completo.rds"))
fs <- list.files(RES, pattern = "^p7_sim_.*\\.csv$", full.names = TRUE)
S <- do.call(rbind, lapply(fs, read.csv))
S$error <- S$f0 - S$verdad
T <- read.csv(file.path(RES, "p3_tabla_estimadores.csv"))
Ti <- T[T$tratamiento == "i", ]
R <- do.call(rbind, lapply(split(S, S$id), function(d) {
  e <- d$error[is.finite(d$error)]
  obs <- Ti$f0[Ti$id == d$id[1]] - 64
  data.frame(id = d$id[1], simulaciones = length(e), error_sim_mediana = median(e),
             error_sim_p2_5 = unname(quantile(e, .025)), error_sim_p97_5 = unname(quantile(e, .975)),
             error_sim_media = mean(e), rel_sim_mediana = median(d$f0 / d$verdad, na.rm = TRUE),
             error_observado = obs, percentil_observado = mean(e <= obs))
}))
write.csv(R, file.path(RES, "p7_resumen.csv"), row.names = FALSE)
v <- tapply(S$verdad, S$sim, `[`, 1)
k <- 0:(length(aj$obs_k) - 1)
ajuste <- data.frame(medios = k, observado = aj$obs_k, esperado_rasch = round(aj$esp_k, 2))
write.csv(ajuste, file.path(RES, "p7_ajuste_rasch_LOCAL.csv"), row.names = FALSE)
info <- c(sigma = aj$sigma, f0_esperado_rasch = aj$f0_esperado, verdad_sim_mediana = median(v),
          verdad_sim_p2_5 = unname(quantile(v, .025)), verdad_sim_p97_5 = unname(quantile(v, .975)),
          simulaciones = length(v), prob_verdad_sim_ge_64 = mean(v >= 64))
write.csv(data.frame(clave = names(info), valor = info), file.path(RES, "p7_info.csv"), row.names = FALSE)
print(info); print(R, digits = 3); print(ajuste)
