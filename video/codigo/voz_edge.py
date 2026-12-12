# -*- coding: utf-8 -*-
"""Genera una pista de voz por escena con edge-tts a partir de locucion.json.

Al servicio solo va el texto de la locución (cifras agregadas y nombres de medios e instituciones).
Uso: python -I -X utf8 codigo/voz_edge.py [voz] [ritmo] [escena ...]   (con escenas, solo esas pistas)
"""
import asyncio, json, pathlib, sys
import edge_tts

RAIZ = pathlib.Path(__file__).resolve().parent.parent
VOZ = sys.argv[1] if len(sys.argv) > 1 else "es-CO-GonzaloNeural"
RITMO = sys.argv[2] if len(sys.argv) > 2 else "+0%"
SOLO = set(sys.argv[3:])


async def main():
    loc = json.loads((RAIZ / "locucion.json").read_text(encoding="utf-8"))
    for e in loc["escenas"]:
        if SOLO and e["escena"] not in SOLO:
            continue
        destino = RAIZ / e["archivo"]
        destino.parent.mkdir(parents=True, exist_ok=True)
        await edge_tts.Communicate(e["texto"], VOZ, rate=RITMO).save(str(destino))
        print(e["escena"], destino.name, destino.stat().st_size)


asyncio.run(main())
