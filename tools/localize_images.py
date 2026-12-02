#!/usr/bin/env python3
"""Скачивает фото Unsplash, на которые ссылаются страницы, в public/img/u/*.webp и переписывает ссылки на свой домен.
Запускается в GitHub Actions перед публикацией. Если фото не скачалось — ссылка остаётся прежней."""
import hashlib, html, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = sys.argv[1] if len(sys.argv) > 1 else "public"
DST = os.path.join(ROOT, "img", "u")
os.makedirs(DST, exist_ok=True)
URL = re.compile(r"https://images\.unsplash\.com/photo-[^\s\"'),]+")

files = [os.path.join(d, f) for d, _, fs in os.walk(ROOT) for f in fs if f.endswith((".html", ".css"))]
urls = set()
for p in files:
    urls.update(html.unescape(u) for u in URL.findall(open(p, encoding="utf-8").read()))

def name(u):
    return hashlib.sha1(u.encode()).hexdigest()[:16] + ".webp"

def get(u):
    out = os.path.join(DST, name(u))
    if os.path.exists(out) and os.path.getsize(out) > 500:
        return u, True
    src = re.sub(r"([?&])auto=format", r"\1fm=webp", u)
    if "fm=webp" not in src:
        src += ("&" if "?" in src else "?") + "fm=webp"
    try:
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 (site build)"})
        data = urllib.request.urlopen(req, timeout=30).read()
        if len(data) < 500:
            return u, False
        open(out, "wb").write(data)
        return u, True
    except Exception as e:
        print("skip", u[:80], e)
        return u, False

with ThreadPoolExecutor(16) as ex:
    ok = dict(ex.map(get, sorted(urls)))
done = {u for u, v in ok.items() if v}
print(f"images: {len(done)}/{len(urls)} localized")

for p in files:
    s = open(p, encoding="utf-8").read()
    def rep(m):
        raw = m.group(0); u = html.unescape(raw)
        return f"/img/u/{name(u)}" if u in done else raw
    s2 = URL.sub(rep, s)
    if s2 != s:
        open(p, "w", encoding="utf-8").write(s2)
