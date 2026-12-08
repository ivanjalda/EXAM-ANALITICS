# -*- coding: utf-8 -*-
"""Motor de cobertura EE. UU.: comprueba que cada examen de EE. UU. tenga resumen, pagina en ingles y en espanol.

Que mide: de las asignaturas con pais US en data/resumenes/index.json, cuantas tienen temas en su resumen,
una pagina en us/ y otra en es-us/ que enlazan a "#/resumen/<id>", y si el sitemap lista URLs de us/.
Por que ayuda a vender: EE. UU. es el mercado principal; cada examen sin pagina es trafico y ventas que se pierden.
Solo mide, no modifica nada.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "cobertura_eeuu"
NOMBRE = "Cobertura EE. UU."


def leer_carpeta(c):
    return "\n".join(leer_texto(os.path.relpath(f, RAIZ)) for f in glob.glob(ruta(c, "*.html")))


def medir(seco):
    idx = leer_json("data/resumenes/index.json", {}) or {}
    us = [a for a in (idx.get("asignaturas") or []) if a.get("pais") == "US"]
    en = leer_carpeta("us")
    es = leer_carpeta("es-us")
    sm = leer_texto("sitemap.xml")
    r = e = s = 0
    problemas = []
    for a in us:
        i = a.get("id", "")
        j = leer_json("data/resumenes/%s.json" % i, {}) or {}
        ok_r = bool(j.get("temas"))
        clave = "#/resumen/" + i
        ok_e = (clave + '"') in en or (clave + "'") in en
        ok_s = (clave + '"') in es or (clave + "'") in es
        r += ok_r
        e += ok_e
        s += ok_s
        falta = [t for t, b in (("resumen sin temas", ok_r), ("pagina us/", ok_e), ("pagina es-us/", ok_s)) if not b]
        if falta:
            problemas.append("%s: falta %s" % (i, ", ".join(falta)))
    n = len(us)
    sitemap_us = "/us/" in sm
    if not sitemap_us:
        problemas.insert(0, "sitemap.xml no contiene ninguna URL de us/")
    pct = round(100.0 * (r + e + s) / (3 * n), 1) if n else 0
    return {
        "estado": "aviso" if pct < 90 or not sitemap_us else "ok",
        "resumen": "%d examenes de EE. UU., cobertura %s%%%s" % (n, pct, "" if sitemap_us else "; el sitemap no lista paginas de us/"),
        "metricas": {"examenes_us": n, "con_resumen": r, "con_pagina_en": e, "con_pagina_es": s, "cobertura_pct": pct},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
