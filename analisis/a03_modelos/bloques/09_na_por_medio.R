# celdas sin observar por medio y particion de medios con las NA rellenadas con 1
source(file.path(Sys.getenv("MN_REPO", "."), "analisis", "a03_modelos", "bloques", "00_comun.R"))
m0 <- readRDS(file.path(C5, "B_m2.rds"))
na <- colSums(d$M); R0 <- d$Y; R0[d$M] <- 0L
T <- data.frame(medio = d$medios, sin_observar = na, notas = colSums(R0), bloque_m2_con_NA = m0$cl_medio)
Yr <- d$Y; Yr[d$M] <- 1L; set.seed(55); fr <- ajusta_sbm(Yr, list(m0$X))
T$bloque_m2_NA_como_1 <- fr$memberships$medio
print(T, row.names = FALSE); cat("bloques con NA como 1:", fr$nbBlocks, "\n")
write.csv(T, file.path(DIR_BLOQUES, "B_m2_sin_observar_por_medio.csv"), row.names = FALSE)
