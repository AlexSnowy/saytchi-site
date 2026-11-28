# MIJOZ BOR (mijozbor.uz)

Сайт (`public/`: uz — главная, /ru/, /en/) + приём заявок `/api/lead` → Telegram-бот (`worker.js`).
Деплой: Cloudflare Workers Builds из этого репозитория. Секрет `TG_TOKEN` задаётся в Cloudflare → Settings → Variables.
Исходники и тексты: `_source/` (сборка: `cd _source && python3 build.py`, результат скопировать в `public/`).
