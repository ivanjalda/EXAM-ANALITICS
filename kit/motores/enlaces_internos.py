# -*- coding: utf-8 -*-
"""Motor de enlaces internos: busca enlaces e imagenes propios que apuntan a archivos que no existen.

Que mide: en cada pagina publica revisa los href/src relativos y comprueba que el archivo exista.
Por que ayuda a vender: un enlace roto hace que el visitante se vaya y que Google confie menos en la web.
Sin red: solo mira archivos locales. Solo mide, no modifica nada.
"""
import os
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "enlaces_internos"
NOMBRE = "Enlaces internos"
IGNORAR = ("http:", "https:", "mailto:", "tel:", "#", "javascript:", "data:", "//", "sms:", "whatsapp:")


def medir(seco):
    revisados = 0
    problemas = []
    rotos = 0
    for p in paginas_html():
        h = leer_texto(p)
        h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
        carpeta = os.path.dirname(p)
        vistos = set()
        for m in re.finditer(r'\b(?:href|src)\s*=\s*["\']([^"\']*)["\']', h, re.I):
            u = m.group(1).strip()
            if not u or u.lower().startswith(IGNORAR) or "{" in u or "'+" in u or "+'" in u:
                continue
            u = u.split("#")[0].split("?")[0]
            if not u:
                continue
            u = unquote(u)
            if u.startswith("/"):
                destino = os.path.normpath(u.lstrip("/"))
            else:
                destino = os.path.normpath(os.path.join(carpeta, u))
            if u.endswith("/") or os.path.isdir(ruta(destino)):
                destino = os.path.join(destino, "index.html")
            if destino in vistos:
                continue
            vistos.add(destino)
            revisados += 1
            if destino.startswith("..") or not os.path.isfile(ruta(destino)):
                rotos += 1
                problemas.append("%s → %s" % (p, m.group(1).strip()))
    return {
        "estado": "aviso" if rotos else "ok",
        "resumen": ("%d enlaces rotos de %d revisados" % (rotos, revisados)) if rotos else "Los %d enlaces internos funcionan" % revisados,
        "metricas": {"enlaces_revisados": revisados, "rotos": rotos},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
