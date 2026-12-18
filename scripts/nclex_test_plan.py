#!/usr/bin/env python3
"""Páginas del plan oficial NCLEX 2026 (RN y PN) en us/ (inglés) y es-us/ (español).

NCLEX-RN sale de data/nclex_test_plan.json y NCLEX-PN de data/nclex_pn_test_plan.json, copiados de los
planes oficiales de NCSBN (2026 NCLEX-RN Test Plan y 2026 NCLEX-PN Test Plan)
y del boletín oficial del candidato (abril de 2026), con sus enlaces y fecha de comprobación.
No inventa preguntas ni cifras: los porcentajes son los rangos oficiales y el «punto medio» es el que
publica el propio plan. Al terminar rehace el bloque «Other U.S. exams» con scripts/relacionados_us.py.
Uso: python3 scripts/nclex_test_plan.py   (reescribe las dos páginas; seguro repetirlo)
"""
import html
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
WEB = "https://studyanalytic.com/"
STRIPE = "https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J"  # enlace Premium que ya usa la web
e = html.escape

# Cada examen: su archivo de datos, sus dos páginas y sus textos. Las funciones usan EXAMEN (el que se escribe).
EXAMENES = {
    "rn": {"json": "nclex_test_plan.json", "en": "us/nclex-rn-test-plan-topics.html", "es": "es-us/temas-nclex-rn-plan-de-examen.html",
           "nombre": "NCLEX-RN", "marca": "NCLEX-RN®", "otro": "pn"},
    "pn": {"json": "nclex_pn_test_plan.json", "en": "us/nclex-pn-test-plan-topics.html", "es": "es-us/temas-nclex-pn-plan-de-examen.html",
           "nombre": "NCLEX-PN", "marca": "NCLEX-PN®", "otro": "rn"},
}
EXAMEN = "rn"


def cfg():
    return EXAMENES[EXAMEN]


def datos():
    with open(os.path.join(RAIZ, "data", cfg()["json"]), encoding="utf-8") as f:
        return json.load(f)


T_RN = {
    "en": {
        "title": "NCLEX-RN 2026 test plan: topics and percentages · Study Analytic",
        "h1": "NCLEX-RN 2026 test plan: what is tested and how much",
        "desc": "Official 2026 NCLEX-RN test plan in one page: the 8 Client Needs categories with their percentage of questions, study order, clinical judgment case studies, 85–150 questions and 5 hours.",
        "kicker": "Study Analytic · Official NCSBN data",
        "nav": "<a href=\"../us/index.html\">USA exams</a><a href=\"../#/resumenes\">Summaries</a><a href=\"../#/planes\">Plans</a>",
    },
    "es": {
        "title": "Temas del NCLEX-RN 2026: plan de examen y porcentajes · Study Analytic",
        "h1": "NCLEX-RN 2026: qué entra y cuánto pesa cada tema",
        "desc": "El plan oficial del NCLEX-RN 2026 en una página: las 8 categorías con su porcentaje de preguntas, orden de estudio, casos de juicio clínico, de 85 a 150 preguntas y 5 horas.",
        "kicker": "Study Analytic · Datos oficiales de NCSBN",
        "nav": "<a href=\"../es-us/index.html\">Exámenes de EE. UU.</a><a href=\"../#/resumenes\">Resúmenes</a><a href=\"../#/planes\">Planes</a>",
    },
}
T_PN = {
    "en": {
        "title": "NCLEX-PN 2026 test plan: topics and percentages · Study Analytic",
        "h1": "NCLEX-PN 2026 test plan: what is tested and how much",
        "desc": "Official 2026 NCLEX-PN test plan (LPN/LVN) in one page: the 8 Client Needs categories with their percentage of questions, study order, clinical judgment case studies, 85–150 questions and 5 hours.",
        "kicker": "Study Analytic · Official NCSBN data · LPN/LVN",
        "nav": T_RN["en"]["nav"],
    },
    "es": {
        "title": "Temas del NCLEX-PN 2026: plan de examen y porcentajes · Study Analytic",
        "h1": "NCLEX-PN 2026: qué entra y cuánto pesa cada tema",
        "desc": "El plan oficial del NCLEX-PN 2026 (enfermería práctica, LPN/LVN) en una página: las 8 categorías con su porcentaje de preguntas, orden de estudio, casos de juicio clínico, de 85 a 150 preguntas y 5 horas.",
        "kicker": "Study Analytic · Datos oficiales de NCSBN · LPN/LVN",
        "nav": T_RN["es"]["nav"],
    },
}


def textos():
    return T_RN if EXAMEN == "rn" else T_PN


def faq(d, lang):
    c = sorted(d["categorias"], key=lambda x: -x["medio"])
    x = d["examen"]
    j = d["juicio_clinico"]
    n = cfg()["nombre"]
    if lang == "en":
        return [
            ("What is tested most on the %s in 2026?" % n,
             "%s (%s%% of questions) and %s (%s%%) are the two largest categories of the official 2026 %s test plan, followed by %s (%s%%)." % (c[0]["en"], c[0]["rango"].replace("-", "–"), c[1]["en"], c[1]["rango"].replace("-", "–"), n, c[2]["en"], c[2]["rango"].replace("-", "–"))),
            ("How many questions are on the %s?" % n,
             "Between %d and %d items, with a time limit of %d hours regardless of how many items you get (NCSBN candidate bulletin, 2026)." % (x["min"], x["max"], x["horas"])),
            ("How is clinical judgment tested?",
             "With %d case study items (%d case studies of %d items each about the same client) and about %d%% stand-alone items, according to the 2026 test plan." % (j["casos"], j["sets"], j["items_por_caso"], j["sueltos_pct"])),
            ("How much does the NCLEX cost and when can I retake it?",
             "Registration is $%d for U.S. licensure. If you fail, you must wait at least %d test-free days between attempts, with up to %d attempts a year (your board of nursing may set other rules)." % (x["tasa_usd"], x["dias_entre_intentos"], x["intentos_al_ano"])),
            ("Where does this data come from?",
             "Only from the official 2026 %s Test Plan and the 2026 NCLEX candidate bulletin published by NCSBN, checked on %s. Study Analytic is not affiliated with NCSBN." % (n, d["comprobado"])),
        ]
    return [
        ("¿Qué es lo que más sale en el %s de 2026?" % n,
         "%s (%s %% de las preguntas) y %s (%s %%) son las dos categorías más grandes del plan oficial del %s 2026, seguidas de %s (%s %%)." % (c[0]["es"], c[0]["rango"].replace("-", "–"), c[1]["es"], c[1]["rango"].replace("-", "–"), n, c[2]["es"], c[2]["rango"].replace("-", "–"))),
        ("¿Cuántas preguntas tiene el %s?" % n,
         "Entre %d y %d preguntas, con un límite de %d horas haya las que haya (boletín oficial del candidato de NCSBN, 2026)." % (x["min"], x["max"], x["horas"])),
        ("¿Cómo se evalúa el juicio clínico?",
         "Con %d preguntas de casos clínicos (%d casos de %d preguntas sobre el mismo paciente) y alrededor de un %d %% de preguntas sueltas, según el plan de 2026." % (j["casos"], j["sets"], j["items_por_caso"], j["sueltos_pct"])),
        ("¿Cuánto cuesta el NCLEX y cuándo puedo repetirlo?",
         "La inscripción cuesta %d $ para la licencia en EE. UU. Si suspendes, debes dejar al menos %d días sin examen entre intentos, con un máximo de %d intentos al año (tu junta de enfermería puede poner otras reglas)." % (x["tasa_usd"], x["dias_entre_intentos"], x["intentos_al_ano"])),
        ("¿De dónde salen estos datos?",
         "Solo del plan oficial %s 2026 (Test Plan) y del boletín del candidato 2026 que publica NCSBN, comprobados el %s. Study Analytic no tiene relación con NCSBN." % (n, d["comprobado"])),
    ]


def cabecera(d, lang):
    t = textos()[lang]
    EN, ES = cfg()["en"], cfg()["es"]
    url = EN if lang == "en" else ES
    preguntas = faq(d, lang)
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": t["h1"], "description": t["desc"], "inLanguage": lang,
           "url": WEB + url, "dateModified": d["comprobado"], "image": WEB + "img/og-image.png",
           "author": {"@type": "Organization", "name": "Study Analytic"},
           "publisher": {"@type": "Organization", "name": "Study Analytic", "logo": {"@type": "ImageObject", "url": WEB + "img/logo-512.png"}}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in preguntas]}]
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
    "en": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Create my free study space</a><a class='btn' href='../examenes/nclex.html'>🗓️ NCLEX dates and official links</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · €5/month</a></div><p><small style='color:var(--mut)'>Free: this page and your study space with your exam date and reminders. "
           "Premium (€5/month) adds Telegram alerts for dates and deadlines, a daily summary and a study plan ordered by what is tested most. Billed in euros; your card converts it to dollars automatically. Cancel anytime.</small></p>" % STRIPE),
    "es": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Crear mi espacio de estudio gratis</a><a class='btn' href='../examenes/nclex.html'>🗓️ Fechas y enlaces oficiales del NCLEX</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · 5 €/mes</a></div><p><small style='color:var(--mut)'>Gratis: esta página y tu espacio de estudio con la fecha de tu examen y recordatorios. "
           "Premium (5 €/mes) añade avisos por Telegram de plazos y fechas, resumen diario y plan de estudio ordenado por lo que más sale. Cancela cuando quieras.</small></p>" % STRIPE),
}

PIE = {
    "en": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic is not affiliated with or endorsed by NCSBN or any exam body. NCLEX®, %s and NCSBN® are registered trademarks of the National Council of State Boards of Nursing, Inc.; we only use officially published material.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
    "es": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Aviso legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic no está afiliado ni respaldado por NCSBN ni por ningún organismo examinador. NCLEX®, %s y NCSBN® son marcas registradas del National Council of State Boards of Nursing, Inc.; solo usamos material publicado oficialmente.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
}


def pagina(d, lang):
    en = lang == "en"
    t = textos()[lang]
    EN, ES = cfg()["en"], cfg()["es"]
    n = cfg()["nombre"]
    otro = EXAMENES[cfg()["otro"]]
    x = d["examen"]
    j = d["juicio_clinico"]
    cats = sorted(d["categorias"], key=lambda c: -c["medio"])
    maxm = max(c["medio"] for c in cats)
    s = cabecera(d, lang)
    s += "<main class=\"wrap\"><article class=\"panel art\"><div class='kicker'>%s</div><h1>%s</h1>" % (t["kicker"], e(t["h1"]))
    if en:
        s += ("<p class='lead'>The <b>2026 %s Test Plan</b> (in force %s) says exactly how many questions come from each area. "
              "Here it is on one page, ranked from the biggest to the smallest category, so you study what carries the most points first.</p>") % (n, e(d["vigencia"]["en"]))
    else:
        s += ("<p class='lead'>El <b>plan oficial del %s 2026</b> (en vigor del %s) dice exactamente cuántas preguntas salen de cada área. "
              "Aquí lo tienes en una página, ordenado de la categoría que más pesa a la que menos, para que estudies primero lo que más puntúa.</p>") % (n, e(d["vigencia"]["es"]))
    s += ("<p><small>%s <a href='../%s'>%s →</a></small></p>" % (
        ("Taking the %s instead?" % otro["nombre"]) if en else ("¿Te presentas al %s?" % otro["nombre"]),
        otro["en" if en else "es"], ("See the %s 2026 test plan" % otro["nombre"]) if en else ("Ver el plan del %s 2026" % otro["nombre"])))
    s += CTA[lang]
    # Tabla principal
    s += "<h2>📊 %s</h2>" % ("Share of questions by category (official ranges)" if en else "Porcentaje de preguntas por categoría (rangos oficiales)")
    s += "<div class='tw'><table class='t'><tr><th>#</th><th>%s</th><th>%s</th><th>%s</th><th class='cb'></th></tr>" % (
        ("Category", "Share of questions", "Midpoint") if en else ("Categoría", "Porcentaje de preguntas", "Punto medio"))
    for i, c in enumerate(cats, 1):
        grupo = c["grupo_en" if en else "grupo_es"]
        nombre = c["en"] if en else "%s <small style='color:var(--mut)'>(%s)</small>" % (e(c["es"]), e(c["en"]))
        s += "<tr><td>%d</td><td><b>%s</b>%s</td><td>%s%%</td><td>%d%%</td><td class='cb'><div class='bar1' style='width:%d%%'></div></td></tr>" % (
            i, nombre if not en else e(nombre), ("<br><small style='color:var(--mut)'>%s</small>" % e(grupo)) if grupo else "",
            c["rango"].replace("-", "–"), c["medio"], round(100 * c["medio"] / maxm))
    s += "</table></div>"
    if en:
        s += ("<p><small style='color:var(--mut)'>Ranges and midpoints are the ones printed in the official test plan. Because the exam is adaptive and its length varies, "
              "each candidate's exam may differ by up to %s in each category.</small></p>") % d["variacion"]
    else:
        s += ("<p><small style='color:var(--mut)'>Los rangos y puntos medios son los que imprime el plan oficial. Los nombres en español son traducción nuestra; el oficial va entre paréntesis. "
              "Como el examen es adaptativo y su duración cambia, el de cada persona puede variar hasta un %s en cada categoría.</small></p>") % d["variacion"].replace("%", " %")
    # Orden de estudio
    top3 = cats[:3]
    if en:
        s += "<h2>🎯 Study order that follows the points</h2><ol>"
        s += "".join("<li><b>%s</b> — %s%% of the exam.</li>" % (e(c["en"]), c["rango"].replace("-", "–")) for c in top3)
        s += "</ol><p>Together these three areas are about <b>%d%%</b> of the questions (sum of the official midpoints). Start there, then cover the rest.</p>" % sum(c["medio"] for c in top3)
    else:
        s += "<h2>🎯 Orden de estudio que sigue a los puntos</h2><ol>"
        s += "".join("<li><b>%s</b> — %s %% del examen.</li>" % (e(c["es"]), c["rango"].replace("-", "–")) for c in top3)
        s += "</ol><p>Entre las tres suman alrededor del <b>%d %%</b> de las preguntas (suma de los puntos medios oficiales). Empieza por ahí y después cubre el resto.</p>" % sum(c["medio"] for c in top3)
    # Juicio clínico
    pasos = j["pasos_en" if en else "pasos_es"]
    if en:
        s += ("<h2>🧠 Clinical judgment: case studies</h2><p>On top of the categories, the test plan measures clinical judgment with <b>%d case study items</b> "
              "(%d case studies, each with %d items about the same client) and about <b>%d%% stand-alone items</b>. Each case study walks through these steps:</p><ol>%s</ol>") % (
            j["casos"], j["sets"], j["items_por_caso"], j["sueltos_pct"], "".join("<li>%s</li>" % e(p) for p in pasos))
    else:
        s += ("<h2>🧠 Juicio clínico: casos clínicos</h2><p>Además de las categorías, el plan mide el juicio clínico con <b>%d preguntas de casos clínicos</b> "
              "(%d casos, cada uno con %d preguntas sobre el mismo paciente) y alrededor de un <b>%d %% de preguntas sueltas</b>. Cada caso recorre estos pasos:</p><ol>%s</ol>") % (
            j["casos"], j["sets"], j["items_por_caso"], j["sueltos_pct"],
            "".join("<li>%s <small style='color:var(--mut)'>(%s)</small></li>" % (e(p), e(q)) for p, q in zip(pasos, j["pasos_en"])))
    mn = d.get("examen_minimo")
    if mn:
        s += (("<p>In the shortest exam (%d items), <b>%d</b> come from the eight categories above, <b>%d</b> are the three case studies and <b>%d</b> are unscored pretest items.</p>" if en else
               "<p>En el examen más corto (%d preguntas), <b>%d</b> salen de las ocho categorías de arriba, <b>%d</b> son los tres casos clínicos y <b>%d</b> son preguntas de prueba que no puntúan.</p>")
              % (x["min"], mn["contenido"], mn["casos"], mn["prueba"]))
    # Datos del examen
    filas = ([("Questions", "%d to %d (computer adaptive test)" % (x["min"], x["max"])),
              ("Time limit", "%d hours, whatever the number of questions" % x["horas"]),
              ("Registration (U.S. licensure)", "$%d" % x["tasa_usd"]),
              ("Authorization to Test (ATT)", "valid for the time your board of nursing sets (about %d days on average)" % x["att_dias_media"]),
              ("Retakes", "at least %d test-free days between attempts, up to %d a year" % (x["dias_entre_intentos"], x["intentos_al_ano"])),
              ("Unofficial results", "after %d business days with Quick Results (small fee, not in every state)" % x["quick_results_dias"])]
             if en else
             [("Preguntas", "de %d a %d (test adaptativo por ordenador)" % (x["min"], x["max"])),
              ("Tiempo", "%d horas, haya las preguntas que haya" % x["horas"]),
              ("Inscripción (licencia en EE. UU.)", "%d $" % x["tasa_usd"]),
              ("Autorización para examinarte (ATT)", "vale el tiempo que fije tu junta de enfermería (de media, unos %d días)" % x["att_dias_media"]),
              ("Repetir", "al menos %d días sin examen entre intentos, hasta %d al año" % (x["dias_entre_intentos"], x["intentos_al_ano"])),
              ("Resultado no oficial", "a los %d días hábiles con Quick Results (pequeño coste, no en todos los estados)" % x["quick_results_dias"])])
    s += "<h2>📝 %s</h2><table class='t'>%s</table>" % ("The exam in numbers" if en else "El examen en cifras", "".join("<tr><td><b>%s</b></td><td>%s</td></tr>" % (e(a), e(b)) for a, b in filas))
    s += CTA[lang]
    s += "<h2>❓ %s</h2>" % ("Frequently asked questions" if en else "Preguntas frecuentes")
    s += "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(a)) for q, a in faq(d, lang))
    if en:
        s += ("<p><small style='color:var(--mut)'>Sources: <a href='%s' target='_blank' rel='noopener'>2026 %s Test Plan (NCSBN)</a> · <a href='%s' target='_blank' rel='noopener'>2026 NCLEX Candidate Bulletin</a> · "
              "checked %s. Always confirm with your board of nursing and nclex.com.</small></p>") % (e(d["fuente"]), n, e(d["boletin"]), d["comprobado"])
        s += "<p><a href='../%s' hreflang='es'>Léelo en español →</a></p>" % ES
    else:
        s += ("<p><small style='color:var(--mut)'>Fuentes: <a href='%s' target='_blank' rel='noopener'>2026 %s Test Plan (NCSBN)</a> · <a href='%s' target='_blank' rel='noopener'>boletín del candidato NCLEX 2026</a> · "
              "comprobado el %s. Confírmalo siempre con tu junta de enfermería y en nclex.com.</small></p>") % (e(d["fuente"]), n, e(d["boletin"]), d["comprobado"])
        s += "<p><a href='../%s' hreflang='en'>Read it in English →</a></p>" % EN
    s += "<!--rel--><!--/rel--></article></main>\n" + PIE[lang].replace("%s", cfg()["marca"])
    return s


def main():
    global EXAMEN
    for EXAMEN in EXAMENES:
        d = datos()
        for lang in ("en", "es"):
            ruta = cfg()[lang]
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
