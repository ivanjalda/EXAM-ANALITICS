# -*- coding: utf-8 -*-
"""Mejora diaria que aprende de la competencia, SOLO con fuentes publicas (solo libreria estandar).

Para cada web publica de data/competencia.json -> fuentes: respeta su robots.txt, lee su mapa del sitio publico
(sitemap.xml) y compara con el dia anterior. Las direcciones nuevas se convierten en «temas nuevos» (solo el tema
sacado de la direccion; no se copia ningun texto ni contenido). Guarda las ideas en data/competencia.json para
que los motores de mejora y el dueno las revisen. Maximo 1 peticion por segundo y pocas paginas.
Uso: python kit/competencia_engine.py [--seco]"""
import re
import sys
import time
import urllib.request
import urllib.robotparser
from urllib.parse import urlparse

from kit_comun import ahora, guardar, hoy, leer

UA = "c16-kit/1.0 (+lectura publica de mapas del sitio)"
MAX_URLS = 3000


def bajar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(3_000_000).decode("utf-8", "ignore")


def mapa(base):
    p = urlparse(base)
    raiz = "%s://%s" % (p.scheme, p.netloc)
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(raiz + "/robots.txt")
    try:
        rp.parse(bajar(raiz + "/robots.txt").splitlines())
    except Exception:
        pass
    cand = list(rp.site_maps() or []) or [raiz + "/sitemap.xml"]
    urls, vistos = [], set()
    while cand and len(urls) < MAX_URLS and len(vistos) < 8:
        s = cand.pop(0)
        if s in vistos or not rp.can_fetch(UA, s):
            continue
        vistos.add(s)
        time.sleep(1)
        try:
            x = bajar(s)
        except Exception:
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", x)
        if "<sitemapindex" in x:
            cand += locs[:5]
        else:
            urls += [u for u in locs if rp.can_fetch(UA, u)]
    return urls[:MAX_URLS]


def tema(url):
    seg = [s for s in urlparse(url).path.split("/") if s]
    if not seg:
        return ""
    t = re.sub(r"\.(html?|php)$", "", seg[-1])
    return re.sub(r"[-_]+", " ", t).strip()[:80]


def main():
    seco = "--seco" in sys.argv
    d = leer("data/competencia.json", {}) or {}
    fuentes = d.get("fuentes") or []
    d.setdefault("vistas", {})
    d.setdefault("ideas", [])
    if not fuentes:
        d["estado"] = "en seco: no hay webs publicas en 'fuentes'"
    elif seco:
        d["estado"] = "en seco: no se consulta nada en modo seco"
    else:
        nuevas = 0
        for f in fuentes:
            try:
                urls = mapa(f["url"])
            except Exception as ex:
                print("Sin mapa de", f["url"], type(ex).__name__)
                continue
            antes = set(d["vistas"].get(f["url"], []))
            if urls:
                if antes:
                    for u in urls:
                        if u not in antes and tema(u):
                            d["ideas"].append({"fecha": hoy(), "fuente": f["nombre"], "tema": tema(u), "url": u})
                            nuevas += 1
                d["vistas"][f["url"]] = urls[:MAX_URLS]
        d["ideas"] = d["ideas"][-150:]
        d["estado"] = "real: %d temas nuevos hoy" % nuevas
    d["actualizado"] = ahora().isoformat(timespec="seconds")
    guardar("data/competencia.json", d)
    print("Competencia:", d["estado"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
