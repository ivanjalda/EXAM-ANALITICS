#!/usr/bin/env python3
"""Páginas del HESI A2 (examen de acceso a enfermería de Elsevier en EE. UU.) en us/ (inglés) y es-us/ (español).

El HESI A2 es el otro gran examen de acceso a las escuelas de enfermería de EE. UU. (junto al ATI TEAS).
Cada escuela elige qué secciones pide y su nota, así que la página explica eso con datos comprobados:
las secciones que nombra el libro oficial de HESI/Elsevier y el ejemplo público de una escuela concreta
(Tarrant County College), con sus enlaces y fecha. No inventa cifras: todo sale de data/hesi_a2.json.
Al terminar rehace el bloque «Other U.S. exams» con scripts/relacionados_us.py.
Uso: python3 scripts/hesi_a2.py   (reescribe las dos páginas; seguro repetirlo)
"""
import html
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
WEB = "https://studyanalytic.com/"
STRIPE = "https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J"  # enlace Premium que ya usa la web
EN, ES = "us/hesi-a2-exam-sections.html", "es-us/hesi-a2-secciones-y-preguntas.html"
TEAS_EN, TEAS_ES = "us/ati-teas-test-breakdown.html", "es-us/ati-teas-temas-y-preguntas.html"
NCLEX_EN, NCLEX_ES = "us/nclex-rn-test-plan-topics.html", "es-us/temas-nclex-rn-plan-de-examen.html"
e = html.escape

T = {
    "en": {
        "title": "HESI A2 exam sections and questions · Study Analytic",
        "h1": "HESI A2: sections, questions and how your school chooses them",
        "desc": "HESI A2 nursing entrance exam explained on one page: the sections Elsevier offers, a real school's official setup (questions, hours, retakes) and how to know which ones you will take.",
        "kicker": "Study Analytic · Official sources · Nursing school entrance",
        "nav": "<a href=\"../us/index.html\">USA exams</a><a href=\"../#/resumenes\">Summaries</a><a href=\"../#/planes\">Plans</a>",
    },
    "es": {
        "title": "HESI A2: secciones y preguntas del examen · Study Analytic",
        "h1": "HESI A2: secciones, preguntas y cómo las elige tu escuela",
        "desc": "El examen de acceso a enfermería HESI A2 en una página: las secciones que ofrece Elsevier, el ejemplo oficial de una escuela real (preguntas, horas y repeticiones) y cómo saber cuáles te tocan.",
        "kicker": "Study Analytic · Fuentes oficiales · Acceso a enfermería en EE. UU.",
        "nav": "<a href=\"../es-us/index.html\">Exámenes de EE. UU.</a><a href=\"../#/resumenes\">Resúmenes</a><a href=\"../#/planes\">Planes</a>",
    },
}


def datos():
    with open(os.path.join(RAIZ, "data", "hesi_a2.json"), encoding="utf-8") as f:
        return json.load(f)


def faq(d, lang):
    so = d["secciones_oficiales"]
    actuales = [s for s in so["lista"] if not s.get("solo_edicion_anterior")]
    ej = d["ejemplo_escuela"]
    tot = sum(s["preguntas"] for s in ej["secciones"])
    if lang == "en":
        return [
            ("What sections are on the HESI A2?",
             "The official HESI review book covers %s. Your nursing program decides which of them you take." % ", ".join(s["en"].lower() for s in actuales)),
            ("How many questions are on the HESI A2?",
             "It depends on the sections your school picks. For example, Tarrant County College publishes %s: %d questions in %d hours." % (
                 ", ".join("%s (%d)" % (s["en"].split(" (")[0], s["preguntas"]) for s in ej["secciones"]), tot, ej["horas"])),
            ("Is there a passing score on the HESI A2?",
             "Each nursing program sets its own minimum and decides which sections count, so check the admission page of the schools you apply to."),
            ("When do I get my HESI A2 results?",
             d["resultados"]["texto_en"] + " At Tarrant County College they are available %s hours after the exam." % ej["resultados_horas"]),
            ("How often can I retake the HESI A2?",
             "Each school sets its rule. Tarrant County College, for example, lets you test once every %d days." % ej["repetir_dias"]),
            ("Where does this data come from?",
             "Only from Elsevier's official pages and a school's official testing page, checked on %s. Study Analytic is not affiliated with Elsevier or HESI." % d["comprobado"]),
        ]
    return [
        ("¿Qué secciones tiene el HESI A2?",
         "El libro oficial de repaso de HESI cubre %s. Tu escuela de enfermería decide cuáles te tocan." % ", ".join(s["es"].lower() for s in actuales)),
        ("¿Cuántas preguntas tiene el HESI A2?",
         "Depende de las secciones que pida tu escuela. Por ejemplo, Tarrant County College publica %s: %d preguntas en %d horas." % (
             ", ".join("%s (%d)" % (s["es"].split(" (")[0], s["preguntas"]) for s in ej["secciones"]), tot, ej["horas"])),
        ("¿Hay nota de aprobado en el HESI A2?",
         "Cada escuela de enfermería pone su propio mínimo y decide qué secciones cuentan: míralo en la página de admisión de las escuelas a las que te presentas."),
        ("¿Cuándo salen los resultados del HESI A2?",
         d["resultados"]["texto_es"] + " En Tarrant County College están disponibles entre %s horas después del examen." % ej["resultados_horas"]),
        ("¿Cada cuánto puedo repetir el HESI A2?",
         "Lo decide cada escuela. Tarrant County College, por ejemplo, permite presentarse una vez cada %d días." % ej["repetir_dias"]),
        ("¿De dónde salen estos datos?",
         "Solo de páginas oficiales de Elsevier y de la página oficial de examen de una escuela, comprobadas el %s. Study Analytic no tiene relación con Elsevier ni con HESI." % d["comprobado"]),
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
            ".t td{vertical-align:top}.tw{overflow-x:auto}</style>\n"
            "</head>\n<body><header class=\"top\"><div class=\"wrap bar\"><a class=\"brand\" href=\"../#/inicio\"><img src=\"../img/logo.svg\" alt=\"Study Analytic\" width=\"36\" height=\"36\"><span>STUDY ANALYTIC</span></a>\n"
            "<nav class=\"menu simple\" style=\"display:flex\">%s</nav><a class=\"btn sm gold\" href=\"%s\" rel=\"noopener\">⭐ Premium</a></div></header>\n"
            % (lang, e(t["title"]), e(t["desc"]), WEB + url, WEB + EN, WEB + ES, WEB + EN, e(t["h1"]), e(t["desc"]), WEB, WEB + url,
               json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), t["nav"], STRIPE))


CTA = {
    "en": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Create my free study space</a><a class='btn' href='../%s'>📊 Compare with the ATI TEAS</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · €5/month</a></div><p><small style='color:var(--mut)'>Free: this page and your study space with your exam date and reminders. "
           "Premium (€5/month) adds Telegram alerts for dates and deadlines, a daily summary and a study plan ordered by what is tested most. Billed in euros; your card converts it to dollars automatically. Cancel anytime.</small></p>" % (TEAS_EN, STRIPE)),
    "es": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Crear mi espacio de estudio gratis</a><a class='btn' href='../%s'>📊 Compararlo con el ATI TEAS</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · 5 €/mes</a></div><p><small style='color:var(--mut)'>Gratis: esta página y tu espacio de estudio con la fecha de tu examen y recordatorios. "
           "Premium (5 €/mes) añade avisos por Telegram de plazos y fechas, resumen diario y plan de estudio ordenado por lo que más sale. Cancela cuando quieras.</small></p>" % (TEAS_ES, STRIPE)),
}

PIE = {
    "en": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic is not affiliated with or endorsed by Elsevier, HESI or any exam body or school. HESI® is a registered trademark of Elsevier; we only use officially published information.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
    "es": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Aviso legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic no está afiliado ni respaldado por Elsevier, HESI ni ningún organismo examinador o escuela. HESI® es una marca registrada de Elsevier; solo usamos información publicada oficialmente.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
}


def pagina(d, lang):
    en = lang == "en"
    t = T[lang]
    so, ej = d["secciones_oficiales"], d["ejemplo_escuela"]
    tot = sum(s["preguntas"] for s in ej["secciones"])
    s = cabecera(d, lang)
    s += "<main class=\"wrap\"><article class=\"panel art\"><div class='kicker'>%s</div><h1>%s</h1>" % (t["kicker"], e(t["h1"]))
    if en:
        s += ("<p class='lead'>Many U.S. nursing programs ask for the <b>HESI A2</b> (Elsevier's Admission Assessment) instead of the ATI TEAS. "
              "The key fact: <b>your school chooses which sections you take</b> and the score it needs. Here is what Elsevier offers and a real school's official setup, so you know what to expect.</p>")
        s += "<p><small>Applying with the TEAS instead? <a href='../%s'>ATI TEAS 7 breakdown →</a> · Already in nursing school? <a href='../%s'>NCLEX-RN 2026 test plan →</a></small></p>" % (TEAS_EN, NCLEX_EN)
    else:
        s += ("<p class='lead'>Muchas escuelas de enfermería de EE. UU. piden el <b>HESI A2</b> (el examen de admisión de Elsevier) en lugar del ATI TEAS. "
              "Lo más importante: <b>tu escuela elige qué secciones haces</b> y la nota que necesita. Aquí tienes lo que ofrece Elsevier y la configuración oficial de una escuela real, para que sepas qué te espera.</p>")
        s += "<p><small>¿Te piden el TEAS? <a href='../%s'>Reparto del ATI TEAS 7 →</a> · ¿Ya estudias Enfermería? <a href='../%s'>Plan del NCLEX-RN 2026 →</a></small></p>" % (TEAS_ES, NCLEX_ES)
    s += CTA[lang]
    # Secciones que ofrece Elsevier
    s += "<h2>📚 %s</h2>" % ("The sections Elsevier offers" if en else "Las secciones que ofrece Elsevier")
    s += "<div class='tw'><table class='t'><tr><th>%s</th><th>%s</th></tr>" % (("Section", "Area") if en else ("Sección", "Bloque"))
    for z in so["lista"]:
        nombre = e(z["en"]) if en else "%s <small style='color:var(--mut)'>(%s)</small>" % (e(z["es"]), e(z["en"]))
        bloque = ("Academic" if z["tipo"] == "academica" else "Science") if en else ("Académica" if z["tipo"] == "academica" else "Ciencias")
        if z.get("solo_edicion_anterior"):
            bloque += " · " + ("in the 5th edition of the official book" if en else "en la 5.ª edición del libro oficial")
        s += "<tr><td><b>%s</b></td><td>%s</td></tr>" % (nombre, bloque)
    s += "</table></div>"
    s += ("<p><small style='color:var(--mut)'>%s <a href='%s' target='_blank' rel='noopener'>%s</a>.</small></p>" % (
        "Source: table of contents of" if en else "Fuente: índice de", e(so["fuente"]), e(so["fuente_nombre"])))
    # Ejemplo real
    s += "<h2>🏫 %s</h2>" % ("A real example: %s" % e(ej["nombre"]) if en else "Un ejemplo real: %s" % e(ej["nombre"]))
    s += ("<p>%s</p>" % ("This school publishes exactly what its HESI A2 includes (page updated %s):" % ej["actualizado"] if en
                          else "Esta escuela publica exactamente qué incluye su HESI A2 (página actualizada el %s):" % ej["actualizado"]))
    s += "<div class='tw'><table class='t'><tr><th>%s</th><th>%s</th></tr>" % (("Section", "Questions") if en else ("Sección", "Preguntas"))
    for z in ej["secciones"]:
        s += "<tr><td><b>%s</b></td><td>%d</td></tr>" % (e(z["en"] if en else z["es"]), z["preguntas"])
    s += "<tr><td><b>Total</b></td><td><b>%d</b></td></tr></table></div>" % tot
    if en:
        s += ("<ul><li><b>Time:</b> %d hours in total.</li><li><b>Retakes:</b> once every %d days.</li><li><b>Results:</b> %s hours after the exam. %s</li></ul>"
              % (ej["horas"], ej["repetir_dias"], ej["resultados_horas"], e(d["resultados"]["texto_en"])))
        s += "<p><small style='color:var(--mut)'>Your school may ask for different sections (for example biology or chemistry) and set other rules: check its admission page.</small></p>"
    else:
        s += ("<ul><li><b>Tiempo:</b> %d horas en total.</li><li><b>Repetir:</b> una vez cada %d días.</li><li><b>Resultados:</b> entre %s horas después del examen. %s</li></ul>"
              % (ej["horas"], ej["repetir_dias"], ej["resultados_horas"], e(d["resultados"]["texto_es"])))
        s += "<p><small style='color:var(--mut)'>Tu escuela puede pedir otras secciones (por ejemplo biología o química) y otras reglas: míralo en su página de admisión. Los nombres en español son traducción nuestra; el oficial va entre paréntesis.</small></p>"
    # Cómo prepararlo
    if en:
        s += ("<h2>🎯 How to plan your study</h2><ol><li><b>Find out your sections.</b> Look at the admission page of each school you apply to and write down which HESI A2 sections it requires.</li>"
              "<li><b>Start with the long ones.</b> In the example above, reading, vocabulary, grammar and math are 55 questions each: they are most of the exam.</li>"
              "<li><b>Add the science your school asks for</b> (anatomy and physiology, biology or chemistry).</li>"
              "<li><b>Put the date in your study space</b> so the reminders keep you on track.</li></ol>")
    else:
        s += ("<h2>🎯 Cómo organizar el estudio</h2><ol><li><b>Averigua tus secciones.</b> Mira la página de admisión de cada escuela a la que te presentas y apunta qué secciones del HESI A2 pide.</li>"
              "<li><b>Empieza por las largas.</b> En el ejemplo de arriba, lectura, vocabulario, gramática y matemáticas son 55 preguntas cada una: son la mayor parte del examen.</li>"
              "<li><b>Añade la ciencia que pida tu escuela</b> (anatomía y fisiología, biología o química).</li>"
              "<li><b>Pon la fecha en tu espacio de estudio</b> para que los recordatorios te mantengan al día.</li></ol>")
    s += CTA[lang]
    s += "<h2>❓ %s</h2>" % ("Frequently asked questions" if en else "Preguntas frecuentes")
    s += "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(a)) for q, a in faq(d, lang))
    fuentes = ("<a href='%s' target='_blank' rel='noopener'>%s</a> · <a href='%s' target='_blank' rel='noopener'>Elsevier: HESI exam reports</a> · <a href='%s' target='_blank' rel='noopener'>%s</a>"
               % (e(so["fuente"]), e(so["fuente_nombre"]), e(d["resultados"]["fuente"]), e(ej["fuente"]), e(ej["nombre"])))
    if en:
        s += "<p><small style='color:var(--mut)'>Sources: %s · checked %s. Always confirm with your nursing program.</small></p>" % (fuentes, d["comprobado"])
        s += "<p><a href='../%s' hreflang='es'>Léelo en español →</a></p>" % ES
    else:
        s += "<p><small style='color:var(--mut)'>Fuentes: %s · comprobado el %s. Confírmalo siempre con tu escuela de enfermería.</small></p>" % (fuentes, d["comprobado"])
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
