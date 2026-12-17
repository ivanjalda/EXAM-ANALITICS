#!/usr/bin/env python3
"""Página «Oposiciones de Enfermería: temario, examen y temas que más caen» (oposiciones/).

Sale solo de datos guardados en el repositorio, sin inventar:
- data/temario_enfermeria.json: temario oficial copiado del BOE (con su enlace y fecha de comprobación).
- data/frecuencias.json: temas contados en exámenes oficiales (OPE Sacyl Enfermero/a y EIR).
- data/convocatorias.json: avisos del BOE que el motor diario ya recoge (se filtran los de Enfermería).
Uso: python3 scripts/oposiciones_enfermeria.py   (reescribe la página; seguro repetirlo)
"""
import html
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = "https://studyanalytic.com/"
STRIPE = "https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J"  # enlace Premium que ya usa la web
RUTA = "oposiciones/oposiciones-enfermeria-temario.html"
e = html.escape


def leer(n, defecto=None):
    try:
        with open(os.path.join(RAIZ, "data", n), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return defecto


def pct(v):
    return ("%.1f" % v).rstrip("0").rstrip(".").replace(".", ",")


def es_enfermeria(c):
    t = (c.get("epigrafe", "") + " " + c.get("titulo", ""))
    if "nfermer" not in t:
        return False
    # fuera los que solo son de TCAE (Técnico en Cuidados Auxiliares de Enfermería)
    sin_tcae = t.replace("Cuidados Auxiliares de Enfermería", "").replace("Cuidados Auxiliares de Enfermeria", "")
    return "nfermer" in sin_tcae


def dep(d):
    menores = {"de", "del", "la", "las", "los", "y", "e", "para", "a"}
    return " ".join(w if (i and w in menores) else w.capitalize() for i, w in enumerate(d.lower().split()))


def fecha_es(f):
    a, m, d = f.split("-")
    return "%d/%d/%s" % (int(d), int(m), a)


def main():
    tem = leer("temario_enfermeria.json")
    fr = (leer("frecuencias.json", {}) or {}).get("examenes", {})
    conv = [c for c in (leer("convocatorias.json", []) or []) if es_enfermeria(c)]
    conv.sort(key=lambda c: c.get("fecha", ""), reverse=True)
    conv = conv[:8]
    sacyl = fr.get("ope-sanidad-sacyl-enfermeria")
    eir = fr.get("eir")
    if not tem:
        print("Sin data/temario_enfermeria.json: no se escribe la página")
        return
    cv = tem["convocatoria"]
    n_esp = sum(len(b["temas"]) for b in tem["especificos"])
    n_com = len(tem["comunes"])
    hoy = (leer("frecuencias.json", {}) or {}).get("actualizado", tem.get("comprobado", ""))

    FAQ_CAE = "Mira la tabla «Lo que más cae» de esta página: sale de los exámenes oficiales que tenemos analizados."
    if sacyl and eir:
        leg = next((t for t in sacyl.get("ranking", []) if t.get("tema") == "Legislación sanitaria y estatutaria"), None)
        top_eir = sorted([t for t in eir.get("ranking", []) if t.get("tema") != "Otros"], key=lambda t: -t.get("porcentaje", 0))[:4]
        FAQ_CAE = ("%sEn la parte clínica del EIR (%d preguntas oficiales) los temas con más preguntas son %s." % (
            ("En la OPE Sacyl de Enfermería, la legislación sanitaria y estatutaria fue el %s %% de las preguntas. " % pct(leg["porcentaje"])) if leg else "",
            eir.get("preguntas", 0), ", ".join(t["tema"].lower() if not t["tema"].startswith("Metodolog") else t["tema"] for t in top_eir)))
    faq = [
        ("¿Qué temario entra en las oposiciones de Enfermería?",
         "Cada servicio de salud publica el suyo en su convocatoria, pero suele tener dos partes: una común de legislación sanitaria "
         "(Constitución, Ley General de Sanidad, autonomía del paciente, Estatuto Marco, igualdad, prevención de riesgos) y una específica de cuidados de enfermería. "
         "En la última convocatoria del BOE que analizamos hay %d temas comunes y %d específicos." % (n_com, n_esp)),
        ("¿Cómo es el examen?",
         "En esa convocatoria es un test de 100 preguntas más 10 de reserva, con 4 respuestas y una sola correcta, en 120 minutos, y después se valoran los méritos (concurso-oposición). "
         "Otras convocatorias pueden añadir supuestos prácticos: mira siempre las bases oficiales."),
        ("¿Qué temas caen más?",
         FAQ_CAE),
        ("¿Esto garantiza lo que va a caer?",
         "No. Es estadística de exámenes pasados para ordenar el estudio. El temario que manda es el de las bases oficiales de tu convocatoria."),
    ]
    h1 = "Oposiciones de Enfermería: temario, cómo es el examen y los temas que más caen"
    titulo = "Oposiciones Enfermería: temario oficial y temas que más caen · Study Analytic"
    desc = ("Temario de las oposiciones de Enfermería (%d temas comunes y %d específicos, BOE 2026), cómo es el examen tipo test "
            "y los temas que más caen según exámenes oficiales de la OPE y del EIR." % (n_com, n_esp))
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "inLanguage": "es",
           "url": WEB + RUTA, "dateModified": hoy, "image": WEB + "img/og-image.png",
           "author": {"@type": "Organization", "name": "Study Analytic"},
           "publisher": {"@type": "Organization", "name": "Study Analytic", "logo": {"@type": "ImageObject", "url": WEB + "img/logo-512.png"}}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Study Analytic", "item": WEB},
              {"@type": "ListItem", "position": 2, "name": "Oposiciones de Enfermería", "item": WEB + RUTA}]}]
    cta = ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Crear mi espacio de estudio gratis</a>"
           "<a class='btn' href='../examenes/ope-sanidad.html'>📋 Ficha de la OPE de sanidad</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · 5 €/mes</a></div>"
           "<p><small style='color:var(--mut)'>Gratis: esta página, los resúmenes por examen y tu espacio de estudio con fechas y recordatorios. "
           "Premium (5 €/mes) añade las listas completas de probabilidad, las preguntas repetidas con su respuesta oficial y simulacros en PDF de los exámenes que analizamos con exámenes oficiales anteriores. Cancela cuando quieras.</small></p>" % STRIPE)

    out = ["<!DOCTYPE html>\n<html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
           "<title>%s</title><meta name=\"description\" content=\"%s\"><link rel=\"canonical\" href=\"%s\">\n"
           "<link rel=\"icon\" href=\"../favicon.ico\"><link rel=\"stylesheet\" href=\"../assets/style.css\">\n"
           "<meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\"><meta property=\"og:image\" content=\"%simg/og-image.png\"><meta property=\"og:type\" content=\"article\"><meta property=\"og:url\" content=\"%s\">\n"
           "<meta name=\"twitter:card\" content=\"summary_large_image\"><script type=\"application/ld+json\">%s</script>\n"
           "<style>.art{max-width:none}.art h2{margin-top:28px}.art p,.art li{color:#cbd5e1;font-size:16px}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}.art a{word-break:break-word}.t td{vertical-align:top}.t li{font-size:14px}</style>\n"
           "</head>\n<body><header class=\"top\"><div class=\"wrap bar\"><a class=\"brand\" href=\"../#/inicio\"><img src=\"../img/logo.svg\" alt=\"Study Analytic\" width=\"36\" height=\"36\"><span>STUDY ANALYTIC</span></a>\n"
           "<nav class=\"menu simple\" style=\"display:flex\"><a href=\"../#/examenes\">Exámenes</a><a href=\"../#/resumenes\">Resúmenes</a><a href=\"../#/planes\">Planes</a></nav>"
           "<a class=\"btn sm gold\" href=\"%s\" rel=\"noopener\">⭐ Premium</a></div></header>\n"
           % (e(titulo), e(desc), WEB + RUTA, e(h1), e(desc), WEB, WEB + RUTA, json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), STRIPE)]
    out.append("<main class='wrap'><article class='panel art'><div class='kicker'>España · Sanidad · Datos oficiales</div><h1>%s</h1>" % e(h1))
    out.append("<p class='lead'>El temario de las oposiciones de Enfermería tiene <b>dos partes</b>: una común de <b>legislación sanitaria</b> y otra específica de <b>cuidados de enfermería</b>. "
               "Aquí tienes el temario oficial de la última convocatoria del BOE (%d temas comunes y %d específicos), cómo es el examen y <b>qué temas caen más</b> según los exámenes oficiales que hemos analizado.</p>" % (n_com, n_esp))
    out.append(cta)

    out.append("<h2>📢 La última convocatoria en el BOE</h2><table class='t'>"
               "<tr><td>Convocatoria</td><td><b>%s</b> · <a href='%s' target='_blank' rel='noopener'>ver en el BOE</a></td></tr>"
               "<tr><td>Plazas de Enfermero/a</td><td><b>%d</b> (acceso libre)</td></tr>"
               "<tr><td>Examen</td><td>%s</td></tr><tr><td>Requisito</td><td>%s</td></tr>"
               "<tr><td>Plazo para apuntarse</td><td>%s</td></tr><tr><td>Tasa</td><td>%s</td></tr></table>"
               "<p><small style='color:var(--mut)'>Datos copiados de %s, comprobado el %s. Cada comunidad (SAS, SERMAS, Sacyl, SERGAS…) convoca por su cuenta y su temario puede cambiar: compáralo siempre con las bases de tu convocatoria.</small></p>" % (
                   e(cv["organismo"]), e(tem["fuente"]), cv["plazas_enfermero"], e(cv["examen"]), e(cv["titulo"]), e(cv["plazo"]), e(cv["tasa"]),
                   e(tem["fuente_nombre"]), fecha_es(tem["comprobado"])))

    out.append("<h2>📚 Temario oficial: %d temas comunes</h2><ol>%s</ol>" % (n_com, "".join("<li>%s</li>" % e(t) for t in tem["comunes"])))
    out.append("<h2>🩺 Temario oficial: %d temas específicos de Enfermería</h2><div style='overflow-x:auto'><table class='t'><tr><th>Bloque</th><th>Temas</th></tr>%s</table></div>" % (
        n_esp, "".join("<tr><td><b>%s</b></td><td>%s</td></tr>" % (e(b["bloque"]), ", ".join(str(n) for n in b["temas"])) for b in tem["especificos"])))

    out.append("<h2>📊 Lo que más cae, con exámenes oficiales</h2>")
    if sacyl:
        rk = [t for t in sacyl.get("ranking", []) if t.get("tema") != "Otros"]
        otros = sum(t.get("porcentaje", 0) for t in sacyl.get("ranking", []) if t.get("tema") == "Otros")
        out.append("<h3>OPE Sacyl (Castilla y León) · Enfermero/a · examen %s</h3><p>Hemos clasificado sus <b>%d preguntas</b> por bloques. Un %s %% no encaja en ninguno de nuestros bloques fijos y no lo contamos en la lista.</p><ol>%s</ol>"
                   "<p><a href='../resumenes/ope-sanidad-sacyl-enfermeria.html'>Ver el resumen de la OPE Sacyl Enfermería →</a></p>" % (
                       ", ".join(str(a) for a in sacyl.get("convocatorias", [])), sacyl.get("preguntas", 0), pct(otros),
                       "".join("<li><b>%s</b> — %s %% de las preguntas</li>" % (e(t["tema"]), pct(t["porcentaje"])) for t in rk)))
    if eir:
        ca = sorted(eir.get("convocatorias", []))
        rk = sorted([t for t in eir.get("ranking", []) if t.get("tema") != "Otros"], key=lambda t: -t.get("porcentaje", 0))[:8]
        out.append("<h3>La parte clínica: EIR %d–%d (%d preguntas oficiales)</h3><p>El EIR no es una oposición, pero pregunta los mismos bloques de cuidados que la parte específica del temario. "
                   "Estos son los temas con más preguntas en sus exámenes oficiales:</p><ol>%s</ol><p><a href='../examenes/eir.html'>Ver la ficha del EIR →</a></p>" % (
                       ca[0], ca[-1], eir.get("preguntas", 0),
                       "".join("<li><b>%s</b> — %s %% de las preguntas · en %d de %d convocatorias</li>" % (
                           e(t["tema"]), pct(t["porcentaje"]), t.get("aparece_en", 0), len(ca)) for t in rk)))
    out.append("<p><small style='color:var(--mut)'>Datos actualizados el %s. Es estadística de exámenes pasados, no una garantía de lo que caerá: estudia todo el temario oficial.</small></p>" % (fecha_es(hoy) if hoy.count("-") == 2 else e(hoy)))

    if conv:
        out.append("<h2>🗓️ Avisos recientes del BOE para Enfermería</h2><ul>%s</ul><p><small style='color:var(--mut)'>Lista automática de los avisos del BOE que recoge cada día nuestro motor. Las convocatorias de cada comunidad salen en su propio boletín.</small></p>" % "".join(
            "<li><b>%s</b> · %s · <a href='%s' target='_blank' rel='noopener'>%s</a></li>" % (
                fecha_es(c["fecha"]), e(dep(c.get("departamento", ""))), e(c.get("html") or c.get("pdf", "")), e(c.get("titulo", "")[:220] + ("…" if len(c.get("titulo", "")) > 220 else "")))
            for c in conv))

    out.append("<h2>🧭 Cómo preparar la oposición paso a paso</h2><ol>"
               "<li><b>Descarga las bases de tu convocatoria</b> y marca los temas que coinciden con este temario.</li>"
               "<li><b>Empieza por la legislación</b> (Estatuto Marco, Ley General de Sanidad, autonomía del paciente): son leyes concretas y se repasan rápido.</li>"
               "<li><b>Sigue con los bloques clínicos que más caen</b>: salud pública, farmacología, metodología NANDA-NIC-NOC y médico-quirúrgica.</li>"
               "<li><b>Haz exámenes oficiales anteriores</b> con tiempo real (100 preguntas en 120 minutos) y apunta el tema de cada fallo.</li>"
               "<li><b>Apunta la fecha</b> en <a href='../#/mi-espacio'>Mi espacio</a> para recibir los avisos.</li></ol>")
    out.append("<h2>❓ Preguntas frecuentes</h2>" + "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(a)) for q, a in faq))
    out.append(cta)
    out.append("<p>También te puede servir: <a href='../guias/guia-eir-enfermero-interno-residente-como-prepararlo-paso-a-paso.html'>guía del EIR paso a paso</a> · "
               "<a href='../guias/como-ser-enfermeria-en-espana-y-en-ee-uu.html'>cómo ser enfermera en España y en EE. UU.</a> · "
               "<a href='../es-us/preguntas-repetidas-examenes.html'>preguntas repetidas en exámenes</a></p>")
    out.append("<h2>English summary</h2><p><b>Nursing civil-service exams in Spain (oposiciones de Enfermería)</b>: official syllabus from the BOE (%d common and %d nursing topics), "
               "a 100-question multiple-choice test in 120 minutes, and the most repeated topics from official past exams. For U.S. nursing, see the "
               "<a href='../examenes/nclex.html'>NCLEX-RN / NCLEX-PN page</a>.</p></article></main>\n" % (n_com, n_esp))
    out.append("<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Aviso legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">"
               "Study Analytic no está afiliado ni respaldado por ningún organismo examinador (Ministerio de Sanidad, Ministerio de Defensa, servicios de salud de las comunidades autónomas ni otros); "
               "solo usamos material publicado oficialmente.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n")
    os.makedirs(os.path.join(RAIZ, "oposiciones"), exist_ok=True)
    with open(os.path.join(RAIZ, RUTA), "w", encoding="utf-8") as f:
        f.write("".join(out))
    print("Oposiciones de Enfermería: %d temas comunes, %d específicos, %d avisos del BOE" % (n_com, n_esp, len(conv)))


if __name__ == "__main__":
    main()
