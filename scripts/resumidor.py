#!/usr/bin/env python3
"""Motor resumidor de Study Analytic (se ejecuta solo cada día en GitHub Actions).

1. Busca exámenes oficiales nuevos (PDF) en las páginas de data/fuentes_examenes.json.
2. Los convierte a texto (pdftotext y, si es un escaneo, OCR con tesseract).
3. Si hay clave GEMINI_API_KEY (gratis), la IA vuelve a analizar la asignatura con TODOS sus
   exámenes y actualiza el resumen: temas que más caen en %, claves, trampas, técnica y plan.
4. Reconstruye data/resumenes/index.json y data/preguntas/<id>.json para el motor estadístico.
Nunca se publican los PDF: solo el análisis propio.
"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
RES = os.path.join(DATA, "resumenes")
CACHE = os.path.join(RAIZ, ".cache_examenes")  # no se publica (en .gitignore)
UA = "Mozilla/5.0 (compatible; StudyAnalyticBot/1.0; +https://studyanalytic.com/)"
HOY = dt.date.today().isoformat()
MAX_PDF_POR_PASADA = 20
LIMITE_SEGUNDOS = 8 * 60  # tiempo máximo de descargas por pasada (el resto, mañana)
import time
INICIO = time.time()


def leer(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def bajar(url, binario=False, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        datos = r.read()
    return datos if binario else datos.decode("utf-8", "ignore")


# ------------------------------------------------------------ 1. buscar exámenes nuevos
PAGINAS_CACHE = {}


def enlaces_de(pagina):
    if pagina not in PAGINAS_CACHE:
        html = bajar(pagina)
        PAGINAS_CACHE[pagina] = [urllib.parse.urljoin(pagina, m.group(1).replace("&amp;", "&"))
                                 for m in re.finditer(r'href=["\']([^"\'#]+)["\']', html, re.I)]
    return PAGINAS_CACHE[pagina]


def buscar_pdfs(fuente):
    """fuente: {"pagina": url, "seguir": regex de subpáginas (opcional), "filtro": regex del documento}"""
    try:
        paginas = [fuente["pagina"]]
        if fuente.get("seguir"):
            paginas += sorted({u for u in enlaces_de(fuente["pagina"]) if re.search(fuente["seguir"], u, re.I)})
        docs = set()
        for pg in paginas:
            try:
                for u in enlaces_de(pg):
                    if re.search(fuente.get("filtro", r"\.pdf"), u, re.I):
                        docs.add(u)
            except Exception:
                continue
        return sorted(docs), ""
    except Exception as e:
        return [], str(e)[:120]


def a_texto(pdf):
    txt = pdf[:-4] + ".txt"
    if os.path.exists(txt):
        return open(txt, encoding="utf-8", errors="ignore").read()
    texto = ""
    try:
        texto = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, timeout=120).stdout
    except Exception:
        pass
    if len(texto.strip()) < 200:  # escaneado: OCR
        base = pdf[:-4] + "_p"
        try:
            subprocess.run(["pdftoppm", "-r", "150", "-l", "6", "-png", pdf, base], timeout=120, check=False)
            partes = []
            for img in sorted(glob.glob(base + "*.png")):
                r = subprocess.run(["tesseract", img, "-", "-l", "spa+eng"], capture_output=True, text=True, timeout=90)
                partes.append(r.stdout)
                os.remove(img)
            texto = "\n".join(partes)
        except Exception:
            pass
    with open(txt, "w", encoding="utf-8") as f:
        f.write(texto)
    return texto


def recoger():
    fuentes = leer(os.path.join(DATA, "fuentes_examenes.json"), [])
    vistos = set(leer(os.path.join(DATA, "resumidor_vistos.json"), []))
    nuevos, errores, bajados = {}, [], 0
    for fu in fuentes:
        if time.time() - INICIO > LIMITE_SEGUNDOS:
            break
        carpeta = os.path.join(CACHE, fu["id"])
        os.makedirs(carpeta, exist_ok=True)
        pdfs, err = buscar_pdfs(fu)
        if err:
            errores.append({"id": fu["id"], "error": err})
            continue
        for u in pdfs:
            nombre = re.sub(r"[^A-Za-z0-9._-]", "_", urllib.parse.unquote(u.rstrip("/").split("/")[-1].split("?")[0]))[-110:]
            if not nombre.lower().endswith(".pdf"):
                nombre += ".pdf"
            ruta = os.path.join(carpeta, nombre)
            if os.path.exists(ruta) or bajados >= MAX_PDF_POR_PASADA or time.time() - INICIO > LIMITE_SEGUNDOS:
                continue
            try:
                datos = bajar(u, binario=True, timeout=60)
                if not datos.startswith(b"%PDF"):
                    continue
                with open(ruta, "wb") as f:
                    f.write(datos)
                a_texto(ruta)
                bajados += 1
                if u not in vistos:
                    nuevos.setdefault(fu["id"], []).append(nombre)
                    vistos.add(u)
            except Exception as e:
                errores.append({"id": fu["id"], "url": u, "error": str(e)[:120]})
    guardar(os.path.join(DATA, "resumidor_vistos.json"), sorted(vistos))
    return fuentes, nuevos, errores, bajados


# ------------------------------------------------------------ 2. IA (Gemini, gratis)
PROMPT = """Eres un profesor experto. Te paso el texto de TODOS los exámenes oficiales de "{asig}" ({prueba}).
Clasifica CADA pregunta por tema y devuelve SOLO un JSON válido con este esquema (en español y la traducción al inglés donde se pide):
{esquema}
Reglas: porcentaje = round(100 * exámenes en los que aparece el tema / nº de exámenes). No inventes nada. Ejemplos parafraseados (máx 20 palabras), nunca copiados.
Resumen anterior (mejóralo, no lo empeores): {anterior}
EXÁMENES:
{textos}"""

ESQUEMA = ('{"estructura_es":"","estructura_en":"","convocatorias":["2024 Junio"],"temas":[{"tema_es":"","tema_en":"",'
           '"convocatorias_con_tema":0,"porcentaje":0,"preguntas":0,"ultima":"","tendencia":"sube|estable|baja","ejemplos_es":[""]}],'
           '"preguntas":[{"anio":2024,"conv":"Junio","n":1,"tema":""}],"claves_es":[""],"claves_en":[""],"trampas_es":[""],'
           '"tecnica_es":[""],"plan_es":[{"dias":"Días 1-3","tarea":""}],"dificultad":3,"previsibilidad":3,"nota_es":""}')


# Modelos de Gemini en orden (Google retira modelos para cuentas nuevas: 404). GEMINI_MODELS (separados por comas) los cambia.
MODELOS_GEMINI = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"]


def gemini(prompt, clave):
    cuerpo = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                         "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}}).encode()
    ultimo = None
    for modelo in list(dict.fromkeys([m.strip() for m in [os.environ.get("GEMINI_MODEL", "")] + os.environ.get("GEMINI_MODELS", "").split(",") if m.strip()]
                         + MODELOS_GEMINI)):
        url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (modelo, clave)
        req = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=150) as r:
                d = json.loads(r.read().decode())
        except urllib.error.HTTPError as ex:
            if ex.code in (400, 403, 404, 429, 500, 503):
                ultimo = ex
                continue  # modelo retirado, sin cuota u ocupado: el siguiente
            raise
        return json.loads(d["candidates"][0]["content"]["parts"][0]["text"])
    raise ultimo or RuntimeError("Gemini sin modelos")


def resumir_con_ia(fuentes, nuevos):
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    hechos, fallos = [], []
    if not clave:
        return hechos, fallos, False
    for fu in fuentes:
        if len(hechos) + len(fallos) >= 4 or time.time() - INICIO > 12 * 60:
            break  # el resto en la siguiente pasada
        destino = os.path.join(RES, fu["id"] + ".json")
        if fu["id"] not in nuevos and os.path.exists(destino):
            continue
        textos = []
        for t in sorted(glob.glob(os.path.join(CACHE, fu["id"], "*.txt"))):
            textos.append("=== " + os.path.basename(t)[:-4] + " ===\n" + open(t, encoding="utf-8", errors="ignore").read()[:15000])
        if not textos:
            continue
        anterior = leer(destino, {})
        try:
            r = gemini(PROMPT.format(asig=fu["asignatura_es"], prueba=fu.get("prueba_es", ""), esquema=ESQUEMA,
                                     anterior=json.dumps({k: anterior.get(k) for k in ("claves_es", "trampas_es", "tecnica_es")}, ensure_ascii=False)[:6000],
                                     textos="\n\n".join(textos)[:700000]), clave)
            if not r.get("temas"):
                raise ValueError("respuesta sin temas")
            base = {k: fu.get(k, anterior.get(k)) for k in ("id", "examen", "institucion", "prueba_es", "prueba_en",
                                                              "asignatura_es", "asignatura_en", "fase", "fuente")}
            base["id"] = fu["id"]
            base.update(r)
            base["temas"].sort(key=lambda x: -x.get("porcentaje", 0))
            base["generado"] = "ia"
            base["actualizado"] = HOY
            guardar(destino, base)
            hechos.append(fu["id"])
        except Exception as e:
            fallos.append({"id": fu["id"], "error": str(e)[:150]})
    return hechos, fallos, True


# ------------------------------------------------------------ 3. índice + motor estadístico
def indexar():
    asigs = []
    for ruta in sorted(glob.glob(os.path.join(RES, "*.json"))):
        nombre = os.path.basename(ruta)
        if nombre in ("index.json",) or "estructura" in nombre:
            continue
        d = leer(ruta, None)
        if not d or not d.get("temas"):
            continue
        convs = d.get("convocatorias", [])
        anios = sorted({int(re.findall(r"\d{4}", c)[0]) for c in convs if re.findall(r"\d{4}", c)})
        banco = d.get("generado") == "motor-banco"
        asigs.append({"id": d["id"], "examen": d.get("examen", ""), "institucion": d.get("institucion", ""),
                      "pais": d.get("pais") or "ES", "tipo": d.get("tipo", ""),
                      "fase": d.get("fase", "especifica"), "asignatura_es": d.get("asignatura_es", ""),
                      "asignatura_en": d.get("asignatura_en", ""), "n_conv": len(convs),
                      "rango": "%s–%s" % (anios[0], anios[-1]) if anios else "",
                      "dificultad": d.get("dificultad", 3), "previsibilidad": d.get("previsibilidad", 3),
                      "top": [dict({"es": t.get("tema_es", ""), "en": t.get("tema_en", ""), "pct": t.get("porcentaje", 0)},
                                   **({"peso": t.get("peso", 0)} if banco else {})) for t in d["temas"][:5]]})
        if banco:
            continue  # su archivo de estadísticas ya lo escribe el motor de bancos
        # archivo para el motor estadístico (Pareto)
        por_anio = {}
        for p in d.get("preguntas", []):
            try:
                a = int(p["anio"])
            except Exception:
                continue
            por_anio.setdefault(a, []).append({"n": p.get("n", 0), "tema": p.get("tema", ""), "subtema": p.get("conv", "")})
        if por_anio:
            guardar(os.path.join(DATA, "preguntas", d["id"] + ".json"),
                    {"id": d["id"], "examen": d.get("examen", ""), "nombre": d.get("asignatura_es", ""),
                     "fuente": d.get("fuente", ""),
                     "convocatorias": [{"anio": a, "preguntas": v} for a, v in sorted(por_anio.items())]})
    asigs.sort(key=lambda a: (a["fase"] != "general", a["asignatura_es"]))
    guardar(os.path.join(RES, "index.json"), {"actualizado": HOY, "total": len(asigs),
                                               "examenes_analizados": sum(a["n_conv"] for a in asigs),
                                               "asignaturas": asigs})
    return asigs


def main():
    fuentes, nuevos, errores, bajados = recoger()
    hechos, fallos, con_ia = resumir_con_ia(fuentes, nuevos)
    asigs = indexar()
    st = leer(os.path.join(DATA, "status.json"), {"motores": [], "avisos": []})
    n_ex = sum(a["n_conv"] for a in asigs)
    ia_es = ("IA activa: %d resúmenes actualizados" % len(hechos)) if con_ia else "IA lista (falta activar la clave gratuita)"
    ia_en = ("AI active: %d summaries updated" % len(hechos)) if con_ia else "AI ready (free key pending)"
    st["motores"] = [m for m in st.get("motores", []) if m.get("es") != "Motor resumidor con IA"]
    st["motores"].append({"id": len(st["motores"]) + 1, "es": "Motor resumidor con IA", "en": "AI summary engine",
                          "estado": "ok" if not fallos else "aviso",
                          "detalle": "%d asignaturas resumidas · %d exámenes analizados · %d PDF nuevos · %s" % (len(asigs), n_ex, bajados, ia_es),
                          "detalle_en": "%d subjects summarised · %d exams analysed · %d new PDFs · %s" % (len(asigs), n_ex, bajados, ia_en),
                          "cifra": n_ex, "hora": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")})
    guardar(os.path.join(DATA, "status.json"), st)
    guardar(os.path.join(DATA, "resumidor.json"), {"fecha": HOY, "nuevos": nuevos, "ia": hechos,
                                                     "fallos": fallos, "errores": errores[:50]})
    print(st["motores"][-1]["detalle"])


if __name__ == "__main__":
    main()
