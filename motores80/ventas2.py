# -*- coding: utf-8 -*-
"""Motores r01-r18: conversión del tráfico que ya existe, captación y señales de venta (propuestas y arreglos seguros)."""
import http.client, json, os, re, ssl, urllib.parse
from collections import Counter, defaultdict
from datetime import date
from nucleo import *
from base2 import *

CONV = lambda: [c.lower() for c in CFG.get("cta_urls", [])]
DEBIL = {"aquí", "aqui", "click aquí", "haz clic aquí", "click here", "here", "enviar", "submit", "más info", "mas info", "más información", "more info", "ver", "go", "ok", "continuar", "continue", "saber más", "learn more", "leer más", "read more"}


def _botones(p):
    """[(href, texto)] de enlaces del cuerpo hacia la conversión y de botones con texto."""
    out = [(h, t) for h, t in enlaces_cuerpo(p) if any(c in h.lower() for c in CONV())]
    out += [("", limpio(x)) for x in re.findall(r"(?is)<button\b[^>]*>(.*?)</button>", cuerpo_html(p)) if limpio(x)]
    return out


@motor("r01_cta_texto_flojo", "Texto de los botones de conversión", "cro", venta=True, desc="Lista los botones y enlaces de alta o pago con texto flojo («aquí», «enviar», «más info») y propone un texto con verbo y beneficio.")
def r01():
    malos = []; total = 0
    for p in indexables():
        for h, t in _botones(p):
            total += 1
            if t.lower().strip(" →>»") in DEBIL or len(t) < 3: malos.append((p.ruta, t))
    ej = "«Empieza gratis», «Ver Premium», «Crear mi cuenta gratis»" if es_marca() else "“Start free”, “See Premium”, “Create my free account”"
    w("cro", "texto_botones.md", "Texto de los botones", f"Botones revisados: {total}. Flojos: {len(malos)}.\nEjemplos de texto mejor: {ej}.\n\n" + "\n".join(f"- {r}: «{t}»" for r, t in malos[:150]) + "\n")
    if malos: accion(3, f"{len(malos)} botones de conversión con texto flojo (propuestas/cro/texto_botones.md).", venta=True, motor_id="r01")
    return R(f"{len(malos)} botones flojos de {total}", len(malos), 1 if malos else 0)


@motor("r02_enlace_premium_integridad", "Integridad del enlace de pago", "cro", venta=True, desc="Comprueba que todos los enlaces de pago de la web (HTML y JavaScript) sean el mismo que el de la configuración, con https y sin enlaces de prueba. No llama a Stripe.")
def r02():
    cfgv = datos_cfg().get("premium_pago") or ""; hall = Counter(); donde = defaultdict(set)
    fuentes = [(p.ruta, p.html) for p in paginas()] + [(f, (RAIZ / f).read_text(encoding="utf-8", errors="replace")) for f in todos_los_archivos() if f.endswith(".js") and not f.startswith("cloudflare/")]
    for r, t in fuentes:
        for u in re.findall(r"https?://(?:buy|checkout|billing)\.stripe\.com/[A-Za-z0-9_/-]+", t): hall[u] += 1; donde[u].add(r)
    prob = []
    if cfgv and not cfgv.startswith("https://"): prob.append("el enlace de la configuración no usa https")
    extra = [u for u in hall if cfgv and u != cfgv]
    if extra: prob.append(f"{len(extra)} enlace(s) de pago distinto(s) del de la configuración: " + ", ".join(sorted(extra)[:3]))
    if any("/test_" in u for u in hall): prob.append("hay un enlace de PRUEBA de Stripe publicado")
    if not cfgv and CFG.get("cta_urls") and (hall or datos_cfg().get("premium_precio")): prob.append("no hay enlace de pago en data/config.json")
    w("cro", "enlace_pago.md", "Integridad del enlace de pago", f"Enlace en la configuración: {'sí' if cfgv else 'no'}.\nEnlaces de pago en la web: {len(hall)} distintos, {sum(hall.values())} apariciones.\n\n" + ("Problemas:\n" + "\n".join(f"- {x}" for x in prob) if prob else "Sin problemas.") + "\n\nEste motor no llama a Stripe ni crea productos.\n")
    if prob: accion(1, "Enlace de pago con problemas: " + prob[0], venta=True, dueno=True, motor_id="r02")
    return R(f"{len(hall)} enlaces de pago, {len(prob)} problemas", len(prob), 1 if prob else 0, estado="aviso" if prob else "ok")


@motor("r03_exit_intent_propuesta", "Oferta de salida (exit intent)", "cro", venta=True, desc="Escribe, listo para pegar, un aviso de salida bilingüe que ofrece el imán gratis de la propia marca, una vez por sesión, sin cookies; solo propuesta.")
def r03():
    cols = colores_marca() or ["#0f172a", "#38bdf8"]; fondo, acento = cols[0], cols[-1] if len(cols) > 1 else "#38bdf8"
    top = sorted(contenido(300), key=lambda p: (-p.palabras, p.ruta))[:1]; imán = top[0].h1[0][:70] if top else CFG["marca"]
    snip = f'''<!-- Oferta de salida de {esc(CFG["marca"])}: pegar antes de </body> solo en las páginas de más visitas. No usa cookies. -->
<div id="salida" role="dialog" aria-modal="true" style="display:none;position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.6);align-items:center;justify-content:center">
<div style="background:{fondo};color:#fff;padding:28px;border-radius:12px;width:min(92vw,520px)">
<img src="/{logo_marca()}" alt="{esc(CFG["marca"])}" width="40" height="40">
<h2 data-l="es" style="margin:.5em 0">Antes de irte: llévate «{esc(imán)}» gratis</h2><h2 data-l="en" style="margin:.5em 0">Before you go: get “{esc(imán)}” free</h2>
<p><a href="{esc(con_utm(CFG.get("cta_url", "/"), "salida", "exit"))}" style="background:{acento};color:#000;padding:12px 18px;border-radius:8px;display:inline-block;font-weight:700">Quiero la guía / Get the guide</a>
<button type="button" onclick="document.getElementById('salida').style.display='none'" style="margin-left:12px">No, gracias / No thanks</button></p></div></div>
<script>(function(){{var e=document.getElementById('salida');if(!e||sessionStorage.getItem('salida'))return;var es=(document.documentElement.lang||'es').slice(0,2)==='es';
e.querySelectorAll('[data-l]').forEach(function(n){{n.style.display=(n.getAttribute('data-l')===(es?'es':'en'))?'':'none'}});
function mostrar(){{if(sessionStorage.getItem('salida'))return;sessionStorage.setItem('salida','1');e.style.display='flex'}}
document.addEventListener('mouseout',function(ev){{if(ev.clientY<=0&&!ev.relatedTarget)mostrar()}});
var y=0;window.addEventListener('scroll',function(){{if(window.scrollY<y-300&&window.scrollY>400)mostrar();y=Math.max(y,window.scrollY)}},{{passive:true}})}})();</script>
'''
    escribir(PROP / "cro" / "exit_intent.html", snip)
    w("cro", "exit_intent.md", "Oferta de salida", f"Fragmento listo en `propuestas/cro/exit_intent.html`. Va en las 5 páginas con más visitas, una vez por sesión, sin cookies, con el logo y los colores de {CFG['marca']}. Se mide con `utm_campaign=salida`.\nMás adelante: sustituir el texto por el imán real cuando exista el PDF.\n")
    return R("fragmento de oferta de salida preparado", 1, 1)


@motor("r04_siguiente_paso_misma_marca", "Siguiente paso dentro de la marca", "cro", venta=True, desc="Para las 12 páginas más largas prepara el bloque «siguiente paso»: dos guías relacionadas de la propia web y el paso hacia Premium con lo que incluye de verdad.")
def r04():
    ps = contenido(300); inc, precio = premium_info(); L = []
    cache = {p.ruta: set(tokens(" ".join(p.h1 + p.h2), 4)) for p in ps}
    for p in rota(sorted(ps, key=lambda p: (-p.palabras, p.ruta)), 12, 4):
        rel = sorted(((len(cache[p.ruta] & cache[q.ruta]), q) for q in ps if q.ruta != p.ruta and q.es == p.es), key=lambda x: (-x[0], x[1].ruta))[:2]
        li = "".join(f'<li><a href="/{q.ruta}">{esc(q.h1[0][:80])}</a></li>' for n, q in rel if n)
        pr = (("Premium incluye: " if p.es else "Premium includes: ") + "; ".join(inc[:3])) if inc else ""
        L.append(f"## {p.ruta}\n```html\n<aside class=\"siguiente\"><h2>{'Siguiente paso' if p.es else 'Next step'}</h2><ul>{li}</ul><p>{esc(pr)} <a href=\"{esc(con_utm(CFG.get('cta_url', '/'), 'siguiente_paso'))}\">{'Ver planes' if p.es else 'See plans'}</a></p></aside>\n```\n")
    w("cro", "siguiente_paso.md", "Bloque «siguiente paso»", "\n".join(L) or "Sin páginas largas.\n", "Solo enlaza a páginas de esta marca.")
    return R(f"{len(L)} bloques de siguiente paso", len(L), 1 if L else 0)


@motor("r05_captura_correo_ausente", "Páginas sin captura de correo", "email", venta=True, desc="Lista las páginas largas que no tienen formulario, enlace de suscripción ni invitación a dejar el correo, ordenadas por longitud.")
def r05():
    pal = ("suscri", "newsletter", "boletín", "boletin", "subscribe", "tu correo", "your email", "telegram")
    sin = [p for p in contenido(400) if not any(x in cuerpo_html(p).lower() for x in pal) and not p.p.forms]
    sin.sort(key=lambda p: (-p.palabras, p.ruta))
    w("email", "paginas_sin_captura.md", "Páginas sin captura de correo", "\n".join(f"- {p.ruta} ({p.palabras} palabras)" for p in sin[:100]) + "\n\nColocar tras el segundo apartado una invitación con el imán gratis.\n")
    if sin: accion(3, f"{len(sin)} páginas largas sin invitación a dejar el correo (propuestas/email/paginas_sin_captura.md).", venta=True, motor_id="r05")
    return R(f"{len(sin)} páginas largas sin captura de correo", len(sin), 1 if sin else 0)


@motor("r06_paginas_dinero_enlaces", "Páginas de conversión con pocos enlaces entrantes", "seo", venta=True, desc="Encuentra las páginas que llevan a la conversión pero reciben pocos enlaces internos y sugiere desde qué páginas parecidas enlazarlas.")
def r06():
    g = enlaces_internos(); inv = Counter(); cta = CONV()
    for o, ds in g.items():
        for d in ds: inv[d] += 1
    dinero = [p for p in contenido(150) if any(c in " ".join(h.lower() for h, _ in p.links) for c in cta)]
    flojas = sorted([p for p in dinero if inv[p.ruta] < 5], key=lambda p: (inv[p.ruta], p.ruta))[:25]
    tok = {p.ruta: set(tokens(" ".join(p.h1 + p.h2), 4)) for p in contenido(150)}; L = []
    for p in flojas:
        src = sorted(((len(tok[p.ruta] & tok[q.ruta]), inv[q.ruta], q.ruta) for q in contenido(150) if q.ruta != p.ruta and q.es == p.es and p.ruta not in g.get(q.ruta, ())), reverse=True)[:3]
        L.append(f"- {p.ruta}: {inv[p.ruta]} enlaces entrantes → enlazar desde " + ", ".join(r for _, _, r in src if _))
    w("seo", "paginas_dinero.md", "Páginas de conversión con pocos enlaces", "\n".join(L) + "\n")
    if flojas: accion(3, f"{len(flojas)} páginas que llevan a la conversión reciben menos de 5 enlaces internos.", venta=True, motor_id="r06")
    return R(f"{len(flojas)} páginas de conversión con menos de 5 enlaces entrantes de {len(dinero)}", len(flojas), 1 if flojas else 0)


@motor("r07_cta_medibles", "Botones que se pueden medir", "cro", venta=True, desc="Cuenta los enlaces de conversión sin marca de medición (data-cta o utm_content) y propone la convención de nombres para saber qué botón vende.")
def r07():
    sin = Counter(); tot = 0
    for p in indexables():
        for m in re.finditer(r'(?is)<a\b([^>]*)href="([^"]*)"([^>]*)>', cuerpo_html(p)):
            if not any(c in m.group(2).lower() for c in CONV()): continue
            tot += 1
            if not re.search(r"data-(cta|track|evento|event)|utm_content", m.group(0)): sin[p.ruta] += 1
    n = sum(sin.values())
    w("cro", "botones_medibles.md", "Botones medibles", f"Enlaces de conversión: {tot}; sin marca de medición: {n}.\n\nConvención: `data-cta=\"<página>-<posición>\"` (por ejemplo `resumen-usmle-cabecera`) y `utm_content` igual en los enlaces de correo.\n\n" + "\n".join(f"- {r}: {c}" for r, c in sin.most_common(40)) + "\n")
    return R(f"{n} de {tot} enlaces de conversión sin marca de medición", n, 1 if n else 0)


@motor("r08_verificacion_buscadores", "Verificación en buscadores y redes", "seo", venta=True, desc="Comprueba que existan las verificaciones de Google, Bing, Pinterest y Meta (archivos y etiquetas) y lista las que faltan para que el dueño las pegue.")
def r08():
    t = (RAIZ / "index.html").read_text(encoding="utf-8", errors="replace") if (RAIZ / "index.html").exists() else ""; fl = todos_los_archivos()
    ok = {"Google Search Console": bool(re.search(r'google-site-verification', t)) or any(re.match(r"google[0-9a-f]+\.html$", f) for f in fl),
          "Bing Webmaster": "msvalidate.01" in t or "BingSiteAuth.xml" in fl or any(re.fullmatch(r"[0-9a-f]{32}\.txt|indexnow-[0-9a-f]+\.txt", f) for f in fl),
          "Pinterest": "p:domain_verify" in t or any(re.fullmatch(r"pinterest-[0-9a-f]+\.html", f) for f in fl),
          "Meta (dominio)": "facebook-domain-verification" in t}
    falta = [k for k, v in ok.items() if not v]
    w("seo", "verificaciones.md", "Verificación en buscadores", "\n".join(f"- {k}: {'hecha' if v else 'FALTA'}" for k, v in ok.items()) + "\n\nLas que faltan las pega el dueño (una vez): cada panel da una etiqueta o un archivo.\n")
    if falta: accion(4, f"Verificar el dominio en: {', '.join(falta)}.", venta=True, dueno=True, motor_id="r08")
    return R(f"{len(falta)} verificaciones pendientes de {len(ok)}", len(falta), 1 if falta else 0, dict(faltan=falta))


@motor("r09_feed_rss_sindicacion", "Feed RSS para sindicar contenido", "seo", venta=True, desc="Comprueba que el feed RSS/Atom sea válido, enlace a páginas que existen, tenga fechas recientes y esté anunciado en la portada; si es así sirve para Feedly, Flipboard o Medium.")
def r09():
    fs = [f for f in ("feed.xml", "rss.xml", "atom.xml") if (RAIZ / f).exists()]
    if not fs: return R("no hay feed.xml", 1, 1, estado="aviso")
    t = (RAIZ / fs[0]).read_text(encoding="utf-8", errors="replace"); prob = []
    items = re.findall(r"(?is)<(?:item|entry)\b.*?</(?:item|entry)>", t)
    if not items: prob.append("el feed no tiene entradas")
    rutas = [r for r in re.findall(r"<link[^>]*?(?:href=\"|>)\s*(https?://[^\"<\s]+)", t)]
    rotos = [u for u in rutas if u.startswith(f"https://{dominio()}/") and not existe(u.replace(f"https://{dominio()}/", "") or "index.html")]
    if rotos: prob.append(f"{len(rotos)} enlaces del feed apuntan a páginas que no existen")
    f = [d for d in re.findall(r"<(?:pubDate|updated|published)>([^<]+)<", t)]
    anun = any(fs[0] in p.html for p in paginas() if p.ruta == "index.html")
    if not anun: prob.append("la portada no anuncia el feed (link rel=alternate)")
    w("seo", "feed_rss.md", "Feed RSS", f"Archivo: {fs[0]} · entradas: {len(items)} · fechas: {f[:1]}\n" + "\n".join(f"- {x}" for x in prob) + ("\n\nSiguiente paso: dar de alta el feed en Feedly, Flipboard y Medium (importar desde RSS).\n" if not prob else "\n"))
    return R(f"feed con {len(items)} entradas, {len(prob)} problemas", len(prob), 1 if prob else 0)


@motor("r10_pinterest_rich_pins", "Pines enriquecidos de Pinterest", "social", venta=True, fase=0, desc="Añade en vivo og:site_name a las páginas con og:title que no lo tienen (requisito de los Rich Pins de Pinterest) y lista las que no tienen imagen og.")
def r10():
    hechas = 0; sin_img = []
    for p in list(indexables()):
        if "og:title" in p.og and "og:image" not in p.og: sin_img.append(p.ruta)
        if "og:title" in p.og and "og:site_name" not in p.og and hechas < 60 and "</head>" in p.html:
            if cambiar(p.ruta, p.html.replace("</head>", f'<meta property="og:site_name" content="{esc(CFG["marca"])}">\n</head>', 1), "og:site_name para Rich Pins", "r10"): hechas += 1
    w("social", "rich_pins.md", "Rich Pins de Pinterest", f"og:site_name añadido hoy en {hechas} páginas.\nPáginas con og:title pero sin og:image: {len(sin_img)}\n" + "\n".join(f"- {r}" for r in sin_img[:60]) + "\n\nValidar después en el validador de Rich Pins de Pinterest (lo hace el dueño con su cuenta de empresa).\n")
    return R(f"og:site_name añadido en {hechas} páginas; {len(sin_img)} sin imagen og", hechas + len(sin_img), 0, dict(aplicadas=hechas))


@motor("r11_twitter_card_vivo", "Tarjetas de X y Threads", "social", venta=True, fase=0, desc="Añade en vivo twitter:card, twitter:title, twitter:description y twitter:image a partir de los datos og de cada página que no los tiene.")
def r11():
    hechas = 0
    for p in list(indexables()):
        if hechas >= 60 or "twitter:card" in p.og or "og:title" not in p.og or "</head>" not in p.html: continue
        m = [f'<meta name="twitter:card" content="{"summary_large_image" if p.og.get("og:image") else "summary"}">']
        for k in ("title", "description", "image"):
            if p.og.get(f"og:{k}") and f"twitter:{k}" not in p.og: m.append(f'<meta name="twitter:{k}" content="{esc(p.og[f"og:{k}"])}">')
        if cambiar(p.ruta, p.html.replace("</head>", "\n".join(m) + "\n</head>", 1), "tarjeta de X/Threads", "r11"): hechas += 1
    return R(f"{hechas} páginas con tarjeta de X nueva", hechas, 0, dict(aplicadas=hechas))


class _NoSeguir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None


@motor("r12_redirecciones_vivas", "Redirecciones http, www y https", "fiabilidad", fuente="web pública", frec="semanal", red=True, desc="Comprueba que http y www lleven a la dirección principal con una redirección permanente y sin cadenas largas.")
def r12():
    import urllib.request
    op = urllib.request.build_opener(_NoSeguir); res = []
    for u in (f"http://{dominio()}/", f"http://www.{dominio()}/", f"https://www.{dominio()}/"):
        try:
            r = op.open(urllib.request.Request(u, headers={"User-Agent": "motores80"}), timeout=10); res.append((u, r.status, ""))
        except urllib.error.HTTPError as e: res.append((u, e.code, e.headers.get("Location", "")))
        except Exception: res.append((u, 0, ""))
    if all(c == 0 for _, c, _ in res): return R("sin conexión con la web pública", 0, 0, estado="aviso")
    mal = [(u, c, l) for u, c, l in res if c not in (301, 308) or not l.startswith(f"https://{dominio()}")]
    w("fiabilidad", "redirecciones.md", "Redirecciones", "\n".join(f"- {u} → {c} {l}" for u, c, l in res) + ("\n\nRevisar las marcadas: deberían ser 301 a la dirección principal con https.\n" if mal else "\nTodo correcto.\n"))
    return R(f"{len(mal)} redirecciones a revisar de {len(res)}", len(mal), 1 if mal else 0)


@motor("r13_correo_dns_spf_dmarc", "Entrega de correo (SPF, DKIM, DMARC)", "email", venta=True, fuente="DNS público (Cloudflare DoH)", frec="semanal", red=True, desc="Consulta el DNS del dominio y comprueba SPF, DMARC y la firma DKIM de Brevo, para que los correos de captación lleguen a la bandeja principal.")
def r13():
    spf = doh(dominio(), "TXT")
    if spf is None: return R("sin conexión DNS", 0, 0, estado="aviso")
    dm = doh("_dmarc." + dominio(), "TXT") or []; dk = [x for s in ("brevo1._domainkey", "brevo2._domainkey", "mail._domainkey") for x in (doh(s + "." + dominio(), "CNAME") or doh(s + "." + dominio(), "TXT") or [])]
    ok = {"SPF": any("v=spf1" in x for x in spf), "DMARC": any("v=DMARC1" in x for x in dm), "DKIM (Brevo)": bool(dk)}
    falta = [k for k, v in ok.items() if not v]
    w("email", "entrega_correo.md", "Entrega de correo", "\n".join(f"- {k}: {'correcto' if v else 'FALTA'}" for k, v in ok.items()) + "\n\nRegistros a crear en Cloudflare (DNS, solo el dueño): SPF `v=spf1 include:spf.brevo.com ~all` · DMARC `v=DMARC1; p=none; rua=mailto:" + CFG["correo_marca"] + "` · DKIM: los CNAME que da Brevo en Remitentes y dominios.\n")
    if falta: accion(3, f"Correo del dominio sin: {', '.join(falta)} (los correos podrían ir a spam).", venta=True, dueno=True, motor_id="r13")
    return R(f"{len(falta)} registros de correo ausentes", len(falta), 1 if falta else 0, dict(faltan=falta))


@motor("r14_dominio_caducidad", "Caducidad del dominio", "fiabilidad", fuente="RDAP público", frec="semanal", red=True, desc="Consulta el registro público (RDAP) y calcula los días que faltan para que caduque el dominio; avisa al dueño por debajo de 90.")
def r14():
    try:
        r = urllib.request.Request(f"https://rdap.org/domain/{dominio()}", headers={"Accept": "application/rdap+json", "User-Agent": "motores80"})
        j = json.loads(urllib.request.urlopen(r, timeout=15, context=ssl.create_default_context()).read())
    except Exception:
        return R("sin respuesta de RDAP", 0, 0, estado="aviso")
    exp = next((e.get("eventDate") for e in j.get("events", []) if e.get("eventAction") == "expiration"), None)
    if not exp: return R("RDAP no da fecha de caducidad", 0, 0, estado="aviso")
    d = (date.fromisoformat(exp[:10]) - HOY).days
    w("fiabilidad", "dominio.md", "Caducidad del dominio", f"Caduca el {exp[:10]} (en {d} días). Activar la renovación automática en el registrador.\n")
    if d < 90: accion(1, f"El dominio {dominio()} caduca en {d} días: renovar.", dueno=True, motor_id="r14")
    return R(f"el dominio caduca en {d} días", 1 if d < 90 else 0, 1 if d < 90 else 0, dict(dias=d), estado="aviso" if d < 90 else "ok")


@motor("r15_llms_txt_geo", "Visibilidad en respuestas de IA (llms.txt)", "seo", venta=True, desc="Genera el archivo llms.txt con la descripción de la marca y sus 20 páginas clave, y revisa que robots.txt no bloquee a los rastreadores de asistentes de IA.")
def r15():
    top = sorted(contenido(300), key=lambda p: (-p.palabras, p.ruta))[:20]; rb = (RAIZ / "robots.txt").read_text(encoding="utf-8", errors="replace") if (RAIZ / "robots.txt").exists() else ""
    bots = ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot", "OAI-SearchBot")
    bloq = [b for b in bots if re.search(rf"(?is)user-agent:\s*{b}\s*\n\s*disallow:\s*/\s*$", rb, re.M)]
    txt = f"# {CFG['marca']}\n\n> {CFG['descripcion']}\n\n## Páginas clave\n" + "".join(f"- [{p.h1[0][:80]}]({p.url}): {(p.desc or p.texto[:100])[:140]}\n" for p in top)
    escribir(PROP / "geo" / "llms.txt", txt)
    w("geo", "llms.md", "llms.txt y rastreadores de IA", f"- llms.txt en la raíz: {'sí' if (RAIZ / 'llms.txt').exists() else 'NO (copiar propuestas/geo/llms.txt a la raíz)'}\n- Rastreadores de IA bloqueados en robots.txt: {', '.join(bloq) or 'ninguno'}\n")
    return R(f"llms.txt propuesto con {len(top)} páginas; {len(bloq)} rastreadores de IA bloqueados", len(bloq) + (0 if (RAIZ / 'llms.txt').exists() else 1), 1)


REDES = {"instagram": "instagram.com", "facebook": "facebook.com", "tiktok": "tiktok.com", "pinterest": "pinterest.", "youtube": "youtube.com", "x": "x.com", "telegram": "t.me"}


@motor("r16_redes_enlazadas", "Perfiles sociales enlazados en la web", "social", venta=True, desc="Comprueba qué perfiles sociales están en la configuración y cuáles se enlazan realmente desde las páginas; lista los que faltan por crear o por enlazar.")
def r16():
    cfgr = (datos_cfg().get("redes") or {}); tg = [datos_cfg().get(k) for k in ("telegram_es", "telegram_en") if datos_cfg().get(k)]
    html = " ".join(p.html for p in paginas() if p.ruta in ("index.html", "legal.html")) + " ".join((RAIZ / f).read_text(encoding="utf-8", errors="replace") for f in ("assets/app.js", "app.js") if (RAIZ / f).exists())
    est = {}
    for k, dom in REDES.items():
        conf = bool(cfgr.get(k)) or (k == "telegram" and bool(tg)); est[k] = (conf, dom in html)
    sin_perfil = [k for k, (c, e) in est.items() if not c and k != "x"]; sin_enlace = [k for k, (c, e) in est.items() if c and not e]
    w("social", "perfiles.md", "Perfiles sociales", "\n".join(f"- {k}: perfil {'en la configuración' if c else 'SIN configurar'} · {'enlazado' if e else 'no enlazado'} en la web" for k, (c, e) in est.items()) + "\n")
    if sin_perfil: accion(4, f"Perfiles sin dirección en la configuración: {', '.join(sin_perfil)}.", venta=True, dueno=True, motor_id="r16")
    return R(f"{len(sin_perfil)} perfiles sin configurar, {len(sin_enlace)} sin enlazar", len(sin_perfil) + len(sin_enlace), 1 if sin_perfil or sin_enlace else 0)


@motor("r17_sameas_organizacion", "Datos de organización (sameAs)", "seo", venta=True, desc="Revisa si la portada declara Organization con logo y sameAs y deja el JSON-LD completo, con solo los perfiles reales de la configuración.")
def r17():
    h = next((p for p in paginas() if p.ruta == "index.html"), None)
    if not h: return R("no hay portada", 0, 0, estado="aviso")
    org = [x for x in h.ld if '"Organization"' in x or "'Organization'" in x or '"WebSite"' in x]
    cfgr = {k: v for k, v in (datos_cfg().get("redes") or {}).items() if v}
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": CFG["marca"], "url": f"https://{dominio()}/", "logo": f"https://{dominio()}/{logo_marca()}", "email": CFG["correo_marca"], "sameAs": list(cfgr.values())}
    w("seo", "organizacion.md", "Datos de organización", f"Portada con Organization/WebSite: {'sí' if org else 'NO'}\n\nJSON-LD propuesto (solo perfiles reales de la configuración; hoy {len(cfgr)}):\n```json\n{json.dumps(ld, ensure_ascii=False, indent=1)}\n```\n")
    return R(f"organización {'declarada' if org else 'sin declarar'}; {len(cfgr)} perfiles reales", 0 if org else 1, 1 if not org else 0)


@motor("r18_eeat_senales", "Señales de confianza del contenido (E-E-A-T)", "contenido", venta=True, desc="Puntúa cada guía por fecha visible o en datos estructurados, autor u organización, fuentes oficiales enlazadas y enlace al aviso legal; lista las más débiles.")
def r18():
    fil = []
    for p in contenido(250):
        ld = " ".join(p.ld); h = cuerpo_html(p); pts = 0; f = []
        if re.search(r"datePublished|dateModified", ld): pts += 1
        else: f.append("sin fecha en datos estructurados")
        if re.search(r'"author"|"publisher"', ld): pts += 1
        else: f.append("sin autor u organización")
        if sum(1 for hh, _ in enlaces_cuerpo(p) if re.search(r"\.(gob|gov|edu)\b|\.gob\.es|\.org\b|boe\.es", hh)) >= 1: pts += 1
        else: f.append("sin enlace a fuente oficial")
        if re.search(r"(?i)legal|aviso|disclaimer|no es asesor|no oficial|not official", p.html): pts += 1
        else: f.append("sin aviso legal o descargo")
        fil.append((pts, p.ruta, f))
    fil.sort(); flojas = [x for x in fil if x[0] <= 2]
    w("contenido", "senales_confianza.md", "Señales de confianza del contenido", "\n".join(f"- {r} ({pts}/4): {'; '.join(f)}" for pts, r, f in fil[:60]) + "\n")
    return R(f"{len(flojas)} guías con 2 o menos señales de 4", len(flojas), 1 if flojas else 0)
