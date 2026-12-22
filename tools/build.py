"""Build self-contained lesson pages from src/<class>/<lesson>.html.
usage: python3 tools/build.py src/1HVT/4.1B.html [--seating plan.png --out teacher.html]
Online build (default): no seating plan, written to the path in the meta 'out:' line.
Teacher build: --seating embeds the plan image; write it OUTSIDE the repo (never commit it)."""
import sys, re, os, base64, html, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--seating'); ap.add_argument('--out')
a = ap.parse_args()
src = open(a.src, encoding='utf-8').read()
meta = dict(re.findall(r'^(\w+):[ \t]*(.*)$', re.search(r'<!--meta(.*?)-->', src, re.S).group(1), re.M))
body = re.sub(r'<!--meta.*?-->', '', src, flags=re.S)
css = open(os.path.join(ROOT, 'kit/lesson.css'), encoding='utf-8').read()
js = open(os.path.join(ROOT, 'kit/lesson.js'), encoding='utf-8').read()
plan_path = a.seating or (os.path.join(ROOT, meta['plan']) if meta.get('plan') else None)
# PRIVACY (Frank 17 Dec): the online build has NO seating plan picture; slide 1 loads it from Frank's private Drive folder
# through the password-gated Apps Script (kit/lesson.js). Only a teacher build (--seating) embeds a local picture.
if a.seating: plan = f'<img src="{a.seating}" alt="Seating plan">'
elif meta.get('plan'): plan = f'<div class="seatwrap" data-plan="{meta["class"]}"><img class="seatplan" alt="Seating plan"><button class="seatbtn">Show the seating plan</button></div>'
else: plan = ''
body = body.replace('{{SEATING}}', plan)
import re as _re
def _scale(body):
    # TYPE SCALE: inline font sizes below 28px are dropped so the kit scale applies everywhere
    def f(m):
        v=float(m.group(1));return '' if v<28 else m.group(0)
    return _re.sub(r'font-size:\s*([0-9.]+)px;?',f,body)

def img(m):
    p = m.group(1)
    p = p if os.path.isabs(p) else os.path.join(ROOT, p)
    ext = os.path.splitext(p)[1][1:].lower().replace('jpg', 'jpeg').replace('svg', 'svg+xml')
    return 'src="data:image/%s;base64,%s"' % (ext, base64.b64encode(open(p, 'rb').read()).decode())
body = _scale(body)
body = re.sub(r'src="((?!data:|http)[^"]+\.(?:png|jpe?g|svg))"', img, body)
def emb(m):
    p = os.path.join(ROOT, m.group(1))
    return 'srcdoc="' + html.escape(open(p, encoding='utf-8').read(), quote=True) + '"'
body = re.sub(r'data-src="([^"]+)"', emb, body)
FAV = 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img', 'favicon.svg'), 'rb').read()).decode()
LOGO = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img', 'logo.png'), 'rb').read()).decode()
foot = f'<div class="foot">St. Nicolaas Lyceum · {meta["class"]} · {meta.get("foot", meta["name"])}</div>'
body = re.sub(r'(<section class="slide[^>]*>)', r'\1<div class="bar"></div><div class="clock"></div><div class="school"><img src="' + LOGO + '" alt="St. Nicolaas Lyceum"></div>' + foot.replace('\\', '\\\\'), body)
depth = meta['out'].count('/')
# meta 'private: yes' = no student names in the page (Frank 17 Dec: names may not be public)
names = '' if meta.get('private') else open(os.path.join(ROOT, 'kit/names.js'), encoding='utf-8').read()
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="{FAV}"><title>{meta["class"]} · {meta["title"]}</title><style>{css}{(':root{--accent:'+meta['accent']+'}') if meta.get('accent') else ''}</style></head>
<body><div id="stage">{body}</div>
<script>window.LESSON_CLASS="{meta['class']}";</script><script>{names}</script><script>window.LESSON_HOME="https://fahgorissen-hash.github.io/Lessons/#{meta['class']}";</script><script>{js}</script></body></html>'''
out = a.out or os.path.join(ROOT, meta['out'])
open(out, 'w', encoding='utf-8').write(page); print(out, len(page))
