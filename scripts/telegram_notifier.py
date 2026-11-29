# -*- coding: utf-8 -*-
"""Study Analytic - avisos diarios por Telegram (espanol e ingles). Solo libreria estandar.
Secretos de GitHub: TELEGRAM_TOKEN, TELEGRAM_CHAT_ES y TELEGRAM_CHAT_EN.
Si faltan, no envia nada y no falla."""
import datetime as dt
import html
import json
import os
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
TOKEN = os.environ.get("TELEGRAM_TOKEN", "").strip()
CHATS = {"es": os.environ.get("TELEGRAM_CHAT_ES", "").strip(), "en": os.environ.get("TELEGRAM_CHAT_EN", "").strip()}
HOY = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def leer(n, d):
    try:
        with open(os.path.join(DATA, n), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return d


def e(s):
    return html.escape(str(s or ""))


def mensaje(lang, pub, fechas, web):
    en = lang == "en"
    ex, cu, ca = pub.get("examen") or {}, pub.get("curso") or {}, pub.get("carrera") or {}
    l = ["🎓 <b>STUDY ANALYTIC · %s</b>" % ("Daily brief" if en else "Resumen del día"), ""]
    if ex:
        l += ["📌 <b>%s</b>" % ("Official exam of the day" if en else "Examen oficial del día"),
              "<b>%s</b> · %s" % (e(ex["en"] if en else ex["nombre"]), e(ex["org"])),
              "🗓 %s" % e(ex["periodo_en"] if en else ex["periodo_es"]), ""]
    if fechas:
        l.append("⏰ <b>%s</b>" % ("Upcoming official dates" if en else "Próximas fechas oficiales"))
        for f in fechas[:5]:
            l.append("• %s · %s · %s" % (e(f["examen"].upper()), e(f["fecha"]), e(f.get("tipo", ""))))
        l.append("")
    if cu:
        l += ["📚 <b>%s</b>: %s" % ("Course for your CV" if en else "Curso para tu currículum", e(cu["n"])),
              e(cu["en"] if en else cu["es"]), e(cu["url"]), ""]
    if ca:
        l += ["🧭 <b>%s</b> %s" % ("How to become:" if en else "Cómo llegar a ser:", e(ca["en"] if en else ca["es"])),
              e(ca["ruta_en"] if en else ca["ruta_es"]), ""]
    l.append("🌐 %s" % e(web))
    return "\n".join(l)


def enviar(chat, texto):
    datos = urllib.parse.urlencode({"chat_id": chat, "text": texto, "parse_mode": "HTML",
                                    "disable_web_page_preview": "true"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://api.telegram.org/bot%s/sendMessage" % TOKEN, data=datos), timeout=30) as r:
        r.read()


def main():
    estado = leer("telegram_estado.json", {})
    if not TOKEN or not any(CHATS.values()):
        print("Telegram sin configurar: no se envia nada.")
        return
    if estado.get("ultimo_envio") == HOY:
        print("Hoy ya se envio.")
        return
    pub = leer("publicacion.json", {})
    fechas = [f for f in leer("proximas.json", {}).get("fechas", []) if f.get("dias", -1) >= 0]
    web = leer("config.json", {}).get("web", "")
    enviados = 0
    for lang, chat in CHATS.items():
        if not chat:
            continue
        try:
            enviar(chat, mensaje(lang, pub, fechas, web))
            enviados += 1
            print("Enviado a Telegram (%s)" % lang)
        except Exception as ex:
            print("Error enviando a Telegram (%s): %s" % (lang, ex))
    if enviados:
        estado["ultimo_envio"] = HOY
        with open(os.path.join(DATA, "telegram_estado.json"), "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
