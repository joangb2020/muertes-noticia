# Video

Esta carpeta responde a «¿dónde está el video que resume el estudio, con qué guion y cómo se genera?».

## Qué hay

| Archivo | Qué es |
|---|---|
| `Muertes_Noticia_video.mp4` | El video: 1920 x 1080, 30 cuadros, H.264 y AAC, 2 min 29,5 s. Subtítulos dibujados en cada escena y música generada por código |
| `subtitulos.srt` | Los mismos subtítulos aparte |
| `GUION.md` | Locución con el momento en que entra cada frase, su ventana y la fuente de cada cifra en este repositorio; qué muestra cada escena; tabla de cifras. Explica cómo mezclar una locución grabada |
| `datos/agregados.json` | Agregados que dibujan las escenas: conteos y grados del núcleo, simulaciones de dos modelos sencillos, red de términos y mapa de las notas (sin identificadores) |
| `codigo/estilo.py` | Paleta, tipografías, fondo y reloj de cada escena (cada escena dura lo que dice `guion.json`) |
| `codigo/guion.json` | Escenas, duraciones, frases con sus tiempos y su fuente |
| `codigo/escenas.py` | Las doce escenas en Manim, una clase por escena |
| `codigo/datos_video.py` | Regenera desde `datos/base` la red anónima que dibujan las escenas y comprueba con `assert` los agregados contra la base |
| `codigo/render.py` | Renderiza las escenas una por una (y fotogramas de revisión con `cuadros`) |
| `codigo/musica.py` | Música generada por código, a −18 LUFS, con acentos en los tiempos de `guion.json` |
| `codigo/montaje.py` | Une las escenas, escribe `subtitulos.srt`, pone la música y, con `--voz`, una locución grabada con la música atenuada debajo |
| `codigo/guion_md.py` | Escribe `GUION.md` desde `guion.json` |
| `codigo/revision.py`, `codigo/hoja.py` | Fotogramas del video final y hoja de contacto para revisarlo |

## Datos

- La red que dibuja la escena de la red (418 puntos anónimos por 11 medios) **no se distribuye**: lleva una fila por
  víctima. Se regenera desde `datos/base` con `python -I -X utf8 video/codigo/datos_video.py`, que escribe
  `video/datos/red_anonima_LOCAL.json` (orden barajado con semilla 20261211, sin identificadores; el `.gitignore` la
  excluye) y comprueba los conteos, los grados de los medios y las dos simulaciones de `agregados.json`. Se comprobó que
  la regenerada es idéntica a la usada para el video.
- Los agregados del texto de las notas (red de términos y mapa de las notas) salieron del corpus local
  (`analisis/texto/`), que no se distribuye: aquí solo se leen de `agregados.json`.

## Requisitos

Python 3.14 con `manim` 0.22, `numpy` y `Pillow`; `ffmpeg` en la ruta (se usó la 8.1); las fuentes Segoe UI y Cambria
(las de Windows) y Consolas para las hojas de revisión. Los intermedios (escenas renderizadas, fondo, música) van a la
carpeta de la variable de entorno `MN_VIDEO_TMP` o, si no existe, a una carpeta del directorio temporal del sistema.

## Orden para regenerar

Desde la raíz del repositorio:

1. `python -I -X utf8 video/codigo/datos_video.py` (red anónima y comprobación de agregados).
2. `python -I -X utf8 video/codigo/render.py` (las doce escenas; con `previa`, una versión rápida de baja resolución).
3. `python -I -X utf8 video/codigo/musica.py`.
4. `python -I -X utf8 video/codigo/montaje.py` (escribe `Muertes_Noticia_video.mp4` y `subtitulos.srt`; con
   `--voz ruta.wav --salida otro.mp4`, la versión con locución).
5. `python -I -X utf8 video/codigo/guion_md.py` (si se cambió `guion.json`).

Los guiones perdieron el sufijo de versión que tenían; los `import`, los nombres de archivo y las rutas se ajustaron y
todos se analizan sin errores de sintaxis, pero el video distribuido se renderizó con los nombres anteriores y no se
volvió a renderizar con estos.
