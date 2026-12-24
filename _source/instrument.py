"""Apply after generation, including pages maintained outside the legacy builder."""
from pathlib import Path
import re, shutil

def apply(out):
    root = Path(out)
    static = Path(__file__).parent/'static'
    counters = (static/'counters.html').read_text(encoding='utf8').strip()
    for name in ('main.js','funnel.js'):
        shutil.copyfile(static/name,root/name)
    for p in root.rglob('*.html'):
        s = p.read_text(encoding='utf8')
        if p.name not in ('index.html','404.html') or '</head>' not in s: continue
        lang = re.search(r'<html[^>]*lang="(\w+)',s)
        lang = lang[1][:2] if lang else 'uz'
        if 'googletagmanager.com/gtag/js' not in s:
            s = s.replace('</head>',counters+'\n</head>',1)
        if '/funnel.js?' not in s:
            s = s.replace('</head>','<script defer src="/funnel.js?v=1"></script>\n</head>',1)
        s = re.sub(r'main\.js\?v=\d+', 'main.js?v=1798100001',s)
        s = s.replace('THEPLAN_UZ','SAYTCHI_UZ_BOT')
        s = re.sub(r'href="https://t\.me/SAYTCHI_UZ_BOT(?:\?text=[^"]*)?"',
                   f'href="https://t.me/SAYTCHI_UZ_BOT?start={lang}_site"',s)
        s = re.sub(r'<form(?![^>]*ym-hide-content)([^>]*?)class="',r'<form\1class="ym-hide-content ',s)
        s = s.replace('<form onsubmit=', '<form class="ym-hide-content" onsubmit=')
        if '/demo/' in p.as_posix():
            s = s.replace("set(l);document.querySelectorAll('.lsw button').forEach(b=>b.onclick",
              "if(location.hash==='#ru'||location.hash==='#uz')l=location.hash.slice(1);set(l);document.querySelectorAll('.lsw button').forEach(b=>b.onclick") if 'location.hash.slice(1)' not in s else s
        elif lang in ('ru','uz'):
            s = re.sub(r'(href="(?:\.\./|/|\./)*demo/[\w-]+/(?:index\.html)?)"',r'\1#'+lang+'"',s)
        if 'THEPLAN_UZ' in s or s.count('googletagmanager.com/gtag/js')!=1 or s.count('/funnel.js?')!=1:
            raise ValueError(p)
        p.write_bytes(s.encode('utf8'))

if __name__=='__main__':
    apply(Path(__file__).resolve().parents[1]/'public')
