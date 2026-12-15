# -*- coding: utf-8 -*-
"""Motor de salud del sitemap: comprueba que sitemap.xml le diga a Google todas las paginas que existen.

Que mide: numero de URLs, duplicadas, URLs cuyo archivo no existe, cuantas paginas de us/ y es-us/ estan en el
sitemap frente a los archivos reales, y si hay fecha de modificacion (lastmod).
Por que ayuda a vender: lo que Google no recibe no se indexa; cada pagina de examen fuera del sitemap es trafico
(y ventas de Premium) que se pierde, sobre todo en EE. UU., el mercado principal.
Solo mide, no modifica nada.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_texto, ruta  # noqa: E402

ID = "sitemap_salud"
NOMBRE = "Salud del sitemap"
DOMINIO = "https://studyanalytic.com/"


def a_archivo(url):
    p = url.strip()
    if p.startswith(DOMINIO):
        p = p[len(DOMINIO):]
    p = p.split("#")[0].split("?")[0]
    if p in ("", "/"):
        return "index.html"
    if p.endswith("/"):
        return p + "index.html"
    return p


def medir(seco):
    xml = leer_texto("sitemap.xml")
    if not xml.strip():
        return {"estado": "fallo", "resumen": "no se puede leer sitemap.xml", "metricas": {}, "problemas": ["sitemap.xml vacio o inexistente"]}
    locs = [u.strip() for u in re.findall(r"<loc>\s*(.*?)\s*</loc>", xml, re.S)]
    vistos, dup = set(), []
    for u in locs:
        if u in vistos:
            dup.append(u)
        vistos.add(u)
    inexistentes = [u for u in sorted(vistos) if not os.path.exists(ruta(a_archivo(u)))]
    us_sm = {u for u in vistos if a_archivo(u).startswith(("us/", "es-us/"))}
    arch = set()
    for c in ("us", "es-us"):
        for f in glob.glob(ruta(c, "*.html")):
            arch.add("%s/%s" % (c, os.path.basename(f)))
    en_sm = {a_archivo(u) for u in us_sm}
    faltan = sorted(arch - en_sm)
    n_lastmod = len(re.findall(r"<lastmod>", xml))
    sin_lastmod = max(0, len(locs) - n_lastmod)
    problemas = []
    if arch and not us_sm:
        problemas.append("Google no recibe las paginas de EE. UU.: 0 de %d en el sitemap" % len(arch))
    elif faltan:
        problemas.append("faltan %d paginas us/ o es-us/ en el sitemap (ej.: %s)" % (len(faltan), ", ".join(faltan[:5])))
    problemas += ["duplicada: " + u for u in dup[:10]]
    problemas += ["archivo inexistente: " + u for u in inexistentes[:15]]
    if sin_lastmod:
        problemas.append("%d URLs sin <lastmod>" % sin_lastmod)
    if arch and not us_sm:
        estado = "fallo"
    elif dup or inexistentes or faltan:
        estado = "aviso"
    else:
        estado = "ok"
    return {
        "estado": estado,
        "resumen": "%d URLs en el sitemap; %d paginas de EE. UU. incluidas de %d existentes; %d duplicadas, %d con archivo inexistente" % (len(locs), len(us_sm), len(arch), len(dup), len(inexistentes)),
        "metricas": {"urls": len(locs), "duplicadas": len(dup), "inexistentes": len(inexistentes), "us_en_sitemap": len(us_sm), "us_archivos": len(arch), "sin_lastmod": sin_lastmod},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
