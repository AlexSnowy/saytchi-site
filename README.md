# SAYTCHI

Статический сайт (uz — главная, /ru/, /en/). Исходники: `_source/`. Сборка: `cd _source && python3 build.py`.
Заявки: `_source/worker/` — Cloudflare Worker, шлёт в Telegram-бот (секреты TG_TOKEN, CHAT_ID задаются в Cloudflare).
