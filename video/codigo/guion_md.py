"""Escribe ..\\GUION.md desde guion.json: locución, subtítulo, tiempos y fuente de cada cifra.
Uso: python -I -X utf8 guion_md.py"""
import json, os

A = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(A, "guion.json"), encoding="utf-8"))
INI, t_ = {}, 0.0
for e in G["escenas"]:
    INI[e["clave"]] = t_; t_ += e["dur"]
TOT = t_
mmss = lambda x: f"{int(x // 60)}:{x % 60:05.2f}".replace(".", ",")
sinc = "sincronizados con la voz" in G.get("nota", "")
L = ["# Guion del video v5.1: «¿Qué muertes son noticia?»", "",
     f"Duración: {mmss(TOT)} (" + f"{TOT:.1f}".replace(".", ",") + " s)" + (". Tiempos medidos sobre la voz." if sinc else
     ". **Tiempos provisionales** (estimados a 15 caracteres por segundo de locución): se fijan al llegar la voz con "
     "`codigo\\hacer.py voz --atempo 1.08`."), "",
     "Cambios frente a la v5 (cambio mínimo): orden de cifras del protocolo: primero 64 (15,3 %) con sus cotas (6,7 % a",
     "15,3 %); luego 53 (12,7 %, cota 17) al sumar la capa regional; 38 (9,1 %) solo como escenario acumulado de fuentes y",
     "búsqueda, sin cota propia. Frases corregidas: «44 de 156 enlaces víctima y medio»; «señales que persisten»;",
     "«aproximadamente un tercio de las notas menciona a Indepaz»; «compartir hecho se asocia más con parecerse que",
     "compartir medio»; vocabulario del conflicto con el rango de 9 a 18 puntos. Escena nueva de masacres (14 de 154; razón",
     "de odds 2,69; 3,50 en comerciales, 3,46 en regionales y 0,76 en alternativos, sin brecha). «Lo que sigue» queda con dos",
     "tarjetas. Voz: edge-tts, es-CO-GonzaloNeural (`codigo\\voz_edge.py`); solo se regeneraron las pistas que",
     "cambian (todas menos e02 y e03). En la locución, «Indepás», «pedet» y «ods» se escriben como se dicen. La pista de",
     "voz va acelerada un 8 % y cada escena dura lo que pida lo más largo entre su voz y sus animaciones.", "",
     "| Escena | Entra | Locución (lo que lee la voz) | Subtítulo | Fuente |", "|---|---|---|---|---|"]
for e in G["escenas"]:
    nom = f"{e['num']} {e['rotulo']}" if e["rotulo"] else "tarjeta final"
    if not e["frases"]:
        L.append(f"| {nom} | {mmss(INI[e['clave']])} | (sin voz) | | |")
    for k, fr in enumerate(e["frases"]):
        L.append(f"| {nom if k == 0 else ''} | {mmss(INI[e['clave']] + fr['t'])} | {fr['locucion']} | {fr['texto']} | {fr['fuente']} |")
L += ["", "## Qué muestran las escenas que cambian", "",
      "- **04 Fuentes y búsqueda.** Barras 77, 65 y 64 (lectura); 64 en verde con su cota 28; 53 con la capa regional y su",
      "  cota 17 («11 menos»); 38 con contorno punteado, «sin cota propia» («15 menos»). A la derecha, tres filas: 64, cifra del",
      "  protocolo (15,3 %; cotas de 6,7 % a 15,3 %); 53, con la capa regional (12,7 %; cota 17); 38, escenario acumulado (9,1 %;",
      "  no sustituye a 64). Al final se enmarca la fila de 64.",
      "- **05 El escenario de 38.** Igual que «Las 38» de la v5, rotulado como escenario acumulado.",
      "- **06 Límites.** «de las notas menciona a Indepaz».",
      "- **08 Cercanía.** Puntos y rótulo como enlaces víctima y medio (44 de 156); la barra del esperado entra con su frase.",
      "- **09 El texto como red.** Debajo de las barras (34 % y 16 %, con la comunidad de la figura): «diferencia: de 9 a 18",
      "  puntos, según cómo se defina el vocabulario».",
      "- **11 Masacres (nueva).** 154 puntos (masacres de 2024 y 2025), 14 en ámbar (sin nota localizada, 9,1 %; cota inferior",
      "  menos de cinco); barras de la razón de odds de tener nota frente a líder o firmante: todos 2,69, comerciales 3,50,",
      "  regionales 3,46, alternativos 0,76 con su intervalo (0,44 a 1,31) cruzando 1; «una parte de la diferencia es del",
      "  instrumento (cerca de 1,5)».",
      "- **12 Lo que sigue.** Dos tarjetas: grupos armados y registro oficial.",
      "- **13 Lo que se sostiene.** Tarjeta 1 abre con 64 y sus cotas, luego 53 (cota 17) y 38 como escenario; tarjetas 2 y 3",
      "  con las frases corregidas.", "",
      "Las demás escenas son las de la v5 (se renderizan de nuevo porque la barra de avance depende de la duración total).",
      "Nada del modelo bayesiano. Ningún nombre de víctima, titular, municipio ni fecha de un hecho.", ""]
open(os.path.join(A, "..", "GUION.md"), "w", encoding="utf-8").write("\n".join(L))
print("GUION.md", round(TOT, 1))
