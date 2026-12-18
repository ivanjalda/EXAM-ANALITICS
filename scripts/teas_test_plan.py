#!/usr/bin/env python3
"""Páginas del ATI TEAS (examen de acceso a las escuelas de enfermería de EE. UU.) en us/ (inglés) y es-us/ (español).

Los datos salen de data/teas_test_plan.json, copiados de las páginas oficiales de ATI (ATI TEAS Version 7),
con sus enlaces y fecha de comprobación. No inventa preguntas ni cifras: solo el reparto oficial de
preguntas, minutos y áreas. No da precios ni reglas de repetición porque los pone cada escuela.
Al terminar rehace el bloque «Other U.S. exams» con scripts/relacionados_us.py.
Uso: python3 scripts/teas_test_plan.py   (reescribe las dos páginas; seguro repetirlo)
"""
import html
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
WEB = "https://studyanalytic.com/"
STRIPE = "https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J"  # enlace Premium que ya usa la web
EN, ES = "us/ati-teas-test-breakdown.html", "es-us/ati-teas-temas-y-preguntas.html"
e = html.escape

T = {
    "en": {
        "title": "ATI TEAS 7 test breakdown: questions per section and topic · Study Analytic",
        "h1": "ATI TEAS 7: how many questions per section and topic",
        "desc": "Official ATI TEAS 7 breakdown on one page: 170 questions in 209 minutes, Reading, Math, Science and English with their questions, minutes and sub-areas, and a study order that follows the points.",
        "kicker": "Study Analytic · Official ATI data · Nursing school entrance",
        "nav": "<a href=\"../us/index.html\">USA exams</a><a href=\"../#/resumenes\">Summaries</a><a href=\"../#/planes\">Plans</a>",
    },
    "es": {
        "title": "ATI TEAS 7: temas y preguntas por sección · Study Analytic",
        "h1": "ATI TEAS 7: cuántas preguntas hay de cada sección y tema",
        "desc": "El reparto oficial del ATI TEAS 7 en una página: 170 preguntas en 209 minutos, Lectura, Matemáticas, Ciencias e Inglés con sus preguntas, minutos y áreas, y un orden de estudio que sigue a los puntos.",
        "kicker": "Study Analytic · Datos oficiales de ATI · Acceso a enfermería en EE. UU.",
        "nav": "<a href=\"../es-us/index.html\">Exámenes de EE. UU.</a><a href=\"../#/resumenes\">Resúmenes</a><a href=\"../#/planes\">Planes</a>",
    },
}


def datos():
    with open(os.path.join(RAIZ, "data", "teas_test_plan.json"), encoding="utf-8") as f:
        return json.load(f)


def areas_ordenadas(d):
    return sorted(((a, s) for s in d["secciones"] for a in s["areas"]), key=lambda x: -x[0]["n"])


def faq(d, lang):
    x = d["examen"]
    sec = d["secciones"]
    top = areas_ordenadas(d)[:3]
    ciencias = next(s for s in sec if s["en"] == "Science")
    if lang == "en":
        return [
            ("How many questions are on the ATI TEAS 7?",
             "%d questions in %d minutes: %d are scored and %d are unscored pretest questions that look the same as the rest (ATI)." % (x["total"], x["minutos"], x["puntuan"], x["prueba"])),
            ("How long is each TEAS section?",
             "; ".join("%s: %d questions in %d minutes" % (s["en"], s["total"], s["minutos"]) for s in sec) + ". There is an optional %d-minute break after Math." % x["descanso_min"]),
            ("What is tested most on the TEAS?",
             "The three largest sub-areas by scored questions are %s." % ", ".join("%s (%s, %d)" % (a["en"], s["en"], a["n"]) for a, s in top)),
            ("Which section has the most questions?",
             "Science, with %d questions (%d scored); %d of its scored questions are human anatomy and physiology." % (ciencias["total"], sum(a["n"] for a in ciencias["areas"]), ciencias["areas"][0]["n"])),
            ("Where does this data come from?",
             "Only from ATI's official TEAS pages, checked on %s. Passing scores, fees and retake rules are set by each nursing program, so check with yours. Study Analytic is not affiliated with ATI." % d["comprobado"]),
        ]
    return [
        ("¿Cuántas preguntas tiene el ATI TEAS 7?",
         "%d preguntas en %d minutos: %d puntúan y %d son preguntas de prueba que no puntúan y no se distinguen del resto (ATI)." % (x["total"], x["minutos"], x["puntuan"], x["prueba"])),
        ("¿Cuánto dura cada sección del TEAS?",
         "; ".join("%s: %d preguntas en %d minutos" % (s["es"], s["total"], s["minutos"]) for s in sec) + ". Hay un descanso opcional de %d minutos después de Matemáticas." % x["descanso_min"]),
        ("¿Qué es lo que más sale en el TEAS?",
         "Las tres áreas con más preguntas que puntúan son %s." % ", ".join("%s (%s, %d)" % (a["es"], s["es"], a["n"]) for a, s in top)),
        ("¿Qué sección tiene más preguntas?",
         "Ciencias, con %d preguntas (%d puntúan); %d de las que puntúan son de anatomía y fisiología humana." % (ciencias["total"], sum(a["n"] for a in ciencias["areas"]), ciencias["areas"][0]["n"])),
        ("¿De dónde salen estos datos?",
         "Solo de las páginas oficiales del TEAS de ATI, comprobadas el %s. La nota de corte, el precio y las reglas para repetir las pone cada escuela de enfermería: confírmalas con la tuya. Study Analytic no tiene relación con ATI." % d["comprobado"]),
    ]


def cabecera(d, lang):
    t = T[lang]
    url = EN if lang == "en" else ES
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": t["h1"], "description": t["desc"], "inLanguage": lang,
           "url": WEB + url, "dateModified": d["comprobado"], "image": WEB + "img/og-image.png",
           "author": {"@type": "Organization", "name": "Study Analytic"},
           "publisher": {"@type": "Organization", "name": "Study Analytic", "logo": {"@type": "ImageObject", "url": WEB + "img/logo-512.png"}}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq(d, lang)]}]
    return ("<!DOCTYPE html>\n<html lang=\"%s\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
            "<title>%s</title><meta name=\"description\" content=\"%s\"><link rel=\"canonical\" href=\"%s\">"
            "<link rel=\"alternate\" hreflang=\"en\" href=\"%s\"><link rel=\"alternate\" hreflang=\"es\" href=\"%s\"><link rel=\"alternate\" hreflang=\"x-default\" href=\"%s\">\n"
            "<link rel=\"icon\" href=\"../favicon.ico\"><link rel=\"stylesheet\" href=\"../assets/style.css\">\n"
            "<meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\"><meta property=\"og:image\" content=\"%simg/og-image.png\"><meta property=\"og:type\" content=\"article\"><meta property=\"og:url\" content=\"%s\">\n"
            "<meta name=\"twitter:card\" content=\"summary_large_image\"><script type=\"application/ld+json\">%s</script>\n"
            "<style>.art{max-width:none}.art h2{margin-top:28px}.art p,.art li{color:#cbd5e1;font-size:16px}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}.art a{word-break:break-word}"
            ".t td{vertical-align:top}.tw{overflow-x:auto}.cb{min-width:90px}@media(max-width:640px){.cb{display:none}}.bar1{height:8px;border-radius:4px;background:var(--gold,#d4af37);min-width:4px}</style>\n"
            "</head>\n<body><header class=\"top\"><div class=\"wrap bar\"><a class=\"brand\" href=\"../#/inicio\"><img src=\"../img/logo.svg\" alt=\"Study Analytic\" width=\"36\" height=\"36\"><span>STUDY ANALYTIC</span></a>\n"
            "<nav class=\"menu simple\" style=\"display:flex\">%s</nav><a class=\"btn sm gold\" href=\"%s\" rel=\"noopener\">⭐ Premium</a></div></header>\n"
            % (lang, e(t["title"]), e(t["desc"]), WEB + url, WEB + EN, WEB + ES, WEB + EN, e(t["h1"]), e(t["desc"]), WEB, WEB + url,
               json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), t["nav"], STRIPE))


CTA = {
    "en": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Create my free study space</a><a class='btn' href='../examenes/ati-teas.html'>🗓️ TEAS requirements and official links</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · €5/month</a></div><p><small style='color:var(--mut)'>Free: this page and your study space with your exam date and reminders. "
           "Premium (€5/month) adds Telegram alerts for dates and deadlines, a daily summary and a study plan ordered by what is tested most. Billed in euros; your card converts it to dollars automatically. Cancel anytime.</small></p>" % STRIPE),
    "es": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Crear mi espacio de estudio gratis</a><a class='btn' href='../examenes/ati-teas.html'>🗓️ Requisitos y enlaces oficiales del TEAS</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · 5 €/mes</a></div><p><small style='color:var(--mut)'>Gratis: esta página y tu espacio de estudio con la fecha de tu examen y recordatorios. "
           "Premium (5 €/mes) añade avisos por Telegram de plazos y fechas, resumen diario y plan de estudio ordenado por lo que más sale. Cancela cuando quieras.</small></p>" % STRIPE),
}

PIE = {
    "en": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic is not affiliated with or endorsed by ATI (Assessment Technologies Institute) or any exam body. ATI TEAS® and TEAS® are registered trademarks of Assessment Technologies Institute, LLC; we only use officially published information.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
    "es": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Aviso legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic no está afiliado ni respaldado por ATI (Assessment Technologies Institute) ni por ningún organismo examinador. ATI TEAS® y TEAS® son marcas registradas de Assessment Technologies Institute, LLC; solo usamos información publicada oficialmente.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
}


def pagina(d, lang):
    en = lang == "en"
    t = T[lang]
    x = d["examen"]
    sec = d["secciones"]
    s = cabecera(d, lang)
    s += "<main class=\"wrap\"><article class=\"panel art\"><div class='kicker'>%s</div><h1>%s</h1>" % (t["kicker"], e(t["h1"]))
    if en:
        s += ("<p class='lead'>Many U.S. nursing programs ask for the <b>ATI TEAS</b> before admission. ATI publishes exactly how many questions come from each section and topic. "
              "Here it is on one page, so you spend your study time where the points are.</p>")
        s += "<p><small>Already in nursing school? <a href='../us/nclex-rn-test-plan-topics.html'>See the NCLEX-RN 2026 test plan →</a></small></p>"
    else:
        s += ("<p class='lead'>Muchas escuelas de enfermería de EE. UU. piden el <b>ATI TEAS</b> para entrar. ATI publica cuántas preguntas salen de cada sección y tema. "
              "Aquí lo tienes en una página, para que dediques tu tiempo de estudio a lo que más puntúa.</p>")
        s += "<p><small>¿Ya estudias Enfermería? <a href='../es-us/temas-nclex-rn-plan-de-examen.html'>Ver el plan del NCLEX-RN 2026 →</a></small></p>"
    s += CTA[lang]
    # Secciones
    s += "<h2>📝 %s</h2>" % ("The 4 sections: questions and time" if en else "Las 4 secciones: preguntas y tiempo")
    s += "<div class='tw'><table class='t'><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr>" % (
        ("Section", "Questions", "Scored", "Minutes") if en else ("Sección", "Preguntas", "Puntúan", "Minutos"))
    for z in sec:
        nombre = e(z["en"]) if en else "%s <small style='color:var(--mut)'>(%s)</small>" % (e(z["es"]), e(z["en"]))
        s += "<tr><td><b>%s</b></td><td>%d</td><td>%d</td><td>%d</td></tr>" % (nombre, z["total"], sum(a["n"] for a in z["areas"]), z["minutos"])
    s += "<tr><td><b>%s</b></td><td><b>%d</b></td><td><b>%d</b></td><td><b>%d</b></td></tr></table></div>" % ("Total", x["total"], x["puntuan"], x["minutos"])
    if en:
        s += ("<p><small style='color:var(--mut)'>%d of the %d questions are unscored pretest items that look like the rest, so answer every question as if it counts. "
              "There is an optional %d-minute break after Math.</small></p>") % (x["prueba"], x["total"], x["descanso_min"])
    else:
        s += ("<p><small style='color:var(--mut)'>%d de las %d preguntas son de prueba, no puntúan y no se distinguen del resto: contesta todas como si contaran. "
              "Hay un descanso opcional de %d minutos después de Matemáticas. Los nombres en español son traducción nuestra; el oficial va entre paréntesis.</small></p>") % (x["prueba"], x["total"], x["descanso_min"])
    # Áreas
    ar = areas_ordenadas(d)
    maxn = ar[0][0]["n"]
    s += "<h2>📊 %s</h2>" % ("Every topic ranked by scored questions" if en else "Todos los temas ordenados por preguntas que puntúan")
    s += "<div class='tw'><table class='t'><tr><th>#</th><th>%s</th><th>%s</th><th>%s</th><th class='cb'></th></tr>" % (
        ("Topic", "Section", "Scored questions") if en else ("Tema", "Sección", "Preguntas que puntúan"))
    for i, (a, z) in enumerate(ar, 1):
        nombre = e(a["en"]) if en else "%s <small style='color:var(--mut)'>(%s)</small>" % (e(a["es"]), e(a["en"]))
        s += "<tr><td>%d</td><td><b>%s</b></td><td>%s</td><td>%d · %d%%</td><td class='cb'><div class='bar1' style='width:%d%%'></div></td></tr>" % (
            i, nombre, e(z["en" if en else "es"]), a["n"], round(100 * a["n"] / x["puntuan"]), round(100 * a["n"] / maxn))
    s += "</table></div>"
    top3 = ar[:3]
    suma = sum(a["n"] for a, _ in top3)
    if en:
        s += "<h2>🎯 Study order that follows the points</h2><ol>"
        s += "".join("<li><b>%s</b> (%s) — %d scored questions.</li>" % (e(a["en"]), e(z["en"]), a["n"]) for a, z in top3)
        s += ("</ol><p>Together these three topics are <b>%d of the %d</b> scored questions (%d%%). Start there, then cover the rest of the table from top to bottom.</p>"
              % (suma, x["puntuan"], round(100 * suma / x["puntuan"])))
    else:
        s += "<h2>🎯 Orden de estudio que sigue a los puntos</h2><ol>"
        s += "".join("<li><b>%s</b> (%s) — %d preguntas que puntúan.</li>" % (e(a["es"]), e(z["es"]), a["n"]) for a, z in top3)
        s += ("</ol><p>Entre los tres suman <b>%d de las %d</b> preguntas que puntúan (%d %%). Empieza por ahí y después sigue la tabla de arriba abajo.</p>"
              % (suma, x["puntuan"], round(100 * suma / x["puntuan"])))
    s += CTA[lang]
    s += "<h2>❓ %s</h2>" % ("Frequently asked questions" if en else "Preguntas frecuentes")
    s += "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(a)) for q, a in faq(d, lang))
    if en:
        s += ("<p><small style='color:var(--mut)'>Sources: <a href='%s' target='_blank' rel='noopener'>TEAS exam details (ATI)</a> · <a href='%s' target='_blank' rel='noopener'>ATI TEAS 7 content areas (ATI help center)</a> · "
              "checked %s. Always confirm with your nursing program and atitesting.com.</small></p>") % (e(d["fuente"]), e(d["fuente_ayuda"]), d["comprobado"])
        s += "<p><a href='../%s' hreflang='es'>Léelo en español →</a></p>" % ES
    else:
        s += ("<p><small style='color:var(--mut)'>Fuentes: <a href='%s' target='_blank' rel='noopener'>TEAS exam details (ATI)</a> · <a href='%s' target='_blank' rel='noopener'>áreas del ATI TEAS 7 (centro de ayuda de ATI)</a> · "
              "comprobado el %s. Confírmalo siempre con tu escuela de enfermería y en atitesting.com.</small></p>") % (e(d["fuente"]), e(d["fuente_ayuda"]), d["comprobado"])
        s += "<p><a href='../%s' hreflang='en'>Read it in English →</a></p>" % EN
    s += "<!--rel--><!--/rel--></article></main>\n" + PIE[lang]
    return s


def main():
    d = datos()
    for lang, ruta in (("en", EN), ("es", ES)):
        with open(os.path.join(RAIZ, ruta), "w", encoding="utf-8") as f:
            f.write(pagina(d, lang))
        print("escrita", ruta)
    try:
        import relacionados_us
        relacionados_us.aplicar(RAIZ)
    except Exception as ex:  # el bloque de relacionados es un extra: si falla, la página sigue bien
        print("relacionados_us con avisos:", ex)


if __name__ == "__main__":
    main()
