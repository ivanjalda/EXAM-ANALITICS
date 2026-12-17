#!/usr/bin/env python3
"""Páginas «Preguntas repetidas en exámenes» (es-us/) y «Most repeated exam topics» (us/).

Salen solo de data/frecuencias.json (temas contados en exámenes oficiales de años anteriores)
y data/temas_en.json (traducción de los temas). No inventa nada: si un examen tiene una sola
convocatoria analizada, no entra, porque con un solo año no se puede hablar de «repetidas».
Uso: python3 scripts/temas_repetidos.py   (reescribe las dos páginas; seguro repetirlo)
"""
import html
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = "https://studyanalytic.com/"
STRIPE = "https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J"  # enlace Premium que ya usa la web
ES = "es-us/preguntas-repetidas-examenes.html"
EN = "us/most-repeated-exam-topics.html"
e = html.escape

GUIAS_US = {  # misma lista que scripts/mejora.py + AP y MEE (páginas ya publicadas)
    "act": ("temas-mas-preguntados-act", "act-most-tested-topics"),
    "lsat": ("tipos-de-preguntas-lsat", "lsat-question-types-frequency"),
    "ube": ("temas-ube-mbe", "ube-mbe-topics"),
    "ube-mee": ("materias-mee-examen-abogacia", "mee-most-tested-subjects"),
    "usmle": ("temas-mas-preguntados-usmle", "usmle-most-tested-topics"),
    "us-naturalization-test": ("preguntas-examen-ciudadania-americana", "us-citizenship-test-questions"),
}
for _ap in ("biology", "calculus-ab", "calculus-bc", "chemistry", "english-language", "macroeconomics",
            "physics-1", "psychology", "statistics", "us-history"):
    GUIAS_US["ap-exams-" + _ap] = ("ap-%s-temas-mas-preguntados" % _ap, "ap-%s-most-tested-topics" % _ap)

NOMBRE_EN = {
    "ap-exams-biology": "AP Biology (free-response)", "ap-exams-calculus-ab": "AP Calculus AB (free-response)",
    "ap-exams-calculus-bc": "AP Calculus BC (free-response)", "ap-exams-chemistry": "AP Chemistry (free-response)",
    "ap-exams-english-language": "AP English Language (free-response)",
    "ap-exams-macroeconomics": "AP Macroeconomics (free-response)", "ap-exams-physics-1": "AP Physics 1 (free-response)",
    "ap-exams-psychology": "AP Psychology (free-response)", "ap-exams-statistics": "AP Statistics (free-response)",
    "ap-exams-us-history": "AP U.S. History (free-response)", "lsat": "LSAT (law school admission)",
    "ube-mee": "Bar exam (UBE) – MEE essays", "usmle": "USMLE – Step 1, Step 2 CK and Step 3",
    "us-naturalization-test": "U.S. naturalization civics test (USCIS)",
}

GRUPOS = [
    ("Sanidad: MIR, EIR, FIR, PIR, BIR, QIR y RFIR", lambda k: k in ("mir", "eir", "fir", "pir", "bir", "qir", "rfir")),
    ("Oposiciones", lambda k: k.startswith(("ope-", "administrativo-", "auxiliar-", "guardia-"))),
    ("PAU (Selectividad)", lambda k: k.startswith("pau-")),
    ("Acceso a la universidad para mayores de 25", lambda k: k.startswith(("mayores25-", "uned-m25-"))),
    ("Exámenes de EE. UU.", lambda k: k in NOMBRE_EN),
    ("Otros exámenes", lambda k: True),
]


def leer(n):
    with open(os.path.join(RAIZ, "data", n), encoding="utf-8") as f:
        return json.load(f)


def anos(x):
    return sorted({a for a in x.get("convocatorias") or [] if a})


def top(x, n=3):
    r = [t for t in x.get("ranking", []) if t.get("tema") != "Otros"]
    return sorted(r, key=lambda t: (-t.get("aparece_en", 0), -t.get("porcentaje", 0)))[:n]


def nombre_es(k, x):
    n = x.get("nombre", k)
    if k.startswith("uned-m25-"):
        n = "UNED mayores de 25 – " + n
    return n


def pct(v, en=False):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return s if en else s.replace(".", ",")


def cabeza(lang, titulo, desc, h1, url, alt):
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "inLanguage": lang,
           "url": WEB + url, "dateModified": HOY, "image": WEB + "img/og-image.png",
           "author": {"@type": "Organization", "name": "Study Analytic"},
           "publisher": {"@type": "Organization", "name": "Study Analytic",
                         "logo": {"@type": "ImageObject", "url": WEB + "img/logo-512.png"}}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ[lang]]}]
    nav = ("<a href=\"../es-us/index.html\">Exámenes de EE. UU.</a><a href=\"../#/resumenes\">Resúmenes</a><a href=\"../#/planes\">Planes</a>"
           if lang == "es" else
           "<a href=\"../us/index.html\">USA exams</a><a href=\"../#/resumenes\">Summaries</a><a href=\"../#/planes\">Plans</a>")
    return ("<!DOCTYPE html>\n<html lang=\"%s\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
            "<title>%s</title><meta name=\"description\" content=\"%s\"><link rel=\"canonical\" href=\"%s\">"
            "<link rel=\"alternate\" hreflang=\"en\" href=\"%s\"><link rel=\"alternate\" hreflang=\"es\" href=\"%s\">\n"
            "<link rel=\"icon\" href=\"../favicon.ico\"><link rel=\"stylesheet\" href=\"../assets/style.css\">\n"
            "<meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\"><meta property=\"og:image\" content=\"%simg/og-image.png\"><meta property=\"og:type\" content=\"article\"><meta property=\"og:url\" content=\"%s\">\n"
            "<meta name=\"twitter:card\" content=\"summary_large_image\"><script type=\"application/ld+json\">%s</script>\n"
            "<style>.art{max-width:none}.art h2{margin-top:28px}.art p,.art li{color:#cbd5e1;font-size:16px}.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}.art a{word-break:break-word}.t td{vertical-align:top}.t ol{margin:0;padding-left:18px}.t li{font-size:14px}</style>\n"
            "</head>\n<body><header class=\"top\"><div class=\"wrap bar\"><a class=\"brand\" href=\"../#/inicio\"><img src=\"../img/logo.svg\" alt=\"Study Analytic\" width=\"36\" height=\"36\"><span>STUDY ANALYTIC</span></a>\n"
            "<nav class=\"menu simple\" style=\"display:flex\">%s</nav><a class=\"btn sm gold\" href=\"%s\" rel=\"noopener\">⭐ Premium</a></div></header>\n"
            % (lang, e(titulo), e(desc), WEB + url, WEB + EN, WEB + ES, e(h1), e(desc), WEB, WEB + url,
               json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), nav, STRIPE))


PIE = {
    "es": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Aviso legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic no está afiliado ni respaldado por ningún organismo examinador (Ministerio de Sanidad, INAP, universidades, College Board, LSAC, NCBE, NBME/FSMB, USCIS ni otros); las marcas son de sus dueños y solo usamos material publicado oficialmente.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
    "en": "<footer><div class=\"wrap\">© 2026 Community16 LLC · Study Analytic · <a href=\"../legal.html\">Legal</a> · contacto@studyanalytic.com<br><small style=\"opacity:.75\">Study Analytic is not affiliated with or endorsed by College Board (AP), LSAC (LSAT), NCBE, NBME/FSMB (USMLE), USCIS or any exam body; all trademarks belong to their owners and we only use officially published material.</small></div></footer><script src=\"/asistente/asistente.js\" defer></script>\n</body></html>\n",
}

CTA = {
    "es": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Crear mi espacio de estudio gratis</a><a class='btn' href='../#/resumenes'>📚 Todos los resúmenes</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · 5 €/mes</a></div><p><small style='color:var(--mut)'>Gratis: esta página, los resúmenes por examen y tu espacio de estudio con fechas y recordatorios. "
           "Premium (5 €/mes) añade las listas completas de probabilidad, las preguntas repetidas con su respuesta oficial y simulacros en PDF de los exámenes que analizamos con exámenes oficiales anteriores. Cancela cuando quieras.</small></p>" % STRIPE),
    "en": ("<div class='cta'><a class='btn pri' href='../#/mi-espacio'>📅 Create my free study space</a><a class='btn' href='index.html'>📚 All U.S. exams</a>"
           "<a class='btn gold' href='%s' rel='noopener'>⭐ Premium · €5/month</a></div><p><small style='color:var(--mut)'>Free: this page, the per-exam summaries and your study space with exam dates and reminders. "
           "Premium (€5/month) adds full probability lists, repeated questions with official answers and PDF mock exams for the exams we analyse from official past papers. Billed in euros; your card converts it to dollars automatically. Cancel anytime.</small></p>" % STRIPE),
}


def fila(k, x, lang, t_en):
    a = anos(x)
    temas = top(x)
    if lang == "es":
        g = GUIAS_US.get(k)
        enlace = "%s.html" % g[0] if g else "../resumenes/%s.html" % k
        nom = nombre_es(k, x)
        li = "".join("<li><b>%s</b> — %s %% de las preguntas · en %d de %d convocatorias</li>" % (
            e(t["tema"]), pct(t["porcentaje"]), t.get("aparece_en", 0), len(a)) for t in temas)
        ver = "Ver resumen"
    else:
        enlace = "%s.html" % GUIAS_US[k][1]
        nom = NOMBRE_EN[k]
        li = "".join("<li><b>%s</b> — %s%% of questions · in %d of %d exam years</li>" % (
            e(t_en.get(t["tema"], t["tema"])), pct(t["porcentaje"], True), t.get("aparece_en", 0), len(a)) for t in temas)
        ver = "See summary"
    return "<tr><td><b>%s</b><br><small style='color:var(--mut)'>%s · %d %s</small></td><td><ol>%s</ol></td><td><a href='%s'>%s →</a></td></tr>" % (
        e(nom), "–".join(str(y) for y in (a[0], a[-1])) if len(a) > 1 else a[0], x.get("preguntas", 0),
        "preguntas" if lang == "es" else "questions", li, enlace, ver)


def tabla(filas, lang):
    cab = ("<tr><th>Examen</th><th>Los 3 temas que más se repiten</th><th>Resumen gratis</th></tr>" if lang == "es"
           else "<tr><th>Exam</th><th>The 3 most repeated topics</th><th>Free summary</th></tr>")
    return "<div style='overflow-x:auto'><table class='t'>%s%s</table></div>" % (cab, "".join(filas))


def main():
    global HOY, FAQ
    fr = leer("frecuencias.json")
    HOY = fr.get("actualizado", "")
    ex = {k: v for k, v in fr["examenes"].items() if len(anos(v)) >= 2 and top(v)}
    t_en = leer("temas_en.json")
    siempre = sum(1 for v in ex.values() for t in v["ranking"] if t.get("tema") != "Otros" and t.get("aparece_en", 0) >= len(anos(v)))
    total_p = sum(v.get("preguntas", 0) for v in ex.values())
    us = [k for k in ex if k in NOMBRE_EN]
    us_p = sum(ex[k].get("preguntas", 0) for k in us)
    us_siempre = sum(1 for k in us for t in ex[k]["ranking"] if t.get("tema") != "Otros" and t.get("aparece_en", 0) >= len(anos(ex[k])))

    FAQ = {
        "es": [("¿De verdad se repiten las preguntas en los exámenes oficiales?",
                "Lo que más se repite son los temas: en los %d exámenes de esta página contamos %d temas que han salido en todas las convocatorias analizadas. Las preguntas idénticas son menos frecuentes, pero el mismo tipo de pregunta sobre el mismo tema vuelve año tras año." % (len(ex), siempre)),
               ("¿De dónde salen estos datos?",
                "De exámenes oficiales de años anteriores publicados por cada organismo. Contamos a qué tema pertenece cada pregunta y en cuántas convocatorias aparece."),
               ("¿Esto garantiza qué va a caer?",
                "No. Es una estadística del pasado que sirve para priorizar el estudio, no una predicción segura. Estudia todo el temario oficial.")],
        "en": [("Do exam questions really repeat?",
                "Topics repeat most: across the %d U.S. exams on this page we found %d topics that appeared in every exam year we analysed. Identical questions are rarer, but the same kind of question on the same topic returns year after year." % (len(us), us_siempre)),
               ("Where does this data come from?",
                "From official past exams released by each exam body (College Board, LSAC, NCBE, USMLE and USCIS materials). We count which topic each question belongs to and in how many exam years it appears."),
               ("Does this guarantee what will be on my exam?",
                "No. It is a statistic of past exams to help you prioritise, not a promise. Study the full official syllabus.")],
    }

    # ---------- español
    h1 = "Preguntas repetidas en exámenes: los temas que más se repiten, con datos de exámenes oficiales"
    desc = "Los temas que más se repiten en %d exámenes (MIR, EIR, PIR, PAU, oposiciones, AP, LSAT…), contados en %s preguntas de exámenes oficiales." % (
        len(ex), "{:,}".format(total_p).replace(",", "."))
    out = [cabeza("es", "Preguntas repetidas en exámenes oficiales · Study Analytic", desc, h1, ES, EN)]
    out.append("<main class='wrap'><article class='panel art'><div class='kicker'>Study Analytic · Datos de exámenes oficiales</div><h1>%s</h1>" % e(h1))
    out.append("<p class='lead'>Hemos contado <b>%s preguntas de exámenes oficiales</b> de años anteriores en <b>%d exámenes</b> con al menos dos convocatorias analizadas. Lo que más se repite no es la pregunta exacta, sino <b>el tema</b>: %d temas han salido en <b>todas</b> las convocatorias que tenemos. Aquí tienes los 3 que más se repiten en cada examen.</p>" % (
        "{:,}".format(total_p).replace(",", "."), len(ex), siempre))
    out.append(CTA["es"])
    out.append("<p><small style='color:var(--mut)'>Cómo leerlo: «%%» es la parte de las preguntas de ese tema; «en N de M convocatorias» dice cuántos de los años analizados salió. Datos actualizados el %s. Es estadística del pasado, no una garantía de lo que caerá.</small></p>" % HOY)
    usados = set()
    for tit, f in GRUPOS:
        ks = sorted([k for k in ex if k not in usados and f(k)], key=lambda k: -ex[k].get("preguntas", 0))
        if not ks:
            continue
        usados.update(ks)
        out.append("<h2>%s</h2>" % e(tit) + tabla([fila(k, ex[k], "es", t_en) for k in ks], "es"))
    out.append("<h2>🧭 Cómo estudiar con las preguntas repetidas</h2><ul><li><b>Empieza por los temas que salen en todas las convocatorias</b>: son los puntos más seguros del temario.</li>"
               "<li><b>Haz exámenes oficiales anteriores</b> y apunta a qué tema pertenece cada fallo: esa lista es tu plan.</li>"
               "<li><b>No dejes temas sin ver</b>: un tema poco frecuente también puede caer; la frecuencia solo te dice el orden.</li>"
               "<li><b>Repite las preguntas tipo</b> hasta que te salgan sin mirar: el formato vuelve aunque cambien los datos.</li></ul>")
    out.append("<h2>❓ Preguntas frecuentes</h2>" + "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(a)) for q, a in FAQ["es"]))
    out.append(CTA["es"])
    out.append("<p><a href='../us/most-repeated-exam-topics.html' hreflang='en'>Read the U.S. exams version in English →</a></p></article></main>\n")
    out.append(PIE["es"])
    escribir(ES, "".join(out))

    # ---------- inglés (solo exámenes de EE. UU.)
    h1 = "Most repeated exam questions: the topics that come back every year on AP, LSAT, the bar exam, USMLE and the citizenship test"
    desc = "The 3 most repeated topics on %d U.S. exams (10 AP exams, LSAT, MEE, USMLE, citizenship civics), counted in %s questions from official past exams." % (
        len(us), "{:,}".format(us_p))
    out = [cabeza("en", "Most repeated exam topics: AP, LSAT, bar, USMLE · Study Analytic", desc, h1, EN, ES)]
    out.append("<main class='wrap'><article class='panel art'><div class='kicker'>Study Analytic · Official exam data</div><h1>%s</h1>" % e(h1))
    out.append("<p class='lead'>We counted <b>%s questions from official past exams</b> across <b>%d U.S. exams</b> with at least two exam years analysed. What repeats most is not the exact question but <b>the topic</b>. Here are the 3 most repeated topics on each exam, so you know what to study first.</p>" % (
        "{:,}".format(us_p), len(us)))
    out.append(CTA["en"])
    out.append("<p><small style='color:var(--mut)'>How to read it: «%%» is the share of questions on that topic; «in N of M exam years» is how many of the analysed years it appeared. Data updated %s. Past statistics, not a guarantee of what will be on your exam.</small></p>" % HOY)
    ks = sorted(us, key=lambda k: (not k.startswith("ap-"), -ex[k].get("preguntas", 0)))
    out.append("<h2>AP exams, LSAT, bar exam, USMLE and citizenship</h2>" + tabla([fila(k, ex[k], "en", t_en) for k in ks], "en"))
    out.append("<h2>🧭 How to study with repeated topics</h2><ul><li><b>Start with the topics that appear every year</b>: they are the safest part of the syllabus.</li>"
               "<li><b>Take official past exams</b> and tag every mistake with its topic: that list is your study plan.</li>"
               "<li><b>Do not skip topics</b>: a rare topic can still appear; frequency only tells you the order.</li>"
               "<li><b>Repeat the question types</b> until you can do them without notes: the format returns even when the details change.</li></ul>"
               "<p>Want free official practice tests too? See <a href='free-official-practice-tests.html'>free official practice tests for U.S. exams</a>.</p>")
    out.append("<h2>❓ FAQ</h2>" + "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(a)) for q, a in FAQ["en"]))
    out.append(CTA["en"])
    out.append("<p><a href='../es-us/preguntas-repetidas-examenes.html' hreflang='es'>Ver en español (con MIR, PAU y oposiciones) →</a></p></article></main>\n")
    out.append(PIE["en"])
    escribir(EN, "".join(out))
    print("Preguntas repetidas: %d exámenes (%d de EE. UU.), %d preguntas, %d temas en todas las convocatorias" % (len(ex), len(us), total_p, siempre))


def escribir(ruta, txt):
    with open(os.path.join(RAIZ, ruta), "w", encoding="utf-8") as f:
        f.write(txt)


if __name__ == "__main__":
    main()
