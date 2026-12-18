#!/usr/bin/env python3
"""Bloque «Other U.S. exams / Otros exámenes de EE. UU.» al final de cada página de examen de EE. UU.

Cada página enlaza hasta 6 exámenes: primero los de su misma familia (AP/SAT/ACT, abogacía,
inglés, posgrado, ciudadanía) y luego el resto, siempre con el título que ya tiene en el índice.
Lee la lista de los índices us/index.html y es-us/index.html, así que nunca inventa páginas.
Es idempotente: el bloque va entre <!--rel--> y <!--/rel--> y se rehace en cada pasada.
Uso: python3 scripts/relacionados_us.py   (o importar y llamar aplicar(raiz))
"""
import html
import os
import re

MAX = 6
FAMILIAS = [
    ("escuela", re.compile(r"^(ap-|sat-|act-|temas-mas-preguntados-act)")),
    ("abogacia", re.compile(r"(ube|mee|mpre)")),
    ("ingles", re.compile(r"(toefl|ielts)")),
    ("posgrado", re.compile(r"(lsat|gre|usmle|nclex|teas|hesi)")),
    ("ciudadania", re.compile(r"(citizenship|ciudadania|asvab)")),
]
TEXTOS = {
    "en": ("Other U.S. exams", "See the most tested topics of another exam, free.", "See all U.S. exams"),
    "es": ("Otros exámenes de EE. UU.", "Mira gratis los temas que más salen en otro examen.", "Ver todos los exámenes de EE. UU."),
}
MARCA = re.compile(r"<!--rel-->.*?<!--/rel-->", re.S)


def familia(archivo):
    for nombre, patron in FAMILIAS:
        if patron.search(archivo):
            return nombre
    return "otros"


def leer_indice(ruta):
    with open(ruta, encoding="utf-8") as f:
        s = f.read()
    return [(h, html.unescape(t).strip()) for h, t in re.findall(
        r"<a class='card' href='([^']+\.html)'[^>]*><h3>(.*?)</h3>", s)]


def elegir(archivo, items):
    orden = [h for h, _ in items]
    if archivo not in orden:
        return []
    i = orden.index(archivo)
    giro = items[i + 1:] + items[:i]  # empieza tras la página actual: reparte los enlaces
    mia = familia(archivo)
    misma = [x for x in giro if familia(x[0]) == mia]
    resto = [x for x in giro if familia(x[0]) != mia]
    return (misma + resto)[:MAX]


def bloque(archivo, idioma, items):
    elegidos = elegir(archivo, items)
    if not elegidos:
        return ""
    tit, sub, todos = TEXTOS[idioma]
    tarjetas = "".join(
        "<a class='card' href='%s' style='text-decoration:none;color:inherit'><h3>%s</h3></a>" % (h, html.escape(t, quote=False))
        for h, t in elegidos)
    return ("<!--rel--><section id='related-exams' style='margin-top:28px'><h2>📚 %s</h2><p>%s</p>"
            "<div class='grid g3'>%s</div><p><a href='index.html'>%s →</a></p></section><!--/rel-->") % (tit, sub, tarjetas, todos)


def aplicar(raiz):
    cambiadas = 0
    for carpeta, idioma in (("us", "en"), ("es-us", "es")):
        indice = os.path.join(raiz, carpeta, "index.html")
        if not os.path.exists(indice):
            continue
        items = leer_indice(indice)
        for archivo, _ in items:
            ruta = os.path.join(raiz, carpeta, archivo)
            if not os.path.exists(ruta):
                continue
            with open(ruta, encoding="utf-8") as f:
                s = f.read()
            nuevo_bloque = bloque(archivo, idioma, items)
            base = MARCA.sub("", s)
            if "</article>" not in base:
                continue
            nuevo = base.replace("</article>", nuevo_bloque + "</article>", 1)
            if nuevo != s:
                with open(ruta, "w", encoding="utf-8") as f:
                    f.write(nuevo)
                cambiadas += 1
    return cambiadas


if __name__ == "__main__":
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(aplicar(raiz), "páginas con «Otros exámenes de EE. UU.»")
