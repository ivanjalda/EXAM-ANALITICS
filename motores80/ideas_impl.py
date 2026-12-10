# -*- coding: utf-8 -*-
"""Motores i01-i37: las ideas que la capa de evolución (ideas.json) proponía, ahora convertidas en motores reales."""
import json, os, re, subprocess
from collections import Counter, defaultdict
from nucleo import *
from base2 import *
from ventas_seo import GANCHOS_ES, GANCHOS_EN, _cubre

PRIOR = "prioridad: primero lo que está más cerca del dinero"


# ------------------------------------------------------------------ SEO
@motor("i01_enlaces_ancla_variados", "Anclas de enlace descriptivas", "seo", desc="Detecta anclas genéricas («haz clic aquí», «read more») y destinos con una sola ancla repetida; propone anclas descriptivas por destino.")
def i01():
    dest = defaultdict(Counter); gen = []
    G = {"aquí", "aqui", "haz clic aquí", "click here", "here", "más", "mas", "leer más", "read more", "ver más", "más info", "more", "link", "enlace", "ver", "learn more", "saber más"}
    nombre = {p.ruta: (p.h1[0] if p.h1 else p.titulo) for p in indexables()}
    for p in paginas():
        for h, t in enlaces_cuerpo(p):
            r = resolver(p, h)
            if not r or "#" in h: continue
            r = normal(r); tl = t.strip().lower()
            if r == p.ruta or not tl: continue
            dest[r][tl] += 1
            if tl in G: gen.append((p.ruta, r, t))
    rep = []
    for r, c in dest.items():
        n = sum(c.values()); top, k = c.most_common(1)[0]
        if n >= 5 and k / n >= 0.8 and r in nombre and top not in nombre[r].lower(): rep.append((r, top, n))
    L = [f"- `{o}` → `{d}` con ancla «{t}»; usar «{nombre.get(d, d)[:70]}»" for o, d, t in gen[:60]]
    L2 = [f"- `{r}`: {n} enlaces, casi todos con «{t}»; variar entre «{nombre[r][:60]}» y una frase que describa el beneficio" for r, t, n in rep[:40]]
    w("seo", "anclas.md", "Anclas de enlace", "## Anclas genéricas\n" + ("\n".join(L) or "- Ninguna.") + "\n\n## Destinos con una sola ancla\n" + ("\n".join(L2) or "- Ninguno.") + "\n")
    return R(f"{len(gen)} anclas genéricas y {len(rep)} destinos con ancla única", len(gen) + len(rep), 1 if gen or rep else 0)


def _paises():
    out = []
    for x in neg().get("paises", []): out.append((x, x))
    cat = leer(RAIZ / "data" / "catalogo.json", {}).get("paises", {})
    for v in cat.values(): out.append((v.get("es", ""), v.get("en", "")))
    for f in sorted(RAIZ.glob("lang_*.json")):
        j = leer(f, {}); c = j.get("countries", {})
        for a, b in zip(c.get("es", []), c.get("en", [])): out.append((a, b))
    vistos = set(); res = []
    for a, b in out:
        if a and a not in vistos: vistos.add(a); res.append((a, b or a))
    return res


@motor("i02_paginas_ciudad_pais", "Páginas por país", "seo", venta=True, desc="Cruza los países del negocio y del catálogo con los títulos de la web y propone las páginas por país que faltan, con título listo.")
def i02():
    pl = CFG.get("plantilla_pais", {"es": "{marca} en {pais}", "en": "{marca} in {pais}"})
    ps = indexables(); falta = []; hechos = 0
    for a, b in _paises():
        txt = [(p.titulo + " " + " ".join(p.h1) + " " + p.ruta).lower() for p in ps]
        if any(a.lower() in t or b.lower() in t for t in txt): hechos += 1; continue
        falta.append((a, b))
    L = [f"- {a} / {b}: ES «{pl['es'].format(pais=a, marca=CFG['marca'])}» · EN «{pl['en'].format(pais=b, marca=CFG['marca'])}»" for a, b in falta[:40]]
    w("seo", "paginas_pais.md", "Páginas por país que faltan", f"Países cubiertos por algún título o URL: {hechos}. Faltan {len(falta)}.\n\n" + "\n".join(L) + "\n")
    if falta: accion(3, f"{len(falta)} países sin página propia (lista en propuestas/seo/paginas_pais.md).", venta=True, motor_id="i02")
    return R(f"{len(falta)} países sin página propia de {hechos + len(falta)}", len(falta), 1 if falta else 0)


@motor("i03_glosario_terminos", "Glosario de términos", "seo", venta=True, desc="Crea el borrador de página glosario con los términos que más se repiten en los encabezados de la web y enlaza a la guía de cada uno.")
def i03():
    for idi in ("es", "en"):
        c = defaultdict(set)
        for p in contenido(150):
            if p.es != (idi == "es"): continue
            for _, t in [("h", x) for x in p.h2 + p.h1]:
                for tk in set(tokens(t, 4)): c[tk].add(p.ruta)
        top = sorted(((len(v), k) for k, v in c.items() if len(v) >= 3), reverse=True)[:40]
        if not top: continue
        mapa = {p.ruta: p for p in indexables()}
        filas = []
        for n, k in sorted(top, key=lambda x: x[1]):
            mejor = max(c[k], key=lambda r: (mapa[r].texto.lower().count(k), r))
            filas.append(f'<li><strong>{esc(k)}</strong> — {n} páginas · <a href="/{mejor}">{esc(mapa[mejor].h1[0][:80])}</a></li>' if idi == "es" else
                         f'<li><strong>{esc(k)}</strong> — {n} pages · <a href="/{mejor}">{esc(mapa[mejor].h1[0][:80])}</a></li>')
        cuerpo = ("<p>Los términos que más se repiten en las guías de la web, cada uno con la página donde mejor se explica.</p>" if idi == "es" else
                  "<p>The terms that come up most across our guides, each with the page that explains it best.</p>") + "<ul>" + "".join(filas) + "</ul>"
        escribir(PROP / "landings" / f"glosario-{idi}.html", borrador_html("Glosario" if idi == "es" else "Glossary", idi, cuerpo))
    return R("borradores de glosario ES/EN escritos", 2, 1)


@motor("i04_migas_pan", "Migas de pan (BreadcrumbList)", "seo", venta=True, fase=0, desc="Añade en vivo el dato estructurado BreadcrumbList (inicio > carpeta > página) con nombres reales a las páginas que no lo tienen (hasta 40 al día).")
def i04():
    hechas = 0; ya = 0; idx = {p.ruta: p for p in paginas()}
    for p in list(indexables()):
        if "/" not in p.ruta or p.ruta.endswith("/index.html") and p.ruta.count("/") == 1 or not p.h1: continue
        if any("BreadcrumbList" in x for x in p.ld) or "BreadcrumbList" in p.html: ya += 1; continue
        if hechas >= 40: break
        carpeta = p.ruta.split("/")[0]; items = [(CFG["marca"], f"https://{dominio()}/")]
        ci = idx.get(f"{carpeta}/index.html")
        if ci and ci.h1: items.append((ci.h1[0][:60], f"https://{dominio()}/{carpeta}/"))
        items.append((p.h1[0][:80], p.url))
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}
        bloque = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
        if "</head>" not in p.html: continue
        if cambiar(p.ruta, p.html.replace("</head>", bloque + "</head>", 1), "BreadcrumbList con nombres reales", "i04"): hechas += 1
    return R(f"{hechas} páginas con migas de pan nuevas ({ya} ya las tenían)", hechas, 0, dict(aplicadas=hechas))


@motor("i05_busquedas_cola_larga", "Búsquedas de cola larga", "seo", venta=True, desc="Combina cada palabra clave con intenciones de compra (gratis, paso a paso, precio, pdf...) y lista las combinaciones que ninguna página cubre.")
def i05():
    mod = {"es": CFG.get("intenciones_es", ["gratis", "paso a paso", "para principiantes", "precio", "mejor", "pdf", "ejemplos", "errores comunes"]),
           "en": CFG.get("intenciones_en", ["free", "step by step", "for beginners", "price", "best", "pdf", "examples", "common mistakes"])}
    ps = indexables(); falta = []
    for k, idi in kws():
        for m in mod[idi]:
            c = f"{k} {m}"
            if max((_cubre(p, c) for p in ps), default=0) < 0.75: falta.append((c, idi))
    falta = rota(falta, 40, 7)
    w("seo", "cola_larga.md", "Búsquedas de cola larga sin página", "\n".join(f"- ({i}) {c}" for c, i in falta) + "\n")
    if falta: accion(3, f"{len(falta)} búsquedas de cola larga sin página hoy (propuestas/seo/cola_larga.md).", venta=True, motor_id="i05")
    return R(f"{len(falta)} combinaciones de cola larga sin cubrir (muestra del día)", len(falta), 1 if falta else 0)


@motor("i06_resumen_tabla_contenido", "Índice en páginas largas", "seo", desc="Para páginas de más de 1500 palabras con 4 o más apartados y sin índice, prepara la tabla de contenido con anclas.")
def i06():
    L = []; n = 0
    for p in contenido(1500):
        if len(p.h2) < 4 or re.search(r'(?i)(id="(toc|indice|contenido)"|class="[^"]*\btoc\b)', p.html): continue
        n += 1
        if n <= 25:
            L.append(f"## {p.ruta}\n```html\n<nav aria-label=\"Contenido\"><ol>" + "".join(f'<li><a href="#{re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")}">{esc(t)}</a></li>' for t in p.h2[:12]) + "</ol></nav>\n```\n(añadir id a cada h2 con el mismo nombre)\n")
    w("contenido", "indices.md", "Índices de contenido", "\n".join(L) or "Ninguna página larga sin índice.\n")
    return R(f"{n} páginas largas sin índice", n, 1 if n else 0)


# ------------------------------------------------------------------ social
@motor("i07_carruseles_cuadro", "Carruseles desde tablas y listas", "social", venta=True, desc="Convierte tablas y listas reales de la web en esquemas de carrusel de 6 diapositivas con logo y enlace con UTM.")
def i07():
    cand = []
    for p in contenido(150):
        for t in tablas(p): cand.append((p, "tabla", [" · ".join(f[:3]) for f in t[1:]]))
        for l in listas(p): cand.append((p, "lista", l))
    cand = rota(cand, 6, 5); tx = ""
    for p, tipo, filas in cand:
        tit = p.h1[0][:80]
        tx += f"## {tit} ({tipo})\nDiapositiva 1: título «{tit}» + logo {logo_marca()}\n" + "".join(f"Diapositiva {i+2}: {f[:110]}\n" for i, f in enumerate(filas[:4])) + f"Diapositiva 6: «Más en {dominio()}» + {utm(p.url, 'instagram', 'carrusel')}\nFoto o fondo real con el logo; nada de renders planos.\n\n"
    w("social", "carruseles.md", "Carruseles listos", tx or "Sin tablas ni listas de 5 elementos hoy.\n", "Solo fotos de aspecto real y con el logo.")
    return R(f"{len(cand)} carruseles preparados de {sum(1 for _ in cand)} candidatos del día", len(cand), 1 if cand else 0)


@motor("i08_hilos_x", "Hilos para X y Threads", "social", venta=True, desc="Resume cada guía en un hilo de hasta 6 mensajes de 280 caracteres con el enlace y UTM al final.")
def i08():
    hilos = []; aptas = [(p, [(t, par) for t, par in secciones(p) if par]) for p in contenido(300)]
    for p, s in rota([x for x in aptas if len(x[1]) >= 3], 5, 3):
        msgs = [f"{p.h1[0][:150]} 🧵"] + [f"{i+1}/ {t}: {par}"[:278] for i, (t, par) in enumerate(s[:4])] + [f"{'Todo el detalle' if p.es else 'Full details'}: {utm(p.url, 'x', 'hilo')}"[:278]]
        hilos.append((p, msgs))
    tx = "".join(f"## {p.ruta}\n" + "\n".join(f"- {m}" for m in ms) + "\n\n" for p, ms in hilos)
    w("social", "hilos_x.md", "Hilos para X y Threads", tx or "Sin guías con 3 apartados con texto hoy.\n")
    return R(f"{len(hilos)} hilos preparados", len(hilos), 1 if hilos else 0)


@motor("i09_mejor_hora_publicar", "Mejor hora de publicación", "social", venta=True, desc="Cruza los datos de viralidad propios para recomendar la hora y el día por red; si aún no hay datos medidos, usa ventanas habituales marcadas como tales.")
def i09():
    v = leer(RAIZ / "data" / "viralidad.json", {}) or leer(RAIZ / "data" / "kit" / "viralidad.json", {}) or {}
    rk = v.get("ranking", {}); horas = rk.get("hora_utc") or rk.get("hora") or {}; dias = rk.get("dia") or {}; red = rk.get("red") or {}
    base = CFG.get("ventanas_base", {"instagram": "12:00 y 18:00 (hora local del público)", "tiktok": "19:00-21:00", "pinterest": "20:00-23:00", "facebook": "13:00-16:00", "x": "08:00-10:00", "email": "martes o jueves, 09:00-10:00"})
    if horas or dias:
        top = lambda d: ", ".join(f"{k} ({round(x, 1) if isinstance(x, (int, float)) else x})" for k, x in sorted(d.items(), key=lambda kv: -(kv[1] if isinstance(kv[1], (int, float)) else 0))[:3])
        tx = f"Con datos propios.\n- Mejores horas: {top(horas) or '-'}\n- Mejores días: {top(dias) or '-'}\n- Mejores redes: {top(red) or '-'}\n"; src = "datos propios"
    else:
        tx = "AÚN SIN DATOS PROPIOS MEDIDOS: estas son ventanas habituales, no resultados de esta web.\n" + "\n".join(f"- {k}: {x}" for k, x in base.items()) + "\n\nCuando haya al menos 3 publicaciones medidas por categoría, este motor pasa solo a los datos propios.\n"; src = "ventanas habituales"
    w("social", "mejor_hora.md", "Mejor hora de publicación", tx)
    return R(f"recomendación basada en {src}", 1, 1)


@motor("i10_reciclar_contenido", "Reciclaje de contenido", "social", venta=True, desc="Elige los 10 contenidos con mejor alcance (o las guías más completas si aún no hay datos), guarda cuándo se promocionaron y propone volver a publicarlos cada 60 días con otro gancho.")
def i10():
    est = leer(DATOS / "reciclaje.json", {}); v = leer(RAIZ / "data" / "viralidad.json", {}) or {}
    mejores = [x.get("url") or x.get("ruta") for x in v.get("publicaciones", []) if isinstance(x, dict) and (x.get("url") or x.get("ruta"))]
    mapa = {p.url: p for p in indexables()}; mapa.update({p.ruta: p for p in indexables()})
    base = [mapa[u] for u in mejores if u in mapa][:10] or sorted(contenido(300), key=lambda p: (-p.palabras, p.ruta))[:10]
    filas = []; due = 0
    for p in base:
        e = est.setdefault(p.ruta, dict(veces=0, ultimo=None))
        prox = (date.fromisoformat(e["ultimo"]) + timedelta(days=60)) if e["ultimo"] else HOY
        toca = prox <= HOY
        g = (GANCHOS_ES if p.es else GANCHOS_EN)[e["veces"] % 5].format(t=p.h1[0][:60])
        filas.append(f"| {p.ruta} | {g} | {'HOY' if toca else prox.isoformat()} | {e['veces']} |")
        if toca: due += 1; e["veces"] += 1; e["ultimo"] = HOY.isoformat()
    guardar_json(DATOS / "reciclaje.json", est)
    w("social", "reciclaje.md", "Reciclaje de contenido (cada 60 días)", "| Página | Gancho nuevo | Toca | Veces |\n|---|---|---|---|\n" + "\n".join(filas) + "\n", "Se publica solo con foto real y logo y pasa por el aviso «🚫 No publicar».")
    return R(f"{due} contenidos tocan hoy de {len(base)} en rotación", due, 1 if due else 0)


# ------------------------------------------------------------------ email
@motor("i11_asuntos_ab", "Asuntos A/B del boletín", "email", venta=True, desc="Prepara dos asuntos por boletín (beneficio frente a curiosidad), guarda las variantes y, si hay resultados propios en data/motores80/asuntos_resultados.json, declara el ganador.")
def i11():
    f = fecha_paginas(); rec = [p for d, p in sorted(((f.get(p.ruta), p) for p in contenido(120) if f.get(p.ruta)), key=lambda x: x[0], reverse=True)][:3]
    reg = leer(DATOS / "asuntos_ab.json", {}); res = leer(DATOS / "asuntos_resultados.json", {})
    for p in rec:
        t = p.h1[0][:55]; sid = f"{HOY.isoformat()}:{p.slug}"
        reg[sid] = dict(A=(f"{t}: lo esencial en 2 minutos" if p.es else f"{t}: the essentials in 2 minutes"), B=(f"¿Sabes qué falla casi siempre en {t[:35]}?" if p.es else f"Do you know what usually goes wrong with {t[:35]}?"), url=p.url)
    reg = dict(sorted(reg.items())[-40:]); guardar_json(DATOS / "asuntos_ab.json", reg)
    gan = []
    for sid, r in res.items():
        a, b = r.get("A", {}), r.get("B", {})
        if a.get("enviados", 0) >= 100 and b.get("enviados", 0) >= 100:
            ta, tb = a["abiertos"] / a["enviados"], b["abiertos"] / b["enviados"]; gan.append((sid, "A" if ta >= tb else "B", round(max(ta, tb) * 100, 1)))
    w("email", "asuntos_ab.md", "Asuntos A/B", "\n".join(f"- {s}\n  - A: {v['A']}\n  - B: {v['B']}" for s, v in list(reg.items())[-6:]) + "\n\nGanadores medidos: " + (", ".join(f"{s} → {g} ({o} % abiertos)" for s, g, o in gan) or "sin resultados todavía (volcar aperturas de Brevo en data/motores80/asuntos_resultados.json)") + "\n")
    return R(f"{len(rec)} pares de asuntos nuevos; {len(gan)} ganadores medidos", len(rec), 1 if rec else 0)


@motor("i12_segmentos_intereses", "Segmentos por interés", "email", venta=True, desc="Define segmentos de la lista por carpeta de contenido leída (ya con etiqueta UTM por segmento) listos para crear en Brevo.")
def i12():
    c = Counter(p.ruta.split("/")[0] for p in indexables() if "/" in p.ruta)
    seg = [(k, n) for k, n in c.most_common(10) if n >= 3]
    tx = "".join(f"- **{k}** ({n} páginas): contacto que visitó `/{k}/` 2 o más veces en 30 días · enlaces de correo con `utm_content=seg-{k}` · mensaje: la guía más reciente de la carpeta + el paso siguiente hacia Premium\n" for k, n in seg)
    w("email", "segmentos.md", "Segmentos por interés", tx or "Aún sin carpetas con 3 o más páginas.\n", "Solo con personas que dieron su permiso; baja visible en cada correo.")
    return R(f"{len(seg)} segmentos propuestos", len(seg), 1 if seg else 0)


@motor("i13_secuencia_premium", "Secuencia hacia Premium", "email", venta=True, desc="Borrador de 4 correos para pasar de gratis a Premium usando solo lo que Premium incluye hoy en la web; nunca toca precios ni pagos.")
def i13():
    inc, precio = premium_info(); es = es_marca()
    if not inc: return R("sin lista de lo que incluye Premium en negocio.json ni en la configuración", 0, 0, estado="aviso")
    top = sorted(contenido(300), key=lambda p: (-p.palabras, p.ruta))[:3]
    u = lambda i: utm(top[i % len(top)].url, "email", "premium") if top else f"https://{dominio()}/"
    pr = f" ({precio})" if precio else ""
    pasos = [("día 0", "Tu primer paso gratis" if es else "Your free first step", f"Valor gratis: {top[0].h1[0] if top else CFG['marca']} → {u(0)}"),
             ("día 3", "Lo que te estás perdiendo" if es else "What you are missing", f"Una muestra real de Premium: {inc[0]}"),
             ("día 7", "Todo lo que incluye Premium" if es else "Everything Premium includes", "; ".join(inc[:5]) + pr),
             ("día 12", "Última idea antes de decidir" if es else "One last thought before you decide", "Resumen de beneficios, cómo cancelar cuando quieras y botón a los planes. Sin urgencias falsas.")]
    tx = "".join(f"## Correo {i+1} ({d})\nAsunto: {a}\nCuerpo: {c}\n\n" for i, (d, a, c) in enumerate(pasos))
    w("email", "secuencia_premium.md", "Secuencia gratis → Premium", tx, f"Remitente {CFG['correo_marca']}. Borrador: lo envía el dueño desde Brevo.")
    return R("4 correos de la secuencia hacia Premium", 4, 1)


# ------------------------------------------------------------------ CRO
@motor("i14_pruebas_titulares", "Pruebas de titulares de la portada", "cro", venta=True, desc="Propone dos titulares alternativos para la portada, con el fragmento para medir clics con el contador propio, y registra el plan de la prueba.")
def i14():
    ps = {p.ruta: p for p in paginas()}; h = ps.get("index.html")
    if not h: return R("no hay portada index.html", 0, 0, estado="aviso")
    act = (h.h1[0] if h.h1 else h.titulo)[:90]; kw = CFG.get("keywords_es" if h.es else "keywords_en", [""])[0]
    A = f"{kw.capitalize()}: {CFG['descripcion'][:70]}"; B = ("Descubre " if h.es else "Discover ") + (CFG["descripcion"][:90]).lower()
    guardar_json(DATOS / "pruebas_titulares.json", dict(inicio=HOY.isoformat(), actual=act, A=A, B=B, medida="clics en el botón principal por variante (analítica propia)"))
    w("cro", "titulares.md", "Prueba de titulares de la portada", f"- Actual: {act}\n- Variante A: {A}\n- Variante B: {B}\n\nFragmento: asignar la variante por hash de la fecha, guardar `variante` en localStorage y enviar un evento «cta_click» con la variante a la analítica propia. Dejar correr 14 días y quedarse con la que más clics logre.\n")
    return R("plan de prueba de titulares preparado", 1, 1)


@motor("i15_formularios_cortos", "Formularios más cortos", "cro", venta=True, desc="Cuenta los campos de cada formulario (también los escritos dentro de plantillas JavaScript) y propone quitar los que sobran por encima de 4.")
def i15():
    largos = []; total = 0
    for p in paginas():
        for m in re.finditer(r"(?is)<form\b.*?</form>", p.html):
            total += 1
            n = len([x for x in re.findall(r"(?is)<(input|select|textarea)\b([^>]*)>", m.group(0)) if not re.search(r'type=["\'](hidden|submit|button|checkbox)', x[1])])
            if n > 4: largos.append((p.ruta, n))
    for f in [RAIZ / "assets" / "app.js", RAIZ / "app.js", RAIZ / "turbo.js"]:
        if f.exists():
            t = f.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"(?is)<form\b.*?</form>", t):
                total += 1; n = len(re.findall(r"(?i)<(?:input|select|textarea)\b(?![^>]*type=[\"'](?:hidden|submit|button|checkbox))", m.group(0)))
                if n > 4: largos.append((f.name, n))
    w("cro", "formularios.md", "Formularios con demasiados campos", "\n".join(f"- {r}: {n} campos; dejar correo (y contraseña si hace falta) y pedir el resto después" for r, n in largos) or f"Todos los formularios ({total}) tienen 4 campos o menos.\n")
    return R(f"{len(largos)} formularios con más de 4 campos de {total}", len(largos), 1 if largos else 0)


OBJ = {"precio": ("precio", "price", "cuesta", "€/mes", "per month", "gratis", "free"),
       "confianza": ("fuente oficial", "official", "oficiales", "datos reales", "real data", "oficial"),
       "tiempo": ("minutos", "minutes", "rápido", "quick", "en 5", "en 10", "al día", "per day"),
       "cancelar": ("cancela", "cancel", "sin permanencia", "no commitment", "devolución", "refund"),
       "privacidad": ("privacidad", "privacy", "no vendemos", "datos personales", "personal data"),
       "para_quien": ("para quién", "who is it for", "principiantes", "beginners", "estudiantes", "students")}


@motor("i16_preguntas_objeciones", "Objeciones de compra cubiertas", "cro", venta=True, desc="Comprueba, para cada objeción típica (precio, confianza, tiempo, cancelar, privacidad, para quién), si las páginas de conversión la responden y propone dónde añadirla.")
def i16():
    money = [p for p in indexables() if any(c.strip("/").lower() in (p.ruta + " ".join(h for h, _ in p.links)).lower() for c in CFG.get("cta_urls", [])) and p.palabras > 100] or [p for p in indexables() if p.ruta == "index.html"]
    texto = " ".join(p.texto.lower() for p in indexables()) + " " + " ".join((RAIZ / f).read_text(encoding="utf-8", errors="replace").lower() for f in ("assets/app.js", "app.js", "turbo.js") if (RAIZ / f).exists())
    sin = [k for k, ws in OBJ.items() if not any(x in texto for x in ws)]
    cub = {k: sum(1 for p in money if any(x in p.texto.lower() for x in ws)) for k, ws in OBJ.items()}
    w("cro", "objeciones.md", "Objeciones de compra", "\n".join(f"- {k}: responde en {n} de {len(money)} páginas de conversión" + (" → AÑADIR una respuesta corta junto al botón" if n == 0 else "") for k, n in cub.items()) + "\n")
    if sin: accion(2, f"Objeciones sin respuesta en toda la web: {', '.join(sin)} (propuestas/cro/objeciones.md).", venta=True, motor_id="i16")
    return R(f"{len(sin)} objeciones sin respuesta en la web; {sum(1 for n in cub.values() if n == 0)} sin respuesta en páginas de conversión", len(sin), 1 if sin else 0)


@motor("i17_garantia_visible", "Garantía visible junto al botón", "cro", venta=True, desc="Mira el texto alrededor de cada enlace de pago o alta y comprueba que aparezca «cancela cuando quieras», garantía o gratis; lista los botones sin esa tranquilidad.")
def i17():
    cta = [c.lower() for c in CFG.get("cta_urls", [])]; PAL = ("garant", "devoluc", "cancela", "cancel", "sin permanencia", "gratis", "free", "refund", "no card", "sin tarjeta")
    sin = []; n = 0
    for p in indexables():
        h = cuerpo_html(p)
        for m in re.finditer(r'(?is)<a\b[^>]*href="([^"]*)"[^>]*>', h):
            if not any(c in m.group(1).lower() for c in cta): continue
            n += 1; ctx = limpio(h[max(0, m.start() - 400): m.end() + 400]).lower()
            if not any(x in ctx for x in PAL): sin.append((p.ruta, m.group(1)[:60]))
    w("cro", "garantia.md", "Garantía visible junto al botón", "\n".join(f"- {r} → {u}: añadir «Cancela cuando quieras» o la garantía real junto al botón" for r, u in sin[:150]) or "Todos los botones tienen tranquilidad cerca.\n", "Usar solo garantías que el negocio ya ofrece de verdad.")
    if sin: accion(3, f"{len(sin)} botones de alta/pago sin garantía ni «cancela cuando quieras» cerca.", venta=True, motor_id="i17")
    return R(f"{len(sin)} de {n} botones de conversión sin garantía cerca", len(sin), 1 if sin else 0)


# ------------------------------------------------------------------ alianzas y comunidad (búsquedas listas para abrir; nada se envía)
def _lista_busqueda(plantillas, extra=""):
    L = []
    for k, idi in kws()[:12]:
        for nom, url in plantillas: L.append(f"- [{nom}: {k}]({url.format(q=bus(k + extra))})")
    return L


@motor("i18_podcasts_invitado", "Podcasts para ser invitado", "alianzas", venta=True, desc="Enlaces de búsqueda listos (Listen Notes y Apple Podcasts) por palabra clave y un mensaje de presentación con 3 temas reales de la web.")
def i18():
    top = sorted(contenido(300), key=lambda p: (-p.palabras, p.ruta))[:3]
    L = _lista_busqueda([("Listen Notes", "https://www.listennotes.com/search/?q={q}"), ("Apple Podcasts", "https://podcasts.apple.com/search?term={q}")])[:24]
    msg = f"«Hola, soy del equipo de {CFG['marca']} ({dominio()}). Podemos hablar de: " + "; ".join(p.h1[0][:60] for p in top) + ". Material gratuito para vuestra audiencia. ¿Os encaja?»"
    w("alianzas", "podcasts.md", "Podcasts para ser invitado", "## Búsquedas\n" + "\n".join(L) + "\n\n## Mensaje\n" + msg + "\n\nAviso: nada se envía solo; indicar siempre la relación comercial.\n")
    return R(f"{len(L)} búsquedas de podcasts y 1 mensaje", len(L), 1)


@motor("i19_guest_posts", "Artículos de invitado", "alianzas", venta=True, desc="Propone 5 temas de artículo de invitado con el ángulo, la página a la que enlazar y las búsquedas de blogs que aceptan colaboraciones.")
def i19():
    top = rota(sorted(contenido(300), key=lambda p: (-p.palabras, p.ruta)), 5, 2)
    tx = "".join(f"- Tema: «{p.h1[0][:80]}» → enlazar a {utm(p.url, 'guest', 'articulo')}\n" for p in top)
    L = _lista_busqueda([("Escribe para nosotros", 'https://www.google.com/search?q=%22escribe+para+nosotros%22+{q}'), ("Write for us", 'https://www.google.com/search?q=%22write+for+us%22+{q}')])[:16]
    w("alianzas", "articulos_invitado.md", "Artículos de invitado", "## Temas\n" + tx + "\n## Dónde buscar\n" + "\n".join(L) + "\n")
    return R(f"{len(top)} temas de invitado", len(top), 1 if top else 0)


@motor("i20_universidades_recursos", "Páginas de recursos donde pedir enlace", "alianzas", venta=True, desc="Elige las páginas propias con más fuentes oficiales y más tablas (las que merece enlazar) y da las búsquedas de páginas de recursos de centros y asociaciones.")
def i20():
    sc = []
    for p in contenido(250):
        of = sum(1 for h, _ in p.links if re.search(r"\.(gob|gov|edu|org)\b|\.gob\.es|\.edu\.", h))
        sc.append((of + 3 * len(tablas(p)), p))
    top = [p for s, p in sorted(sc, key=lambda x: (-x[0], x[1].ruta))[:5] if s > 0]
    L = _lista_busqueda([("Recursos .edu", "https://www.google.com/search?q=site%3A.edu+recursos+{q}"), ("Resources", "https://www.google.com/search?q=intitle%3Aresources+{q}")])[:16]
    w("alianzas", "paginas_recursos.md", "Páginas de recursos", "## Nuestras páginas más enlazables\n" + "\n".join(f"- {p.url} ({p.h1[0][:70]})" for p in top) + "\n\n## Búsquedas\n" + "\n".join(L) + "\n")
    return R(f"{len(top)} páginas enlazables y {len(L)} búsquedas", len(top), 1 if top else 0)


@motor("i21_preguntas_quora", "Preguntas de Quora", "comunidad", venta=True, desc="Búsquedas de Quora por palabra clave y borrador de respuesta útil tomado de la página propia que mejor encaja, con aviso de que somos la marca.")
def i21():
    ps = contenido(200); L = []
    for k, idi in rota(kws(), 5, 3):
        mejor = max(ps, key=lambda p: (_cubre(p, k), p.ruta)) if ps else None
        if not mejor: continue
        par = (secciones(mejor) or [("", "")])[0][1] or mejor.desc or ""
        L.append(f"## {k}\nBuscar: https://www.quora.com/search?q={bus(k)}\nRespuesta: {par[:350]} … Más detalle en {utm(mejor.url, 'quora', 'respuesta')} (aviso: soy de {CFG['marca']}).\n")
    w("comunidad", "quora.md", "Preguntas de Quora", "\n".join(L) or "Sin páginas para responder hoy.\n", "Leer las normas de cada espacio; respuesta útil primero, enlace después.")
    return R(f"{len(L)} respuestas de Quora preparadas", len(L), 1 if L else 0)


@motor("i22_grupos_facebook", "Grupos de Facebook del nicho", "comunidad", venta=True, desc="Búsquedas de grupos de Facebook por palabra clave y lista de comprobación de las normas de autopromoción antes de publicar.")
def i22():
    L = _lista_busqueda([("Grupos", "https://www.facebook.com/search/groups/?q={q}")])[:14]
    w("comunidad", "grupos_facebook.md", "Grupos de Facebook", "\n".join(L) + "\n\nAntes de publicar: leer las normas fijadas, ¿permiten enlaces?, ¿hay día de promoción?, aportar valor primero, decir que somos la marca.\n")
    return R(f"{len(L)} búsquedas de grupos", len(L), 1)


@motor("i23_guia_pdf_gumroad", "Guía PDF para Gumroad", "marketplace", venta=True, desc="Elige una guía real de la web y escribe la ficha de venta (título, bullets, para quién, contenido del PDF con logo); el precio lo decide siempre el dueño.")
def i23():
    p = (rota(sorted(contenido(500), key=lambda p: (-p.palabras, p.ruta)), 1, 1) or [None])[0]
    if not p: return R("sin guías largas todavía", 0, 0, estado="aviso")
    s = secciones(p)
    tx = f"# Ficha: {p.h1[0]}\n- Plataforma: Gumroad (o Hotmart/KDP)\n- Título: {p.h1[0][:90]}\n- Descripción corta: {(p.desc or p.texto[:160])[:200]}\n- Contenido del PDF (con el logo en portada y pie, orden de la guía original):\n" + "".join(f"  - {t}\n" for t, _ in s[:10]) + f"- Para quién: {CFG.get('publico') or neg().get('publico', '')}\n- Gancho gratis: la versión web {p.url}\n- Precio: lo decide el dueño (este motor no fija precios)\n- Aviso: indicar que es material informativo y no oficial.\n"
    w("marketplace", "gumroad_guia.md", "Guía PDF para Gumroad", tx)
    return R(f"ficha de guía PDF preparada: {p.ruta}", 1, 1)


@motor("i24_curso_mini_udemy", "Mini curso de 10 lecciones", "marketplace", venta=True, desc="Convierte las 10 páginas más completas de un mismo tema en el esquema de un mini curso (lecciones, objetivo y pregunta de repaso) para Udemy u otra plataforma.")
def i24():
    c = defaultdict(list)
    for p in contenido(300):
        if "/" in p.ruta: c[p.ruta.split("/")[0]].append(p)
    if not c: return R("sin carpetas con contenido", 0, 0, estado="aviso")
    k, ps = max(c.items(), key=lambda kv: (len(kv[1]), kv[0])); ps = sorted(ps, key=lambda p: (-p.palabras, p.ruta))[:10]
    tx = f"# Mini curso basado en `/{k}/`\n" + "".join(f"## Lección {i+1}: {p.h1[0][:80]}\n- Objetivo: {(p.desc or p.texto[:140])[:160]}\n- Pregunta de repaso: ¿Qué es lo más importante de «{p.h1[0][:50]}»?\n- Fuente: {p.url}\n\n" for i, p in enumerate(ps))
    w("marketplace", "mini_curso.md", "Mini curso", tx, "Plataformas: " + ", ".join(CFG.get("marketplaces", [])))
    return R(f"mini curso de {len(ps)} lecciones", len(ps), 1)


# ------------------------------------------------------------------ precios (solo propuesta)
def _precio_base():
    inc, pr = premium_info(); n = numero(pr or "")
    if n is None:
        for x in neg().get("productos", []):
            v = x.get("precio_eur") if x.get("precio_eur") is not None else x.get("precio")
            if isinstance(v, (int, float)): n = float(v)
    return n, pr


@motor("i25_anual_vs_mensual", "Plan anual", "precios", venta=True, desc="Calcula el ahorro de un plan anual con 2 meses gratis a partir del precio mensual ya publicado y escribe el texto; solo propuesta, no toca pagos.")
def i25():
    n, pr = _precio_base()
    if n is None: return R("no hay precio mensual publicado: sin cálculo", 0, 0, estado="aviso")
    anual = round(n * 10, 2); ahorro = round(n * 2, 2)
    w("precios", "plan_anual.md", "Plan anual (propuesta)", f"Precio mensual publicado: {pr or n}\n- Anual propuesto: {anual} (10 meses, 2 gratis) → ahorro {ahorro}\n- Texto ES: «Paga 10 meses y usa 12. Cancela cuando quieras.»\n- Text EN: “Pay for 10 months, get 12. Cancel anytime.”\n\nCrear el plan en Stripe NO se hace desde aquí: necesita permiso expreso del dueño.\n")
    accion(4, "Valorar plan anual (propuesta en propuestas/precios/plan_anual.md; necesita permiso del dueño).", venta=True, dueno=True, motor_id="i25")
    return R(f"plan anual propuesto: {anual} frente a {n} por mes", 1, 1)


@motor("i26_ancla_de_precio", "Precio ancla", "precios", venta=True, desc="Propone un plan superior (más servicio, no más texto) que haga más clara la oferta del plan central; solo propuesta.")
def i26():
    n, pr = _precio_base(); inc, _ = premium_info()
    sup = ["Todo lo del plan central", "Atención prioritaria y respuesta en 24 h", "Plan de estudio o de uso personalizado cada mes"]
    w("precios", "ancla.md", "Precio ancla (propuesta)", f"Plan central actual: {pr or 'sin precio publicado'} ({'; '.join(inc[:4]) or 'sin lista'})\n\nPlan superior propuesto:\n" + "\n".join(f"- {x}" for x in sup) + (f"\n- Precio orientativo: entre {round(n*2.5,2)} y {round(n*4,2)} (el dueño decide)\n" if n else "\n") + "\nEl plan central se destaca como «el más elegido» solo si lo es de verdad en los datos.\n")
    return R("plan superior propuesto como ancla", 1, 1)


# ------------------------------------------------------------------ contenido
@motor("i27_actualizar_cifras", "Cifras y años desactualizados", "contenido", desc="Detecta años pasados en títulos, h1, descripciones y frases tipo «en 2024» (sin tocar rangos que llegan al año actual) y propone actualizarlos.")
def i27():
    y = HOY.year; viejos = []
    for p in indexables():
        for campo, t in (("título", p.titulo), ("h1", " ".join(p.h1)), ("descripción", p.desc or "")):
            ys = [int(a) for a in re.findall(r"\b(20[12]\d)\b", t)]
            if ys and max(ys) < y: viejos.append((p.ruta, campo, max(ys)))
        for m in re.finditer(r"(?i)\b(?:en|in|de|for|desde|since)\s+(20[12]\d)\b", p.texto):
            if int(m.group(1)) < y - 1 and not re.search(r"20[12]\d\s*[–-]\s*20[12]\d", p.texto[max(0, m.start() - 20): m.end() + 20]): viejos.append((p.ruta, "texto", int(m.group(1)))); break
    w("contenido", "cifras_desactualizadas.md", "Años desactualizados", "\n".join(f"- {r} ({c}): {a}" for r, c, a in viejos[:200]) or "Sin años desactualizados.\n")
    return R(f"{len(viejos)} apariciones de años anteriores a {y}", len(viejos), 1 if viejos else 0)


@motor("i28_preguntas_comentarios", "Preguntas de los lectores", "contenido", venta=True, fuente="incidencias públicas del repositorio y datos propios", red=True, desc="Lee las incidencias públicas del repositorio y los datos del asistente que terminan en pregunta y las convierte en temas de artículo nuevo.")
def i28():
    q = []
    j = gh("issues?state=all&per_page=40") or []
    for x in j:
        if "pull_request" in x: continue
        t = (x.get("title") or "").strip()
        if t.endswith("?") or t.startswith(("¿", "How", "Cómo", "Qué", "What")): q.append(t)
    for f in (RAIZ / "data" / "preguntas_lectores.json", RAIZ / "data" / "dudas.json"):
        for x in (leer(f, []) or []):
            t = x if isinstance(x, str) else x.get("q", "")
            if t: q.append(t)
    w("contenido", "preguntas_lectores.md", "Preguntas de los lectores", "\n".join(f"- {t[:160]} → artículo propuesto: «{t.strip('¿?')[:90]}»" for t in q[:30]) or "Todavía no hay preguntas recibidas (ni incidencias, ni dudas guardadas).\n")
    return R(f"{len(q)} preguntas de lectores", len(q), 1 if q else 0)


@motor("i29_resumen_en_una_linea", "Resumen de una línea", "contenido", desc="Para las guías de más de 600 palabras sin resumen inicial, propone la frase de una línea y el bloque HTML listo.")
def i29():
    L = []; n = 0
    for p in contenido(600):
        if re.search(r'(?i)(tl;dr|en una l[ií]nea|in one line|resumen r[aá]pido|quick summary)', p.html[:6000]): continue
        base = (p.desc or (p.parrafos[0] if p.parrafos else "")).strip()
        if len(base) < 40: continue
        fr = re.split(r"(?<=[.!?])\s", base)[0][:170]; n += 1
        if n <= 30: L.append(f"- {p.ruta}: `<p class=\"resumen\"><strong>{'En una línea' if p.es else 'In one line'}:</strong> {esc(fr)}</p>`")
    w("contenido", "resumen_una_linea.md", "Resumen de una línea", "\n".join(L) or "Todas las guías largas ya tienen resumen.\n")
    return R(f"{n} guías largas sin resumen inicial", n, 1 if n else 0)


# ------------------------------------------------------------------ rendimiento / seguridad / fiabilidad / legal / diseño
@motor("i30_imagenes_webp", "Imágenes WebP", "rendimiento", desc="Convierte a WebP (con Pillow, si está) hasta 5 imágenes pesadas al día en propuestas/webp conservando el original y calcula el ahorro.")
def i30():
    pesadas = []
    for f in todos_los_archivos():
        if f.lower().endswith((".png", ".jpg", ".jpeg")) and (RAIZ / f).stat().st_size > 150000: pesadas.append((f, (RAIZ / f).stat().st_size))
    pesadas.sort(key=lambda x: -x[1]); hecho = 0; ahorro = 0
    try:
        from PIL import Image
        for f, tam in rota(pesadas, 5, 5):
            dst = PROP / "webp" / (os.path.splitext(f)[0] + ".webp")
            if dst.exists(): continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            Image.open(RAIZ / f).save(dst, "WEBP", quality=82, method=6)
            if dst.stat().st_size >= tam: dst.unlink(); continue
            hecho += 1; ahorro += tam - dst.stat().st_size
        modo = "Pillow disponible"
    except Exception:
        modo = "sin Pillow: solo lista"
    w("rendimiento", "webp.md", "Imágenes candidatas a WebP", "\n".join(f"- {f}: {t // 1024} KB" for f, t in pesadas[:50]) + f"\n\nConvertidas hoy: {hecho} (ahorro {ahorro // 1024} KB). Los originales no se tocan; las versiones están en propuestas/webp/.\n")
    return R(f"{len(pesadas)} imágenes pesadas; {hecho} convertidas ({modo})", len(pesadas), 1 if pesadas else 0)


@motor("i31_carga_perezosa", "Carga perezosa de imágenes", "rendimiento", fase=0, desc="Añade en vivo loading=\"lazy\" a las imágenes de cuerpo a partir de la tercera (fuera de scripts y de la cabecera), hasta 60 páginas al día.")
def i31():
    hechas = 0; imgs = 0
    for p in list(indexables()):
        if hechas >= 60: break
        if p.ruta in ("index.html", "404.html") or not re.search(r"(?i)<img\b", p.html): continue
        cnt = [0]
        def f(frag):
            def r(m):
                cnt[0] += 1; t = m.group(0)
                return t if cnt[0] <= 2 or re.search(r"(?i)\bloading\s*=", t) or re.search(r"(?i)\bfetchpriority\s*=", t) else t[:-1].rstrip("/").rstrip() + ' loading="lazy">'
            return re.sub(r"(?is)<img\b[^>]*>", r, frag)
        # la cabecera (header) cuenta como primer pantallazo: sus imágenes cuentan pero no se tocan
        nuevo = fuera_de_scripts(p.html, f)
        if nuevo != p.html and cambiar(p.ruta, nuevo, "loading=lazy en imágenes bajo el primer pantallazo", "i31"): hechas += 1; imgs += nuevo.count('loading="lazy"') - p.html.count('loading="lazy"')
    return R(f"{hechas} páginas con carga perezosa nueva", hechas, 0, dict(paginas=hechas))


@motor("i32_cabeceras_cloudflare", "Cabeceras de seguridad", "seguridad", fuente="web pública", frec="semanal", red=True, desc="Pide la portada y revisa las cabeceras de seguridad (HSTS, nosniff, referrer-policy, CSP, permissions-policy, frame); si faltan, deja la regla de Cloudflare para añadirlas.")
def i32():
    cod, h, ms = cabeceras(f"https://{dominio()}/")
    if cod == 0: return R("sin conexión con la web pública", 0, 0, estado="aviso")
    req = {"strict-transport-security": "HSTS", "x-content-type-options": "nosniff", "referrer-policy": "política de referente", "content-security-policy": "CSP", "permissions-policy": "permisos del navegador", "x-frame-options": "anti-iframe"}
    falta = [v for k, v in req.items() if k not in h]
    w("seguridad", "cabeceras.md", "Cabeceras de seguridad", f"Respuesta {cod} en {ms} ms.\nFaltan: {', '.join(falta) or 'ninguna'}.\n\nRegla de Cloudflare (Reglas > Transformar > Modificar cabecera de respuesta): X-Content-Type-Options: nosniff · Referrer-Policy: strict-origin-when-cross-origin · Permissions-Policy: camera=(), microphone=(), geolocation=() · X-Frame-Options: SAMEORIGIN. La CSP se prueba primero en modo «solo informar».\n")
    return R(f"{len(falta)} cabeceras de seguridad ausentes", len(falta), 1 if falta else 0, dict(faltan=falta))


@motor("i33_pruebas_formularios", "Prueba de formularios y altas", "fiabilidad", fuente="web pública", red=True, desc="Busca las direcciones a las que envían los formularios y los servicios de alta (workers, acciones) y comprueba cada día que responden, sin enviar datos.")
def i33():
    urls = set()
    for p in paginas():
        for m in re.finditer(r'(?is)<form\b[^>]*action="(https?://[^"]+)"', p.html): urls.add(m.group(1))
    for f in [RAIZ / "assets" / "app.js", RAIZ / "app.js", RAIZ / "turbo.js", RAIZ / "asistente" / "asistente.js"]:
        if f.exists():
            for u in re.findall(r"https://[a-z0-9.-]+\.(?:workers\.dev|pages\.dev|web\.app)[^\s\"'`)]*", f.read_text(encoding="utf-8", errors="replace")): urls.add(u.rstrip("\\"))
    for v in datos_cfg().values():
        if isinstance(v, str) and re.match(r"https://[a-z0-9.-]+\.(workers\.dev|pages\.dev|web\.app)", v): urls.add(v)
    res = []
    t0 = time.time()
    for u in sorted(urls)[:10]:
        if time.time() - t0 > 45: break
        c, _, ms = cabeceras(u.split("?")[0], 8, "GET"); res.append((u, c, ms))
    malos = [r for r in res if r[1] == 0 or r[1] >= 500]
    w("fiabilidad", "formularios_vivos.md", "Servicios de formularios", "\n".join(f"- {u}: {c} ({ms} ms)" for u, c, ms in res) or "No hay direcciones externas de formularios (el alta es interna).\n")
    if malos: accion(1, f"{len(malos)} servicio(s) de alta/formulario no responden (ver propuestas/fiabilidad/formularios_vivos.md).", venta=True, dueno=False, motor_id="i33")
    return R(f"{len(res)} servicios comprobados, {len(malos)} sin respuesta", len(malos), 1 if malos else 0, estado="aviso" if malos else "ok")


TRACK = [("googletagmanager", "Google Tag Manager"), ("google-analytics", "Google Analytics"), ("fbq(", "Pixel de Meta"), ("connect.facebook.net", "Pixel de Meta"), ("clarity.ms", "Microsoft Clarity"), ("hotjar", "Hotjar"), ("analytics.tiktok", "Pixel de TikTok"), ("snap.licdn", "LinkedIn Insight"), ("static.ads-twitter", "Pixel de X")]


@motor("i34_cookies_consentimiento", "Consentimiento de cookies", "legal", desc="Busca scripts de seguimiento de terceros y comprueba que exista un aviso de consentimiento que los condicione; lista los que cargan sin permiso.")
def i34():
    enc = Counter(); hay_consent = any((RAIZ / f).exists() for f in ("assets/consent.js", "consent.js", "cookies.html")) or any("consent" in p.html.lower() for p in indexables()[:20])
    for p in paginas():
        for k, nom in TRACK:
            if k in p.html: enc[nom] += 1
    for f in todos_los_archivos():
        if f.endswith(".js") and not f.startswith("cloudflare/"):
            t = (RAIZ / f).read_text(encoding="utf-8", errors="replace")
            for k, nom in TRACK:
                if k in t: enc[nom] += 1
    prob = bool(enc) and not hay_consent
    w("legal", "cookies.md", "Seguimiento y consentimiento", f"Aviso de consentimiento presente: {'sí' if hay_consent else 'NO'}\nSeguimiento de terceros encontrado: {dict(enc) or 'ninguno (analítica propia sin cookies)'}\n" + ("\nAcción: cargar esos scripts solo tras aceptar el aviso.\n" if prob else ""))
    return R(f"{len(enc)} tipos de seguimiento de terceros; consentimiento {'sí' if hay_consent else 'NO'}", len(enc), 1 if prob else 0, estado="aviso" if prob else "ok")


@motor("i35_contraste_colores", "Contraste de colores", "diseno", desc="Calcula el contraste (WCAG) entre los colores de marca y los pares texto/fondo escritos en el CSS; marca los que bajan de 4,5.")
def i35():
    cols = [c for c in colores_marca() if re.fullmatch(r"#[0-9a-fA-F]{3,6}", c or "")]
    L = []; malos = 0
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            r = contraste(a, b); L.append(f"- {a} sobre {b}: {r:.1f}:1 {'OK' if r >= 4.5 else ('solo texto grande' if r >= 3 else 'INSUFICIENTE')}")
    for f in [x for x in todos_los_archivos() if x.endswith(".css")][:6]:
        t = (RAIZ / f).read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"([^{}]+)\{([^}]*)\}", t):
            fg = re.search(r"(?<![-\w])color\s*:\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b", m.group(2)); bg = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b", m.group(2))
            if fg and bg:
                r = contraste(fg.group(1), bg.group(1))
                if r < 4.5: malos += 1; L.append(f"- {f} `{m.group(1).strip()[:50]}`: {fg.group(1)} sobre {bg.group(1)} = {r:.1f}:1")
    w("diseno", "contraste.md", "Contraste de colores", "\n".join(L[:120]) or "Sin pares que revisar.\n")
    return R(f"{malos} pares del CSS con contraste inferior a 4,5", malos, 1 if malos else 0)


@motor("i36_calidad_borradores", "Calidad de borradores", "ia", desc="Puntúa cada propuesta escrita por los motores (repeticiones, promesas de resultado, cifras sin fuente en la web) y señala las que no deberían salir sin revisar.")
def i36():
    corpus = " ".join(p.texto for p in indexables())[:400000]; pr = ("garantizado", "garantizamos", "100 %", "100%", "sin esfuerzo", "guaranteed", "get rich", "aprobar seguro")
    mal = []; n = 0
    for f in sorted((PROP).rglob("*")):
        if not f.is_file() or f.suffix not in (".md", ".html"): continue
        t = f.read_text(encoding="utf-8", errors="replace"); n += 1
        fr = [x.strip().lower() for x in re.split(r"[.\n]", t) if len(x.strip()) > 40]; rep = len(fr) - len(set(fr))
        prom = [x for x in pr if x in t.lower()]; cif = [c for c in re.findall(r"\b\d{2,}(?:[.,]\d+)?\s?%", t) if c not in corpus][:3]
        pts = round((rep / max(1, len(fr))) * 60 if len(fr) >= 5 else 0) + len(prom) * 20 + len(cif) * 10
        if pts >= 25: mal.append((str(f.relative_to(RAIZ)), pts, rep, prom, cif))
    guardar_json(DATOS / "calidad_borradores.json", dict(fecha=HOY.isoformat(), revisados=n, dudosos=[dict(f=a, puntos=b, repeticiones=c, promesas=d, cifras=e) for a, b, c, d, e in mal]))
    return R(f"{n} borradores revisados, {len(mal)} dudosos", len(mal), 1 if mal else 0, estado="aviso" if mal else "ok")


@motor("i37_motores_sin_uso", "Motores sin consumidores", "mejora", fase=2, desc="Busca los resultados de motores (propuestas y datos) cuyo nombre no aparece en el informe, el catálogo, el director ni ningún script, es decir, que nadie lee.")
def i37():
    lectores = ""
    for f in ["INFORME_AL_DIRECTOR.md", "yarvis/director.py", "README.md"]:
        if (RAIZ / f).exists(): lectores += (RAIZ / f).read_text(encoding="utf-8", errors="replace")
    for g in ("scripts/*.py", "kit/*.py", "asistente/*.py", ".github/workflows/*.yml"):
        for f in RAIZ.glob(g): lectores += f.read_text(encoding="utf-8", errors="replace")
    huerf = []
    for f in sorted((PROP).rglob("*.md")) + sorted(DATOS.glob("*.json")):
        nombre = f.name
        if nombre not in lectores and f.stem not in lectores: huerf.append(str(f.relative_to(RAIZ)))
    w("mejora", "motores_sin_uso.md", "Resultados que nadie lee", "Se cuentan como leídos si el informe, los scripts del director o las automatizaciones los nombran. Los demás los lee el director desde `propuestas/`: revisar si siguen aportando.\n\n" + "\n".join(f"- {x}" for x in huerf[:120]) + "\n")
    return R(f"{len(huerf)} resultados sin lector automático", len(huerf), 0)
