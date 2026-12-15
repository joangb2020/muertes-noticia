# Video

Esta carpeta responde a «¿dónde está el video que resume el estudio, con qué guion y cómo se genera?».

## Qué hay

| Archivo | Qué es |
|---|---|
| `Muertes_Noticia_video.mp4` | El video, versión 5.1 con narración: 1920 x 1080, 30 cuadros, H.264 y AAC, 3 min 21,8 s. Subtítulos dibujados en cada escena, voz sintética y música generada por código |
| `subtitulos.srt` | Los mismos subtítulos aparte |
| `GUION.md` | Locución con el momento en que entra cada frase, el subtítulo, la fuente de cada cifra y qué muestra cada escena |
| `locucion.json` | El texto que lee la voz, por escena (las cifras escritas como se dicen) |
| `voz/` | Las pistas de voz de cada escena |
| `datos/agregados.json` | Agregados que dibujan las escenas: conteos y grados del núcleo, simulaciones de dos modelos sencillos, red de términos y mapa de las notas (sin identificadores) |
| `codigo/guion_base.py`, `codigo/guion.json` | Escenas, frases, locución, fuentes y tiempos |
| `codigo/escenas.py`, `codigo/estilo.py` | Las escenas en Manim (una clase por escena), paleta, tipografías y reloj de cada escena |
| `codigo/datos_video.py` | Regenera desde `datos/base` la red anónima que dibujan las escenas y comprueba con `assert` los agregados contra la base |
| `codigo/voz_edge.py` | Genera las pistas de voz desde `locucion.json` con una voz sintética en español de Colombia (servicio en línea; solo recibe el texto de la locución) |
| `codigo/sincroniza_voz.py`, `codigo/ajusta_duraciones.py` | Ajustan los tiempos de cada frase a su audio y alargan una escena si sus animaciones lo piden |
| `codigo/render.py`, `codigo/musica.py`, `codigo/montaje.py` | Render de las escenas, música, y montaje con la voz encima y la música debajo |
| `codigo/hacer.py` | Arma el video de punta a punta (`sin_voz` o `voz`) |
| `codigo/guion_md.py` | Escribe `GUION.md` |
| `codigo/revision.py`, `codigo/hoja.py`, `codigo/verifica_voz.py` | Fotogramas del video final, hoja de contacto y transcripción local del audio para comprobar que cada escena dice lo que debe |

El orden de las cifras es el del informe: primero 64 víctimas sin nota localizada bajo el protocolo (15,3 %, con sus
cotas), luego 53 con la capa regional (cota 17), y 38 (9,1 %) solo como escenario acumulado de fuentes y búsqueda, sin
cota propia.

## Datos

- La red que dibuja la escena de la red (418 puntos anónimos por 11 medios) **no se distribuye**: lleva una fila por
  víctima. Se regenera desde `datos/base` con `python -I -X utf8 video/codigo/datos_video.py`, que escribe
  `video/datos/red_anonima_LOCAL.json` (sin identificadores; el `.gitignore` la excluye) y comprueba los agregados de
  `agregados.json`. Con los agregados de esta versión, la comprobación pasa.
- Los agregados del texto de las notas salieron del corpus local (`analisis/a07_texto_y_grupos/texto/`), que no se distribuye.

## Requisitos y orden para regenerar

Python 3.14 con `manim`, `numpy`, `Pillow` y `edge-tts`; `faster-whisper` para la transcripción de control; `ffmpeg`
en la ruta; las fuentes Segoe UI, Cambria y Consolas. Los intermedios van a la carpeta de la variable de entorno
`MN_VIDEO_TMP` o a una carpeta del directorio temporal del sistema. Desde la raíz del repositorio:

1. `python -I -X utf8 video/codigo/datos_video.py` (red anónima y comprobación de agregados).
2. `python -I -X utf8 video/codigo/voz_edge.py` (solo si cambia la locución; usa la red).
3. `python -I -X utf8 video/codigo/hacer.py voz` (sincroniza, renderiza, monta y revisa).
