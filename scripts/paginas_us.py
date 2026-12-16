#!/usr/bin/env python3
"""Páginas de búsqueda para EE. UU. (inglés en us/ y español en es-us/) a partir de los resúmenes reales.

Cada prueba de EE. UU. (y los exámenes de ciudadanía) tiene una página que responde a lo que la gente
busca en Google y Bing («USMLE most tested topics», «preguntas del examen de ciudadanía americana»…):
temas con su porcentaje, conceptos que más salen, preguntas frecuentes y botones para el resumen gratis,
la práctica y Premium. Solo usa datos de data/resumenes (exámenes oficiales). Devuelve la lista de rutas.
"""
import datetime as dt
import html
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
WEB = "https://studyanalytic.com/"
HOY = dt.date.today().isoformat()
e = lambda x: html.escape(str(x if x is not None else ""), quote=True)

# nombre de búsqueda (en, es) y ruta amigable por prueba
SLUGS = {
    "usmle": ("usmle-most-tested-topics", "USMLE most tested topics", "temas-mas-preguntados-usmle", "Temas más preguntados del USMLE"),
    "us-naturalization-test": ("us-citizenship-test-questions", "U.S. citizenship test: civics questions by topic", "preguntas-examen-ciudadania-americana", "Examen de ciudadanía americana: preguntas de cívica por tema"),
    "lsat": ("lsat-question-types-frequency", "LSAT question types: how often each one appears", "tipos-de-preguntas-lsat", "Tipos de preguntas del LSAT y con qué frecuencia salen"),
    "act": ("act-most-tested-topics", "ACT most tested topics", "temas-mas-preguntados-act", "Temas más preguntados del ACT"),
    "gre": ("gre-question-types", "GRE question types and frequency", "tipos-de-preguntas-gre", "Tipos de preguntas del GRE"),
    "gre-subject": ("gre-subject-tests-topics", "GRE Subject Tests: most tested topics", "temas-gre-subject", "GRE Subject Tests: temas que más salen"),
    "toefl": ("toefl-question-types", "TOEFL iBT question types and frequency", "tipos-de-preguntas-toefl", "Tipos de preguntas del TOEFL iBT"),
    "ielts": ("ielts-question-types", "IELTS question types and frequency", "tipos-de-preguntas-ielts", "Tipos de preguntas del IELTS"),
    "mpre": ("mpre-topics", "MPRE most tested topics", "temas-mpre", "Temas del MPRE"),
    "ube": ("ube-mbe-topics", "UBE / MBE most tested subjects", "temas-ube-mbe", "UBE / MBE: materias que más salen"),
    "ube-mee": ("mee-most-tested-subjects", "MEE (bar exam essays): most tested subjects", "materias-mee-examen-abogacia", "MEE (ensayos del examen de abogacía): materias que más salen"),
}


AVISO_ES = "Study Analytic no está afiliada ni respaldada por USCIS, NBME/FSMB (USMLE), College Board (SAT, AP), ACT, LSAC (LSAT), ETS (GRE, TOEFL), NCBE ni ningún organismo convocante; las marcas pertenecen a sus dueños y solo usamos material oficial publicado."
AVISO_EN = "Study Analytic is not affiliated with or endorsed by USCIS, NBME/FSMB (USMLE), College Board (SAT, AP), ACT, LSAC (LSAT), ETS (GRE, TOEFL), NCBE or any exam body; all trademarks belong to their owners and we only use officially published material."


def titulo_corto(t, maximo=65, marca=" · Study Analytic"):
    """Titulo que Google muestra sin cortar (<= 65): con marca si cabe, si no sin ella, si no por palabra completa."""
    t = " ".join(str(t).split())
    if len(t + marca) <= maximo:
        return t + marca
    if len(t) <= maximo:
        return t
    return t[:maximo - 1].rsplit(" ", 1)[0].rstrip(",;:–-· ") + "…"


def leer(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def slug(a):
    if a["id"] in SLUGS:
        return SLUGS[a["id"]]
    base = a["id"].replace("ap-exams-", "ap-")
    nombre_en = a.get("asignatura_en", a["id"]).replace(" – Free-Response Questions", " free-response (FRQ)")
    return (base + "-most-tested-topics", nombre_en + ": most tested topics",
            base + "-temas-mas-preguntados", a.get("asignatura_es", nombre_en) + ": temas que más salen")


def pagina(ruta, idioma, gemela, titulo, desc, cuerpo, faq):
    nivel = "../" * ruta.count("/")
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc, "inLanguage": idioma,
           "url": WEB + ruta, "dateModified": HOY, "image": WEB + "img/og-image.png",
           "author": {"@type": "Organization", "name": "Study Analytic"},
           "publisher": {"@type": "Organization", "name": "Study Analytic", "logo": {"@type": "ImageObject", "url": WEB + "img/logo-512.png"}}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}][:2 if faq else 1]
    alt = ('<link rel="alternate" hreflang="%s" href="%s%s"><link rel="alternate" hreflang="%s" href="%s%s">' % (
        idioma, WEB, ruta, "es" if idioma == "en" else "en", WEB, gemela)) if gemela else ""
    menu = ('<a href="{n}us/index.html">USA exams</a><a href="{n}#/resumenes">Summaries</a><a href="{n}#/planes">Plans</a>' if idioma == "en"
            else '<a href="{n}es-us/index.html">Exámenes de EE. UU.</a><a href="{n}#/resumenes">Resúmenes</a><a href="{n}#/planes">Planes</a>').format(n=nivel)
    return """<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{tc}</title><meta name="description" content="{d}"><link rel="canonical" href="{w}{r}">{alt}
<link rel="icon" href="{n}favicon.ico"><link rel="stylesheet" href="{n}assets/style.css">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="{w}img/og-image.png"><meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">{ld}</script>
<style>.art{{max-width:none}}.art h2{{margin-top:28px}}.art p,.art li{{color:#cbd5e1;font-size:16px}}.cta{{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}}</style></head>
<body><header class="top"><div class="wrap bar"><a class="brand" href="{n}#/inicio"><img src="{n}img/logo.svg" alt="Study Analytic" width="36" height="36"><span>STUDY ANALYTIC</span></a>
<nav class="menu simple" style="display:flex">{menu}</nav><a class="btn sm gold" href="{pago}" rel="noopener">⭐ Premium</a></div></header>
<main class="wrap"><article class="panel art">{c}</article></main>
<footer><div class="wrap">© {anio} Community16 LLC · Study Analytic · <a href="{n}legal.html">Legal</a> · contacto@studyanalytic.com<br><small style="opacity:.75">{aviso}</small></div></footer></body></html>
""".format(lang=idioma, t=e(titulo), tc=e(titulo_corto(titulo)), d=e(desc), w=WEB, r=ruta, alt=alt, n=nivel, ld=json.dumps(ld, ensure_ascii=False), menu=menu,
           pago=e(leer(os.path.join(DATA, "config.json"), {}).get("premium_pago") or nivel + "#/planes"), c=cuerpo, anio=HOY[:4], aviso=e(AVISO_EN if idioma == "en" else AVISO_ES))


def cuerpo(a, d, idioma, tr):
    EN = idioma == "en"
    T = (lambda x: tr.get(x, x)) if EN else (lambda x: x)
    n = len(d.get("convocatorias", []))
    temas = [t for t in d.get("temas", []) if t.get("tema_es") != "Otros"]
    sub = d.get("subtemas", [])[:12]
    practica = [g for g in d.get("simulacro", []) + d.get("repetidas", []) if g.get("correcta") and g.get("opciones")]
    if not practica:  # respuesta abierta (AP): pregunta oficial + correccion oficial de su anio
        resp = {str(o.get("anio")) for o in d.get("oficiales", []) if o.get("respuestas")}
        abiertas = [g for g in d.get("simulacro", []) + d.get("repetidas", []) if len(g.get("texto", "")) >= 40 and " • " not in g["texto"]
                    and any(str(y)[:4] in resp for y in g.get("anios", []))]
        practica = abiertas if len(abiertas) >= 5 else []
    pago = leer(os.path.join(DATA, "config.json"), {}).get("premium_pago") or "../#/planes"
    nombre = a.get("asignatura_en") if EN else a.get("asignatura_es")
    banco = d.get("tipo") == "banco"
    inst = d.get("institucion", "")
    if EN:
        inst = inst.replace(" y ", " and ")
        intro = ("We analysed <b>%d official %s</b> published by %s and classified every question by topic. "
                 "Here is how often each topic comes up, so you can study what matters most first." % (
                     n, "question lists" if banco else "exams and released tests", e(inst)))
        h_temas, c1, c2 = "Most frequent topics", "Share of questions", "Appears in"
        h_conc, h_faq = "Concepts that come up again and again", "Frequently asked questions"
        cta1, cta2, cta3 = "Open the free summary", "Practise with official questions", "Premium · €5/month"
        nota = "Billed in euros; your card converts it to dollars automatically. Cancel anytime. Data based only on officially published materials; always check the official website."
    else:
        intro = ("Hemos analizado <b>%d %s oficiales</b> publicados por %s y clasificado cada pregunta por tema. "
                 "Aquí ves con qué frecuencia sale cada tema, para que estudies primero lo que más cuenta." % (
                     n, "listas de preguntas" if banco else "exámenes y pruebas", e(d.get("institucion", ""))))
        h_temas, c1, c2 = "Temas que más salen", "Peso en las preguntas", "Aparece en"
        h_conc, h_faq = "Conceptos que se repiten", "Preguntas frecuentes"
        cta1, cta2, cta3 = "Ver el resumen gratis", "Practicar con preguntas oficiales", "Premium · 5 €/mes"
        nota = "Se cobra en euros y tu tarjeta lo convierte a dólares sola. Se cancela cuando quieras. Datos basados solo en material oficial publicado; confirma siempre en la web oficial."
    filas = "".join("<tr><td>%d</td><td><b>%s</b></td><td>%s%%</td><td>%s%%</td></tr>" % (
        i + 1, e(T(t["tema_es"])), t.get("peso", ""), t.get("porcentaje", "")) for i, t in enumerate(temas[:15]))
    conc = "".join("<li><b>%s</b> — %s %d %s %d (%d%%)</li>" % (
        e(x["concepto"].capitalize()), "came up in" if EN else "salió en", x["salio"], "of" if EN else "de", x["de"], x["pct"]) for x in sub)
    ejemplos = ""
    if banco and d.get("simulacro"):
        ejemplos = ("<h2>%s</h2><ol>%s</ol>" % ("Sample official questions" if EN else "Ejemplos de preguntas oficiales (en inglés, como en el examen)",
                    "".join("<li>%s</li>" % e(g["texto"][:220]) for g in d["simulacro"][:15])))
    extra = ("<a class='btn' href='../#/practica/%s'>🎯 %s</a>" % (a["id"], cta2)) if practica else ""
    if a["id"] == "us-naturalization-test":
        extra += "<a class='btn' href='../#/entrevista/%s'>🇺🇸 %s</a>" % (a["id"], "Free interview simulator (12 of 20 to pass)" if EN else "Simulacro gratis de la entrevista (apruebas con 12 de 20)")
    botones = ("<div class='cta'><a class='btn pri' href='../#/resumen/%s'>📑 %s</a>%s<a class='btn gold' href='%s' rel='noopener'>⭐ %s</a></div>"
               "<p><small style='color:var(--mut)'>%s</small></p>") % (a["id"], cta1, extra, e(pago), cta3, nota)
    top = temas[0] if temas else {}
    if EN:
        faq = [("What comes up most on the %s?" % nombre,
                "In the %d official %s we analysed, the topic with the largest share of questions was %s (%s%% of questions)." % (
                    n, "question lists" if banco else "exams", T(top.get("tema_es", "")), top.get("peso", ""))),
               ("Where does this data come from?", "Only from materials officially published by %s. We do not invent questions or results." % inst),
               ("Is it free?", "Yes. The summary with topics and percentages is free. Premium (€5/month) adds the full probability list, all repeated questions with official answers, a PDF mock exam and official past exams to download.")]
    else:
        faq = [("¿Qué es lo que más sale en %s?" % nombre,
                "En los %d %s oficiales analizados, el tema con más peso fue %s (%s %% de las preguntas)." % (
                    n, "listas de preguntas" if banco else "exámenes", top.get("tema_es", ""), top.get("peso", ""))),
               ("¿De dónde salen estos datos?", "Solo de material publicado oficialmente por %s. No inventamos preguntas ni resultados." % d.get("institucion", "")),
               ("¿Es gratis?", "Sí. El resumen con temas y porcentajes es gratis. Premium (5 €/mes) añade la lista completa de probabilidades, todas las preguntas repetidas con su respuesta oficial, un simulacro en PDF y exámenes oficiales para descargar.")]
    faqh = "".join("<h3>%s</h3><p>%s</p>" % (e(q), e(r)) for q, r in faq)
    h1 = slug(a)[1] if EN else slug(a)[3]
    c = ("<div class='kicker'>Study Analytic · %s</div><h1>%s</h1><p class='lead'>%s</p>%s"
         "<h2>📊 %s</h2><table class='t'><tr><th>#</th><th>%s</th><th>%s</th><th>%s</th></tr>%s</table>"
         "%s%s<h2>❓ %s</h2>%s%s") % (
        "Official exam data" if EN else "Datos de exámenes oficiales", e(h1), intro, botones, h_temas,
        "Topic" if EN else "Tema", c1, c2, filas, ("<h2>🎯 %s</h2><ul>%s</ul>" % (h_conc, conc)) if conc else "", ejemplos, h_faq, faqh, botones)
    return c, faq


STRIPE_PREMIUM = "https://buy.stripe.com/3cI00kdrubGQ1MadKS1gZ2J"  # enlace que ya existe en la web
CAJA_PLANES = {
    "en": ("<div class='panel' id='free-premium' style='margin:14px 0 18px'><h2 style='margin-top:0'>Free or Premium?</h2>"
           "<p><b>Free:</b> for every exam below, the topics ranked by share of questions in official exams. No card needed.</p>"
           "<p><b>Premium · €5/month:</b> the full probability list, all repeated questions with their official answers, a PDF mock exam and official past exams to download.</p>"
           "<div class='cta'><a class='btn pri' href='#exams'>📑 Pick your exam (free)</a><a class='btn gold' href='" + STRIPE_PREMIUM + "' rel='noopener'>⭐ Premium · €5/month</a></div>"
           "<p><small style='color:var(--mut)'>Billed in euros; your card converts it to dollars automatically. Cancel anytime. Data based only on officially published materials; always check the official website.</small></p></div>"),
    "es": ("<div class='panel' id='free-premium' style='margin:14px 0 18px'><h2 style='margin-top:0'>¿Gratis o Premium?</h2>"
           "<p><b>Gratis:</b> en cada examen de abajo, los temas ordenados por el porcentaje de preguntas en los exámenes oficiales. Sin tarjeta.</p>"
           "<p><b>Premium · 5 €/mes:</b> la lista completa de probabilidades, todas las preguntas repetidas con su respuesta oficial, un simulacro en PDF y exámenes oficiales para descargar.</p>"
           "<div class='cta'><a class='btn pri' href='#exams'>📑 Elige tu examen (gratis)</a><a class='btn gold' href='" + STRIPE_PREMIUM + "' rel='noopener'>⭐ Premium · 5 €/mes</a></div>"
           "<p><small style='color:var(--mut)'>Se cobra en euros y tu tarjeta lo convierte a dólares sola. Se cancela cuando quieras. Datos basados solo en material oficial publicado; confirma siempre en la web oficial.</small></p></div>"),
}


def fuentes(n, idioma):
    if idioma == "en":
        return "1 official source" if n == 1 else "%d official sources" % n
    return "1 fuente oficial" if n == 1 else "%d fuentes oficiales" % n


def hub(idioma, items):
    EN = idioma == "en"
    ruta = ("us/" if EN else "es-us/") + "index.html"
    tit = "U.S. exam summaries: most tested topics from official exams" if EN else "Exámenes de EE. UU.: temas que más salen, en español"
    desc = ("SAT, USMLE, LSAT, AP, ACT, GRE, TOEFL, bar exam and U.S. citizenship test: topics ranked by how often they appear in official exams."
            if EN else "SAT, USMLE, LSAT, AP, ACT, GRE, TOEFL, examen de abogacía y examen de ciudadanía americana: temas ordenados por lo que más sale en exámenes oficiales.")
    lista = "".join("<a class='card' href='%s' style='text-decoration:none;color:inherit'><h3>%s</h3><p>%s</p></a>" % (
        os.path.basename(r), e(t), e(s)) for r, t, s in items)
    c = "<div class='kicker'>Study Analytic</div><h1>%s</h1><p class='lead'>%s</p>%s<div class='grid g3' id='exams'>%s</div>" % (e(tit), e(desc), CAJA_PLANES[idioma], lista)
    return ruta, pagina(ruta, idioma, ("es-us/index.html" if EN else "us/index.html"), tit, desc, c, [])


FIJAS = [
    ("us/sat-question-breakdown.html", "SAT: questions per topic (official College Board specs)", "Official specifications",
     "es-us/sat-que-entra-preguntas-por-tema.html", "SAT: qué entra y cuántas preguntas hay de cada tema", "Especificaciones oficiales"),
]


def main():
    idx = leer(os.path.join(DATA, "resumenes", "index.json"), {}).get("asignaturas", [])
    tr = leer(os.path.join(DATA, "temas_en.json"), {})
    rutas, items_en, items_es = [], [], []
    for a in idx:
        if a.get("pais") != "US":
            continue
        d = leer(os.path.join(DATA, "resumenes", a["id"] + ".json"), {})
        if not d.get("temas"):
            continue
        s_en, t_en, s_es, t_es = slug(a)
        r_en, r_es = "us/%s.html" % s_en, "es-us/%s.html" % s_es
        for idioma, ruta, gemela, titulo in (("en", r_en, r_es, t_en), ("es", r_es, r_en, t_es)):
            c, faq = cuerpo(a, d, idioma, tr)
            n = len(d.get("convocatorias", []))
            desc = ("%s — based on %d official sources. Topics ranked by frequency, repeated concepts and free practice." % (titulo, n) if idioma == "en"
                    else "%s — con %d fuentes oficiales. Temas por frecuencia, conceptos que se repiten y práctica gratis." % (titulo, n))
            os.makedirs(os.path.join(RAIZ, os.path.dirname(ruta)), exist_ok=True)
            with open(os.path.join(RAIZ, ruta), "w", encoding="utf-8") as f:
                f.write(pagina(ruta, idioma, gemela, titulo, desc[:300], c, faq))
            rutas.append(ruta)
        items_en.append((r_en, t_en, fuentes(len(d.get("convocatorias", [])), "en")))
        items_es.append((r_es, t_es, fuentes(len(d.get("convocatorias", [])), "es")))
    # páginas hechas a mano (no salen de los datos): van primero en los índices si existen
    for r_en, t_en, s_en, r_es, t_es, s_es in FIJAS:
        if os.path.exists(os.path.join(RAIZ, r_es)):
            items_es.insert(0, (r_es, t_es, s_es))
        if os.path.exists(os.path.join(RAIZ, r_en)):
            items_en.insert(0, (r_en, t_en, s_en))
    for idioma, items in (("en", items_en), ("es", items_es)):
        ruta, contenido = hub(idioma, items)
        with open(os.path.join(RAIZ, ruta), "w", encoding="utf-8") as f:
            f.write(contenido)
        rutas.append(ruta)
    try:  # «Otros exámenes de EE. UU.» al final de cada ficha (lee los índices recién hechos)
        import relacionados_us
        relacionados_us.aplicar(RAIZ)
    except Exception as ex:
        print("relacionados_us:", ex)
    print(len(rutas), "páginas de EE. UU.")
    return rutas


if __name__ == "__main__":
    main()
