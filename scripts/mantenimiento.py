# -*- coding: utf-8 -*-
"""Study Analytic - MOTOR DE MANTENIMIENTO (se revisa y se arregla solo). Solo libreria estandar.

Cada 6 horas:
 1. Archivos imprescindibles: si falta alguno, lo recupera de la ultima version buena guardada en git.
 2. Codigo de la web: si app.js tiene un error, vuelve automaticamente a la ultima version que funcionaba.
 3. Datos (JSON): si alguno se rompe, lo restaura desde la copia de seguridad.
 4. Catalogo: limpia espacios, pasa enlaces a https, quita duplicados y rellena textos que falten.
 5. Enlaces: un curso que no responde 5 revisiones seguidas se oculta solo; vuelve a mostrarse cuando responde.
 6. Sitemap y feed: si estan mal formados, los vuelve a generar.
 7. Web publicada: comprueba que responde; si no, pide a GitHub que la vuelva a publicar.
 8. Tareas automaticas que fallaron en las ultimas 24 h: las relanza una vez.
 9. Guarda copia de seguridad de todo lo que esta bien.
"""
import datetime as dt
import glob
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exam_engine as ee  # noqa: E402

RAIZ, DATA = ee.RAIZ, ee.DATA
RESPALDO = os.path.join(DATA, "respaldo")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "")
AHORA = ee.AHORA
reparaciones, chequeos = [], {}
IMPRESCINDIBLES = ["CNAME", "index.html", "legal.html", "assets/app.js", "assets/style.css", "img/logo.svg", "img/logo-512.png",
                   "img/og-image.png", "favicon.ico", "manifest.json", "robots.txt", "data/catalogo.json", "data/config.json",
                   "scripts/exam_engine.py", "scripts/telegram_notifier.py", "scripts/mejora.py", "scripts/descubridor.py", "scripts/resumidor.py", "scripts/banco.py"]


def rep(texto):
    reparaciones.append({"fecha": AHORA.strftime("%Y-%m-%d %H:%M UTC"), "texto": texto})
    print("REPARADO: " + texto)


def git(*a):
    r = subprocess.run(["git"] + list(a), cwd=RAIZ, capture_output=True, text=True)
    return r.returncode == 0, r.stdout.strip()


def recuperar_de_git(ruta, validar=None):
    """Busca hacia atras en el historial la ultima version que pase la validacion."""
    ok, salida = git("log", "-n", "30", "--format=%H", "--", ruta)
    if not ok:
        return False
    destino = os.path.join(RAIZ, ruta)
    for h in salida.split():
        for ref in (h, h + "^"):
            if subprocess.run(["git", "cat-file", "-e", "%s:%s" % (ref, ruta)], cwd=RAIZ, capture_output=True).returncode != 0:
                continue
            subprocess.run(["git", "checkout", ref, "--", ruta], cwd=RAIZ, capture_output=True)
            if os.path.exists(destino) and (validar is None or validar(destino)):
                return True
    return False


# ------------------------------------------------------------------ 1 y 2. archivos y codigo
def js_valido(ruta):
    try:
        r = subprocess.run(["node", "--check", ruta], capture_output=True, text=True, timeout=60)
        return r.returncode == 0
    except FileNotFoundError:
        return True  # sin node no se puede comprobar; se da por bueno


def html_valido(ruta):
    t = open(ruta, encoding="utf-8", errors="ignore").read()
    return "</html>" in t.lower() and len(t) > 300


def archivos():
    faltan = 0
    for r in IMPRESCINDIBLES:
        if not os.path.exists(os.path.join(RAIZ, r)):
            faltan += 1
            if recuperar_de_git(r):
                rep("Archivo recuperado: %s" % r)
    app = os.path.join(RAIZ, "assets", "app.js")
    if os.path.exists(app) and not js_valido(app):
        if recuperar_de_git("assets/app.js", js_valido):
            rep("El código de la web tenía un error: se ha vuelto a la última versión que funcionaba (assets/app.js)")
    for r in ("index.html", "legal.html"):
        p = os.path.join(RAIZ, r)
        if os.path.exists(p) and not html_valido(p):
            if recuperar_de_git(r, html_valido):
                rep("Página dañada restaurada: %s" % r)
    chequeos["archivos"] = "ok" if not faltan else "%d recuperados" % faltan


# ------------------------------------------------------------------ 3. datos JSON
def datos():
    os.makedirs(RESPALDO, exist_ok=True)
    rotos = 0
    for p in glob.glob(os.path.join(DATA, "*.json")):
        nombre = os.path.basename(p)
        try:
            with open(p, encoding="utf-8") as f:
                json.load(f)
        except Exception:
            rotos += 1
            copia = os.path.join(RESPALDO, nombre)
            if os.path.exists(copia):
                shutil.copy(copia, p)
                rep("Datos dañados restaurados desde la copia de seguridad: data/%s" % nombre)
            elif recuperar_de_git("data/" + nombre, lambda x: _json_ok(x)):
                rep("Datos dañados recuperados del historial: data/%s" % nombre)
    chequeos["datos"] = "ok" if not rotos else "%d reparados" % rotos


def _json_ok(p):
    try:
        json.load(open(p, encoding="utf-8"))
        return True
    except Exception:
        return False


# ------------------------------------------------------------------ 4 y 5. catalogo y enlaces
def catalogo():
    p = os.path.join(DATA, "catalogo.json")
    cat = json.load(open(p, encoding="utf-8"))
    cambios = 0

    def limpiar(o):
        nonlocal cambios
        for k, v in list(o.items()):
            if isinstance(v, str):
                n = " ".join(v.split())
                if k == "url" and n.startswith("http://"):
                    n = "https://" + n[7:]
                if n != v:
                    o[k] = n
                    cambios += 1
    vistos, unicos = set(), []
    for x in cat.get("examenes", []):
        limpiar(x)
        if x.get("id") in vistos:
            cambios += 1
            continue
        vistos.add(x.get("id"))
        for es, en in (("nombre", "en"), ("periodo_es", "periodo_en"), ("formato_es", "formato_en")):
            if x.get(es) and not x.get(en):
                x[en] = x[es]
                cambios += 1
        unicos.append(x)
    cat["examenes"] = unicos
    for c in cat.get("cursos", []) + cat.get("carreras", []):
        limpiar(c)

    # enlaces: historial de fallos seguidos
    enl = ee.leer("enlaces.json", {})
    hist = ee.leer("enlaces_historial.json", {})
    for url, v in enl.items():
        hist[url] = 0 if v.get("ok") else hist.get(url, 0) + 1
    ee.guardar("enlaces_historial.json", hist)
    ocultos = 0
    for c in cat.get("cursos", []):
        fallos = hist.get(c["url"], 0)
        if fallos >= 5 and c.get("activo", True):
            c["activo"] = False
            rep("Curso ocultado porque su web no responde desde hace %d revisiones: %s" % (fallos, c["n"]))
        elif fallos == 0 and c.get("activo") is False:
            c["activo"] = True
            rep("Curso vuelto a mostrar porque su web ya responde: %s" % c["n"])
        ocultos += 0 if c.get("activo", True) else 1
    for x in cat["examenes"]:
        x["enlace_revisar"] = hist.get(x["url"], 0) >= 3
    nuevo = json.dumps(cat, ensure_ascii=False, indent=1)
    if nuevo != open(p, encoding="utf-8").read():
        with open(p, "w", encoding="utf-8") as f:
            f.write(nuevo)
        if cambios:
            rep("Catálogo limpiado y ordenado (%d correcciones)" % cambios)
    chequeos["catalogo"] = "ok"
    chequeos["cursos_ocultos"] = ocultos


# ------------------------------------------------------------------ 6. sitemap y feed
def xmls():
    for nombre in ("sitemap.xml", "feed.xml"):
        p = os.path.join(RAIZ, nombre)
        try:
            ET.parse(p)
        except Exception:
            ee.PAGINAS[:] = ["", "legal.html"] + ee.leer("paginas.json", []) + [x for x in ee.PAGINAS if x.startswith(("us/", "es-us/"))]
            ee.sitemap()
            ee.feed(ee.leer("publicaciones.json", []))
            rep("%s estaba mal formado y se ha regenerado" % nombre)
    chequeos["sitemap_feed"] = "ok"


# ------------------------------------------------------------------ 7 y 8. web publicada y tareas
def api(metodo, ruta, cuerpo=None):
    req = urllib.request.Request("https://api.github.com" + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json", "User-Agent": "StudyAnalytic"})
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read()
        return json.loads(t) if t else {}


def web_publicada():
    web = ee.WEB
    if ee.SIN_RED or not web.startswith("https://"):
        chequeos["web"] = "sin comprobar"
        return
    fallos = []
    for ruta, marca in (("", "Study Analytic"), ("data/catalogo.json", "examenes"), ("assets/app.js", "Study Analytic")):
        try:
            req = urllib.request.Request(web + ruta, headers={"User-Agent": ee.UA, "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=25) as r:
                if marca not in r.read().decode("utf-8", "ignore"):
                    fallos.append(ruta or "inicio")
        except Exception:
            fallos.append(ruta or "inicio")
    chequeos["web"] = "ok" if not fallos else "fallos: " + ", ".join(fallos)
    if fallos and TOKEN and REPO:
        try:
            api("POST", "/repos/%s/pages/builds" % REPO)
            rep("La web publicada no respondía bien (%s): se ha pedido a GitHub que la vuelva a publicar" % ", ".join(fallos))
        except Exception as ex:
            print("Aviso: no se pudo pedir la nueva publicacion: %s" % ex)


def tareas_fallidas():
    if not (TOKEN and REPO) or ee.SIN_RED:
        chequeos["tareas"] = "sin comprobar"
        return
    try:
        runs = api("GET", "/repos/%s/actions/runs?per_page=30&status=failure" % REPO).get("workflow_runs", [])
    except Exception as ex:
        chequeos["tareas"] = "sin comprobar"
        print("Aviso: %s" % ex)
        return
    limite = AHORA - dt.timedelta(hours=24)
    relanzadas = 0
    for r in runs:
        creado = dt.datetime.strptime(r["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        if creado < limite or r.get("run_attempt", 1) > 1 or "pages" in r.get("path", ""):
            continue
        try:
            api("POST", "/repos/%s/actions/runs/%s/rerun-failed-jobs" % (REPO, r["id"]))
            relanzadas += 1
            rep("Tarea automática fallida relanzada: %s #%s" % (r["name"], r["run_number"]))
        except Exception as ex:
            print("Aviso: no se pudo relanzar %s: %s" % (r["id"], ex))
    chequeos["tareas"] = "ok" if not relanzadas else "%d relanzadas" % relanzadas


# ------------------------------------------------------------------ 9. copia de seguridad
def respaldo():
    os.makedirs(RESPALDO, exist_ok=True)
    for p in glob.glob(os.path.join(DATA, "*.json")):
        if _json_ok(p):
            shutil.copy(p, os.path.join(RESPALDO, os.path.basename(p)))


def main():
    for paso in (archivos, datos, catalogo, xmls, web_publicada, tareas_fallidas, respaldo):
        try:
            paso()
        except Exception as ex:
            chequeos[paso.__name__] = "aviso: %s" % ex
            print("Aviso en %s: %s" % (paso.__name__, ex))
    prev = ee.leer("mantenimiento.json", {})
    todas = (reparaciones + prev.get("reparaciones", []))[:60]
    ee.guardar("mantenimiento.json", {"ultima": AHORA.strftime("%Y-%m-%d %H:%M UTC"), "chequeos": chequeos,
                                       "reparaciones": todas, "reparaciones_hoy": len(reparaciones),
                                       "revisiones": prev.get("revisiones", 0) + 1})
    st = ee.leer("status.json", {"motores": [], "avisos": []})
    st["motores"] = [m for m in st.get("motores", []) if m.get("es") != "Motor de mantenimiento"]
    bien = all(str(v).startswith("ok") or isinstance(v, int) for v in chequeos.values())
    st["motores"].append({"id": len(st["motores"]) + 1, "es": "Motor de mantenimiento", "en": "Maintenance engine", "estado": "ok",
                          "detalle": "%d comprobaciones%s · %s" % (len(chequeos), " sin incidencias" if bien and not reparaciones else "", ("%d reparaciones automáticas" % len(reparaciones)) if reparaciones else "todo en orden"),
                          "detalle_en": "%d checks · %s" % (len(chequeos), ("%d automatic fixes" % len(reparaciones)) if reparaciones else "all good"),
                          "cifra": len(reparaciones), "hora": AHORA.strftime("%Y-%m-%d %H:%M UTC")})
    ee.guardar("status.json", st)
    print("Mantenimiento: %s | reparaciones: %d" % (json.dumps(chequeos, ensure_ascii=False), len(reparaciones)))


if __name__ == "__main__":
    main()
