# Motores de Study Analytic

<!-- motores80:inicio -->
## Camino a 150 motores: catálogo del Equipo Aula (Study Analytic)

Informa a ALTAIR con `INFORME_AL_DIRECTOR.md` cada día. Todo se ejecuta en `motores80/ejecutar.py` (un solo flujo diario, hilos en paralelo).

- Motores reales ya existentes: **17**
- Motores nuevos (`motores80/`): **159** (de ellos de ventas/captación: **94**)
- **Total: 176**

### Motores que ya existían (se mantienen)

| Motor | Qué hace | Archivo | Cuándo | Estado |
|---|---|---|---|---|
| Motor principal de exámenes | Construye páginas de exámenes y datos | `scripts/exam_engine.py` | diario | existente, en servicio |
| Bancos de exámenes oficiales | Descarga y organiza bancos | `scripts/banco.py` | diario | existente, en servicio |
| Descubridor diario | Encuentra exámenes y fuentes nuevas | `scripts/descubridor.py` | diario | existente, en servicio |
| Resumidor | Resume exámenes oficiales | `scripts/resumidor.py` | diario | existente, en servicio |
| Mejora diaria | Mejora la web cada día | `scripts/mejora.py` | diario | existente, en servicio |
| Mantenimiento | Se revisa y arregla solo | `scripts/mantenimiento.py` | cada 6 h | existente, en servicio |
| Avisos por Telegram | Avisos diarios ES/EN | `scripts/telegram_notifier.py` | diario | existente, en servicio |
| Analítica propia | Resumen anónimo de visitas | `kit/analitica_engine.py` | diario | existente, en servicio |
| Competencia | Mejora aprendiendo de fuentes públicas | `kit/competencia_engine.py` | diario | existente, en servicio |
| Suscriptores | Gratis y Premium | `kit/suscriptores_engine.py` | diario | existente, en servicio |
| Viralidad | Qué publicaciones funcionan | `kit/viralidad_engine.py` | diario | existente, en servicio |
| Predicciones semanales | Resumen y previsión | `kit/predicciones_engine.py` | lunes | existente, en servicio |
| Cola de redes | Prepara publicaciones con datos reales | `kit/social_cola.py` | diario | existente, en servicio |
| Publicador con veto | Publica pasadas 2 h sin veto | `kit/social_publisher.py` | cada hora | existente, en servicio |
| Guardián | Relanza motores que fallaron | `kit/relanzar_motores.py` | cada 3 h | existente, en servicio |
| Asistente virtual | Conocimiento del asistente | `asistente/motor.py` | diario | existente, en servicio |
| Director para YARVIS | Informa del estado a YARVIS | `yarvis/director.py` | cada 3 h | existente, en servicio |

### Motores nuevos

| Id | Motor | Área | Ventas | Qué hace | Fuente | Frecuencia | Último estado |
|---|---|---|---|---|---|---|---|
| `a01_convocatorias_noticias` | Noticias de convocatorias del BOE | contenido | sí | Convierte las convocatorias oficiales más recientes (BOE) en borradores de noticia con el enlace al PDF oficial y la página de la web que ayuda a prepararlas. | archivos del repositorio | diaria | ok |
| `a02_examenes_sin_resumen` | Exámenes del catálogo sin resumen estadístico | contenido | sí | Cruza el catálogo de exámenes con los resúmenes estadísticos ya generados y ordena los que faltan por demanda probable (país y categoría) con su fuente oficial. | archivos del repositorio | diaria | ok |
| `a03_temas_social` | Publicaciones con los temas que más caen | social | sí | Escribe el borrador de publicación «los 5 temas que más caen en…» con los porcentajes reales de los resúmenes y el enlace con UTM, en español e inglés. | archivos del repositorio | diaria | ok |
| `a04_temas_al_alza` | Temas que suben | contenido | sí | Busca los temas con tendencia al alza en varias convocatorias y propone el artículo «temas que suben en…» con el dato real. | archivos del repositorio | diaria | ok |
| `a05_preguntas_repetidas_landing` | Página «preguntas repetidas en el examen» | seo | sí | Construye el borrador de la página que hoy falta en la brecha de palabras: los conceptos que salen en todas las convocatorias oficiales analizadas, con datos reales y enlace al resumen de cada examen. | archivos del repositorio | diaria | ok |
| `a06_simulacro_landing` | Página «simulacro de examen oficial» | seo | sí | Construye el borrador de la página de simulacros con los exámenes que tienen cuadernos oficiales analizados y banco de preguntas; es el puente natural hacia Premium. | archivos del repositorio | diaria | ok |
| `a07_catalogo_cola_larga` | Búsquedas por examen del catálogo | seo | sí | Para cada examen del catálogo comprueba si su página tiene apartados sobre temario, fechas, preguntas anteriores y requisitos, y lista los apartados que faltan por orden de demanda. | archivos del repositorio | diaria | ok |
| `a08_enlaces_oficiales_catalogo` | Enlaces oficiales del catálogo | fiabilidad |  | Comprueba cada día 15 enlaces oficiales de exámenes e inscripciones del catálogo y lista los marcados para revisar; un enlace oficial roto hunde la confianza. | webs oficiales (15 por día en rotación) | diaria | ok |
| `a09_examenes_por_carrera` | Enlaces entre carreras y exámenes | seo | sí | Comprueba que cada página de carrera enlace a los exámenes que necesita y que cada examen enlace de vuelta a sus carreras; lista los enlaces que faltan. | archivos del repositorio | diaria | ok |
| `a10_cursos_afiliacion` | Cursos recomendados y programas de afiliación | alianzas | sí | Toma las plataformas de cursos del catálogo y da la búsqueda de su programa de afiliados y un mensaje de contacto; solo si el programa existe se enlazará con aviso. | archivos del repositorio | diaria | ok |
| `a11_calendario_inscripciones` | Calendario de convocatorias del catálogo | social | sí | Lee los meses citados en el periodo de cada examen del catálogo y arma el calendario de los próximos 3 meses con contenido y recordatorio para cada examen. | archivos del repositorio | diaria | ok |
| `a12_telegram_semanal` | Resumen semanal para Telegram | comunidad | sí | Redacta el aviso semanal con los resúmenes actualizados, las convocatorias nuevas y un tema al alza, en español sencillo y con el botón «No enviar». | archivos del repositorio | semanal | sin ejecutar |
| `a13_confianza_estadistica` | Aviso de muestra pequeña en los resúmenes | legal |  | Marca los resúmenes basados en menos de 3 exámenes oficiales y comprueba que su página avise de que la muestra es pequeña, para no prometer lo que los datos no sostienen. | archivos del repositorio | diaria | ok |
| `i01_enlaces_ancla_variados` | Anclas de enlace descriptivas | seo |  | Detecta anclas genéricas («haz clic aquí», «read more») y destinos con una sola ancla repetida; propone anclas descriptivas por destino. | archivos del repositorio | diaria | ok |
| `i02_paginas_ciudad_pais` | Páginas por país | seo | sí | Cruza los países del negocio y del catálogo con los títulos de la web y propone las páginas por país que faltan, con título listo. | archivos del repositorio | diaria | ok |
| `i03_glosario_terminos` | Glosario de términos | seo | sí | Crea el borrador de página glosario con los términos que más se repiten en los encabezados de la web y enlaza a la guía de cada uno. | archivos del repositorio | diaria | ok |
| `i04_migas_pan` | Migas de pan (BreadcrumbList) | seo | sí | Añade en vivo el dato estructurado BreadcrumbList (inicio > carpeta > página) con nombres reales a las páginas que no lo tienen (hasta 40 al día). | archivos del repositorio | diaria | ok |
| `i05_busquedas_cola_larga` | Búsquedas de cola larga | seo | sí | Combina cada palabra clave con intenciones de compra (gratis, paso a paso, precio, pdf...) y lista las combinaciones que ninguna página cubre. | archivos del repositorio | diaria | ok |
| `i06_resumen_tabla_contenido` | Índice en páginas largas | seo |  | Para páginas de más de 1500 palabras con 4 o más apartados y sin índice, prepara la tabla de contenido con anclas. | archivos del repositorio | diaria | ok |
| `i07_carruseles_cuadro` | Carruseles desde tablas y listas | social | sí | Convierte tablas y listas reales de la web en esquemas de carrusel de 6 diapositivas con logo y enlace con UTM. | archivos del repositorio | diaria | ok |
| `i08_hilos_x` | Hilos para X y Threads | social | sí | Resume cada guía en un hilo de hasta 6 mensajes de 280 caracteres con el enlace y UTM al final. | archivos del repositorio | diaria | ok |
| `i09_mejor_hora_publicar` | Mejor hora de publicación | social | sí | Cruza los datos de viralidad propios para recomendar la hora y el día por red; si aún no hay datos medidos, usa ventanas habituales marcadas como tales. | archivos del repositorio | diaria | ok |
| `i10_reciclar_contenido` | Reciclaje de contenido | social | sí | Elige los 10 contenidos con mejor alcance (o las guías más completas si aún no hay datos), guarda cuándo se promocionaron y propone volver a publicarlos cada 60 días con otro gancho. | archivos del repositorio | diaria | ok |
| `i11_asuntos_ab` | Asuntos A/B del boletín | email | sí | Prepara dos asuntos por boletín (beneficio frente a curiosidad), guarda las variantes y, si hay resultados propios en data/motores80/asuntos_resultados.json, declara el ganador. | archivos del repositorio | diaria | ok |
| `i12_segmentos_intereses` | Segmentos por interés | email | sí | Define segmentos de la lista por carpeta de contenido leída (ya con etiqueta UTM por segmento) listos para crear en Brevo. | archivos del repositorio | diaria | ok |
| `i13_secuencia_premium` | Secuencia hacia Premium | email | sí | Borrador de 4 correos para pasar de gratis a Premium usando solo lo que Premium incluye hoy en la web; nunca toca precios ni pagos. | archivos del repositorio | diaria | ok |
| `i14_pruebas_titulares` | Pruebas de titulares de la portada | cro | sí | Propone dos titulares alternativos para la portada, con el fragmento para medir clics con el contador propio, y registra el plan de la prueba. | archivos del repositorio | diaria | ok |
| `i15_formularios_cortos` | Formularios más cortos | cro | sí | Cuenta los campos de cada formulario (también los escritos dentro de plantillas JavaScript) y propone quitar los que sobran por encima de 4. | archivos del repositorio | diaria | ok |
| `i16_preguntas_objeciones` | Objeciones de compra cubiertas | cro | sí | Comprueba, para cada objeción típica (precio, confianza, tiempo, cancelar, privacidad, para quién), si las páginas de conversión la responden y propone dónde añadirla. | archivos del repositorio | diaria | ok |
| `i17_garantia_visible` | Garantía visible junto al botón | cro | sí | Mira el texto alrededor de cada enlace de pago o alta y comprueba que aparezca «cancela cuando quieras», garantía o gratis; lista los botones sin esa tranquilidad. | archivos del repositorio | diaria | ok |
| `i18_podcasts_invitado` | Podcasts para ser invitado | alianzas | sí | Enlaces de búsqueda listos (Listen Notes y Apple Podcasts) por palabra clave y un mensaje de presentación con 3 temas reales de la web. | archivos del repositorio | diaria | ok |
| `i19_guest_posts` | Artículos de invitado | alianzas | sí | Propone 5 temas de artículo de invitado con el ángulo, la página a la que enlazar y las búsquedas de blogs que aceptan colaboraciones. | archivos del repositorio | diaria | ok |
| `i20_universidades_recursos` | Páginas de recursos donde pedir enlace | alianzas | sí | Elige las páginas propias con más fuentes oficiales y más tablas (las que merece enlazar) y da las búsquedas de páginas de recursos de centros y asociaciones. | archivos del repositorio | diaria | ok |
| `i21_preguntas_quora` | Preguntas de Quora | comunidad | sí | Búsquedas de Quora por palabra clave y borrador de respuesta útil tomado de la página propia que mejor encaja, con aviso de que somos la marca. | archivos del repositorio | diaria | ok |
| `i22_grupos_facebook` | Grupos de Facebook del nicho | comunidad | sí | Búsquedas de grupos de Facebook por palabra clave y lista de comprobación de las normas de autopromoción antes de publicar. | archivos del repositorio | diaria | ok |
| `i23_guia_pdf_gumroad` | Guía PDF para Gumroad | marketplace | sí | Elige una guía real de la web y escribe la ficha de venta (título, bullets, para quién, contenido del PDF con logo); el precio lo decide siempre el dueño. | archivos del repositorio | diaria | ok |
| `i24_curso_mini_udemy` | Mini curso de 10 lecciones | marketplace | sí | Convierte las 10 páginas más completas de un mismo tema en el esquema de un mini curso (lecciones, objetivo y pregunta de repaso) para Udemy u otra plataforma. | archivos del repositorio | diaria | ok |
| `i25_anual_vs_mensual` | Plan anual | precios | sí | Calcula el ahorro de un plan anual con 2 meses gratis a partir del precio mensual ya publicado y escribe el texto; solo propuesta, no toca pagos. | archivos del repositorio | diaria | ok |
| `i26_ancla_de_precio` | Precio ancla | precios | sí | Propone un plan superior (más servicio, no más texto) que haga más clara la oferta del plan central; solo propuesta. | archivos del repositorio | diaria | ok |
| `i27_actualizar_cifras` | Cifras y años desactualizados | contenido |  | Detecta años pasados en títulos, h1, descripciones y frases tipo «en 2024» (sin tocar rangos que llegan al año actual) y propone actualizarlos. | archivos del repositorio | diaria | ok |
| `i28_preguntas_comentarios` | Preguntas de los lectores | contenido | sí | Lee las incidencias públicas del repositorio y los datos del asistente que terminan en pregunta y las convierte en temas de artículo nuevo. | incidencias públicas del repositorio y datos propios | diaria | ok |
| `i29_resumen_en_una_linea` | Resumen de una línea | contenido |  | Para las guías de más de 600 palabras sin resumen inicial, propone la frase de una línea y el bloque HTML listo. | archivos del repositorio | diaria | ok |
| `i30_imagenes_webp` | Imágenes WebP | rendimiento |  | Convierte a WebP (con Pillow, si está) hasta 5 imágenes pesadas al día en propuestas/webp conservando el original y calcula el ahorro. | archivos del repositorio | diaria | ok |
| `i31_carga_perezosa` | Carga perezosa de imágenes | rendimiento |  | Añade en vivo loading="lazy" a las imágenes de cuerpo a partir de la tercera (fuera de scripts y de la cabecera), hasta 60 páginas al día. | archivos del repositorio | diaria | ok |
| `i32_cabeceras_cloudflare` | Cabeceras de seguridad | seguridad |  | Pide la portada y revisa las cabeceras de seguridad (HSTS, nosniff, referrer-policy, CSP, permissions-policy, frame); si faltan, deja la regla de Cloudflare para añadirlas. | web pública | semanal | sin ejecutar |
| `i33_pruebas_formularios` | Prueba de formularios y altas | fiabilidad |  | Busca las direcciones a las que envían los formularios y los servicios de alta (workers, acciones) y comprueba cada día que responden, sin enviar datos. | web pública | diaria | ok |
| `i34_cookies_consentimiento` | Consentimiento de cookies | legal |  | Busca scripts de seguimiento de terceros y comprueba que exista un aviso de consentimiento que los condicione; lista los que cargan sin permiso. | archivos del repositorio | diaria | ok |
| `i35_contraste_colores` | Contraste de colores | diseno |  | Calcula el contraste (WCAG) entre los colores de marca y los pares texto/fondo escritos en el CSS; marca los que bajan de 4,5. | archivos del repositorio | diaria | ok |
| `i36_calidad_borradores` | Calidad de borradores | ia |  | Puntúa cada propuesta escrita por los motores (repeticiones, promesas de resultado, cifras sin fuente en la web) y señala las que no deberían salir sin revisar. | archivos del repositorio | diaria | aviso |
| `i37_motores_sin_uso` | Motores sin consumidores | mejora |  | Busca los resultados de motores (propuestas y datos) cuyo nombre no aparece en el informe, el catálogo, el director ni ningún script, es decir, que nadie lee. | archivos del repositorio | diaria | ok |
| `q01_enlaces_internos_rotos` | Enlaces internos rotos | tecnica |  | Comprueba que cada enlace interno de cada página apunte a un archivo que existe. | archivos del repositorio | diaria | ok |
| `q02_imagenes_alt` | Texto alternativo de imágenes | accesibilidad |  | Rellena en vivo el alt de las imágenes que no lo tienen usando el nombre del archivo o el título de la página. | archivos del repositorio | diaria | ok |
| `q03_meta_descripcion` | Meta descripciones | seo |  | Añade en vivo una meta descripción a las páginas que no tienen y lista las demasiado cortas o largas. | archivos del repositorio | diaria | ok |
| `q04_titulos_duplicados` | Títulos duplicados | seo |  | Encuentra páginas indexables con el mismo título. | archivos del repositorio | diaria | ok |
| `q05_estructura_h1` | Estructura de encabezados | seo |  | Cada página debe tener un solo h1 y no saltarse niveles. | archivos del repositorio | diaria | ok |
| `q06_canonical_hreflang` | Canonical y hreflang | seo |  | Comprueba canonical propio, hreflang recíproco y que las URL usen el dominio de la marca. | archivos del repositorio | diaria | ok |
| `q07_jsonld_validez` | Validez del JSON-LD | seo |  | Lee cada bloque JSON-LD y marca los que no son JSON válido o no tienen @type. | archivos del repositorio | diaria | ok |
| `q08_sitemap_cobertura` | Cobertura del mapa del sitio | seo |  | Compara las páginas indexables con las del sitemap.xml y lista las que faltan (propuesta; el sitemap lo regenera su motor). | archivos del repositorio | diaria | ok |
| `q09_robots_noindex` | Robots y noindex | seo |  | Revisa robots.txt (sitemap declarado, nada bloqueado por error) y páginas con noindex. | archivos del repositorio | diaria | ok |
| `q10_peso_paginas` | Peso de las páginas | rendimiento |  | Mide el tamaño del HTML y detecta CSS/JS incrustados enormes. | archivos del repositorio | diaria | ok |
| `q11_imagenes_pesadas` | Imágenes pesadas | rendimiento |  | Lista las imágenes de más de 300 KB y las que podrían ser WebP. | archivos del repositorio | diaria | ok |
| `q12_bloqueo_render` | Scripts que frenan la carga | rendimiento |  | Cuenta scripts externos sin defer/async dentro del head. | archivos del repositorio | diaria | ok |
| `q13_ancho_completo` | Regla de ancho completo | diseno |  | Busca en los CSS y estilos incrustados límites de ancho (max-width fijo) en contenedores principales; la regla del dueño es ocupar toda la pantalla. | archivos del repositorio | diaria | ok |
| `q14_accesibilidad` | Accesibilidad básica | accesibilidad |  | Comprueba lang, botones sin nombre y campos sin etiqueta. | archivos del repositorio | diaria | ok |
| `q15_legibilidad` | Legibilidad | contenido |  | Longitud media de frase por página; marca las de más de 28 palabras. | archivos del repositorio | diaria | ok |
| `q16_contenido_fresco` | Contenido que envejece | contenido |  | Lista las páginas de contenido sin cambios en más de 180 días para refrescarlas. | archivos del repositorio | diaria | ok |
| `q17_contenido_delgado` | Contenido escaso | contenido |  | Páginas indexables con menos de 250 palabras de texto. | archivos del repositorio | diaria | ok |
| `q18_contenido_duplicado` | Contenido duplicado | contenido |  | Detecta pares de páginas con más del 85 % de frases iguales (huellas de 5 palabras). | archivos del repositorio | diaria | ok |
| `q19_canibalizacion` | Canibalización de palabras clave | seo |  | Páginas distintas que compiten por el mismo h1. | archivos del repositorio | diaria | ok |
| `q20_paridad_bilingue` | Paridad español-inglés | contenido |  | Comprueba que cada página tenga su pareja en el otro idioma (hreflang o carpeta en/). | archivos del repositorio | diaria | ok |
| `q21_correo_marca` | Correo de contacto de la marca | legal |  | Verifica que la web solo muestre el correo propio de la marca y no el personal del dueño. | archivos del repositorio | diaria | ok |
| `q22_legal_avisos` | Páginas legales y avisos | legal |  | Comprueba privacidad, términos/aviso legal, cookies y los avisos propios del sector (no es asesoramiento, no sustituye al médico...). | archivos del repositorio | diaria | ok |
| `q23_secretos_escaneo` | Búsqueda de claves filtradas | seguridad |  | Escanea todo el repositorio público buscando llaves, tokens y claves privadas (nunca imprime el valor). | archivos del repositorio | diaria | ok |
| `q24_workflows_salud` | Salud de las automatizaciones | fiabilidad |  | Mira las últimas ejecuciones de GitHub Actions y cuenta los fallos por automatización. | API de GitHub Actions | diaria | ok |
| `q25_cron_deriva` | Horarios que no se cumplen | fiabilidad |  | Compara las automatizaciones programadas con su última ejecución para ver cuáles no arrancan a su hora. | API de GitHub Actions | diaria | ok |
| `q26_minutos_actions` | Minutos de ejecución al día | coste |  | Suma la duración de las ejecuciones de las últimas 24 h (repositorio público: gratis, pero se vigila). | API de GitHub Actions | diaria | ok |
| `q27_tamano_repo` | Tamaño del repositorio | coste |  | Detecta los archivos más grandes y el tamaño total para no acercarse a los límites de GitHub Pages (1 GB). | archivos del repositorio | diaria | ok |
| `q28_terceros` | Scripts y recursos de terceros | seguridad |  | Lista los dominios externos que cargan scripts o estilos (privacidad y velocidad). | archivos del repositorio | diaria | ok |
| `q29_contenido_mixto` | Recursos http inseguros | seguridad |  | Busca src/href con http:// (contenido mixto) en las páginas. | archivos del repositorio | diaria | ok |
| `q30_sitio_vivo` | Sitio en vivo y certificado | fiabilidad |  | Comprueba que la portada responda, el tiempo de carga y los días que quedan del certificado HTTPS. | web pública | diaria | ok |
| `q31_json_validez` | Archivos de datos válidos | fiabilidad |  | Abre todos los JSON de data/ y lista los que no se pueden leer. | archivos del repositorio | diaria | ok |
| `q32_pwa_manifest` | App instalable (manifest) | tecnica |  | Comprueba que el manifest y los iconos existan y estén enlazados. | archivos del repositorio | diaria | ok |
| `q33_widgets_presentes` | Asistente y analítica en cada página | comunidad |  | Comprueba que las páginas principales carguen el asistente virtual y la analítica propia. | archivos del repositorio | diaria | ok |
| `q34_enlaces_externos` | Enlaces externos rotos | fiabilidad |  | Comprueba con internet 30 enlaces externos cada día, en rotación, con espera entre peticiones. | web pública (30 por día en rotación) | diaria | ok |
| `q35_velocidad_pagespeed` | Velocidad medida por Google | rendimiento |  | Pide a PageSpeed Insights la nota móvil de la portada y de una página rotativa. | API gratuita PageSpeed | semanal | sin ejecutar |
| `q36_cadena_ia` | Cadena de IA gratuita | ia |  | Comprueba qué llaves de IA gratuitas existen (sin mostrarlas) para que los borradores no se queden sin respaldo. | archivos del repositorio | diaria | ok |
| `q37_ortografia_basica` | Ortografía básica | contenido |  | Palabras repetidas seguidas, dobles espacios y espacio antes de signos en los textos. | archivos del repositorio | diaria | ok |
| `q38_actividad_git` | Actividad del repositorio | fiabilidad |  | Resume los commits de las últimas 24 h por autor/automatización. | archivos del repositorio | diaria | ok |
| `q39_integridad_indexnow` | Clave de búsqueda IndexNow | seo |  | Comprueba que la clave de IndexNow esté publicada en la raíz para que Bing acepte los avisos. | archivos del repositorio | diaria | ok |
| `q40_ping_indexnow` | Aviso de páginas nuevas a Bing | seo | sí | Avisa a IndexNow de las páginas cambiadas en las últimas 48 h (solo avisa; no cambia nada). | IndexNow (gratis) | diaria | ok |
| `r01_cta_texto_flojo` | Texto de los botones de conversión | cro | sí | Lista los botones y enlaces de alta o pago con texto flojo («aquí», «enviar», «más info») y propone un texto con verbo y beneficio. | archivos del repositorio | diaria | ok |
| `r02_enlace_premium_integridad` | Integridad del enlace de pago | cro | sí | Comprueba que todos los enlaces de pago de la web (HTML y JavaScript) sean el mismo que el de la configuración, con https y sin enlaces de prueba. No llama a Stripe. | archivos del repositorio | diaria | ok |
| `r03_exit_intent_propuesta` | Oferta de salida (exit intent) | cro | sí | Escribe, listo para pegar, un aviso de salida bilingüe que ofrece el imán gratis de la propia marca, una vez por sesión, sin cookies; solo propuesta. | archivos del repositorio | diaria | ok |
| `r04_siguiente_paso_misma_marca` | Siguiente paso dentro de la marca | cro | sí | Para las 12 páginas más largas prepara el bloque «siguiente paso»: dos guías relacionadas de la propia web y el paso hacia Premium con lo que incluye de verdad. | archivos del repositorio | diaria | ok |
| `r05_captura_correo_ausente` | Páginas sin captura de correo | email | sí | Lista las páginas largas que no tienen formulario, enlace de suscripción ni invitación a dejar el correo, ordenadas por longitud. | archivos del repositorio | diaria | ok |
| `r06_paginas_dinero_enlaces` | Páginas de conversión con pocos enlaces entrantes | seo | sí | Encuentra las páginas que llevan a la conversión pero reciben pocos enlaces internos y sugiere desde qué páginas parecidas enlazarlas. | archivos del repositorio | diaria | ok |
| `r07_cta_medibles` | Botones que se pueden medir | cro | sí | Cuenta los enlaces de conversión sin marca de medición (data-cta o utm_content) y propone la convención de nombres para saber qué botón vende. | archivos del repositorio | diaria | ok |
| `r08_verificacion_buscadores` | Verificación en buscadores y redes | seo | sí | Comprueba que existan las verificaciones de Google, Bing, Pinterest y Meta (archivos y etiquetas) y lista las que faltan para que el dueño las pegue. | archivos del repositorio | diaria | ok |
| `r09_feed_rss_sindicacion` | Feed RSS para sindicar contenido | seo | sí | Comprueba que el feed RSS/Atom sea válido, enlace a páginas que existen, tenga fechas recientes y esté anunciado en la portada; si es así sirve para Feedly, Flipboard o Medium. | archivos del repositorio | diaria | ok |
| `r10_pinterest_rich_pins` | Pines enriquecidos de Pinterest | social | sí | Añade en vivo og:site_name a las páginas con og:title que no lo tienen (requisito de los Rich Pins de Pinterest) y lista las que no tienen imagen og. | archivos del repositorio | diaria | ok |
| `r11_twitter_card_vivo` | Tarjetas de X y Threads | social | sí | Añade en vivo twitter:card, twitter:title, twitter:description y twitter:image a partir de los datos og de cada página que no los tiene. | archivos del repositorio | diaria | ok |
| `r12_redirecciones_vivas` | Redirecciones http, www y https | fiabilidad |  | Comprueba que http y www lleven a la dirección principal con una redirección permanente y sin cadenas largas. | web pública | semanal | sin ejecutar |
| `r13_correo_dns_spf_dmarc` | Entrega de correo (SPF, DKIM, DMARC) | email | sí | Consulta el DNS del dominio y comprueba SPF, DMARC y la firma DKIM de Brevo, para que los correos de captación lleguen a la bandeja principal. | DNS público (Cloudflare DoH) | semanal | sin ejecutar |
| `r14_dominio_caducidad` | Caducidad del dominio | fiabilidad |  | Consulta el registro público (RDAP) y calcula los días que faltan para que caduque el dominio; avisa al dueño por debajo de 90. | RDAP público | semanal | sin ejecutar |
| `r15_llms_txt_geo` | Visibilidad en respuestas de IA (llms.txt) | seo | sí | Genera el archivo llms.txt con la descripción de la marca y sus 20 páginas clave, y revisa que robots.txt no bloquee a los rastreadores de asistentes de IA. | archivos del repositorio | diaria | ok |
| `r16_redes_enlazadas` | Perfiles sociales enlazados en la web | social | sí | Comprueba qué perfiles sociales están en la configuración y cuáles se enlazan realmente desde las páginas; lista los que faltan por crear o por enlazar. | archivos del repositorio | diaria | ok |
| `r17_sameas_organizacion` | Datos de organización (sameAs) | seo | sí | Revisa si la portada declara Organization con logo y sameAs y deja el JSON-LD completo, con solo los perfiles reales de la configuración. | archivos del repositorio | diaria | ok |
| `r18_eeat_senales` | Señales de confianza del contenido (E-E-A-T) | contenido | sí | Puntúa cada guía por fecha visible o en datos estructurados, autor u organización, fuentes oficiales enlazadas y enlace al aviso legal; lista las más débiles. | archivos del repositorio | diaria | ok |
| `r19_resenas_listas` | Reseñas reales y datos estructurados | cro | sí | Detecta valoraciones (AggregateRating/Review) publicadas sin reseñas visibles que las respalden y prepara el correo para pedir opiniones reales y el JSON-LD para usar solo con ellas. | archivos del repositorio | diaria | ok |
| `r20_cls_imagenes_sin_tamano` | Imágenes sin ancho y alto | rendimiento |  | Lee el tamaño real de cada imagen local sin ancho/alto y propone los valores exactos para evitar saltos de diseño (CLS). | archivos del repositorio | diaria | ok |
| `r21_fuentes_display_swap` | Carga de tipografías | rendimiento |  | Revisa las tipografías de Google y los @font-face: sin display=swap el texto queda invisible mientras cargan. | archivos del repositorio | diaria | ok |
| `r22_precarga_lcp` | Precarga de la imagen principal | rendimiento | sí | Elige la primera imagen del cuerpo de cada página principal y propone la etiqueta de precarga para que la página parezca lista antes. | archivos del repositorio | diaria | ok |
| `r23_404_util` | Página 404 que retiene visitas | cro | sí | Comprueba que 404.html tenga noindex, enlace a la portada y al menú principal para no perder a quien llega a un enlace roto. | archivos del repositorio | diaria | ok |
| `r24_noopener_vivo` | Enlaces externos seguros (noopener) | seguridad |  | Añade en vivo rel="noopener" a los enlaces target=_blank que no lo tienen (evita que la página abierta controle la nuestra). | archivos del repositorio | diaria | ok |
| `r25_enlaces_afiliados_rel` | Enlaces de afiliado bien marcados | legal | sí | Detecta enlaces salientes con parámetros de afiliado (ref, aff, tag, partner) sin rel="sponsored" y comprueba que haya aviso de afiliación. | archivos del repositorio | diaria | ok |
| `r26_sitemap_urls_sobran` | URLs de más en el mapa del sitio | seo |  | Revisa que cada URL del sitemap exista, no tenga noindex y su canonical sea ella misma; las que no, hacen perder confianza a Google. | archivos del repositorio | diaria | ok |
| `r27_alt_calidad` | Calidad del texto alternativo | accesibilidad |  | No basta con tener alt: revisa los que son nombres de archivo, la palabra «imagen», repetidos o de más de 125 caracteres. | archivos del repositorio | diaria | ok |
| `r29_x_default` | Hreflang x-default | seo |  | Comprueba que las páginas con hreflang incluyan x-default, la versión para quien no coincide con ningún idioma. | archivos del repositorio | diaria | ok |
| `r30_slugs_url` | Calidad de las direcciones (slugs) | seo |  | Revisa direcciones largas, con mayúsculas, guiones bajos, fechas o números sueltos que restan claridad y clics. | archivos del repositorio | diaria | ok |
| `r32_descripciones_accion` | Descripciones que invitan al clic | seo | sí | Puntúa las meta descripciones por beneficio y llamada a la acción (gratis, guía, paso a paso, descarga...) y propone cierres para las más frías. | archivos del repositorio | diaria | ok |
| `v01_brecha_palabras` | Brecha de palabras clave | seo | sí | Cruza las palabras clave de la marca con títulos, h1, h2 y URLs de la web y lista las que no tienen página propia. | archivos del repositorio | diaria | ok |
| `v02_landings_borrador` | Borradores de páginas de búsqueda | seo | sí | Escribe, listo para subir, el borrador HTML de las 3 páginas nuevas más rentables de la brecha de palabras (rotando cada día). | archivos del repositorio | diaria | ok |
| `v03_faq_schema` | FAQ con datos estructurados | seo | sí | Añade JSON-LD FAQPage a las páginas que ya muestran preguntas (details/summary) y aún no lo tienen. Cambio en vivo y seguro. | archivos del repositorio | diaria | ok |
| `v04_titulos_ctr` | Títulos que atraen clics | seo | sí | Detecta títulos largos, cortos o sin marca y propone una reescritura con h1 + marca. | archivos del repositorio | diaria | ok |
| `v05_enlaces_sugeridos` | Enlaces internos sugeridos | seo | sí | Propone enlaces entre páginas que hablan de lo mismo y hoy no se enlazan. | archivos del repositorio | diaria | ok |
| `v06_pinterest_pines` | Calendario de Pinterest | social | sí | Plan de 14 días de pines (título, descripción, tablero, enlace con UTM) con la imagen real de la página. | archivos del repositorio | diaria | ok |
| `v07_tiktok_guiones` | Guiones de TikTok/Shorts | social | sí | 7 guiones de 20-30 s con gancho de 3 segundos, 3 puntos de la propia página y llamada a la acción. | archivos del repositorio | diaria | ok |
| `v08_instagram_calendario` | Calendario de Instagram | social | sí | 7 publicaciones con texto, hashtags y esquema de carrusel sacados de páginas reales. | archivos del repositorio | diaria | ok |
| `v09_youtube_titulos` | Títulos y descripciones de YouTube | social | sí | Títulos (<60), descripciones y capítulos a partir de las secciones h2 de las mejores páginas. | archivos del repositorio | diaria | ok |
| `v10_email_bienvenida` | Secuencia de bienvenida por correo | email | sí | Borrador de 5 correos de bienvenida para Brevo con las páginas reales de la web (solo borrador, nunca se envía). | archivos del repositorio | diaria | ok |
| `v11_email_reactivacion` | Reactivación y recuperación de altas | email | sí | Borrador de flujo de reactivación (30/60/90 días sin abrir) y de recuperación de quien empezó el alta y no terminó. | archivos del repositorio | diaria | ok |
| `v12_newsletter_semana` | Boletín semanal | email | sí | Boletín de la semana con las páginas más nuevas o actualizadas de la web. | archivos del repositorio | diaria | ok |
| `v13_lead_magnets` | Imanes de suscriptores | email | sí | Ideas de regalo gratuito (lista de comprobación, plantilla, mini-guía) a partir de los temas con más páginas. | archivos del repositorio | diaria | ok |
| `v14_cta_auditoria` | Auditoría de llamadas a la acción | cro | sí | Lista las páginas con contenido que no enlazan a ninguna página de conversión y propone dónde colocar el botón. | archivos del repositorio | diaria | ok |
| `v15_embudo_mapa` | Mapa del embudo | cro | sí | Calcula cuántos clics hay desde cada página hasta la conversión y señala las que están a más de 3. | archivos del repositorio | diaria | ok |
| `v16_cro_movil` | Conversión en móvil | cro | sí | Comprueba viewport, imágenes sin tamaño, texto sin respiración y si la llamada a la acción aparece en el primer pantallazo. | archivos del repositorio | diaria | ok |
| `v17_afiliados_alianzas` | Alianzas y afiliados | alianzas | sí | Busca categorías de socios y redacta la búsqueda y el mensaje de contacto (sin inventar empresas). | archivos del repositorio | diaria | ok |
| `v18_foros_respuestas` | Respuestas útiles para foros | comunidad | sí | Borradores de respuestas útiles (con aviso de afiliación) a preguntas frecuentes de Reddit/Quora, tomadas de las dudas de la propia web. | archivos del repositorio | diaria | ok |
| `v19_marketplace_borradores` | Fichas para tiendas externas | marketplace | sí | Fichas listas para Gumroad, Hotmart, KDP, Udemy, Etsy... a partir del contenido real de la web. | archivos del repositorio | diaria | ok |
| `v20_backlinks_directorios` | Directorios y enlaces entrantes | alianzas | sí | Lista de comprobación de directorios y comunidades gratuitas donde dar de alta la web, con seguimiento de lo ya hecho. | archivos del repositorio | diaria | ok |
| `v21_notas_prensa` | Notas de prensa | alianzas | sí | Nota de prensa y mensaje a periodistas/bloggers a partir del contenido más nuevo. | archivos del repositorio | diaria | ok |
| `v22_precios_propuesta` | Propuesta de planes y precios | precios | sí | Revisa los planes de negocio.json y propone estructura de precios (solo propuesta: nunca toca precios ni pagos). | archivos del repositorio | diaria | ok |
| `v23_prueba_social` | Prueba social real | cro | sí | Localiza páginas clave sin testimonios ni cifras reales y prepara la forma de pedir opiniones (no inventa reseñas). | archivos del repositorio | diaria | ok |
| `v24_utm_enlaces` | Hoja de enlaces con UTM | social | sí | Genera la hoja de enlaces con UTM por canal para las 20 páginas principales, para saber qué red vende. | archivos del repositorio | diaria | ok |
| `v25_clusters_contenido` | Grupos de contenido | seo | sí | Agrupa páginas por tema, elige la página eje y detecta páginas huérfanas sin enlaces entrantes. | archivos del repositorio | diaria | ok |
| `v26_calendario_estacional` | Calendario estacional | social | sí | Próximos 60 días de fechas que mueven búsquedas en este nicho, con idea de contenido y de campaña. | archivos del repositorio | diaria | ok |
| `v27_comparativas` | Páginas «X frente a Y» | seo | sí | Propone páginas de comparación y alternativas (búsquedas de compra) con esquema listo para redactar. | archivos del repositorio | diaria | ok |
| `v28_preguntas_gente` | Preguntas de la gente | seo | sí | Genera las preguntas típicas (precio, mejor opción, errores, paso a paso) por palabra clave y marca cuáles ya responde alguna página. | archivos del repositorio | diaria | ok |
| `v29_b2b_alianzas` | Ventas a empresas e instituciones | alianzas | sí | Borradores de mensaje a empresas/instituciones que podrían usar o recomendar la web (solo borradores). | archivos del repositorio | diaria | ok |
| `v30_referidos` | Programa de recomendación | email | sí | Diseño del programa «trae a un amigo» con texto del correo y reglas, sin tocar pagos. | archivos del repositorio | diaria | ok |
| `v31_metricas_ventas` | Métricas de ventas y altas | cro | sí | Lee los datos de suscriptores y analítica del propio repo y calcula la tendencia de altas. | archivos del repositorio | diaria | ok |
| `v32_og_social` | Vista previa al compartir | seo | sí | Añade en vivo og:title, og:description y og:url a las páginas que no los tienen, para que se vean bien al compartirlas. | archivos del repositorio | diaria | ok |
| `v33_imagenes_discover` | Imágenes grandes para Discover | seo | sí | Comprueba que la imagen og de cada página sea de al menos 1200 px (requisito de Google Discover y buenas vistas previas). | archivos del repositorio | diaria | ok |
| `v34_schema_oportunidades` | Oportunidades de datos estructurados | seo | sí | Detecta qué tipo de dato estructurado encaja en cada página (Article, HowTo, Recipe, Course, Breadcrumb) y falta. | archivos del repositorio | diaria | ok |
| `v35_fragmento_destacado` | Respuestas para el fragmento destacado | seo | sí | Revisa que tras cada pregunta (h2/h3) haya una respuesta directa de 40-60 palabras, el formato que Google destaca. | archivos del repositorio | diaria | ok |
| `v36_intencion_cobertura` | Cobertura de intención de búsqueda | seo | sí | Clasifica las páginas en aprender, comparar y comprar y propone las etapas que faltan. | archivos del repositorio | diaria | ok |
| `x01_aprendizaje` | Aprendizaje: utilidad de cada motor | mejora |  | Puntúa de 0 a 100 la utilidad de cada motor en sus últimas 30 ejecuciones (fiabilidad, aporte y novedad) y deja el ranking. | archivos del repositorio | diaria | ok |
| `x02_evolucion` | Evolución: propuestas de reemplazo y huecos | mejora |  | Propone sustituir el 10 % de motores menos útiles y crear motores nuevos para las áreas con huecos. Solo propone: nunca borra ni apaga nada. | archivos del repositorio | diaria | ok |
| `x03_informe_director` | Informe diario al director | mejora |  | Compone INFORME_AL_DIRECTOR.md: ventas, cinco acciones principales, qué necesita al dueño y estado de los motores. | archivos del repositorio | diaria | ok |

Reglas: los motores solo actúan dentro de este negocio; los cambios en vivo se limitan a arreglos seguros de la web (alt, meta, FAQ, vista previa); precios, pagos, Stripe, descuentos, correos a clientes y publicaciones públicas son siempre propuesta o pasan por el aviso de Telegram «🚫 No publicar».

— Equipo Aula, Study Analytic (reporta a ALTAIR)
<!-- motores80:fin -->
