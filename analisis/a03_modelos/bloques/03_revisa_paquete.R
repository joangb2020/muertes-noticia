# como trata sbm las covariables de celda y las NA (lectura del codigo del paquete instalado).
suppressMessages(library(sbm))
f <- deparse(sbm:::BipartiteSBM_fit$public_methods$optimize)
cat(f[grep("covar|blockmodels|BM_|fast|NA", f)], sep = "\n")
cat("\n---- clases de blockmodels con covariables\n")
print(grep("covariates", ls(asNamespace("blockmodels")), value = TRUE))
g <- capture.output(print(getRefClass("LBM_bernoulli_covariates_fast", where = asNamespace("blockmodels"))$methods()))
x <- ls(asNamespace("blockmodels"))
cat(grep("bernoulli_covariates", x, value = TRUE), sep = "\n")
