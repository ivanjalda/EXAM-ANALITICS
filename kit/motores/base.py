# -*- coding: utf-8 -*-
"""Base comun de los motores de Study Analytic (solo libreria estandar).

Cada motor es un archivo kit/motores/<id>.py con una funcion medir(seco) que devuelve un dict:
  {"estado": "ok"|"aviso"|"fallo", "resumen": "frase en espanol sencillo",
   "metricas": {...numeros...}, "problemas": [lista corta de textos], "arreglado": [lo que arreglo solo]}
y al final llama a  ejecutar(ID, NOMBRE, medir).  ejecutar() guarda data/motores/<id>.json con historial
(ultimas 60 ejecuciones) para poder medir la tendencia. Nunca toca pagos, precios, Stripe ni datos de clientes.
Uso: python kit/motores/<id>.py [--seco]   (--seco = no escribe nada en disco)
"""
import glob
import json
import os
import sys
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SALIDA = os.path.join(RAIZ, "data", "motores")


def ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ruta(*p):
    return os.path.join(RAIZ, *p)


def leer_json(rel, defecto=None):
    try:
        with open(ruta(rel), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def leer_texto(rel):
    try:
        with open(ruta(rel), encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""


def paginas_html():
    """Paginas publicas de la web (rutas relativas a la raiz)."""
    fuera = ("data/", "node_modules/", ".git/", "cloudflare/", "kit/", "scripts/")
    res = []
    for p in glob.glob(ruta("**", "*.html"), recursive=True):
        rel = os.path.relpath(p, RAIZ).replace(os.sep, "/")
        if not rel.startswith(fuera):
            res.append(rel)
    return sorted(res)


def ejecutar(ident, nombre, medir):
    seco = "--seco" in sys.argv
    try:
        r = medir(seco) or {}
    except Exception as ex:  # un motor nunca rompe la tarea: lo registra como fallo
        r = {"estado": "fallo", "resumen": "error interno: %s" % type(ex).__name__, "metricas": {}, "problemas": [str(ex)[:300]]}
    r.setdefault("estado", "ok")
    r.setdefault("metricas", {})
    r.setdefault("problemas", [])
    r.setdefault("arreglado", [])
    r["problemas"] = r["problemas"][:40]
    reg = {"id": ident, "nombre": nombre, "fecha": ahora(), **r}
    print("[%s] %s · %s · %s" % (ident, r["estado"], r.get("resumen", ""), json.dumps(r["metricas"], ensure_ascii=False)))
    if seco:
        return 0
    os.makedirs(SALIDA, exist_ok=True)
    p = os.path.join(SALIDA, ident + ".json")
    viejo = leer_json(os.path.relpath(p, RAIZ), {}) or {}
    hist = (viejo.get("historial") or [])[-59:] + [{"fecha": reg["fecha"], "estado": r["estado"], "metricas": r["metricas"]}]
    reg["historial"] = hist
    with open(p, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0
