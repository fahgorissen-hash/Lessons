"""Build self-contained lesson pages from src/<class>/<lesson>.html.
usage: python3 tools/build.py src/1HVT/4.1B.html [--seating plan.png --out teacher.html]
Online build (default): no seating plan, written to the path in the meta 'out:' line.
Teacher build: --seating embeds the plan image; write it OUTSIDE the repo (never commit it)."""
import sys, re, os, base64, html, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--seating'); ap.add_argument('--out')
a = ap.parse_args()
src = open(a.src, encoding='utf-8').read()
meta = dict(re.findall(r'^(\w+):\s*(.*)$', re.search(r'<!--meta(.*?)-->', src, re.S).group(1), re.M))
body = re.sub(r'<!--meta.*?-->', '', src, flags=re.S)
css = open(os.path.join(ROOT, 'kit/lesson.css'), encoding='utf-8').read()
js = open(os.path.join(ROOT, 'kit/lesson.js'), encoding='utf-8').read()
if a.seating:
    b64 = base64.b64encode(open(a.seating, 'rb').read()).decode()
    plan = f'<img src="data:image/png;base64,{b64}" alt="Seating plan">'
else:
    plan = ''
body = body.replace('{{SEATING}}', plan)
def emb(m):
    p = os.path.join(ROOT, m.group(1))
    return 'srcdoc="' + html.escape(open(p, encoding='utf-8').read(), quote=True) + '"'
body = re.sub(r'data-src="([^"]+)"', emb, body)
foot = f'<div class="foot">St. Nicolaas Lyceum · {meta["class"]} · {meta.get("foot", meta["name"])}</div>'
body = re.sub(r'(<section class="slide[^>]*>)', r'\1<div class="bar"></div><div class="school">St. Nicolaas<br>Lyceum</div>' + foot.replace('\\', '\\\\'), body)
depth = meta['out'].count('/')
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{meta["class"]} · {meta["title"]}</title><style>{css}</style></head>
<body><div id="stage">{body}</div>
<script>window.LESSON_HOME="{'../' * depth}index.html";</script><script>{js}</script></body></html>'''
out = a.out or os.path.join(ROOT, meta['out'])
open(out, 'w', encoding='utf-8').write(page); print(out, len(page))
