# sensibilidad de la cifra a la previa de la sensibilidad Se (modelo por hecho, B2h). Previas: Beta(87; 1)
# (catálogo externo), Beta(1; 1), escéptica centrada en 0,90 (Beta(18; 2)) y en 0,80 (Beta(16; 4)). 2 cadenas de
# 24 000 (4 000 de calentamiento, una de cada 10). Las dos primeras ya están en caché (B2h y B3h).
MODO_HECHO <- "ninguno"
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "modelos", "05b_bayes_hecho.R"))
yh <- as.vector(agrega(d$Y))
previas <- list(`Beta(87; 1), catálogo externo` = "B2h", `Beta(1; 1), sin información` = "B3h",
                `Beta(18; 2), escéptica, media 0,90` = c(18, 2), `Beta(16; 4), escéptica, media 0,80` = c(16, 4))
library(posterior); filas <- list()
for (nm in names(previas)) {
  pv <- previas[[nm]]
  if (is.character(pv)) ch <- readRDS(file.path(CACHE, paste0("bayes_", pv, ".rds"))) else {
    f <- file.path(CACHE, paste0("bayes_previa_", pv[1], "_", pv[2], ".rds"))
    if (file.exists(f)) ch <- readRDS(f) else {
      ch <- lapply(1:2, function(c) gibbs(yh, Xd, ivh, seq_len(H), pv, con_hecho = FALSE, n_iter = 24000, n_warm = 4000,
                                          thin = 10, semilla = 70 + c, I = H, peso = nvh)); saveRDS(ch, f) }
  }
  Se <- cbind(ch[[1]]$Se, ch[[2]]$Se); sc <- cbind(ch[[1]]$sin_cob, ch[[2]]$sin_cob)
  filas[[nm]] <- data.frame(previa = nm, Se_media = mean(Se), Se_lo = quantile(Se, 0.025), Se_hi = quantile(Se, 0.975),
                            sin_cob = mean(sc), sin_cob_lo = quantile(sc, 0.025), sin_cob_hi = quantile(sc, 0.975),
                            pct = 100 * mean(sc) / 418, pct_lo = 100 * quantile(sc, 0.025) / 418, pct_hi = 100 * quantile(sc, 0.975) / 418,
                            rhat_Se = rhat(Se), ess_Se = ess_bulk(Se), rhat_cifra = rhat(sc), ess_cifra = ess_bulk(sc))
  print(filas[[nm]], digits = 3)
}
tab <- do.call(rbind, filas); write.csv(tab, file.path(DIR_MOD, "sensibilidad_previa_Se.csv"), row.names = FALSE); print(tab, digits = 3)
