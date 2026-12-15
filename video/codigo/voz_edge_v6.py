# -*- coding: utf-8 -*-
"""Genera una pista de voz por escena con edge-tts a partir de locucion_v6.json (misma voz y ritmo que la 5.1).

Usa la red: al servicio solo va el texto de la locución (cifras agregadas y nombres de medios e instituciones).
Cada pista se intenta hasta tres veces; si alguna no sale, termina con código 1 y dice cuál.
Uso: python -I -X utf8 codigo/voz_edge_v6.py [voz] [ritmo] [escena ...]   (con escenas, solo esas pistas)
"""
import asyncio, json, pathlib, sys
import edge_tts

RAIZ = pathlib.Path(__file__).resolve().parent.parent
VOZ = sys.argv[1] if len(sys.argv) > 1 else "es-CO-GonzaloNeural"
RITMO = sys.argv[2] if len(sys.argv) > 2 else "+0%"
SOLO = set(sys.argv[3:])


async def main():
    loc = json.loads((RAIZ / "locucion_v6.json").read_text(encoding="utf-8"))
    malas = []
    for e in loc["escenas"]:
        if SOLO and e["escena"] not in SOLO:
            continue
        destino = RAIZ / e["archivo"]
        destino.parent.mkdir(parents=True, exist_ok=True)
        for intento in range(3):
            try:
                await edge_tts.Communicate(e["texto"], VOZ, rate=RITMO).save(str(destino))
                if destino.stat().st_size > 2000:
                    break
            except Exception as err:                      # red caída, límite del servicio, etc.
                print(f"{e['escena']}: intento {intento + 1} falló: {err}", flush=True)
                await asyncio.sleep(3)
        if destino.exists() and destino.stat().st_size > 2000:
            print(e["escena"], destino.name, destino.stat().st_size, flush=True)
        else:
            malas.append(e["escena"])
    if malas:
        print("NO SALIERON:", ", ".join(malas), flush=True)
        sys.exit(1)


asyncio.run(main())
