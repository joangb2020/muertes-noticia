# resumen de las replicas de estabilidad (parte A para M5; parte B.5 si existen las replicas condicionadas).
# Uso: Rscript analisis/bloques/05_resumen_boot.R m5|m2   (lee cache/boot_<x>_*.rds)
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
x <- commandArgs(TRUE)[1]
fs <- list.files(C5, sprintf("^boot_%s_.*rds$", x), full.names = TRUE)
out <- do.call(c, lapply(fs, readRDS)); out <- out[!duplicated(names(out))]
m0 <- if (x == "m5") readRDS(file.path(C5, "m5_original.rds")) else readRDS(file.path(C5, sprintf("B_%s.rds", x)))
n <- length(out); cat("replicas:", n, "\n")
av <- sapply(out, `[[`, "ari_v"); am <- sapply(out, `[[`, "ari_m")
q <- function(z) round(c(mediana = median(z), p10 = unname(quantile(z, 0.1)), p90 = unname(quantile(z, 0.9)), media = mean(z)), 3)
A <- rbind(victimas = q(av), medios = q(am)); print(A)
write.csv(data.frame(nivel = rownames(A), A, replicas = n), file.path(DIR_BLOQUES, sprintf("A_%s_ari.csv", x)), row.names = FALSE)
kb <- table(paste(sapply(out, `[[`, "kv"), "x", sapply(out, `[[`, "km"))); print(kb)
write.csv(data.frame(bloques_victimas_x_medios = names(kb), replicas = as.integer(kb)), file.path(DIR_BLOQUES, sprintf("A_%s_numero_bloques.csv", x)), row.names = FALSE)
J <- sapply(out, function(o) junto_medios(m0$cl_medio, o$cl_medio)["todos", ])
P <- sapply(out, function(o) junto_medios(m0$cl_medio, o$cl_medio)["prop", ])
S <- sapply(out, function(o) junto_medios(m0$cl_medio, o$cl_medio)["solo_sigue_solo", ])
T <- data.frame(medio = d$medios, bloque_original = m0$cl_medio,
  prop_replicas_junto_a_todos = round(rowMeans(J), 3), prop_media_companeros = round(rowMeans(P), 3),
  prop_sigue_solo = round(rowMeans(S), 3),
  prop_bloque_identico = round(rowMeans(sapply(out, function(o) sapply(seq_along(m0$cl_medio), function(j)
    all((o$cl_medio == o$cl_medio[j]) == (m0$cl_medio == m0$cl_medio[j]))))), 3))
hv <- match(c("heraldo", "vanguardia"), d$medios)
cat("heraldo y vanguardia en el mismo bloque, proporcion de replicas:", mean(sapply(out, function(o) o$cl_medio[hv[1]] == o$cl_medio[hv[2]])), "\n")
cat("particion de medios identica a la original:", mean(sapply(out, function(o) ari(m0$cl_medio, o$cl_medio) == 1)), "\n")
print(T)
write.csv(T, file.path(DIR_BLOQUES, sprintf("A_%s_medios_junto.csv", x)), row.names = FALSE)
cat("segundos por replica (mediana):", median(sapply(out, `[[`, "seg")), "\n")
