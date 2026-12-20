/* Study Analytic · Smart Prep Hub — web estática (ES/EN) */
(function () {
"use strict";
const $ = (s, el) => (el || document).querySelector(s);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const norm = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
};
let PAIS = store.get("ea_pais", /-US$/i.test(navigator.language || "") ? "US" : "");
let L = store.get("ea_lang", (navigator.language || "es").slice(0, 2) === "en" ? "en" : "es");
const D = { config: {}, catalogo: { categorias: [], examenes: [], carreras: [], cursos: [] }, status: null, publicacion: null, frecuencias: { examenes: {} }, proximas: { fechas: [] }, enlaces: {} };

/* ------------------------------------------------------------ textos */
const T = {
 es: {m_inicio:"Inicio",m_examenes:"Exámenes",m_estadisticas:"Temas top",m_calendario:"Calendario",m_carreras:"Carreras",m_cursos:"Cursos",m_curriculum:"Currículum rápido",m_planes:"Planes",m_espacio:"Mi espacio",m_guias:"Guías",m_resumenes:"Resúmenes",m_resumen:"Resumen de examen",m_simulacro:"Simulacro",m_practica:"Practicar",pr_t:"Practica con preguntas oficiales",pr_sub:"Preguntas reales de exámenes oficiales, ordenadas por probabilidad. Elige una respuesta y te decimos al momento la oficial.",pr_bien:"¡Correcto!",pr_mal:"No es esa. La respuesta oficial es la",pr_sig:"Siguiente pregunta",pr_fin:"Has hecho las preguntas gratis",pr_fin_sub:"Con Premium practicas todas las preguntas de esta prueba y descargas el simulacro completo.",pr_aciertos:"aciertos",pr_btn:"Practicar gratis",pr_rep:"Empezar de nuevo",rs_prob:"Lo que más probabilidad tiene de salir",rs_prob_sub:"Calculado con los exámenes oficiales: si un concepto salió en 7 de 10 años, tiene un 70 % de probabilidad según el histórico.",rs_salio:"salió en",rs_de:"de",rs_anios:"exámenes",rs_rep:"Preguntas que se repiten (con respuesta oficial)",rs_rep_sub:"Preguntas que han caído casi iguales en varios años distintos.",rs_resp:"Respuesta oficial",rs_desc:"Descargas Premium",rs_sim:"Simulacro con las preguntas más probables",rs_sim_sub:"Preguntas reales ordenadas por probabilidad, con plantilla de respuestas. Imprímelo o guárdalo en PDF.",rs_ofi:"Exámenes oficiales de años anteriores",rs_ofi_resp:"plantilla",rs_datos:"Datos que dan puntos",rs_neg:"preguntas en negativo",rs_media:"preguntas de media por examen",rs_peso:"de las preguntas",rs_imprimir:"Imprimir / Guardar en PDF",rs_solucion:"Plantilla de respuestas",rs_ver_todo:"Ver todo con Premium",rs_con_resumen:"Con resumen",rs_t:"Resúmenes de exámenes",rs_sub:"Analizamos todos los exámenes oficiales de años anteriores: qué cae, con qué porcentaje y qué tienes que saber para sacar un 10.",rs_conv:"exámenes analizados",rs_estr:"Cómo es el examen",rs_temas:"Temas que más caen",rs_pct:"aparece en el",rs_dexam:"de los exámenes",rs_preg:"preguntas",rs_ult:"última vez",rs_claves:"Todo lo que debes saber",rs_trampas:"Trampas y errores típicos",rs_tecnica:"Técnica para sacar un 10",rs_plan:"Plan de estudio de 30 días",rs_dif:"Dificultad",rs_prev:"Previsibilidad",rs_fg:"Fase general (obligatoria)",rs_fe:"Fase específica (eliges según tu grado)",rs_elegir:"¿Qué asignaturas elijo?",rs_elegir_sub:"Elige la rama del grado que quieres estudiar y te recomendamos las asignaturas más previsibles y con más opciones de nota alta.",rs_rama:"Rama del grado",rs_reco:"Recomendadas para ti",rs_prem:"Contenido Premium",rs_prem_sub:"Desbloquea el resumen completo, la técnica de examen y el plan de 30 días de todas las asignaturas.",rs_fuente:"Fuente: exámenes oficiales",rs_aviso:"Elaborado a partir de los exámenes oficiales publicados. Confirma siempre el temario vigente en la web oficial.",m_acceso:"Acceso universidad",m_ciudadania:"Ciudadanía",m_mas:"Más ▾",ac_t:"Pruebas de acceso a la universidad",ac_sub:"Todas las pruebas de acceso ordenadas por país, tipo e institución, con su inscripción, convocatoria y exámenes anteriores oficiales.",ci_t:"Exámenes de ciudadanía y nacionalidad",ci_sub:"Pruebas oficiales para obtener la nacionalidad en cada país, con su web oficial, inscripción y material de estudio.",conv_of:"Convocatoria oficial",idi_t:"Todo sobre idiomas en nuestra web especializada",idi_sub:"Cursos, exámenes oficiales y práctica de 15 idiomas en un solo sitio.",idi_btn:"Ir a la web de idiomas",otros:"Otros",m_convocatorias:"Convocatorias",cv2_t:"Convocatorias oficiales",cv2_sub:"Oposiciones y concursos publicados en el Boletín Oficial del Estado, actualizados cada día de forma automática.",cv2_buscar:"Buscar en convocatorias: enfermería, policía, profesor…",cv2_solo:"Solo las de exámenes de nuestra web",cv2_ver:"Ver en el BOE",cv2_ult:"Últimas convocatorias oficiales",cv2_vacio:"El motor descarga las convocatorias del BOE cada día. Aparecerán aquí en la próxima actualización.",tp_estatal:"Estado",tp_autonomica:"Comunidades",tp_local:"Ayuntamientos",tp_universidades:"Universidades",mas_enl:"Más enlaces oficiales",te_inscripcion:"✍ Inscripción y solicitudes",te_temario:"📚 Temario, bases y contenido",te_anteriores:"📝 Exámenes anteriores y práctica",te_fechas:"🗓 Fechas y plazos",te_requisitos:"✅ Requisitos",te_resultados:"🏁 Resultados y listados",te_preparacion:"🎯 Guías de preparación",crec_enl:"enlaces oficiales descubiertos",crec_conv:"convocatorias del BOE",m_universidades:"Universidades",insc:"Inscripción oficial",info:"Información oficial",practica:"Exámenes anteriores y práctica",links_t:"Enlaces oficiales",uni_t:"Universidades y acceso",uni_sub:"Cómo entrar en la universidad en España y en EE. UU.: pruebas, preinscripción, becas y universidades.",uni_portal:"Preinscripción y admisión",uni_buscador:"Buscadores oficiales de grados",uni_ayudas:"Becas y ayudas",uni_univ:"Universidades",uni_ex:"Pruebas de acceso",pais_todos:"🌍 Ambos",area_t:"Área",gu_t:"Guías de estudio",gu_sub:"Una guía nueva cada día: exámenes, carreras y cursos con certificado.",gu_leer:"Leer guía",pag_full:"Página completa",mant_t:"Mantenimiento automático",mant_rep:"Reparaciones automáticas recientes",mant_ok:"Sin reparaciones necesarias: todo funciona.",crec_t:"Crecimiento diario",crec_pag:"páginas en Google",crec_gu:"guías publicadas",crec_cal:"calidad media",mej_t:"Próximas mejoras (por prioridad)",ultima:"Última revisión",
  explorar:"Explorar",cuenta:"Tu cuenta",privacidad:"Privacidad",terminos:"Términos de uso",cookies:"Cookies",aviso:"Aviso legal",asistente:"Asistente",bot_sub:"Exámenes, carreras y cursos al momento",
  pie:"Plataforma de análisis de exámenes oficiales de España y EE. UU. Datos de fuentes oficiales; cuando un dato no está verificado, lo indicamos.",
  hero_k:"Resúmenes de exámenes oficiales con estadísticas · España y EE. UU.",hero_t:"Aprueba sabiendo <em>qué va a caer</em>.",
  hero_p:"Analizamos los exámenes oficiales de años anteriores (MIR, EIR, PIR, oposiciones, selectividad, SAT, USMLE…) y te decimos qué temas caen más, con qué porcentaje y qué preguntas se repiten. Empieza gratis; Premium por 5 €/mes con simulacros y respuestas oficiales.",hero_p_us:"Analizamos los exámenes oficiales de EE. UU. (USMLE, SAT, ACT, LSAT, AP, GRE, examen de ciudadanía…) y te decimos qué temas caen más, con qué porcentaje y qué preguntas se repiten. Empieza gratis; Premium por 5 €/mes con simulacros y respuestas oficiales.",hero_cta1:"Ver el resumen gratis de mi examen",hero_cta2:"Premium · 5 €/mes",hero_n1:"pruebas analizadas",hero_n2:"exámenes oficiales analizados",hero_n4:"exámenes en el catálogo",hero_n3:"preguntas clasificadas",hero_conf:"Datos sacados solo de exámenes oficiales publicados · Cancela cuando quieras · Pago seguro con Stripe",
  buscar:"Busca un examen, carrera o curso: MIR, psicología, policía, TOEFL…",ir:"Buscar",
  k_ex:"exámenes oficiales",k_car:"carreras con ruta",k_cur:"cursos enlazados",k_free:"cursos gratis",
  hoy:"Hoy en Study Analytic",ex_dia:"Examen del día",cu_dia:"Curso del día",ca_dia:"Carrera del día",
  cats:"Categorías",cats_sub:"Todo separado por áreas. Elige la tuya.",pais_es:"España",pais_us:"EE. UU.",ambos:"Ambos",
  como:"Cómo funciona",como_sub:"Un motor que trabaja cada día para ti.",
  paso1:"<b>Elige tu objetivo</b>: examen, carrera o curso.",paso2:"<b>Mira lo que más se pregunta</b>: el motor ordena los temas por frecuencia real en convocatorias oficiales.",
  paso3:"<b>Apúntalo en Mi espacio</b>: fechas, notas y favoritos en tu perfil.",paso4:"<b>Recibe avisos</b>: plazos y novedades por Telegram con Premium.",
  ver:"Ver",ver_todos:"Ver todos",oficial:"Web oficial",org:"Organismo",nivel:"Requisito",periodo:"Cuándo",formato:"Formato",
  filtros:"Filtros",pais:"País",categoria:"Categoría",todas:"Todas",texto:"Texto",resultados:"resultados",
  fav_add:"Guardar en favoritos",mis_add:"Añadir a mis exámenes",anadido:"Añadido a Mi espacio",
  enlace_ok:"Enlace oficial comprobado",enlace_ko:"Enlace oficial sin respuesta en la última revisión",
  top_t:"Temas más preguntados",top_sub:"Ranking por frecuencia en convocatorias oficiales. La columna «acumulado» marca el 20 % de temas que concentra el 80 % de las preguntas.",
  tema:"Tema",preg:"Preguntas",pct:"% total",rec:"% últimos 3 años",tend:"Tendencia",acum:"Acumulado",sube:"↑ sube",baja:"↓ baja",estable:"→ estable",
  pareto:"Con estos temas cubres el 80 % del examen",
  top_vacio:"El motor estadístico está listo. En cuanto se carguen los cuadernillos oficiales de este examen, aquí aparecerá el ranking de temas.",
  est_t:"Temas top por examen",est_sub:"Estadística sobre preguntas reales de convocatorias oficiales. Enfoque Pareto: estudia primero lo que más cae.",
  est_vacio:"El motor estadístico está en marcha y se alimenta solo de cuadernillos oficiales. Los primeros rankings se publican aquí en cuanto se carguen; mientras, tienes requisitos, fechas y enlaces oficiales de cada examen.",
  cal_t:"Calendario de exámenes",cal_sub:"Fechas oficiales confirmadas y periodos habituales según convocatorias anteriores.",
  cal_conf:"Fechas oficiales confirmadas",cal_hab:"Periodo habitual (según años anteriores; confirma siempre en la web oficial)",
  cal_mis:"Tus fechas",dias:"días",hoy_d:"hoy",
  car_t:"Carreras y cómo llegar",car_sub:"El camino paso a paso en España y EE. UU., con los exámenes que necesitas.",ex_rel:"Exámenes relacionados",
  cur_t:"Cursos para tu currículum",cur_sub:"Gratis y de pago, con certificado. Enlaces a las plataformas oficiales.",gratis:"Gratis",pago:"De pago",mixto:"Gratis + certificado de pago",cert:"Con certificado",area:"Área",
  cv_t:"Llena tu currículum rápido",cv_sub:"Rutas listas por objetivo: cursos con certificado que puedes empezar hoy y exámenes que más valoran las empresas.",
  cv_cursos:"Cursos recomendados",cv_ex:"Exámenes y certificados",
  pl_t:"Planes",pl_sub:"Empieza gratis. Pasa a Premium cuando quieras ir más rápido.",
  pl_free:"Gratis",pl_free_l:["Resúmenes de cada prueba: temas que más caen y su %","Los 8 conceptos con más probabilidad y 3 preguntas repetidas por examen","Catálogo de exámenes de España y EE. UU. con fechas e inscripción","Mi espacio: favoritos, mis exámenes, fechas y notas","Asistente 24 h en español e inglés"],
  pl_prem:"Premium",pl_prem_l:["Todo lo del plan Gratis","Lista completa de conceptos con su probabilidad de salir","Todas las preguntas repetidas con su respuesta oficial","Simulacro en PDF con las preguntas más probables","Exámenes oficiales de años anteriores para descargar","Técnica de examen y plan de estudio de 30 días","Avisos personales por Telegram (muy pronto)"],
  pl_cen:"Academias y centros",pl_cen_l:["Presencia destacada en tu categoría","Enlace a tus cursos","Estadísticas de interés"],
  pl_btn_free:"Crear mi espacio gratis",pl_btn_prem:"Quiero Premium",pl_btn_cen:"Contactar",mes:"/mes",
  prem_ok:"¡Ya eres Premium! Gracias por confiar en Study Analytic. Ya puedes ver los resúmenes completos, los simulacros y los exámenes oficiales.",prem_m:"¡Gracias! Te avisamos en cuanto Premium esté disponible para tu cuenta.",prem_mail:"Escribir al equipo",
  es_t:"Mi espacio",es_new:"Crea tu perfil",es_new_p:"Tu espacio personal: favoritos, tus exámenes con fechas y notas, y tus apuntes.",
  nombre:"Nombre",email:"Correo",objetivo:"Objetivo principal",idioma:"Idioma",crear:"Crear mi espacio",
  t_resumen:"Resumen",t_favs:"Favoritos",t_mis:"Mis exámenes",t_notas:"Mis notas",t_ajustes:"Ajustes",t_panel:"Panel de control",
  hola:"Hola",plan:"Plan",favs_vacio:"Aún no tienes favoritos. Pulsa ☆ en cualquier examen, carrera o curso.",
  mis_vacio:"Añade tus exámenes para seguir fechas, estado y notas.",examen:"Examen",fecha:"Fecha",estado:"Estado",nota:"Nota",
  e_ins:"Inscrito",e_pre:"Preparando",e_hecho:"Presentado",e_apr:"Aprobado",e_sus:"Suspendido",guardar:"Guardar",borrar:"Borrar",
  notas_ph:"Escribe aquí tus apuntes, temas pendientes, recordatorios…",guardado:"Guardado",
  perfiles:"Perfiles en este dispositivo",cambiar:"Cambiar",nuevo:"Nuevo perfil",borrar_perfil:"Borrar este perfil",
  pan_t:"Panel de control del propietario",pan_sub:"Estado de los motores automáticos, contenido y publicaciones. Se actualiza solo cada día.",
  motores:"Motores",activos:"activos",contenido:"Contenido",avisos:"Avisos del revisor",sin_avisos:"Todo correcto. Sin avisos.",
  pubs:"Últimas publicaciones automáticas",redes_t:"Canales",conectado:"Conectado",pendiente:"Pendiente de conectar",act:"Actualizado",
  bot_hola:"¡Hola! Soy el asistente de Study Analytic y te acompaño en tu preparación. Dime qué examen preparas (USMLE, ciudadanía americana, SAT, MIR, oposiciones…) y te digo qué temas salen más y por dónde empezar.",
  bot_nada:"No he encontrado eso exactamente. Prueba con el nombre del examen, la carrera o el tema (por ejemplo: «PIR», «enfermería EE. UU.», «cursos gratis de psicología»).",
  bot_plan:"Plan Gratis: resúmenes con los temas que más caen y su %. Premium (5 €/mes): lista completa de probabilidades, preguntas repetidas con respuesta oficial, simulacro en PDF y exámenes oficiales para descargar. Se cancela cuando quieras.",
  bot_mis:"En Mi espacio puedes añadir tus exámenes con fecha, estado y nota, guardar favoritos y escribir apuntes.",
  bot_enc:"Esto es lo que he encontrado:",ir_a:"Abrir",
  bot_rapido:["¿Qué incluye Premium?","¿Cómo se calcula el %?","Cancelar mi suscripción","Hablar con una persona"],
  bot_calc:"Leemos los exámenes oficiales de cada año, clasificamos cada pregunta por tema y contamos en cuántos exámenes sale cada tema o concepto. Si salió en 7 de 10 años, te mostramos 70 %. Es un dato del pasado, no una garantía.",
  bot_cancel:"Puedes cancelar Premium cuando quieras desde el enlace del recibo de Stripe que te llegó por correo (botón «Gestionar suscripción»). Si no lo encuentras, escríbenos y lo hacemos por ti.",
  bot_reemb:"Las devoluciones las revisa una persona del equipo. Escríbenos con el correo de tu compra y te respondemos lo antes posible.",
  bot_pago:"El pago es con Stripe, seguro y con tarjeta. Si el pago falla o no ves Premium activo, escríbenos con el correo que usaste y lo revisamos.",
  bot_priv:"No vendemos tus datos. Tu espacio se guarda en tu propio navegador. Más detalles en Privacidad.",
  bot_humano:"Te paso con el equipo. Escríbenos y te responde una persona:",bot_escribir:"Escribir al equipo",
  nf:"Página no encontrada",volver:"Volver al inicio",dato_verif:"Dato de fuente oficial",sin_verif:"Periodo habitual: confirma en la web oficial"},
 en: {m_inicio:"Home",m_examenes:"Exams",m_estadisticas:"Top topics",m_calendario:"Calendar",m_carreras:"Careers",m_cursos:"Courses",m_curriculum:"Fast CV",m_planes:"Plans",m_espacio:"My space",m_guias:"Guides",m_resumenes:"Summaries",m_resumen:"Exam summary",m_simulacro:"Mock exam",m_practica:"Practice",pr_t:"Practice with official questions",pr_sub:"Real questions from official exams, ranked by probability. Pick an answer and see the official one instantly.",pr_bien:"Correct!",pr_mal:"Not that one. The official answer is",pr_sig:"Next question",pr_fin:"You have finished the free questions",pr_fin_sub:"With Premium you practise every question of this test and download the full mock exam.",pr_aciertos:"correct",pr_btn:"Practise for free",pr_rep:"Start again",rs_prob:"What is most likely to come up",rs_prob_sub:"Calculated from official exams: if a concept came up in 7 of 10 years, it has a 70% probability based on history.",rs_salio:"came up in",rs_de:"of",rs_anios:"exams",rs_rep:"Repeated questions (with official answer)",rs_rep_sub:"Questions that appeared almost identically in several different years.",rs_resp:"Official answer",rs_desc:"Premium downloads",rs_sim:"Mock exam with the most likely questions",rs_sim_sub:"Real questions ranked by probability, with answer key. Print it or save it as PDF.",rs_ofi:"Official past exams",rs_ofi_resp:"answer key",rs_datos:"Data that earns points",rs_neg:"negative questions",rs_media:"questions per exam on average",rs_peso:"of questions",rs_imprimir:"Print / Save as PDF",rs_solucion:"Answer key",rs_ver_todo:"See everything with Premium",rs_con_resumen:"With summary",rs_t:"Exam summaries",rs_sub:"We analyse every official past exam: what comes up, how often, and what you must know to score top marks.",rs_conv:"exams analysed",rs_estr:"Exam format",rs_temas:"Most frequent topics",rs_pct:"appears in",rs_dexam:"of exams",rs_preg:"questions",rs_ult:"last seen",rs_claves:"Everything you must know",rs_trampas:"Common traps",rs_tecnica:"Exam technique",rs_plan:"30-day study plan",rs_dif:"Difficulty",rs_prev:"Predictability",rs_fg:"General phase (compulsory)",rs_fe:"Specific phase (chosen by degree)",rs_elegir:"Which subjects should I choose?",rs_elegir_sub:"Pick the branch of the degree you want and we recommend the most predictable subjects with the best chances of a top mark.",rs_rama:"Degree branch",rs_reco:"Recommended for you",rs_prem:"Premium content",rs_prem_sub:"Unlock the full summary, exam technique and 30-day plan for every subject.",rs_fuente:"Source: official exams",rs_aviso:"Based on officially published exams. Always check the current syllabus on the official website.",m_acceso:"Admissions tests",m_ciudadania:"Citizenship",m_mas:"More ▾",ac_t:"University admission tests",ac_sub:"Every admission test sorted by country, type and institution, with official registration, call and past exams.",ci_t:"Citizenship and naturalization tests",ci_sub:"Official tests to obtain citizenship in each country, with official website, booking and study material.",conv_of:"Official call",idi_t:"Everything about languages on our dedicated website",idi_sub:"Courses, official exams and practice for 15 languages in one place.",idi_btn:"Go to the languages website",otros:"Other",m_convocatorias:"Official calls",cv2_t:"Official exam calls (Spain)",cv2_sub:"Civil service exams and competitions published in Spain\u2019s Official State Gazette (BOE), updated automatically every day.",cv2_buscar:"Search calls: nursing, police, teacher…",cv2_solo:"Only calls for exams on our site",cv2_ver:"View in the BOE",cv2_ult:"Latest official calls",cv2_vacio:"The engine downloads the BOE calls every day. They will appear here after the next update.",tp_estatal:"State",tp_autonomica:"Regions",tp_local:"Local councils",tp_universidades:"Universities",mas_enl:"More official links",te_inscripcion:"✍ Registration & applications",te_temario:"📚 Syllabus & content",te_anteriores:"📝 Past exams & practice",te_fechas:"🗓 Dates & deadlines",te_requisitos:"✅ Requirements",te_resultados:"🏁 Results & lists",te_preparacion:"🎯 Preparation guides",crec_enl:"official links discovered",crec_conv:"official calls (BOE)",m_universidades:"Universities",insc:"Official registration",info:"Official information",practica:"Past exams & practice",links_t:"Official links",uni_t:"Universities & admissions",uni_sub:"How to get into university in Spain and the USA: tests, applications, financial aid and universities.",uni_portal:"Applications & admissions",uni_buscador:"Official degree search",uni_ayudas:"Scholarships & financial aid",uni_univ:"Universities",uni_ex:"Admission tests",pais_todos:"🌍 Both",area_t:"Area",gu_t:"Study guides",gu_sub:"A new guide every day: exams, careers and certified courses.",gu_leer:"Read guide",pag_full:"Full page",mant_t:"Automatic maintenance",mant_rep:"Recent automatic fixes",mant_ok:"No fixes needed: everything works.",crec_t:"Daily growth",crec_pag:"pages on Google",crec_gu:"guides published",crec_cal:"average quality",mej_t:"Next improvements (by priority)",ultima:"Last check",
  explorar:"Explore",cuenta:"Your account",privacidad:"Privacy",terminos:"Terms of use",cookies:"Cookies",aviso:"Legal notice",asistente:"Assistant",bot_sub:"Exams, careers and courses instantly",
  pie:"Analytics platform for official exams in Spain and the USA. Data from official sources; anything not verified is clearly marked.",
  hero_k:"Official exam summaries with statistics · Spain & USA",hero_t:"Pass knowing <em>what will come up</em>.",
  hero_p:"We analyse official past exams (USMLE, SAT, LSAT, MIR, civil service, university access…) and show which topics come up most, how often, and which questions repeat. Start free; Premium for €5/month with mock exams and official answers.",hero_p_us:"We analyse official U.S. exams (USMLE, SAT, ACT, LSAT, AP, GRE, citizenship test…) and show which topics come up most, how often, and which questions repeat. Start free; Premium for €5/month with mock exams and official answers.",hero_cta1:"See the free summary of my exam",hero_cta2:"Premium · €5/month",hero_n1:"tests analysed",hero_n2:"official exams analysed",hero_n4:"exams in the catalog",hero_n3:"questions classified",hero_conf:"Data taken only from officially published exams · Cancel anytime · Secure payment with Stripe (billed in euros; your card converts it to dollars automatically)",
  buscar:"Search an exam, career or course: USMLE, psychology, nursing, TOEFL…",ir:"Search",
  k_ex:"official exams",k_car:"career paths",k_cur:"linked courses",k_free:"free courses",
  hoy:"Today on Study Analytic",ex_dia:"Exam of the day",cu_dia:"Course of the day",ca_dia:"Career of the day",
  cats:"Categories",cats_sub:"Everything sorted by area. Pick yours.",pais_es:"Spain",pais_us:"USA",ambos:"Both",
  como:"How it works",como_sub:"An engine working for you every day.",
  paso1:"<b>Pick your goal</b>: exam, career or course.",paso2:"<b>See what is asked most</b>: the engine ranks topics by real frequency in official papers.",
  paso3:"<b>Save it in My space</b>: dates, scores and favourites in your profile.",paso4:"<b>Get alerts</b>: deadlines and news on Telegram with Premium.",
  ver:"View",ver_todos:"View all",oficial:"Official website",org:"Body",nivel:"Requirement",periodo:"When",formato:"Format",
  filtros:"Filters",pais:"Country",categoria:"Category",todas:"All",texto:"Text",resultados:"results",
  fav_add:"Save to favourites",mis_add:"Add to my exams",anadido:"Added to My space",
  enlace_ok:"Official link checked",enlace_ko:"Official link not responding at last check",
  top_t:"Most-asked topics",top_sub:"Ranking by frequency in official papers. «Cumulative» marks the 20% of topics behind 80% of questions.",
  tema:"Topic",preg:"Questions",pct:"% total",rec:"% last 3 years",tend:"Trend",acum:"Cumulative",sube:"↑ rising",baja:"↓ falling",estable:"→ steady",
  pareto:"These topics cover 80% of the exam",
  top_vacio:"The statistics engine is ready. As soon as the official papers for this exam are loaded, the topic ranking will appear here.",
  est_t:"Top topics by exam",est_sub:"Statistics on real questions from official papers. Pareto approach: study what comes up most first.",
  est_vacio:"The statistics engine is running and only uses official papers. The first rankings appear here as soon as they are loaded; meanwhile you have requirements, dates and official links for every exam.",
  cal_t:"Exam calendar",cal_sub:"Confirmed official dates and usual periods based on previous calls.",
  cal_conf:"Confirmed official dates",cal_hab:"Usual period (based on previous years; always confirm on the official website)",
  cal_mis:"Your dates",dias:"days",hoy_d:"today",
  car_t:"Careers and how to get there",car_sub:"Step-by-step path in Spain and the USA, with the exams you need.",ex_rel:"Related exams",
  cur_t:"Courses for your CV",cur_sub:"Free and paid, with certificates. Links to official platforms.",gratis:"Free",pago:"Paid",mixto:"Free + paid certificate",cert:"Certificate",area:"Area",
  cv_t:"Build your CV fast",cv_sub:"Ready-made paths by goal: certified courses you can start today and the exams employers value most.",
  cv_cursos:"Recommended courses",cv_ex:"Exams & certificates",
  pl_t:"Plans",pl_sub:"Start free. Go Premium whenever you want to move faster.",
  pl_free:"Free",pl_free_l:["Summaries for every test: most frequent topics and their %","Top 8 most likely concepts and 3 repeated questions per exam","Catalog of Spain & USA exams with dates and registration","My space: favourites, my exams, dates and notes","24/7 assistant in English and Spanish"],
  pl_prem:"Premium",pl_prem_l:["Everything in Free","Full list of concepts with their probability of coming up","All repeated questions with the official answer","PDF mock exam with the most likely questions","Official past exams to download","Exam technique and 30-day study plan","Personal Telegram alerts (coming soon)"],
  pl_cen:"Academies & schools",pl_cen_l:["Featured listing in your category","Link to your courses","Interest statistics"],
  pl_btn_free:"Create my free space",pl_btn_prem:"I want Premium",pl_btn_cen:"Contact us",mes:"/month",
  prem_ok:"You are Premium now! Thank you for trusting Study Analytic. You can now see full summaries, mock exams and official past exams.",prem_m:"Thank you! We will let you know as soon as Premium is available for your account.",prem_mail:"Email the team",
  es_t:"My space",es_new:"Create your profile",es_new_p:"Your personal space: favourites, your exams with dates and scores, and your notes.",
  nombre:"Name",email:"Email",objetivo:"Main goal",idioma:"Language",crear:"Create my space",
  t_resumen:"Overview",t_favs:"Favourites",t_mis:"My exams",t_notas:"My notes",t_ajustes:"Settings",t_panel:"Control panel",
  hola:"Hi",plan:"Plan",favs_vacio:"No favourites yet. Tap ☆ on any exam, career or course.",
  mis_vacio:"Add your exams to track dates, status and scores.",examen:"Exam",fecha:"Date",estado:"Status",nota:"Score",
  e_ins:"Registered",e_pre:"Preparing",e_hecho:"Taken",e_apr:"Passed",e_sus:"Failed",guardar:"Save",borrar:"Delete",
  notas_ph:"Write your notes, pending topics, reminders…",guardado:"Saved",
  perfiles:"Profiles on this device",cambiar:"Switch",nuevo:"New profile",borrar_perfil:"Delete this profile",
  pan_t:"Owner control panel",pan_sub:"Status of the automatic engines, content and posts. Updates itself every day.",
  motores:"Engines",activos:"active",contenido:"Content",avisos:"Checker warnings",sin_avisos:"All good. No warnings.",
  pubs:"Latest automatic posts",redes_t:"Channels",conectado:"Connected",pendiente:"Ready to connect",act:"Updated",
  bot_hola:"Hi! I'm the Study Analytic assistant and I'm here to guide your prep. Tell me which exam you're studying for (USMLE, U.S. citizenship, SAT, LSAT, AP…) and I'll show you what comes up most and where to start.",
  bot_nada:"I couldn't find exactly that. Try the exam name, career or topic (e.g. «EPPP», «nursing Spain», «free psychology courses»).",
  bot_plan:"Free plan: summaries with the most frequent topics and their %. Premium (€5/month): full probability list, repeated questions with official answers, PDF mock exam and official past exams to download. Cancel anytime.",
  bot_mis:"In My space you can add your exams with date, status and score, save favourites and write notes.",
  bot_enc:"Here's what I found:",ir_a:"Open",
  bot_rapido:["What does Premium include?","How is the % calculated?","Cancel my subscription","Talk to a person"],
  bot_calc:"We read each year's official exams, classify every question by topic and count in how many exams each topic or concept appears. If it came up in 7 of 10 years, we show 70%. It is historical data, not a guarantee.",
  bot_cancel:"You can cancel Premium anytime from the Stripe receipt link in your email (\"Manage subscription\"). If you can't find it, write to us and we'll do it for you.",
  bot_reemb:"Refunds are reviewed by a person on our team. Write to us with your purchase email and we'll get back to you as soon as possible.",
  bot_pago:"Payments are handled securely by Stripe. If a payment fails or Premium isn't active, write to us with the email you used and we'll check it.",
  bot_priv:"We don't sell your data. Your space is stored in your own browser. More in Privacy.",
  bot_humano:"Let me connect you with the team. Write to us and a person will reply:",bot_escribir:"Email the team",
  nf:"Page not found",volver:"Back to home",dato_verif:"Official source",sin_verif:"Usual period: confirm on the official site"}
};
const t = k => (T[L] && T[L][k] != null ? T[L][k] : T.es[k] != null ? T.es[k] : k);
const en = () => L === "en";

/* ------------------------------------------------------------ perfiles (Mi espacio) */
const P = {
  all() { return store.get("ea_perfiles", { lista: [], activo: null }); },
  save(x) { store.set("ea_perfiles", x); },
  cur() { const a = this.all(); return a.lista.find(p => p.id === a.activo) || null; },
  update(fn) { const a = this.all(); const p = a.lista.find(q => q.id === a.activo); if (p) { fn(p); this.save(a); } },
  isOwner() { const p = this.cur(); return !!(p && D.config.propietario && norm(p.email) === norm(D.config.propietario)); }
};
const favKey = (tipo, id) => tipo + ":" + id;
function isFav(tipo, id) { const p = P.cur(); return !!(p && p.favs.includes(favKey(tipo, id))); }
function toggleFav(tipo, id) {
  if (!P.cur()) { location.hash = "#/mi-espacio"; return; }
  P.update(p => { const k = favKey(tipo, id); const i = p.favs.indexOf(k); if (i >= 0) p.favs.splice(i, 1); else p.favs.push(k); });
  render();
}
const favBtn = (tipo, id) => `<button class="fav ${isFav(tipo, id) ? "on" : ""}" data-fav="${tipo}|${esc(id)}" title="${esc(t("fav_add"))}">${isFav(tipo, id) ? "★" : "☆"}</button>`;

/* ------------------------------------------------------------ utilidades de datos */
const EX = () => D.catalogo.examenes || [];
const EXP = () => EX().filter(e => !PAIS || e.pais === PAIS);
const exById = id => EX().find(e => e.id === id);
const catById = id => (D.catalogo.categorias || []).find(c => c.id === id) || { es: id, en: id, ico: "•" };
const exName = e => (en() ? e.en : e.nombre);
const PAISES_BASE = { ES: { es: "España", en: "Spain", bandera: "🇪🇸" }, US: { es: "EE. UU.", en: "USA", bandera: "🇺🇸" } };
const paisInfo = c => (D.catalogo.paises || {})[c] || PAISES_BASE[c] || { es: c, en: c, bandera: "🏳️" };
const paisNom = c => { const x = paisInfo(c); return x.bandera + " " + (en() ? x.en : x.es); };
const flag = p => `<span class="tag ${p === "ES" ? "es" : p === "US" ? "us" : ""}">${paisNom(p)}</span>`;
const gratisTag = g => g === "si" ? `<span class="tag free">${t("gratis")}</span>` : g === "pago" ? `<span class="tag pay">${t("pago")}</span>` : `<span class="tag free">${t("mixto")}</span>`;
function qs() { const h = location.hash.split("?")[1] || ""; const o = {}; h.split("&").forEach(p => { if (p) { const [k, v] = p.split("="); o[decodeURIComponent(k)] = decodeURIComponent(v || ""); } }); return o; }

function exCard(e) {
  const c = catById(e.cat);
  return `<article class="card">${favBtn("ex", e.id)}
   <div class="meta">${flag(e.pais)}<span class="tag">${c.ico} ${esc(en() ? c.en : c.es)}</span>${tieneResumen(e.id) ? `<span class="tag ok">📑 ${t("rs_con_resumen")}</span>` : ""}</div>
   <h3><a href="#/examen/${e.id}">${esc(exName(e))}</a></h3>
   <p>${esc(e.institucion && e.institucion !== e.org ? e.institucion + " · " + e.org : e.org)}</p><p>🗓 ${esc(en() ? e.periodo_en : e.periodo_es)}</p>
   <div style="margin-top:auto;display:flex;gap:6px;flex-wrap:wrap"><a class="btn sm" href="#/examen/${e.id}">${t("ver")} →</a>${e.inscripcion ? `<a class="btn sm pri" href="${esc(e.inscripcion)}" target="_blank" rel="noopener">✍ ${t("insc")}</a>` : ""}</div></article>`;
}
function tieneResumen(id) { return !!(RS.idx && (RS.idx.asignaturas || []).some(a => a.examen === id || a.id === id)); }
function cursoCard(c) {
  return `<article class="card">${favBtn("cu", c.n)}
   <div class="meta">${gratisTag(c.gratis)}${c.cert ? `<span class="tag ok">✓ ${t("cert")}</span>` : ""}<span class="tag">${esc(c.idioma)}</span></div>
   <h3>${esc(c.n)}</h3><p>${esc(en() ? c.en : c.es)}</p>
   <div style="margin-top:auto"><a class="btn sm" href="${esc(c.url)}" target="_blank" rel="noopener">${t("ir_a")} ↗</a></div></article>`;
}
function carreraCard(k) {
  const exs = EX().filter(e => (e.carreras || []).includes(k.id));
  return `<article class="card">${favBtn("ca", k.id)}
   <h3>🧭 ${esc(en() ? k.en : k.es)}</h3><p>${esc(en() ? k.ruta_en : k.ruta_es)}</p>
   ${exs.length ? `<div class="meta">${exs.map(e => `<a class="tag" href="#/examen/${e.id}">${esc(e.id.toUpperCase())}</a>`).join("")}</div>` : ""}</article>`;
}

function pagoURL() {
  const p = P.cur(); let u = D.config.premium_pago || "#/planes";
  if (p && u.startsWith("https://")) u += "?prefilled_email=" + encodeURIComponent(p.email) + "&client_reference_id=" + encodeURIComponent(p.id) + "&locale=" + (en() ? "en" : "es");
  return u;
}
/* ------------------------------------------------------------ vistas */
const V = {};
V.inicio = () => {
  const ex = EXP(), cur = D.catalogo.cursos || [], car = D.catalogo.carreras || [];
  const pub = D.publicacion || {};
  const cats = D.catalogo.categorias || [];
  const ri = RS.idx || {};
  return `<section class="hero">
   <div class="panel"><div class="kicker">${t("hero_k")}</div><h1>${t("hero_t")}</h1><p class="lead">${t(en() || PAIS === "US" ? "hero_p_us" : "hero_p")}</p>
    <p style="display:flex;gap:10px;flex-wrap:wrap;margin:14px 0"><a class="btn pri" href="#/resumenes">📑 ${t("hero_cta1")}</a>${D.config.premium_pago ? `<a class="btn gold" href="${esc(pagoURL())}" rel="noopener">⭐ ${t("hero_cta2")}</a>` : `<a class="btn gold" href="#/planes">⭐ ${t("hero_cta2")}</a>`}</p>
    <p><small style="color:var(--mut)">🔒 ${t("hero_conf")}</small></p>
    <form class="search" id="home-s"><input id="home-q" placeholder="${esc(t("buscar"))}" aria-label="${esc(t("buscar"))}"><button class="btn pri">${t("ir")}</button></form>
    <div class="chips">${(en() || PAIS === "US" ? (FOCO_US && FOCO_US.length ? FOCO_US : ["USMLE","SAT","ACT","LSAT","AP","GRE","TOEFL","Citizenship"]) : ["MIR","EIR","PIR","USMLE","SAT","LSAT","Selectividad","Oposiciones"]).map(x => `<a class="chip" href="#/examenes?q=${encodeURIComponent(x)}">${x}</a>`).join("")}</div></div>
   <div class="panel"><div class="kpis">
    <div class="kpi"><b>${ri.total || "…"}</b><span>${t("hero_n1")}</span></div><div class="kpi"><b>${ri.examenes_analizados || "…"}</b><span>${t("hero_n2")}</span></div>
    ${ri.preguntas_total ? `<div class="kpi"><b>${ri.preguntas_total.toLocaleString(en() ? "en-US" : "es-ES")}</b><span>${t("hero_n3")}</span></div>` : `<div class="kpi"><b>${(D.catalogo.universidades || []).length}</b><span>${t("m_universidades")}</span></div>`}<div class="kpi"><b>${ex.length}</b><span>${t("hero_n4")}</span></div></div>
    <div class="kpis" style="margin-top:12px">${[["ES","🇪🇸","pais_es"],["US","🇺🇸","pais_us"]].map(([c, f, k]) => { const n = ex.filter(e => e.pais === c).length; return n ? `<div class="kpi"><b>${n}</b><span>${f} ${t(k)}</span></div>` : ""; }).join("")}<div class="kpi"><b>${car.length}</b><span>${t("k_car")}</span></div><div class="kpi"><b>${cur.filter(c => c.gratis === "si").length}</b><span>${t("k_free")}</span></div></div></div>
  </section>
  ${pub.fecha ? `<section class="sec"><h2>📡 ${t("hoy")}</h2><p class="sub">${esc(pub.fecha)}</p><div class="grid g3">
   ${pub.examen ? `<div><div class="kicker" style="margin-bottom:6px">${t("ex_dia")}</div>${exCard(pub.examen)}</div>` : ""}
   ${pub.curso ? `<div><div class="kicker" style="margin-bottom:6px">${t("cu_dia")}</div>${cursoCard(pub.curso)}</div>` : ""}
   ${pub.carrera ? `<div><div class="kicker" style="margin-bottom:6px">${t("ca_dia")}</div>${carreraCard(pub.carrera)}</div>` : ""}</div></section>` : ""}
  ${D.config.premium_pago ? `<section class="sec panel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;border-color:var(--gold)"><div style="font-size:30px">⭐</div><div style="flex:1;min-width:240px"><b style="font-size:18px">${t("pl_prem")} · ${esc(D.config.premium_precio || "")}${t("mes")}</b><br><span style="color:var(--mut)">${t("pl_prem_l").slice(1).join(" · ")}</span></div><a class="btn gold" href="${esc(pagoURL())}" rel="noopener">${t("pl_btn_prem")}</a></section>` : ""}
  ${(D.convocatorias || []).length && PAIS !== "US" ? `<section class="sec"><h2>📰 ${t("cv2_ult")}</h2><p class="sub">${t("cv2_sub")}</p>${[D.convocatorias.filter(c => (c.examenes || []).length).concat(D.convocatorias).filter((c, i, a) => a.indexOf(c) === i).slice(0, 6).map(convItem)].map(l => `<div class="grid g3">${l.slice(0, 3).join("")}</div><details style="margin:12px 0"><summary class="btn" style="cursor:pointer;display:inline-block">${en() ? "See more" : "Ver más"}</summary><div class="grid g3" style="margin-top:12px">${l.slice(3).join("")}</div></details>`).join("")}<p><a class="btn" href="#/convocatorias">${t("ver_todos")} →</a></p></section>` : ""}
  <section class="sec"><h2>${t("cats")}</h2><p class="sub">${t("cats_sub")}</p><div class="grid g4">
   ${cats.map(c => { const n = ex.filter(e => e.cat === c.id).length; if (!n) return ""; const fl = [["ES","🇪🇸"],["US","🇺🇸"]].map(([k, f]) => [ex.filter(e => e.cat === c.id && e.pais === k).length, f]).filter(x => x[0]).map(x => x[0] + " " + x[1]).join(" · "); return `<a class="card cat" href="#/examenes?cat=${c.id}" style="text-decoration:none;color:inherit"><span class="ico">${c.ico}</span><h3>${esc(en() ? c.en : c.es)}</h3><b>${n}</b><p>${fl}</p></a>`; }).join("")}
   <a class="card cat" href="#/cursos" style="text-decoration:none;color:inherit"><span class="ico">📚</span><h3>${t("m_cursos")}</h3><b>${cur.length}</b><p>${t("cur_sub")}</p></a></div></section>
  <section class="sec grid g2">
   <div class="panel"><h2 style="margin-top:0">${t("como")}</h2><p class="sub">${t("como_sub")}</p><div class="steps"><div>${t("paso1")}</div><div>${t("paso2")}</div><div>${t("paso3")}</div><div>${t("paso4")}</div></div></div>
   <div class="panel"><h2 style="margin-top:0">🚀 ${t("cv_t")}</h2><p class="sub">${t("cv_sub")}</p>
    <div class="chips">${RUTAS.map(r => `<a class="chip" href="#/curriculum">${r.ico} ${esc(en() ? r.en : r.es)}</a>`).join("")}</div>
    <p style="margin-top:16px"><a class="btn pri" href="#/curriculum">${t("ver_todos")} →</a> <a class="btn gold" href="#/planes">⭐ ${t("pl_prem")}</a></p></div>
  </section>`;
};

V.examenes = () => {
  const q = qs(); const cats = D.catalogo.categorias || [];
  const pais = q.pais != null ? q.pais : PAIS, cat = q.cat || "", txt = q.q || "";
  const words = norm(txt).split(/\s+/).filter(Boolean);
  const lista = EX().filter(e => (!pais || e.pais === pais) && (!cat || e.cat === cat) &&
    words.every(w => norm([e.id, e.nombre, e.en, e.org, e.nivel, catById(e.cat).es, catById(e.cat).en].join(" ")).includes(w)));
  return `<div class="layout"><aside class="side panel"><h3 style="margin:0">${t("filtros")}</h3>
   <div class="f"><label>${t("texto")}</label><input id="fx-q" value="${esc(txt)}" placeholder="MIR, USMLE…"></div>
   <div class="f"><label>${t("pais")}</label><select id="fx-p"><option value="">${en() ? "🌍 All countries" : "🌍 Todos los países"}</option>${[...new Set(EX().map(e => e.pais))].map(c => `<option value="${c}" ${pais === c ? "selected" : ""}>${esc(paisNom(c))}</option>`).join("")}</select></div>
   <div class="f"><label>${t("categoria")}</label><select id="fx-c"><option value="">${t("todas")}</option>${cats.map(c => `<option value="${c.id}" ${cat === c.id ? "selected" : ""}>${c.ico} ${esc(en() ? c.en : c.es)}</option>`).join("")}</select></div>
  </aside><section>${cat === "idiomas" ? bannerIdiomas() : ""}<h2 style="margin:0 0 4px">${t("m_examenes")}</h2><p class="sub" style="color:var(--mut)">${lista.length} ${t("resultados")}</p>
   <div class="grid g3">${lista.map(exCard).join("") || `<div class="empty">${t("bot_nada")}</div>`}</div></section></div>`;
};

function rankingTabla(fr) {
  const corte = fr.pareto_temas;
  return `<div class="note info">🎯 ${t("pareto")}: <b>${corte}</b> / ${fr.temas} · ${fr.preguntas} ${t("preg").toLowerCase()} · ${fr.convocatorias.join(", ")}</div>
  <div style="overflow:auto;margin-top:12px"><table class="t"><thead><tr><th>#</th><th>${t("tema")}</th><th>${t("pct")}</th><th>${t("preg")}</th><th>${t("rec")}</th><th>${t("tend")}</th><th>${t("acum")}</th></tr></thead><tbody>
  ${fr.ranking.slice(0, 40).map(r => `<tr style="${r.rango <= corte ? "" : "opacity:.6"}"><td>${r.rango}</td><td><b>${esc(r.tema)}</b>${r.subtemas && r.subtemas.length ? `<br><small style="color:var(--mut)">${r.subtemas.map(s => esc(s.s)).join(" · ")}</small>` : ""}</td>
   <td style="min-width:140px"><div class="barra"><i style="width:${Math.min(100, r.porcentaje * 4)}%"></i></div><small>${r.porcentaje}%</small></td><td>${r.preguntas}</td><td>${r.porcentaje_recientes}%</td><td>${t(r.tendencia)}</td><td>${r.acumulado}%</td></tr>`).join("")}
  </tbody></table></div>${fr.fuente ? `<p><small>${t("dato_verif")}: <a href="${esc(fr.fuente)}" target="_blank" rel="noopener">${esc(fr.fuente)}</a></small></p>` : ""}`;
}

V.examen = id => {
  const e = exById(id); if (!e) return V.nf();
  const c = catById(e.cat), lk = D.enlaces[e.url], fr = (D.frecuencias.examenes || {})[e.id];
  const cars = (D.catalogo.carreras || []).filter(k => (e.carreras || []).includes(k.id));
  const fechas = (D.proximas.fechas || []).filter(f => f.examen === e.id);
  const parecidos = EX().filter(x => x.cat === e.cat && x.id !== e.id).slice(0, 3);
  return `<section class="hero"><div class="panel" style="position:relative">${favBtn("ex", e.id)}
   <div class="meta">${flag(e.pais)}<span class="tag">${c.ico} ${esc(en() ? c.en : c.es)}</span>${lk ? (lk.ok ? `<span class="tag ok">✓ ${t("enlace_ok")} · ${esc(lk.revisado)}</span>` : `<span class="tag warn">⚠ ${t("enlace_ko")}</span>`) : ""}</div>
   <h1 style="font-size:clamp(26px,3vw,40px)">${esc(exName(e))}</h1>
   <table class="t"><tr><td>${t("org")}</td><td><b>${esc(e.org)}</b></td></tr><tr><td>${t("nivel")}</td><td>${esc(e.nivel)}</td></tr>
   <tr><td>${t("periodo")}</td><td>${esc(en() ? e.periodo_en : e.periodo_es)} <span class="tag warn">${t("sin_verif")}</span></td></tr><tr><td>${t("formato")}</td><td>${esc(en() ? e.formato_en : e.formato_es)}</td></tr></table>
   <p style="display:flex;gap:8px;flex-wrap:wrap;margin-top:16px"><a class="btn" href="${esc(e.info || e.url)}" target="_blank" rel="noopener">ℹ ${t("info")} ↗</a>${e.inscripcion ? `<a class="btn pri" href="${esc(e.inscripcion)}" target="_blank" rel="noopener">✍ ${t("insc")} ↗</a>` : ""}${e.convocatoria ? `<a class="btn" href="${esc(e.convocatoria)}" target="_blank" rel="noopener">📢 ${t("conv_of")} ↗</a>` : ""}${e.practica ? `<a class="btn" href="${esc(e.practica)}" target="_blank" rel="noopener">📝 ${t("practica")} ↗</a>` : ""}<button class="btn" data-mis="${e.id}">➕ ${t("mis_add")}</button><a class="btn" href="examenes/${e.id}.html">📄 ${t("pag_full")}</a><a class="btn gold" href="#/planes">🔔 Telegram</a></p></div>
   <div class="panel"><h3 style="margin-top:0">🗓 ${t("cal_conf")}</h3>${fechas.length ? fechas.map(f => `<p><b>${esc(f.fecha)}</b> · ${esc(f.tipo || "")} · <a href="${esc(f.fuente)}" target="_blank" rel="noopener">${t("oficial")}</a></p>`).join("") : `<p class="sub" style="color:var(--mut)">${esc(en() ? e.periodo_en : e.periodo_es)}</p>`}
    ${cars.length ? `<h3>🧭 ${t("m_carreras")}</h3>${cars.map(k => `<p><b>${esc(en() ? k.en : k.es)}</b><br><small style="color:var(--mut)">${esc(en() ? k.ruta_en : k.ruta_es)}</small></p>`).join("")}` : ""}</div></section>
  ${resumenesDe(e.id)}${extraHTML(e)}
  <section class="sec panel"><h2>📊 ${t("top_t")}</h2><p class="sub">${t("top_sub")}</p>${fr ? rankingTabla(fr) : `<div class="empty">${t("top_vacio")}</div>`}</section>
  ${parecidos.length ? `<section class="sec"><h2>${esc(en() ? c.en : c.es)}</h2><div class="grid g3">${parecidos.map(exCard).join("")}</div></section>` : ""}`;
};

function convItem(c) {
  return `<article class="card"><div class="meta"><span class="tag">${esc(c.fecha)}</span><span class="tag">${esc(t("tp_" + c.tipo))}</span>${(c.examenes || []).map(i => exById(i) ? `<a class="tag ok" href="#/examen/${i}">${esc(exName(exById(i)))}</a>` : "").join("")}</div>
   <h3 style="font-size:15px">${esc(c.titulo.length > 260 ? c.titulo.slice(0, 257) + "…" : c.titulo)}</h3><p>${esc(c.departamento)}${c.epigrafe ? " · " + esc(c.epigrafe) : ""}</p>
   <div style="margin-top:auto;display:flex;gap:6px"><a class="btn sm pri" href="${esc(c.html || c.pdf)}" target="_blank" rel="noopener">${t("cv2_ver")} ↗</a>${c.pdf ? `<a class="btn sm" href="${esc(c.pdf)}" target="_blank" rel="noopener">PDF ↗</a>` : ""}</div></article>`;
}
function resumenesDe(id) {
  if (!RS.idx) { cargaRS().then(() => { if ((RS.idx.asignaturas || []).some(a => a.examen === id)) render(); }); return ""; }
  const xs = (RS.idx.asignaturas || []).filter(a => a.examen === id);
  if (!xs.length) return "";
  return `<section class="sec panel" style="border-color:var(--teal)"><h2 style="margin-top:0">📑 ${t("rs_t")}</h2><p class="sub">${t("rs_sub")}</p><div class="grid g3">${xs.map(rsCard).join("")}</div></section>`;
}
const convTxt = c => en() ? String(c).replace("Junio", "June").replace("Septiembre", "September").replace("Febrero", "February").replace("Mayo", "May").replace(/ preguntas\)/g, " questions)") : c;
function extraHTML(e) {
  const ex = ((D.extra || {})[e.id] || {}).enlaces || [];
  const conv = (D.convocatorias || []).filter(c => (c.examenes || []).includes(e.id)).slice(0, 6);
  if (!ex.length && !conv.length) return "";
  const tipos = ["inscripcion", "temario", "anteriores", "fechas", "requisitos", "resultados", "preparacion"];
  return `${ex.length ? `<section class="sec panel"><h2>🔗 ${t("mas_enl")}</h2><div class="grid g3">${tipos.map(tp => { const xs = ex.filter(l => l.tipo === tp); return xs.length ? `<div><h4 style="margin:4px 0 8px">${t("te_" + tp)}</h4>${xs.map(l => `<p style="margin:6px 0"><a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.t)}</a>${l.pdf ? ' <span class="tag">PDF</span>' : ""}</p>`).join("")}</div>` : ""; }).join("")}</div></section>` : ""}
   ${conv.length ? `<section class="sec"><h2>📰 ${t("cv2_ult")}</h2><div class="grid g3">${conv.map(convItem).join("")}</div></section>` : ""}`;
}
V.convocatorias = () => {
  const q = qs(); const txt = q.q || "", solo = q.s === "1", tp = q.t || "";
  const ws = norm(txt).split(/\s+/).filter(Boolean);
  const all = D.convocatorias || [];
  const lista = all.filter(c => (!solo || (c.examenes || []).length) && (!tp || c.tipo === tp) && ws.every(w => norm(c.titulo + " " + c.departamento + " " + c.epigrafe).includes(w))).slice(0, 150);
  const u = o => "#/convocatorias?" + Object.entries(Object.assign({ q: txt, s: solo ? "1" : "", t: tp }, o)).filter(([k, v]) => v).map(([k, v]) => k + "=" + encodeURIComponent(v)).join("&");
  return `<h1>📰 ${t("cv2_t")}</h1><p class="sub" style="color:var(--mut)">${t("cv2_sub")}</p>
   <form class="search" id="conv-f"><input id="conv-q" value="${esc(txt)}" placeholder="${esc(t("cv2_buscar"))}"><button class="btn pri">${t("ir")}</button></form>
   <div class="tabs"><a class="chip ${!tp ? "on" : ""}" href="${u({ t: "" })}">${t("todas")} (${all.length})</a>${["estatal", "autonomica", "local", "universidades"].map(x => `<a class="chip ${tp === x ? "on" : ""}" href="${u({ t: x })}">${t("tp_" + x)} (${all.filter(c => c.tipo === x).length})</a>`).join("")}<a class="chip ${solo ? "on" : ""}" href="${u({ s: solo ? "" : "1" })}">⭐ ${t("cv2_solo")}</a></div>
   ${lista.length ? `<p class="sub" style="color:var(--mut)">${lista.length} ${t("resultados")}</p><div class="grid g3">${lista.map(convItem).join("")}</div>` : `<div class="empty">${t("cv2_vacio")}</div>`}`;
};
const RS = { idx: null, det: {}, est: null };
// Orden de los exámenes destacados para EE. UU. que decide cada día el motor de competencia (kit/mejora_competencia.py)
let FOCO_US = null;
fetch("data/foco_competencia.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : null).then(j => { if (j && Array.isArray(j.chips_us)) { FOCO_US = j.chips_us.slice(0, 8); if ((location.hash || "#/inicio").startsWith("#/inicio") || location.hash === "" || location.hash === "#/") render(); } }).catch(() => {});
let TEMAS_EN = {};
const instT = x => en() ? String(x || "").replace(/ y /g, " and ") : (x || "");
const estrEN = x => { const m = String(x || "").match(/(\d+) convocatorias?.*?(\d+) puntos/); return m ? `${m[1]} official exams analysed; on average each one covers ${m[2]} points of the syllabus.` : (x || ""); };
const temaT = (es, enTxt) => !en() ? es : (enTxt && enTxt !== es ? enTxt : (TEMAS_EN[es] || es));
async function cargaRS() {
  if (!Object.keys(TEMAS_EN).length) { try { TEMAS_EN = await (await fetch("data/temas_en.json", { cache: "no-cache" })).json(); } catch (e) { TEMAS_EN = { _: 1 }; } }
  if (!RS.idx) { try { RS.idx = await (await fetch("data/resumenes/index.json", { cache: "no-cache" })).json(); } catch (e) { RS.idx = { asignaturas: [] }; } }
  if (!RS.est) { try { RS.est = await (await fetch("data/resumenes/uned-m25-estructura.json", { cache: "no-cache" })).json(); } catch (e) { RS.est = {}; } }
}
const esPrem = () => { const p = P.cur(); return !!(p && (p.plan === "premium" || P.isOwner())); };
const estrellas = n => "★".repeat(n || 0) + "☆".repeat(5 - (n || 0));
function rsCard(a) {
  return `<article class="card"><div class="meta"><span class="tag">${esc(instT(a.institucion))}</span>${a.pais !== "US" && (a.fase === "general" || a.fase === "especifica") ? `<span class="tag">${a.fase === "general" ? t("rs_fg") : t("rs_fe")}</span>` : ""}</div>
   <h3><a href="#/resumen/${a.id}">${esc(en() ? a.asignatura_en : a.asignatura_es)}</a></h3><p>${a.n_conv} ${t("rs_conv")} · ${esc(a.rango)}</p>
   ${(a.top || []).slice(0, 3).map(x => `<div style="margin:2px 0"><small>${esc(temaT(x.es, x.en))}</small><div class="barra"><i style="width:${x.peso != null ? Math.min(100, x.peso * 3) : x.pct}%"></i></div><small style="color:var(--teal)">${x.peso != null ? x.peso + "% " + t("rs_peso") : x.pct + "% " + t("rs_dexam")}</small></div>`).join("")}
   <p style="margin-top:6px"><small>${t("rs_dif")}: <span style="color:var(--gold)">${estrellas(a.dificultad)}</span> · ${t("rs_prev")}: <span style="color:var(--teal)">${estrellas(a.previsibilidad)}</span></small></p>
   <div style="margin-top:auto"><a class="btn sm pri" href="#/resumen/${a.id}">${t("ver")} →</a></div></article>`;
}
V.resumenes = () => {
  if (!RS.idx) { cargaRS().then(render); return `<div class="empty">…</div>`; }
  const xs = (RS.idx.asignaturas || []).filter(a => !PAIS || (a.pais || "ES") === PAIS);
  const est = RS.est || {}; const q = qs(); const rama = q.r || "";
  const ramas = est.ramas || [];
  const r = ramas.find(x => x.id === rama);
  const norma = s => norm(s).replace(/[^a-z]/g, "");
  const ALIAS = { lenguasyculturalatina: "lenguayculturaslatinas", administracionydirecciondeempresas: "economiadeempresa" };
  const casa = (m, a) => { const x = ALIAS[norma(m)] || norma(m), y = norma(a.asignatura_es); return x.includes(y) || y.includes(x); };
  const reco = r ? xs.filter(a => a.fase !== "general" && (r.materias || []).some(m => casa(m, a))).sort((a, b) => (b.previsibilidad - b.dificultad) - (a.previsibilidad - a.dificultad)) : [];
  const sinRes = r ? (r.materias || []).filter(m => !xs.some(a => a.fase !== "general" && casa(m, a))) : [];
  const UNEDB = !xs.some(a => a.examen === "mayores-uned") ? "" : `   <section class="panel"><h2 style="margin-top:0">🎓 UNED · ${en() ? "University access for over-25s" : "Acceso a la universidad para mayores de 25 años"}</h2>
    ${est.fase_general_es ? `<p>${esc(en() ? (est.fase_general_en || est.fase_general_es) : est.fase_general_es)}</p><p>${esc(en() ? (est.fase_especifica_en || est.fase_especifica_es) : est.fase_especifica_es)}</p>` : ""}
    ${est.fuente ? `<p><small>${t("rs_fuente")}: <a href="${esc(est.fuente)}" target="_blank" rel="noopener">UNED ↗</a></small></p>` : ""}</section>
   ${ramas.length ? `<section class="sec panel"><h2 style="margin-top:0">🧭 ${t("rs_elegir")}</h2><p class="sub">${t("rs_elegir_sub")}</p>
    <div class="tabs">${ramas.map(x => `<a class="chip ${x.id === rama ? "on" : ""}" href="#/resumenes?r=${x.id}">${esc(en() ? x.en : x.es)}</a>`).join("")}</div>
    ${r ? `<p><b>${t("rs_rama")}:</b> ${esc(en() ? r.en : r.es)}${(r.grados_ejemplo_es || []).length ? ` · <small style="color:var(--mut)">${esc(r.grados_ejemplo_es.join(", "))}</small>` : ""}</p>
     ${r.opcion ? `<p><span class="tag">${en() ? "Option" : "Opción"} ${esc(r.opcion)}</span> ${esc(en() ? (r.regla_en || r.regla_es || "") : (r.regla_es || ""))}</p>` : ""}
     <h3>${t("rs_reco")}</h3><p class="sub">${en() ? "Ordered by best chance of a top mark (most predictable and least difficult first)." : "Ordenadas por más opciones de nota alta (las más previsibles y menos difíciles primero)."}</p>${reco.length ? `<div class="grid g3">${reco.map(rsCard).join("")}</div>` : ""}
     ${sinRes.length ? `<p><small style="color:var(--mut)">${en() ? "Also in this option (summary coming soon)" : "También en esta opción (resumen próximamente)"}: ${esc(sinRes.join(" · "))}</small></p>` : ""}
     ${est.consejo_eleccion_es ? `<div class="note info" style="margin-top:12px">${esc(est.consejo_eleccion_es)}</div>` : ""}` : ""}</section>` : ""}`;
  return `<h1>📑 ${t("rs_t")}</h1><p class="sub" style="color:var(--mut)">${t("rs_sub")}</p>
   ${en() || PAIS === "US" ? "" : UNEDB}
   ${[...new Set(xs.slice().sort((p, q) => ((q.pais === "US") - (p.pais === "US")) * (en() || PAIS === "US" ? 1 : -1)).map(a => a.institucion))].map(inst => { const g = xs.filter(a => a.institucion === inst && a.fase === "general"), f = xs.filter(a => a.institucion === inst && a.fase !== "general");
     return `<section class="sec"><h2>🏛 ${esc(instT(inst))}</h2>${g.length ? `<h3>${t("rs_fg")}</h3><div class="grid g3">${g.map(rsCard).join("")}</div>` : ""}${f.length ? `${f.some(a => a.pais !== "US") && g.length ? `<h3>${t("rs_fe")}</h3>` : ""}<div class="grid g3">${f.map(rsCard).join("")}</div>` : ""}</section>`; }).join("")}
   ${en() || PAIS === "US" ? UNEDB : ""}
   <p><small style="color:var(--mut)">${t("rs_aviso")}</small></p>`;
};
V.resumen = id => {
  if (!RS.det[id]) { fetch("data/resumenes/" + id + ".json", { cache: "no-cache" }).then(r => r.json()).then(d => { RS.det[id] = d; render(); }).catch(() => { RS.det[id] = { error: 1 }; render(); }); return `<div class="empty">…</div>`; }
  const d = RS.det[id]; if (d.error) return V.nf();
  const prem = esPrem();
  const lista = (arr, icono) => `<ul>${(arr || []).map(x => `<li>${icono || ""} ${esc(x)}</li>`).join("")}</ul>`;
  const bloqueo = `<div class="panel" style="border-color:var(--gold);text-align:center"><div style="font-size:30px">🔒</div><h3>⭐ ${t("rs_prem")}</h3><p class="sub">${t("rs_prem_sub")}</p><a class="btn gold" href="#/planes">${t("pl_btn_prem")}</a></div>`;
  return `<p><a href="#/resumenes">← ${t("rs_t")}</a></p>
   <section class="panel"><div class="meta"><span class="tag">${esc(instT(d.institucion))}</span><span class="tag">${esc(en() ? d.prueba_en : d.prueba_es)}</span>${d.pais !== "US" && (d.fase === "general" || d.fase === "especifica") ? `<span class="tag">${d.fase === "general" ? t("rs_fg") : t("rs_fe")}</span>` : ""}</div>
    <h1 style="margin:8px 0">${esc(en() ? d.asignatura_en : d.asignatura_es)}</h1>
    <p>${(d.convocatorias || []).length} ${t("rs_conv")}: <small style="color:var(--mut)">${esc((d.convocatorias || []).map(convTxt).join(" · "))}</small></p>
    <p>${t("rs_dif")}: <span style="color:var(--gold)">${estrellas(d.dificultad)}</span> · ${t("rs_prev")}: <span style="color:var(--teal)">${estrellas(d.previsibilidad)}</span></p>
    <h3>📋 ${t("rs_estr")}</h3><p>${esc(en() ? (d.estructura_en || estrEN(d.estructura_es)) : d.estructura_es)}</p></section>
   <section class="sec panel"><h2 style="margin-top:0">📊 ${t("rs_temas")}</h2><div style="overflow:auto"><table class="t"><thead><tr><th>#</th><th>${t("tema")}</th><th>%</th><th>${t("rs_preg")}</th><th>${t("tend")}</th><th>${t("rs_ult")}</th></tr></thead><tbody>
    ${(d.temas || []).map((x, i) => `<tr><td>${i + 1}</td><td><b>${esc(temaT(x.tema_es, x.tema_en))}</b>${(x.ejemplos_es || []).length && !en() ? `<br><small style="color:var(--mut)">${esc(x.ejemplos_es.join(" · "))}</small>` : ""}</td>
     <td style="min-width:150px">${x.peso != null ? `<div class="barra"><i style="width:${Math.min(100, x.peso * 3)}%"></i></div><small><b>${x.peso}%</b> ${t("rs_peso")} · ${t("rs_pct")} ${x.porcentaje}% ${t("rs_dexam")}</small>` : `<div class="barra"><i style="width:${x.porcentaje}%"></i></div><small>${t("rs_pct")} <b>${x.porcentaje}%</b> ${t("rs_dexam")}</small>`}</td><td>${x.preguntas}</td><td>${t(x.tendencia)}</td><td>${esc(convTxt(x.ultima || ""))}</td></tr>`).join("")}
    </tbody></table></div></section>
   ${preguntasOrales(d).length >= 12 ? `<section class="sec panel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;border-color:var(--gold)"><div style="font-size:30px">🇺🇸</div><div style="flex:1;min-width:220px"><h3 style="margin:0">${en() ? "Citizenship interview simulator — free" : "Simulacro gratis de la entrevista de ciudadanía"}</h3><p class="sub" style="margin:4px 0 0">${en() ? "Up to 20 official questions, pass with 12, like the real 2025 test." : "Hasta 20 preguntas oficiales, apruebas con 12, como la prueba real de 2025."}</p></div><a class="btn gold" href="#/entrevista/${id}">${en() ? "Start the interview" : "Empezar la entrevista"} →</a></section>` : ""}
   ${nPractica(d) ? `<section class="sec panel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;border-color:var(--teal)"><div style="font-size:30px">🎯</div><div style="flex:1;min-width:240px"><b style="font-size:18px">${t("pr_t")}</b><br><span style="color:var(--mut)">${t("pr_sub")}</span></div><a class="btn pri" href="#/practica/${d.id}">${t("pr_btn")} (${prem ? nPractica(d) : Math.min(LIBRES, nPractica(d))})</a></section>` : ""}
   ${rsExtra(d, prem, bloqueo)}
   <div class="grid g2 sec">
    <section class="panel"><h2 style="margin-top:0">🎯 ${t("rs_claves")}</h2>${prem ? lista(en() ? (d.claves_en || d.claves_es) : d.claves_es, "✓") : `${lista((d.claves_es || []).slice(0, 3), "✓")}${bloqueo}`}</section>
    <section class="panel"><h2 style="margin-top:0">⚠️ ${t("rs_trampas")}</h2>${lista(d.trampas_es, "✗")}<h2>🧠 ${t("rs_tecnica")}</h2>${prem ? lista(d.tecnica_es, "→") : bloqueo}</section></div>
   <section class="sec panel"><h2 style="margin-top:0">🗓 ${t("rs_plan")}</h2>${prem ? `<table class="t"><tbody>${(d.plan_es || []).map(x => `<tr><td style="white-space:nowrap"><b>${esc(x.dias)}</b></td><td>${esc(x.tarea)}</td></tr>`).join("")}</tbody></table>` : bloqueo}</section>
   ${d.nota_es ? `<div class="note">${esc(d.nota_es)}</div>` : ""}<p><small style="color:var(--mut)">${t("rs_aviso")}</small></p>`;
};
function rsPreg(g, i, prem, conResp) {
  const ops = Object.entries(g.opciones || {});
  return `<div class="preg"><div class="meta"><span class="tag ok">${g.pct}% · ${t("rs_salio")} ${g.salio} ${t("rs_de")} ${g.de}</span><span class="tag">${esc(temaT(g.tema))}</span><small style="color:var(--mut)">${esc((g.anios || []).join(" · "))}</small></div>
   <p><b>${i + 1}.</b> ${esc(unir(g.texto))}</p>${ops.length ? `<ol class="ops">${ops.map(([k, v]) => `<li class="${conResp && prem && g.correcta === k ? "ok" : ""}"><b>${esc(k)}.</b> ${esc(unir(v))}</li>`).join("")}</ol>` : ""}
   ${conResp && g.correcta ? (prem ? `<small>✅ ${t("rs_resp")}: <b>${esc(g.correcta)}</b></small>` : `<small>🔒 ${t("rs_resp")}: Premium</small>`) : ""}</div>`;
}
function rsExtra(d, prem, bloqueo) {
  let h = "";
  const sub = d.subtemas || [];
  if (sub.length) {
    const vis = prem ? sub : sub.slice(0, 8);
    h += `<section class="sec panel" style="border-color:var(--teal)"><h2 style="margin-top:0">🎯 ${t("rs_prob")}</h2><p class="sub">${t("rs_prob_sub")}</p>
     <div style="overflow:auto"><table class="t"><thead><tr><th>#</th><th>${t("tema")}</th><th>%</th><th>${t("rs_preg")}</th></tr></thead><tbody>
     ${vis.map((x, i) => `<tr><td>${i + 1}</td><td><b>${esc(x.concepto.charAt(0).toUpperCase() + x.concepto.slice(1))}</b><br><small style="color:var(--mut)">${esc(temaT(x.tema))}</small></td><td style="min-width:170px"><div class="barra"><i style="width:${x.pct}%"></i></div><small><b>${x.pct}%</b> · ${t("rs_salio")} ${x.salio} ${t("rs_de")} ${x.de} ${t("rs_anios")}</small></td><td>${x.preguntas}</td></tr>`).join("")}
     </tbody></table></div>${prem || sub.length <= 8 ? "" : `<p style="text-align:center"><a class="btn gold" href="#/planes">⭐ ${t("rs_ver_todo")} (${sub.length})</a></p>`}</section>`;
  }
  const rep = d.repetidas || [];
  if (rep.length) {
    h += `<section class="sec panel"><h2 style="margin-top:0">🔁 ${t("rs_rep")}</h2><p class="sub">${t("rs_rep_sub")}</p>
     ${(prem ? rep.slice(0, 40) : rep.slice(0, 3)).map((g, i) => rsPreg(g, i, prem, true)).join("")}
     ${prem ? "" : `<p style="text-align:center"><a class="btn gold" href="#/planes">⭐ ${t("rs_ver_todo")} (${rep.length})</a></p>`}</section>`;
  }
  const dt = d.datos;
  if (dt) {
    h += `<section class="sec panel"><h2 style="margin-top:0">📈 ${t("rs_datos")}</h2><div class="grid g4">
     <div class="stat"><b>${dt.media_preguntas}</b><span>${t("rs_media")}</span></div>
     <div class="stat"><b>${dt.negativas_pct}%</b><span>${t("rs_neg")}</span></div>
     ${Object.entries(dt.reparto_correctas || {}).map(([k, v]) => `<div class="stat"><b>${v}%</b><span>${t("rs_resp")}: ${esc(k)}</span></div>`).join("")}</div></section>`;
  }
  const ofi = d.oficiales || [];
  if ((d.simulacro || []).length || ofi.length) {
    h += `<section class="sec panel" style="border-color:var(--gold)"><h2 style="margin-top:0">⬇️ ${t("rs_desc")}</h2>
     ${(d.simulacro || []).length ? `<div class="note info"><b>📝 ${t("rs_sim")}</b> (${d.simulacro.length} ${t("rs_preg")})<br><small>${t("rs_sim_sub")}</small><br>${prem ? `<a class="btn pri" style="margin-top:8px" href="#/simulacro/${d.id}">⬇️ ${t("m_simulacro")}</a>` : `<a class="btn gold" style="margin-top:8px" href="#/planes">🔒 ${t("pl_btn_prem")}</a>`}</div>` : ""}
     ${ofi.length ? `<h3>📚 ${t("rs_ofi")}</h3>${prem ? `<div class="tabs">${ofi.slice().reverse().map(o => `<a class="chip" href="${esc(o.examen)}" target="_blank" rel="noopener">📄 ${esc(o.anio)} ${esc(o.conv || "")}</a>${o.respuestas ? `<a class="chip" href="${esc(o.respuestas)}" target="_blank" rel="noopener">✅ ${t("rs_ofi_resp")} ${esc(o.anio)}</a>` : ""}`).join("")}</div>` : `<p class="sub">${ofi.length} ${t("rs_anios")} · 🔒 Premium</p>`}` : ""}</section>`;
  }
  return h;
}
const PRACT = { id: null, i: 0, ok: 0, resp: null };
const unir = x => String(x || "").replace(/(\p{Ll})- (\p{Ll})/gu, "$1$2");
const LIBRES = 5;
function preguntasPractica(d) {
  const vistos = new Set();
  return (d.simulacro || []).concat(d.repetidas || []).filter(g => g.correcta && g.opciones && Object.keys(g.opciones).length >= 2 && !vistos.has(g.texto) && vistos.add(g.texto));
}
// Práctica de respuesta abierta (AP, ensayos, exámenes de desarrollo): pregunta oficial + corrección oficial del organismo de ese año
function preguntasAbiertas(d) {
  const resp = {}; (d.oficiales || []).forEach(o => { if (o.respuestas) resp[String(o.anio)] = { r: o.respuestas, e: o.examen }; });
  if (!Object.keys(resp).length) return [];
  const vistos = new Set();
  return (d.simulacro || []).concat(d.repetidas || []).filter(g => String(g.texto || "").length >= 40 && !String(g.texto).includes(" • ") && !vistos.has(g.texto) && vistos.add(g.texto))
    .map(g => { const y = (g.anios || []).map(a => String(a).slice(0, 4)).filter(a => resp[a]).sort().pop(); return y ? Object.assign({}, g, { anio: y, corr: resp[y].r, examenPDF: resp[y].e }) : null; })
    .filter(Boolean);
}
const nPractica = d => { const t1 = preguntasPractica(d).length; if (t1) return t1; const a = preguntasAbiertas(d).length; return a >= 5 ? a : 0; };
V.practica = id => {
  if (!RS.det[id]) { fetch("data/resumenes/" + id + ".json", { cache: "no-cache" }).then(r => r.json()).then(d => { RS.det[id] = d; render(); }).catch(() => { RS.det[id] = { error: 1 }; render(); }); return `<div class="empty">…</div>`; }
  const d = RS.det[id]; if (d.error) return V.nf();
  if (PRACT.id !== id) Object.assign(PRACT, { id, i: 0, ok: 0, resp: null });
  const abierta = !preguntasPractica(d).length && nPractica(d) > 0;
  const qs = abierta ? preguntasAbiertas(d) : preguntasPractica(d), prem = esPrem(), lim = prem ? qs.length : Math.min(LIBRES, qs.length);
  const cab = `<p><a href="#/resumen/${id}">← ${esc(en() ? d.asignatura_en : d.asignatura_es)}</a></p><h1>🎯 ${t("pr_t")}</h1><p class="sub">${t("pr_sub")}</p>`;
  if (!qs.length) return cab + `<div class="empty">—</div>`;
  if (PRACT.i >= lim) return cab + `<section class="panel" style="text-align:center;border-color:var(--gold)"><div style="font-size:34px">🏁</div><h2>${PRACT.ok} / ${lim} ${t("pr_aciertos")}</h2>
    ${prem ? "" : `<p><b>${t("pr_fin")}</b></p><p class="sub">${t("pr_fin_sub")}</p>${D.config.premium_pago ? `<a class="btn gold" href="${esc(pagoURL())}" rel="noopener">⭐ ${t("pl_btn_prem")} · ${esc(D.config.premium_precio || "")}${t("mes")}</a>` : ""}`}
    <p><button class="btn" data-pr-reset="1">↺ ${t("pr_rep")}</button></p></section>`;
  const g = qs[PRACT.i];
  if (abierta) {
    const E = en();
    return cab + `<section class="panel"><div class="meta"><span class="tag">${PRACT.i + 1} / ${lim}</span><span class="tag ok">${g.pct}% · ${t("rs_salio")} ${g.salio} ${t("rs_de")} ${g.de}</span><span class="tag">${esc(temaT(g.tema))}</span><span class="tag">✅ ${PRACT.ok}</span></div>
     <p class="sub">${E ? "Official free-response question. Answer it on paper first, then compare with the official scoring guidelines." : "Pregunta oficial de respuesta abierta. Respóndela primero en papel y luego compárala con la corrección oficial."}</p>
     <p style="font-size:17px;margin:14px 0"><b>${esc(unir(g.texto))}</b></p>
     ${PRACT.resp ? `<p><a class="btn" href="${esc(g.corr)}" target="_blank" rel="noopener">📄 ${E ? "Official scoring guidelines" : "Corrección oficial"} ${esc(g.anio)}</a> ${g.examenPDF ? `<a class="btn" href="${esc(g.examenPDF)}" target="_blank" rel="noopener">📝 ${E ? "Full official exam" : "Examen oficial completo"} ${esc(g.anio)}</a>` : ""}</p>
       <p>${E ? "Did your answer match the official scoring?" : "¿Tu respuesta coincide con la corrección oficial?"}</p><p style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn pri" data-pr-ab="ok">✅ ${E ? "Yes" : "Sí"}</button><button class="btn" data-pr-ab="mal">❌ ${E ? "Not yet" : "Todavía no"}</button></p>`
       : `<button class="btn pri" data-pr-ab="ver">👀 ${E ? "I've answered — show the official scoring" : "Ya la he respondido: ver la corrección oficial"}</button>`}
     <p><small style="color:var(--mut)">${esc((g.anios || []).map(convTxt).join(" · "))} · ${t("rs_fuente")}: ${esc(instT(d.institucion))}</small></p></section>`;
  }
  const ops = Object.entries(g.opciones).map(([k, v]) => {
    let cl = "";
    if (PRACT.resp) cl = k === g.correcta ? "ok" : (k === PRACT.resp ? "mal" : "");
    return `<li><button type="button" class="opcion ${cl}" data-pr-op="${esc(k)}" ${PRACT.resp ? "disabled" : ""}><b>${esc(k)}.</b> ${esc(unir(v))}</button></li>`;
  }).join("");
  return cab + `<section class="panel"><div class="meta"><span class="tag">${PRACT.i + 1} / ${lim}</span><span class="tag ok">${g.pct}% · ${t("rs_salio")} ${g.salio} ${t("rs_de")} ${g.de}</span><span class="tag">${esc(temaT(g.tema))}</span><span class="tag">✅ ${PRACT.ok}</span></div>
   <p style="font-size:17px;margin:14px 0"><b>${esc(unir(g.texto))}</b></p><ol class="ops practica">${ops}</ol>
   ${PRACT.resp ? `<p class="${PRACT.resp === g.correcta ? "bien" : "malmsg"}">${PRACT.resp === g.correcta ? "✅ " + t("pr_bien") : "❌ " + t("pr_mal") + " <b>" + esc(g.correcta) + "</b>."}</p><button class="btn pri" data-pr-sig="1">${t("pr_sig")} →</button>` : ""}
   <p><small style="color:var(--mut)">${esc((g.anios || []).join(" · "))} · ${t("rs_fuente")}: ${esc(instT(d.institucion))}</small></p></section>`;
};
// Simulacro de la entrevista oral de ciudadanía (regla oficial 2025: hasta 20 preguntas; aprueba con 12 aciertos, para con 9 fallos)
const ENT = { id: null, qs: [], i: 0, ok: 0, mal: 0, ver: false };
function preguntasOrales(d) {
  const vistos = new Set();
  return (d.simulacro || []).concat(d.repetidas || []).filter(g => String(g.texto || "").includes(" • ") && !vistos.has(g.texto) && vistos.add(g.texto))
    .map(g => { const p = String(g.texto).split(" • "); return { q: p[0].trim(), r: p.slice(1).map(x => x.trim()).filter(Boolean), tema: g.tema, anios: g.anios || [] }; });
}
V.entrevista = id => {
  if (!RS.det[id]) { fetch("data/resumenes/" + id + ".json", { cache: "no-cache" }).then(r => r.json()).then(d => { RS.det[id] = d; render(); }).catch(() => { RS.det[id] = { error: 1 }; render(); }); return `<div class="empty">…</div>`; }
  const d = RS.det[id]; if (d.error) return V.nf();
  if (ENT.id !== id) { const qs = preguntasOrales(d).sort(() => Math.random() - .5).slice(0, 20); Object.assign(ENT, { id, qs, i: 0, ok: 0, mal: 0, ver: false }); }
  const E = en();
  const cab = `<p><a href="#/resumen/${id}">← ${esc(E ? d.asignatura_en : d.asignatura_es)}</a></p><h1>🇺🇸 ${E ? "Citizenship interview simulator" : "Simulacro de la entrevista de ciudadanía"}</h1>
   <p class="sub">${E ? "Like the real 2025 civics test: the officer asks up to 20 questions out loud; you pass with 12 correct and the test stops at 9 wrong. Answer out loud, then check the official answer." : "Como la prueba oficial de 2025: el oficial hace hasta 20 preguntas en voz alta; apruebas con 12 aciertos y la prueba se para con 9 fallos. Responde en voz alta (en inglés, como en la entrevista) y mira la respuesta oficial."}</p>`;
  if (!ENT.qs.length) return cab + `<div class="empty">—</div>`;
  const fin = ENT.ok >= 12 || ENT.mal >= 9 || ENT.i >= ENT.qs.length;
  if (fin) {
    const aprobado = ENT.ok >= 12 || (ENT.i >= ENT.qs.length && ENT.ok / Math.max(1, ENT.i) >= .6);
    return cab + `<section class="panel" style="text-align:center;border-color:${aprobado ? "var(--teal)" : "var(--gold)"}"><div style="font-size:40px">${aprobado ? "🎉" : "📚"}</div>
     <h2>${aprobado ? (E ? "You would pass!" : "¡Aprobarías!") : (E ? "Not yet — keep practising" : "Todavía no — sigue practicando")}</h2>
     <p><b>${ENT.ok}</b> ${E ? "correct" : "aciertos"} · <b>${ENT.mal}</b> ${E ? "wrong" : "fallos"}</p>
     <p class="sub">${E ? "Premium gives you the full list of most likely questions with official answers and a printable PDF mock test." : "Con Premium tienes la lista completa de preguntas más probables con su respuesta oficial y un simulacro en PDF para imprimir."}</p>
     ${D.config.premium_pago ? `<a class="btn gold" href="${esc(pagoURL())}" rel="noopener">⭐ ${t("pl_btn_prem")} · ${esc(D.config.premium_precio || "")}${t("mes")}</a>` : ""}
     ${(() => { const u = "https://studyanalytic.com/" + (E ? "us/us-citizenship-test-questions.html" : "es-us/preguntas-examen-ciudadania-americana.html"), m = (E ? `I got ${ENT.ok} right in the free U.S. citizenship interview simulator. Try it: ` : `Saqué ${ENT.ok} aciertos en el simulacro gratis de la entrevista de ciudadanía americana. Pruébalo: `) + u;
       return `<p style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap"><a class="btn" href="https://wa.me/?text=${encodeURIComponent(m)}" target="_blank" rel="noopener">💬 WhatsApp</a><a class="btn" href="https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(u)}" target="_blank" rel="noopener">📘 Facebook</a></p>`; })()}
     <p><button class="btn" data-ent-reset="1">↺ ${E ? "New interview" : "Otra entrevista"}</button> <a class="btn" href="#/resumen/${id}">📑 ${E ? "Topic summary" : "Resumen por temas"}</a></p>
     <p><small style="color:var(--mut)">${E ? "Practice only. Official questions and answers from USCIS; check uscis.gov for your version (2008 or 2025)." : "Solo práctica. Preguntas y respuestas oficiales de USCIS; confirma en uscis.gov qué versión te toca (2008 o 2025)."}</small></p></section>`;
  }
  const g = ENT.qs[ENT.i];
  return cab + `<section class="panel"><div class="meta"><span class="tag">${E ? "Question" : "Pregunta"} ${ENT.i + 1}</span><span class="tag ok">✅ ${ENT.ok} / 12</span><span class="tag">❌ ${ENT.mal} / 9</span><span class="tag">${esc(temaT(g.tema))}</span></div>
   <p style="font-size:20px;margin:16px 0" lang="en"><b>${esc(g.q)}</b></p>
   ${ENT.ver ? `<div class="sec note info"><b>${E ? "Official answers (any one is valid unless the question asks for more):" : "Respuestas oficiales (vale cualquiera, salvo que la pregunta pida más de una):"}</b><ul lang="en">${g.r.slice(0, 12).map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
     <p>${E ? "Did you get it right?" : "¿La acertaste?"}</p><div class="cta" style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn pri" data-ent-ok="1">✅ ${E ? "Yes" : "Sí"}</button><button class="btn" data-ent-mal="1">❌ ${E ? "No" : "No"}</button></div>`
     : `<button class="btn pri" data-ent-ver="1">👀 ${E ? "Show official answer" : "Ver respuesta oficial"}</button>`}
   <p><small style="color:var(--mut)">${esc(g.anios.map(convTxt).join(" · "))} · ${t("rs_fuente")}: USCIS</small></p></section>`;
};
document.addEventListener("click", ev => {
  const c = s => ev.target.closest && ev.target.closest(s);
  if (c("[data-ent-ver]")) { ENT.ver = true; render(); return; }
  if (c("[data-ent-ok]") || c("[data-ent-mal]")) { if (c("[data-ent-ok]")) ENT.ok++; else ENT.mal++; ENT.i++; ENT.ver = false; render(); scrollTo(0, 0); return; }
  if (c("[data-ent-reset]")) { ENT.id = null; render(); }
});
document.addEventListener("click", ev => {
  const op = ev.target.closest && ev.target.closest("[data-pr-op]");
  if (op && !PRACT.resp) { const d = RS.det[PRACT.id]; const g = preguntasPractica(d)[PRACT.i]; PRACT.resp = op.dataset.prOp; if (PRACT.resp === g.correcta) PRACT.ok++; render(); return; }
  const ab = ev.target.closest && ev.target.closest("[data-pr-ab]");
  if (ab) { const v = ab.getAttribute("data-pr-ab"); if (v === "ver") PRACT.resp = "ver"; else { if (v === "ok") PRACT.ok++; PRACT.i++; PRACT.resp = null; scrollTo(0, 0); } render(); return; }
  if (ev.target.closest && ev.target.closest("[data-pr-sig]")) { PRACT.i++; PRACT.resp = null; render(); scrollTo(0, 0); return; }
  if (ev.target.closest && ev.target.closest("[data-pr-reset]")) { Object.assign(PRACT, { i: 0, ok: 0, resp: null }); render(); }
});
V.simulacro = id => {
  if (!RS.det[id]) { fetch("data/resumenes/" + id + ".json", { cache: "no-cache" }).then(r => r.json()).then(d => { RS.det[id] = d; render(); }).catch(() => { RS.det[id] = { error: 1 }; render(); }); return `<div class="empty">…</div>`; }
  const d = RS.det[id]; if (d.error) return V.nf();
  if (!esPrem()) return `<section class="panel" style="text-align:center;border-color:var(--gold)"><div style="font-size:34px">🔒</div><h2>⭐ ${t("rs_sim")}</h2><p class="sub">${t("rs_prem_sub")}</p><a class="btn gold" href="#/planes">${t("pl_btn_prem")}</a></section>`;
  const qs = d.simulacro || [];
  return `<div class="simulacro"><div class="no-print" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px"><a class="btn" href="#/resumen/${id}">← ${esc(en() ? d.asignatura_en : d.asignatura_es)}</a><button class="btn pri" onclick="window.print()">🖨 ${t("rs_imprimir")}</button></div>
   <section class="panel"><div style="display:flex;align-items:center;gap:12px"><img src="img/logo.svg" width="44" height="44" alt=""><div><b>STUDY ANALYTIC</b><br><small>studyanalytic.com</small></div></div>
    <h1>${t("rs_sim")}: ${esc(en() ? d.asignatura_en : d.asignatura_es)}</h1>
    <p>${esc(d.institucion)} · ${(d.convocatorias || []).length} ${t("rs_conv")} (${esc((d.convocatorias || []).slice(0, 1).concat((d.convocatorias || []).slice(-1)).join(" – "))})</p>
    ${qs.map((g, i) => rsPreg(g, i, true, false)).join("")}
    <h2 style="page-break-before:always">✅ ${t("rs_solucion")}</h2><div class="grid g4">${qs.map((g, i) => `<div><b>${i + 1}.</b> ${esc(g.correcta || "—")}</div>`).join("")}</div>
    <p><small style="color:var(--mut)">${t("rs_fuente")}: ${esc(instT(d.institucion))} ${d.fuente ? "· " + esc(d.fuente) : ""}. ${t("rs_aviso")}</small></p></section></div>`;
};
V.estadisticas = () => {
  const fr = D.frecuencias.examenes || {}; const ids = Object.keys(fr);
  return `<section class="panel"><h1 style="margin-top:0">📊 ${t("est_t")}</h1><p class="sub">${t("est_sub")}</p>
   ${ids.length ? ids.map(id => { const e = exById(id); return `<div class="sec"><h2>${esc(e ? exName(e) : id)}</h2>${rankingTabla(fr[id])}</div>`; }).join("") : `<div class="empty">${t("est_vacio")}</div>`}</section>
   <section class="sec"><h2>${t("m_examenes")}</h2><div class="grid g4">${EXP().map(exCard).join("")}</div></section>`;
};

V.calendario = () => {
  const conf = D.proximas.fechas || [];
  const p = P.cur(); const mias = p ? (p.mis || []).filter(m => m.fecha).sort((a, b) => a.fecha.localeCompare(b.fecha)) : [];
  const hoyD = new Date(); hoyD.setHours(0, 0, 0, 0);
  const dias = f => Math.round((new Date(f + "T00:00:00") - hoyD) / 864e5);
  return `<section class="panel"><h1 style="margin-top:0">🗓 ${t("cal_t")}</h1><p class="sub">${t("cal_sub")}</p>
   ${mias.length ? `<h2>${t("cal_mis")}</h2><table class="t"><tbody>${mias.map(m => { const e = exById(m.examen); const d = dias(m.fecha); return `<tr><td><b>${esc(m.fecha)}</b></td><td>${esc(e ? exName(e) : m.examen)}</td><td>${esc(t(m.estado || "e_pre"))}</td><td>${d === 0 ? t("hoy_d") : d > 0 ? d + " " + t("dias") : ""}</td></tr>`; }).join("")}</tbody></table>` : ""}
   <h2>✅ ${t("cal_conf")}</h2>${conf.length ? `<table class="t"><tbody>${conf.map(f => { const e = exById(f.examen); return `<tr><td><b>${esc(f.fecha)}</b></td><td>${esc(e ? exName(e) : f.examen)}</td><td>${esc(f.tipo || "")}</td><td>${f.dias >= 0 ? f.dias + " " + t("dias") : ""}</td><td><a href="${esc(f.fuente)}" target="_blank" rel="noopener">${t("oficial")} ↗</a></td></tr>`; }).join("")}</tbody></table>` : `<div class="empty">${t("cal_hab")}</div>`}
   <h2>${t("cal_hab")}</h2><div style="overflow:auto"><table class="t"><thead><tr><th>${t("examen")}</th><th>${t("pais")}</th><th>${t("periodo")}</th><th>${t("org")}</th><th></th></tr></thead><tbody>
   ${EXP().map(e => `<tr><td><a href="#/examen/${e.id}"><b>${esc(exName(e))}</b></a></td><td>${e.pais === "ES" ? "🇪🇸" : "🇺🇸"}</td><td>${esc(en() ? e.periodo_en : e.periodo_es)}</td><td>${esc(e.org)}</td><td><a href="${esc(e.url)}" target="_blank" rel="noopener">↗</a></td></tr>`).join("")}</tbody></table></div></section>`;
};

V.guias = () => { const g = D.guias || [];
  return `<h1>📘 ${t("gu_t")}</h1><p class="sub" style="color:var(--mut)">${t("gu_sub")}</p>${g.length ? `<div class="grid g3">${g.map(x => `<article class="card"><div class="meta"><span class="tag">${esc(x.fecha)}</span></div><h3><a href="${esc(x.url)}">${esc(x.titulo)}</a></h3><p>${esc(x.resumen)}</p><div style="margin-top:auto"><a class="btn sm" href="${esc(x.url)}">${t("gu_leer")} →</a></div></article>`).join("")}</div>` : `<div class="empty">${t("gu_sub")}</div>`}`; };
const GRUPO_EN = { "Ciudadanía y nacionalidad": "Citizenship and naturalization", "PAU por comunidad": "University entrance exam (PAU) by region", "Mayores de 25, 40 y 45": "University access for adults over 25, 40 and 45", "Admisión en EE. UU.": "US admissions", "Acceso a FP": "Vocational training (FP) entrance", "Universidades a distancia y online": "Distance and online universities", "Acceso a posgrado y escuelas profesionales": "Graduate and professional school admissions", "Exámenes de admisión (SAT, ACT, AP…)": "Admission tests (SAT, ACT, AP…)", "Equivalencia de secundaria": "High school equivalency", "Pruebas libres (ESO y Bachillerato)": "Open exams for secondary diplomas (ESO and Bachillerato)" };
const grupoNom = g => en() ? (GRUPO_EN[g] || g) : g;
function agrupado(lista, titulo, sub, icono) {
  const paises = [...new Set(lista.map(e => e.pais))];
  return `<h1>${icono} ${titulo}</h1><p class="sub" style="color:var(--mut)">${sub}</p>
   <div class="tabs">${paises.map(p => `<a class="chip" href="javascript:void(0)" onclick="document.getElementById('p-${p}').scrollIntoView({behavior:'smooth'})">${esc(paisNom(p))} (${lista.filter(e => e.pais === p).length})</a>`).join("")}</div>
   ${paises.map(p => { const xs = lista.filter(e => e.pais === p); const grupos = [...new Set(xs.map(e => e.grupo || t("otros")))];
     return `<section class="sec panel" id="p-${p}"><h2 style="margin-top:0">${esc(paisNom(p))}</h2>${grupos.map(g => `<div class="grupo"><h3>${esc(grupoNom(g))}</h3><div class="grid g3">${xs.filter(e => (e.grupo || t("otros")) === g).map(exCard).join("")}</div></div>`).join("")}</section>`; }).join("")}`;
}
V.acceso = () => agrupado(EXP().filter(e => e.cat === "acceso" || e.cat === "fp").map(e => Object.assign({ grupo: e.cat === "fp" ? "Acceso a FP" : (e.pais === "US" ? "Admisión en EE. UU." : "Pruebas oficiales de acceso") }, e)), t("ac_t"), t("ac_sub"), "🎓");
V.ciudadania = () => agrupado(EXP().filter(e => e.cat === "ciudadania"), t("ci_t"), t("ci_sub"), "🛂");
function bannerIdiomas() {
  const u = D.config.web_idiomas; if (!u) return "";
  return `<section class="sec panel banner-idiomas"><div style="font-size:34px">🌍</div><div style="flex:1;min-width:240px"><b style="font-size:18px">${t("idi_t")}</b><br><span style="color:var(--mut)">${t("idi_sub")}</span></div><a class="btn pri" href="${esc(u)}" target="_blank" rel="noopener">${t("idi_btn")} ↗</a></section>`;
}
V.universidades = () => {
  const U = (D.catalogo.universidades || []).filter(x => !PAIS || x.pais === PAIS);
  const grupo = (pais, tipo, tit) => { const xs = U.filter(x => x.pais === pais && x.tipo === tipo); return xs.length ? `<h3>${tit}</h3><div class="grid g3">${xs.map(x => `<article class="card"><h3><a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.n)} ↗</a></h3><p>${esc(en() ? x.en : x.es)}</p></article>`).join("")}</div>` : ""; };
  const bloque = (pais, tit) => { if (PAIS && PAIS !== pais) return ""; const ex = EX().filter(e => e.pais === pais && e.cat === "acceso");
    return `<section class="sec panel"><h2 style="margin-top:0">${tit}</h2>${ex.length ? `<h3>${t("uni_ex")}</h3><div class="grid g3">${ex.map(exCard).join("")}</div>` : ""}
     ${grupo(pais, "portal", t("uni_portal"))}${grupo(pais, "buscador", t("uni_buscador"))}${grupo(pais, "ayudas", t("uni_ayudas"))}${grupo(pais, "universidad", t("uni_univ"))}</section>`; };
  return `<h1>🎓 ${t("uni_t")}</h1><p class="sub" style="color:var(--mut)">${t("uni_sub")}</p>${bloque("ES", "🇪🇸 " + t("pais_es"))}${bloque("US", "🇺🇸 " + t("pais_us"))}
   <section class="sec"><h2>🧭 ${t("m_carreras")}</h2><div class="grid g3">${(D.catalogo.carreras || []).slice(0, 6).map(carreraCard).join("")}</div><p><a class="btn" href="#/carreras">${t("ver_todos")} →</a></p></section>`;
};
V.carreras = () => `<h1>🧭 ${t("car_t")}</h1><p class="sub" style="color:var(--mut)">${t("car_sub")}</p><div class="grid g3">${(D.catalogo.carreras || []).map(carreraCard).join("")}</div>`;

V.cursos = () => {
  const q = qs(); const g = q.g || "", ar = q.a || "";
  const areas = [...new Set((D.catalogo.cursos || []).map(c => c.area))];
  const AN = {todas:["General","General"],sanidad:["Sanidad","Health"],psicologia:["Psicología","Psychology"],informatica:["Tecnología","Technology"],ade:["Empresa","Business"],idiomas:["Idiomas","Languages"],acceso:["Acceso","Admissions"]};
  const u = (gg, aa) => "#/cursos?" + [gg ? "g=" + gg : "", aa ? "a=" + aa : ""].filter(Boolean).join("&");
  const lista = (D.catalogo.cursos || []).filter(c => (!g || c.gratis === g || (g === "si" && c.gratis === "mixto")) && (!ar || c.area === ar || c.area === "todas"));
  return `<h1>📚 ${t("cur_t")}</h1><p class="sub" style="color:var(--mut)">${t("cur_sub")}</p>
   <div class="tabs"><a class="chip ${!g ? "on" : ""}" href="${u("", ar)}">${t("todas")}</a><a class="chip ${g === "si" ? "on" : ""}" href="${u("si", ar)}">${t("gratis")}</a><a class="chip ${g === "pago" ? "on" : ""}" href="${u("pago", ar)}">${t("pago")}</a></div>
   <div class="tabs"><span style="color:var(--mut);align-self:center">${t("area_t")}:</span><a class="chip ${!ar ? "on" : ""}" href="${u(g, "")}">${t("todas")}</a>${areas.filter(a => a !== "todas").map(a => `<a class="chip ${ar === a ? "on" : ""}" href="${u(g, a)}">${esc((AN[a] || [a, a])[en() ? 1 : 0])}</a>`).join("")}</div>
   ${ar === "idiomas" ? bannerIdiomas() : ""}<div class="grid g4">${lista.map(cursoCard).join("")}</div>`;
};

const RUTAS = [
 {id:"sanidad",ico:"🩺",es:"Sanidad",en:"Healthcare",areas:["sanidad"],ex:["mir","eir","fir","usmle","nclex"]},
 {id:"psicologia",ico:"🧠",es:"Psicología y salud mental",en:"Psychology & mental health",areas:["psicologia","sanidad"],ex:["pir","eppp","nce","abpn"]},
 {id:"tecnologia",ico:"💻",es:"Tecnología",en:"Technology",areas:["informatica"],ex:["fe-pe"]},
 {id:"idiomas",ico:"🌍",es:"Idiomas",en:"Languages",areas:["idiomas"],ex:["cambridge","toefl","ielts","dele","aptis"]},
 {id:"publico",ico:"🏛️",es:"Empleo público",en:"Public sector",areas:["todas"],ex:["auxiliar-estado","administrativo-estado","policia-nacional","guardia-civil","justicia"]},
 {id:"empresa",ico:"📈",es:"Empresa y marketing",en:"Business & marketing",areas:["ade"],ex:["gmat","cpa","series7","hacienda"]}
];
V.curriculum = () => `<h1>🚀 ${t("cv_t")}</h1><p class="sub" style="color:var(--mut)">${t("cv_sub")}</p><div class="grid g2">
 ${RUTAS.map(r => { const cs = (D.catalogo.cursos || []).filter(c => r.areas.includes(c.area) && c.cert && c.gratis !== "pago").slice(0, 5); const xs = r.ex.map(exById).filter(Boolean).filter(e => !PAIS || e.pais === PAIS);
  return `<section class="panel"><h2 style="margin-top:0">${r.ico} ${esc(en() ? r.en : r.es)}</h2><h4>${t("cv_cursos")}</h4>
   ${cs.map(c => `<p>✓ <a href="${esc(c.url)}" target="_blank" rel="noopener"><b>${esc(c.n)}</b></a> ${gratisTag(c.gratis)}<br><small style="color:var(--mut)">${esc(en() ? c.en : c.es)}</small></p>`).join("") || `<p class="sub">—</p>`}
   <h4>${t("cv_ex")}</h4><div class="meta">${xs.map(e => `<a class="tag" href="#/examen/${e.id}">${e.pais === "ES" ? "🇪🇸" : "🇺🇸"} ${esc(exName(e))}</a>`).join("")}</div></section>`; }).join("")}</div>`;

V.planes = () => `<section style="text-align:center"><h1>${t("pl_t")}</h1><p class="sub" style="color:var(--mut)">${t("pl_sub")}</p></section>
 <div class="plans">
  <div class="panel plan"><h2>${t("pl_free")}</h2><div class="price">0 €</div><ul>${t("pl_free_l").map(x => `<li>${x}</li>`).join("")}</ul><a class="btn" href="#/mi-espacio">${t("pl_btn_free")}</a></div>
  <div class="panel plan best"><div class="kicker">⭐ Premium</div><h2>${t("pl_prem")}</h2><div class="price" style="color:var(--gold)">${D.config.premium_precio ? esc(D.config.premium_precio) + `<small style="font-size:14px">${t("mes")}</small>` : "⭐"}</div><ul>${t("pl_prem_l").map(x => `<li>${x}</li>`).join("")}</ul>
   ${D.config.premium_pago ? `<a class="btn gold" href="${esc(pagoURL())}" rel="noopener">${t("pl_btn_prem")} · ${esc(D.config.premium_precio || "")}${t("mes")}</a>` : `<button class="btn gold" data-premium="1">${t("pl_btn_prem")}</button>`}${en() ? `<p><small style="color:var(--mut)">Billed in euros; your card converts it to dollars automatically. Cancel anytime from your Stripe receipt.</small></p>` : `<p><small style="color:var(--mut)">Se cancela cuando quieras desde el recibo de Stripe.</small></p>`}</div>
 </div>`;

/* ------------------------------------------------------------ Mi espacio */
V["mi-espacio"] = () => {
  if (qs().premium === "ok" && P.cur()) { P.update(x => { x.plan = "premium"; x.premium_desde = new Date().toISOString(); }); history.replaceState(null, "", "#/mi-espacio"); }
  const p = P.cur();
  if (!p) {
    const a = P.all();
    return `<div class="grid g2"><section class="panel"><h1 style="margin-top:0">${t("es_new")}</h1><p class="sub">${t("es_new_p")}</p>
     <form id="perfil-f"><div class="f"><label>${t("nombre")}</label><input name="nombre" required maxlength="60"></div>
     <div class="f"><label>${t("email")}</label><input name="email" type="email" required maxlength="120"></div>
     <div class="f"><label>${t("objetivo")}</label><select name="objetivo"><option value="">—</option>${EX().map(e => `<option value="${e.id}">${esc(exName(e))}</option>`).join("")}</select></div>
     <button class="btn pri">${t("crear")}</button></form></section>
     <section class="panel"><h2 style="margin-top:0">${t("perfiles")}</h2>${a.lista.length ? a.lista.map(x => `<p><b>${esc(x.nombre)}</b> · ${esc(x.email)} <button class="btn sm" data-cambiar="${x.id}">${t("cambiar")}</button></p>`).join("") : `<p class="sub">—</p>`}
     <div class="steps"><div>${t("paso3")}</div><div>${t("paso4")}</div></div></section></div>`;
  }
  const tab = qs().t || "resumen";
  const owner = P.isOwner();
  const tabs = ["resumen", "favs", "mis", "notas", "ajustes"].concat(owner ? ["panel"] : []);
  let body = "";
  if (tab === "resumen") {
    const prox = (p.mis || []).filter(m => m.fecha).sort((a, b) => a.fecha.localeCompare(b.fecha))[0];
    const obj = exById(p.objetivo);
    const tgBot = D.config.telegram_bot;
    body = `<div class="note info" style="margin-bottom:14px">📲 <b>${en() ? "Your personal Telegram alerts" : "Tus avisos personales en Telegram"}</b> — ${en() ? "dates, deadlines and new summaries for your exams, sent only to you." : "fechas, plazos y nuevos resúmenes de tus exámenes, solo para ti."}
     ${tgBot ? `<a class="btn sm pri" target="_blank" rel="noopener" href="https://t.me/${esc(tgBot)}?start=${encodeURIComponent(p.id)}">${en() ? "Connect Telegram" : "Conectar Telegram"}</a>` : `<span class="tag">${en() ? "Coming soon" : "Muy pronto"}</span>`}</div>
     <div class="grid g4"><div class="kpi"><b>${p.favs.length}</b><span>${t("t_favs")}</span></div><div class="kpi"><b>${(p.mis || []).length}</b><span>${t("t_mis")}</span></div>
     <div class="kpi"><b>${(p.mis || []).filter(m => m.estado === "e_apr").length}</b><span>${t("e_apr")}</span></div><div class="kpi"><b>${p.plan === "premium" ? "⭐" : "0 €"}</b><span>${t("plan")}: ${p.plan === "premium" ? t("pl_prem") : t("pl_free")}</span></div></div>
     ${obj ? `<div class="sec"><h3>🎯 ${t("objetivo")}</h3>${exCard(obj)}</div>` : ""}
     ${prox ? `<div class="sec note info">🗓 ${esc(prox.fecha)} · ${esc(exById(prox.examen) ? exName(exById(prox.examen)) : prox.examen)}</div>` : ""}
     ${p.plan !== "premium" ? `<div class="sec panel"><h3 style="margin-top:0">⭐ ${t("pl_prem")}</h3><ul>${t("pl_prem_l").slice(1).map(x => `<li>${x}</li>`).join("")}</ul><a class="btn gold" href="${esc(pagoURL())}">${t("pl_btn_prem")}${D.config.premium_precio ? " · " + esc(D.config.premium_precio) + t("mes") : ""}</a></div>` : `<div class="sec note info">⭐ ${t("prem_ok")}${D.config.telegram_es ? `<br><a href="${esc(en() && D.config.telegram_en ? D.config.telegram_en : D.config.telegram_es)}" target="_blank" rel="noopener">Telegram ↗</a>` : ""}</div>`}`;
  } else if (tab === "favs") {
    const ex = p.favs.filter(f => f.startsWith("ex:")).map(f => exById(f.slice(3))).filter(Boolean);
    const cu = p.favs.filter(f => f.startsWith("cu:")).map(f => (D.catalogo.cursos || []).find(c => c.n === f.slice(3))).filter(Boolean);
    const ca = p.favs.filter(f => f.startsWith("ca:")).map(f => (D.catalogo.carreras || []).find(c => c.id === f.slice(3))).filter(Boolean);
    body = ex.length + cu.length + ca.length ? `<div class="grid g3">${ex.map(exCard).join("")}${ca.map(carreraCard).join("")}${cu.map(cursoCard).join("")}</div>` : `<div class="empty">${t("favs_vacio")}</div>`;
  } else if (tab === "mis") {
    const est = ["e_ins", "e_pre", "e_hecho", "e_apr", "e_sus"];
    body = `<form id="mis-f" class="grid g4" style="align-items:end"><div class="f"><label>${t("examen")}</label><select name="examen" required>${EX().map(e => `<option value="${e.id}">${esc(exName(e))}</option>`).join("")}</select></div>
     <div class="f"><label>${t("fecha")}</label><input type="date" name="fecha"></div><div class="f"><label>${t("estado")}</label><select name="estado">${est.map(s => `<option value="${s}">${t(s)}</option>`).join("")}</select></div>
     <div class="f"><label>${t("nota")}</label><input name="nota" maxlength="20"></div><button class="btn pri" style="margin-bottom:10px">➕ ${t("guardar")}</button></form>
     ${(p.mis || []).length ? `<table class="t"><thead><tr><th>${t("examen")}</th><th>${t("fecha")}</th><th>${t("estado")}</th><th>${t("nota")}</th><th></th></tr></thead><tbody>${p.mis.map((m, i) => { const e = exById(m.examen); return `<tr><td><a href="#/examen/${m.examen}">${esc(e ? exName(e) : m.examen)}</a></td><td>${esc(m.fecha || "—")}</td><td>${esc(t(m.estado))}</td><td>${esc(m.nota || "—")}</td><td><button class="btn sm" data-mis-del="${i}">${t("borrar")}</button></td></tr>`; }).join("")}</tbody></table>` : `<div class="empty">${t("mis_vacio")}</div>`}`;
  } else if (tab === "notas") {
    body = `<div class="f"><textarea id="notas" rows="14" placeholder="${esc(t("notas_ph"))}">${esc(p.notas || "")}</textarea></div><button class="btn pri" id="notas-g">${t("guardar")}</button> <span id="notas-ok" style="color:var(--green)"></span>`;
  } else if (tab === "ajustes") {
    const a = P.all();
    body = `<div class="grid g2"><form id="ajustes-f" class="panel"><div class="f"><label>${t("nombre")}</label><input name="nombre" value="${esc(p.nombre)}"></div><div class="f"><label>${t("email")}</label><input name="email" type="email" value="${esc(p.email)}"></div>
     <div class="f"><label>${t("objetivo")}</label><select name="objetivo"><option value="">—</option>${EX().map(e => `<option value="${e.id}" ${p.objetivo === e.id ? "selected" : ""}>${esc(exName(e))}</option>`).join("")}</select></div><button class="btn pri">${t("guardar")}</button></form>
     <div class="panel"><h3 style="margin-top:0">${t("perfiles")}</h3>${a.lista.map(x => `<p>${x.id === a.activo ? "● " : ""}<b>${esc(x.nombre)}</b> · ${esc(x.email)} ${x.id !== a.activo ? `<button class="btn sm" data-cambiar="${x.id}">${t("cambiar")}</button>` : ""}</p>`).join("")}
     <p><button class="btn sm" data-nuevo="1">➕ ${t("nuevo")}</button> <button class="btn sm" data-borrar-perfil="1">🗑 ${t("borrar_perfil")}</button></p></div></div>`;
  } else if (tab === "panel" && owner) {
    body = panelHTML();
  }
  return `<section class="panel"><div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap"><div style="width:52px;height:52px;border-radius:14px;background:linear-gradient(135deg,var(--teal),var(--sky));display:grid;place-items:center;font:800 22px var(--font);color:#04111c">${esc((p.nombre || "?")[0].toUpperCase())}</div>
   <div><div class="kicker">${owner ? "👑 " + t("t_panel") : t("es_t")}</div><h1 style="margin:2px 0">${t("hola")}, ${esc(p.nombre)}</h1></div></div>
   <div class="tabs" style="margin-top:16px">${tabs.map(x => `<a class="chip ${tab === x ? "on" : ""}" href="#/mi-espacio?t=${x}">${t("t_" + x)}</a>`).join("")}</div>${body}</section>`;
};

function panelExtra() {
  const m = D.mantenimiento || {}, mj = D.mejoras || {}, cr = D.crecimiento || [];
  const u = cr[cr.length - 1] || {}, p0 = cr.length > 1 ? cr[0] : null;
  const mx = Math.max(1, ...cr.map(x => x.paginas || 0));
  return `<div class="grid g2 sec"><div class="panel"><h3 style="margin-top:0">🛠 ${t("mant_t")}</h3><p class="sub">${t("ultima")}: <b>${esc(m.ultima || "—")}</b> · ${m.revisiones || 0}</p>
    ${Object.entries(m.chequeos || {}).map(([k, v]) => `<div class="motor" style="margin:6px 0"><span class="dot ${String(v).startsWith("ok") || typeof v === "number" ? "ok" : "aviso"}"></span><div><b>${esc(k)}</b> · <small style="color:var(--mut)">${esc(v)}</small></div></div>`).join("")}
    <h4>${t("mant_rep")}</h4>${(m.reparaciones || []).length ? `<ul>${m.reparaciones.slice(0, 8).map(r => `<li><small>${esc(r.fecha)} · ${esc(r.texto)}</small></li>`).join("")}</ul>` : `<p style="color:var(--green)">${t("mant_ok")}</p>`}</div>
   <div class="panel"><h3 style="margin-top:0">📈 ${t("crec_t")}</h3><div class="kpis"><div class="kpi"><b>${u.paginas || 0}</b><span>${t("crec_pag")}${p0 ? ` (+${(u.paginas || 0) - (p0.paginas || 0)})` : ""}</span></div><div class="kpi"><b>${u.guias || 0}</b><span>${t("crec_gu")}</span></div><div class="kpi"><b>${u.calidad || 0}</b><span>${t("crec_cal")} /100</span></div><div class="kpi"><b>${u.enlaces_ok || 0}</b><span>${t("enlace_ok")}</span></div><div class="kpi"><b>${u.enlaces_extra || 0}</b><span>${t("crec_enl")}</span></div><div class="kpi"><b>${u.convocatorias || 0}</b><span>${t("crec_conv")}</span></div></div>
    <div style="display:flex;align-items:flex-end;gap:3px;height:80px;margin-top:14px">${cr.slice(-30).map(x => `<div title="${esc(x.fecha)}: ${x.paginas}" style="flex:1;background:linear-gradient(var(--teal),var(--sky));border-radius:3px 3px 0 0;height:${Math.max(4, (x.paginas || 0) / mx * 100)}%"></div>`).join("")}</div>
    <h4>${t("mej_t")}</h4><ol>${(mj.tareas || []).slice(0, 8).map(x => `<li><small><a href="#/examen/${esc(x.examen)}">${esc(x.nombre)}</a>: ${esc(x.tarea)}</small></li>`).join("")}</ol></div></div>`;
}
function panelHTML() {
  const s = D.status; const cfg = D.config;
  if (!s) return `<div class="empty">…</div>`;
  const act = s.motores.filter(m => m.estado === "ok").length;
  const pubs = D.publicaciones || [];
  const canales = [["Telegram ES", cfg.telegram_es], ["Telegram EN", cfg.telegram_en], ["Pinterest", (cfg.redes || {}).pinterest], ["Instagram", (cfg.redes || {}).instagram], ["Facebook", (cfg.redes || {}).facebook], ["TikTok", (cfg.redes || {}).tiktok], ["Cloudflare Analytics", cfg.cloudflare_token], ["Premium (pago)", cfg.premium_pago]];
  return `<p class="sub">${t("pan_sub")} · ${t("act")}: <b>${esc(s.actualizado)}</b></p>
   <div class="grid g4"><div class="kpi"><b>${act}/${s.motores.length}</b><span>${t("motores")} ${t("activos")}</span></div><div class="kpi"><b>${s.contenido.examenes}</b><span>${t("k_ex")}</span></div>
    <div class="kpi"><b>${s.contenido.cursos}</b><span>${t("k_cur")}</span></div><div class="kpi"><b>${pubs.length}</b><span>${t("pubs")}</span></div></div>
   <div class="grid g2 sec"><div class="panel"><h3 style="margin-top:0">⚙️ ${t("motores")}</h3>${s.motores.map(m => `<div class="motor" style="margin:10px 0"><span class="dot ${m.estado}"></span><div><b>${m.id}. ${esc(en() ? m.en : m.es)}</b><br><small style="color:var(--mut)">${esc(en() ? m.detalle_en : m.detalle)} · ${esc(m.hora)}</small></div></div>`).join("")}</div>
    <div class="panel"><h3 style="margin-top:0">📡 ${t("redes_t")}</h3>${canales.map(([n, v]) => `<div class="motor" style="margin:8px 0"><span class="dot ${v ? "ok" : "espera"}"></span><div><b>${n}</b> · <small style="color:var(--mut)">${v ? t("conectado") : t("pendiente")}</small></div></div>`).join("")}
     <h3>🛡 ${t("avisos")}</h3>${s.avisos.length ? `<ul>${s.avisos.map(a => `<li><small>${esc(a)}</small></li>`).join("")}</ul>` : `<p class="sub" style="color:var(--green)">${t("sin_avisos")}</p>`}</div></div>
   ${panelExtra()}
   <div class="panel sec"><h3 style="margin-top:0">🗞 ${t("pubs")}</h3><table class="t"><tbody>${pubs.slice(0, 10).map(x => `<tr><td>${esc(x.fecha)}</td><td>${x.examen ? esc(exName(x.examen)) : ""}</td><td>${x.curso ? esc(x.curso.n) : ""}</td><td>${x.carrera ? esc(en() ? x.carrera.en : x.carrera.es) : ""}</td></tr>`).join("")}</tbody></table>
   <p><a class="btn sm" href="feed.xml" target="_blank">RSS / Pinterest ↗</a></p></div>`;
}

V.nf = () => `<div class="panel" style="text-align:center"><h1>${t("nf")}</h1><a class="btn pri" href="#/inicio">${t("volver")}</a></div>`;

/* ------------------------------------------------------------ router */
const MENU = ["inicio", "resumenes", "examenes", "acceso", "ciudadania", "convocatorias", "universidades", "carreras", "cursos", "planes"];
const MAS = ["guias", "estadisticas", "calendario", "curriculum"];
function render() {
  const h = (location.hash.replace(/^#\/?/, "").split("?")[0] || "inicio").split("/");
  const ruta = h[0];
  document.documentElement.lang = L;
  ticker();
  $("#menu").innerHTML = MENU.map(m => `<a href="#/${m}" class="${m === ruta ? "on" : ""}">${t("m_" + m)}</a>`).join("") + `<details class="mas"><summary class="${MAS.includes(ruta) ? "on" : ""}">${t("m_mas")}</summary><div class="drop">${MAS.map(m => `<a href="#/${m}" class="${m === ruta ? "on" : ""}">${t("m_" + m)}</a>`).join("")}</div></details>`;
  $("#menu").querySelectorAll(".drop a").forEach(a => a.onclick = () => a.closest("details").removeAttribute("open"));
  $("#menu").querySelectorAll("a").forEach(a => a.addEventListener("click", cerrarMenu));
  if (innerWidth <= 1240) { const d = $("#menu .mas"); if (d) d.setAttribute("open", ""); }
  $("#lang").textContent = en() ? "ES" : "EN";
  const codigos = [...new Set(EX().map(e => e.pais))].sort((a, b) => (a === "ES" ? -2 : a === "US" ? -1 : 0) - (b === "ES" ? -2 : b === "US" ? -1 : 0) || paisNom(a).slice(3).localeCompare(paisNom(b).slice(3)));
  $("#pais").innerHTML = `<option value="">${en() ? "🌍 All countries" : "🌍 Todos los países"}</option>` + codigos.map(c => `<option value="${c}" ${PAIS === c ? "selected" : ""}>${esc(paisNom(c))} (${EX().filter(e => e.pais === c).length})</option>`).join("");
  const p = P.cur(); $("#cuenta-btn").textContent = p ? (P.isOwner() ? "👑 " : "👤 ") + p.nombre.split(" ")[0] : t("m_espacio");
  document.querySelectorAll("[data-t]").forEach(el => { el.textContent = t(el.dataset.t); });
  $("#pie-txt").textContent = t("pie");
  $("#bot-i").placeholder = t("buscar");
  const fn = V[ruta];
  $("#app").innerHTML = ruta === "practica" ? V.practica(h[1]) : ruta === "entrevista" ? V.entrevista(h[1]) : ruta === "simulacro" ? V.simulacro(h[1]) : ruta === "resumen" ? V.resumen(h[1]) : ruta === "examen" ? V.examen(h[1]) : ruta === "panel" ? (P.isOwner() ? `<section class="panel"><h1 style="margin-top:0">👑 ${t("pan_t")}</h1>${panelHTML()}</section>` : V["mi-espacio"]()) : fn ? fn() : V.nf();
  const titulo = { inicio: "", examen: (exById(h[1]) ? exName(exById(h[1])) : "") }[ruta];
  if (ruta !== "inicio" || localStorage.getItem("ea_lang")) document.title = (titulo !== undefined && titulo !== "" ? titulo : ruta !== "inicio" ? t("m_" + ruta) : "") + (ruta !== "inicio" ? " · " : "") + "Study Analytic" + (ruta === "inicio" ? (en() ? " · Official exams, careers & courses" : " · Exámenes oficiales, carreras y cursos") : "");
  bind();
}
function goFiltros() {
  const q = $("#fx-q").value.trim(), p = $("#fx-p").value, c = $("#fx-c").value;
  const parts = []; if (q) parts.push("q=" + encodeURIComponent(q)); if (p) parts.push("pais=" + p); if (c) parts.push("cat=" + c);
  history.replaceState(null, "", "#/examenes" + (parts.length ? "?" + parts.join("&") : "")); render();
  const i = $("#fx-q"); if (i) { i.focus(); i.setSelectionRange(i.value.length, i.value.length); }
}
function bind() {
  const cf = $("#conv-f"); if (cf) cf.onsubmit = ev => { ev.preventDefault(); location.hash = "#/convocatorias?q=" + encodeURIComponent($("#conv-q").value.trim()); };
  const hs = $("#home-s"); if (hs) hs.onsubmit = ev => { ev.preventDefault(); location.hash = "#/examenes?q=" + encodeURIComponent($("#home-q").value.trim()); };
  if ($("#fx-q")) { $("#fx-q").oninput = goFiltros; $("#fx-p").onchange = goFiltros; $("#fx-c").onchange = goFiltros; }
  document.querySelectorAll("[data-fav]").forEach(b => b.onclick = ev => { ev.preventDefault(); const [tp, id] = b.dataset.fav.split("|"); toggleFav(tp, id); });
  document.querySelectorAll("[data-mis]").forEach(b => b.onclick = () => {
    if (!P.cur()) { location.hash = "#/mi-espacio"; return; }
    P.update(p => { p.mis = p.mis || []; if (!p.mis.some(m => m.examen === b.dataset.mis)) p.mis.push({ examen: b.dataset.mis, fecha: "", estado: "e_pre", nota: "" }); });
    b.textContent = "✓ " + t("anadido");
  });
  const pf = $("#perfil-f"); if (pf) pf.onsubmit = ev => {
    ev.preventDefault(); const f = new FormData(pf); const a = P.all();
    const p = { id: "p" + Date.now().toString(36), nombre: f.get("nombre").trim(), email: f.get("email").trim(), objetivo: f.get("objetivo"), plan: "gratis", favs: [], mis: [], notas: "", creado: new Date().toISOString() };
    a.lista.push(p); a.activo = p.id; P.save(a); location.hash = "#/mi-espacio"; render();
  };
  const mf = $("#mis-f"); if (mf) mf.onsubmit = ev => { ev.preventDefault(); const f = new FormData(mf); P.update(p => { p.mis = p.mis || []; p.mis.push({ examen: f.get("examen"), fecha: f.get("fecha"), estado: f.get("estado"), nota: f.get("nota") }); }); render(); };
  document.querySelectorAll("[data-mis-del]").forEach(b => b.onclick = () => { P.update(p => p.mis.splice(+b.dataset.misDel, 1)); render(); });
  const ng = $("#notas-g"); if (ng) ng.onclick = () => { P.update(p => p.notas = $("#notas").value); $("#notas-ok").textContent = "✓ " + t("guardado"); };
  const af = $("#ajustes-f"); if (af) af.onsubmit = ev => { ev.preventDefault(); const f = new FormData(af); P.update(p => { p.nombre = f.get("nombre").trim() || p.nombre; p.email = f.get("email").trim() || p.email; p.objetivo = f.get("objetivo"); }); render(); };
  document.querySelectorAll("[data-cambiar]").forEach(b => b.onclick = () => { const a = P.all(); a.activo = b.dataset.cambiar; P.save(a); location.hash = "#/mi-espacio"; render(); });
  document.querySelectorAll("[data-nuevo]").forEach(b => b.onclick = () => { const a = P.all(); a.activo = null; P.save(a); render(); });
  document.querySelectorAll("[data-borrar-perfil]").forEach(b => b.onclick = () => { if (!confirm(t("borrar_perfil") + "?")) return; const a = P.all(); a.lista = a.lista.filter(x => x.id !== a.activo); a.activo = a.lista[0] ? a.lista[0].id : null; P.save(a); render(); });
  document.querySelectorAll("[data-premium]").forEach(b => b.onclick = () => {
    P.update(p => p.premium_interes = new Date().toISOString());
    const p = P.cur();
    $("#modal-c").innerHTML = `<h2 style="margin-top:0">⭐ ${t("pl_prem")}</h2><p>${t("prem_m")}</p><p><a class="btn gold" href="mailto:${esc(D.config.correo)}?subject=${encodeURIComponent("Study Analytic Premium")}&body=${encodeURIComponent((p ? p.nombre + " · " + p.email : ""))}">${t("prem_mail")}</a> <button class="btn" id="modal-x">OK</button></p>`;
    $("#modal").classList.add("open"); $("#modal-x").onclick = () => $("#modal").classList.remove("open");
  });
}

/* ------------------------------------------------------------ asistente */
function botAdd(html, quien) { const d = document.createElement("div"); d.className = "m " + (quien || "b"); d.innerHTML = html; $("#bot-msgs").appendChild(d); $("#bot-msgs").scrollTop = 1e9; }
function botContacto(tema) {
  const c = D.config.correo || "contacto@studyanalytic.com";
  const u = "mailto:" + c + "?subject=" + encodeURIComponent("Study Analytic · " + tema) + "&body=" + encodeURIComponent((P.cur() ? "Cuenta: " + P.cur().email + "\n" : "") + "\n");
  const tg = D.config.telegram_bot ? ` · <a href="https://t.me/${esc(D.config.telegram_bot)}" target="_blank" rel="noopener">Telegram</a>` : "";
  return `<a href="${u}">✉️ ${t("bot_escribir")}</a>${tg}`;
}
// Asistente que acompaña: reconoce el examen del que se habla, recuerda el contexto y guía el siguiente paso
const BOT = { examen: null };
function botExamen(n) {
  const xs = (RS.idx && RS.idx.asignaturas) || [];
  const alias = { "us-naturalization-test": "citizenship ciudadania naturalizacion naturalization civics uscis", "ube": "bar exam mbe abogacia", "ube-mee": "mee", "usmle": "usmle step", "lsat": "lsat", "gre": "gre", "toefl": "toefl", "ielts": "ielts", "act": "act", "mpre": "mpre" };
  let mejor = null, pm = 0;
  xs.forEach(a => {
    const claves = [a.id.replace(/-/g, " "), alias[a.id] || "", norm(a.asignatura_es || ""), norm(a.asignatura_en || "")].join(" ").split(/[^a-z0-9]+/).filter(w => w.length > 2 && !/^(exam|examen|test|prueba|the|del|las|los|and|questions|preguntas|free|response)$/.test(w));
    let pts = claves.reduce((t, w) => t + (new RegExp("\\b" + w + "\\b").test(n) ? (w.length > 4 ? 2 : 1) : 0), 0);
    if (pts && a.pais === "US" && (/americ|\\busa?\\b|uscis|estados unidos|united states|estadounidense/.test(n) || en() || PAIS === "US")) pts += 3;
    if (pts && a.pais && a.pais !== "US" && /americ|\\busa?\\b|uscis|estados unidos|united states|estadounidense/.test(n)) pts -= 3;
    if (pts > pm) { pm = pts; mejor = a; }
  });
  return pm >= 2 || (mejor && pm >= 1 && /^(usmle|lsat|gre|toefl|ielts|act|mpre|mir|eir|pir|fir|bir|qir)$/.test(mejor.id)) ? mejor : null;
}
function botGuiaExamen(a) {
  const E = en(), id = a.id, nom = esc(E ? a.asignatura_en : a.asignatura_es);
  const pintar = d => {
    const ts = (d.temas || []).filter(x => x.tema_es !== "Otros").slice(0, 3);
    const lista = ts.length ? `<br>${E ? "What comes up most" : "Lo que más sale"}:<br>${ts.map((x, i) => `${i + 1}. <b>${esc(temaT(x.tema_es, x.tema_en))}</b> · ${x.peso} %`).join("<br>")}` : "";
    const orales = typeof preguntasOrales === "function" && preguntasOrales(d).length >= 12;
    const pract = typeof nPractica === "function" && nPractica(d);
    botAdd(`📘 <b>${nom}</b>${lista}<br><br>${E ? "Your next step" : "Tu siguiente paso"}:<br>
      <a href="#/resumen/${id}">📑 ${E ? "Free summary by topic" : "Resumen gratis por temas"}</a>
      ${orales ? `<br><a href="#/entrevista/${id}">🇺🇸 ${E ? "Interview simulator (free)" : "Simulacro de la entrevista (gratis)"}</a>` : ""}
      ${pract ? `<br><a href="#/practica/${id}">🎯 ${E ? "Practise official questions" : "Practicar preguntas oficiales"}</a>` : ""}
      ${D.config.premium_pago ? `<br><a href="${esc(pagoURL())}" rel="noopener">⭐ ${E ? "Premium: full probability list + PDF mock exam" : "Premium: lista completa de probabilidades + simulacro en PDF"}</a>` : ""}`);
  };
  if (RS.det[id] && !RS.det[id].error) return pintar(RS.det[id]);
  fetch("data/resumenes/" + id + ".json", { cache: "no-cache" }).then(r => r.json()).then(d => { RS.det[id] = d; pintar(d); }).catch(() => botAdd(`📑 <a href="#/resumen/${id}">${nom}</a>`));
}
function botResponder(q) {
  const n = norm(q);
  if (!RS.idx) { cargaRS().then(() => botResponder(q)); return; }
  const E = en();
  if (/dolar|dollar|usd|euro|moneda|currency|conver/.test(n)) return botAdd(E ? "Premium is billed in euros (€5/month). Your card converts it to dollars automatically at your bank's rate — about $5–6. No extra steps, and you can cancel anytime." : "Premium se cobra en euros (5 €/mes). Tu tarjeta lo convierte sola a dólares al cambio de tu banco (unos 5–6 $). No tienes que hacer nada más y puedes cancelar cuando quieras.");
  if (/segur|safe|secure|confi|trust|legit|estafa|scam/.test(n)) return botAdd(E ? "Payments go through Stripe, the same checkout used by Amazon and Google. We never see your card. Study Analytic belongs to Community16 LLC (Albuquerque, New Mexico, USA)." : "El pago va por Stripe, la misma pasarela que usan Amazon o Google. Nunca vemos tu tarjeta. Study Analytic es de Community16 LLC (Albuquerque, Nuevo México, EE. UU.).");
  if (/empie|empez|comienz|start|begin|primer paso|first step|como funciona|how does it work/.test(n)) return botAdd(E ? `Three steps:<br>1. Pick your exam and open its <a href="#/resumenes">free summary</a>: topics ranked by how often they come up.<br>2. Practise the official questions of the top topics.<br>3. If you want everything (probabilities, all repeated questions, PDF mock exam), go Premium.<br>Tell me your exam and I'll take you there.` : `Tres pasos:<br>1. Elige tu examen y abre su <a href="#/resumenes">resumen gratis</a>: temas ordenados por lo que más sale.<br>2. Practica las preguntas oficiales de los temas que más pesan.<br>3. Si lo quieres todo (probabilidades, todas las preguntas repetidas y simulacro en PDF), pásate a Premium.<br>Dime tu examen y te llevo.`);
  const ex = botExamen(n);
  if (ex) { BOT.examen = ex; return botGuiaExamen(ex); }
  if (BOT.examen && /(y )?(cuanto|cuesta|precio|price|cost|how much)/.test(n) && n.length < 40) return botAdd((E ? `For ${esc(BOT.examen.asignatura_en)}: the summary and practice are free; Premium is €5/month and includes the full probability list and a PDF mock exam.` : `Para ${esc(BOT.examen.asignatura_es)}: el resumen y la práctica son gratis; Premium cuesta 5 €/mes e incluye la lista completa de probabilidades y un simulacro en PDF.`) + (D.config.premium_pago ? `<br><a href="${esc(pagoURL())}" rel="noopener">⭐ ${t("pl_btn_prem")}</a>` : ""));
  if (/persona|humano|agente|soporte|ayuda urgente|contact|human|person|support|queja|complaint/.test(n)) return botAdd(`${t("bot_humano")}<br>${botContacto("Ayuda")}`);
  if (/cancel|baja|darme de baja|unsubscribe/.test(n)) return botAdd(`${t("bot_cancel")}<br>${botContacto("Cancelar suscripción")}`);
  if (/reembols|devoluc|devolver|refund|money back/.test(n)) return botAdd(`${t("bot_reemb")}<br>${botContacto("Devolución")}`);
  if (/no funciona|error|fall|cobrad|cargo|factura|invoice|charged|not working|payment failed/.test(n)) return botAdd(`${t("bot_pago")}<br>${botContacto("Pago")}`);
  if (/porcentaje|probabilidad|como se calcula|calcul|percent|probabil|how is/.test(n)) return botAdd(`${t("bot_calc")}<br><a href="#/resumenes">${t("m_resumenes")} →</a>`);
  if (/privacidad|datos personales|privacy|my data|gdpr|rgpd/.test(n)) return botAdd(`${t("bot_priv")}<br><a href="legal.html">${t("privacidad")} →</a>`);
  if (/premium|precio|price|pago|pagar|plan|telegram|suscrip|subscri/.test(n)) return botAdd(`${t("bot_plan")}<br><a href="#/planes">${t("m_planes")} →</a>${D.config.premium_pago ? ` · <a href="${esc(pagoURL())}" rel="noopener">⭐ ${t("pl_btn_prem")}</a>` : ""}`);
  if (/mi espacio|perfil|favorit|anot|apunt|mis examenes|my space|profile|notes/.test(n)) return botAdd(`${t("bot_mis")}<br><a href="#/mi-espacio">${t("m_espacio")} →</a>`);
  if (/^(hola|buenas|hello|hi|hey)\b/.test(n)) return botAdd(t("bot_hola"));
  const stop = new Set("de del la el los las un una para por que como con en y o a mi me quiero saber sobre ser hacer llegar puedo the of for to in and how what is are i want about become be can curso cursos course courses examen examenes exam exams eeuu usa ee uu estados unidos espana spain gratis free".split(" "));
  const ws = n.split(/[^a-z0-9]+/).filter(w => w.length > 1 && !stop.has(w)).map(w => w.length > 6 ? w.slice(0, 6) : w);
  const pais = /eeuu|ee uu|usa|estados unidos|united states|america/.test(n) ? "US" : /espana|spain/.test(n) ? "ES" : "";
  const quiereCurso = /curso|course|gratis|free|certific|curriculum|cv/.test(n);
  const sc = txt => { const s = norm(txt); return ws.reduce((a, w) => a + (s.includes(w) ? (w.length > 3 ? 2 : 1) : 0), 0); };
  const res = [];
  EX().forEach(e => { const s = sc([e.id, e.nombre, e.en, e.org, e.nivel, catById(e.cat).es, catById(e.cat).en, (e.carreras || []).join(" ")].join(" ")); if (s && (!pais || e.pais === pais)) res.push({ s: s + (quiereCurso ? 0 : 1) + (pais ? 1 : 0), h: `🎓 <a href="#/examen/${e.id}"><b>${esc(exName(e))}</b></a><small> · ${esc(e.org)} · ${esc(en() ? e.periodo_en : e.periodo_es)}</small>` }); });
  (D.catalogo.carreras || []).forEach(k => { const s = sc([k.id, k.es, k.en, k.ruta_es, k.ruta_en].join(" ")); if (s) res.push({ s: s + 1, h: `🧭 <a href="#/carreras"><b>${esc(en() ? k.en : k.es)}</b></a><small> · ${esc(en() ? k.ruta_en : k.ruta_es)}</small>` }); });
  (D.catalogo.cursos || []).forEach(c => { const s = sc([c.n, c.es, c.en, c.area].join(" ")) + (quiereCurso && /gratis|free/.test(n) && c.gratis === "si" ? 1 : 0); if (s) res.push({ s: s + (quiereCurso ? 2 : 0), h: `📚 <a href="${esc(c.url)}" target="_blank" rel="noopener"><b>${esc(c.n)}</b></a><small> · ${esc(en() ? c.en : c.es)}</small>` }); });
  if (!res.length && quiereCurso) return botAdd(`${t("cur_t")}<br><a href="#/cursos?g=si">${t("gratis")} →</a><br><a href="#/curriculum">${t("cv_t")} →</a>`);
  if (!res.length) return botAdd(t("bot_nada"));
  res.sort((a, b) => b.s - a.s);
  botAdd(`${t("bot_enc")}<br>${res.slice(0, 5).map(r => r.h).join("<br>")}`);
}
function botInit() {
  const rapidos = () => (en() || PAIS === "US") ? (en() ? ["Citizenship interview practice", "What comes up most in the USMLE?", "How do I start?", "Can I pay in dollars?", "Talk to a person"] : ["Simulacro de la ciudadanía americana", "¿Qué sale más en el USMLE?", "¿Cómo empiezo?", "¿Puedo pagar en dólares?", "Hablar con una persona"]) : t("bot_rapido");
  setTimeout(() => {
    const m = (location.hash || "").match(/^#\/(resumen|practica|entrevista)\/([^/?]+)/);
    if (!m || $("#bot").classList.contains("open") || sessionStorage.getItem("bot_inv")) return;
    try { sessionStorage.setItem("bot_inv", "1"); } catch (e) {}
    const b = $("#bot-btn"); const tip = document.createElement("div"); tip.className = "bot-tip"; tip.setAttribute("role", "status");
    tip.textContent = en() ? "Need a study plan for this exam? I can help 👋" : "¿Te ayudo con un plan para este examen? 👋";
    tip.onclick = () => { tip.remove(); b.click(); const a = ((RS.idx && RS.idx.asignaturas) || []).find(x => x.id === m[2]); if (a) { BOT.examen = a; botGuiaExamen(a); } };
    document.body.appendChild(tip); setTimeout(() => tip.remove(), 15000);
  }, 25000);
  $("#bot-btn").onclick = () => { $("#bot").classList.toggle("open"); document.querySelectorAll(".bot-tip").forEach(x => x.remove()); if (!$("#bot-msgs").children.length) { botAdd(t("bot_hola")); botAdd(rapidos().map(x => `<button class="chip" type="button" data-rapido="${esc(x)}">${esc(x)}</button>`).join(" ")); } $("#bot-i").focus(); };
  $("#bot-msgs").addEventListener("click", ev => { const b = ev.target.closest("[data-rapido]"); if (!b) return; const q = b.dataset.rapido; botAdd(esc(q), "u"); setTimeout(() => botResponder(q), 250); });
  $("#bot-x").onclick = () => $("#bot").classList.remove("open");
  $("#bot-f").onsubmit = ev => { ev.preventDefault(); const q = $("#bot-i").value.trim(); if (!q) return; botAdd(esc(q), "u"); $("#bot-i").value = ""; setTimeout(() => botResponder(q), 250); };
}

/* ------------------------------------------------------------ arranque */
async function cargar(n, d) { try { const r = await fetch("data/" + n + ".json?v=" + Date.now().toString().slice(0, 7), { cache: "no-cache" }); if (!r.ok) throw 0; return await r.json(); } catch (e) { return d; } }
async function init() {
  $("#anio").textContent = new Date().getFullYear();
  const [config, catalogo, status, publicacion, frecuencias, proximas, enlaces, publicaciones, guias, mantenimiento, mejoras, crecimiento, convocatorias, extra] = await Promise.all([
    cargar("config", {}), cargar("catalogo", D.catalogo), cargar("status", null), cargar("publicacion", null),
    cargar("frecuencias", { examenes: {} }), cargar("proximas", { fechas: [] }), cargar("enlaces", {}), cargar("publicaciones", []), cargar("guias", []), cargar("mantenimiento", {}), cargar("mejoras", {}), cargar("crecimiento", []), cargar("convocatorias", []), cargar("enlaces_extra", {})]);
  catalogo.cursos = (catalogo.cursos || []).filter(c => c.activo !== false);
  Object.assign(D, { config, catalogo, status, publicacion, frecuencias, proximas, enlaces, publicaciones, guias, mantenimiento, mejoras, crecimiento, convocatorias, extra });
  const ex = EX();
  const r = config.redes || {};
  $("#redes").innerHTML = Object.keys(r).filter(k => r[k]).map(k => `<a href="${esc(r[k])}" target="_blank" rel="noopener">${k[0].toUpperCase() + k.slice(1)}</a>`).join("");
  if (config.cloudflare_token) { const s = document.createElement("script"); s.defer = true; s.src = "https://static.cloudflareinsights.com/beacon.min.js"; s.setAttribute("data-cf-beacon", JSON.stringify({ token: config.cloudflare_token })); document.body.appendChild(s); }
  $("#pais").onchange = ev => { PAIS = ev.target.value; store.set("ea_pais", PAIS); if (location.hash.startsWith("#/examenes")) history.replaceState(null, "", "#/examenes"); render(); };
  $("#lang").onclick = () => { L = en() ? "es" : "en"; store.set("ea_lang", L); $("#bot-msgs").innerHTML = ""; init2(); };
  botInit(); init2(); cargaRS().then(() => render());
  window.addEventListener("hashchange", () => { render(); window.scrollTo(0, 0); });
  $("#modal").onclick = ev => { if (ev.target.id === "modal") $("#modal").classList.remove("open"); };
}
let TICK_KEY = "";
function cerrarMenu() { document.body.classList.remove("menu-abierto"); const b = $("#burger"); if (b) b.setAttribute("aria-expanded", "false"); }
function altoCabecera() { const h = document.querySelector("header.top"); if (h) document.documentElement.style.setProperty("--hdr", Math.round(h.getBoundingClientRect().bottom) + "px"); }
document.addEventListener("click", ev => { const b = ev.target.closest && ev.target.closest("#burger"); if (!b) return; altoCabecera(); const ab = document.body.classList.toggle("menu-abierto"); b.setAttribute("aria-expanded", ab ? "true" : "false"); });
addEventListener("resize", () => { if (innerWidth > 1240) cerrarMenu(); altoCabecera(); });
addEventListener("hashchange", cerrarMenu);
function ticker() {
  const key = PAIS + "|" + L; if (key === TICK_KEY) return; TICK_KEY = key;
  const lista = EXP();
  const tk = lista.slice(0, 24).map(e => `<b>${esc(e.id.toUpperCase())}</b> <span style="color:#cbd5e1">(${esc(paisNom(e.pais))})</span> ${esc(en() ? e.periodo_en : e.periodo_es)}<i>◆</i>`).join("");
  const el = $("#ticker"); el.innerHTML = tk + tk;
  requestAnimationFrame(() => { const w = el.scrollWidth / 2; el.style.setProperty("--dur", Math.max(60, Math.round(w / 45)) + "s"); });
}
function init2() { TICK_KEY = ""; render(); }
init();
})();
