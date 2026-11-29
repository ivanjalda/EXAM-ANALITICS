# -*- coding: utf-8 -*-
"""Exam Analytics - DESCUBRIDOR DIARIO (parte del motor de mejora). Solo libreria estandar.

1. Convocatorias oficiales: lee cada dia el sumario del BOE (datos abiertos oficiales, seccion II.B
   "Oposiciones y concursos") y guarda cada convocatoria con su enlace oficial, asociada al examen que corresponda.
2. Enlaces oficiales: visita la web oficial de cada examen (por turnos, unos cuantos cada pasada) y recoge
   los enlaces utiles de esa misma web: inscripcion, temario, examenes anteriores, fechas, requisitos,
   resultados y preparacion. Solo se guardan enlaces que responden.
Nada se inventa: todo sale de paginas oficiales.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exam_engine as ee  # noqa: E402

UA = "Mozilla/5.0 (compatible; ExamAnalyticsBot/1.0; +https://ivanjalda.github.io/EXAM-ANALITICS/)"
HOY = ee.AHORA.date()


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def bajar(url, accept="text/html,application/xhtml+xml", limite=2_500_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Accept-Language": "es,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=25) as r:
        datos = r.read(limite)
        tipo = r.headers.get("Content-Type", "")
        final = r.geturl()
    m = re.search(r"charset=([\w-]+)", tipo)
    return datos.decode(m.group(1) if m else "utf-8", "ignore"), tipo, final


# ------------------------------------------------------------------ 1. BOE: oposiciones y concursos
REGLAS = [  # (expresion sobre el titulo normalizado, ids del catalogo)
    (r"formacion sanitaria especializada", ["mir", "pir", "eir", "fir", "bir-qir"]),
    (r"escala basica.{0,40}policia nacional|policia nacional.{0,60}escala basica", ["policia-nacional"]),
    (r"guardia civil.{0,80}(cabos y guardias|ingreso)|cabos y guardias", ["guardia-civil"]),
    (r"cuerpo general auxiliar de la administracion del estado", ["auxiliar-estado"]),
    (r"cuerpo general administrativo de la administracion del estado", ["administrativo-estado"]),
    (r"cuerpo de gestion de la administracion civil", ["gestion-age"]),
    (r"auxilio judicial|tramitacion procesal|gestion procesal", ["justicia"]),
    (r"acceso a (la profesion|las profesiones) de abogad|abogacia y (de la )?procura", ["abogacia"]),
    (r"cuerpo de maestros", ["maestros"]),
    (r"profesores de ensenanza secundaria", ["profesores-secundaria"]),
    (r"agentes de la hacienda publica", ["hacienda"]),
    (r"cuerpo tecnico de hacienda", ["tecnico-hacienda"]),
    (r"inspectores de hacienda", ["inspector-hacienda"]),
    (r"ayudantes de instituciones penitenciarias", ["ayudante-penitenciarias"]),
    (r"carrera judicial|carrera fiscal", ["carrera-judicial-fiscal"]),
    (r"notari", ["notarias"]),
    (r"registrador", ["registros"]),
    (r"bomber", ["bomberos"]),
    (r"policia local|agente de policia|policia municipal", ["policia-local"]),
    (r"mossos", ["mossos-esquadra"]),
    (r"ertzaintza", ["ertzaintza"]),
    (r"enfermer|tecnico.{0,20}cuidados auxiliares|celador", ["ope-sanidad"]),
]


def tipo_departamento(dep):
    d = norm(dep)
    if "universidad" in d:
        return "universidades"
    if "administracion local" in d:
        return "local"
    if "comunidad" in d or "generalitat" in d or "junta de" in d or "gobierno de" in d or "xunta" in d:
        return "autonomica"
    return "estatal"


def boe(dias):
    previo = ee.leer("convocatorias.json", [])
    vistos = {c["id"] for c in previo}
    nuevas = []
    validos = {x["id"] for x in ee.CAT.get("examenes", [])}
    for n in range(dias):
        dia = HOY - dt.timedelta(days=n)
        try:
            texto, _, _ = bajar("https://www.boe.es/datosabiertos/api/boe/sumario/%s" % dia.strftime("%Y%m%d"), "application/xml")
            raiz = ET.fromstring(texto.encode("utf-8"))
        except Exception:
            continue  # dias sin BOE (domingos) o sin respuesta
        for sec in raiz.iter("seccion"):
            if sec.get("codigo") != "2B":
                continue
            for dep in sec.findall("departamento"):
                grupos = [(None, dep)] + [(ep.get("nombre"), ep) for ep in dep.findall("epigrafe")]
                for epi, nodo in grupos:
                    for it in nodo.findall("item"):
                        ident = (it.findtext("identificador") or "").strip()
                        if not ident or ident in vistos:
                            continue
                        titulo = " ".join((it.findtext("titulo") or "").split())
                        t = norm(titulo)
                        ex = []
                        for patron, ids in REGLAS:
                            if "ope-sanidad" in ids and "formacion sanitaria especializada" in t:
                                continue
                            if re.search(patron, t):
                                ex += [i for i in ids if i in validos and i not in ex]
                        nuevas.append({"id": ident, "fecha": dia.isoformat(), "departamento": dep.get("nombre", ""),
                                       "epigrafe": epi or "", "titulo": titulo, "tipo": tipo_departamento(dep.get("nombre", "")),
                                       "pdf": (it.findtext("url_pdf") or "").strip(), "html": (it.findtext("url_html") or "").strip(),
                                       "examenes": ex})
                        vistos.add(ident)
    limite = (HOY - dt.timedelta(days=120)).isoformat()
    todas = sorted([c for c in nuevas + previo if c["fecha"] >= limite], key=lambda c: (c["fecha"], c["id"]), reverse=True)
    ee.guardar("convocatorias.json", todas)
    return len(nuevas), len(todas)


# ------------------------------------------------------------------ 2. enlaces oficiales de cada examen
TIPOS = [
    ("inscripcion", r"inscrip|solicitud|presentar solicitud|registr|register|schedul|apply|application|cita previa|matricul|sede electronica|book (a|your) test"),
    ("anteriores", r"cuadernillo|examenes? anteriores|plantilla|respuestas correctas|modelo de examen|examen de ejemplo|sample (question|test)|practice|past (paper|exam)|preguntas de examen|free practice"),
    ("temario", r"temario|programa|contenido del examen|syllabus|content outline|blueprint|test plan|test specifications|bases de la convocatoria|bases"),
    ("fechas", r"fecha|calendario|plazos?|test dates|dates and deadlines|deadlines|exam dates|cronograma"),
    ("requisitos", r"requisit|eligib|requirement|quien puede"),
    ("resultados", r"resultado|calificacion|notas|scores|results|listados?|adjudicacion|aprobados"),
    ("preparacion", r"guia|guide|prepar|handbook|manual|preguntas frecuentes|faq|study|tutorial|como prepararse"),
]
FUERA = r"facebook|twitter|x\.com|instagram|youtube|linkedin|tiktok|whatsapp|cookie|privacidad|privacy|accesibilidad|accessibility|aviso legal|legal notice|mapa web|sitemap|rss|login|logout|iniciar sesion|sign in|carrito|cart|newsletter|prensa|press|careers at|empleo en la|tienda"


class Enlaces(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base, self.out, self.actual = base, [], None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.actual = [href, ""]

    def handle_data(self, data):
        if self.actual is not None:
            self.actual[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.actual is not None:
            href, txt = self.actual
            self.actual = None
            txt = " ".join(txt.split())
            if href.startswith(("javascript:", "mailto:", "tel:", "#")):
                return
            self.out.append((urllib.parse.urljoin(self.base, href).split("#")[0], txt))


def dominio(host):
    p = (host or "").lower().split(".")
    if len(p) >= 3 and p[-2] in ("gob", "gov", "edu", "org", "com", "ac", "co"):
        return ".".join(p[-3:])
    return ".".join(p[-2:])


def responde(url):
    for metodo in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=metodo, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status < 400
        except urllib.error.HTTPError as ex:
            if ex.code in (401, 403, 405, 429) and metodo == "GET":
                return True
        except Exception:
            pass
    return False


def enlaces_de(examen):
    fuentes = []
    for k in ("info", "url", "inscripcion", "practica"):
        u = examen.get(k)
        if u and u not in fuentes:
            fuentes.append(u)
    conocidos = set(fuentes)
    candidatos = {}
    for f in fuentes[:3]:
        try:
            texto, tipo, final = bajar(f)
        except Exception:
            continue
        if "html" not in tipo:
            continue
        p = Enlaces(final)
        try:
            p.feed(texto)
        except Exception:
            continue
        dom = dominio(urllib.parse.urlparse(final).hostname)
        for url, txt in p.out:
            pu = urllib.parse.urlparse(url)
            if pu.scheme != "https" or dominio(pu.hostname) != dom or url in conocidos or url in candidatos:
                continue
            if not (3 <= len(txt) <= 140):
                continue
            clave = norm(txt + " " + urllib.parse.unquote(pu.path))
            if re.search(FUERA, clave):
                continue
            for tipo_e, patron in TIPOS:
                if re.search(patron, clave):
                    candidatos[url] = {"t": txt, "url": url, "tipo": tipo_e, "pdf": pu.path.lower().endswith(".pdf")}
                    break
    # como mucho 4 por tipo y 16 en total, comprobando que responden
    por_tipo, elegidos = {}, []
    for c in candidatos.values():
        if por_tipo.get(c["tipo"], 0) >= 4 or len(elegidos) >= 16:
            continue
        if responde(c["url"]):
            elegidos.append(c)
            por_tipo[c["tipo"]] = por_tipo.get(c["tipo"], 0) + 1
    return elegidos


def enlaces(cuantos):
    datos = ee.leer("enlaces_extra.json", {})
    exs = sorted(ee.CAT.get("examenes", []), key=lambda x: datos.get(x["id"], {}).get("revisado", ""))
    hechos = 0
    for x in exs[:cuantos]:
        try:
            lista = enlaces_de(x)
        except Exception as ex:
            print("Aviso enlaces %s: %s" % (x["id"], ex))
            lista = None
        previo = datos.get(x["id"], {}).get("enlaces", [])
        if not lista and previo:
            lista = previo  # se conservan los anteriores si hoy la web no respondio
        datos[x["id"]] = {"revisado": HOY.isoformat(), "enlaces": lista or []}
        hechos += 1
    ee.guardar("enlaces_extra.json", datos)
    total = sum(len(v.get("enlaces", [])) for v in datos.values())
    return hechos, total


def main():
    if ee.SIN_RED:
        print("Descubridor: sin red, se omite.")
        return {"convocatorias_nuevas": 0, "convocatorias": len(ee.leer("convocatorias.json", [])),
                "enlaces_extra": sum(len(v.get("enlaces", [])) for v in ee.leer("enlaces_extra.json", {}).values())}
    primera = not ee.leer("convocatorias.json", [])
    nuevas, total_c = boe(30 if primera else 6)
    revisados, total_e = enlaces(int(os.environ.get("EXAMENES_POR_PASADA", "20")))
    print("Descubridor: %d convocatorias nuevas del BOE (%d guardadas), %d examenes revisados, %d enlaces oficiales extra" % (
        nuevas, total_c, revisados, total_e))
    return {"convocatorias_nuevas": nuevas, "convocatorias": total_c, "enlaces_extra": total_e, "examenes_revisados": revisados}


if __name__ == "__main__":
    main()
