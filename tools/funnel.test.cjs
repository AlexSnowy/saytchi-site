const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const root = __dirname + '/../public/';
const js = fs.readFileSync(root+'funnel.js','utf8');
const main = fs.readFileSync(root+'main.js','utf8');
assert(!/generate_lead|\?text=/.test(main));
for (const lang of ['ru','uz','en']) {
  const events=[], goals=[], listeners={}, formEvents={};
  const tg={closest:()=>null, matches:s=>s.includes('SAYTCHI')};
  const f={hp:{value:''}, closest:()=>null, addEventListener:(k,fn)=>formEvents[k]=fn};
  const context={URL,URLSearchParams,location:{pathname:'/'+lang+'/',search:'?utm_source=email&utm_campaign=b2b',hostname:'mijozbor.uz'},
    window:{gtag:(_,name,v)=>events.push([name,v]),ym:(_,__,name)=>goals.push(name)},
    document:{documentElement:{lang,scrollHeight:2000},querySelectorAll:s=>s.includes('SAYTCHI')||s==='a,button'?[tg]:s==='form[data-api]'?[f]:[],addEventListener:(k,fn)=>listeners[k]=fn},
    innerHeight:500,scrollY:1500,addEventListener:(k,fn)=>listeners[k]=fn};
  vm.runInNewContext(js,context);
  assert(tg.href.includes('?start='+lang+'_site_'));
  assert(/start=[\w-]{1,64}$/.test(tg.href));
  formEvents.input();formEvents.input();
  context.window.mbFunnel.result(f,true);
  context.window.mbFunnel.result(f,false);
  f.hp.value='spam';context.window.mbFunnel.result(f,true);
  listeners.scroll();listeners.scroll();
  listeners.click({target:{closest:s=>s.startsWith('a,')?tg:null}});
  assert.deepEqual(events.map(x=>x[0]),['lead_start','generate_lead','lead_error',...Array(4).fill('scroll_depth'),'contact_telegram']);
  assert.equal(goals.filter(x=>x==='lead').length,1);
  assert(context.window.mbFunnel.context(f).includes('email-na-b2b'));
}
console.log('GA4, Metrika, Telegram, forms, scroll and attribution OK');
