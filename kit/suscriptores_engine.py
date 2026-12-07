# -*- coding: utf-8 -*-
"""Motor de suscriptores (gratis + Premium), solo libreria estandar. No toca precios ni Stripe.

Cuenta lo que se puede medir de verdad:
  - Miembros de los canales gratis de Telegram (Bot API getChatMemberCount) si hay token y canal.
  - Altas medidas por la analitica propia (evento «registro») de data/analitica_resumen.json.
  - Premium: solo se cuenta si existe data/premium_manual.json ({"total": N}); si no, queda «sin dato»
    (el cobro vive en Stripe y aqui no se toca).
Guarda data/suscriptores.json con historial diario y avisa al dueno por Telegram solo cuando hay cambio.
Uso: python kit/suscriptores_engine.py [--seco]"""
import sys
import urllib.parse
import urllib.request
import json

from kit_comun import E, ahora, config, guardar, hoy, leer, primero_env, telegram


def miembros(token, chat):
    q = urllib.parse.urlencode({"chat_id": chat})
    with urllib.request.urlopen("https://api.telegram.org/bot%s/getChatMemberCount?%s" % (token, q), timeout=20) as r:
        d = json.loads(r.read())
    return int(d["result"]) if d.get("ok") else None


def main():
    seco = "--seco" in sys.argv
    cfg = config()
    token = primero_env(cfg.get("tg_token_env"))
    canales = cfg.get("tg_canales_env") or {}
    est = leer("data/suscriptores.json", {}) or {}
    hist = est.setdefault("historial", {})
    dia = hoy()
    fila = hist.get(dia, {})
    for lang, env in canales.items():
        chat = (E(env) or "").strip()
        if not (token and chat) or seco:
            continue
        try:
            n = miembros(token, chat)
            if n is not None:
                fila["telegram_" + lang] = n
        except Exception as ex:
            print("Canal", lang, "sin dato:", type(ex).__name__)
    a = (leer("data/analitica_resumen.json", {}) or {}).get("dias", {}).get(dia, {})
    if a:
        fila["altas_medidas"] = a.get("registro", 0)
        fila["clics_premium_medidos"] = a.get("premium", 0)
    prem = leer("data/premium_manual.json", None)
    fila["premium"] = prem.get("total") if isinstance(prem, dict) else None
    hist[dia] = fila
    for d in sorted(hist)[:-400]:
        del hist[d]
    dias = sorted(hist)
    previo = hist[dias[-2]] if len(dias) > 1 else {}
    cambios = []
    for k, v in fila.items():
        if k.startswith("telegram_") and isinstance(v, int) and isinstance(previo.get(k), int) and v != previo[k]:
            cambios.append("%s: %+d (ahora %d)" % ("Canal " + k[-2:].upper(), v - previo[k], v))
    est["actualizado"] = ahora().isoformat(timespec="seconds")
    est["estado"] = "real" if any(k.startswith("telegram_") for k in fila) or fila.get("altas_medidas") is not None \
        else "en seco: sin canal de Telegram ni analitica todavia"
    est["premium_nota"] = "Premium solo se cuenta con data/premium_manual.json; el cobro (Stripe) no se toca desde aqui."
    guardar("data/suscriptores.json", est)
    print("Suscriptores:", est["estado"], fila)
    if cambios and not seco and est.get("ultimo_aviso") != dia:
        if telegram("👥 %s · suscriptores\n%s" % (cfg["marca"], "\n".join(cambios)), cfg):
            est["ultimo_aviso"] = dia
            guardar("data/suscriptores.json", est)
    return 0


if __name__ == "__main__":
    sys.exit(main())
