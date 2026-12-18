# Cabeceras de seguridad

— Equipo Aula, Study Analytic (reporta a ALTAIR) · 2026-12-18

> PROPUESTA: nada de esto se publica ni se envía solo. 

Respuesta 200 en 201 ms.
Faltan: HSTS, nosniff, política de referente, CSP, permisos del navegador, anti-iframe.

Regla de Cloudflare (Reglas > Transformar > Modificar cabecera de respuesta): X-Content-Type-Options: nosniff · Referrer-Policy: strict-origin-when-cross-origin · Permissions-Policy: camera=(), microphone=(), geolocation=() · X-Frame-Options: SAMEORIGIN. La CSP se prueba primero en modo «solo informar».
