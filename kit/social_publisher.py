# -*- coding: utf-8 -*-
"""Publicador diario de Study Analytic con veto del dueno (solo libreria estandar).

Regla «auto con veto»: toma la publicacion que toca hoy (la elige viralidad_engine.elegir_post segun lo que
funciona; sin datos, el calendario), avisa al Telegram del dueno con el texto y el boton «🚫 No publicar», y
si en 2 horas no lo pulsa la publica en las redes conectadas.
Claves (secretos de GitHub): TELEGRAM_TOKEN (bot), OWNER_CHAT_ID (chat del dueno), VETO_API (direccion del servidor
cloudflare/kit-worker.js), META_PAGE_ID y META_PAGE_TOKEN (pagina de Facebook; token que no caduca).
Instagram necesita imagen y esta cola es de texto, asi que solo Facebook.
Sin las claves no publica nada: modo seco. Uso: python kit/social_publisher.py [--seco]"""
import json
import sys
import time
import urllib.parse
import urllib.request

from kit_comun import E, config, guardar, hoy, http_json, leer
from viralidad_engine import elegir_post

VETO_HORAS = 2


def post(url, datos):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(datos).encode())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def main(seco=False):
    cola = leer("social/cola.json", None)
    if not cola:
        print("Sin cola de publicaciones.")
        return 0
    item = elegir_post(cola, hoy())
    if not item:
        print("No hay publicacion para hoy.")
        return 0
    cfg = config()
    token, chat, veto = E("TELEGRAM_TOKEN"), E("OWNER_CHAT_ID"), E("VETO_API")
    if seco or not (token and chat and veto):
        print("Modo seco (faltan claves del bot o del veto):", item["id"], "|", item["caption_es"][:80].replace("\n", " "),
              "| elegida por:", item.get("elegido"))
        return 0
    est = item.setdefault("estado", {})
    if not est.get("avisado"):
        txt = "📣 %s · publicación de hoy\n\n%s\n\n⏰ Se publica sola en %d h si no pulsas «🚫 No publicar»." % (
            cfg["marca"], item["caption_es"][:900], VETO_HORAS)
        post("https://api.telegram.org/bot%s/sendMessage" % token, {
            "chat_id": chat, "text": txt[:3900], "disable_web_page_preview": "true",
            "reply_markup": json.dumps({"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": "nv:" + item["id"]}]]})})
        est["avisado"] = time.time()
        guardar("social/cola.json", cola)
        print("Aviso enviado; se publica en", VETO_HORAS, "h si no hay veto.")
        return 0
    if est.get("publicado") or est.get("vetado"):
        return 0
    if time.time() - est["avisado"] < VETO_HORAS * 3600:
        print("Esperando el plazo de veto.")
        return 0
    try:
        if http_json(veto.rstrip("/") + "/api/veto?id=" + urllib.parse.quote(item["id"])).get("veto"):
            est["vetado"] = True
            guardar("social/cola.json", cola)
            print("Vetada por el dueño: no se publica.")
            return 0
    except Exception as ex:
        print("No se pudo comprobar el veto; por seguridad no se publica hoy:", ex)
        return 0
    hechos = []
    if E("META_PAGE_ID") and E("META_PAGE_TOKEN"):
        r = post("https://graph.facebook.com/v21.0/%s/feed" % E("META_PAGE_ID"),
                 {"message": item["caption_es"], "access_token": E("META_PAGE_TOKEN")})
        est["fb_id"] = r.get("id")
        hechos.append("Facebook")
    est["publicado"] = time.time()
    est["redes"] = hechos
    guardar("social/cola.json", cola)
    post("https://api.telegram.org/bot%s/sendMessage" % token, {
        "chat_id": chat, "text": "✅ Publicado (%s): %s" % (", ".join(hechos) or "sin redes conectadas todavía", item["id"])})
    return 0


if __name__ == "__main__":
    sys.exit(main("--seco" in sys.argv))
