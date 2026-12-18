# -*- coding: utf-8 -*-
"""Study Analytic - MOTOR DE MEJORA DIARIA (solo libreria estandar).

Cada dia hace crecer la web sin inventar nada (todo sale del catalogo verificado):
 1. Paginas propias para Google de cada examen y de cada carrera (examenes/<id>.html, carreras/<id>.html).
 2. Una guia nueva cada dia (guias/<id>.html) que se publica tambien en el feed de Pinterest.
 3. Nota de calidad de cada ficha y lista de mejoras pendientes, por prioridad.
 4. Historial de crecimiento para el panel del propietario.
 5. Sitemap, feed y aviso a Bing con las paginas nuevas.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exam_engine as ee  # noqa: E402
import descubridor  # noqa: E402

RAIZ, DATA, HOY = ee.RAIZ, ee.DATA, ee.HOY
CAT, CFG, WEB = ee.CAT, ee.CFG, ee.WEB
EX = CAT.get("examenes", [])
CARRERAS = CAT.get("carreras", [])
CURSOS = [c for c in CAT.get("cursos", []) if c.get("activo", True)]
CATS = {c["id"]: c for c in CAT.get("categorias", [])}
e = html.escape
AREAS = {"sanidad": ("Sanidad", "Healthcare"), "psicologia": ("Psicología y salud mental", "Psychology & mental health"),
         "informatica": ("Tecnología e informática", "Technology & IT"), "idiomas": ("Idiomas", "Languages"),
         "ade": ("Empresa y marketing", "Business & marketing"), "acceso": ("Acceso a estudios", "Admissions")}


def slug(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70]


def escribir(ruta, texto):
    completa = os.path.join(RAIZ, ruta)
    os.makedirs(os.path.dirname(completa), exist_ok=True)
    previo = open(completa, encoding="utf-8").read() if os.path.exists(completa) else None
    if previo != texto:
        with open(completa, "w", encoding="utf-8") as f:
            f.write(texto)
    return previo is None


def pagina(ruta, titulo, descripcion, cuerpo, imagen="img/og-image.png", tipo="WebPage"):
    nivel = "../" * ruta.count("/")
    ld = {"@context": "https://schema.org", "@type": tipo, "headline" if tipo == "Article" else "name": titulo,
          "description": descripcion, "url": WEB + ruta, "inLanguage": "es", "image": WEB + imagen,
          "dateModified": HOY, "publisher": {"@type": "Organization", "name": "Study Analytic", "logo": {"@type": "ImageObject", "url": WEB + "img/logo-512.png"}}}
    if tipo == "Article":
        ld["datePublished"] = HOY
        ld["author"] = {"@type": "Organization", "name": "Study Analytic"}
    return """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t} · Study Analytic</title><meta name="description" content="{d}"><link rel="canonical" href="{w}{r}">
<link rel="icon" href="{n}favicon.ico"><link rel="stylesheet" href="{n}assets/style.css">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:image" content="{w}{img}"><meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">{ld}</script>
<style>.art{{max-width:none}}.art h2{{margin-top:28px}}.art p,.art li{{color:#cbd5e1;font-size:16px}}.cta{{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}}</style></head>
<body><header class="top"><div class="wrap bar"><a class="brand" href="{n}#/inicio"><img src="{n}img/logo.svg" alt="Study Analytic" width="36" height="36"><span>STUDY ANALYTIC<small>SMART PREP HUB</small></span></a>
<nav class="menu"><a href="{n}#/examenes">Exámenes</a><a href="{n}#/guias">Guías</a><a href="{n}#/carreras">Carreras</a><a href="{n}#/cursos">Cursos</a><a href="{n}#/planes">Planes</a></nav><a class="btn sm pri" href="{n}#/mi-espacio">Mi espacio</a></div></header>
<main class="wrap"><article class="panel art">{c}
<div class="panel" style="margin-top:26px;border-color:var(--gold)"><b>⭐ Premium · {precio}/mes</b><p>Avisos por Telegram de plazos y fechas, resumen diario y plan de estudio por los temas que más caen.</p><div class="cta"><a class="btn gold" href="{n}#/planes">Quiero Premium</a><a class="btn" href="{n}#/mi-espacio">Crear mi espacio gratis</a></div></div>
<p style="font-size:13px;color:var(--mut)">Información orientativa basada en fuentes oficiales. Confirma siempre fechas y requisitos en la web oficial del organismo. Actualizado: {hoy}.</p></article></main>
<footer><div class="wrap">© {anio} Community16 LLC · Study Analytic · <a href="{n}legal.html">Legal</a></div></footer></body></html>
""".format(t=e(titulo), d=e(descripcion), w=e(WEB), r=e(ruta), n=nivel, img=e(imagen), ld=json.dumps(ld, ensure_ascii=False),
           c=cuerpo, precio=e(CFG.get("premium_precio") or "5 €"), hoy=HOY, anio=HOY[:4])


def pais(p):
    base = {"ES": {"es": "España", "bandera": "🇪🇸"}, "US": {"es": "EE. UU.", "bandera": "🇺🇸"}}
    x = CAT.get("paises", {}).get(p) or base.get(p) or {"es": p, "bandera": ""}
    return ("%s %s" % (x.get("bandera", ""), x.get("es", p))).strip()


TIPOS_N = {"inscripcion": "✍ Inscripción y solicitudes", "temario": "📚 Temario, bases y contenido", "anteriores": "📝 Exámenes anteriores y práctica",
           "fechas": "🗓 Fechas y plazos", "requisitos": "✅ Requisitos", "resultados": "🏁 Resultados y listados", "preparacion": "🎯 Guías de preparación"}


def bloque_extra(x):
    extra = EXTRA.get(x["id"], {}).get("enlaces", [])
    conv = [c for c in CONV if x["id"] in c.get("examenes", [])][:8]
    h = ""
    if extra:
        h += "<h2>🔗 Más enlaces oficiales</h2><div class='grid g2'>"
        for t, nom in TIPOS_N.items():
            xs = [l for l in extra if l["tipo"] == t]
            if xs:
                h += "<div><h3>%s</h3><ul>%s</ul></div>" % (nom, "".join("<li><a href='%s' target='_blank' rel='noopener'>%s</a>%s</li>" % (e(l["url"]), e(l["t"]), " <span class='tag'>PDF</span>" if l.get("pdf") else "") for l in xs))
        h += "</div>"
    if conv:
        h += "<h2>📰 Convocatorias recientes en el BOE</h2><ul>%s</ul>" % "".join(
            "<li><b>%s</b> · %s<br><a href='%s' target='_blank' rel='noopener'>Ver en el BOE</a>%s</li>" % (
                e(c["fecha"]), e(c["titulo"][:220]), e(c["html"] or c["pdf"]), (" · <a href='%s' target='_blank' rel='noopener'>PDF</a>" % e(c["pdf"])) if c.get("pdf") else "") for c in conv)
    return h


# Fichas con guía propia de EE. UU. ya publicada (es-us/ en español, us/ en inglés): la ficha lleva a ella
GUIAS_US = {
    "asvab": ("asvab-pruebas-preguntas-afqt", "asvab-subtests-afqt"),
    "sat": ("sat-que-entra-preguntas-por-tema", "sat-question-breakdown"),
    "act": ("temas-mas-preguntados-act", "act-most-tested-topics"),
    "gre": ("tipos-de-preguntas-gre", "gre-question-types"),
    "gre-subject": ("temas-gre-subject", "gre-subject-tests-topics"),
    "ielts": ("tipos-de-preguntas-ielts", "ielts-question-types"),
    "toefl": ("tipos-de-preguntas-toefl", "toefl-question-types"),
    "lsat": ("tipos-de-preguntas-lsat", "lsat-question-types-frequency"),
    "ube": ("temas-ube-mbe", "ube-mbe-topics"),
    "mpre": ("temas-mpre", "mpre-topics"),
    "usmle": ("temas-mas-preguntados-usmle", "usmle-most-tested-topics"),
    "nclex": ("temas-nclex-rn-plan-de-examen", "nclex-rn-test-plan-topics"),
    "ati-teas": ("ati-teas-temas-y-preguntas", "ati-teas-test-breakdown"),
    "us-naturalization-test": ("preguntas-examen-ciudadania-americana", "us-citizenship-test-questions"),
}


def guia_us(x):
    g = GUIAS_US.get(x["id"])
    if not g or not all(os.path.exists(os.path.join(RAIZ, d, f + ".html")) for d, f in (("es-us", g[0]), ("us", g[1]))):
        return ""
    return ("<div class='panel' style='margin:18px 0;border-color:var(--gold)'><b>📊 Ya tienes la guía completa de %s</b>"
            "<p>Qué entra en el examen, cómo se reparte y por dónde empezar a estudiar, con datos de fuentes oficiales. Gratis.</p>"
            "<div class='cta'><a class='btn gold' href='../es-us/%s.html'>Ver la guía en español</a><a class='btn' href='../us/%s.html'>Read it in English</a>"
            "<a class='btn' href='../#/mi-espacio'>Crear mi espacio gratis</a></div></div>") % (e(x["nombre"]), g[0], g[1])


GUIAS_ES = {  # guías de España que escribe otro generador (scripts/oposiciones_enfermeria.py)
    "ope-sanidad": ("oposiciones/oposiciones-enfermeria-temario.html", "Oposiciones de Enfermería: temario oficial y temas que más caen"),
    "eir": ("oposiciones/oposiciones-enfermeria-temario.html", "Oposiciones de Enfermería: temario oficial y temas que más caen"),
}


def guia_es(x):
    g = GUIAS_ES.get(x["id"])
    if not g or not os.path.exists(os.path.join(RAIZ, g[0])):
        return ""
    return ("<div class='panel' style='margin:18px 0;border-color:var(--gold)'><b>🩺 %s</b>"
            "<p>El temario oficial del BOE, cómo es el examen y lo que más cae según exámenes oficiales. Gratis.</p>"
            "<div class='cta'><a class='btn gold' href='../%s'>Ver la guía</a><a class='btn' href='../#/mi-espacio'>Crear mi espacio gratis</a></div></div>") % (e(g[1]), g[0])


def ficha_examen(x, enl, fr):
    c = CATS.get(x["cat"], {"es": x["cat"]})
    carr = [k for k in CARRERAS if k["id"] in x.get("carreras", [])]
    # primero los del mismo país (a quien prepara el ASVAB no le sirve la Policía Nacional de España)
    misma_cat = [y for y in EX if y["cat"] == x["cat"] and y["id"] != x["id"]]
    parecidos = ([y for y in misma_cat if y.get("pais") == x.get("pais")] + [y for y in misma_cat if y.get("pais") != x.get("pais")])[:6]
    guia = guia_us(x) or guia_es(x)
    lk = enl.get(x["url"], {})
    cuerpo = ["<div class='kicker'>%s · %s</div><h1>%s</h1>" % (pais(x["pais"]), e(c["es"]), e(x["nombre"])),
              "<p class='lead'>%s es un examen oficial convocado por <b>%s</b>. Aquí tienes requisitos, cuándo suele celebrarse, formato y los temas que más se preguntan.</p>" % (e(x["nombre"]), e(x["org"])),
              "<table class='t'><tr><td>Organismo</td><td><b>%s</b></td></tr><tr><td>Requisito</td><td>%s</td></tr><tr><td>Cuándo</td><td>%s <span class='tag warn'>periodo habitual</span></td></tr><tr><td>Formato</td><td>%s</td></tr><tr><td>Web oficial</td><td><a href='%s' target='_blank' rel='noopener'>%s</a>%s</td></tr></table>" % (
                  e(x["org"]), e(x.get("nivel", "")), e(x["periodo_es"]), e(x.get("formato_es", "")), e(x.get("info") or x["url"]), e(x.get("info") or x["url"]),
                  " <span class='tag ok'>✓ comprobado %s</span>" % e(lk["revisado"]) if lk.get("ok") else ""),
              "<div class='cta'>%s%s%s</div>" % (
                  "<a class='btn pri' href='%s' target='_blank' rel='noopener'>✍ Inscripción oficial</a>" % e(x["inscripcion"]) if x.get("inscripcion") else "",
                  ("<a class='btn' href='%s' target='_blank' rel='noopener'>📝 Exámenes anteriores y práctica oficial</a>" % e(x["practica"]) if x.get("practica") else "") + ("<a class='btn' href='%s' target='_blank' rel='noopener'>📢 Convocatoria oficial</a>" % e(x["convocatoria"]) if x.get("convocatoria") else ""),
                  "<a class='btn' href='../#/examen/%s'>➕ Guardar en Mi espacio</a>" % x["id"])]
    if guia:
        cuerpo.append(guia)
    if fr:
        cuerpo.append("<h2>📊 Temas que más se preguntan</h2><p>Con <b>%d temas</b> se cubre el 80 %% de las %d preguntas analizadas (convocatorias %s).</p><ol>%s</ol>" % (
            fr["pareto_temas"], fr["preguntas"], ", ".join(map(str, fr["convocatorias"])),
            "".join("<li><b>%s</b> · %s%% de las preguntas</li>" % (e(r["tema"]), r["porcentaje"]) for r in fr["ranking"][:fr["pareto_temas"]])))
    elif not guia:
        cuerpo.append("<h2>📊 Temas que más se preguntan</h2><p>Nuestro motor estadístico publicará aquí el ranking de temas en cuanto analice los cuadernillos oficiales de este examen.</p>")
    rs = resumenes_de(x["id"])
    if rs:
        cuerpo.append("<h2>📑 Resúmenes por asignatura (exámenes de otros años)</h2><ul>%s</ul>" % "".join(
            "<li><a href='../resumenes/%s.html'><b>%s</b></a> · %d exámenes · tema top: %s (%s%%)</li>" % (
                a["id"], e(a["asignatura_es"]), a["n_conv"], e(a["top"][0]["es"] if a["top"] else ""), a["top"][0]["pct"] if a["top"] else 0) for a in rs))
    cuerpo.append(bloque_extra(x))
    cuerpo.append("<h2>✅ Cómo prepararlo con eficiencia</h2><ol><li>Descarga las bases de la última convocatoria en la web oficial.</li><li>Ordena el temario por frecuencia: empieza por los temas que más caen.</li><li>Haz simulacros con exámenes de años anteriores y mide tu nota.</li><li>Apunta la fecha en <a href='../#/mi-espacio'>Mi espacio</a> y activa los avisos.</li></ol>")
    if carr:
        cuerpo.append("<h2>🧭 Carreras relacionadas</h2>" + "".join("<p><a href='../carreras/%s.html'><b>%s</b></a><br>%s</p>" % (k["id"], e(k["es"]), e(k["ruta_es"])) for k in carr))
    if parecidos:
        cuerpo.append("<h2>Otros exámenes de %s</h2><p>%s</p>" % (e(c["es"]), " · ".join("<a href='%s.html'>%s%s</a>" % (
            y["id"], e(y["nombre"]), "" if y.get("pais") == x.get("pais") else " (%s)" % e(pais(y["pais"]))) for y in parecidos)))
    cuerpo.append("<h2>English summary</h2><p><b>%s</b> · %s · %s · %s</p>" % (e(x["en"]), e(x["org"]), e(x["periodo_en"]), e(x.get("formato_en", ""))))
    titulo = "%s: requisitos, fechas y temas más preguntados" % x["nombre"]
    desc = "%s (%s): requisitos, cuándo es, formato, temas que más caen y enlace oficial. %s." % (x["nombre"], x["org"], pais(x["pais"]))
    return pagina("examenes/%s.html" % x["id"], titulo, desc[:300], "".join(cuerpo), "img/pin-%s.png" % x["cat"])


def resumenes_de(examen_id=None):
    xs = ee.leer("resumenes/index.json", {}).get("asignaturas", [])
    return [a for a in xs if examen_id is None or a.get("examen") == examen_id]


def pagina_resumen(a):
    d = ee.leer("resumenes/%s.json" % a["id"], {})
    filas = "".join("<tr><td>%d</td><td><b>%s</b></td><td>%s%%</td><td>%s</td><td>%s</td></tr>" % (
        i + 1, e(t.get("tema_es", "")), t.get("porcentaje", 0), t.get("preguntas", ""), e(t.get("ultima", "")))
        for i, t in enumerate(d.get("temas", [])))
    cuerpo = ("<div class='kicker'>%s · %s</div><h1>%s: temas que más caen y resumen</h1>"
              "<p class='lead'>Hemos analizado <b>%d exámenes oficiales</b> (%s) de %s. Aquí tienes cómo es el examen y el porcentaje de exámenes en los que aparece cada tema.</p>"
              "<h2>📋 Cómo es el examen</h2><p>%s</p><h2>📊 Temas que más caen</h2><table class='t'><tr><th>#</th><th>Tema</th><th>Aparece en</th><th>Preguntas</th><th>Última vez</th></tr>%s</table>"
              "<h2>⚠️ Trampas típicas</h2><ul>%s</ul>"
              "<div class='cta'><a class='btn pri' href='../#/resumen/%s'>📑 Ver resumen completo, técnica y plan de 30 días</a><a class='btn' href='../#/resumenes'>Todas las asignaturas</a></div>"
              "<h2>English summary</h2><p><b>%s</b> · %s · %d past exams analysed. Top topic: %s.</p>") % (
        e(d.get("institucion", "")), e(d.get("prueba_es", "")), e(d.get("asignatura_es", "")), a["n_conv"], e(a["rango"]),
        e(d.get("asignatura_es", "")), e(d.get("estructura_es", "")), filas, "".join("<li>%s</li>" % e(x) for x in d.get("trampas_es", [])),
        a["id"], e(d.get("asignatura_en", "")), e(d.get("prueba_en", "")), a["n_conv"], e((d.get("temas") or [{}])[0].get("tema_en", "")))
    titulo = "%s %s: temas que más caen (%s)" % (d.get("asignatura_es", ""), d.get("institucion", ""), a["rango"])
    desc = "Resumen de %s (%s): %d exámenes oficiales analizados, porcentaje de cada tema, trampas y plan de estudio." % (
        d.get("asignatura_es", ""), d.get("prueba_es", ""), a["n_conv"])
    return pagina("resumenes/%s.html" % a["id"], titulo, desc[:300], cuerpo, tipo="Article")


def ficha_carrera(k):
    exs = [x for x in EX if k["id"] in x.get("carreras", [])]
    cursos = [c for c in CURSOS if c["area"] in (k.get("area"), "todas") and c.get("cert")][:6]
    cuerpo = "<div class='kicker'>Carreras · España y EE. UU.</div><h1>Cómo llegar a ser: %s</h1><p class='lead'>%s</p>" % (e(k["es"]), e(k["ruta_es"]))
    if exs:
        cuerpo += "<h2>Exámenes que necesitas</h2><ul>%s</ul>" % "".join("<li><a href='../examenes/%s.html'><b>%s</b></a> · %s · %s</li>" % (x["id"], e(x["nombre"]), e(x["org"]), pais(x["pais"])) for x in exs)
    if cursos:
        cuerpo += "<h2>Cursos para tu currículum</h2><ul>%s</ul>" % "".join("<li><a href='%s' target='_blank' rel='noopener'><b>%s</b></a> · %s</li>" % (e(c["url"]), e(c["n"]), e(c["es"])) for c in cursos)
    cuerpo += "<h2>English</h2><p><b>%s</b>: %s</p>" % (e(k["en"]), e(k["ruta_en"]))
    return pagina("carreras/%s.html" % k["id"], "Cómo llegar a ser %s en España y EE. UU." % k["es"],
                  "Camino paso a paso para ser %s en España y EE. UU.: estudios, exámenes oficiales y cursos." % k["es"], cuerpo, "img/pin-carreras.png")


def pagina_universidades():
    U = CAT.get("universidades", [])
    nombres = {"portal": "Preinscripción y admisión", "buscador": "Buscadores oficiales de grados", "ayudas": "Becas y ayudas", "universidad": "Universidades"}
    cuerpo = "<div class='kicker'>Universidades · España y EE. UU.</div><h1>Cómo entrar en la universidad en España y en EE. UU.</h1><p class='lead'>Pruebas de acceso, preinscripción, becas y enlaces oficiales de admisión de las principales universidades.</p>"
    for p, tit in (("ES", "🇪🇸 España"), ("US", "🇺🇸 Estados Unidos")):
        cuerpo += "<h2>%s</h2>" % tit
        ex = [x for x in EX if x["pais"] == p and x["cat"] == "acceso"]
        if ex:
            cuerpo += "<h3>Pruebas de acceso</h3><ul>%s</ul>" % "".join("<li><a href='examenes/%s.html'><b>%s</b></a> · %s</li>" % (x["id"], e(x["nombre"]), e(x["periodo_es"])) for x in ex)
        for tipo, nom in nombres.items():
            xs = [u for u in U if u["pais"] == p and u["tipo"] == tipo]
            if xs:
                cuerpo += "<h3>%s</h3><ul>%s</ul>" % (nom, "".join("<li><a href='%s' target='_blank' rel='noopener'><b>%s</b></a> · %s</li>" % (e(u["url"]), e(u["n"]), e(u["es"])) for u in xs))
    return pagina("universidades.html", "Acceso a la universidad en España y EE. UU.: pruebas, preinscripción y becas",
                  "Guía oficial para entrar en la universidad en España (PAU, preinscripción, becas) y en EE. UU. (SAT, ACT, Common App, FAFSA).", cuerpo, "img/pin-acceso.png")


# ------------------------------------------------------------------ guias diarias
def plan_de_guias():
    plan = []
    for k in CARRERAS:
        plan.append(("carrera", k["id"]))
    for x in EX:
        plan.append(("examen", x["id"]))
    for a in AREAS:
        plan.append(("cursos", a))
    for c in CATS:
        plan.append(("comparativa", c))
    # orden intercalado para variar cada dia
    orden = []
    grupos = {}
    for tipo, i in plan:
        grupos.setdefault(tipo, []).append(i)
    while any(grupos.values()):
        for tipo in ("examen", "carrera", "cursos", "comparativa", "examen"):
            if grupos.get(tipo):
                orden.append((tipo, grupos[tipo].pop(0)))
    return orden


def crear_guia(tipo, i):
    if tipo == "examen":
        x = next(y for y in EX if y["id"] == i)
        titulo = "Guía %s: cómo prepararlo paso a paso" % x["nombre"]
        resumen = "Requisitos, cuándo es, formato y plan de estudio para %s (%s)." % (x["nombre"], x["org"])
        cuerpo = "<h1>%s</h1><p class='lead'>%s</p><h2>Lo esencial</h2><ul><li><b>Organismo:</b> %s</li><li><b>Requisito:</b> %s</li><li><b>Cuándo:</b> %s</li><li><b>Formato:</b> %s</li></ul>" % (
            e(titulo), e(resumen), e(x["org"]), e(x.get("nivel", "")), e(x["periodo_es"]), e(x.get("formato_es", "")))
        cuerpo += "<h2>Plan en 4 fases</h2><ol><li><b>Semana 1:</b> lee las bases oficiales y anota requisitos y plazos.</li><li><b>Fase 1:</b> estudia primero los temas que más caen (ficha del examen).</li><li><b>Fase 2:</b> simulacros cronometrados con exámenes de años anteriores.</li><li><b>Fase final:</b> repaso de errores y de los temas con más peso.</li></ol>"
        cuerpo += "<p><a class='btn pri' href='../examenes/%s.html'>Ver la ficha completa de %s →</a></p>" % (x["id"], e(x["nombre"]))
        pin = x["cat"]
    elif tipo == "carrera":
        k = next(y for y in CARRERAS if y["id"] == i)
        titulo = "Cómo ser %s en España y en EE. UU." % k["es"]
        resumen = k["ruta_es"]
        cuerpo = "<h1>%s</h1><p class='lead'>%s</p><p><a class='btn pri' href='../carreras/%s.html'>Ver la ruta completa →</a></p>" % (e(titulo), e(resumen), k["id"])
        exs = [x for x in EX if k["id"] in x.get("carreras", [])]
        if exs:
            cuerpo += "<h2>Exámenes oficiales del camino</h2><ul>%s</ul>" % "".join("<li><a href='../examenes/%s.html'>%s</a> · %s</li>" % (x["id"], e(x["nombre"]), pais(x["pais"])) for x in exs)
        pin = "carreras"
    elif tipo == "cursos":
        nom = AREAS[i][0]
        cs = [c for c in CURSOS if c["area"] in (i, "todas") and c.get("cert") and c["gratis"] != "pago"][:8]
        titulo = "Cursos gratis con certificado de %s para llenar tu currículum" % nom
        resumen = "%d plataformas oficiales con cursos gratuitos y certificado en %s." % (len(cs), nom.lower())
        cuerpo = "<h1>%s</h1><p class='lead'>%s</p><ol>%s</ol>" % (e(titulo), e(resumen), "".join(
            "<li><a href='%s' target='_blank' rel='noopener'><b>%s</b></a> · %s</li>" % (e(c["url"]), e(c["n"]), e(c["es"])) for c in cs))
        pin = "cursos"
    else:
        c = CATS[i]
        es = [x for x in EX if x["cat"] == i and x["pais"] == "ES"]
        us = [x for x in EX if x["cat"] == i and x["pais"] == "US"]
        titulo = "Exámenes de %s: España frente a EE. UU." % c["es"].lower()
        resumen = "%d exámenes oficiales en España y %d en EE. UU. de %s, con organismo y calendario habitual." % (len(es), len(us), c["es"].lower())
        lista = lambda xs: "".join("<li><a href='../examenes/%s.html'><b>%s</b></a> · %s · %s</li>" % (x["id"], e(x["nombre"]), e(x["org"]), e(x["periodo_es"])) for x in xs) or "<li>—</li>"
        cuerpo = "<h1>%s</h1><p class='lead'>%s</p><div class='grid g2'><div><h2>🇪🇸 España</h2><ul>%s</ul></div><div><h2>🇺🇸 EE. UU.</h2><ul>%s</ul></div></div>" % (e(titulo), e(resumen), lista(es), lista(us))
        pin = i
    gid = "%s-%s" % (tipo, i)
    ruta = "guias/%s.html" % slug(titulo)
    escribir(ruta, pagina(ruta, titulo, resumen[:300], "<div class='kicker'>Guía · %s</div>%s" % (HOY, cuerpo), "img/pin-%s.png" % pin, "Article"))
    return {"id": gid, "fecha": HOY, "titulo": titulo, "resumen": resumen, "url": ruta, "pin": pin, "tipo": tipo}


def guia_del_dia():
    guias = ee.leer("guias.json", [])
    hechas = {g["id"] for g in guias}
    if any(g["fecha"] == HOY for g in guias):
        return guias, None
    for tipo, i in plan_de_guias():
        if "%s-%s" % (tipo, i) not in hechas:
            g = crear_guia(tipo, i)
            guias.insert(0, g)
            ee.guardar("guias.json", guias)
            return guias, g
    return guias, None


# ------------------------------------------------------------------ calidad y mejoras pendientes
PESO_CAT = {"ciudadania": 4, "fp": 3, "sanidad": 5, "psicologia": 5, "oposiciones": 5, "idiomas": 4, "acceso": 4, "profesional": 3, "homologacion": 2}


def calidad(enl, fr, fechas):
    fichas, tareas = [], []
    con_fecha = {f["examen"] for f in fechas}
    for x in EX:
        puntos, faltan = 0, []
        for campo in ("org", "nivel", "periodo_es", "formato_es", "en", "periodo_en", "formato_en"):
            if x.get(campo):
                puntos += 5
            else:
                faltan.append("completar «%s»" % campo)
        if enl.get(x["url"], {}).get("ok"):
            puntos += 20
        else:
            faltan.append("revisar enlace oficial")
        if EXTRA.get(x["id"], {}).get("enlaces"):
            puntos += 5
        if x["id"] in fr:
            puntos += 20
        else:
            faltan.append("cargar cuadernillos oficiales para el ranking de temas")
        if x["id"] in con_fecha:
            puntos += 20
        else:
            faltan.append("añadir la fecha oficial de la próxima convocatoria")
        nota = min(100, puntos)
        fichas.append({"id": x["id"], "nombre": x["nombre"], "nota": nota})
        for f in faltan:
            tareas.append({"examen": x["id"], "nombre": x["nombre"], "tarea": f, "prioridad": PESO_CAT.get(x["cat"], 1) * (100 - nota)})
    tareas.sort(key=lambda t: -t["prioridad"])
    media = round(sum(f["nota"] for f in fichas) / float(len(fichas)), 1) if fichas else 0
    return media, sorted(fichas, key=lambda f: f["nota"]), tareas[:25]


# ------------------------------------------------------------------ principal
EXTRA, CONV = {}, []


def main():
    global EXTRA, CONV
    try:
        desc = descubridor.main()
    except Exception as ex:
        print("Aviso descubridor: %s" % ex)
        desc = {}
    EXTRA = ee.leer("enlaces_extra.json", {})
    CONV = ee.leer("convocatorias.json", [])
    enl = ee.leer("enlaces.json", {})
    fr = ee.leer("frecuencias.json", {}).get("examenes", {})
    fechas = ee.leer("proximas.json", {}).get("fechas", [])
    paginas_antes = set(ee.leer("paginas.json", []))
    rutas = []
    nuevas = 0
    for x in EX:
        r = "examenes/%s.html" % x["id"]
        nuevas += escribir(r, ficha_examen(x, enl, fr.get(x["id"])))
        rutas.append(r)
    for k in CARRERAS:
        r = "carreras/%s.html" % k["id"]
        nuevas += escribir(r, ficha_carrera(k))
        rutas.append(r)
    for a in resumenes_de():
        r = "resumenes/%s.html" % a["id"]
        nuevas += escribir(r, pagina_resumen(a))
        rutas.append(r)
    if CAT.get("universidades"):
        nuevas += escribir("universidades.html", pagina_universidades())
        rutas.append("universidades.html")
    guias, nueva = guia_del_dia()
    rutas += [g["url"] for g in guias]
    ee.guardar("paginas.json", rutas)
    # las páginas de EE. UU. (us/ y es-us/) y las de oposiciones/ no salen de este generador: se conservan para que Google y Bing las sigan viendo
    ee.PAGINAS[:] = ["", "legal.html"] + rutas + [x for x in ee.PAGINAS if x.startswith(("us/", "es-us/", "oposiciones/"))]
    ee.sitemap()
    ee.feed(ee.leer("publicaciones.json", []))
    recien = [r for r in rutas if r not in paginas_antes]
    ix = ee.indexnow() if recien else None

    media, fichas, tareas = calidad(enl, fr, fechas)
    ee.guardar("mejoras.json", {"actualizado": HOY, "calidad_media": media, "fichas": fichas, "tareas": tareas})

    hist = [h for h in ee.leer("crecimiento.json", []) if h.get("fecha") != HOY]
    hist.append({"fecha": HOY, "paginas": len(rutas) + 2, "guias": len(guias), "examenes": len(EX), "carreras": len(CARRERAS),
                 "cursos": len(CURSOS), "calidad": media, "enlaces_extra": sum(len(v.get("enlaces", [])) for v in EXTRA.values()), "convocatorias": len(CONV), "enlaces_ok": sum(1 for v in enl.values() if v.get("ok"))})
    ee.guardar("crecimiento.json", hist[-365:])

    st = ee.leer("status.json", {"motores": [], "avisos": []})
    st["motores"] = [m for m in st.get("motores", []) if m.get("es") != "Motor de mejora diaria"]
    st["motores"].append({"id": len(st["motores"]) + 1, "es": "Motor de mejora diaria", "en": "Daily growth engine", "estado": "ok",
                          "detalle": "%d páginas para Google · %d guías · %d enlaces oficiales descubiertos · %d convocatorias del BOE%s · calidad media %s/100" % (len(rutas) + 2, len(guias), sum(len(v.get("enlaces", [])) for v in EXTRA.values()), len(CONV), (" · hoy: " + nueva["titulo"]) if nueva else "", media),
                          "detalle_en": "%d SEO pages · %d guides · average quality %s/100" % (len(rutas) + 2, len(guias), media),
                          "cifra": len(rutas), "hora": ee.AHORA.strftime("%Y-%m-%d %H:%M UTC")})
    ee.guardar("status.json", st)
    print("Mejora diaria: %d paginas (%d nuevas), %d guias%s, calidad media %s, Bing: %s" % (
        len(rutas), len(recien), len(guias), (" (nueva: %s)" % nueva["titulo"]) if nueva else "", media, ix))


if __name__ == "__main__":
    main()
