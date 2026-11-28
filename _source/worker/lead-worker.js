// SAYTCHI — приём заявок с сайта и отправка в Telegram. Секреты: TG_TOKEN, CHAT_ID.
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type" };
const clip = (s, n) => String(s || "").replace(/[<>&]/g, c => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;" }[c])).slice(0, n);

export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
    if (req.method !== "POST") return new Response("SAYTCHI leads", { headers: CORS });
    let d = {};
    try { d = await req.json(); } catch (_) { return json({ ok: false }, 400); }
    if (d.hp) return json({ ok: true });                       // бот-ловушка
    const name = clip(d.n, 80), phone = clip(d.p, 40), what = clip(d.w, 200), page = clip(d.page, 200), lang = clip(d.lang, 5);
    if (!phone || phone.replace(/\D/g, "").length < 7) return json({ ok: false, error: "phone" }, 400);
    const ip = req.headers.get("CF-Connecting-IP") || "";
    const city = req.cf && req.cf.city ? `${req.cf.city}, ${req.cf.country}` : "";
    const text = `🔥 <b>Новая заявка с сайта</b>\n\n👤 ${name || "—"}\n📞 <code>${phone}</code>\n🛠 ${what || "—"}\n🌐 ${lang.toUpperCase()} · ${page}\n📍 ${city}`;
    const tel = phone.replace(/[^\d+]/g, "");
    const r = await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: env.CHAT_ID, text, parse_mode: "HTML",
        reply_markup: { inline_keyboard: [[{ text: "💬 Написать клиенту в Telegram", url: `https://t.me/+${tel.replace("+", "")}` }]] } })
    }).then(r => r.json()).catch(() => ({ ok: false }));
    if (!r.ok) {   // запасной вариант без кнопки
      await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendMessage`, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: env.CHAT_ID, text, parse_mode: "HTML" }) });
    }
    return json({ ok: true });
  }
};
function json(o, s = 200) { return new Response(JSON.stringify(o), { status: s, headers: { ...CORS, "Content-Type": "application/json" } }); }
