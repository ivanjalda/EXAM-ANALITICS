/**
 * Servidor gratuito de analitica con consentimiento (Cloudflare Workers + KV). Sin IP, sin cookies, sin terceros.
 *
 * Crear en Cloudflare (gratis): un Worker con este codigo + un KV llamado KIT enlazado con el nombre «KIT».
 *   Variables:  SITE            (https://tu-dominio, ej. https://studyanalytic.com)
 *   Secreto:    ANALITICA_CLAVE (texto largo inventado; el mismo que se pone en GitHub como secreto ANALITICA_CLAVE)
 *   Opcional (veto «No publicar» de las redes, si este negocio aun no tiene bot):
 *   Secretos:   TELEGRAM_BOT_TOKEN, WEBHOOK_SECRET
 *
 * Rutas:
 *   POST /api/evento   {e: pv|registro|premium|pago, p: /ruta, l: es|en, s: sesion, u: id-publicacion}
 *   GET  /api/stats    cabecera X-Clave = ANALITICA_CLAVE  -> contadores de los ultimos dias
 *   GET  /api/veto     ?id=<publicacion> -> {"veto": true|false}
 *   POST /tg           webhook de Telegram: el boton «No publicar» (callback nv:<id>) guarda el veto
 * Solo se guardan contadores. Nunca la IP, ni cookies, ni datos personales; las sesiones caducan a los 2 dias.
 */
const EVENTOS = ["pv", "registro", "premium", "pago"];
const BIT = { pv: 1, registro: 2, premium: 4, pago: 8 };

function cors(env) {
  return { "Access-Control-Allow-Origin": env.SITE || "*", "Access-Control-Allow-Methods": "POST,GET,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type,X-Clave", "Vary": "Origin" };
}
function resp(env, cuerpo, estado) {
  return new Response(typeof cuerpo === "string" ? cuerpo : JSON.stringify(cuerpo),
    { status: estado || 200, headers: Object.assign({ "Content-Type": "application/json" }, cors(env)) });
}
async function suma(env, clave, ttl) {
  const v = parseInt((await env.KIT.get(clave)) || "0", 10) + 1;
  await env.KIT.put(clave, String(v), { expirationTtl: ttl || 60 * 60 * 24 * 130 });
}
function limpio(t, max) { return String(t || "").replace(/[^A-Za-z0-9_\-\/\.]/g, "").slice(0, max); }

async function evento(req, env) {
  let d = {};
  try { d = JSON.parse(await req.text()); } catch (e) { return resp(env, { ok: false }, 400); }
  if (EVENTOS.indexOf(d.e) < 0) return resp(env, { ok: false }, 400);
  const dia = new Date().toISOString().slice(0, 10);
  const ruta = limpio(d.p, 120) || "/";
  const sid = limpio(d.s, 12) || "x";
  await suma(env, "d:" + dia + ":" + d.e);
  if (d.e === "pv") {
    await suma(env, "p:" + dia + ":" + ruta);
    const u = limpio(d.u, 40);
    if (u) await suma(env, "u:" + dia + ":" + u);
  }
  const ks = "s:" + dia + ":" + sid;               // embudo por sesion anonima (sin IP)
  const mask = parseInt((await env.KIT.get(ks)) || "0", 10);
  if (!(mask & BIT[d.e])) {
    await env.KIT.put(ks, String(mask | BIT[d.e]), { expirationTtl: 60 * 60 * 24 * 2 });
    await suma(env, "f:" + dia + ":" + d.e);
  }
  return resp(env, { ok: true });
}

async function stats(req, env, url) {
  if (!env.ANALITICA_CLAVE || req.headers.get("X-Clave") !== env.ANALITICA_CLAVE) return resp(env, { ok: false }, 401);
  const n = Math.min(parseInt(url.searchParams.get("dias") || "4", 10) || 4, 30);
  const dias = {};
  for (let i = 0; i < n; i++) {
    const dia = new Date(Date.now() - i * 86400000).toISOString().slice(0, 10);
    const o = { embudo: {}, top: [], utm: {} };
    for (const e of EVENTOS) {
      o[e] = parseInt((await env.KIT.get("d:" + dia + ":" + e)) || "0", 10);
      o.embudo[e] = parseInt((await env.KIT.get("f:" + dia + ":" + e)) || "0", 10);
    }
    const lp = await env.KIT.list({ prefix: "p:" + dia + ":", limit: 1000 });
    const tops = [];
    for (const k of lp.keys) tops.push([k.name.slice(("p:" + dia + ":").length), parseInt((await env.KIT.get(k.name)) || "0", 10)]);
    o.top = tops.sort((a, b) => b[1] - a[1]).slice(0, 20);
    const lu = await env.KIT.list({ prefix: "u:" + dia + ":", limit: 200 });
    for (const k of lu.keys) o.utm[k.name.slice(("u:" + dia + ":").length)] = parseInt((await env.KIT.get(k.name)) || "0", 10);
    dias[dia] = o;
  }
  return resp(env, { ok: true, dias: dias });
}

async function tg(req, env) {
  if (!env.WEBHOOK_SECRET || req.headers.get("X-Telegram-Bot-Api-Secret-Token") !== env.WEBHOOK_SECRET) return new Response("no", { status: 401 });
  const u = await req.json();
  const cb = u.callback_query;
  if (cb && /^nv:/.test(cb.data || "")) {
    await env.KIT.put("veto:" + limpio(cb.data.slice(3), 60), "1", { expirationTtl: 60 * 60 * 24 * 7 });
    if (env.TELEGRAM_BOT_TOKEN) {
      await fetch("https://api.telegram.org/bot" + env.TELEGRAM_BOT_TOKEN + "/answerCallbackQuery",
        { method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ callback_query_id: cb.id, text: "Hecho: no se publicará." }) });
    }
  }
  return new Response("ok");
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === "OPTIONS") return new Response(null, { headers: cors(env) });
    if (url.pathname === "/api/evento" && req.method === "POST") return evento(req, env);
    if (url.pathname === "/api/stats") return stats(req, env, url);
    if (url.pathname === "/api/veto") return resp(env, { veto: !!(await env.KIT.get("veto:" + limpio(url.searchParams.get("id"), 60))) });
    if (url.pathname === "/tg" && req.method === "POST") return tg(req, env);
    return resp(env, { ok: true, servicio: "analitica" });
  }
};
