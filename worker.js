// SAYTCHI: сайт (статика) + приём заявок /api/lead → Telegram. Секрет TG_TOKEN, переменная CHAT_ID.
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type" };
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
const clip = (s, n) => String(s || "").replace(/[<>&]/g, c => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;" }[c])).slice(0, n);
const send = (env, b) => fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b)
}).then(r => r.json()).catch(() => ({ ok: false }));

async function lead(req, env) {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (req.method !== "POST") return J({ ok: false }, 405);
  let d = {};
  try { d = await req.json(); } catch (_) { return J({ ok: false }, 400); }
  if (d.hp) return J({ ok: true });
  const n = clip(d.n, 80), p = clip(d.p, 40), w = clip(d.w, 200), pg = clip(d.page, 200), l = clip(d.lang, 5);
  if (p.replace(/\D/g, "").length < 7) return J({ ok: false, error: "phone" }, 400);
  const city = req.cf && req.cf.city ? `${req.cf.city}, ${req.cf.country}` : "";
  const geo = clip(d.geo, 120) || city, tz = clip(d.tz, 40), dv = clip(d.dev, 20);
  const text = `🔥 <b>Новая заявка с сайта</b>\n\n👤 ${n || "—"}\n📞 <code>${p}</code>\n🛠 ${w || "—"}\n🗣 Язык: ${l.toUpperCase() || "—"}\n📍 ${geo || "—"}${tz ? " · 🕐 " + tz : ""}\n📱 ${dv || "—"}\n📄 ${pg}`;
  const tel = p.replace(/\D/g, "");
  let r = await send(env, { chat_id: env.CHAT_ID, text, parse_mode: "HTML",
    reply_markup: { inline_keyboard: [[{ text: "💬 Написать клиенту в Telegram", url: `https://t.me/+${tel}` }]] } });
  if (!r.ok) r = await send(env, { chat_id: env.CHAT_ID, text, parse_mode: "HTML" });
  return J({ ok: !!r.ok });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/lead") return lead(req, env);
    return env.ASSETS.fetch(req);
  }
};
