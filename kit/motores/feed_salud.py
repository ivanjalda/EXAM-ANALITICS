# -*- coding: utf-8 -*-
"""Motor de salud del feed: comprueba que feed.xml (y redes.xml si existe) esten vivos y se publiquen a diario.

Que mide: que el RSS se pueda leer, cuantos <item> tiene, cuantos dias han pasado desde el ultimo (pubDate)
y si hay titulos repetidos.
Por que ayuda a vender: el feed alimenta Pinterest y las redes; si se para o repite titulos, el trafico diario
y la imagen profesional se resienten.
Solo mide, no modifica nada.
"""
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, ruta  # noqa: E402

ID = "feed_salud"
NOMBRE = "Salud del feed"


def analizar(rel):
    p = ruta(rel)
    if not os.path.exists(p):
        return None
    root = ET.parse(p).getroot()
    items = root.findall(".//item")
    titulos = [(i.findtext("title") or "").strip() for i in items]
    fechas = []
    for i in items:
        t = i.findtext("pubDate")
        if t:
            try:
                d = parsedate_to_datetime(t.strip())
                if d.tzinfo is None:
                    d = d.replace(tzinfo=timezone.utc)
                fechas.append(d)
            except Exception:
                pass
    dup = len(titulos) - len(set(titulos))
    dias = None
    if fechas:
        dias = (datetime.now(timezone.utc) - max(fechas)).days
    return {"items": len(items), "dias": dias, "dup": dup, "dups": sorted({t for t in titulos if titulos.count(t) > 1})}


def medir(seco):
    try:
        f = analizar("feed.xml")
    except Exception as ex:
        return {"estado": "fallo", "resumen": "no se puede leer feed.xml", "metricas": {"items": 0, "dias_desde_ultimo": -1, "duplicados": 0, "redes_items": -1}, "problemas": [str(ex)[:200]]}
    if f is None:
        return {"estado": "fallo", "resumen": "no existe feed.xml", "metricas": {"items": 0, "dias_desde_ultimo": -1, "duplicados": 0, "redes_items": -1}, "problemas": ["falta feed.xml"]}
    redes_items = -1
    problemas = []
    try:
        r = analizar("redes.xml")
        if r is not None:
            redes_items = r["items"]
    except Exception as ex:
        problemas.append("redes.xml no se puede leer: %s" % str(ex)[:150])
    dias = f["dias"] if f["dias"] is not None else -1
    if dias == -1:
        problemas.append("el feed no tiene fechas pubDate legibles")
    if dias > 3:
        problemas.append("el ultimo elemento del feed tiene %d dias" % dias)
    if f["items"] == 0:
        problemas.append("el feed no tiene elementos")
    problemas += ["titulo repetido: " + t[:100] for t in f["dups"][:10]]
    estado = "aviso" if (dias > 3 or dias == -1 or f["items"] == 0 or f["dup"]) else "ok"
    return {
        "estado": estado,
        "resumen": "feed con %d elementos, ultimo hace %s dias, %d titulos repetidos" % (f["items"], dias, f["dup"]),
        "metricas": {"items": f["items"], "dias_desde_ultimo": dias, "duplicados": f["dup"], "redes_items": redes_items},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
