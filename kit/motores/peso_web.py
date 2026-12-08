# -*- coding: utf-8 -*-
"""Motor de peso de la web: mide cuanto pesa lo que carga la portada y detecta imagenes o paginas pesadas.

Que mide: KB de index.html, app.js, style.css, consent.js y los datos de la portada (presupuesto 600 KB),
mas imagenes de img/ de mas de 300 KB y paginas html de mas de 150 KB. Compara con la ejecucion anterior.
Por que ayuda a vender: una web ligera abre rapido en el movil, Google la premia y se pierden menos visitas.
Solo mide, no modifica nada.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "peso_web"
NOMBRE = "Peso de la web"
PORTADA = ["index.html", "assets/app.js", "assets/style.css", "assets/consent.js", "data/config.json", "data/resumenes/index.json"]
EXT_IMG = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".avif")


def kb(rel):
    try:
        return os.path.getsize(ruta(rel)) / 1024.0
    except OSError:
        return 0.0


def medir(seco):
    partes = {r: kb(r) for r in PORTADA if os.path.isfile(ruta(r))}
    total = sum(partes.values())
    problemas = []
    pesadas_img = []
    for raiz, _, fs in os.walk(ruta("img")):
        for f in fs:
            if f.lower().endswith(EXT_IMG):
                rel = os.path.relpath(os.path.join(raiz, f), RAIZ).replace(os.sep, "/")
                if kb(rel) > 300:
                    pesadas_img.append((rel, kb(rel)))
    pesadas_html = [(p, kb(p)) for p in paginas_html() if kb(p) > 150]
    for rel, k in sorted(pesadas_img, key=lambda x: -x[1]):
        problemas.append("imagen %s pesa %d KB (maximo 300)" % (rel, k))
    for rel, k in sorted(pesadas_html, key=lambda x: -x[1]):
        problemas.append("pagina %s pesa %d KB (maximo 150)" % (rel, k))
    if total > 600:
        problemas.insert(0, "la portada carga %d KB (presupuesto 600)" % total)
    m = {
        "kb_portada": round(total, 1),
        "kb_appjs": round(partes.get("assets/app.js", 0), 1),
        "imagenes_pesadas": len(pesadas_img),
        "paginas_pesadas": len(pesadas_html),
    }
    ant = leer_json("data/motores/peso_web.json", {}) or {}
    previo = (ant.get("metricas") or {}).get("kb_portada")
    if previo is None:
        cmp = "primera medicion"
    else:
        dif = round(total - previo, 1)
        cmp = "igual que la vez anterior" if abs(dif) < 0.1 else ("sube %s KB" % dif if dif > 0 else "baja %s KB" % -dif)
    estado = "aviso" if total > 600 else "ok"
    return {
        "estado": estado,
        "resumen": "La portada carga %d KB (limite 600), %s; %d imagenes y %d paginas pesadas" % (round(total), cmp, len(pesadas_img), len(pesadas_html)),
        "metricas": m,
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
