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

  // заявка → Telegram с готовым текстом
  document.querySelectorAll('.form').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    const n = f.n.value.trim(), p = f.p.value.trim(), w = pick || f.w.value;
    const txt = `${n}\n${p}\n${w}\n(${location.pathname})`;
    const url = `https://t.me/${f.dataset.tg}?text=${encodeURIComponent(txt)}`;
    const ok = f.querySelector('.ok');
    ok.hidden = false;
    ok.innerHTML = '';
    const a = document.createElement('a'); a.href = url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Telegram →';
    ok.append('✓ ', a);
    try { if (typeof gtag === 'function') gtag('event', 'generate_lead'); } catch (_) {}
    try { if (typeof ym === 'function') ym(0, 'reachGoal', 'lead'); } catch (_) {}
    a.click();
  }));
}
