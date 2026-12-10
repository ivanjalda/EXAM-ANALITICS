# -*- coding: utf-8 -*-
"""Motores r19-r32: confianza, velocidad percibida, accesibilidad y limpieza técnica que sostienen la conversión."""
import json, os, re
from collections import Counter, defaultdict
from nucleo import *
from base2 import *


@motor("r19_resenas_listas", "Reseñas reales y datos estructurados", "cro", venta=True, desc="Detecta valoraciones (AggregateRating/Review) publicadas sin reseñas visibles que las respalden y prepara el correo para pedir opiniones reales y el JSON-LD para usar solo con ellas.")
def r19():
    falsas = []
    for p in indexables():
        if re.search(r'"(AggregateRating|Review)"', " ".join(p.ld)) and not re.search(r"(?i)testimonio|reseña|opinion|review", cuerpo_html(p)): falsas.append(p.ruta)
    tx = f"## Riesgo\nValoraciones en datos estructurados sin reseñas visibles: {len(falsas)}\n" + "".join(f"- {r}\n" for r in falsas[:30]) + ("\nQuitarlas: Google las trata como engañosas.\n" if falsas else "\nNinguna.\n")
    tx += f"\n## Cómo conseguir reseñas reales\n1. Correo a los 14 días del alta (remitente {CFG['correo_marca']}): «¿Nos cuentas en una frase qué te ha servido? Podemos publicarla con tu nombre de pila.»\n2. Perfil gratuito en Trustpilot o Google Business y enlace en el correo.\n3. Solo cuando haya reseñas reales visibles, añadir este JSON-LD con los números reales:\n```json\n{{\"@type\":\"Organization\",\"name\":\"{CFG['marca']}\",\"aggregateRating\":{{\"@type\":\"AggregateRating\",\"ratingValue\":\"<real>\",\"reviewCount\":\"<real>\"}}}}\n```\nNunca inventar ni comprar reseñas.\n"
    w("cro", "resenas.md", "Reseñas reales", tx)
    if falsas: accion(2, f"{len(falsas)} páginas con valoraciones en datos estructurados sin reseñas visibles (riesgo de sanción).", venta=True, motor_id="r19")
    return R(f"{len(falsas)} páginas con valoraciones sin respaldo", len(falsas), 1, estado="aviso" if falsas else "ok")


@motor("r20_cls_imagenes_sin_tamano", "Imágenes sin ancho y alto", "rendimiento", desc="Lee el tamaño real de cada imagen local sin ancho/alto y propone los valores exactos para evitar saltos de diseño (CLS).")
def r20():
    L = []; n = 0
    for p in indexables():
        for im in p.imgs:
            src = im.get("src") or ""
            if im.get("width") and im.get("height") or not src or src.startswith(("http", "data:")): continue
            rel = os.path.normpath(os.path.join(p.carpeta, src.split("?")[0])).replace(os.sep, "/") if not src.startswith("/") else src.lstrip("/").split("?")[0]
            d = img_dims(RAIZ / rel) if (RAIZ / rel).exists() else None
            n += 1
            if d and len(L) < 120: L.append(f"- {p.ruta}: `{src}` → width=\"{d[0]}\" height=\"{d[1]}\"")
    w("rendimiento", "imagenes_sin_tamano.md", "Imágenes sin tamaño", "\n".join(L) + "\n", "Añadir con CSS height:auto para que siga siendo adaptable.")
    return R(f"{n} imágenes sin ancho/alto", n, 1 if n else 0)


@motor("r21_fuentes_display_swap", "Carga de tipografías", "rendimiento", desc="Revisa las tipografías de Google y los @font-face: sin display=swap el texto queda invisible mientras cargan.")
def r21():
    mal = []
    for p in paginas():
        for m in re.finditer(r'href="(https://fonts\.googleapis\.com/[^"]+)"', p.html):
            if "display=swap" not in m.group(1): mal.append((p.ruta, "Google Fonts sin display=swap"))
    for f in [x for x in todos_los_archivos() if x.endswith(".css")]:
        t = (RAIZ / f).read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"@font-face\s*\{[^}]*\}", t):
            if "font-display" not in m.group(0): mal.append((f, "@font-face sin font-display"))
    w("rendimiento", "tipografias.md", "Tipografías", "\n".join(f"- {r}: {x}" for r, x in mal[:100]) or "Sin tipografías externas que mejorar.\n")
    return R(f"{len(mal)} tipografías sin font-display", len(mal), 1 if mal else 0)


@motor("r22_precarga_lcp", "Precarga de la imagen principal", "rendimiento", venta=True, desc="Elige la primera imagen del cuerpo de cada página principal y propone la etiqueta de precarga para que la página parezca lista antes.")
def r22():
    L = []
    for p in sorted(contenido(150), key=lambda p: (-p.palabras, p.ruta))[:40]:
        if "rel=\"preload\"" in p.html and "as=\"image\"" in p.html: continue
        im = next((i for i in p.imgs if i.get("src") and not i["src"].startswith("data:") and not i.get("loading") == "lazy"), None)
        if im: L.append(f"- {p.ruta}: `<link rel=\"preload\" as=\"image\" href=\"{im['src']}\">`")
    w("rendimiento", "precarga.md", "Precarga de la imagen principal", "\n".join(L[:30]) + "\n", "Solo en las páginas más visitadas: precargar de más empeora la carga.")
    return R(f"{len(L)} páginas con candidata a precarga", len(L), 1 if L else 0)


@motor("r23_404_util", "Página 404 que retiene visitas", "cro", venta=True, desc="Comprueba que 404.html tenga noindex, enlace a la portada y al menú principal para no perder a quien llega a un enlace roto.")
def r23():
    p = next((q for q in paginas() if q.ruta == "404.html"), None)
    if not p: return R("no existe 404.html", 1, 1, estado="aviso")
    f = []
    if not p.p.noindex: f.append("sin noindex")
    if not any(resolver(p, h) == "index.html" for h, _ in p.links): f.append("sin enlace a la portada")
    if len(p.links) < 4: f.append("menos de 4 enlaces (sin menú útil)")
    w("cro", "pagina_404.md", "Página 404", "\n".join(f"- {x}" for x in f) or "La página 404 retiene al visitante.\n")
    return R(f"{len(f)} carencias en la 404", len(f), 1 if f else 0)


@motor("r24_noopener_vivo", "Enlaces externos seguros (noopener)", "seguridad", fase=0, desc="Añade en vivo rel=\"noopener\" a los enlaces target=_blank que no lo tienen (evita que la página abierta controle la nuestra).")
def r24():
    hechas = 0
    for p in list(indexables()):
        if hechas >= 80 or not re.search(r'(?i)target=["\']_blank', p.html): continue
        def f(frag):
            def r(m):
                t = m.group(0)
                if not re.search(r"(?i)target=[\"']_blank", t): return t
                if re.search(r"(?i)\brel=", t):
                    return t if "noopener" in t.lower() else re.sub(r'(?i)rel=(["\'])', r'rel=\1noopener ', t, 1)
                return t[:-1].rstrip("/").rstrip() + ' rel="noopener">'
            return re.sub(r"(?is)<a\b[^>]*>", r, frag)
        nuevo = fuera_de_scripts(p.html, f)
        if nuevo != p.html and cambiar(p.ruta, nuevo, "rel=noopener en enlaces externos", "r24"): hechas += 1
    return R(f"{hechas} páginas con enlaces externos protegidos", hechas, 0, dict(aplicadas=hechas))


@motor("r25_enlaces_afiliados_rel", "Enlaces de afiliado bien marcados", "legal", venta=True, desc="Detecta enlaces salientes con parámetros de afiliado (ref, aff, tag, partner) sin rel=\"sponsored\" y comprueba que haya aviso de afiliación.")
def r25():
    pat = re.compile(r"[?&](ref|aff|affiliate|partner|tag|utm_medium=affiliate|via)=", re.I); mal = []; hay = 0
    for p in indexables():
        for m in re.finditer(r'(?is)<a\b[^>]*href="(https?://[^"]+)"[^>]*>', p.html):
            if dominio() in m.group(1) or not pat.search(m.group(1)): continue
            hay += 1
            if "sponsored" not in m.group(0).lower(): mal.append((p.ruta, m.group(1)[:80]))
    aviso = any(re.search(r"(?i)afiliad|affiliate|comisi[oó]n", p.texto) for p in indexables())
    w("legal", "afiliados_rel.md", "Enlaces de afiliado", f"Enlaces de afiliado: {hay}; sin rel=sponsored: {len(mal)}; aviso de afiliación visible: {'sí' if aviso else 'NO'}\n\n" + "\n".join(f"- {r}: {u}" for r, u in mal[:60]) + "\n")
    return R(f"{hay} enlaces de afiliado, {len(mal)} sin rel=sponsored", len(mal) + (1 if hay and not aviso else 0), 1 if mal or (hay and not aviso) else 0)


@motor("r26_sitemap_urls_sobran", "URLs de más en el mapa del sitio", "seo", desc="Revisa que cada URL del sitemap exista, no tenga noindex y su canonical sea ella misma; las que no, hacen perder confianza a Google.")
def r26():
    sm = RAIZ / "sitemap.xml"
    if not sm.exists(): return R("no hay sitemap.xml", 1, 1, estado="aviso")
    locs = re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8", errors="replace")); idx = {p.url: p for p in paginas()}; mal = []
    for u in locs:
        p = idx.get(u) or idx.get(u.rstrip("/") + "/")
        if not p:
            r = u.replace(f"https://{dominio()}/", "") or "index.html"
            if not existe(r): mal.append((u, "no existe en el repositorio"))
        elif p.p.noindex: mal.append((u, "tiene noindex"))
        elif p.canon and p.canon.rstrip("/") != u.rstrip("/") and p.canon.startswith("http"): mal.append((u, f"canonical apunta a {p.canon[:70]}"))
    w("seo", "sitemap_sobran.md", "URLs de más en el sitemap", f"URLs en el sitemap: {len(locs)}; con problema: {len(mal)}\n\n" + "\n".join(f"- {u}: {x}" for u, x in mal[:100]) + "\n")
    return R(f"{len(mal)} URLs del sitemap con problema de {len(locs)}", len(mal), 1 if mal else 0)


@motor("r27_alt_calidad", "Calidad del texto alternativo", "accesibilidad", desc="No basta con tener alt: revisa los que son nombres de archivo, la palabra «imagen», repetidos o de más de 125 caracteres.")
def r27():
    mal = []
    for p in indexables():
        for im in p.imgs:
            a = (im.get("alt") or "").strip()
            if not a: continue
            if re.search(r"\.(png|jpe?g|webp|svg)$", a, re.I) or a.lower() in ("imagen", "image", "foto", "photo", "logo", "img") or len(a) > 125 or re.fullmatch(r"[A-Za-z]+[-_ ]?\d+", a): mal.append((p.ruta, a[:60]))
    w("accesibilidad", "alt_calidad.md", "Calidad del texto alternativo", "\n".join(f"- {r}: «{a}»" for r, a in mal[:100]) or "Sin alt de baja calidad.\n")
    return R(f"{len(mal)} textos alternativos de baja calidad", len(mal), 1 if mal else 0)


@motor("r29_x_default", "Hreflang x-default", "seo", desc="Comprueba que las páginas con hreflang incluyan x-default, la versión para quien no coincide con ningún idioma.")
def r29():
    con = [p for p in indexables() if p.p.hl]; sin = [p.ruta for p in con if "x-default" not in p.p.hl]
    w("seo", "x_default.md", "Hreflang x-default", f"Páginas con hreflang: {len(con)}; sin x-default: {len(sin)}\n\n" + "\n".join(f"- {r}" for r in sin[:100]) + "\n")
    return R(f"{len(sin)} páginas con hreflang sin x-default de {len(con)}", len(sin), 1 if sin else 0)


@motor("r30_slugs_url", "Calidad de las direcciones (slugs)", "seo", desc="Revisa direcciones largas, con mayúsculas, guiones bajos, fechas o números sueltos que restan claridad y clics.")
def r30():
    mal = []
    for p in indexables():
        s = p.ruta.rsplit("/", 1)[-1].replace(".html", "")
        f = []
        if len(s) > 75: f.append("más de 75 caracteres")
        if re.search(r"[A-Z]", s): f.append("mayúsculas")
        if "_" in s: f.append("guion bajo")
        if len(s.split("-")) > 11: f.append("demasiadas palabras")
        if f: mal.append((p.ruta, f))
    w("seo", "slugs.md", "Direcciones mejorables", "\n".join(f"- {r}: {', '.join(f)}" for r, f in mal[:100]) + "\n", "Cambiar una dirección exige redirección 301; solo en páginas nuevas.")
    return R(f"{len(mal)} direcciones mejorables", len(mal), 1 if mal else 0)


@motor("r32_descripciones_accion", "Descripciones que invitan al clic", "seo", venta=True, desc="Puntúa las meta descripciones por beneficio y llamada a la acción (gratis, guía, paso a paso, descarga...) y propone cierres para las más frías.")
def r32():
    ver = ("gratis", "free", "guía", "guide", "paso a paso", "step", "descarga", "download", "temas", "topics", "resumen", "summary", "plan", "ejemplos", "examples", "aprende", "learn", "descubre", "discover")
    frias = [p for p in indexables() if p.desc and len(p.desc) > 40 and not any(v in p.desc.lower() for v in ver)]
    w("seo", "descripciones_frias.md", "Descripciones sin invitación", "\n".join(f"- {p.ruta}: «{p.desc[:110]}» → añadir {'«Gratis · paso a paso»' if p.es else '“Free · step by step”'}" for p in frias[:80]) + "\n")
    if frias: accion(4, f"{len(frias)} descripciones de página sin invitación al clic (propuestas/seo/descripciones_frias.md).", venta=True, motor_id="r32")
    return R(f"{len(frias)} descripciones sin beneficio ni invitación", len(frias), 1 if frias else 0)
