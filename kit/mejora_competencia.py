# -*- coding: utf-8 -*-
"""Motor 5 · mejora diaria aprendida de la competencia (solo libreria estandar).

1) Lee las ideas que kit/competencia_engine.py saca cada dia de los mapas del sitio PUBLICOS de 3 competidores
   (Kaplan, Test Prep Review y Magoosh, respetando su robots.txt; solo se usa el tema de cada direccion nueva).
2) Cuenta en que examenes de EE. UU. esta invirtiendo la competencia en los ultimos 30 dias.
3) Aplica UNA mejora comprobada en nuestra web: ordena los examenes destacados de la portada para EE. UU.
   segun ese interes, pero solo con examenes que de verdad tenemos (con resumen y temas en data/resumenes).
   Escribe data/foco_competencia.json, que la web lee; si el archivo falta o esta vacio, la web usa su orden fijo.
Nunca copia textos, precios ni contenido de nadie. Uso: python kit/mejora_competencia.py [--seco]"""
import os
import re
import sys
from datetime import datetime, timedelta

from kit_comun import RAIZ, ahora, telegram, guardar, hoy, leer

# etiqueta que se ve en la portada -> (palabras que la identifican en una direccion, examenes nuestros que la respaldan)
EXAMENES = [
    ("USMLE", r"\busmle\b|\bstep[ -]?[123]\b|\bstep ?2 ?ck\b", ["usmle"]),
    ("SAT", r"\bsat\b|\bpsat\b", ["sat"]),
    ("ACT", r"\bact\b", ["act"]),
    ("LSAT", r"\blsat\b", ["lsat"]),
    ("AP", r"\bap\b|advanced placement", ["ap-exams-biology", "ap-exams-calculus-ab", "ap-exams-chemistry"]),
    ("GRE", r"\bgre\b", ["gre", "gre-subject"]),
    ("TOEFL", r"\btoefl\b", ["toefl"]),
    ("IELTS", r"\bielts\b", ["ielts"]),
    ("Citizenship", r"citizenship|naturali[sz]ation|civics", ["us-naturalization-test"]),
    ("Bar exam", r"\bbar exam\b|\bmbe\b|\bmee\b|\bube\b", ["ube", "ube-mee"]),
    ("MPRE", r"\bmpre\b", ["mpre"]),
]
FIJO = ["USMLE", "SAT", "ACT", "LSAT", "AP", "GRE", "TOEFL", "Citizenship"]
MAX_CHIPS = 8


def tenemos(ids):
    """Comprobacion: el examen existe en nuestra web con resumen y temas reales."""
    for i in ids:
        d = leer("data/resumenes/%s.json" % i, {}) or {}
        if d.get("temas"):
            return True
    # el SAT vive en su pagina propia de EE. UU.
    return "sat" in ids and os.path.exists(os.path.join(RAIZ, "us", "sat-question-breakdown.html"))


def main():
    seco = "--seco" in sys.argv
    comp = leer("data/competencia.json", {}) or {}
    limite = (ahora() - timedelta(days=30)).strftime("%Y-%m-%d")
    ideas = [x for x in comp.get("ideas", []) if str(x.get("fecha", "")) >= limite]
    cuenta = {}
    for x in ideas:
        texto = (" %s %s " % (x.get("tema", ""), x.get("url", ""))).lower().replace("-", " ").replace("/", " ")
        for etiqueta, patron, _ in EXAMENES:
            if re.search(patron, texto):
                cuenta[etiqueta] = cuenta.get(etiqueta, 0) + 1
    validos = [(e, ids) for e, _, ids in EXAMENES if tenemos(ids)]
    # orden: interes de la competencia (desc) y, a igualdad, el orden fijo de siempre
    pos = {e: i for i, e in enumerate(FIJO)}
    orden = sorted((e for e, _ in validos), key=lambda e: (-cuenta.get(e, 0), pos.get(e, 99)))
    chips = orden[:MAX_CHIPS]
    antes = (leer("data/foco_competencia.json", {}) or {}).get("chips_us") or FIJO
    cambio = chips != antes and sum(cuenta.values()) > 0
    salida = {
        "actualizado": ahora().isoformat(timespec="seconds"),
        "ideas_30_dias": len(ideas),
        "interes": dict(sorted(cuenta.items(), key=lambda kv: -kv[1])),
        "chips_us": chips if sum(cuenta.values()) > 0 else FIJO,
        "mejora": ("portada EE. UU.: exámenes destacados reordenados según lo que más trabaja la competencia"
                   if cambio else "sin cambios: el orden actual ya coincide o aún no hay datos de la competencia"),
        "comprobado": "solo exámenes con resumen real en data/resumenes o página propia",
    }
    if seco:
        print("En seco:", salida["chips_us"], salida["interes"])
        return 0
    guardar("data/foco_competencia.json", salida)
    hist = leer("data/mejoras_competencia.json", []) or []
    hist.append({"fecha": hoy(), "mejora": salida["mejora"], "chips_us": salida["chips_us"]})
    guardar("data/mejoras_competencia.json", hist[-90:])
    if cambio:
        telegram("📈 Study Analytic: la competencia está publicando sobre todo de %s. He puesto esos exámenes primero en la portada para EE. UU." % ", ".join(chips[:3]))
    print("Mejora:", salida["mejora"], salida["chips_us"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
