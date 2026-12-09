# -*- coding: utf-8 -*-
"""Motor de crecimiento de contenido: cuenta lo publicable y lo compara con la medicion anterior.

Que mide: paginas html publicas (total y por carpeta: examenes, resumenes, carreras, guias, us, es-us, raiz),
resumenes en data/resumenes y examenes analizados del indice; y cuanto se gano o perdio desde la ultima vez.
Por que ayuda a vender: mas paginas utiles son mas puertas de entrada desde Google; una bajada brusca avisa de
contenido borrado por error antes de que cueste trafico.
Solo mide, no modifica nada.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, paginas_html, ruta  # noqa: E402

ID = "crecimiento_contenido"
NOMBRE = "Crecimiento de contenido"
CARPETAS = ("examenes", "resumenes", "carreras", "guias", "us", "es-us")


def medir(seco):
    pags = paginas_html()
    por = {c: 0 for c in CARPETAS}
    por["raiz"] = 0
    for p in pags:
        c = p.split("/")[0] if "/" in p else "raiz"
        por[c if c in por else "raiz"] += 1
    res = [f for f in glob.glob(ruta("data", "resumenes", "*.json")) if os.path.basename(f) != "index.json"]
    idx = leer_json("data/resumenes/index.json", {}) or {}
    m = {"paginas": len(pags), "resumenes": len(res), "examenes_analizados": int(idx.get("examenes_analizados") or 0)}
    for c, v in por.items():
        m["pag_" + c] = v
    ant = (leer_json("data/motores/crecimiento_contenido.json", {}) or {}).get("metricas") or {}
    problemas = []
    estado = "ok"
    if ant.get("paginas"):
        dp = m["paginas"] - ant["paginas"]
        dr = m["resumenes"] - ant.get("resumenes", m["resumenes"])
        txt = "desde la vez anterior: %+d paginas, %+d resumenes" % (dp, dr)
        if dp < 0 and -dp > 0.02 * ant["paginas"]:
            estado = "aviso"
            problemas.append("el total de paginas baja de %d a %d (mas de un 2%%): puede haberse borrado contenido" % (ant["paginas"], m["paginas"]))
    else:
        txt = "primera medicion, sin comparacion"
    return {
        "estado": estado,
        "resumen": "%d paginas publicas y %d resumenes (%d examenes analizados); %s" % (m["paginas"], m["resumenes"], m["examenes_analizados"], txt),
        "metricas": m,
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
