{
  // меню
  const b = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (b && nav) {
    b.addEventListener('click', () => { const o = nav.classList.toggle('open'); b.setAttribute('aria-expanded', o); });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => { nav.classList.remove('open'); b.setAttribute('aria-expanded', false); }));
  }

  // Все счётчики новогодней акции используют одно время окончания из CONFIG.
  const cds = document.querySelectorAll('.cd[data-end]');
  let pick = '';
  const finishPromo = () => {
    document.querySelector('.promo')?.remove();
    const copy = {
      ru: ['Акция завершена', 'Готовые сайты', 'Уточнить цену', 'Готовый сайт'],
      en: ['Offer ended', 'Ready-made websites', 'Request a quote', 'Ready-made website'],
      uz: ['Aksiya tugadi', 'Tayyor saytlar', 'Narxni biliş', 'Tayyor sayt'],
      'uz-Latn': ['Aksiya tugadi', 'Tayyor saytlar', 'Narxni bilish', 'Tayyor sayt'],
      'uz-Cyrl': ['Акция тугади', 'Тайёр сайтлар', 'Нархни билиш', 'Тайёр сайт']
    };
    const [ended, title, quote, service] = copy[document.documentElement.lang] || copy.uz;
    const setText = (selector, text) => document.querySelectorAll(selector).forEach(el => { el.textContent = text; });
    document.querySelectorAll('.rdwrap').forEach(wrap => {
      const heading = wrap.closest('section')?.querySelector('h2');
      if (heading) heading.textContent = title;
    });
    setText('#ready .rhead .tag, .rd .rdprice em', ended);
    document.querySelectorAll('#ready .cdbox, #ready .rhead .sub, .rd .rdoff').forEach(el => el.remove());
    // Сохраняем цены прошедшей акции для справки. Новую цену согласовываем отдельно.
    const option = document.querySelector('.form select[name="w"]')?.options[5];
    if (option && option.textContent.includes('50%')) option.textContent = service;
    document.querySelectorAll('.rd [data-pick]').forEach(a => {
      const name = a.closest('.rd')?.querySelector('h3')?.textContent;
      const label = name ? service + ' — ' + name : service;
      if (pick === a.dataset.pick) pick = label;
      a.dataset.pick = label;
      a.textContent = quote;
    });
  };
  const tick = () => {
    const left = Date.parse(cds[0].dataset.end) - Date.now();
    if (!(left > 0)) return finishPromo();
    const t = Math.ceil(left / 1000);
    const d = Math.floor(t / 86400), h = Math.floor(t % 86400 / 3600), m = Math.floor(t % 3600 / 60), s = t % 60;
    const p = n => String(n).padStart(2, '0');
    cds.forEach(el => {
      const l = (el.dataset.l || 'd|h|m|s').split('|');
      if (el.classList.contains('chips')) el.innerHTML = `<em>${d}<small>${l[0]}</small></em><em>${p(h)}<small>${l[1]}</small></em><em>${p(m)}<small>${l[2]}</small></em><em>${p(s)}<small>${l[3]}</small></em>`;
      else el.textContent = `${d} ${l[0]} ${p(h)} ${l[1]} ${p(m)} ${l[2]} ${p(s)} ${l[3]}`;
    });
    setTimeout(tick, Math.min(1000, left));
  };
  if (cds.length) tick();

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
  document.querySelectorAll('[data-pick]').forEach(a => a.addEventListener('click', () => {
    pick = a.dataset.pick;
    const sel = document.querySelector('.form select');
    if (sel) sel.selectedIndex = 5;
  }));

  // заявка → бот в Telegram (Google, затем Cloudflare). «Прогреваем» Google заранее, чтобы первая отправка была быстрой
  const forms = document.querySelectorAll('.form[data-api]');
  let warmed = false;
  // примерная локация по IP (город, страна) — только для заявки
  let geoP = null;
  const tmo = (pr, ms) => Promise.race([pr, new Promise(r => setTimeout(() => r(''), ms))]);
  const geo = () => geoP || (geoP = fetch('https://ipwho.is/?fields=city,region,country').then(r => r.json())
    .then(g => [g.city, g.region !== g.city ? g.region : '', g.country].filter(Boolean).join(', '))
    .catch(() => fetch('https://get.geojs.io/v1/ip/geo.json').then(r => r.json()).then(g => [g.city, g.country].filter(Boolean).join(', ')))
    .catch(() => ''));
  const dev = () => { const u = navigator.userAgent; const os = /iPhone|iPad/.test(u) ? 'iOS' : /Android/.test(u) ? 'Android' : /Windows/.test(u) ? 'Windows' : /Mac/.test(u) ? 'Mac' : 'Linux'; return (/Mobi|Android|iPhone/.test(u) ? '📱 ' : '💻 ') + os; };
  const warm = () => { if (warmed || !forms.length) return; warmed = true; geo(); const g = forms[0].dataset.api.split('|')[0]; fetch(g, { method: 'GET', mode: 'no-cors' }).catch(() => {}); };
  setTimeout(warm, 2500);
  forms.forEach(f => {
    f.addEventListener('focusin', warm);
    f.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = f.querySelector('button[type=submit]'), ok = f.querySelector('.ok'), label = btn.textContent;
      const n = f.n.value.trim(), p = f.p.value.trim(), w = (f.w && f.w.type === 'hidden') ? f.w.value : (pick || (f.w ? f.w.value : ''));
      btn.disabled = true; btn.textContent = f.dataset.sending || '…';
      ok.hidden = true;
      let tz = ''; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (_) {}
      const where = await tmo(geo(), 2500);
      const body = JSON.stringify({ n, p, w, hp: f.hp.value, lang: (f.dataset.lang || document.documentElement.lang || '').slice(0, 2), page: location.host + location.pathname + ' ' + (window.mbFunnel?.context(f) || ''), geo: where, tz, dev: dev() });
      let sent = false;
      for (const api of f.dataset.api.split('|')) {
        for (let attempt = 0; attempt < 2 && !sent; attempt++) {
          try {
            const ctl = new AbortController(); const tm = setTimeout(() => ctl.abort(), 20000);
            const r = await fetch(api, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body, signal: ctl.signal });
            clearTimeout(tm);
            sent = r.ok && (await r.json()).ok;
          } catch (_) {}
        }
        if (sent) break;
      }
      btn.disabled = false; btn.textContent = label;
      ok.hidden = false; ok.textContent = '';
      if (sent) {
        ok.textContent = '✓ ' + f.dataset.ok;
        window.mbFunnel?.result(f, true);
        f.reset(); pick = '';
        try { localStorage.setItem('lead_sent', '1'); } catch (_) {}
      } else {
        window.mbFunnel?.result(f, false);
        const a = document.createElement('a'); a.href = window.mbFunnel?.fallback() || 'https://t.me/SAYTCHI_UZ_BOT?start=' + (f.dataset.lang || 'uz') + '_site_fallback'; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Telegram';
        const t = document.createElement('a'); t.href = 'tel:' + f.dataset.phraw; t.textContent = f.dataset.phone;
        ok.append(f.dataset.fail + ' ', a, ' · ', t);
      }
    });
  });

  // лента: ширина группы кратна шагу полос (40px), чтобы полосы шли без шва
  const fitMarq = () => document.querySelectorAll('.mg').forEach(g => {
    g.style.paddingRight = '28px';
    const w = g.scrollWidth, add = (40 - (w % 40)) % 40;
    g.style.paddingRight = (28 + add) + 'px';
  });
  fitMarq(); addEventListener('load', fitMarq); addEventListener('resize', fitMarq);
  if (document.fonts) document.fonts.ready.then(fitMarq);

  // карусель готовых сайтов
  document.querySelectorAll('.rdwrap').forEach(w => {
    const t = w.querySelector('.rdtrack'), step = () => (t.querySelector('.rd') || t).getBoundingClientRect().width + 22;
    w.querySelector('.prev').addEventListener('click', () => t.scrollBy({ left: -step(), behavior: 'smooth' }));
    w.querySelector('.next').addEventListener('click', () => t.scrollBy({ left: step(), behavior: 'smooth' }));
  });

  // карточки «Знакомо?» переворачиваются по нажатию на телефоне
  document.querySelectorAll('.pain').forEach(c => c.addEventListener('click', e => { if (!e.target.closest('a')) c.classList.toggle('flip'); }));

  // ===== появление блоков при прокрутке =====
  const auto = '.tl,.bt,.rdperks,.upts li,.pain,.card,.how li,.why,.steps li,.tlsteps li,.demo,.stats div,.faq details,.ptab tr,.cmp tbody tr,.band h2,.band .sub,.pcard,.ticks li,.chips span';
  document.querySelectorAll(auto).forEach(el => {
    if (el.closest('.xp')) return;
    el.classList.add('rv');
    const sib = [...el.parentElement.children].indexOf(el);
    el.style.setProperty('--d', Math.min(sib, 8) * 0.08 + 's');
  });
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }) : null;
  document.querySelectorAll('.rv').forEach(el => io ? io.observe(el) : el.classList.add('in'));

  // ===== 3D-наклон карточек (только мышь) =====
  if (matchMedia('(hover:hover) and (pointer:fine)').matches && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.querySelectorAll('.card,.demo,.stats div').forEach(c => {
      c.addEventListener('mousemove', e => {
        const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        c.style.transform = `perspective(900px) rotateY(${x * 8}deg) rotateX(${-y * 8}deg) translateY(-4px)`;
      });
      c.addEventListener('mouseleave', () => { c.style.transform = ''; });
    });
  }

  // ===== окно при уходе: −30% на 1 час =====
  const xp = document.getElementById('xp');
  if (xp) {
    const ls = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (_) { return null; } };
    const ss = (k, v) => { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (_) { return null; } };
    const t0 = Date.now();
    let timerId = null;
    const xcd = xp.querySelector('.xpcd');
    const tickX = () => {
      const st = +ls('xp_start') || Date.now();
      const left = Math.max(0, 3600 - Math.floor((Date.now() - st) / 1000));
      xcd.textContent = `${String(Math.floor(left / 60)).padStart(2, '0')}:${String(left % 60).padStart(2, '0')}`;
      if (!left && !xp.hidden) setTimeout(close, 1500);
    };
    const open = () => {
      if (!xp.hidden || ss('xp_shown') || ls('lead_sent')) return;
      if (Date.now() - t0 < 8000) return;
      // час истёк: не показываем 7 дней, потом даём новый час
      const st0 = +ls('xp_start') || 0, age = Date.now() - st0;
      if (st0 && age > 3600e3 && age < 7 * 864e5) return;
      ss('xp_shown', '1');
      if (!st0 || age >= 7 * 864e5) ls('xp_start', String(Date.now()));
      tickX(); timerId = setInterval(tickX, 1000);
      xp.hidden = false; document.body.style.overflow = 'hidden';
      setTimeout(() => xp.querySelector('input[name=n]').focus({ preventScroll: true }), 400);
    };
    const close = () => { xp.hidden = true; document.body.style.overflow = ''; clearInterval(timerId); };
    xp.querySelectorAll('[data-x]').forEach(b => b.addEventListener('click', close));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !xp.hidden) close(); });
    // компьютер: курсор ушёл к вкладкам/крестику
    document.addEventListener('mouseout', e => { if (!e.relatedTarget && e.clientY <= 4) open(); });
    // телефон: резкая прокрутка вверх или 40 секунд без заявки
    let lastY = scrollY, lastT = Date.now();
    addEventListener('scroll', () => {
      const y = scrollY, t = Date.now();
      if (lastY - y > 140 && t - lastT < 250 && y > 400) open();
      lastY = y; lastT = t;
    }, { passive: true });
    if (matchMedia('(pointer:coarse)').matches) setTimeout(open, 40000);
  }
}
