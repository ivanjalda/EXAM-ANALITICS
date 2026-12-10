# -*- coding: utf-8 -*-
"""Ayudas comunes de la oleada 150 (solo biblioteca estándar). Todo se lee y se escribe dentro de este repositorio."""
import html as _h
import json, re, ssl, time, urllib.parse, urllib.request, urllib.error
from collections import Counter, defaultdict
from nucleo import *


def esc(t):
    return _h.escape(str(t), quote=True)


def w(sub, nombre, titulo, cuerpo, nota=""):
    """Escribe una propuesta en propuestas/<sub>/<nombre> con cabecera firmada. True si cambió."""
    return escribir(PROP / sub / nombre, md_cab(titulo, nota) + cuerpo)


def es_marca():
    return CFG.get("idiomas", ["es"])[0] == "es"


def neg():
    return leer(RAIZ / "yarvis" / "negocio.json", {})


def datos_cfg():
    return leer(RAIZ / "data" / "config.json", {}) or {}


def premium_info():
    """(texto de lo que incluye Premium, precio en texto o None). Solo lo que ya está publicado en la web."""
    inc = CFG.get("premium_incluye") or []
    if not inc:
        for x in neg().get("productos", []): inc = inc or x.get("incluye", [])
    precio = CFG.get("premium_precio_texto") or datos_cfg().get("premium_precio")
    return inc, precio


def cuerpo_html(p):
    """HTML de la página sin scripts, estilos, cabecera, menú ni pie."""
    h = re.sub(r"(?is)<(script|style|noscript|header|nav|footer)\b.*?</\1>", " ", p.html)
    return h


def limpio(t):
    return re.sub(r"\s+", " ", _h.unescape(re.sub(r"(?s)<[^>]+>", " ", t))).strip()


def secciones(p):
    """[(titulo_h2, primer_parrafo)] en el orden de la página."""
    h = cuerpo_html(p); out = []
    for m in re.finditer(r"(?is)<h2\b[^>]*>(.*?)</h2>(.*?)(?=<h2\b|$)", h):
        t = limpio(m.group(1)); pm = re.search(r"(?is)<p\b[^>]*>(.*?)</p>", m.group(2))
        par = limpio(pm.group(1)) if pm else ""
        if t: out.append((t, par))
    return out


def tablas(p):
    out = []
    for t in re.findall(r"(?is)<table\b.*?</table>", cuerpo_html(p)):
        filas = []
        for r in re.findall(r"(?is)<tr\b.*?</tr>", t):
            c = [limpio(x) for x in re.findall(r"(?is)<t[hd]\b[^>]*>(.*?)</t[hd]>", r)]
            if c: filas.append(c)
        if len(filas) >= 3: out.append(filas)
    return out


def listas(p):
    out = []
    for m in re.finditer(r"(?is)<(ul|ol)\b[^>]*>(.*?)</\1>", cuerpo_html(p)):
        it = [limpio(x) for x in re.findall(r"(?is)<li\b[^>]*>(.*?)</li>", m.group(2))]
        it = [x for x in it if 4 < len(x) < 220]
        if len(it) >= 5: out.append(it)
    return out


def contenido(minimo=200):
    """Páginas de contenido indexables, con h1 y texto suficiente, orden estable."""
    return sorted([p for p in indexables() if p.h1 and p.palabras >= minimo], key=lambda p: p.ruta)


def rota(lista, n, paso=None):
    """n elementos de la lista, rotando según el día para repartir el trabajo entre ejecuciones."""
    if not lista: return []
    ini = (HOY.toordinal() * (paso or n)) % len(lista)
    return (lista[ini:] + lista[:ini])[:n]


def kws():
    return [(k, "es") for k in CFG.get("keywords_es", [])] + [(k, "en") for k in CFG.get("keywords_en", [])]


def logo_marca():
    return (neg().get("marca") or {}).get("logo") or datos_cfg().get("logo") or "logo.svg"


def colores_marca():
    return (neg().get("marca") or {}).get("colores") or []


def borrador_html(titulo, idi, cuerpo, rel=None, cta=None):
    """Borrador de página listo para subir. Va con noindex hasta que el director lo apruebe; ancho completo."""
    es = idi == "es"; cta = cta or CFG.get("cta_url", "/")
    li = "".join(f'<li><a href="/{r}">{esc(t)}</a></li>' for r, t in (rel or []))
    import unicodedata
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", titulo.lower()).encode("ascii", "ignore").decode()).strip("-")[:70]
    m = re.search(r"(?is)<p\b[^>]*>(.*?)</p>", cuerpo); desc = limpio(m.group(1)) if m else limpio(cuerpo)
    return (f'<!doctype html>\n<html lang="{idi}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{esc(titulo)} | {esc(CFG["marca"])}</title>\n<meta name="description" content="{esc(desc[:155])}">\n'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="https://{dominio()}/{slug}.html">\n</head><body>\n'
            f'<main style="width:100%;max-width:none;padding:24px">\n<h1>{esc(titulo)}</h1>\n{cuerpo}\n'
            + (f'<h2>{"Sigue leyendo" if es else "Keep reading"}</h2><ul>{li}</ul>\n' if li else "")
            + f'<p><a href="{esc(cta)}">{"Empieza gratis" if es else "Start free"}</a></p>\n</main></body></html>\n')


def cabeceras(url, timeout=12, metodo="HEAD"):
    """(codigo, {cabeceras en minúscula}, ms). Sin internet devuelve (0, {}, ms)."""
    t0 = time.time()
    try:
        r = urllib.request.Request(url, method=metodo, headers={"User-Agent": f"{CFG['marca'].replace(' ', '')}-motores80/1.0 (+https://{dominio()})"})
        with urllib.request.urlopen(r, timeout=timeout, context=ssl.create_default_context()) as x:
            return x.status, {k.lower(): v for k, v in x.headers.items()}, int((time.time() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, int((time.time() - t0) * 1000)
    except Exception:
        return 0, {}, int((time.time() - t0) * 1000)


def doh(nombre, tipo="TXT"):
    """Consulta DNS pública (Cloudflare DoH). Devuelve lista de textos de respuesta o None si no hay red."""
    try:
        r = urllib.request.Request(f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(nombre)}&type={tipo}", headers={"accept": "application/dns-json"})
        j = json.loads(urllib.request.urlopen(r, timeout=10, context=ssl.create_default_context()).read())
        return [a.get("data", "").strip('"') for a in j.get("Answer", [])] if j.get("Status") in (0, 3) else None
    except Exception:
        return None


def bus(q):
    return urllib.parse.quote_plus(q)


def numero(t):
    m = re.search(r"(\d+(?:[.,]\d+)?)", t or "")
    return float(m.group(1).replace(",", ".")) if m else None


def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contraste(a, b):
    def l(c):
        x = [v / 255 for v in rgb(c)]
        x = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in x]
        return 0.2126 * x[0] + 0.7152 * x[1] + 0.0722 * x[2]
    la, lb = l(a), l(b)
    a, b = max(la, lb), min(la, lb)
    return (a + 0.05) / (b + 0.05)


def fuera_de_scripts(html, fn):
    """Aplica fn solo al HTML que no está dentro de <script>, <style> ni <template>."""
    partes = re.split(r"(?is)(<(?:script|style|template)\b.*?</(?:script|style|template)>)", html)
    return "".join(x if i % 2 else fn(x) for i, x in enumerate(partes))


def enlaces_cuerpo(p):
    """[(href, texto)] de los enlaces del cuerpo (sin menú, cabecera ni pie)."""
    return [(m.group(1), limpio(m.group(2))) for m in re.finditer(r'(?is)<a\b[^>]*href="([^"]*)"[^>]*>(.*?)</a>', cuerpo_html(p))]


def con_utm(url, campana, medio="web", fuente="web"):
    """Añade UTM a una dirección poniendo la consulta antes del # (también en rutas como /#/planes)."""
    base, _, fr = url.partition("#"); sep = "&" if "?" in base else "?"
    return f"{base}{sep}utm_source={fuente}&utm_medium={medio}&utm_campaign={campana}" + (f"#{fr}" if fr else "")
