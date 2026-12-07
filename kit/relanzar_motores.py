# -*- coding: utf-8 -*-
"""Reparacion automatica (solo libreria estandar): si el ultimo intento de un motor fallo, lo relanza UNA vez al dia.
Si vuelve a fallar el mismo dia, avisa al dueno por Telegram (una sola vez). Necesita GITHUB_TOKEN y GITHUB_REPOSITORY
(los pone GitHub Actions). Fuera de Actions no hace nada."""
import json
import sys
import urllib.request

from kit_comun import E, config, guardar, hoy, leer, telegram

PROPIO = "guardian"


def api(ruta, datos=None, metodo=None):
    req = urllib.request.Request("https://api.github.com/repos/" + E("GITHUB_REPOSITORY") + ruta,
                                 headers={"Authorization": "Bearer " + E("GITHUB_TOKEN"),
                                          "Accept": "application/vnd.github+json", "User-Agent": "c16-kit"},
                                 method=metodo or ("POST" if datos is not None else "GET"))
    if datos is not None:
        req.data = json.dumps(datos).encode()
    with urllib.request.urlopen(req, timeout=25) as r:
        b = r.read()
        return json.loads(b) if b else {}


def main():
    if not (E("GITHUB_TOKEN") and E("GITHUB_REPOSITORY")):
        print("Sin entorno de GitHub: nada que hacer.")
        return 0
    cfg = config()
    est = leer("data/guardian.json", {}) or {}
    if est.get("dia") != hoy():
        est = {"dia": hoy(), "relanzados": [], "avisados": []}
    for w in api("/actions/workflows?per_page=100").get("workflows", []):
        if w.get("state") != "active" or PROPIO in w["path"]:
            continue
        runs = api("/actions/workflows/%d/runs?per_page=1&branch=main" % w["id"]).get("workflow_runs", [])
        if not runs or runs[0].get("status") != "completed" or runs[0].get("conclusion") != "failure":
            continue
        nombre = w["name"]
        if w["id"] not in est["relanzados"]:
            try:
                api("/actions/workflows/%d/dispatches" % w["id"], {"ref": "main"})
                est["relanzados"].append(w["id"])
                print("Relanzado:", nombre)
            except Exception as ex:
                print("No se puede relanzar", nombre, type(ex).__name__)
                est["relanzados"].append(w["id"])
        elif w["id"] not in est["avisados"]:
            est["avisados"].append(w["id"])
            telegram("⚠️ %s · el motor «%s» falló otra vez tras relanzarlo. Lo revisamos." % (cfg["marca"], nombre), cfg)
    guardar("data/guardian.json", est)
    return 0


if __name__ == "__main__":
    sys.exit(main())
