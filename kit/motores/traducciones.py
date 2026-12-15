# -*- coding: utf-8 -*-
"""Motor TRADUCCIONES: mide si la web esta completa en espanol e ingles.

Que mide: (1) claves de la interfaz (assets/app.js) que estan en un idioma y faltan en el otro;
(2) cuantos temas de los resumenes de EE. UU. tienen traduccion al ingles
(data/temas_en.json o tema_en propio del tema).
Por que ayuda a vender: el publico principal es EE. UU.; un texto sin traducir en la pagina de pago
o en un resumen hace perder confianza y ventas. Solo mide, no modifica nada.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "traducciones"
NOMBRE = "Traducciones ES/EN"
CLAVE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*:")
CADENA = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\]|\\.)*`')


def _bloque(texto, ini, fin):
    b = texto[ini:fin]
    b = b[b.find("{") + 1:]
    b = CADENA.sub('""', b)
    return set(CLAVE.findall(b))


def medir(seco):
    js = leer_texto("assets/app.js")
    mes = re.search(r"^\s*es\s*:\s*\{", js, re.M)
    men = re.search(r"^\s*en\s*:\s*\{", js, re.M)
    if not mes or not men or men.start() < mes.start():
        return {"estado": "fallo", "resumen": "No encuentro los dos bloques de textos en app.js", "metricas": {}, "problemas": ["bloques es/en no localizados"]}
    fin_en = js.find("\n};", men.start())
    es = _bloque(js, mes.start(), men.start())
    en = _bloque(js, men.start(), fin_en if fin_en > 0 else len(js))
    faltan_en = sorted(es - en)
    faltan_es = sorted(en - es)

    idx = leer_json("data/resumenes/index.json", {}) or {}
    temas_en = leer_json("data/temas_en.json", {}) or {}
    temas = {}
    for a in idx.get("asignaturas", []):
        if a.get("pais") != "US":
            continue
        d = leer_json("data/resumenes/%s.json" % a.get("id"), {}) or {}
        for t in d.get("temas", []):
            es_t = (t.get("tema_es") or "").strip()
            if not es_t:
                continue
            ok = es_t in temas_en or (t.get("tema_en") and t.get("tema_en") != es_t)
            temas[es_t] = temas.get(es_t, False) or bool(ok)
    n = len(temas)
    tr = sum(1 for v in temas.values() if v)
    cob = round(100.0 * tr / n, 1) if n else 100.0

    problemas = ["falta en inglés: " + k for k in faltan_en] + ["falta en español: " + k for k in faltan_es]
    sin = [t for t, v in temas.items() if not v]
    problemas += ["tema sin traducir: " + t[:70] for t in sin[:15]]
    aviso = bool(faltan_en or faltan_es or cob < 95)
    return {
        "estado": "aviso" if aviso else "ok",
        "resumen": ("Faltan %d textos en inglés, %d en español; temas de EE. UU. traducidos: %s%%" % (len(faltan_en), len(faltan_es), cob)) if aviso
        else "Web completa en los dos idiomas (%s%% de temas de EE. UU. traducidos)" % cob,
        "metricas": {"claves_es": len(es), "claves_en": len(en), "faltan_en": len(faltan_en), "faltan_es": len(faltan_es),
                     "temas_us": n, "temas_us_traducidos": tr, "cobertura_temas_pct": cob},
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
