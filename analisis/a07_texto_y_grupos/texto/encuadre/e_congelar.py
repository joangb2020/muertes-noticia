# e_congelar.py: congela el libro de codigos y los mensajes del encuadre (e_v1) en congelado\e_v1\ con su huella.
# Escribe sistema_A.md, sistema_B.md, esquema_A.json, esquema_B.json, e_mensaje.py (copia), HUELLAS.json y el libro
# legible LIBRO_DE_CODIGOS_e_v1.md (en encuadre\). Si ya habia un congelado distinto, lo guarda en el historial.
# Uso: python -I e_congelar.py
import datetime, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e_libro
from e_comun import AQUI, CONGELADO, OPCIONES, MODELO, PASADAS, VERSION, huella_de, sha256_archivo, digest_modelo


def libro_md():
    L = [f"# Libro de códigos del encuadre ({VERSION})", "",
         "Unidad: par nota por víctima del núcleo (once medios, 2024 y 2025) con código final 1 y cuerpo de 80 palabras o "
         "más. El modelo ve la nota (titular, entradilla y cuerpo; las notas de más de 6 500 palabras se recortan por "
         "párrafos enteros) y el nombre de la persona. No ve ficha de la lista: ni rol, ni municipio, ni fecha del hecho, ni "
         "medio, ni la palabra Indepaz como fuente de la lista.", "",
         "Codificador: qwen3:8b local por Ollama, temperatura 0, semilla fija, razonamiento apagado, salida JSON con esquema "
         f"cerrado; opciones {json.dumps(OPCIONES)}.", "",
         "Dos pasadas. A: campos de E1 a E8, opciones en el orden de abajo, párrafos numerados y un número de párrafo por "
         "campo. B: el mismo texto del libro con los campos de E8 a E1, las opciones de cada campo en orden inverso y los "
         "párrafos sin número (sin pedir párrafo). Es una reformulación equivalente: mismas definiciones, mismos valores. "
         "El acuerdo entre A y B mide cuánto depende el código de la presentación.", ""]
    for c in e_libro.CAMPOS:
        L += [f"## {c['nombre']} (`{c['clave']}`)", "", c["pregunta"], ""]
        if c.get("tipo") == "booleanos":
            L += ["Una marca sí o no por fuente:", ""]
        L += [f"- `{v}`: {d}" for v, d in c["opciones"]]
        L += ["", "Casos difíciles:", ""] + [f"- {k}" for k in c["casos"]] + [""]
    L += ["## Instrucciones generales del mensaje", "", e_libro.INTRO_COMUN, "",
          "## Regla de entrada a resultados (del diseño)", "",
          "Un campo entra si su kappa entre pasadas es 0,6 o más, sus reglas de control fallan en menos del 5 % y coincide "
          "con el adjudicador automático en el 80 % de la muestra o más; si no, va a lo que no se puede afirmar con su cifra.", ""]
    return "\n".join(L)


def main():
    os.makedirs(CONGELADO, exist_ok=True)
    sha_msg = sha256_archivo(os.path.join(AQUI, "e_mensaje.py"))
    nuevo = {}
    for p in PASADAS:
        sis, esq = e_libro.sistema(p), e_libro.esquema(p)
        nuevo[p] = {"sistema": sis, "esquema": esq, "huella": huella_de(sis, esq, OPCIONES, MODELO, sha_msg, p)}
    fh = os.path.join(CONGELADO, "HUELLAS.json")
    previo = json.load(open(fh, encoding="utf-8")) if os.path.exists(fh) else None
    if previo and all(previo["huellas"].get(p) == nuevo[p]["huella"] for p in PASADAS):
        print("sin cambios; huellas", {p: nuevo[p]["huella"] for p in PASADAS})
        return
    historial = (previo or {}).get("historial", [])
    if previo:
        historial.append({k: previo[k] for k in ("congelado", "huellas", "sha256_e_mensaje")})
    for p in PASADAS:
        open(os.path.join(CONGELADO, f"sistema_{p}.md"), "w", encoding="utf-8").write(nuevo[p]["sistema"])
        json.dump(nuevo[p]["esquema"], open(os.path.join(CONGELADO, f"esquema_{p}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    shutil.copyfile(os.path.join(AQUI, "e_mensaje.py"), os.path.join(CONGELADO, "e_mensaje.py"))
    H = {"version": VERSION, "congelado": datetime.datetime.now().isoformat(timespec="seconds"), "modelo": MODELO,
         "digest_modelo": digest_modelo(), "opciones": OPCIONES, "sha256_e_mensaje": sha_msg,
         "huellas": {p: nuevo[p]["huella"] for p in PASADAS},
         "sha256_sistema": {p: sha256_archivo(os.path.join(CONGELADO, f"sistema_{p}.md")) for p in PASADAS},
         "sha256_esquema": {p: sha256_archivo(os.path.join(CONGELADO, f"esquema_{p}.json")) for p in PASADAS},
         "historial": historial}
    json.dump(H, open(fh, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(AQUI, f"LIBRO_DE_CODIGOS_{VERSION}.md"), "w", encoding="utf-8").write(libro_md())
    print("congelado", H["congelado"], H["huellas"])


if __name__ == "__main__":
    main()
