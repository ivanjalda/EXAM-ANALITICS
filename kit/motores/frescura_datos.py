# -*- coding: utf-8 -*-
"""Motor de frescura de datos: avisa si los resumenes de examenes se quedan viejos o si las cifras globales bajan.

Que mide: cuantos resumenes de data/resumenes llevan mas de 30 dias sin actualizarse (usa su fecha
"actualizado"/"generado"/"fecha" o, si no la tiene, la del archivo) y compara las cifras globales del
indice (pruebas, examenes analizados, preguntas) con la ejecucion anterior.
Por que ayuda a vender: datos al dia dan confianza al estudiante y razones para volver y pagar el Premium.
Solo mide, no modifica nada.
"""
import glob
import os
import re
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "frescura_datos"
NOMBRE = "Frescura de datos"
CLAVES_FECHA = ("actualizado", "generado", "fecha", "updated", "generated", "date")


def fecha_de(j, f):
    if isinstance(j, dict):
        for k in CLAVES_FECHA:
            v = j.get(k)
            if isinstance(v, str):
                m = re.match(r"(\d{4})-(\d{2})-(\d{2})", v)
                if m:
                    try:
                        return datetime(int(m[1]), int(m[2]), int(m[3]), tzinfo=timezone.utc).timestamp()
                    except ValueError:
                        pass
    return os.path.getmtime(f)


def medir(seco):
    ahora = time.time()
    viejos = 0
    n = 0
    suma_preg = 0
    problemas = []
    for f in sorted(glob.glob(ruta("data", "resumenes", "*.json"))):
        if os.path.basename(f) == "index.json":
            continue
        j = leer_json(os.path.relpath(f, RAIZ), None)
        n += 1
        if isinstance(j, dict):
            v = j.get("n_preguntas")
            if isinstance(v, (int, float)):
                suma_preg += int(v)
        dias = (ahora - fecha_de(j, f)) / 86400.0
        if dias > 30:
            viejos += 1
            problemas.append("%s lleva %d dias sin actualizarse" % (os.path.basename(f), dias))
    idx = leer_json("data/resumenes/index.json", {}) or {}
    total = idx.get("total") or len(idx.get("asignaturas") or [])
    exam = idx.get("examenes_analizados") or 0
    preg = idx.get("preguntas_total") or suma_preg
    m = {"resumenes": n, "viejos_30d": viejos, "total_pruebas": total, "examenes_analizados": exam, "preguntas_total": preg}
    ant = (leer_json("data/motores/frescura_datos.json", {}) or {}).get("metricas") or {}
    bajan = []
    for k in ("total_pruebas", "examenes_analizados", "preguntas_total"):
        if isinstance(ant.get(k), (int, float)) and m[k] < ant[k]:
            bajan.append("%s baja de %s a %s" % (k, ant[k], m[k]))
    problemas = bajan + problemas
    pct = 100.0 * viejos / n if n else 0
    aviso = pct > 10 or bool(bajan)
    return {
        "estado": "aviso" if aviso else "ok",
        "resumen": "%d de %d resumenes con mas de 30 dias (%d%%)%s" % (viejos, n, round(pct), "; hay cifras globales que bajan" if bajan else ""),
        "metricas": m,
        "problemas": problemas,
        "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
