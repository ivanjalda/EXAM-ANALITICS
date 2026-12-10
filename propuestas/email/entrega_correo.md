# Entrega de correo

— Equipo Aula, Study Analytic (reporta a ALTAIR) · 2026-12-10

> PROPUESTA: nada de esto se publica ni se envía solo. 

- SPF: correcto
- DMARC: FALTA
- DKIM (Brevo): FALTA

Registros a crear en Cloudflare (DNS, solo el dueño): SPF `v=spf1 include:spf.brevo.com ~all` · DMARC `v=DMARC1; p=none; rua=mailto:contacto@studyanalytic.com` · DKIM: los CNAME que da Brevo en Remitentes y dominios.
