/* Analitica propia con consentimiento (ES/EN). Sin cookies, sin IP guardada, sin terceros.
   Solo mide NUESTRA web, y solo si la persona pulsa "Aceptar". Si no hay servidor configurado
   (data/analitica.json -> "endpoint" vacio) no muestra nada y no envia nada. */
(function () {
  "use strict";
  var KEY = "c16_consent";
  var EVENTOS = { pv: 1, registro: 1, premium: 1, pago: 1 };
  var T = {
    es: { t: "Medimos visitas de forma anónima para mejorar esta web. Sin cookies, sin datos personales y sin publicidad de terceros.",
          a: "Aceptar", r: "Rechazar", p: "Privacidad" },
    en: { t: "We measure visits anonymously to improve this site. No cookies, no personal data and no third-party ads.",
          a: "Accept", r: "Reject", p: "Privacy" }
  };
  function lang() {
    var h = (document.documentElement.getAttribute("lang") || "").toLowerCase();
    var p = location.pathname;
    if (/^\/en(\/|$)/.test(p) || /[?&]lang=en/.test(location.search)) return "en";
    if (/^\/es(\/|-)/.test(p) || /[?&]lang=es/.test(location.search)) return "es";
    if (h.indexOf("en") === 0) return "en";
    if (h.indexOf("es") === 0) return "es";
    return (navigator.language || "es").toLowerCase().indexOf("en") === 0 ? "en" : "es";
  }
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  var endpoint = "", sid = "";
  function sesion() {
    if (sid) return sid;
    try {
      sid = sessionStorage.getItem("c16_s") || "";
      if (!sid) { sid = Math.random().toString(36).slice(2, 10); sessionStorage.setItem("c16_s", sid); }
    } catch (e) { sid = "x"; }
    return sid;
  }
  function utm() {
    var m = /[?&]utm_content=([A-Za-z0-9_-]{1,40})/.exec(location.search);
    return m ? m[1] : "";
  }
  function enviar(e) {
    if (!endpoint || get() !== "si" || !EVENTOS[e]) return;
    var cuerpo = JSON.stringify({ e: e, p: location.pathname.slice(0, 120), l: lang(), s: sesion(), u: utm() });
    try {
      if (navigator.sendBeacon && navigator.sendBeacon(endpoint, new Blob([cuerpo], { type: "text/plain" }))) return;
    } catch (x) {}
    try { fetch(endpoint, { method: "POST", body: cuerpo, keepalive: true, credentials: "omit", headers: { "Content-Type": "text/plain" } }); } catch (x) {}
  }
  function seguimiento() {
    enviar("pv");
    if (/[?&]pago=(ok|exito|success)/.test(location.search) || location.hash === "#gracias") enviar("pago");
    document.addEventListener("click", function (ev) {
      var a = ev.target && ev.target.closest ? ev.target.closest("a,button") : null;
      if (!a) return;
      var h = (a.getAttribute("href") || "").toLowerCase();
      if (a.hasAttribute("data-premium") || /stripe\.com|checkout|premium/.test(h)) enviar("premium");
      else if (/t\.me\//.test(h)) enviar("registro");
    }, true);
    document.addEventListener("submit", function (ev) {
      var f = ev.target;
      if (f && f.querySelector && f.querySelector('input[type="email"]')) enviar("registro");
    }, true);
  }
  function quitar() { var b = document.getElementById("c16-consent"); if (b && b.parentNode) b.parentNode.removeChild(b); }
  function banner() {
    var L = T[lang()], b = document.createElement("div");
    b.id = "c16-consent"; b.setAttribute("role", "dialog"); b.setAttribute("aria-label", L.p);
    b.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#111827;color:#f9fafb;padding:12px 16px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:center;font:14px/1.4 system-ui,sans-serif;box-shadow:0 -2px 12px rgba(0,0,0,.3)";
    var p = document.createElement("span"); p.textContent = L.t; p.style.maxWidth = "720px";
    function boton(txt, val) {
      var x = document.createElement("button"); x.type = "button"; x.textContent = txt;
      x.style.cssText = "min-width:110px;padding:9px 16px;border-radius:8px;border:2px solid #f9fafb;background:transparent;color:#f9fafb;font:600 14px system-ui,sans-serif;cursor:pointer";
      x.onclick = function () { set(val); quitar(); if (val === "si") seguimiento(); };
      return x;
    }
    b.appendChild(p); b.appendChild(boton(L.r, "no")); b.appendChild(boton(L.a, "si"));
    document.body.appendChild(b);
  }
  function enlacePrivacidad() {
    var f = document.querySelector("footer"); if (!f || document.getElementById("c16-priv")) return;
    var a = document.createElement("a"); a.id = "c16-priv"; a.href = "#"; a.textContent = T[lang()].p + " ⚙";
    a.style.cssText = "display:inline-block;margin:6px 10px;font-size:13px;opacity:.8";
    a.onclick = function (e) { e.preventDefault(); set(""); banner(); };
    f.appendChild(a);
  }
  function iniciar() {
    fetch("/data/analitica.json", { credentials: "omit" }).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; })
      .then(function (c) {
        endpoint = (c && c.endpoint) || "";
        if (!endpoint) return;
        enlacePrivacidad();
        var v = get();
        if (v === "si") seguimiento(); else if (v !== "no") banner();
      });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", iniciar); else iniciar();
})();
