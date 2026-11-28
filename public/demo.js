{
  const H = document.documentElement;
  const lang = () => (H.className.includes('L-ru') ? 'ru' : 'uz');
  const fmt = n => n.toLocaleString('ru-RU').replace(/ /g, ' ');
  const nm = el => el.dataset[lang()];

  // вкладки (меню и каталог)
  document.querySelectorAll('.tabs').forEach(tb => tb.addEventListener('click', e => {
    const b = e.target.closest('.tab'); if (!b) return;
    tb.querySelectorAll('.tab').forEach(x => x.classList.toggle('on', x === b));
    const key = b.dataset.tab !== undefined ? 'tab' : 'cat', v = b.dataset[key];
    tb.parentNode.querySelectorAll(key === 'tab' ? '.dish' : '.prod').forEach(c => {
      c.hidden = key === 'tab' ? c.dataset.tab !== v : !(v === '0' || c.dataset.cat === v);
    });
  }));
  const firstTab = document.querySelector('.dx-menu .tab'); if (firstTab) firstTab.click();

  // корзина
  const sec = document.querySelector('.dx-menu, .dx-shop');
  if (sec) {
    const cart = [];
    const fab = sec.querySelector('.cartfab'), dw = sec.querySelector('.drawer'), list = sec.querySelector('.cartlist');
    const render = () => {
      const tot = cart.reduce((s, i) => s + i.p * i.q, 0), cnt = cart.reduce((s, i) => s + i.q, 0);
      sec.querySelectorAll('.tot').forEach(x => x.textContent = fmt(tot));
      sec.querySelector('.cnt').textContent = cnt;
      fab.hidden = !cnt;
      list.innerHTML = '';
      if (!cart.length) { const li = document.createElement('li'); li.className = 'empty'; li.textContent = list.dataset[lang()]; list.append(li); }
      cart.forEach((i, k) => {
        const li = document.createElement('li');
        const s = document.createElement('span'); s.textContent = i.n + (i.s ? ' · ' + i.s : '');
        const q = document.createElement('div'); q.className = 'qty';
        const m = document.createElement('button'); m.textContent = '−'; m.onclick = () => { i.q--; if (!i.q) cart.splice(k, 1); render(); };
        const b = document.createElement('b'); b.textContent = i.q;
        const p = document.createElement('button'); p.textContent = '+'; p.onclick = () => { i.q++; render(); };
        q.append(m, b, p); li.append(s, q); list.append(li);
      });
      const fb = sec.querySelector('.freebar');
      if (fb) {
        const lim = +fb.dataset.lim, left = Math.max(0, lim - tot);
        fb.querySelector('span').textContent = left ? `${fb.dataset[lang()]} ${fmt(left)}` : fb.dataset['ok' + lang()];
        fb.querySelector('em').style.width = Math.min(100, tot / lim * 100) + '%';
      }
    };
    sec.addEventListener('click', e => {
      const sz = e.target.closest('.sz button');
      if (sz) { sz.parentNode.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === sz)); return; }
      const add = e.target.closest('.add'); if (!add) return;
      const card = add.closest('[data-price]');
      const s = card.querySelector('.sz .on'); const size = s ? s.textContent : '';
      const n = nm(card), ex = cart.find(i => i.n === n && i.s === size);
      ex ? ex.q++ : cart.push({ n, s: size, p: +card.dataset.price, q: 1 });
      add.classList.add('pop'); setTimeout(() => add.classList.remove('pop'), 400);
      fab.classList.remove('bump'); void fab.offsetWidth; fab.classList.add('bump');
      render();
    });
    fab.onclick = () => { dw.hidden = false; sec.querySelector('.drawer .ok').hidden = true; };
    dw.addEventListener('click', e => { if (e.target === dw || e.target.closest('.dwx')) dw.hidden = true; });
    sec.querySelectorAll('.order').forEach(o => o.onclick = () => { if (!cart.length) return; cart.length = 0; render(); sec.querySelector('.drawer .ok').hidden = false; });
    render();
    document.querySelectorAll('.lsw button').forEach(b => b.addEventListener('click', () => setTimeout(render, 0)));
  }

  // запись (стоматология, салон)
  const bk = document.querySelector('.bk');
  if (bk) {
    const steps = [...bk.querySelectorAll('.bkp')], lis = [...bk.querySelectorAll('.bksteps li')];
    const choice = {};
    const go = i => { steps.forEach((s, k) => s.hidden = k !== i); lis.forEach((l, k) => { l.classList.toggle('on', k === i); l.classList.toggle('done', k < i); }); };
    const days = bk.querySelector('.days');
    const wd = { uz: ['Yak', 'Du', 'Se', 'Chor', 'Pay', 'Ju', 'Sha'], ru: ['Вс', 'Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб'] };
    const fillDays = () => {
      days.innerHTML = '';
      for (let i = 0; i < 7; i++) {
        const d = new Date(Date.now() + i * 864e5);
        const b = document.createElement('button'); b.className = 'chip day';
        b.innerHTML = `<small>${wd[lang()][d.getDay()]}</small><b>${d.getDate()}</b>`;
        b.dataset.v = d.toLocaleDateString('ru-RU'); days.append(b);
      }
    };
    const slots = bk.querySelector('.slots');
    const fillSlots = seed => {
      slots.innerHTML = '';
      for (let h = 9; h <= 19; h++) for (const m of ['00', '30']) {
        const b = document.createElement('button'); const busy = ((h * 7 + (m === '30' ? 3 : 0) + seed) % 5) === 0;
        b.className = 'slot' + (busy ? ' busy' : ''); b.disabled = busy; b.textContent = `${h}:${m}`;
        if (busy) b.title = slots.dataset[lang()];
        slots.append(b);
      }
    };
    bk.addEventListener('click', e => {
      const c = e.target.closest('button'); if (!c || c.disabled) return;
      const p = c.closest('.bkp'); if (!p) return;
      const st = +p.dataset.step;
      if (st === 0) { choice.s = c.textContent; fillDays(); go(1); }
      else if (st === 1) { choice.d = c.dataset.v; fillSlots(parseInt(choice.d)); go(2); }
      else if (st === 2) { choice.t = c.textContent; bk.querySelector('.bksum').textContent = `${choice.s} · ${choice.d} · ${choice.t}`; go(3); }
    });
    lis.forEach((l, k) => l.addEventListener('click', () => { if (l.classList.contains('done')) go(k); }));
    go(0);
  }

  // калькулятор ремонта
  const calc = document.querySelector('.calc');
  if (calc) {
    const r = calc.querySelector('input[type=range]');
    const upd = () => {
      const a = +r.value, t = calc.querySelector('input[name=rt]:checked');
      const ex = [...calc.querySelectorAll('.chk input:checked')].reduce((s, i) => s + +i.value, 0);
      calc.querySelector('.av2').textContent = a;
      const total = a * (+t.value + ex);
      const el = calc.querySelector('.ctot'), from = +el.dataset.v || 0; el.dataset.v = total;
      const t0 = performance.now();
      const anim = now => { const k = Math.min(1, (now - t0) / 400); el.textContent = fmt(Math.round(from + (total - from) * k)); if (k < 1) requestAnimationFrame(anim); };
      requestAnimationFrame(anim);
      calc.querySelector('.cd2').textContent = Math.round(a * 0.35 * +t.dataset.k + 7);
      r.style.setProperty('--p', ((a - r.min) / (r.max - r.min) * 100) + '%');
    };
    calc.addEventListener('input', upd); upd();
  }
}
