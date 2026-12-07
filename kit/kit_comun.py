# -*- coding: utf-8 -*-
"""Utilidades comunes del kit de motores (solo libreria estandar).
Lee data/kit.json (marca, web, nombres de secretos). No contiene claves."""
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RAIZ, "data")
E = os.environ.get


def ahora():
    return datetime.now(timezone.utc)


def hoy():
    return ahora().strftime("%Y-%m-%d")


def leer(ruta, defecto=None):
    try:
        with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar(ruta, obj):
    p = os.path.join(RAIZ, ruta)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def config():
    c = leer("data/kit.json", {}) or {}
    c.setdefault("marca", "Negocio")
    c.setdefault("web", "")
    return c


def primero_env(nombres):
    for n in nombres or []:
        v = (E(n) or "").strip()
        if v:
            return v
    return ""


def http_json(url, datos=None, cabeceras=None, timeout=25):
    """GET (sin datos) o POST (datos = dict, JSON). Devuelve dict o lanza error."""
    req = urllib.request.Request(url, headers=cabeceras or {})
    if datos is not None:
        req.data = json.dumps(datos).encode()
        req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "c16-kit/1.0")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def telegram(texto, cfg=None, botones=None):
    """Avisa al dueno por Telegram. Devuelve True si se envio; sin claves no hace nada."""
    cfg = cfg or config()
    token = primero_env(cfg.get("tg_token_env"))
    chat = primero_env(cfg.get("tg_owner_env"))
    if not token or not chat:
        print("[Telegram en seco] " + texto.replace("\n", " | ")[:200])
        return False
    datos = {"chat_id": chat, "text": texto[:3900], "disable_web_page_preview": True}
    if botones:
        datos["reply_markup"] = json.dumps({"inline_keyboard": botones})
    try:
        body = urllib.parse.urlencode(datos).encode()
        urllib.request.urlopen(urllib.request.Request(
            "https://api.telegram.org/bot%s/sendMessage" % token, data=body), timeout=25)
        return True
    except Exception as ex:
        print("No se pudo avisar por Telegram:", type(ex).__name__)
        return False
