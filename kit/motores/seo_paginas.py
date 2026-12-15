# -*- coding: utf-8 -*-
"""Motor SEO de paginas: revisa titulo, descripcion, h1, canonical, datos estructurados y hreflang.

Que mide: por cada pagina publica, 6 comprobaciones basicas de Google (titulo 20-65 caracteres,
descripcion 50-170, un solo h1, canonical, JSON-LD valido y, en us/ y es-us/, hreflang a la pagina gemela).
Por que ayuda a vender: las paginas bien etiquetadas salen mejor en Google, llegan mas visitas gratis
y mas gente termina probando el Premium. Solo mide, no modifica nada.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "seo_paginas"
NOMBRE = "SEO de paginas"


def medir(seco):
    paginas = paginas_html()
    total = ok = 0
    con_prob = 0
    problemas = []
    for p in paginas:
        h = leer_texto(p)
        fallos = []
        checks = 0

        def c(cond, txt):
            nonlocal checks
            checks += 1
            if not cond:
                fallos.append(txt)

        m = re.search(r"<title[^>]*>(.*?)</title>", h, re.S | re.I)
        t = m.group(1).strip() if m else ""
        c(20 <= len(t) <= 65, "titulo %s" % ("falta" if not t else "de %d car." % len(t)))
        m = re.search(r'<meta[^>]+name=["\']description["\'][^>]*>', h, re.I)
        d = ""
        if m:
            mc = re.search(r'content=["\'](.*?)["\']', m.group(0), re.S)
            d = mc.group(1).strip() if mc else ""
        c(50 <= len(d) <= 170, "descripcion %s" % ("falta" if not d else "de %d car." % len(d)))
        if p != "index.html":
            n = len(re.findall(r"<h1[\s>]", h, re.I))
            c(n == 1, "h1: %d" % n)
        c(bool(re.search(r'<link[^>]+rel=["\']canonical["\']', h, re.I)), "sin canonical")
        bloques = re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', h, re.S | re.I)
        valido = bool(bloques)
        for b in bloques:
            try:
                json.loads(b)
            except Exception:
                valido = False
        c(valido, "JSON-LD %s" % ("falta" if not bloques else "no valido"))
        if p.startswith(("us/", "es-us/")):
            c(bool(re.search(r'rel=["\']alternate["\'][^>]+hreflang=', h, re.I)) or "hreflang=" in h, "sin hreflang a la gemela")
        total += checks
        ok += checks - len(fallos)
        if fallos:
            con_prob += 1
            problemas.append("%s: %s" % (p, ", ".join(fallos)))
    punt = round(100.0 * ok / total, 1) if total else 0
    estado = "ok" if punt >= 90 else "aviso"
    return {
        "estado": estado,
        "resumen": "%d paginas revisadas, %d con algo que mejorar; puntuacion SEO %s/100" % (len(paginas), con_prob, punt),
        "metricas": {"paginas": len(paginas), "con_problemas": con_prob, "puntuacion": punt},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
