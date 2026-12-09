#!/usr/bin/env python3
"""Motor de captación de Study Analytic: prepara cada día una publicación profesional para redes.

- Elige una prueba distinta cada día de data/resumenes (datos reales de exámenes oficiales).
- Escribe el texto en español y en inglés (Instagram, Facebook, TikTok, YouTube Shorts, Pinterest, X).
- Crea la imagen con la marca (1080x1350) en img/redes/AAAA-MM-DD.png si Pillow está instalado.
- Añade la publicación a redes.xml (canal RSS con imagen) para que Pinterest la publique solo.
- Guarda todo en data/redes/AAAA-MM-DD.json. NO publica en ninguna red: los publicadores
  automáticos (con aviso y botón de veto por Telegram) leerán este archivo cuando existan las cuentas.
"""
import datetime as dt
import glob
import json
import os
from xml.sax.saxutils import escape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
WEB = "https://studyanalytic.com/"
HOY = dt.date.today()
TIPOS = ["tema", "conceptos", "dato", "tema", "conceptos", "dato", "semana"]


def leer(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def candidatas():
    idx = leer(os.path.join(DATA, "resumenes", "index.json"), {}).get("asignaturas", [])
    return [a for a in idx if a.get("top") and a.get("n_conv", 0) >= 3]


def textos(a, d, tipo):
    nombre_es, nombre_en = d.get("asignatura_es", a["asignatura_es"]), d.get("asignatura_en", a.get("asignatura_en", ""))
    url = WEB + "#/resumen/" + a["id"]
    temas = [t for t in d.get("temas", []) if t.get("tema_es") != "Otros"]
    sub = d.get("subtemas", [])
    n = len(d.get("convocatorias", []))
    if tipo == "conceptos" and sub:
        top = sub[:3]
        es = "🎯 %s: lo que más probabilidad tiene de salir\n\n%s\n\nCalculado con %d exámenes oficiales. Resumen gratis 👉 %s" % (
            nombre_es, "\n".join("• %s → salió en %d de %d exámenes (%d %%)" % (x["concepto"].capitalize(), x["salio"], x["de"], x["pct"]) for x in top), n, url)
        en = "🎯 %s: what is most likely to come up\n\n%s\n\nBased on %d official exams. Free summary 👉 %s" % (
            nombre_en, "\n".join("• %s → came up in %d of %d exams (%d%%)" % (x["concepto"].capitalize(), x["salio"], x["de"], x["pct"]) for x in top), n, url)
        cifras = [(x["concepto"].capitalize(), x["pct"]) for x in top]
    elif tipo == "dato" and d.get("datos"):
        dd = d["datos"]
        es = "📊 Dato que da puntos en %s\n\nEl %d %% de las preguntas van en negativo («señale la FALSA»). Subraya esa palabra antes de leer las opciones.\nUnas %d preguntas por examen.\n\nMás datos gratis 👉 %s" % (
            nombre_es, dd.get("negativas_pct", 0), dd.get("media_preguntas", 0), url)
        en = "📊 A data point that earns marks in %s\n\n%d%% of questions are negative (\"which is FALSE\"). Underline that word before reading the options.\nAbout %d questions per exam.\n\nMore free data 👉 %s" % (
            nombre_en, dd.get("negativas_pct", 0), dd.get("media_preguntas", 0), url)
        cifras = [(t["tema_es"], t.get("peso", t.get("porcentaje", 0))) for t in temas[:3]]
    else:
        top = temas[:4]
        clave = "peso" if top and "peso" in top[0] else "porcentaje"
        es = "📑 %s: los temas que más caen\n\n%s\n\nDatos de %d exámenes oficiales. Resumen gratis y simulacro 👉 %s" % (
            nombre_es, "\n".join("• %s → %s %%" % (t["tema_es"], t.get(clave)) for t in top), n, url)
        en = "📑 %s: the most frequent topics\n\n%s\n\nData from %d official exams. Free summary and mock exam 👉 %s" % (
            nombre_en, "\n".join("• %s → %s%%" % (t.get("tema_en") or t["tema_es"], t.get(clave)) for t in top), n, url)
        cifras = [(t["tema_es"], t.get(clave, 0)) for t in top]
    etiquetas = "#studyanalytic #examen #oposiciones #estudiar #exam #studytips"
    return es + "\n\n" + etiquetas, en + "\n\n" + etiquetas, cifras


def imagen(ruta, titulo, subtitulo, cifras):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return False
    W, H = 1080, 1350
    im = Image.new("RGB", (W, H), "#070b14")
    dr = ImageDraw.Draw(im)
    def fuente(tam, negrita=True):
        for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrita else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                  "DejaVuSans-Bold.ttf"]:
            try:
                return ImageFont.truetype(f, tam)
            except Exception:
                pass
        return ImageFont.load_default()
    try:
        logo = Image.open(os.path.join(RAIZ, "img", "logo-192.png")).convert("RGBA").resize((110, 110))
        im.paste(logo, (70, 70), logo)
    except Exception:
        pass
    dr.text((200, 92), "STUDY ANALYTIC", fill="#f8fafc", font=fuente(46))
    dr.text((202, 148), "studyanalytic.com", fill="#38bdf8", font=fuente(28, False))
    y = 260
    for linea in partir(titulo, 26):
        dr.text((70, y), linea, fill="#f8fafc", font=fuente(64))
        y += 78
    dr.text((70, y + 10), subtitulo, fill="#94a3b8", font=fuente(32, False))
    y += 90
    maximo = max([c[1] or 0 for c in cifras] + [1])
    for nombre, val in cifras[:4]:
        dr.text((70, y), partir(str(nombre), 34)[0], fill="#e2e8f0", font=fuente(34))
        y += 52
        largo = int(820 * (val or 0) / maximo)
        dr.rounded_rectangle((70, y, 70 + max(largo, 12), y + 40), radius=12, fill="#38bdf8")
        dr.text((70 + max(largo, 12) + 18, y + 2), "%s %%" % val, fill="#f8fafc", font=fuente(32))
        y += 86
    dr.rounded_rectangle((70, H - 190, W - 70, H - 90), radius=24, fill="#fbbf24")
    dr.text((110, H - 165), "Resumen gratis · Free summary", fill="#070b14", font=fuente(40))
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    im.save(ruta, optimize=True)
    return True


def partir(texto, ancho):
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        if len(actual) + len(p) + 1 > ancho and actual:
            lineas.append(actual)
            actual = p
        else:
            actual = (actual + " " + p).strip()
    return (lineas + [actual]) if actual else lineas or [""]


def rss(entradas):
    items = "".join(
        "<item><title>%s</title><link>%s</link><guid>%s</guid><pubDate>%s</pubDate><description>%s</description>%s</item>" % (
            escape(e["titulo"]), escape(e["url"]), escape(e["url"] + "?d=" + e["fecha"]),
            dt.datetime.fromisoformat(e["fecha"]).strftime("%a, %d %b %Y 08:00:00 +0000"), escape(e["es"][:480]),
            '<enclosure url="%s" type="image/png" length="0"/>' % escape(WEB + e["imagen"]) if e.get("imagen") else "")
        for e in entradas)
    with open(os.path.join(RAIZ, "redes.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Study Analytic · Publicaciones</title>'
                '<link>%s</link><description>Resúmenes de exámenes oficiales con estadísticas</description>%s</channel></rss>' % (WEB, items))


def main():
    cands = candidatas()
    if not cands:
        print("sin resúmenes")
        return
    dia = HOY.toordinal()
    a = cands[dia % len(cands)]
    d = leer(os.path.join(DATA, "resumenes", a["id"] + ".json"), {})
    tipo = TIPOS[HOY.weekday()]
    if tipo == "semana":
        tipo = "tema"
    es, en, cifras = textos(a, d, tipo)
    fecha = HOY.isoformat()
    rel = "img/redes/%s.png" % fecha
    ok = imagen(os.path.join(RAIZ, rel), d.get("asignatura_es", a["asignatura_es"]),
                "%d exámenes oficiales analizados" % len(d.get("convocatorias", [])), cifras)
    entrada = {"fecha": fecha, "prueba": a["id"], "tipo": tipo, "titulo": d.get("asignatura_es", a["asignatura_es"]),
               "url": WEB + "#/resumen/" + a["id"], "es": es, "en": en, "imagen": rel if ok else None,
               "redes": ["instagram", "facebook", "tiktok", "youtube_shorts", "pinterest", "x"], "estado": "lista_para_publicar"}
    os.makedirs(os.path.join(DATA, "redes"), exist_ok=True)
    with open(os.path.join(DATA, "redes", fecha + ".json"), "w", encoding="utf-8") as f:
        json.dump(entrada, f, ensure_ascii=False, indent=1)
    # canal con las últimas 30 publicaciones; se borran las imágenes de más de 30 días
    todas = sorted(glob.glob(os.path.join(DATA, "redes", "*.json")))[-30:]
    rss([leer(x, {}) for x in reversed(todas)])
    for vieja in sorted(glob.glob(os.path.join(RAIZ, "img", "redes", "*.png")))[:-30]:
        os.remove(vieja)
    print("publicación lista:", a["id"], tipo, "imagen" if ok else "sin imagen")


if __name__ == "__main__":
    main()
