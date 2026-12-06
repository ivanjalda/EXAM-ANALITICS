#!/usr/bin/env python3
"""Motor de bancos de exámenes oficiales de Study Analytic (gratis, se ejecuta solo cada día).

Para cada prueba de data/bancos/*.json:
 1. Descarga los exámenes oficiales de cada año y sus plantillas de respuestas (solo los que faltan).
 2. Saca el texto (pdftotext; si es un escaneo, OCR con tesseract) y separa cada pregunta con sus opciones.
 3. Lee la plantilla oficial para saber la respuesta correcta.
 4. Clasifica cada pregunta en su tema del temario oficial (palabras clave) y calcula:
    - % de exámenes en los que sale cada tema, preguntas por año, tendencia y última vez.
    - Conceptos que se repiten: "salió en 7 de 10 años = 70 %".
    - Preguntas que se repiten casi iguales entre años (con su respuesta oficial).
    - Datos útiles reales: % de preguntas en negativo ("señale la FALSA"), reparto de respuestas correctas...
 5. Escribe data/resumenes/<id>.json (resumen + simulacro Premium) y data/preguntas/<id>.json (motor estadístico).
No se publican los PDF: solo nuestro análisis y el enlace a la fuente oficial.
"""
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import subprocess
import time
import unicodedata
import urllib.request
from collections import Counter, defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
CACHE = os.path.join(RAIZ, ".cache_examenes", "bancos")
UA = "Mozilla/5.0 (compatible; StudyAnalyticBot/1.0; +https://studyanalytic.com/)"
HOY = dt.date.today().isoformat()
DIAG = {}
MUESTRAS = {}
INICIO = time.time()
LIMITE_DESCARGA = 14 * 60     # segundos de descargas por pasada (lo que falte, mañana)
MAX_REPETIDAS = 80

STOP = set("""que los las del por con una para como mas sus este esta estos estas entre sobre cual cuales cuál siguientes
siguiente respecto relacion relación paciente pacientes años anos ano año caso señale senale indique respuesta correcta
incorrecta falsa verdadera opcion opción todas todos ellas ellos siendo puede pueden tiene tienen debe deben otro otra
otros otras desde hasta donde cuando muy menos sino tambien también sera será han hay ser son fue esta está estan están
mismo misma dicho dicha cada tras ante bajo segun según durante mediante the and for with which following what most
least true false correct incorrect except none above below from that this these those into about patient years year""".split())


# ------------------------------------------------------------------ utilidades
def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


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


def bajar(url, destino):
    if os.path.exists(destino) and os.path.getsize(destino) > 1000:
        return True
    if time.time() - INICIO > LIMITE_DESCARGA:
        DIAG[url] = "sin tiempo en esta pasada"
        return False
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            datos = r.read()
        if not datos.startswith(b"%PDF"):
            DIAG[url] = "no es PDF (%d bytes)" % len(datos)
            return False
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        with open(destino, "wb") as f:
            f.write(datos)
        return True
    except Exception as e:
        DIAG[url] = "error " + str(e)[:80]
        return False


def texto_pdf(pdf):
    txt = pdf[:-4] + ".txt"
    if os.path.exists(txt):
        return open(txt, encoding="utf-8", errors="ignore").read()
    t = ""
    try:
        t = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True, timeout=180).stdout
    except Exception:
        pass
    if len(t.strip()) < 300 and time.time() - INICIO < LIMITE_DESCARGA + 600:
        base = pdf[:-4] + "_p"
        try:
            subprocess.run(["pdftoppm", "-r", "150", "-l", "40", "-png", pdf, base], timeout=300, check=False)
            partes = []
            for img in sorted(glob.glob(base + "*.png")):
                partes.append(subprocess.run(["tesseract", img, "-", "-l", "spa+eng"], capture_output=True,
                                             text=True, timeout=120).stdout)
                os.remove(img)
            t = "\n".join(partes)
        except Exception:
            pass
    with open(txt, "w", encoding="utf-8") as f:
        f.write(t)
    return t


def texto_columnas(pdf):
    """pdftotext -layout y separa las dos columnas de cada página (izquierda primero, luego derecha)."""
    txt = pdf[:-4] + "_col2.txt"
    if os.path.exists(txt):
        return open(txt, encoding="utf-8", errors="ignore").read()
    try:
        lay = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, timeout=180).stdout
    except Exception:
        lay = ""
    paginas = []
    for pag in lay.split("\x0c"):
        lineas = pag.splitlines()
        ancho = max((len(l) for l in lineas), default=0)
        votos = Counter()
        for l in lineas:
            for m in re.finditer(r"\S( {3,})\S", l):
                ini = m.end(1)
                if ancho * 0.3 < ini < ancho * 0.75:
                    votos[m.end(1) - 1] += 1
        if votos and votos.most_common(1)[0][1] >= 5:
            corte = votos.most_common(1)[0][0]
            izq, der = [], []
            for l in lineas:
                if not l[:max(0, corte - 10)].strip() or (not l[:max(0, corte - 30)].strip() and re.match(r"\s*\d{1,3}\.(\s|$)", l)):
                    der.append(l.strip())
                    continue
                cand = [m for m in re.finditer(r" {3,}", l) if l[:m.start()].strip() and m.start() <= corte and
                        (corte - 10 <= m.end() or (corte - 30 <= m.end() and re.match(r"\d{1,3}\.(\s|$)", l[m.end():])))]
                if cand:
                    m = min(cand, key=lambda m: m.end())
                    izq.append(l[:m.start()].strip())
                    der.append(l[m.end():].strip())
                else:
                    izq.append(l.strip())
            paginas.append("\n".join(izq) + "\n" + "\n".join(der))
        else:
            paginas.append("\n".join(l.strip() for l in lineas))
    t = "\n\x0c".join(paginas)
    with open(txt, "w", encoding="utf-8") as f:
        f.write(t)
    return t


# ------------------------------------------------------------------ separar preguntas
RUIDO = re.compile(r"^(ver\.?:?\s*\d+|-\s*\d+\s*-|‐\s*\d+\s*‐|p[aá]gina:?\s*\d+.*|\(?-+.*-+\)?|fse .*|.*cuaderno de examen.*|"
                   r"pruebas selectivas.*|ministerio.*|.*versi[oó]n:?\s*\d*)$", re.I)


def limpiar_lineas(texto):
    out, pend = [], ""
    for l in texto.replace("\x0c", "\n").splitlines():
        l = l.strip()
        if re.match(r"^(\d{1,3}|[A-Ha-h])\s*[\.\)]$", l):  # número u opción sola en su línea: se une a la siguiente
            pend = l + " "
            continue
        if (len(l) <= 2 and not pend) or RUIDO.match(l):
            continue
        out.append(pend + l)
        pend = ""
    return out


def separar(texto, formato):
    """Prueba a empezar en cada una de las primeras líneas «1.» (la portada suele tener instrucciones
    numeradas) y se queda con la lectura que saca más preguntas."""
    lineas = limpiar_lineas(texto)
    inicios = [i for i, l in enumerate(lineas) if re.match(r"^(?:pregunta|question)?\s*1\s*[\.\)-]", l, re.I)][:12] or [0]
    mejor, nota = [], (-1, -1)
    for i in inicios:
        r = _separar(lineas[i:], formato)
        sc = (sum(1 for p in r if len(p["opciones"]) >= 2), len(r))
        if sc > nota:
            mejor, nota = r, sc
    return mejor


def _separar(lineas, formato):
    """Devuelve [{n, enunciado, opciones:{clave:texto}}] siguiendo el orden 1,2,3... de las preguntas."""
    m = re.match(r"^([1a-hA-H])-([1-9a-hA-H])$", formato or "")
    if formato == "1-4" or (m and m.group(1) == "1"):
        claves = ["1", "2", "3", "4", "5"]
    elif m:
        claves = [chr(c) for c in range(ord(m.group(1).upper()), ord(m.group(2).upper()) + 1)]
    else:
        claves = []
    re_q = re.compile(r"^(?:pregunta|cuesti[oó]n|ejercicio|problema|question)?\s*(\d{1,3})\s*[\.\)-]\s*(.*)$", re.I)
    re_o = re.compile(r"^([1-5]|[A-Ha-h])\s*[\.\)]\s+(.*)$")
    pregs, actual, op = [], None, None
    esperada = 1
    for l in lineas:
        mo = re_o.match(l) if claves else None
        if actual is not None and mo:
            k = mo.group(1).upper()
            idx = claves.index(k) if k in claves else -1
            if idx == len(actual["opciones"]):  # siguiente opción esperada
                actual["opciones"][k] = mo.group(2)
                op = k
                continue
        mq = re_q.match(l)
        if mq and int(mq.group(1)) == esperada:
            actual = {"n": esperada, "enunciado": mq.group(2), "opciones": {}}
            pregs.append(actual)
            op = None
            esperada += 1
            continue
        if actual is not None:
            if op:
                actual["opciones"][op] += " " + l
            else:
                actual["enunciado"] += " " + l
    # descartar falsos positivos (preguntas tipo test sin opciones)
    if claves:
        pregs = [p for p in pregs if len(p["opciones"]) >= 2] or pregs
    for p in pregs:
        p["enunciado"] = re.sub(r"\s+", " ", p["enunciado"]).strip()[:900]
        p["opciones"] = {k: re.sub(r"\s+", " ", v).strip()[:400] for k, v in p["opciones"].items()}
    return pregs


def plantilla(texto, formato):
    """Respuestas oficiales: {numero: clave}."""
    t = texto.replace("\x0c", " ")
    if formato == "1-4":
        pares = re.findall(r"\b(\d{1,3})\s+([1-5])\b", t)
    else:
        pares = re.findall(r"\b(\d{1,3})\s*[\.\-:]?\s+([A-Ha-h])\b", t)
    res = {}
    for n, r in pares:
        n = int(n)
        if 0 < n <= 400 and n not in res:
            res[n] = r.upper()
    return res


# ------------------------------------------------------------------ clasificar
def preparar_clasificador(cl):
    out = []
    for tema, palabras in (cl or {}).items():
        d = {}
        for p in palabras:
            k = norm(p).strip()
            if len(k) >= 3:
                d.setdefault(k, p.strip())
        out.append((tema, sorted(d.items(), key=lambda x: -len(x[0]))))
    return out


def clasificar(texto, clasif):
    t = " " + norm(texto) + " "
    mejor, puntos, hits = None, 0, []
    for tema, ps in clasif:
        enc = [o for p, o in ps if (" " + p) in t or (p in t and len(p) > 6)]
        sc = sum(1 + len(p.split()) for p in enc)
        if sc > puntos:
            mejor, puntos, hits = tema, sc, enc
    return (mejor or "Otros"), hits


def palabras(texto):
    return {w for w in re.findall(r"[a-z0-9ñ]{4,}", norm(texto)) if w not in STOP and not w.isdigit()}


INSTRUCCION = re.compile(r"\b(elija|responda|conteste|calificar|puntos?|minutos|extensi[oó]n|l[ií]neas|instrucciones|tiempo|"
                         r"duraci[oó]n|opci[oó]n [ab]\b|criterios|se valorar)", re.I)


def items_desarrollo(texto, clasif):
    """Exámenes de desarrollo (PAU, etc.): cada frase o apartado que trata un tema del temario es un 'ítem'."""
    plano = re.sub(r"\s+", " ", " ".join(limpiar_lineas(texto)))
    trozos = re.split(r"(?<=[\.\?\!:])\s+(?=[A-ZÁÉÍÓÚ¿\d-])|\s-\.?\s|\s[a-h]\)\s|\s\d{1,2}[\.\)]-?\s", plano)
    out, n = [], 0
    for t in trozos:
        t = t.strip(" -.")
        if len(t) < 12 or len(t) > 600:
            continue
        tema, hits = clasificar(t, clasif)
        if tema == "Otros" or (INSTRUCCION.search(t) and len(hits) < 2):
            continue
        n += 1
        out.append({"n": n, "enunciado": t, "opciones": {}, "pre": (tema, hits)})
    return out


# ------------------------------------------------------------------ análisis de una prueba
def analizar(b):
    formato = b.get("opciones", "1-4")
    clasif = preparar_clasificador(b.get("clasificador"))
    convs, todas, oficiales = [], [], []
    carpeta = os.path.join(CACHE, b["id"])
    for c in sorted(b.get("convocatorias", []), key=lambda x: (x.get("anio", 0), x.get("conv", ""))):
        if not c.get("examen"):
            continue
        etiqueta = ("%s %s" % (c.get("anio", ""), c.get("conv", ""))).strip()
        oficiales.append({"anio": c.get("anio"), "conv": c.get("conv", ""), "examen": c["examen"],
                          "respuestas": c.get("respuestas")})
        h = hashlib.md5(c["examen"].encode()).hexdigest()[:10]
        pdf = os.path.join(carpeta, "%s_%s.pdf" % (re.sub(r"\W", "", etiqueta), h))
        if not bajar(c["examen"], pdf):
            continue
        tx = texto_pdf(pdf)
        desarrollo = b.get("tipo") == "desarrollo" or formato in ("ninguna", None, "")
        pregs = items_desarrollo(tx, clasif) if desarrollo else separar(tx, formato)
        if not desarrollo and len(pregs) < 20:
            p2 = separar(texto_columnas(pdf), formato)
            if len(p2) > len(pregs):
                pregs = p2
        DIAG[c["examen"]] = "texto %d letras, %d preguntas" % (len(tx), len(pregs))
        if len(pregs) < 3 and b["id"] not in MUESTRAS:
            lim = limpiar_lineas(tx)
            MUESTRAS[b["id"]] = [repr(l[:90]) for l in lim[40:110]]
        if len(pregs) < 3:
            continue
        resp = {}
        ro = c.get("respuestas_oficiales")
        if isinstance(ro, str):
            resp = {i + 1: ch for i, ch in enumerate(ro) if ch not in "-? "}
        elif isinstance(ro, dict):
            resp = {int(k): str(v) for k, v in ro.items()}
        if not resp and c.get("respuestas"):
            pr = pdf[:-4] + "_r.pdf"
            if bajar(c["respuestas"], pr):
                resp = plantilla(texto_pdf(pr), formato)
        for p in pregs:
            texto_cl = p["enunciado"] + " " + " ".join(p["opciones"].values())
            p["tema"], p["claves"] = p.pop("pre", None) or clasificar(texto_cl, clasif)
            p["correcta"] = resp.get(p["n"])
            p["conv"] = etiqueta
            p["anio"] = c.get("anio")
            p["neg"] = bool(re.search(r"\b(no es|incorrect|falsa|excepto|except|not)\b", norm(p["enunciado"])))
            todas.append(p)
        convs.append(etiqueta)
    return convs, todas, oficiales


def tendencia(por_conv, convs):
    if len(convs) < 4:
        return "estable"
    mitad = len(convs) // 2
    a = sum(por_conv.get(c, 0) for c in convs[:mitad]) / max(1, mitad)
    d = sum(por_conv.get(c, 0) for c in convs[mitad:]) / max(1, len(convs) - mitad)
    if d > a * 1.25 + 0.2:
        return "sube"
    if d < a * 0.75 - 0.2:
        return "baja"
    return "estable"


def resumir(b, convs, todas, oficiales):
    n = len(convs)
    tipo = b.get("tipo", "test")
    por_tema = defaultdict(list)
    for p in todas:
        por_tema[p["tema"]].append(p)
    temas = []
    for tema, ps in por_tema.items():
        cs = sorted({p["conv"] for p in ps}, key=convs.index)
        pc = Counter(p["conv"] for p in ps)
        ejemplos = sorted({k for p in ps for k in p["claves"][:2]}, key=lambda k: -sum(k in p["claves"] for p in ps))[:4]
        temas.append({"tema_es": tema, "tema_en": b.get("temas_en", {}).get(tema, tema),
                      "convocatorias_con_tema": len(cs),
                      "porcentaje": round(100 * len(cs) / n) if n else 0,
                      "peso": round(100 * len(ps) / max(1, len(todas)), 1),
                      "preguntas": len(ps), "media_por_examen": round(len(ps) / max(1, n), 1),
                      "ultima": cs[-1] if cs else "", "tendencia": tendencia(pc, convs),
                      "ejemplos_es": ejemplos})
    temas.sort(key=lambda x: (x["tema_es"] == "Otros", -x["peso"], -x["porcentaje"]))

    # conceptos (palabras clave del temario) que se repiten año tras año
    concepto_convs = defaultdict(set)
    concepto_n = Counter()
    concepto_tema = {}
    for p in todas:
        for k in set(p["claves"]):
            concepto_convs[k].add(p["conv"])
            concepto_n[k] += 1
            concepto_tema.setdefault(k, p["tema"])
    subtemas = [{"concepto": k, "tema": concepto_tema[k], "salio": len(v), "de": n,
                 "pct": round(100 * len(v) / n) if n else 0, "preguntas": concepto_n[k],
                 "anios": sorted(v, key=convs.index)}
                for k, v in concepto_convs.items() if len(v) >= 2]
    subtemas.sort(key=lambda x: (-x["pct"], -x["preguntas"]))

    # preguntas que se repiten casi iguales entre convocatorias
    bolsas = [palabras(p["enunciado"] + " " + (p["opciones"].get(p.get("correcta") or "", ""))) for p in todas]
    indice = defaultdict(list)
    for i, s in enumerate(bolsas):
        for w in s:
            indice[w].append(i)
    usado, grupos = set(), []
    for i, s in enumerate(bolsas):
        if i in usado or len(s) < 4 or todas[i]["tema"] == "Otros" or (INSTRUCCION.search(todas[i]["enunciado"][:200]) and not todas[i]["opciones"]):
            continue
        cand = Counter()
        for w in s:
            if len(indice[w]) < 60:
                for j in indice[w]:
                    if j > i and j not in usado and todas[j]["conv"] != todas[i]["conv"]:
                        cand[j] += 1
        miembros = [i]
        for j, comun in cand.items():
            if comun / (len(s) + len(bolsas[j]) - comun) >= 0.34:
                miembros.append(j)
        if len(miembros) >= 2:
            usado.update(miembros)
            cs = sorted({todas[m]["conv"] for m in miembros}, key=convs.index)
            if len(cs) >= 2:
                rep = max(miembros, key=lambda m: (bool(todas[m].get("correcta")), todas[m]["anio"] or 0))
                p = todas[rep]
                grupos.append({"tema": p["tema"], "texto": p["enunciado"], "opciones": p["opciones"],
                               "correcta": p.get("correcta"), "salio": len(cs), "de": n,
                               "pct": round(100 * len(cs) / n) if n else 0, "anios": cs})
    grupos.sort(key=lambda g: (-g["pct"], -len(g["texto"])))

    # simulacro: preguntas con más probabilidad (repetidas y, si faltan, de los conceptos que más salen)
    simulacro = grupos[:MAX_REPETIDAS]
    if len(simulacro) < 40 and subtemas:
        vistos = {g["texto"] for g in simulacro}
        top = {s["concepto"]: s for s in subtemas[:60]}
        extra = []
        for p in sorted(todas, key=lambda p: -(p["anio"] or 0)):
            ks = [k for k in p["claves"] if k in top]
            if ks and p["enunciado"] not in vistos and p.get("correcta"):
                s = top[ks[0]]
                extra.append({"tema": p["tema"], "texto": p["enunciado"], "opciones": p["opciones"],
                              "correcta": p["correcta"], "salio": s["salio"], "de": n, "pct": s["pct"],
                              "anios": [p["conv"]], "concepto": ks[0]})
                vistos.add(p["enunciado"])
        extra.sort(key=lambda g: -g["pct"])
        simulacro += extra[:60 - len(simulacro)]

    # datos útiles reales
    es_test = any(p["opciones"] for p in todas)
    neg = round(100 * sum(p["neg"] for p in todas) / max(1, len(todas))) if es_test else 0
    corr = Counter(p["correcta"] for p in todas if p.get("correcta"))
    tot_c = sum(corr.values())
    reparto = {k: round(100 * v / tot_c) for k, v in sorted(corr.items())} if tot_c else {}
    media_preg = round(len(todas) / max(1, n))
    temas_ok = [t for t in temas if t["tema_es"] != "Otros"]
    top5 = sum(t["peso"] for t in temas_ok[:5])
    altos = [s for s in subtemas if s["pct"] >= 60]
    cobertura = round(100 * sum(1 for p in todas if any(k in {s["concepto"] for s in altos} for k in p["claves"])) / max(1, len(todas)))
    nombre = b.get("nombre_es", b["id"])

    claves = []
    if temas:
        claves.append("Los 5 temas que más pesan (%s) suman el %d %% de todas las preguntas: empieza por ellos." % (
            ", ".join(t["tema_es"] for t in temas_ok[:5]), round(top5)))
    if altos:
        claves.append("%d conceptos han salido en el 60 %% o más de los exámenes; dominándolos cubres en torno al %d %% de las preguntas." % (
            len(altos), cobertura))
    if grupos:
        claves.append("Hemos encontrado %d preguntas que se repiten casi iguales entre años: apréndelas con su respuesta oficial." % len(grupos))
    for t in temas[:8]:
        if t["tendencia"] == "sube":
            claves.append("%s está subiendo en los últimos años (%s preguntas de media por examen)." % (t["tema_es"], t["media_por_examen"]))
    trampas = []
    if neg >= 3:
        trampas.append("El %d %% de las preguntas van en negativo («señale la FALSA», «NO es», «EXCEPTO»): subraya esa palabra antes de leer las opciones." % neg)
    if reparto:
        trampas.append("Reparto real de respuestas correctas: %s. No hay una letra «favorita»: no contestes al azar por patrón." % (
            ", ".join("%s → %d %%" % (k, v) for k, v in reparto.items())))
    tecnica = ["Primera vuelta: contesta solo lo que sabes seguro; segunda vuelta: las dudosas entre dos opciones.",
               "Repasa primero los conceptos con 70 % o más de probabilidad: es donde más puntos hay por hora de estudio.",
               "Haz el simulacro de preguntas más repetidas cronometrado y corrige con la plantilla oficial."]
    plan, dia = [], 1
    peso_tot = sum(t["peso"] for t in temas[:12]) or 1
    for t in temas[:12]:
        dias = max(1, round(24 * t["peso"] / peso_tot))
        fin = min(dia + dias - 1, 24)
        if dia > 24:
            break
        plan.append({"dias": "Días %d-%d" % (dia, fin) if fin > dia else "Día %d" % dia,
                     "tarea": "%s: conceptos que más salen (%s) y sus preguntas repetidas." % (
                         t["tema_es"], ", ".join(t["ejemplos_es"][:3]) or "temario oficial")})
        dia = fin + 1
    plan.append({"dias": "Días 25-28", "tarea": "Simulacro de preguntas más probables + repaso de fallos."})
    plan.append({"dias": "Días 29-30", "tarea": "Último examen oficial completo cronometrado y repaso de trampas."})

    previs = 5 if cobertura >= 60 else 4 if cobertura >= 45 else 3 if cobertura >= 30 else 2
    if tipo == "banco":
        estructura = "Todas las preguntas del examen salen de la lista oficial (%d preguntas analizadas)." % len(todas)
        previs = 5
    else:
        estructura = ("Unas %d preguntas tipo test por examen (media de %d convocatorias oficiales analizadas)." % (media_preg, n)
                      if es_test else "Examen de desarrollo: %d convocatorias oficiales analizadas; de media se tocan %d puntos del temario en cada examen." % (n, media_preg))
    return {
        "id": b["id"], "examen": b.get("examen", b["id"]), "institucion": b.get("institucion", ""),
        "pais": b.get("pais", ""), "prueba_es": nombre, "prueba_en": b.get("nombre_en", nombre),
        "asignatura_es": nombre, "asignatura_en": b.get("nombre_en", nombre), "fase": b.get("fase", "unica"),
        "fuente": b.get("fuente_oficial", ""), "tipo": tipo, "generado": "motor-banco", "actualizado": HOY,
        "convocatorias": convs, "estructura_es": estructura, "temas": temas,
        "preguntas": [{"anio": p["anio"], "conv": p["conv"], "n": p["n"], "tema": p["tema"]} for p in todas],
        "subtemas": subtemas[:60], "repetidas": grupos[:MAX_REPETIDAS], "simulacro": simulacro,
        "oficiales": oficiales, "n_preguntas": len(todas),
        "datos": None if not es_test else {"negativas_pct": neg, "reparto_correctas": reparto, "media_preguntas": media_preg,
                  "cobertura_conceptos_60": cobertura},
        "claves_es": claves, "trampas_es": trampas, "tecnica_es": tecnica, "plan_es": plan,
        "dificultad": 4 if media_preg >= 150 else 3, "previsibilidad": previs,
        "nota_es": b.get("notas", ""),
    }


def main():
    fuentes = []
    for ruta in sorted(glob.glob(os.path.join(DATA, "bancos", "*.json"))):
        d = leer(ruta, [])
        fuentes += d if isinstance(d, list) else [d]
    hechos, sin_datos = [], []
    for b in fuentes:
        if time.time() - INICIO > 30 * 60:
            break
        try:
            convs, todas, oficiales = analizar(b)
        except Exception as e:
            sin_datos.append({"id": b.get("id"), "error": str(e)[:150]})
            continue
        if len(convs) < 1 or len(todas) < 10:
            sin_datos.append({"id": b.get("id"), "error": "sin exámenes descargados todavía",
                              "detalle": [DIAG.get(c.get("examen"), "pendiente") for c in b.get("convocatorias", [])][:6]})
            continue
        r = resumir(b, convs, todas, oficiales)
        guardar(os.path.join(DATA, "resumenes", b["id"] + ".json"), r)
        por_anio = defaultdict(list)
        for p in r["preguntas"]:
            por_anio[p["anio"]].append({"n": p["n"], "tema": p["tema"], "subtema": p["conv"]})
        guardar(os.path.join(DATA, "preguntas", b["id"] + ".json"),
                {"id": b["id"], "examen": r["examen"], "nombre": r["asignatura_es"], "fuente": r["fuente"],
                 "convocatorias": [{"anio": a, "preguntas": v} for a, v in sorted(por_anio.items(), key=lambda x: x[0] or 0)]})
        hechos.append({"id": b["id"], "convocatorias": len(convs), "preguntas": len(todas)})
    try:
        import resumidor
        resumidor.indexar()
    except Exception as e:
        print("índice:", e)
    guardar(os.path.join(DATA, "banco.json"), {"fecha": HOY, "pruebas": len(fuentes), "hechas": hechos, "pendientes": sin_datos, "muestras": MUESTRAS})
    st = leer(os.path.join(DATA, "status.json"), {"motores": [], "avisos": []})
    st["motores"] = [m for m in st.get("motores", []) if m.get("es") != "Motor de bancos de exámenes"]
    npreg = sum(h["preguntas"] for h in hechos)
    st["motores"].append({"id": len(st["motores"]) + 1, "es": "Motor de bancos de exámenes", "en": "Exam bank engine",
                          "estado": "ok", "cifra": npreg,
                          "detalle": "%d pruebas analizadas · %d exámenes oficiales · %d preguntas clasificadas · %d pendientes de descarga" % (
                              len(hechos), sum(h["convocatorias"] for h in hechos), npreg, len(sin_datos)),
                          "detalle_en": "%d tests analysed · %d official exams · %d questions classified · %d pending" % (
                              len(hechos), sum(h["convocatorias"] for h in hechos), npreg, len(sin_datos)),
                          "hora": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")})
    guardar(os.path.join(DATA, "status.json"), st)
    print(st["motores"][-1]["detalle"])


if __name__ == "__main__":
    main()
