# -*- coding: utf-8 -*-
"""Motor BOTONES DE COMPRA: mide el embudo de venta estatico.

Que mide: en cuantas paginas hay un camino claro hacia la compra (enlace a Stripe, a la seccion de planes
o mencion de Premium), agrupado por carpeta, y si el enlace de pago de data/config.json tiene formato valido.
Por que ayuda a vender: una pagina sin camino a Premium es trafico que nunca se convierte en ingreso.
Solo comprueba el formato del enlace de pago; no lo cambia ni lo abre.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "botones_compra"
NOMBRE = "Botones de compra"
CARPETAS = ("us", "es-us", "carreras", "guias", "examenes", "resumenes")


def _carpeta(rel):
    if "/" not in rel:
        return "raiz"
    c = rel.split("/")[0]
    return c if c in CARPETAS else "otras"


def medir(seco):
    por = {}
    for rel in paginas_html():
        h = leer_texto(rel)
        ok = bool(re.search(r"buy\.stripe\.com|#/planes|planes|premium", h, re.I))
        c = por.setdefault(_carpeta(rel), [0, 0])
        c[0] += 1
        c[1] += 1 if ok else 0
    n = sum(v[0] for v in por.values())
    k = sum(v[1] for v in por.values())
    pct = round(100.0 * k / n, 1) if n else 0.0
    cfg = leer_json("data/config.json", {}) or {}
    pago = str(cfg.get("premium_pago") or "")
    pago_ok = 1 if pago.startswith("https://buy.stripe.com/") and len(pago) > len("https://buy.stripe.com/") + 5 else 0
    problemas = []
    if not pago_ok:
        problemas.append("data/config.json: premium_pago no tiene el formato https://buy.stripe.com/…")
    for c, (t, o) in sorted(por.items(), key=lambda x: (x[1][1] / x[1][0], x[0])):
        if o < t:
            problemas.append("%s: %d de %d páginas con camino a la compra (%d%%)" % (c, o, t, round(100 * o / t)))
    aviso = pct < 80 or not pago_ok
    met = {"paginas": n, "con_camino_compra": k, "pct": pct, "enlace_pago_ok": pago_ok}
    for c, (t, o) in por.items():
        met["pct_" + c.replace("-", "_")] = round(100.0 * o / t, 1)
    return {
        "estado": "aviso" if aviso else "ok",
        "resumen": "%s%% de las páginas llevan a la compra%s" % (pct, "" if pago_ok else "; revisar el enlace de pago"),
        "metricas": met,
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
