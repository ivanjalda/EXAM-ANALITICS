# -*- coding: utf-8 -*-
"""Motor REGISTRO DE MOTORES: el contador honesto de motores que de verdad funcionan.

Que mide: cuantos motores nuevos hay (data/motores/*.json) con su estado y la fecha de su ultima
ejecucion, y cuantos motores clasicos del negocio existen por sus scripts. Marca los que fallan
o llevan mas de 48 horas sin ejecutarse.
Por que ayuda a vender: un motor parado no publica, no vigila y no vende; saber cuales trabajan
de verdad evita creer que todo va bien cuando no es asi. Solo mide.
"""
import glob
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ejecutar, leer_json, leer_texto, paginas_html, ruta, RAIZ  # noqa: E402

ID = "registro_motores"
NOMBRE = "Registro de motores"
CLASICOS = ["scripts/exam_engine.py", "scripts/resumidor.py", "scripts/banco.py", "scripts/mantenimiento.py", "scripts/mejora.py",
            "scripts/descubridor.py", "scripts/telegram_notifier.py", "yarvis/director.py", "kit/analitica_engine.py",
            "kit/suscriptores_engine.py", "kit/viralidad_engine.py", "kit/competencia_engine.py", "kit/mejora_competencia.py",
            "kit/predicciones_engine.py", "kit/relanzar_motores.py", "kit/social_publisher.py", "kit/social_cola.py",
            "scripts/redes.py", "scripts/paginas_us.py"]


def medir(seco):
    ahora = datetime.now(timezone.utc)
    cuenta = {"ok": 0, "aviso": 0, "fallo": 0}
    viejos, problemas, nuevos = 0, [], 0
    for f in sorted(glob.glob(ruta("data", "motores", "*.json"))):
        ident = os.path.basename(f)[:-5]
        if ident == ID:
            continue
        d = leer_json(os.path.relpath(f, RAIZ), {}) or {}
        nuevos += 1
        est = d.get("estado", "fallo")
        cuenta[est if est in cuenta else "fallo"] += 1
        try:
            fe = datetime.fromisoformat(str(d.get("fecha")).replace("Z", "+00:00"))
            if fe.tzinfo is None:
                fe = fe.replace(tzinfo=timezone.utc)
            horas = (ahora - fe).total_seconds() / 3600
        except Exception:
            horas = 9999
            fe = None
        if horas > 48:
            viejos += 1
            problemas.append("%s: sin ejecutarse desde %s" % (ident, fe.date().isoformat() if fe else "nunca"))
        if est == "fallo":
            problemas.append("%s: en fallo" % ident)
    clasicos = sum(1 for c in CLASICOS if os.path.isfile(ruta(c)))
    for c in CLASICOS:
        if not os.path.isfile(ruta(c)):
            pass
    aviso = cuenta["fallo"] > 0 or viejos > 0
    return {
        "estado": "aviso" if aviso else "ok",
        "resumen": "%d motores reales (%d nuevos y %d clásicos); %d en fallo, %d parados más de 48 h" % (nuevos + clasicos, nuevos, clasicos, cuenta["fallo"], viejos),
        "metricas": {"motores_nuevos": nuevos, "motores_clasicos": clasicos, "total": nuevos + clasicos, "ok": cuenta["ok"],
                     "aviso": cuenta["aviso"], "fallo": cuenta["fallo"], "sin_ejecutar_48h": viejos},
        "problemas": problemas, "arreglado": [],
    }


if __name__ == "__main__":
    sys.exit(ejecutar(ID, NOMBRE, medir))
