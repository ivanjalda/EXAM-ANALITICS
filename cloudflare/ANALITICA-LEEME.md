# Analítica propia con consentimiento (gratis, en Cloudflare)

Qué hace: si la persona pulsa «Aceptar» en el aviso (ES/EN), se cuentan visitas de NUESTRA web de forma anónima
(página vista, registro, clic en Premium, pago). Sin cookies, sin IP guardada, sin publicidad de terceros.
Si pulsa «Rechazar» no se mide nada.

Estado: **en seco**. No hay servidor creado, así que el aviso no se muestra y no se envía nada.

Para encenderlo (apunta el dueño, una sola vez):
1. Cloudflare → Workers → crear un Worker con el código de `kit-worker.js`.
2. Crear un KV llamado KIT y enlazarlo al Worker con el nombre KIT.
3. Variable SITE = la dirección de la web. Secreto ANALITICA_CLAVE = un texto largo inventado.
4. En GitHub (Settings → Secrets) crear el secreto ANALITICA_CLAVE con el mismo texto.
5. Poner la dirección del Worker + /api/evento en data/analitica.json → "endpoint".
Al día siguiente el motor instala el aviso en todas las páginas y empieza a guardar data/analitica_resumen.json.
