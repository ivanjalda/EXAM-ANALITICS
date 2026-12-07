# -*- coding: utf-8 -*-
"""Analitica propia con consentimiento (solo libreria estandar).

1) Descarga del servidor propio (cloudflare/kit-worker.js) los contadores anonimos de los ultimos dias y los
   guarda en data/analitica_resumen.json (visitas, embudo visita > registro > clic Premium > pago, abandonos,
   paginas mas vistas, visitas por publicacion). No hay datos personales, ni IP, ni terceros de publicidad.
2) Si el servidor esta configurado (data/analitica.json -> endpoint) instala el aviso de cookies/analitica
   (assets/consent.js) en todas las paginas html, sin duplicar.
Sin servidor o sin clave: modo seco (lo dice, no falla, no inventa cifras).
Secretos: ANALITICA_CLAVE (la clave de lectura del servidor). Uso: python kit/analitica_engine.py [--instalar]"""
import os
import sys

from kit_comun import E, RAIZ, ahora, config, guardar, http_json, leer

ETIQUETA = '<script src="/assets/consent.js" defer></script>'


def instalar():
    if not os.path.exists(os.path.join(RAIZ, "assets", "consent.js")):
        print("Falta assets/consent.js")
        return 0
    n = 0
    for base, dirs, files in os.walk(RAIZ):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "scripts", "kit", "data")]
        for f in files:
            if not f.endswith(".html"):
                continue
            ruta = os.path.join(base, f)
            try:
                t = open(ruta, encoding="utf-8").read()
            except Exception:
                continue
            if "assets/consent.js" in t or "</body>" not in t:
                continue
            open(ruta, "w", encoding="utf-8").write(t.replace("</body>", ETIQUETA + "</body>", 1))
            n += 1
    print("Aviso de analitica instalado en", n, "paginas nuevas.")
    return n


def resumir(dias):
    """Totales de los ultimos 7 dias guardados."""
    ult = sorted(dias)[-7:]
    tot = {"pv": 0, "registro": 0, "premium": 0, "pago": 0}
    emb = {"pv": 0, "registro": 0, "premium": 0, "pago": 0}
    top = {}
    for d in ult:
        x = dias[d]
        for k in tot:
            tot[k] += x.get(k, 0)
            emb[k] += (x.get("embudo") or {}).get(k, 0)
        for p, n in x.get("top", []):
            top[p] = top.get(p, 0) + n
    abandono = max(0, emb["premium"] - emb["pago"])
    return {"dias_incluidos": len(ult), "totales": tot, "embudo_sesiones": emb,
            "abandonos_premium": abandono,
            "mas_vistas": sorted(top.items(), key=lambda kv: -kv[1])[:10]}


def main():
    cfg = config()
    cfg_a = leer("data/analitica.json", {}) or {}
    endpoint = cfg_a.get("endpoint", "")
    clave = E(cfg.get("analitica_clave_env", "ANALITICA_CLAVE")) or ""
    res = leer("data/analitica_resumen.json", {}) or {}
    res.setdefault("dias", {})
    if not endpoint or not clave:
        falta = "la direccion del servidor (data/analitica.json)" if not endpoint else "la clave ANALITICA_CLAVE"
        res["estado"] = "en seco: falta " + falta
        res["actualizado"] = ahora().isoformat(timespec="seconds")
        guardar("data/analitica_resumen.json", res)
        print("Analitica en seco:", res["estado"])
        return 0
    try:
        base = endpoint.split("/api/")[0]
        r = http_json(base + "/api/stats?dias=4", cabeceras={"X-Clave": clave})
        for d, v in (r.get("dias") or {}).items():
            res["dias"][d] = v
        for d in sorted(res["dias"])[:-120]:
            del res["dias"][d]
        res["estado"] = "real"
        res["resumen_7d"] = resumir(res["dias"])
    except Exception as ex:
        res["estado"] = "error al leer el servidor: " + type(ex).__name__
    res["actualizado"] = ahora().isoformat(timespec="seconds")
    guardar("data/analitica_resumen.json", res)
    print("Analitica:", res["estado"])
    if "--instalar" in sys.argv or endpoint:
        instalar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
