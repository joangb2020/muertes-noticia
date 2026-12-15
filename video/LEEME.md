# Video

Esta carpeta responde a «¿dónde está el video que resume el estudio, con qué guion y cómo se genera?».

## Qué hay

| Archivo | Qué es |
|---|---|
| `Muertes_Noticia_video.mp4` | El video, con narración: 1920 x 1080, 30 cuadros, H.264 y AAC, 3 min 28,7 s. Subtítulos dibujados en cada escena, voz sintética y música generada por código |
| `subtitulos.srt` | Los mismos subtítulos aparte (47 bloques). Ya van dibujados en el video: no hace falta cargarlos encima |
| `GUION_v6.md` | Locución con el momento en que entra cada frase, el subtítulo, la clave del registro de cada cifra y qué muestra cada escena |
| `comprobacion_cifras_v6.md` | Cada cifra que se ve o se oye, frente al registro de cifras (116 filas, todas coinciden) |
| `locucion_v6.json` | El texto que lee la voz, por escena (las cifras y las siglas escritas como se dicen) |
| `voz_v6/` | Las pistas de voz de cada escena |
| `datos/agregados_v6.json` | Agregados que dibujan las escenas, tomados del registro de cifras y de los datos de las figuras |
| `hacer_v6.py` | Arma el video de punta a punta (`sin_voz`, `voz` o `montar`) |
| `codigo/datos_v6.py` | Escribe `datos/agregados_v6.json` desde `cifras/`, `figuras/salida/` y `resultados/para_figuras/` |
| `codigo/red_anonima_v6.py` | Regenera desde `datos/base` la matriz anónima que dibujan las escenas y comprueba sus recuentos |
| `codigo/guion_v6_base.py`, `codigo/guion_v6.json` | Escenas, frases, locución, fuentes y tiempos |
| `codigo/escenas_v6.py`, `codigo/estilo_v6.py`, `codigo/subs_v6.py` | Las escenas en Manim (una clase por escena), paleta, tipografías, reloj y corte de los subtítulos |
| `codigo/voz_edge_v6.py` | Genera las pistas de voz desde `locucion_v6.json` con una voz sintética en español de Colombia (servicio en línea; solo recibe el texto de la locución) |
| `codigo/sincroniza_voz_v6.py`, `codigo/ajusta_duraciones_v6.py` | Ajustan los tiempos de cada frase a su audio y alargan una escena si sus animaciones lo piden |
| `codigo/render_v6.py`, `codigo/musica_v6.py`, `codigo/montaje_v6.py` | Render de las escenas, música, y montaje con la voz encima y la música debajo |
| `codigo/guion_md_v6.py`, `codigo/comprobar_cifras_v6.py` | Escriben `GUION_v6.md` y `comprobacion_cifras_v6.md` |
| `codigo/revision_v6.py`, `codigo/fotogramas_escenas_v6.py`, `codigo/hoja.py`, `codigo/verifica_voz_v6.py` | Fotogramas del video final, hoja de contacto y transcripción local del audio para comprobar que cada escena dice lo que debe |

El orden es el del artículo corto (`articulo/corto/`) y usa sus figuras 1 a 6: la pregunta y la matriz; el recuento de
64 víctimas sin nota localizada bajo el protocolo (15,3 %) y su intervalo de identificación, de 28 a 64; cuánto se
mueve con otras reglas de lectura; el anidamiento con la matriz de juguete; lo que producen los grados; los tres
contrastes por encima de los grados; Bonferroni y Holm con las 25 pruebas; la cercanía regional; la logística mixta;
captura y recaptura; y lo que se sostiene. La segunda red, de masacres, no está en el video.

## Datos

- La matriz que dibujan las escenas (418 filas anónimas por 11 medios) **no se distribuye**: lleva una fila por
  víctima. Se regenera desde `datos/base` con `python -I -X utf8 video/codigo/red_anonima_v6.py`, que escribe
  `video/datos/red_anonima_LOCAL.json` (sin identificadores; el `.gitignore` la excluye) y comprueba sus recuentos.
- Todo lo demás sale de tablas agregadas del repositorio.

## Requisitos y orden para regenerar

Python 3.14 con `manim`, `numpy`, `scipy`, `soundfile`, `Pillow` y `edge-tts`; `faster-whisper` para la transcripción
de control (la variable `WHISPER_SMALL` puede apuntar a una copia local del modelo); `ffmpeg` en la ruta; las fuentes
Segoe UI, Cambria y Consolas. Los intermedios van a la carpeta de la variable de entorno `MN_VIDEO_TMP` o a una
carpeta del directorio temporal del sistema. Desde la raíz del repositorio:

1. `python -I -X utf8 video/codigo/red_anonima_v6.py` (matriz anónima y comprobación de recuentos).
2. `python -I -X utf8 video/hacer_v6.py sin_voz` (previa sin red: render, música, montaje y comprobación de cifras).
3. `python -I -X utf8 video/hacer_v6.py voz` (solo si cambia la locución; es el único paso que usa la red).
4. `python -I -X utf8 video/hacer_v6.py montar` (sincroniza con la voz, renderiza, monta y revisa; escribe
   `Muertes_Noticia_video.mp4`).

Los pasos 2 a 4 no forman parte de `reproducir.py`: el video se regenera aparte.
