# -*- coding: utf-8 -*-
"""Motor de cobertura de practica: cuenta cuantos examenes tienen preguntas suficientes para practicar.

Que mide: para cada resumen listado en data/resumenes/index.json, las preguntas utilizables (simulacro y repetidas
con respuesta correcta y opciones = test; y las orales con " • " aparte) y cuantos examenes llegan a 10 o mas.
Por que ayuda a vender: practicar es lo que engancha y justifica Premium; los examenes con mas convocatorias y sin
practica son la mayor oportunidad de venta.
Solo mide, no modifica nada.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json  # noqa: E402

ID = "practica_cobertura"
NOMBRE = "Cobertura de practica"


def contar(j):
    """test = con opciones y correcta; oral = respuesta abierta practicable: orales con " • " y preguntas de
    desarrollo de un anio con correccion oficial publicada (asi las practica la web desde el 09/12)."""
    test = oral = 0
    resp = {str(o.get("anio")) for o in (j.get("oficiales") or []) if isinstance(o, dict) and o.get("respuestas")}
    for it in list(j.get("simulacro") or []) + list(j.get("repetidas") or []):
        if not isinstance(it, dict):
            continue
        texto = it.get("texto") or ""
        if it.get("correcta") and it.get("opciones"):
            test += 1
        elif " • " in texto:
            oral += 1
        elif len(texto) >= 40 and any(str(y)[:4] in resp for y in (it.get("anios") or [])):
            oral += 1
    return test, oral


def medir(seco):
    idx = leer_json("data/resumenes/index.json", {}) or {}
    asig = idx.get("asignaturas") or []
    if not asig:
        return {"estado": "fallo", "resumen": "no se puede leer data/resumenes/index.json", "metricas": {}, "problemas": ["indice vacio"]}
    n = con = tot = n_us = con_us = 0
    sin = []
    for a in asig:
        i = a.get("id", "")
        j = leer_json("data/resumenes/%s.json" % i, None)
        if j is None:
            continue
        t, o = contar(j)
        u = t + o
        n += 1
        tot += u
        es_us = a.get("pais") == "US"
        n_us += es_us
        if u >= 10:
            con += 1
            con_us += es_us
        else:
            sin.append((len(j.get("convocatorias") or []), i, u))
    sin.sort(key=lambda x: (-x[0], x[1]))
    pct = round(100.0 * con / n, 1) if n else 0
    return {
        "estado": "aviso" if pct < 50 else "ok",
        "resumen": "%d de %d examenes (%s%%) tienen 10 o mas preguntas para practicar; %d sin practica suficiente" % (con, n, pct, n - con),
        "metricas": {"examenes": n, "con_practica_10": con, "sin_practica": n - con, "pct_con_practica": pct, "preguntas_practica_total": tot, "examenes_us": n_us, "examenes_us_con_practica": con_us},
        "problemas": ["%s: %d convocatorias, %d preguntas de practica" % (i, c, u) for c, i, u in sin[:15]],
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
