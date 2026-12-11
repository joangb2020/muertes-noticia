# e_correr.py: corre las pasadas A y B del encuadre (e_v1) con qwen3:8b, una respuesta cruda por par en
# crudo_LOCAL\<pasada>_<huella>\ (reanudable: al relanzar salta los pares ya codificados con el mismo mensaje y reintenta
# los que fallaron). Registro con hora y conteo cada 50 pares en registro_corrida.log; estado.json cada 10 pares; al
# terminar, TERMINADO.json (corrida completa) o PILOTO.json (con --limite). Solo conteos en registro y estados.
# Uso:
#   python -I e_correr.py --base <carpeta de la base> [--pasadas A B] [--limite 30]
import argparse, ctypes, datetime, json, os, statistics, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e_comun import (AQUI, BASE_POR_OMISION, MODELO, cargar_congelado, universo, ruta_crudo, leer_crudo, llamar,
                     sha256_texto, sha256_archivo, digest_modelo, t_comun)
import e_mensaje

LOCK = os.path.join(AQUI, "CORRIENDO.lock")
REG = os.path.join(AQUI, "registro_corrida.log")


def ahora():
    return datetime.datetime.now().isoformat(timespec="seconds")


def log(s):
    with open(REG, "a", encoding="utf-8") as f:
        f.write(f"{ahora()} {s}\n")
    print(s, flush=True)


def vivo(pid):
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, int(pid))          # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == 259               # STILL_ACTIVE


def sin_reposo(activar):
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if activar else 0))
    except Exception:
        pass


def escribir(nombre, obj):
    tmp = os.path.join(AQUI, nombre + ".tmp")
    json.dump(obj, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(AQUI, nombre))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base", default=BASE_POR_OMISION)
    a.add_argument("--pasadas", nargs="+", default=["A", "B"], choices=["A", "B"])
    a.add_argument("--limite", type=int, default=0, help="solo los primeros k pares del orden fijo (piloto)")
    args = a.parse_args()

    if os.path.exists(LOCK):
        try:
            pid = int(open(LOCK).read().split()[0])
        except Exception:
            pid = 0
        if pid and vivo(pid):
            raise SystemExit(f"ya corre otra instancia (pid {pid})")
    open(LOCK, "w").write(f"{os.getpid()} {ahora()}\n")
    for viejo in ("TERMINADO.json",) if not args.limite else ():
        if os.path.exists(os.path.join(AQUI, viejo)):
            os.replace(os.path.join(AQUI, viejo), os.path.join(AQUI, viejo.replace(".json", "_anterior.json")))
    sin_reposo(True)
    t_ini = time.time()
    ver, H = cargar_congelado()
    pares, D = universo(args.base)
    if args.limite:
        pares = pares[:args.limite]
    nombres = t_comun.nombres_lista()
    base_sha = {k: sha256_archivo(os.path.join(args.base, k)) for k in ("pares_v10.csv", "victimas_v10.csv")}
    log(f"INICIO base={os.path.basename(os.path.normpath(args.base))} pares={len(pares)} pasadas={args.pasadas} "
        f"huellas={ {p: ver[p]['huella'] for p in args.pasadas} } limite={args.limite or 'no'} pid={os.getpid()}")
    resumen = {}
    try:
        for pas in args.pasadas:
            v = ver[pas]
            c = {"pares": len(pares), "de_cache": 0, "nuevos": 0, "errores": 0, "errores_por_tipo": {}, "sin_texto": 0,
                 "recortadas": 0, "segundos": []}
            t_pas = time.time()

            def uno(p, cuenta=True):
                d = e_mensaje.leer_nota(t_comun.TEXTO, p["id_nota"])
                if d is None:
                    c["sin_texto"] += 1
                    return "sin_texto"
                n = nombres.get(p["id_victima"], ("", ""))
                msg, info = e_mensaje.mensaje(d, n[0], n[1], pas)
                sha = sha256_texto(msg)
                prev = leer_crudo(v, p)
                if prev and prev.get("sha_mensaje") == sha and "error" not in prev["resultado"]:
                    c["de_cache"] += cuenta
                    return "cache"
                r = llamar(v, msg)
                rec = {"id_nota": p["id_nota"], "id_victima": p["id_victima"], "pasada": pas, "huella": v["huella"],
                       "modelo": MODELO, "sha_mensaje": sha, "info": info, "hora": ahora(), "resultado": r}
                json.dump(rec, open(ruta_crudo(v, p), "w", encoding="utf-8"), ensure_ascii=False)
                c["nuevos"] += 1
                c["recortadas"] += int(info["omitidos"] > 0)
                if "t" in r:
                    c["segundos"].append(r["t"]["segundos"])
                if "error" in r:
                    return r["error"]
                return "ok"

            fallidos = []
            for i, p in enumerate(pares, 1):
                e = uno(p)
                if e not in ("ok", "cache"):
                    fallidos.append(p)
                if i % 10 == 0 or i == len(pares):
                    escribir("estado.json", {"hora": ahora(), "pasada": pas, "hechos": i, "de": len(pares),
                                             "nuevos": c["nuevos"], "de_cache": c["de_cache"], "fallidos": len(fallidos),
                                             "pid": os.getpid()})
                if i % 50 == 0 or i == len(pares):
                    seg = c["segundos"]
                    log(f"pasada {pas}: {i}/{len(pares)} nuevos={c['nuevos']} de_cache={c['de_cache']} "
                        f"fallidos={len(fallidos)} s_por_par_mediana={statistics.median(seg) if seg else 0:.1f}")
            if fallidos:
                log(f"pasada {pas}: reintento de {len(fallidos)} fallidos")
                for p in fallidos:
                    e = uno(p, cuenta=False)
                    if e not in ("ok", "cache"):
                        c["errores"] += 1
                        c["errores_por_tipo"][e] = c["errores_por_tipo"].get(e, 0) + 1
            seg = c.pop("segundos")
            c["minutos"] = round((time.time() - t_pas) / 60, 1)
            c["s_por_par_mediana"] = round(statistics.median(seg), 2) if seg else None
            c["s_por_par_media"] = round(statistics.mean(seg), 2) if seg else None
            c["validos"] = c["pares"] - c["errores"] - c["sin_texto"]
            resumen[pas] = c
            log(f"FIN pasada {pas}: {json.dumps(c)}")
        fin = {"terminado": ahora(), "inicio_proceso": datetime.datetime.fromtimestamp(t_ini).isoformat(timespec="seconds"),
               "minutos": round((time.time() - t_ini) / 60, 1), "base": os.path.normpath(args.base), "base_sha256": base_sha,
               "universo": "nucleo, codigo final 1, cuerpo de 80 palabras o mas", "pares": len(pares),
               "version": H["version"], "huellas": {p: ver[p]["huella"] for p in args.pasadas}, "modelo": MODELO,
               "digest_modelo": digest_modelo(), "pasadas": resumen,
               "errores_total": sum(r["errores"] for r in resumen.values())}
        escribir("PILOTO.json" if args.limite else "TERMINADO.json", fin)
        log(f"TERMINADO minutos={fin['minutos']} errores={fin['errores_total']}")
    except Exception as ex:
        log(f"INTERRUMPIDO {type(ex).__name__}: {str(ex)[:200]}")
        raise
    finally:
        sin_reposo(False)
        try:
            os.remove(LOCK)
        except OSError:
            pass


if __name__ == "__main__":
    main()
