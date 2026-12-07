# -*- coding: utf-8 -*-
"""Predicciones semanales (solo libreria estandar). Nunca inventa cifras.

Con los datos reales guardados (visitas, altas, clics Premium, pagos medidos y suscriptores de Telegram) calcula,
para la semana que viene, el rango esperado = lo que ocurrio en las ultimas semanas completas (media y minimo-maximo)
y la tendencia. Si hay menos de 14 dias de datos dice «aun sin datos suficientes» y no predice.
Guarda data/predicciones.json (con el seguimiento de aciertos) y manda UN resumen por semana a Telegram,
solo si hay algo que contar. Uso: python kit/predicciones_engine.py [--seco] [--forzar]"""
import sys
from datetime import datetime, timedelta

from kit_comun import ahora, config, guardar, hoy, leer, telegram

METRICAS = [("pv", "visitas"), ("registro", "altas"), ("premium", "clics en Premium"), ("pago", "pagos")]


def semanas(dias, hasta, n=4):
    """Suma por bloques de 7 dias terminados en hasta (inclusive), del mas reciente al mas antiguo."""
    out = []
    fin = datetime.strptime(hasta, "%Y-%m-%d")
    for i in range(n):
        f1 = fin - timedelta(days=7 * i)
        claves = [(f1 - timedelta(days=k)).strftime("%Y-%m-%d") for k in range(7)]
        if sum(1 for c in claves if c in dias) < 7:
            break
        out.append({m: sum((dias[c].get(m) or 0) for c in claves) for m, _ in METRICAS})
    return out


def prediccion(sem):
    if len(sem) < 2:
        return None
    res = {}
    for m, _ in METRICAS:
        v = [s[m] for s in sem]
        media = sum(v) / len(v)
        res[m] = {"esperado": round(media), "minimo": min(v), "maximo": max(v),
                  "tendencia": "sube" if v[0] > v[1] else "baja" if v[0] < v[1] else "igual",
                  "ultima_semana": v[0], "semanas_usadas": len(v)}
    return res


def main():
    seco, forzar = "--seco" in sys.argv, "--forzar" in sys.argv
    cfg = config()
    dias = (leer("data/analitica_resumen.json", {}) or {}).get("dias", {})
    est = leer("data/predicciones.json", {}) or {}
    hist = est.setdefault("historial", [])
    ayer = (ahora() - timedelta(days=1)).strftime("%Y-%m-%d")
    sem = semanas(dias, ayer)
    # acierto de la prediccion anterior frente a lo que paso de verdad
    if hist and sem and hist[-1].get("real") is None and hist[-1].get("hasta") != ayer:
        hist[-1]["real"] = {m: sem[0][m] for m, _ in METRICAS}
    pred = prediccion(sem)
    est["actualizado"] = ahora().isoformat(timespec="seconds")
    if not pred:
        est["estado"] = "aun sin datos suficientes (hacen falta 14 dias seguidos de analitica real)"
        est["dias_con_datos"] = len(dias)
        guardar("data/predicciones.json", est)
        print("Predicciones:", est["estado"])
        return 0
    est["estado"] = "real"
    est["semana_siguiente"] = pred
    hist.append({"fecha": hoy(), "hasta": ayer, "prediccion": {m: pred[m]["esperado"] for m, _ in METRICAS}, "real": None})
    est["historial"] = hist[-30:]
    ultimo = est.get("ultimo_envio")
    toca = forzar or not ultimo or (datetime.strptime(hoy(), "%Y-%m-%d") - datetime.strptime(ultimo, "%Y-%m-%d")).days >= 6
    guardar("data/predicciones.json", est)
    if seco or not toca:
        print("Predicciones guardadas (sin aviso):", "seco" if seco else "ya enviado esta semana")
        return 0
    f = {"sube": "↑ sube", "baja": "↓ baja", "igual": "= igual"}
    lin = ["📈 %s · previsión de la semana que viene" % cfg["marca"], ""]
    for m, nombre in METRICAS:
        p = pred[m]
        lin.append("• %s: unas %d (entre %d y %d), %s" % (nombre, p["esperado"], p["minimo"], p["maximo"], f[p["tendencia"]]))
    lin += ["", "Basado en %d semanas con datos reales." % pred["pv"]["semanas_usadas"]]
    if telegram("\n".join(lin), cfg):
        est["ultimo_envio"] = hoy()
        guardar("data/predicciones.json", est)
    return 0


if __name__ == "__main__":
    sys.exit(main())
