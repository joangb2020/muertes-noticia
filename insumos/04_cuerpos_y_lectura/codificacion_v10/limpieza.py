# limpieza.py: papel de cada parrafo extraido (cuerpo, pie, insercion, relacionado, redes, autor, legal, muro, ia, plantilla).
# Reglas de texto revisadas sobre las cachés de la v9 (detectores de lc02 de la revision) mas plantillas por frecuencia
# dentro de cada medio (un parrafo identico en 5 o mas notas del mismo medio y en al menos el 1 % de ellas).
import re
from cv_comun import norm, huella

_REL = re.compile(r"^(lea|lea tambien|lea ademas|le puede interesar|le recomendamos|le podria interesar|te puede interesar|vea tambien|"
                  r"vea ademas|mire tambien|siga leyendo|tambien puede leer|puede leer|lee tambien|recomendado|recomendados|mas noticias|"
                  r"noticias relacionadas|relacionado|relacionada|en contexto|escuche|escuche tambien|ver mas|tambien le puede interesar|"
                  r"otras noticias|articulos relacionados|le sugerimos|recomendamos|vea|mas informacion)\b\s*[:|\-]?")
_REDES = re.compile(r"whatsapp|google news|siganos|siguenos|sigue a |siga a |suscribase|suscribete|unase a|unete a|canal de telegram|"
                    r"newsletter|reciba las noticias|recibe las noticias|encuentre mas noticias|descargue la app|descarga la app|"
                    r"activa las notificaciones|nuestro canal|nuestras redes|en youtube|en tiktok|en instagram|en facebook|en x \(|"
                    r"haga clic aqui|click aqui|escuche la emisora|escuche en vivo")
_INSERCION = re.compile(r"pic twitter com|https t co|\(@\w+\)|^@\w+|ver esta publicacion en instagram|a post shared by|view this post|"
                        r"publicacion compartida por|twitter com/|instagram com/p/|youtube com/watch")
_PIE = re.compile(r"^(foto|fotos|imagen|imagenes|credito|creditos|archivo|video|ilustracion|captura de pantalla)\s*[:\-]|"
                  r"\((foto|archivo|cortesia|captura|imagen)[^)]*\)\s*$|foto (de )?archivo|foto cortesia|foto tomada de|captura de video")
_LEGAL = re.compile(r"todos los derechos reservados|prohibida su reproduccion|las opiniones expresadas|politica de privacidad|"
                    r"terminos y condiciones|^copyright|^©")
_IA = re.compile(r"inteligencia artificial.{0,60}(redact|escrit|generad|asistid)|(redactad|generad|escrit|asistid)\w* (con|por) (ayuda de )?(una )?inteligencia artificial")
_MURO = re.compile(r"contenido exclusivo para suscriptores|exclusivo para suscriptores|suscribete para (continuar|seguir) leyendo|"
                   r"suscribase para (continuar|seguir) leyendo|para (continuar|seguir) leyendo|ya eres suscriptor|ya es suscriptor|"
                   r"inicia sesion para (continuar|leer)|inicie sesion para|este contenido es exclusivo|hazte suscriptor|"
                   r"accede a este contenido|desbloquea este contenido")


def papel(p, autor="", pie_img=""):
    """Papel de un parrafo por reglas (sin la regla de frecuencia, que se aplica aparte)."""
    t = norm(p); nw = len(t.split())
    if not t:
        return "vacio"
    if _MURO.search(t) and nw < 60:
        return "muro"
    if _LEGAL.search(t) and nw < 60:
        return "legal"
    if _IA.search(t) and nw < 60:
        return "ia"
    if _REL.match(t) and nw < 40:
        return "relacionado"
    if _REDES.search(t) and nw < 45:
        return "redes"
    if _INSERCION.search(t) and nw < 80:
        return "insercion"
    if (pie_img and t == norm(pie_img)) or (_PIE.search(t) and nw < 35):
        return "pie"
    if autor and nw <= 12 and (t == norm(autor) or t.startswith("por " + norm(autor)[:12])):
        return "autor"
    if nw <= 8 and t.startswith("por ") and not t.endswith(("asesinato", "homicidio")):
        return "autor"
    return "cuerpo"


def etiquetar(parrafos, autor="", pie_img="", plantillas=frozenset()):
    """Lista de dicts {t, papel}. plantillas: conjunto de huellas de parrafos de plantilla del medio."""
    out = []
    for p in parrafos:
        pa = papel(p, autor, pie_img)
        if pa == "cuerpo" and huella(p) in plantillas:
            pa = "plantilla"
        out.append({"t": p, "papel": pa})
    # titulares de otras notas pegados tras "lea tambien": un parrafo corto sin punto final justo despues de un relacionado
    for i in range(1, len(out)):
        if out[i]["papel"] == "cuerpo" and out[i - 1]["papel"] == "relacionado":
            t = out[i]["t"].strip()
            if len(t.split()) <= 22 and not t.endswith((".", ":", '"', "”")):
                out[i]["papel"] = "relacionado"
    return out
