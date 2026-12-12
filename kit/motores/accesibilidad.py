# -*- coding: utf-8 -*-
"""Motor ACCESIBILIDAD: revisa que cada pagina se pueda usar con lector de pantalla y movil.

Que mide: idioma declarado (<html lang>), imagenes sin texto alternativo, enlaces/botones sin texto,
campos de formulario sin etiqueta y meta viewport. Da una puntuacion de 0 a 100.
Por que ayuda a vender: una web accesible llega a mas gente, se posiciona mejor en Google
y no pierde clientes que usan movil o ayudas tecnicas. Solo mide, no modifica nada.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "accesibilidad"
NOMBRE = "Accesibilidad"
RE_HTML = re.compile(r"<html\b([^>]*)>", re.I)
RE_IMG = re.compile(r"<img\b[^>]*>", re.I)
RE_ENL = re.compile(r"<(a|button)\b([^>]*)>(.*?)</\1\s*>", re.I | re.S)
RE_INP = re.compile(r"<(input|textarea|select)\b([^>]*)>", re.I)
RE_LABEL_FOR = re.compile(r"<label\b[^>]*\bfor\s*=\s*[\"']?([^\s\"'>]+)", re.I)
RE_QUITA = re.compile(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", re.I | re.S)


def _attr(txt, nombre):
    m = re.search(r"\b%s\s*=\s*(\"([^\"]*)\"|'([^']*)'|([^\s>]+))" % nombre, txt, re.I)
    if not m:
        return None
    return m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4))


def medir(seco):
    pags = paginas_html()
    sin_lang, sin_view = [], []
    img_sin_alt = btn_sin_texto = inp_sin_etq = 0
    problemas = []
    for rel in pags:
        h = RE_QUITA.sub("", leer_texto(rel))
        m = RE_HTML.search(h)
        if not m or not _attr(m.group(1), "lang"):
            sin_lang.append(rel)
        if not re.search(r"<meta\b[^>]*name\s*=\s*[\"']?viewport", h, re.I):
            sin_view.append(rel)
        n = sum(1 for i in RE_IMG.findall(h) if _attr(i, "alt") is None)
        if n:
            img_sin_alt += n
            problemas.append("%s: %d imágenes sin alt" % (rel, n))
        b = 0
        for _t, atr, cont in RE_ENL.findall(h):
            if _attr(atr, "aria-label") or _attr(atr, "title") or _attr(atr, "data-t"):  # data-t: el texto lo pone la web al cargar
                continue
            if re.search(r"<img\b[^>]*\balt\s*=\s*[\"'][^\"']+", cont, re.I):
                continue
            visible = re.sub(r"<[^>]*>", "", cont)
            visible = re.sub(r"&nbsp;|\s", "", visible)
            if not visible:
                b += 1
        if b:
            btn_sin_texto += b
            problemas.append("%s: %d enlaces/botones sin texto" % (rel, b))
        fors = set(RE_LABEL_FOR.findall(h))
        for _t, atr in RE_INP.findall(h):
            tipo = (_attr(atr, "type") or "text").lower()
            if tipo in ("hidden", "submit", "button", "image", "reset"):
                continue
            if _attr(atr, "aria-label") or _attr(atr, "aria-labelledby") or _attr(atr, "placeholder") or _attr(atr, "title"):
                continue
            if _attr(atr, "id") in fors:
                continue
            inp_sin_etq += 1
    for r in sin_lang[:10]:
        problemas.append("%s: sin atributo lang" % r)
    for r in sin_view[:10]:
        problemas.append("%s: sin meta viewport" % r)
    if inp_sin_etq:
        problemas.append("campos de formulario sin etiqueta: %d" % inp_sin_etq)
    total = max(len(pags), 1)
    pen = 0.0
    pen += 40.0 * len(sin_lang) / total
    pen += 20.0 * len(sin_view) / total
    pen += min(20.0, 20.0 * img_sin_alt / (total * 3))
    pen += min(15.0, 15.0 * btn_sin_texto / (total * 3))
    pen += min(5.0, 5.0 * inp_sin_etq / total)
    punt = max(0, round(100 - pen))
    aviso = punt < 95
    return {
        "estado": "aviso" if aviso else "ok",
        "resumen": ("Accesibilidad %d/100: hay detalles por mejorar en %d páginas" % (punt, len(pags))) if aviso else "Accesibilidad %d/100 en %d páginas" % (punt, len(pags)),
        "metricas": {"paginas": len(pags), "imagenes_sin_alt": img_sin_alt, "botones_sin_texto": btn_sin_texto,
                     "paginas_sin_lang": len(sin_lang), "paginas_sin_viewport": len(sin_view), "campos_sin_etiqueta": inp_sin_etq, "puntuacion": punt},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
