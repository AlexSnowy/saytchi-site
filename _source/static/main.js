{
  // меню
  const b = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (b && nav) {
    b.addEventListener('click', () => { const o = nav.classList.toggle('open'); b.setAttribute('aria-expanded', o); });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => { nav.classList.remove('open'); b.setAttribute('aria-expanded', false); }));
  }

  // обратный отсчёт до конца акции
  const cds = document.querySelectorAll('.cd');
  const tick = () => cds.forEach(el => {
    const end = new Date(el.dataset.end).getTime(), l = (el.dataset.l || 'd|h|m|s').split('|');
    let t = Math.max(0, end - Date.now()) / 1000;
    const d = Math.floor(t / 86400), h = Math.floor(t % 86400 / 3600), m = Math.floor(t % 3600 / 60), s = Math.floor(t % 60);
    el.textContent = `${d} ${l[0]} ${String(h).padStart(2, '0')} ${l[1]} ${String(m).padStart(2, '0')} ${l[2]} ${String(s).padStart(2, '0')} ${l[3]}`;
  });
  if (cds.length) { tick(); setInterval(tick, 1000); }

  // «печатающийся» поисковый запрос
  const ty = document.querySelector('.typed');
  if (ty) {
    const txt = ty.dataset.t || ''; let i = 0;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) ty.textContent = txt;
    else { const step = () => { ty.textContent = txt.slice(0, ++i); if (i < txt.length) setTimeout(step, 70); }; setTimeout(step, 500); }
  }

  // таблица-«стопка» на телефоне: подписи ячеек
  document.querySelectorAll('.stack').forEach(t => {
    const hs = [...t.rows[0].cells].map(c => c.textContent);
    [...t.tBodies[0].rows].forEach(r => [...r.cells].forEach((c, i) => c.dataset.l = hs[i] || ''));
  });

  // кнопки «Хочу этот сайт» — выбираем пункт в форме
  let pick = '';
  document.querySelectorAll('[data-pick]').forEach(a => a.addEventListener('click', () => {
    pick = a.dataset.pick;
    const sel = document.querySelector('.form select');
    if (sel) sel.selectedIndex = 5;
  }));

  // заявка → обработчик (бот шлёт в Telegram); если не дошла — открываем Telegram с готовым текстом
  document.querySelectorAll('.form').forEach(f => f.addEventListener('submit', async e => {
    e.preventDefault();
    const btn = f.querySelector('button'), ok = f.querySelector('.ok');
    const n = f.n.value.trim(), p = f.p.value.trim(), w = pick || f.w.value;
    btn.disabled = true;
    let sent = false;
    const body = JSON.stringify({ n, p, w, hp: f.hp.value, lang: f.dataset.lang, page: location.pathname });
    for (const api of f.dataset.api.split('|')) {
      try {
        const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), 9000);
        const r = await fetch(api, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body, signal: ctl.signal });
        clearTimeout(tm);
        sent = r.ok && (await r.json()).ok;
      } catch (_) {}
      if (sent) break;
    }
    ok.hidden = false; ok.textContent = '';
    if (sent) {
      ok.textContent = '✓ ' + f.dataset.ok;
      f.reset(); pick = '';
      try { if (typeof gtag === 'function') gtag('event', 'generate_lead'); } catch (_) {}
    } else {
      const url = `https://t.me/${f.dataset.tg}?text=${encodeURIComponent(`${n}\n${p}\n${w}`)}`;
      const a = document.createElement('a'); a.href = url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Telegram →';
      ok.append(a); a.click();
    }
    btn.disabled = false;
  }));
}
