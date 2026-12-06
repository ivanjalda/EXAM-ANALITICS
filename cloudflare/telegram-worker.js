/**
 * Study Analytic · Bot de Telegram personal por usuario (Cloudflare Worker, plan gratuito).
 *
 * - Cada usuario abre  t.me/<BOT>?start=<id de su espacio>  desde «Mi espacio».
 * - El Worker guarda en KV (privado, NUNCA en el repositorio público): id -> {chat, plan, alta}.
 * - Plan: "gratis" por defecto; pasa a "premium" cuando Stripe avisa del pago
 *   (client_reference_id = id del espacio) en /stripe (firma comprobada con STRIPE_WEBHOOK_SECRET).
 * - Los motores del repositorio envían avisos con POST /enviar (cabecera X-Clave = AVISOS_SECRET):
 *   {"plan":"todos"|"premium", "texto":"..."}  o  {"id":"<id>", "texto":"..."}.
 * - Lo que el bot no sepa responder se reenvía al chat del dueño (OWNER_CHAT_ID).
 *
 * Variables (se ponen en Cloudflare, no aquí): BOT_TOKEN, OWNER_CHAT_ID, AVISOS_SECRET,
 * STRIPE_WEBHOOK_SECRET (opcional) y el espacio KV enlazado como USUARIOS.
 */
const TG = (env, m, body) => fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/${m}`, {
  method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });

const TXT = {
  es: { hola: "¡Hola! Ya estás conectado a Study Analytic. Te avisaremos aquí, solo a ti, de fechas, plazos y nuevos resúmenes de tus exámenes.\n\nEscribe /plan para ver tu plan o /ayuda para hablar con el equipo.",
        sin: "Abre este bot desde «Mi espacio» en https://studyanalytic.com para enlazar tu cuenta.",
        plan: p => `Tu plan: ${p === "premium" ? "⭐ Premium" : "Gratis"}.`, ayuda: "Te paso con el equipo. Escribe tu duda en un mensaje y te responde una persona.",
        recibido: "Recibido. Una persona del equipo te responderá pronto." },
  en: { hola: "Hi! You're now connected to Study Analytic. We'll send you, and only you, dates, deadlines and new summaries for your exams.\n\nType /plan to see your plan or /help to talk to the team.",
        sin: "Open this bot from \"My space\" at https://studyanalytic.com to link your account.",
        plan: p => `Your plan: ${p === "premium" ? "⭐ Premium" : "Free"}.`, ayuda: "I'll connect you with the team. Write your question in one message and a person will reply.",
        recibido: "Received. A person from our team will reply soon." },
};

async function firmaStripe(req, cuerpo, secreto) {
  const cab = req.headers.get("stripe-signature") || "";
  const t = (cab.match(/t=(\d+)/) || [])[1], v1 = (cab.match(/v1=([a-f0-9]+)/) || [])[1];
  if (!t || !v1) return false;
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(secreto), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const s = await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(`${t}.${cuerpo}`));
  const hex = [...new Uint8Array(s)].map(b => b.toString(16).padStart(2, "0")).join("");
  return hex === v1 && Math.abs(Date.now() / 1000 - Number(t)) < 600;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method !== "POST") return new Response("Study Analytic bot OK");

    if (url.pathname === "/stripe") {               // pago confirmado -> premium
      const cuerpo = await req.text();
      if (!env.STRIPE_WEBHOOK_SECRET || !(await firmaStripe(req, cuerpo, env.STRIPE_WEBHOOK_SECRET))) return new Response("firma", { status: 400 });
      const ev = JSON.parse(cuerpo);
      const o = ev.data && ev.data.object || {};
      const id = o.client_reference_id;
      if (id && ev.type === "checkout.session.completed") {
        const u = JSON.parse(await env.USUARIOS.get(id) || "{}");
        u.plan = "premium"; u.premium_desde = new Date().toISOString();
        await env.USUARIOS.put(id, JSON.stringify(u));
        if (u.chat) await TG(env, "sendMessage", { chat_id: u.chat, text: "⭐ ¡Premium activado! / Premium activated!" });
      }
      return new Response("ok");
    }

    if (url.pathname === "/enviar") {               // avisos de los motores
      if (req.headers.get("x-clave") !== env.AVISOS_SECRET) return new Response("no", { status: 401 });
      const b = await req.json();
      let n = 0;
      if (b.id) {
        const u = JSON.parse(await env.USUARIOS.get(b.id) || "{}");
        if (u.chat) { await TG(env, "sendMessage", { chat_id: u.chat, text: b.texto }); n++; }
      } else {
        let cursor;
        do {
          const l = await env.USUARIOS.list({ cursor });
          for (const k of l.keys) {
            const u = JSON.parse(await env.USUARIOS.get(k.name) || "{}");
            if (u.chat && (b.plan !== "premium" || u.plan === "premium")) { await TG(env, "sendMessage", { chat_id: u.chat, text: b.texto }); n++; }
          }
          cursor = l.list_complete ? null : l.cursor;
        } while (cursor);
      }
      return Response.json({ enviados: n });
    }

    // webhook de Telegram
    const up = await req.json();
    const m = up.message;
    if (!m || !m.chat) return new Response("ok");
    const L = (m.from && m.from.language_code || "es").startsWith("es") ? "es" : "en";
    const txt = (m.text || "").trim();
    const chat = m.chat.id;
    if (txt.startsWith("/start")) {
      const id = txt.split(/\s+/)[1];
      if (!id || !/^[A-Za-z0-9_-]{4,64}$/.test(id)) { await TG(env, "sendMessage", { chat_id: chat, text: TXT[L].sin }); return new Response("ok"); }
      const u = JSON.parse(await env.USUARIOS.get(id) || "{}");
      Object.assign(u, { chat, idioma: L, alta: u.alta || new Date().toISOString(), plan: u.plan || "gratis" });
      await env.USUARIOS.put(id, JSON.stringify(u));
      await env.USUARIOS.put("chat:" + chat, id);
      await TG(env, "sendMessage", { chat_id: chat, text: TXT[L].hola });
      if (env.OWNER_CHAT_ID) await TG(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `🆕 Study Analytic: nuevo usuario conectado a Telegram (${u.plan}).` });
      return new Response("ok");
    }
    const id = await env.USUARIOS.get("chat:" + chat);
    const u = id ? JSON.parse(await env.USUARIOS.get(id) || "{}") : {};
    if (txt === "/plan") { await TG(env, "sendMessage", { chat_id: chat, text: TXT[L].plan(u.plan) }); return new Response("ok"); }
    if (txt === "/ayuda" || txt === "/help") { await TG(env, "sendMessage", { chat_id: chat, text: TXT[L].ayuda }); return new Response("ok"); }
    if (env.OWNER_CHAT_ID) await TG(env, "forwardMessage", { chat_id: env.OWNER_CHAT_ID, from_chat_id: chat, message_id: m.message_id });
    await TG(env, "sendMessage", { chat_id: chat, text: TXT[L].recibido });
    return new Response("ok");
  },
};
