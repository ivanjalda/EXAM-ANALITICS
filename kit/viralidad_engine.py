# -*- coding: utf-8 -*-
"""Motor de viralidad (solo libreria estandar).

Cada dia mide que publicaciones propias funcionan y puntua ganchos, tipos, formatos y horarios.
Fuentes (solo lo que haya, nunca se inventa nada):
  - Meta Graph API (alcance, guardados, reacciones, comentarios, compartidos) si hay META_PAGE_TOKEN
    y la publicacion tiene su identificador guardado (estado.fb_id / estado.ig_id).
  - Clics en los enlaces propios: visitas con ?utm_content=<id de la publicacion> en data/analitica_resumen.json.
Escribe data/viralidad.json. El publicador usa elegir_post() para decidir cada dia segun lo que funciona.
El veto «No publicar» no se toca: elegir_post solo decide QUE publicacion toca; el aviso y el veto siguen igual.
Uso: python kit/viralidad_engine.py [--seco]"""
import re
import sys
import urllib.parse
from datetime import timedelta

from kit_comun import E, ahora, config, guardar, hoy, http_json, leer

MIN_N = 2          # minimo de publicaciones con datos para fiarse de un valor
VENTANA_ADELANTE = 2   # dias hacia delante que puede adelantarse una publicacion mejor
VENTANA_ATRAS = 3      # dias hacia atras que sigue valiendo una publicacion pendiente
PESOS = {"alcance": 0.01, "reacciones": 1, "comentarios": 2, "compartidos": 3, "guardados": 4, "clics": 5}


def gancho(texto):
    t = (texto or "").strip().split("\n")[0].lower()
    if "¿" in t or "?" in t:
        return "pregunta"
    if re.search(r"\d", t):
        return "numero"
    if re.search(r"hoy|ya |plazo|urgente|último|ultimo|today|deadline|now|last", t):
        return "urgencia"
    if re.search(r"gratis|free", t):
        return "gratis"
    return "informativo"


def formato(p):
    n = len(p.get("caption_es") or "")
    tam = "corto" if n < 300 else ("medio" if n < 700 else "largo")
    return ("imagen" if p.get("image_es") else "texto") + "-" + tam


def tag_enlaces(texto, web, pid):
    """Anade utm_content=<id> a los enlaces de nuestra web (para medir clics propios). Idempotente."""
    if not texto or not web or not pid:
        return texto
    base = web.rstrip("/")

    def f(m):
        u = m.group(0)
        if "utm_content=" in u:
            return u
        ancla = ""
        if "#" in u:
            u, ancla = u.split("#", 1)
            ancla = "#" + ancla
        return u + ("&" if "?" in u else "?") + "utm_content=" + pid + ancla
    return re.sub(re.escape(base) + r"[^\s)]*", f, texto)


def metricas_meta(p):
    """Devuelve dict con las metricas que Meta de y que existan; {} si no hay token o identificador."""
    tk = E("META_PAGE_TOKEN")
    est = p.get("estado") or {}
    m = {}
    if not tk:
        return m
    g = "https://graph.facebook.com/v21.0/"
    if est.get("fb_id"):
        try:
            q = urllib.parse.urlencode({
                "fields": "reactions.summary(true).limit(0),comments.summary(true).limit(0),shares",
                "access_token": tk})
            r = http_json(g + est["fb_id"] + "?" + q)
            m["reacciones"] = (r.get("reactions") or {}).get("summary", {}).get("total_count")
            m["comentarios"] = (r.get("comments") or {}).get("summary", {}).get("total_count")
            m["compartidos"] = (r.get("shares") or {}).get("count", 0)
        except Exception as ex:
            print("FB sin datos:", type(ex).__name__)
        try:
            q = urllib.parse.urlencode({"metric": "post_impressions_unique", "access_token": tk})
            r = http_json(g + est["fb_id"] + "/insights?" + q)
            m["alcance"] = (r.get("data") or [{}])[0].get("values", [{}])[0].get("value")
        except Exception:
            pass
    if est.get("ig_id"):
        try:
            q = urllib.parse.urlencode({"metric": "reach,saved,shares,likes,comments", "access_token": tk})
            r = http_json(g + est["ig_id"] + "/insights?" + q)
            for d in r.get("data", []):
                v = (d.get("values") or [{}])[0].get("value")
                clave = {"reach": "alcance", "saved": "guardados", "shares": "compartidos",
                         "likes": "reacciones", "comments": "comentarios"}.get(d.get("name"))
                if clave and v is not None:
                    m[clave] = (m.get(clave) or 0) + v if clave != "alcance" else max(m.get(clave) or 0, v)
        except Exception as ex:
            print("IG sin datos:", type(ex).__name__)
    return {k: v for k, v in m.items() if v is not None}


def puntuar(m):
    if not m:
        return None
    return round(sum(PESOS[k] * (m.get(k) or 0) for k in PESOS), 2)


def ranking(filas, campo):
    acum = {}
    for f in filas:
        if f["puntos"] is None:
            continue
        a = acum.setdefault(str(f[campo]), [0, 0.0])
        a[0] += 1
        a[1] += f["puntos"]
    return {k: {"n": n, "media": round(s / n, 2)} for k, (n, s) in acum.items()}


def mejor(rank):
    ok = {k: v for k, v in rank.items() if v["n"] >= MIN_N}
    if len(ok) < 2:      # sin al menos dos opciones comparables no se decide nada
        return None
    return max(ok.items(), key=lambda kv: kv[1]["media"])[0]


def analizar(cola, resumen, seco=False):
    clics = {}
    for d in (resumen or {}).get("dias", {}).values():
        for u, n in (d.get("utm") or {}).items():
            clics[u] = clics.get(u, 0) + n
    filas = []
    for p in cola.get("posts", []):
        est = p.get("estado") or {}
        if not est.get("publicado"):
            continue
        m = {} if seco else metricas_meta(p)
        if p["id"] in clics:
            m["clics"] = clics[p["id"]]
        pub = ahora().fromtimestamp(est["publicado"], ahora().tzinfo)
        filas.append({"id": p["id"], "tipo": p.get("kind", ""), "gancho": gancho(p.get("caption_es")),
                      "formato": formato(p), "hora_utc": pub.hour, "dia": pub.strftime("%a"),
                      "metricas": m, "puntos": puntuar(m)})
    con = [f for f in filas if f["puntos"] is not None]
    rk = {c: ranking(filas, c) for c in ("tipo", "gancho", "formato", "hora_utc", "dia")}
    fuentes = []
    if E("META_PAGE_TOKEN") and not seco:
        fuentes.append("Meta Graph API")
    if clics:
        fuentes.append("clics propios (utm_content)")
    salida = {
        "actualizado": ahora().isoformat(timespec="seconds"),
        "modo": "real" if con else "en seco",
        "fuentes": fuentes,
        "publicaciones_medidas": len(con), "publicaciones_total": len(filas),
        "pesos": PESOS,
        "ranking": rk,
        "mejor": {c: mejor(rk[c]) for c in rk},
        "publicaciones": filas[-60:],
        "nota": ("Sin datos medidos todavia: el publicador sigue el calendario. Faltan " +
                 ("el token de Meta y los identificadores de las publicaciones." if not E("META_PAGE_TOKEN")
                  else "datos de alcance o clics.")) if not con else
                 "Se elige por lo que funciona; con pocas publicaciones medidas la confianza es baja.",
        "confianza": "sin datos" if not con else ("baja" if len(con) < 6 else "media" if len(con) < 20 else "alta"),
    }
    return salida


def elegir_post(cola, dia=None):
    """Devuelve la publicacion que toca hoy. Respeta lo ya avisado (veto en curso). Sin datos: el calendario."""
    dia = dia or hoy()
    posts = cola.get("posts", [])
    for p in posts:                       # 1) una ya avisada y pendiente de veto/publicacion se mantiene
        est = p.get("estado") or {}
        if est.get("avisado") and not est.get("publicado") and not est.get("vetado"):
            return _etiquetar(p, "en curso")
    from datetime import datetime, timezone
    for p in posts:                       # 2) una sola publicacion al dia: si hoy ya se publico o se veto, no se elige otra
        est = p.get("estado") or {}
        for k in ("publicado", "avisado"):
            if est.get(k) and (est.get("publicado") or est.get("vetado")) and \
                    datetime.fromtimestamp(est[k], timezone.utc).strftime("%Y-%m-%d") == dia:
                return None
    d0 = datetime.strptime(dia, "%Y-%m-%d")
    lo, hi = (d0 - timedelta(days=VENTANA_ATRAS)).strftime("%Y-%m-%d"), (d0 + timedelta(days=VENTANA_ADELANTE)).strftime("%Y-%m-%d")
    pend = [p for p in posts if not (p.get("estado") or {}).get("publicado")
            and not (p.get("estado") or {}).get("vetado") and lo <= p["date"] <= hi]
    base = next((p for p in posts if p["date"] == dia and p in pend), None)
    vir = leer("data/viralidad.json", {}) or {}
    tipo = (vir.get("mejor") or {}).get("tipo")
    if tipo and vir.get("modo") == "real":
        cand = sorted([p for p in pend if p.get("kind") == tipo], key=lambda p: p["date"])
        if cand and (base is not None or any(p["date"] <= dia for p in cand)):
            return _etiquetar(cand[0], "viralidad:" + tipo)
    return _etiquetar(base, "calendario") if base else None


def _etiquetar(p, como):
    if p is None:
        return None
    web = config().get("web", "")
    for k in ("caption_es", "caption_en"):
        if p.get(k):
            p[k] = tag_enlaces(p[k], web, p["id"])
    p["elegido"] = como
    return p


def main():
    seco = "--seco" in sys.argv
    cola = leer("social/cola.json", {"posts": []}) or {"posts": []}
    res = leer("data/analitica_resumen.json", {}) or {}
    out = analizar(cola, res, seco)
    guardar("data/viralidad.json", out)
    print("Viralidad:", out["modo"], "| medidas:", out["publicaciones_medidas"], "/", out["publicaciones_total"],
          "| mejor:", out["mejor"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
