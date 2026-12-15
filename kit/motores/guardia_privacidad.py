# -*- coding: utf-8 -*-
"""Motor GUARDIA DE PRIVACIDAD: vigila el repositorio publico.

Que mide: (a) correos personales publicados (solo se permiten @studyanalytic.com y el del propietario;
los de organismos oficiales citados como fuente se cuentan aparte); (b) claves o secretos (Stripe, GitHub,
Google, Telegram...) y (c) menciones a otros negocios del dueño en workflows y scripts, para que no se mezclen.
Por que ayuda a vender: una filtracion de datos o de claves destruye la confianza y puede costar dinero;
mantener cada negocio aislado evita errores graves. Solo mide; nunca escribe un secreto completo.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "guardia_privacidad"
NOMBRE = "Guardia de privacidad"
RE_MAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
PERMITIDOS = ("@studyanalytic.com", "community16jalda@gmail.com")
PERSONALES = ("gmail.", "hotmail.", "outlook.", "yahoo.", "live.", "icloud.", "proton", "aol.")
SECRETOS = [re.compile(p) for p in (
    r"sk_live_[A-Za-z0-9]+", r"sk_test_[A-Za-z0-9]+", r"rk_live_[A-Za-z0-9]+", r"whsec_[A-Za-z0-9]+",
    r"ghp_[A-Za-z0-9]+", r"github_pat_[A-Za-z0-9_]+", r"AIza[0-9A-Za-z_\-]{35}", r"\b\d{8,10}:[A-Za-z0-9_\-]{35}\b")]
MARCAS = re.compile(r"VISAGLOBO|LINGUATURBO|DAZMOND|DAZ_|VALMONT|NEXUS|PROMOZIA|SPORTEV|SINGVOZ|LOTOPULSE|REALTRIBU|NICHOPRO|EQUITY|AURORA", re.I)
BINARIAS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".woff", ".woff2", ".ttf", ".zip", ".pyc", ".mp4", ".mp3")


def _ficheros(patrones):
    res = set()
    for p in patrones:
        for f in glob.glob(ruta(p), recursive=True):
            if os.path.isfile(f):
                res.add(f)
    return sorted(res)


def _todos():
    for d, ds, fs in os.walk(RAIZ):
        ds[:] = [x for x in ds if x != ".git" and x != "node_modules"]
        for f in fs:
            if not f.lower().endswith(BINARIAS):
                yield os.path.join(d, f)


def _leer(p):
    try:
        with open(p, encoding="utf-8", errors="ignore") as fh:
            return fh.read()
    except Exception:
        return ""


def _rel(p):
    return os.path.relpath(p, RAIZ).replace(os.sep, "/")


def medir(seco):
    problemas = []
    personales = instit = 0
    vistos_inst = set()
    for f in _ficheros(["data/**/*.json", "**/*.html", "assets/*.js"]):
        rel = _rel(f)
        if rel.startswith(("node_modules/", ".git/")):
            continue
        for m in set(RE_MAIL.findall(_leer(f))):
            low = m.lower()
            dom = low.split("@", 1)[1]
            if low.endswith(PERMITIDOS[0]) or low == PERMITIDOS[1] or dom.endswith(("png", "jpg", "svg", "webp")):
                continue
            if any(dom.startswith(x) for x in PERSONALES) and rel.startswith(("data/resumenes/", "data/preguntas/", "data/bancos/")):
                # texto de un examen oficial publicado (p. ej. un enunciado que inventa un correo): no es un cliente
                instit += 1
                continue
            if any(dom.startswith(x) for x in PERSONALES):
                personales += 1
                problemas.append("%s: correo personal %s…" % (rel, low[:4]))
            else:
                if (rel, low) not in vistos_inst:
                    vistos_inst.add((rel, low))
                    instit += 1
    secretos = 0
    for f in _todos():
        t = _leer(f)
        for r in SECRETOS:
            for m in r.findall(t):
                secretos += 1
                problemas.append("%s: posible secreto %s…" % (_rel(f), m[:4]))
    menciones = 0
    for f in _ficheros([".github/workflows/*.yml", ".github/workflows/*.yaml", "kit/**/*.py"]):
        rel = _rel(f)
        if rel == "kit/motores/guardia_privacidad.py":
            continue
        marcas = {x.upper() for x in MARCAS.findall(_leer(f))}
        if marcas:
            menciones += 1
            problemas.append("%s: menciona otros negocios (%s)" % (rel, ", ".join(sorted(marcas))[:60]))
    estado = "fallo" if secretos else ("aviso" if personales or menciones else "ok")
    if estado == "ok":
        res = "Sin secretos ni correos personales; negocios separados (%d correos oficiales de fuentes)" % instit
    elif estado == "fallo":
        res = "Atención: %d posibles secretos publicados" % secretos
    else:
        res = "%d correos personales y %d archivos con menciones a otros negocios" % (personales, menciones)
    return {"estado": estado, "resumen": res,
            "metricas": {"correos_personales": personales, "secretos": secretos, "menciones_otros_negocios": menciones, "correos_institucionales": instit},
            "problemas": problemas, "arreglado": []}


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
