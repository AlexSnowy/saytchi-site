(() => {
  'use strict';
  const root = document.documentElement;
  const demo = location.pathname.startsWith('/demo/');
  const lang = () => demo ? (root.classList.contains('L-ru') ? 'ru' : 'uz') : root.lang.slice(0,2);
  const slug = location.pathname.split('/').filter(x => /^[a-z0-9-]+$/.test(x) && !['ru','uz-kr','uz-lat','en','demo'].includes(x)).pop() || 'home';
  const page = (demo ? 'demo-' : '') + slug;
  const query = new URLSearchParams(location.search);
  const clean = s => /^[a-zA-Z][\w-]{0,23}$/.test(s || '') && !/\d{7}/.test(s) ? s : '';
  const incoming = ['source','medium','campaign','content'].map(k => clean(query.get('utm_' + k)));
  let source = 'direct';
  try {
    const host = new URL(document.referrer).hostname;
    if (host !== location.hostname) source = /(^|\.)google\./.test(host) ? 'google' : /(^|\.)yandex\./.test(host) ? 'yandex' : host === 't.me' ? 'telegram' : 'referral';
  } catch {}
  let campaign = incoming.some(Boolean) ? incoming.map(x => x || 'na').join('-') : source;
  try {
    if (campaign === 'direct') campaign = sessionStorage.getItem('mb_campaign') || campaign;
    if (!/^[\w-]{1,99}$/.test(campaign)) campaign = 'direct';
    sessionStorage.setItem('mb_campaign', campaign);
  } catch {}
  const blocks = [...document.querySelectorAll('section,article,header,footer,main,#xp')];
  const block = el => {
    const b = el.closest('section,article,header,footer,main,#xp');
    if (!b) return el.closest('.fab,.dfab') ? 'floating' : 'other';
    return b.id || (b.className || b.tagName).split(' ').filter(x => !['band','rv','in'].includes(x)).join('-').slice(0,28) + '_' + blocks.indexOf(b);
  };
  function emit(name, params = {}) {
    const data = {page_id: page, lang: lang(), mb_campaign: campaign, ...params};
    try { window.gtag?.('event', name, data); } catch {}
    try { window.ym?.(114815831, 'reachGoal', ({generate_lead:'lead',contact_telegram:'telegram',contact_phone:'phone'})[name] || name, data); } catch {}
  }
  const links = [...document.querySelectorAll('a,button')];
  const position = el => block(el) + '_' + links.indexOf(el);
  const telegram = 'a[href^="https://t.me/SAYTCHI_UZ_BOT"]';
  const tag = id => [lang(),'site',id,page.slice(0,19),campaign.slice(0,16)].join('_').replace(/[^a-zA-Z0-9_-]/g,'').slice(0,64);
  function updateLinks() {
    document.querySelectorAll(telegram).forEach(a => {
      a.href = 'https://t.me/SAYTCHI_UZ_BOT?start=' + tag(position(a));
    });
  }
  updateLinks();
  if (demo) new MutationObserver(updateLinks).observe(root,{attributes:true,attributeFilter:['class','lang']});
  const formId = f => f.closest('#xp') ? 'exit' : 'main';
  const started = new WeakSet();
  let cta = 'direct';
  const depth = new Set();
  function scrollDepth() {
    const height = root.scrollHeight;
    if (height <= innerHeight) return;
    for (const pct of [25,50,75,100]) if (!depth.has(pct) && (scrollY + innerHeight + 1)*100 >= height*pct) {
      depth.add(pct);
      emit('scroll_depth',{percent_scrolled:pct});
    }
  }
  addEventListener('scroll',scrollDepth,{passive:true});
  addEventListener('load',scrollDepth);
  document.addEventListener('click', e => {
    const a = e.target.closest('a,button,[data-pick]');
    const img = e.target.closest('img,picture');
    if (img) emit('image_click',{section_id:block(img), image_index:[...document.images].indexOf(img)});
    if (!a) return;
    const id = position(a);
    const info = {cta_id:id,section_id:block(a)};
    if (a.matches(telegram)) emit('contact_telegram',info);
    else if (a.matches('a[href^="tel:"]')) emit('contact_phone',info);
    else if (a.matches('a[href*="/demo/"],a[href^="demo/"],a[href*="keys-"],[data-pick]')) emit('portfolio_click',info);
    else if (a.matches('a[href*="narxlar"],a[href$="#prices"]')) emit('prices_click',info);
    else emit('cta_click',info);
    if (a.matches('a[href$="#lead"],[data-pick]')) cta = id;
  },true);
  document.querySelectorAll('details').forEach((d,i) => d.addEventListener('toggle',() => {
    if (d.open) emit('faq_open',{section_id:block(d),question_index:i});
  }));
  document.querySelectorAll('form[data-api]').forEach(f => {
    f.addEventListener('input',() => {
      if (!started.has(f)) {
        started.add(f);
        emit('lead_start',{form_id:formId(f),cta_id:cta});
      }
    });
    f.addEventListener('invalid',() => emit('lead_invalid',{form_id:formId(f)}),true);
  });
  window.mbFunnel = {
    context: f => [formId(f),cta,campaign].join('/'),
    fallback: () => 'https://t.me/SAYTCHI_UZ_BOT?start=' + tag('fallback'),
    result(f,ok) {
      if (f.hp.value) return;
      emit(ok ? 'generate_lead' : 'lead_error',{form_id:formId(f),cta_id:cta});
      if (ok) started.delete(f);
    }
  };
  if (!('IntersectionObserver' in window)) return;
  const visible = new Set(), seen = new Set(), time = new Map(), active = new Map();
  function sync() {
    const now = performance.now();
    for (const [b,t] of active) if (document.hidden || !visible.has(b)) {
      time.set(b,(time.get(b)||0)+now-t);
      active.delete(b);
    }
    if (!document.hidden) for (const b of visible) {
      if (!seen.has(b)) {
        seen.add(b);
        emit('section_view',{section_id:block(b)});
      }
      if (!active.has(b)) active.set(b,now);
    }
  }
  const io = new IntersectionObserver(entries => {
    for (const e of entries) {
      if (e.isIntersecting && e.intersectionRect.height > 0) visible.add(e.target);
      else visible.delete(e.target);
    }
    sync();
  },{rootMargin:'-10% 0px -10% 0px'});
  blocks.filter(b=>!b.matches('main,header,footer')).forEach(b=>io.observe(b));
  function flush() {
    sync();
    const now = performance.now();
    for (const [b,t] of active) { time.set(b,(time.get(b)||0)+now-t); active.set(b,now); }
    for (const [b,ms] of time) if (ms >= 1000) {
      emit('section_time',{section_id:block(b),visible_seconds:Math.floor(ms/1000)});
      time.delete(b);
    }
  }
  document.addEventListener('visibilitychange',()=>document.hidden ? flush() : sync());
  addEventListener('pagehide',flush);
})();
