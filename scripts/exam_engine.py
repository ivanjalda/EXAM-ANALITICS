# -*- coding: utf-8 -*-
"""Study Analytic - motor principal (solo libreria estandar de Python).

Cada dia, en GitHub Actions:
 1. Revisa el catalogo (examenes, carreras, cursos) y avisa de datos incompletos.
 2. Comprueba que cada enlace oficial sigue funcionando.
 3. Motor estadistico: si hay examenes oficiales cargados en data/preguntas/,
    calcula que temas se repiten mas (enfoque Pareto: el 20 % de temas que da el 80 % de preguntas).
 4. Calendario: ordena las fechas oficiales confirmadas de data/fechas.json.
 5. Publicacion diaria: elige el contenido del dia y genera feed.xml (Pinterest lo publica solo).
 6. Genera sitemap.xml y avisa a Bing (IndexNow).
 7. Escribe data/status.json para el panel privado del propietario.
Nada se inventa: lo que no esta verificado se marca como tal.
"""
import concurrent.futures as cf
import datetime as dt
import glob
import hashlib
import html
import json
import os
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
AHORA = dt.datetime.now(dt.timezone.utc)
HOY = AHORA.strftime("%Y-%m-%d")
SIN_RED = bool(os.environ.get("SIN_RED"))
UA = "Mozilla/5.0 (compatible; StudyAnalyticBot/1.0)"


def leer(nombre, defecto):
    try:
        with open(os.path.join(DATA, nombre), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar(nombre, obj, carpeta=DATA):
    with open(os.path.join(carpeta, nombre), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def escribir(ruta, texto):
    with open(os.path.join(RAIZ, ruta), "w", encoding="utf-8") as f:
        f.write(texto)


CFG = leer("config.json", {})
CAT = leer("catalogo.json", {})
WEB = (CFG.get("web") or "").rstrip("/") + "/"
motores = []


def motor(nombre, nombre_en, estado, detalle, detalle_en, cifra=None):
    motores.append({"id": len(motores) + 1, "es": nombre, "en": nombre_en, "estado": estado,
                    "detalle": detalle, "detalle_en": detalle_en, "cifra": cifra, "hora": AHORA.strftime("%Y-%m-%d %H:%M UTC")})


# ------------------------------------------------------------------ 1. revisor del catalogo
def revisar():
    avisos = []
    ids = set()
    obligatorios = ["id", "pais", "cat", "nombre", "en", "org", "url", "periodo_es", "periodo_en"]
    cats = {c["id"] for c in CAT.get("categorias", [])}
    carreras = {c["id"] for c in CAT.get("carreras", [])}
    for e in CAT.get("examenes", []):
        for k in obligatorios:
            if not e.get(k):
                avisos.append("Examen %s: falta el campo %s" % (e.get("id", "?"), k))
        if e.get("id") in ids:
            avisos.append("Examen repetido: %s" % e["id"])
        ids.add(e.get("id"))
        if e.get("cat") not in cats:
            avisos.append("Examen %s: categoria desconocida" % e.get("id"))
        for c in e.get("carreras", []):
            if c not in carreras:
                avisos.append("Examen %s: carrera desconocida %s" % (e.get("id"), c))
        if not str(e.get("url", "")).startswith("https://"):
            avisos.append("Examen %s: el enlace oficial no es seguro (https)" % e.get("id"))
    for c in CAT.get("cursos", []):
        if not str(c.get("url", "")).startswith("https://"):
            avisos.append("Curso %s: enlace no seguro" % c.get("n"))
    return avisos


# ------------------------------------------------------------------ 2. verificador de enlaces
def probar(url):
    for metodo in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=metodo, headers={"User-Agent": UA, "Accept-Language": "es,en"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status < 400:
                    return True, r.status
        except urllib.error.HTTPError as ex:
            if ex.code in (401, 403, 405, 429) and metodo == "GET":
                return True, ex.code  # la web existe pero no deja entrar a robots
        except Exception:
            pass
    return False, 0


def verificar_enlaces():
    previo = leer("enlaces.json", {})
    urls = set()
    for e in CAT.get("examenes", []):
        urls |= {e.get(k) for k in ("url", "inscripcion", "practica", "info", "convocatoria") if e.get(k)}
    urls |= {c["url"] for c in CAT.get("cursos", []) + CAT.get("universidades", []) if c.get("url")}
    urls = sorted(urls)
    if SIN_RED:
        return previo, None
    out = {}
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        for url, (ok, code) in zip(urls, ex.map(probar, urls)):
            antes = previo.get(url, {})
            out[url] = {"ok": ok, "codigo": code, "revisado": HOY,
                        "ultimo_ok": HOY if ok else antes.get("ultimo_ok")}
    guardar("enlaces.json", out)
    return out, sum(1 for v in out.values() if not v["ok"])


# ------------------------------------------------------------------ 3. motor estadistico (Pareto)
def estadisticas():
    """data/preguntas/<examen>.json:
    {"examen": "mir", "fuente": "url oficial", "convocatorias": [{"anio": 2025, "preguntas": [{"n": 1, "tema": "...", "subtema": "..."}]}]}"""
    salida = {}
    for ruta in sorted(glob.glob(os.path.join(DATA, "preguntas", "*.json"))):
        try:
            with open(ruta, encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            continue
        convs = sorted(d.get("convocatorias", []), key=lambda c: c.get("anio", 0))
        if not convs:
            continue
        anios = [c["anio"] for c in convs]
        recientes = set(anios[-3:])
        total, rec_total = 0, 0
        temas = {}
        for c in convs:
            for p in c.get("preguntas", []):
                t = (p.get("tema") or "").strip()
                if not t:
                    continue
                total += 1
                x = temas.setdefault(t, {"tema": t, "n": 0, "rec": 0, "anios": set(), "sub": {}})
                x["n"] += 1
                x["anios"].add(c["anio"])
                if c["anio"] in recientes:
                    x["rec"] += 1
                    rec_total += 1
                s = (p.get("subtema") or "").strip()
                if s:
                    x["sub"][s] = x["sub"].get(s, 0) + 1
        if not total:
            continue
        lista = []
        for x in temas.values():
            peso = x["n"] / float(total)
            peso_rec = x["rec"] / float(rec_total) if rec_total else 0
            constancia = len(x["anios"]) / float(len(anios))
            puntuacion = 0.5 * peso_rec + 0.3 * peso + 0.2 * constancia * peso
            lista.append({"tema": x["tema"], "preguntas": x["n"], "porcentaje": round(peso * 100, 2),
                          "porcentaje_recientes": round(peso_rec * 100, 2), "aparece_en": len(x["anios"]),
                          "tendencia": "sube" if peso_rec > peso * 1.15 else ("baja" if peso_rec < peso * 0.85 else "estable"),
                          "puntuacion": puntuacion,
                          "subtemas": sorted(({"s": k, "n": v} for k, v in x["sub"].items()), key=lambda y: -y["n"])[:5]})
        lista.sort(key=lambda y: -y["puntuacion"])
        acum, pareto = 0.0, 0
        for i, x in enumerate(lista):
            acum += x["porcentaje"]
            x["acumulado"] = round(acum, 2)
            x["rango"] = i + 1
            del x["puntuacion"]
            if acum < 80:
                pareto = i + 1
        salida[d.get("id") or d.get("examen") or os.path.basename(ruta)[:-5]] = {
            "nombre": d.get("nombre", ""), "examen": d.get("examen", ""),
            "fuente": d.get("fuente", ""), "convocatorias": anios, "preguntas": total,
            "temas": len(lista), "pareto_temas": min(pareto + 1, len(lista)), "ranking": lista}
    guardar("frecuencias.json", {"actualizado": HOY, "examenes": salida})
    return salida


# ------------------------------------------------------------------ 4. calendario oficial
def calendario():
    """data/fechas.json: [{"examen": "mir", "tipo": "examen|inscripcion|notas", "fecha": "AAAA-MM-DD", "fuente": "url oficial"}]
    Solo se publican fechas con fuente oficial."""
    fechas = leer("fechas.json", [])
    validas = []
    for f in fechas:
        try:
            d = dt.date.fromisoformat(f["fecha"])
        except Exception:
            continue
        if not str(f.get("fuente", "")).startswith("http"):
            continue
        dias = (d - AHORA.date()).days
        if dias >= -7:
            validas.append(dict(f, dias=dias))
    validas.sort(key=lambda x: x["fecha"])
    guardar("proximas.json", {"actualizado": HOY, "fechas": validas})
    return validas


# ------------------------------------------------------------------ 5. publicacion diaria
def publicacion_del_dia():
    examenes, cursos, carreras = CAT.get("examenes", []), CAT.get("cursos", []), CAT.get("carreras", [])
    semilla = int(hashlib.sha256(HOY.encode()).hexdigest(), 16)
    e = examenes[semilla % len(examenes)] if examenes else None
    c = cursos[(semilla // 7) % len(cursos)] if cursos else None
    k = carreras[(semilla // 13) % len(carreras)] if carreras else None
    pub = {"fecha": HOY, "examen": e, "curso": c, "carrera": k}
    hist = leer("publicaciones.json", [])
    hist = [h for h in hist if h.get("fecha") != HOY]
    hist.insert(0, pub)
    hist = hist[:60]
    guardar("publicaciones.json", hist)
    guardar("publicacion.json", pub)
    feed(hist)
    return pub


def item_rss(titulo, texto, enlace, imagen, fecha, guid):
    pub = dt.datetime.fromisoformat(fecha + "T07:00:00+00:00").strftime("%a, %d %b %Y %H:%M:%S +0000")
    return ("<item><title>%s</title><link>%s</link><guid isPermaLink=\"false\">%s</guid><pubDate>%s</pubDate>"
            "<description>%s</description><enclosure url=\"%s\" type=\"image/png\" length=\"0\"/></item>") % (
        html.escape(titulo), html.escape(enlace), guid, pub, html.escape(texto), html.escape(imagen))


def feed(hist):
    items, vistos = [], set()

    def poner(titulo, *resto):
        # el mismo titulo no se repite en el canal (Google y los lectores lo ven como contenido duplicado)
        if titulo not in vistos:
            vistos.add(titulo)
            items.append(item_rss(titulo, *resto))
    for h in hist[:30]:
        e, c, k = h.get("examen"), h.get("curso"), h.get("carrera")
        if e:
            poner("Examen oficial del día: %s" % e["nombre"],
                                  "%s · %s · %s. Fechas, requisitos y temas más preguntados en Study Analytic." % (e["org"], e["periodo_es"], e.get("formato_es", "")),
                                  WEB + "#/examen/" + e["id"], WEB + "img/pin-%s.png" % e["cat"], h["fecha"], "ex-%s-%s" % (h["fecha"], e["id"]))
        if c:
            poner("Curso para tu currículum: %s" % c["n"],
                                  "%s %s" % (c["es"], "Gratis." if c["gratis"] == "si" else ""),
                                  WEB + "#/cursos", WEB + "img/pin-cursos.png", h["fecha"], "cu-%s" % h["fecha"])
        if k:
            poner("Cómo llegar a ser: %s" % k["es"], k["ruta_es"],
                                  WEB + "#/carreras", WEB + "img/pin-carreras.png", h["fecha"], "ca-%s" % h["fecha"])
    for g in leer("guias.json", [])[:15]:
        poner(g["titulo"], g["resumen"], WEB + g["url"], WEB + "img/pin-%s.png" % g.get("pin", "cursos"),
                              g["fecha"], "gu-%s" % g["id"])
    rss = ("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<rss version=\"2.0\"><channel><title>Study Analytic</title>"
           "<link>%s</link><description>Exámenes oficiales de España y EE. UU., carreras y cursos para llenar tu currículum.</description>"
           "<language>es</language>%s</channel></rss>\n") % (html.escape(WEB), "".join(items))
    escribir("feed.xml", rss)


# ------------------------------------------------------------------ 6. Google y Bing
PAGINAS = ["", "legal.html"] + [x for x in leer("paginas.json", []) if isinstance(x, str)] + sorted(
    os.path.relpath(f, RAIZ).replace(os.sep, "/") for c in ("us", "es-us") for f in glob.glob(os.path.join(RAIZ, c, "*.html")))


def sitemap():
    urls = "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (html.escape(WEB + p), HOY) for p in PAGINAS)
    escribir("sitemap.xml", "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">%s</urlset>\n" % urls)


def indexnow():
    clave_archivo = glob.glob(os.path.join(RAIZ, "indexnow-*.txt"))
    if SIN_RED or not clave_archivo or not WEB.startswith("https://"):
        return None
    clave = open(clave_archivo[0], encoding="utf-8").read().strip()
    host = WEB.split("/")[2]
    cuerpo = json.dumps({"host": host, "key": clave, "keyLocation": WEB + os.path.basename(clave_archivo[0]),
                         "urlList": [WEB + p for p in PAGINAS] + [WEB + "feed.xml"]}).encode()
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=cuerpo,
                                     headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as ex:
        return ex.code
    except Exception:
        return 0


# ------------------------------------------------------------------ principal
def main():
    avisos = revisar()
    motor("Revisor de calidad", "Quality checker", "ok" if not avisos else "aviso",
          "Catálogo sin errores" if not avisos else "%d avisos en el catálogo" % len(avisos),
          "Catalog clean" if not avisos else "%d catalog warnings" % len(avisos), len(avisos))

    ex = CAT.get("examenes", [])
    es = sum(1 for e in ex if e["pais"] == "ES")
    motor("Catálogo de exámenes oficiales", "Official exam catalog", "ok",
          "%d exámenes de %d países (%d España, %d EE. UU.)" % (len(ex), len({e["pais"] for e in ex}), es, sum(1 for e in ex if e["pais"] == "US")),
          "%d exams from %d countries (%d Spain, %d USA)" % (len(ex), len({e["pais"] for e in ex}), es, sum(1 for e in ex if e["pais"] == "US")), len(ex))

    enl, rotos = verificar_enlaces()
    if rotos is None:
        motor("Verificador de enlaces oficiales", "Official link checker", "espera", "Sin conexión en esta pasada", "Offline this run", None)
    else:
        motor("Verificador de enlaces oficiales", "Official link checker", "ok" if rotos == 0 else "aviso",
              "%d enlaces comprobados, %d sin respuesta" % (len(enl), rotos),
              "%d links checked, %d not responding" % (len(enl), rotos), len(enl) - rotos)
        avisos += ["Enlace sin respuesta: %s" % u for u, v in enl.items() if not v["ok"]]

    st = estadisticas()
    if st:
        motor("Motor estadístico de preguntas", "Question statistics engine", "ok",
              "%d exámenes analizados, %d preguntas" % (len(st), sum(v["preguntas"] for v in st.values())),
              "%d exams analysed, %d questions" % (len(st), sum(v["preguntas"] for v in st.values())), len(st))
    else:
        motor("Motor estadístico de preguntas", "Question statistics engine", "espera",
              "Listo; esperando cuadernillos oficiales en data/preguntas", "Ready; waiting for official papers in data/preguntas", 0)

    cal = calendario()
    motor("Calendario oficial", "Official calendar", "ok" if cal else "espera",
          "%d fechas oficiales confirmadas" % len(cal) if cal else "Mostrando periodos habituales; sin fechas nuevas publicadas",
          "%d confirmed official dates" % len(cal) if cal else "Showing usual periods; no new dates published", len(cal))

    pub = publicacion_del_dia()
    motor("Publicación diaria (Pinterest y Telegram)", "Daily publishing (Pinterest & Telegram)", "ok",
          "Hoy: %s" % (pub["examen"]["nombre"] if pub.get("examen") else "-"),
          "Today: %s" % (pub["examen"]["en"] if pub.get("examen") else "-"), len(leer("publicaciones.json", [])))

    sitemap()
    ix = indexnow()
    motor("Google y Bing (sitemap e IndexNow)", "Google & Bing (sitemap & IndexNow)",
          "ok" if ix in (200, 202) else ("espera" if ix is None else "aviso"),
          "Sitemap actualizado" + ("; Bing avisado" if ix in (200, 202) else ""),
          "Sitemap updated" + ("; Bing notified" if ix in (200, 202) else ""), ix)

    estado_tg = leer("telegram_estado.json", {})
    motor("Avisos por Telegram (Premium)", "Telegram alerts (Premium)",
          "ok" if estado_tg.get("ultimo_envio") else "espera",
          "Último envío: %s" % estado_tg["ultimo_envio"] if estado_tg.get("ultimo_envio") else "Se activa al conectar el canal de Telegram",
          "Last sent: %s" % estado_tg["ultimo_envio"] if estado_tg.get("ultimo_envio") else "Starts once the Telegram channel is connected", None)

    status = {"actualizado": AHORA.strftime("%Y-%m-%d %H:%M UTC"), "motores": motores, "avisos": avisos[:50],
              "contenido": {"examenes": len(ex), "carreras": len(CAT.get("carreras", [])), "cursos": len(CAT.get("cursos", [])),
                            "cursos_gratis": sum(1 for c in CAT.get("cursos", []) if c["gratis"] == "si"),
                            "categorias": len(CAT.get("categorias", [])), "universidades": len(CAT.get("universidades", []))}}
    previo = leer("status.json", {})
    otros = [m for m in previo.get("motores", []) if m.get("es") in ("Motor de mejora diaria", "Motor de mantenimiento", "Motor resumidor con IA")]
    for m in otros:
        m["id"] = len(status["motores"]) + 1
        status["motores"].append(m)
    guardar("status.json", status)
    print("Motor terminado: %d motores, %d avisos" % (len(motores), len(avisos)))
    for m in motores:
        print(" - [%s] %s: %s" % (m["estado"], m["es"], m["detalle"]))


if __name__ == "__main__":
    main()
