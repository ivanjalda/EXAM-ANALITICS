# -*- coding: utf-8 -*-
"""Reparacion automatica (solo libreria estandar): si el ultimo intento de un motor fallo, lo relanza UNA vez al dia.
Ademas vigila los motores con horario: GitHub a veces se salta ejecuciones programadas; si un motor lleva mas tiempo
del que le toca sin ejecutarse, lo lanza (como mucho una vez cada 6 horas por motor) y lo apunta en data/guardian.json.
Si vuelve a fallar el mismo dia, avisa al dueno por Telegram (una sola vez). Necesita GITHUB_TOKEN y GITHUB_REPOSITORY
(los pone GitHub Actions). Fuera de Actions no hace nada."""
import json
import sys
import urllib.request
from datetime import datetime, timezone

from kit_comun import E, config, guardar, hoy, leer, telegram

PROPIO = "guardian"
# horas maximas sin ejecutarse, segun el horario de cada tarea (margen incluido)
MAX_HORAS = {"exam_update.yml": 27, "kit-motores.yml": 27, "mantenimiento_mejora.yml": 13, "director-yarvis.yml": 7,
             "social_publisher.yml": 3, "kit-predicciones.yml": 8 * 24, "motores-calidad.yml": 27}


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
        est = {"dia": hoy(), "relanzados": [], "avisados": [], "atrasados": est.get("atrasados", {})}
    for w in api("/actions/workflows?per_page=100").get("workflows", []):
        if w.get("state") != "active" or PROPIO in w["path"]:
            continue
        runs = api("/actions/workflows/%d/runs?per_page=1&branch=main" % w["id"]).get("workflow_runs", [])
        archivo = w["path"].split("/")[-1]
        if archivo in MAX_HORAS:
            ult = runs[0]["created_at"] if runs else "2000-01-01T00:00:00Z"
            horas = (datetime.now(timezone.utc) - datetime.fromisoformat(ult.replace("Z", "+00:00"))).total_seconds() / 3600
            ultimo_lanz = est.setdefault("atrasados", {}).get(archivo, "2000-01-01T00:00:00+00:00")
            desde = (datetime.now(timezone.utc) - datetime.fromisoformat(ultimo_lanz)).total_seconds() / 3600
            en_marcha = bool(runs) and runs[0].get("status") in ("queued", "in_progress")
            if horas > MAX_HORAS[archivo] and desde >= 6 and not en_marcha:
                try:
                    api("/actions/workflows/%d/dispatches" % w["id"], {"ref": "main"})
                    est["atrasados"][archivo] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                    print("Atrasado %.0f h, lanzado:" % horas, w["name"])
                except Exception as ex:
                    print("No se puede lanzar", w["name"], type(ex).__name__)
                continue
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
