# -*- coding: utf-8 -*-
"""Motor de coherencia de precios: detecta si la web muestra cifras distintas para el precio de Premium.

Que mide: lee data/config.json (claves con "precio") y busca en index.html, assets/app.js y las paginas html
menciones de precio (5 €, 5€, €5, $5, 5,99 €, EUR...). Cuenta cifras distintas y en cuantos archivos sale cada una.
Por que ayuda a vender: un precio que cambia de una pagina a otra resta confianza justo antes de pagar.
Solo mide (no toca precios, pagos ni Stripe).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html  # noqa: E402

ID = "coherencia_precios"
NOMBRE = "Coherencia de precios"

NUM = r"(\d{1,4}(?:[.,]\d{1,2})?)"
PATRONES = [
    re.compile(NUM + r"\s*(?:€|&euro;|EUR\b)"),
    re.compile(r"(?:€|&euro;|EUR\s)\s*" + NUM),
    re.compile(r"(?:\$|USD\s)\s*" + NUM),
    re.compile(NUM + r"\s*(?:\$|USD\b)"),
]


def norm(s):
    s = s.replace(",", ".")
    try:
        v = float(s)
    except ValueError:
        return s
    return ("%g" % v)


def medir(seco):
    cfg = leer_json("data/config.json", {}) or {}
    claves = [k for k in cfg if "precio" in k.lower()]
    archivos = ["index.html", "assets/app.js"] + [p for p in paginas_html() if p != "index.html"]
    cifras = {}
    for rel in archivos:
        t = leer_texto(rel)
        if not t:
            continue
        # solo contexto de texto: quita scripts salvo en app.js
        vistas = set()
        for pat in PATRONES:
            for m in pat.finditer(t):
                vistas.add(norm(m.group(1)))
        for v in vistas:
            cifras.setdefault(v, []).append(rel)
    todos = set(a for l in cifras.values() for a in l)
    problemas = ["%s → %d archivos (ejemplo: %s)" % (v, len(l), l[0]) for v, l in sorted(cifras.items(), key=lambda x: -len(x[1]))]
    # cifras mensuales plausibles de Premium: 1 a 30 en total de varias paginas
    mensuales = [v for v, l in cifras.items() if len(l) >= 2 and 1 <= float(v) <= 30] if all(re.match(r"^[\d.]+$", v) for v in cifras) else []
    estado = "aviso" if len(mensuales) > 1 else "ok"
    pc = 1 if claves and any(cfg.get(k) for k in claves) else 0
    return {
        "estado": estado,
        "resumen": "%d cifras de precio distintas en %d archivos%s" % (len(cifras), len(todos), "; posible incoherencia en el precio de Premium" if estado == "aviso" else ""),
        "metricas": {"cifras_distintas": len(cifras), "archivos_con_precio": len(todos), "precio_config_presente": pc, "claves_precio_config": len(claves)},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
