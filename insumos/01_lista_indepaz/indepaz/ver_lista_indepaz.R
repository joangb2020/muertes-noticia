# ver_lista_indepaz.R
# Abre la lista de Indepaz tal como venía publicada (una fila por víctima) para mirarla en RStudio.
# Solo lee y muestra: no escribe ningún archivo.
# OJO: la tabla trae nombres. Es para mirar en esta máquina; no exportarla ni compartir capturas.
#
# Uso: abrir en RStudio y correr todo (Ctrl + Shift + Enter). Se abren pestañas con las tablas.

# ---------------------------------------------------------------------------------------------
# 1. Leer
# ---------------------------------------------------------------------------------------------
ruta <- "D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia/02_datos/crudos/indepaz/_trabajo/victimas_todas_filas.csv"

todo <- read.csv(ruta, fileEncoding = "UTF-8-BOM", colClasses = "character",
                 na.strings = "", check.names = FALSE)

cat("Filas leídas:", nrow(todo), " | columnas:", ncol(todo), "\n")

# ---------------------------------------------------------------------------------------------
# 2. Separar lo que venía en la lista de lo que derivamos nosotros
# ---------------------------------------------------------------------------------------------
# Lo que venía publicado por Indepaz (los nombres de columna son nuestros; el contenido es el suyo):
venia <- c(
  "n",               # número de la fila en la lista de Indepaz
  "nombre",          # nombre como lo escribe la lista
  "seudonimo",       # solo firmantes de 2016 a 2018
  "fecha_txt",       # fecha tal como venía escrita (sin corregir)
  "departamento",
  "municipio",
  "sector_raw",      # texto de la columna de sector, sin agrupar
  "cabecera_sector", # cómo se llamaba esa columna en la tabla ("Calidad", "Sector social")
  "sexo_lista",      # solo lo traen las listas de 2016 a 2019
  "responsable",     # presunto responsable; solo listas de 2016 a 2019
  "organizacion",    # pertenencia organizativa; solo listas de 2016 a 2019
  "perfil",          # excombatiente, exprisionero; solo firmantes de 2016 a 2018
  "cacep"            # organización que reportó; solo el listado de 2020
)

# De dónde salió cada fila (página o PDF de Indepaz):
origen <- c("fuente_lista", "fuente_archivo", "pagina", "anio_lista", "tipo")

# Lo mínimo que pusimos nosotros para poder ubicar la fila:
nuestro <- c("id", "anio", "rol", "fecha", "nota_fecha", "id_hecho", "victimas_hecho",
             "duplicado_de", "motivo_dup")

lista <- todo[, c(nuestro[1:3], venia, origen, nuestro[-(1:3)])]
lista$anio <- as.integer(lista$anio)
lista$fecha <- as.Date(lista$fecha)
lista <- lista[order(lista$anio, lista$rol, as.integer(lista$n)), ]
rownames(lista) <- NULL

# ---------------------------------------------------------------------------------------------
# 3. Qué trae cada año: porcentaje de filas con cada campo lleno
# ---------------------------------------------------------------------------------------------
lleno <- sapply(venia, function(col) tapply(!is.na(lista[[col]]), lista$anio, mean))
que_trae <- data.frame(anio = as.integer(rownames(lleno)),
                       filas = as.vector(table(lista$anio)),
                       round(100 * lleno), check.names = FALSE, row.names = NULL)
cat("\nPorcentaje de filas con cada campo lleno, por año:\n")
print(que_trae, row.names = FALSE)

cat("\nFilas por año y rol (tal como venían, con duplicados):\n")
print(addmargins(table(anio = lista$anio, rol = lista$rol)))

# ---------------------------------------------------------------------------------------------
# 4. El núcleo del trabajo: 2024 y 2025
# ---------------------------------------------------------------------------------------------
nucleo_bruto <- lista[lista$anio %in% c(2024, 2025), ]
nucleo <- nucleo_bruto[is.na(nucleo_bruto$duplicado_de), ]   # sin las filas retiradas por duplicado

cat("\nNúcleo 2024 y 2025: ", nrow(nucleo_bruto), " filas en la lista; ",
    sum(!is.na(nucleo_bruto$duplicado_de)), " retiradas por duplicado; quedan ",
    nrow(nucleo), " víctimas en ", length(unique(nucleo$id_hecho)), " hechos.\n", sep = "")

# Campos que Indepaz sí trae en 2024 y 2025 (los demás vienen vacíos en esos años):
campos_nucleo <- c("id", "anio", "rol", "n", "nombre", "fecha_txt", "departamento", "municipio",
                   "sector_raw", "cabecera_sector", "fuente_archivo", "fecha", "id_hecho", "victimas_hecho")
nucleo_vista <- nucleo[, campos_nucleo]

# ---------------------------------------------------------------------------------------------
# 5. Mostrar
# ---------------------------------------------------------------------------------------------
if (interactive()) {
  View(que_trae,     title = "Qué trae cada año")
  View(lista,        title = "Indepaz 2016 a 2026, completa")
  View(nucleo_vista, title = "Indepaz 2024 y 2025 (núcleo)")
}

# ---------------------------------------------------------------------------------------------
# 6. Atajos para mirar un pedazo (cambiar los valores y correr la línea)
# ---------------------------------------------------------------------------------------------
# Un año y un rol:
#   View(lista[lista$anio == 2025 & lista$rol == "Firmante", ])
# Un departamento del núcleo:
#   View(nucleo_vista[nucleo_vista$departamento == "CAUCA", ])
# Hechos con más de una víctima en el núcleo:
#   View(nucleo_vista[as.integer(nucleo_vista$victimas_hecho) > 1, ])
# Las filas retiradas por duplicado y el motivo:
#   View(lista[!is.na(lista$duplicado_de), c("id", "anio", "rol", "nombre", "fecha_txt", "municipio", "duplicado_de", "motivo_dup")])
# Fechas que hubo que interpretar:
#   table(lista$nota_fecha, lista$anio, useNA = "no")
# Cómo escribe Indepaz el sector en un año:
#   sort(table(lista$sector_raw[lista$anio == 2025]), decreasing = TRUE)
