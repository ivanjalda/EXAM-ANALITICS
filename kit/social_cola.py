# -*- coding: utf-8 -*-
"""Study Analytic - prepara la cola de publicaciones de los proximos dias SOLO con datos reales
(convocatorias oficiales del BOE de data/convocatorias.json). No inventa nada: cada publicacion lleva el
enlace oficial. Mantiene lo ya publicado/avisado. Uso: python kit/social_cola.py [dias]"""
import sys
from datetime import datetime, timedelta, timezone

from kit_comun import config, guardar, leer

PREGUNTAS = ["¿Te presentas? ", ""]


def corto(t, n=210):
    t = " ".join((t or "").split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def main():
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    web = config()["web"]
    cola = leer("social/cola.json", {"posts": []}) or {"posts": []}
    usados = {p.get("fuente_id") for p in cola["posts"]}
    fechas = {p["date"] for p in cola["posts"]}
    conv = [c for c in (leer("data/convocatorias.json", []) or [])
            if c.get("id") not in usados and "convoca" in (c.get("titulo") or "").lower() and c.get("html")]
    conv.sort(key=lambda c: c.get("fecha", ""), reverse=True)
    hoy = datetime.now(timezone.utc)
    nuevos = 0
    for i in range(dias):
        d = (hoy + timedelta(days=i)).strftime("%Y-%m-%d")
        if d in fechas or not conv:
            continue
        c = conv.pop(0)
        pre = PREGUNTAS[(hoy.toordinal() + i) % 2]
        es = "%s📌 Convocatoria oficial (%s): %s\n\nFuente oficial (BOE): %s\n\nExámenes, fechas y estadísticas: %s\n\n#oposiciones #exámenes #empleopúblico" % (
            pre, c["fecha"], corto(c["titulo"]), c["html"], web)
        en = "📌 Official Spanish public-sector exam notice (%s), published in the BOE (in Spanish): %s\n\nOfficial source: %s\n\nExam dates and stats: %s" % (
            c["fecha"], corto(c["titulo"], 140), c["html"], web)
        cola["posts"].append({"id": d + "-conv", "date": d, "kind": c.get("tipo", "convocatoria"), "image_es": "", "image_en": "",
                              "caption_es": es, "caption_en": en, "fuente_id": c["id"], "revisado": True, "estado": {}})
        nuevos += 1
    cola["posts"] = sorted(cola["posts"], key=lambda p: p["date"])[-120:]
    guardar("social/cola.json", cola)
    print("Cola de publicaciones:", len(cola["posts"]), "(nuevas:", nuevos, ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
