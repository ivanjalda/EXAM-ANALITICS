# -*- coding: utf-8 -*-
"""Motores a01-a13 del Equipo Aula: sacan partido a los datos propios de Study Analytic (resúmenes, catálogo, convocatorias del BOE)."""
import glob, json, os, re
from collections import Counter, defaultdict
from datetime import date, timedelta
from nucleo import *
from base2 import *

PESO_CAT = {"sanidad": 5, "oposiciones": 5, "acceso": 4, "ciudadania": 4, "profesional": 3, "psicologia": 3, "idiomas": 3}
PESO_PAIS = {"ES": 3, "US": 3}


import threading
_L = threading.Lock()


def _res():
    with _L:
        if not hasattr(_res, "c"):
            c = {}
            for f in sorted(glob.glob(str(RAIZ / "data" / "resumenes" / "*.json"))):
                j = leer(f)
                if isinstance(j, dict) and j.get("temas"): c[os.path.basename(f)[:-5]] = j
            _res.c = c
    return _res.c


def _cat():
    return leer(RAIZ / "data" / "catalogo.json", {}) or {}


def _url_res(i):
    return f"https://{dominio()}/resumenes/{i}.html"


def _nombre(j):
    return j.get("prueba_es") or j.get("asignatura_es") or j.get("examen")


@motor("a01_convocatorias_noticias", "Noticias de convocatorias del BOE", "contenido", venta=True, desc="Convierte las convocatorias oficiales más recientes (BOE) en borradores de noticia con el enlace al PDF oficial y la página de la web que ayuda a prepararlas.")
def a01():
    cv = leer(RAIZ / "data" / "convocatorias.json", []) or []
    if not cv: return R("sin convocatorias en data/convocatorias.json", 0, 0, estado="aviso")
    ult = max(x.get("fecha", "") for x in cv); lim = (date.fromisoformat(ult) - timedelta(days=7)).isoformat()
    rec = [x for x in cv if x.get("fecha", "") >= lim]
    peso = {"estatal": 0, "universidades": 1, "autonomica": 2, "local": 3}
    rec.sort(key=lambda x: (peso.get(x.get("tipo"), 4), x.get("fecha", "")))
    ex = {e["id"]: e for e in _cat().get("examenes", [])}; L = []
    for x in rec[:15]:
        rel = [f"https://{dominio()}/examenes/{i}.html" for i in x.get("examenes", []) if i in ex][:2]
        L.append(f"## {x['titulo'][:160]}\n- Fecha: {x['fecha']} · Tipo: {x['tipo']} · Departamento: {x.get('departamento', '')}\n- Fuente oficial (BOE): {x.get('pdf') or x.get('html', '')}\n- Borrador: «Nueva convocatoria oficial: {x['epigrafe'][:100]}. Lee el texto en el BOE y prepárate con los temas que más caen: " + (rel[0] if rel else f"https://{dominio()}/") + "»\n")
    w("contenido", "convocatorias_semana.md", "Convocatorias de la semana", f"Convocatorias de los últimos 7 días (hasta {ult}): {len(rec)}; se muestran 15 con prioridad estatal y universitaria.\n\n" + "\n".join(L))
    if rec: accion(3, f"{len(rec)} convocatorias oficiales nuevas esta semana: borradores de noticia en propuestas/contenido/convocatorias_semana.md.", venta=True, motor_id="a01")
    return R(f"{len(rec)} convocatorias de la última semana ({ult})", len(rec), 1 if rec else 0)


@motor("a02_examenes_sin_resumen", "Exámenes del catálogo sin resumen estadístico", "contenido", venta=True, desc="Cruza el catálogo de exámenes con los resúmenes estadísticos ya generados y ordena los que faltan por demanda probable (país y categoría) con su fuente oficial.")
def a02():
    ex = _cat().get("examenes", []); res = set(_res())
    falta = [e for e in ex if e["id"] not in res and not any(r.startswith(e["id"] + "-") for r in res)]
    falta.sort(key=lambda e: (-(PESO_CAT.get(e.get("cat"), 1) * PESO_PAIS.get(e.get("pais"), 1)), e["id"]))
    w("contenido", "examenes_sin_resumen.md", "Exámenes sin resumen estadístico", f"Catálogo: {len(ex)} exámenes; con resumen: {len(ex) - len(falta)}; sin resumen: {len(falta)}.\n\n" + "\n".join(f"- {e['nombre'][:70]} ({e['pais']}/{e['cat']}) → fuente: {e.get('url', '')}" for e in falta[:50]) + "\n")
    if falta: accion(2, f"{len(falta)} exámenes del catálogo sin resumen estadístico; priorizar {falta[0]['nombre'][:50]}.", venta=True, motor_id="a02")
    return R(f"{len(falta)} exámenes del catálogo sin resumen de {len(ex)}", len(falta), 1 if falta else 0)


@motor("a03_temas_social", "Publicaciones con los temas que más caen", "social", venta=True, desc="Escribe el borrador de publicación «los 5 temas que más caen en…» con los porcentajes reales de los resúmenes y el enlace con UTM, en español e inglés.")
def a03():
    res = _res(); ids = rota(sorted(i for i, j in res.items() if len(j.get("temas", [])) >= 5 and os.path.exists(RAIZ / "resumenes" / f"{i}.html")), 5, 3); L = []
    for i in ids:
        j = res[i]; t = sorted(j["temas"], key=lambda x: -x.get("peso", 0))[:5]; n = len(j.get("convocatorias", []))
        es = "\n".join(f"{k+1}. {x['tema_es']} ({x['porcentaje']} %)" for k, x in enumerate(t)); en = "\n".join(f"{k+1}. {x.get('tema_en') or x['tema_es']} ({x['porcentaje']}%)" for k, x in enumerate(t))
        L.append(f"## {_nombre(j)}\nES: Los 5 temas que más caen en {_nombre(j)} ({n} exámenes oficiales analizados):\n{es}\nMás en {utm(_url_res(i), 'instagram', 'temas')} #examenes #oposiciones\n\nEN: The 5 most tested topics in {j.get('prueba_en') or _nombre(j)} ({n} official exams analysed):\n{en}\nMore at {utm(_url_res(i), 'instagram', 'topics')} #exams #studytips\n\nImagen: tarjeta con el logo {logo_marca()} y las 5 barras; sin renders planos.\n")
    w("social", "temas_que_caen.md", "Temas que más caen", "\n".join(L) or "Sin resúmenes con 5 temas.\n", "Pasa por el aviso «🚫 No publicar».")
    return R(f"{len(L)} publicaciones con datos reales", len(L), 1 if L else 0)


@motor("a04_temas_al_alza", "Temas que suben", "contenido", venta=True, desc="Busca los temas con tendencia al alza en varias convocatorias y propone el artículo «temas que suben en…» con el dato real.")
def a04():
    sub = []
    for i, j in _res().items():
        for t in j["temas"]:
            if t.get("tendencia") == "sube" and t.get("convocatorias_con_tema", 0) >= 2 and t.get("porcentaje", 0) >= 50: sub.append((t.get("peso", 0), _nombre(j), t["tema_es"], t["porcentaje"], i))
    sub.sort(reverse=True)
    w("contenido", "temas_al_alza.md", "Temas al alza", "\n".join(f"- {n}: «{t}» sube ({p} % de las convocatorias) → artículo «{t} en {n}: por qué cada vez cae más» · {_url_res(i)}" for _, n, t, p, i in sub[:30]) + "\n")
    return R(f"{len(sub)} temas al alza en 2 o más convocatorias", len(sub), 1 if sub else 0)


def _tabla_rep(idi):
    filas = []
    for i, j in sorted(_res().items()):
        if os.path.exists(RAIZ / "resumenes" / f"{i}.html") is False: continue
        for s in j.get("subtemas", []) or []:
            if s.get("de", 0) >= 2 and s.get("salio") == s.get("de"): filas.append((s["de"], s["preguntas"], j.get("prueba_en") if idi == "en" else _nombre(j), s["concepto"], i))
    filas.sort(key=lambda x: (-x[0], -x[1], x[2]))
    return filas[:60]


@motor("a05_preguntas_repetidas_landing", "Página «preguntas repetidas en el examen»", "seo", venta=True, desc="Construye el borrador de la página que hoy falta en la brecha de palabras: los conceptos que salen en todas las convocatorias oficiales analizadas, con datos reales y enlace al resumen de cada examen.")
def a05():
    n = 0
    for idi in ("es", "en"):
        f = _tabla_rep(idi)
        if not f: continue
        cab = "<tr><th>Examen</th><th>Concepto que se repite</th><th>Convocatorias</th><th>Preguntas</th></tr>" if idi == "es" else "<tr><th>Exam</th><th>Repeated concept</th><th>Exams</th><th>Questions</th></tr>"
        filas = "".join(f'<tr><td><a href="/resumenes/{i}.html">{esc(ex)}</a></td><td>{esc(c)}</td><td>{de}</td><td>{pr}</td></tr>' for de, pr, ex, c, i in f)
        intro = "<p>Conceptos que aparecen en todas las convocatorias oficiales analizadas de cada examen. Son estadísticas informativas, no garantizan el contenido de un examen futuro.</p>" if idi == "es" else "<p>Concepts that show up in every official exam we analysed. Informational statistics: they do not guarantee the content of a future exam.</p>"
        t = "Preguntas repetidas en exámenes oficiales" if idi == "es" else "Most repeated questions in official exams"
        escribir(PROP / "landings" / ("preguntas-repetidas-examen.html" if idi == "es" else "most-repeated-exam-questions.html"), borrador_html(t, idi, intro + f"<table>{cab}{filas}</table>")); n += 1
    return R(f"{n} borradores de página con {len(_tabla_rep('es'))} conceptos repetidos", n, 1 if n else 0)


@motor("a06_simulacro_landing", "Página «simulacro de examen oficial»", "seo", venta=True, desc="Construye el borrador de la página de simulacros con los exámenes que tienen cuadernos oficiales analizados y banco de preguntas; es el puente natural hacia Premium.")
def a06():
    con = []
    for i, j in _res().items():
        of = j.get("oficiales") or []
        if of and os.path.exists(RAIZ / "resumenes" / f"{i}.html"): con.append((len(of), j.get("n_preguntas") or 0, _nombre(j), j.get("prueba_en") or _nombre(j), i))
    con.sort(key=lambda x: (-x[0], -x[1], x[2])); con = con[:40]
    if not con: return R("sin exámenes con cuadernos oficiales", 0, 0, estado="aviso")
    inc, _ = premium_info(); n = 0
    for idi in ("es", "en"):
        li = "".join(f'<li><a href="/resumenes/{i}.html">{esc(a if idi == "es" else b)}</a> — {k} {"cuadernos oficiales" if idi == "es" else "official papers"}, {q} {"preguntas" if idi == "es" else "questions"}</li>' for k, q, a, b, i in con)
        pr = ("<p>Premium incluye: " + "; ".join(esc(x) for x in inc) + ".</p>") if inc else ""
        t = "Simulacro de examen oficial" if idi == "es" else "Official exam practice test"
        escribir(PROP / "landings" / ("simulacro-examen-oficial.html" if idi == "es" else "official-exam-practice-test.html"), borrador_html(t, idi, f"<p>{'Practica con cuadernos de exámenes oficiales reales.' if idi == 'es' else 'Practise with real official exam papers.'}</p><ul>{li}</ul>{pr}")); n += 1
    return R(f"{n} borradores de simulacro con {len(con)} exámenes", n, 1)


@motor("a07_catalogo_cola_larga", "Búsquedas por examen del catálogo", "seo", venta=True, desc="Para cada examen del catálogo comprueba si su página tiene apartados sobre temario, fechas, preguntas anteriores y requisitos, y lista los apartados que faltan por orden de demanda.")
def a07():
    ps = {p.ruta: p for p in indexables()}; falta = []
    for e in _cat().get("examenes", []):
        p = ps.get(f"examenes/{e['id']}.html")
        if not p: continue
        heads = " ".join(p.h2 + p.h1 + [p.titulo]).lower()
        for clave, ws in (("temario", ("temario", "syllabus", "temas", "topics")), ("fechas", ("fecha", "date", "convocatoria", "calendario")), ("preguntas anteriores", ("anteriores", "previous", "repetidas", "preguntas", "questions")), ("requisitos", ("requisito", "requirement", "quién", "who can"))):
            if not any(x in heads for x in ws): falta.append((PESO_CAT.get(e["cat"], 1) * PESO_PAIS.get(e["pais"], 1), e["nombre"], e["id"], clave))
    falta.sort(key=lambda x: (-x[0], x[2]))
    w("seo", "catalogo_cola_larga.md", "Apartados que faltan en las páginas de examen", f"{len(falta)} apartados ausentes.\n\n" + "\n".join(f"- examenes/{i}.html ({n[:50]}): añadir apartado «{c}»" for _, n, i, c in falta[:80]) + "\n")
    return R(f"{len(falta)} apartados ausentes en páginas de examen", len(falta), 1 if falta else 0)


@motor("a08_enlaces_oficiales_catalogo", "Enlaces oficiales del catálogo", "fiabilidad", fuente="webs oficiales (15 por día en rotación)", red=True, desc="Comprueba cada día 15 enlaces oficiales de exámenes e inscripciones del catálogo y lista los marcados para revisar; un enlace oficial roto hunde la confianza.")
def a08():
    ex = _cat().get("examenes", []); rev = [e["id"] for e in ex if e.get("enlace_revisar")]
    urls = sorted({(e["id"], u) for e in ex for u in (e.get("url"), e.get("inscripcion")) if u and u.startswith("http")})
    malos = []; t0 = time.time(); hechos = 0; ceros = 0
    for i, u in rota(urls, 15, 15):
        if time.time() - t0 > 60: break
        c, _, ms = http(u, 8, "GET", 2000); hechos += 1; ceros += c == 0
        if c == 0 or c >= 400 and c not in (401, 403, 405, 429): malos.append((i, u, c))
    if hechos and ceros == hechos: return R("sin conexión con las webs oficiales", 0, 0, estado="aviso")
    w("fiabilidad", "enlaces_oficiales.md", "Enlaces oficiales del catálogo", f"Marcados «enlace_revisar» en el catálogo: {len(rev)}\n" + ", ".join(rev[:40]) + f"\n\nComprobados hoy: 15 de {len(urls)}; con problema: {len(malos)}\n" + "\n".join(f"- {i}: {u} → {c}" for i, u, c in malos) + "\n")
    return R(f"{len(malos)} enlaces oficiales con problema hoy; {len(rev)} marcados para revisar", len(malos) + len(rev), 1 if malos or rev else 0)


@motor("a09_examenes_por_carrera", "Enlaces entre carreras y exámenes", "seo", venta=True, desc="Comprueba que cada página de carrera enlace a los exámenes que necesita y que cada examen enlace de vuelta a sus carreras; lista los enlaces que faltan.")
def a09():
    cat = _cat(); g = enlaces_internos(); falta = []
    for e in cat.get("examenes", []):
        pe = f"examenes/{e['id']}.html"
        if pe not in g: continue
        for c in e.get("carreras", []):
            pc = f"carreras/{c}.html"
            if pc in g:
                if pe not in g[pc]: falta.append((pc, pe, "la carrera no enlaza al examen"))
                if pc not in g[pe]: falta.append((pe, pc, "el examen no enlaza a la carrera"))
    w("seo", "carreras_examenes.md", "Carreras y exámenes", f"{len(falta)} enlaces que faltan entre carreras y exámenes.\n\n" + "\n".join(f"- {a} → {b}: {x}" for a, b, x in falta[:120]) + "\n")
    return R(f"{len(falta)} enlaces carrera-examen ausentes", len(falta), 1 if falta else 0)


@motor("a10_cursos_afiliacion", "Cursos recomendados y programas de afiliación", "alianzas", venta=True, desc="Toma las plataformas de cursos del catálogo y da la búsqueda de su programa de afiliados y un mensaje de contacto; solo si el programa existe se enlazará con aviso.")
def a10():
    cs = _cat().get("cursos", []); L = []
    for c in sorted(cs, key=lambda c: (not c.get("cert"), c.get("gratis") != "mixto", c["n"]))[:20]:
        L.append(f"- {c['n']} (área {c.get('area')}, {'con certificado' if c.get('cert') else 'sin certificado'}): https://www.google.com/search?q={bus(c['n'] + ' affiliate program')}")
    w("alianzas", "cursos_afiliacion.md", "Cursos y afiliación", f"Plataformas del catálogo: {len(cs)}. Primero las que dan certificado y tienen parte gratis.\n\n" + "\n".join(L) + f"\n\nMensaje: «Hola, somos {CFG['marca']}: recomendamos cursos a quien se prepara un examen oficial. ¿Tenéis programa de afiliados?» Si se incorpora, el enlace lleva el aviso «enlace de afiliado».\n")
    return R(f"{len(L)} plataformas para consultar su programa", len(L), 1 if L else 0)


MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
         "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12}


@motor("a11_calendario_inscripciones", "Calendario de convocatorias del catálogo", "social", venta=True, desc="Lee los meses citados en el periodo de cada examen del catálogo y arma el calendario de los próximos 3 meses con contenido y recordatorio para cada examen.")
def a11():
    por = defaultdict(list); sin = 0
    for e in _cat().get("examenes", []):
        t = (e.get("periodo_es", "") + " " + e.get("periodo_en", "")).lower(); ms = {n for k, n in MESES.items() if re.search(rf"\b{k}\b", t)}
        if not ms: sin += 1
        for m in ms: por[m].append(e)
    L = []
    for k in range(3):
        m = (HOY.month - 1 + k) % 12 + 1
        ex = sorted(por.get(m, []), key=lambda e: (-(PESO_CAT.get(e["cat"], 1) * PESO_PAIS.get(e["pais"], 1)), e["id"]))[:12]
        L.append(f"## Mes {m}\n" + "\n".join(f"- {e['nombre'][:60]} ({e['pais']}): {e.get('periodo_es', '')[:90]} → https://{dominio()}/examenes/{e['id']}.html" for e in ex) + "\n")
    w("social", "calendario_convocatorias.md", "Calendario de convocatorias", "\n".join(L) + f"\nExámenes sin mes citado en su periodo: {sin} (se dejan fuera para no inventar fechas).\n", "Las fechas exactas siempre salen de la fuente oficial de cada examen.")
    return R(f"calendario de 3 meses; {sum(len(v) for v in por.values())} apariciones de exámenes", sum(len(v) for v in por.values()), 1)


@motor("a12_telegram_semanal", "Resumen semanal para Telegram", "comunidad", venta=True, frec="semanal", desc="Redacta el aviso semanal con los resúmenes actualizados, las convocatorias nuevas y un tema al alza, en español sencillo y con el botón «No enviar».")
def a12():
    lim = (HOY - timedelta(days=7)).isoformat()
    act = [(j.get("actualizado", ""), _nombre(j), i) for i, j in _res().items() if j.get("actualizado", "") >= lim]; act.sort(reverse=True)
    cv = leer(RAIZ / "data" / "convocatorias.json", []) or []; ult = max((x.get("fecha", "") for x in cv), default=""); cn = Counter(x["tipo"] for x in cv if x.get("fecha", "") >= (date.fromisoformat(ult) - timedelta(days=7)).isoformat()) if ult else {}
    tx = f"📚 Esta semana en {CFG['marca']}\n\n" + (f"Resúmenes al día: {len(act)}. Los más recientes:\n" + "".join(f"• {n[:60]} → {utm(_url_res(i), 'telegram', 'semanal')}\n" for _, n, i in act[:4]) if act else "Sin resúmenes nuevos esta semana.\n") + (f"\nConvocatorias oficiales nuevas: {sum(cn.values())} ({', '.join(f'{k}: {v}' for k, v in cn.items())}).\n" if cn else "")
    w("comunidad", "telegram_semanal.md", "Aviso semanal de Telegram", tx + "\nBotón: «🚫 No enviar». Si nadie lo pulsa, sale a su hora.\n")
    return R(f"aviso semanal con {len(act)} resúmenes al día", len(act), 1)


@motor("a13_confianza_estadistica", "Aviso de muestra pequeña en los resúmenes", "legal", desc="Marca los resúmenes basados en menos de 3 exámenes oficiales y comprueba que su página avise de que la muestra es pequeña, para no prometer lo que los datos no sostienen.")
def a13():
    ps = {p.ruta: p for p in indexables()}; peq = []; sin_aviso = []
    for i, j in _res().items():
        n = len(j.get("convocatorias", []))
        if n < 3:
            peq.append((i, n)); p = ps.get(f"resumenes/{i}.html")
            if p and not re.search(r"(?i)muestra|pocos ex[aá]menes|sample|small|no garantiza|do not guarantee|no garantizan", p.texto): sin_aviso.append(i)
    w("legal", "muestra_pequena.md", "Muestra pequeña", f"Resúmenes con menos de 3 exámenes analizados: {len(peq)}; sin aviso de muestra pequeña: {len(sin_aviso)}\n\n" + "\n".join(f"- {i}" for i in sin_aviso[:60]) + "\n\nTexto sugerido: «Datos basados en N exámenes oficiales: la muestra es pequeña y las estadísticas son orientativas.»\n")
    return R(f"{len(sin_aviso)} resúmenes de muestra pequeña sin aviso (de {len(peq)})", len(sin_aviso), 1 if sin_aviso else 0)
