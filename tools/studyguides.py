"""HTML study guides (Frank, 16 Dec 2026): Frank's own P2 study guide .docx is the base (nothing added,
no subjects changed); only the approved interleaving moves are applied (one practice exercise leaves a
lesson and returns ~2 weeks later as 'Review: <par> ex N'). Underlines and bold kept."""
import sys, re, html as H, json
from docx import Document
from docx.oxml.ns import qn
SRC = '/tmp/sg/'
OUT = '/home/user/lessons/studyguides/'
# (src week, src day, exercise, paragraph, target week, target day)
MOVES = {
 # 2 Jan 2027: Tue 5 Jan cancelled and new timetable from 25 Jan; every review exercise moved along with its receiving lesson
 '1HVT': [(1,'Wed','28','4.2',3,'Wed'),(1,'Thu','36','4.2',3,'Thu'),(1,'Fri','46','4.3',4,'Tue'),(2,'Tue','51','4.3',4,'Wed'),
          (2,'Wed','54','4.3',4,'Fri'),(2,'Fri','58','4.3',5,'Tue'),(3,'Tue','71','4.4',5,'Wed'),(3,'Wed','73','4.4',5,'Thu'),
          (3,'Thu','83','4.5',5,'Fri'),(4,'Tue','90','4.5',6,'Tue')],
 '2HT': [(1,'Wed','22','4.2',3,'Wed'),(1,'Thu','28','4.2',3,'Thu'),(1,'Fri','40','4.3',4,'Wed'),(2,'Wed','44','4.3',4,'Thu'),
         (2,'Fri','56','4.4',5,'Wed'),(3,'Wed','59','4.4',5,'Thu'),(3,'Thu','71','4.5',5,'Fri'),(4,'Wed','75','4.5',6,'Wed')],
 '2VTb': [(1,'Wed','25','4.2',3,'Wed'),(2,'Tue','42','4.3',4,'Wed'),(2,'Wed','46','4.3',4,'Thu'),(2,'Fri','56','4.4',5,'Wed'),
          (3,'Tue','59','4.4',5,'Thu'),(3,'Wed','71','4.5',5,'Fri'),(4,'Wed','75','4.5',6,'Wed')],
 '3HT': [(1,'Fri','8','5.1',3,'Thu'),(2,'Wed','13','5.1',4,'Tue'),(2,'Fri','23','5.2',4,'Thu'),(3,'Wed','26','5.2',5,'Tue'),
         (3,'Thu','40','5.3',5,'Wed'),(4,'Tue','47','5.3',6,'Tue'),(4,'Thu','59','5.4',5,'Thu')],
 '3VT': [(3,'Tue','12','5.1',4,'Fri'),(3,'Thu','20','5.1',5,'Thu'),(4,'Wed','34','5.2',5,'Fri'),(4,'Thu','36','5.2',6,'Thu'),
         (4,'Fri','52','5.3',6,'Fri'),(5,'Wed','56','5.3',7,'Wed')],
}
# typo fixes Frank confirmed: (class, week, day, old token, new token); 2VTb "10" -> 70 and 1HVT 1,2 are fixed in the Word files since 2 Jan 2027
FIXES = []
TITLE = {'1HVT': '1HVT', '2HT': '2HT', '2VTb': '2VTb', '3HT': '3HT', '3VT': '3VT'}

def cell_lines(cell):
    """list of lines; each line = list of (char, underline, bold)"""
    lines = []
    for p in cell.paragraphs:
        cur = []
        for r in p.runs:
            u = bool(r.underline); b = bool(r.bold)
            for el in r._r:
                if el.tag == qn('w:t'):
                    cur += [(ch, u, b) for ch in (el.text or '')]
                elif el.tag in (qn('w:br'), qn('w:cr')):
                    lines.append(cur); cur = []
                elif el.tag == qn('w:tab'):
                    cur.append((' ', u, b))
        lines.append(cur)
    # drop trailing empty lines
    while lines and not ''.join(c for c, _, _ in lines[-1]).strip(): lines.pop()
    return lines

def shade(cell):
    s = cell._tc.find('.//' + qn('w:shd'))
    f = s.get(qn('w:fill')) if s is not None else None
    return f if f and f not in ('auto', 'FFFFFF') else None

def render(chars):
    out = ''; i = 0
    while i < len(chars):
        u, b = chars[i][1], chars[i][2]; j = i
        while j < len(chars) and chars[j][1:] == (u, b): j += 1
        t = H.escape(''.join(c for c, _, _ in chars[i:j]))
        if u and t.strip(): t = f'<u>{t}</u>'
        if b and t.strip(): t = f'<b>{t}</b>'
        out += t; i = j
    return out

def remove_ex(chars, ex):
    """remove the comma-separated token equal to ex (keeps prefixes like 'Ch4: ')"""
    s = ''.join(c for c, _, _ in chars)
    for m in re.finditer(r'(?<![\w])(\d+[a-z]*)(?![\w])', s):
        if m.group(1) == ex:
            a, b = m.start(), m.end()
            # remove the token and ONE adjacent comma (+spaces)
            rest = s[b:]
            mm = re.match(r'\s*,\s*', rest)
            if mm: b += mm.end()
            else:
                before = s[:a]; mb = re.search(r'\s*,\s*$', before)
                if mb: a = mb.start()
            return chars[:a] + chars[b:], True
    return chars, False

def build(cls):
    d = Document(SRC + f'{cls}.docx')
    title = [p.text.strip() for p in d.paragraphs if p.text.strip()][0]
    t = d.tables[0]
    rows = []
    for r in t.rows[1:]:
        c = r.cells
        week = c[0].text.strip()
        days = [''.join(ch for ch, _, _ in l).strip() for l in cell_lines(c[1])]
        asg = cell_lines(c[2]); det = [render(l) for l in cell_lines(c[3])]
        merged = c[2]._tc is c[3]._tc or (c[2].text.strip() == c[3].text.strip() and not days)
        rows.append(dict(week=week, days=days, asg=asg, det=det, shade=shade(c[2]), merged=merged, review={}))
    for fc, fw, fd, old, new in FIXES:
        if fc != cls: continue
        r = next(r for r in rows if r['week'] == str(fw)); i = r['days'].index(fd); ch = r['asg'][i]
        s = ''.join(c for c, _, _ in ch); m = re.search(r'(?<![\w])' + old + r'(?![\w])', s)
        u, b = ch[m.start()][1:]
        r['asg'][i] = ch[:m.start()] + [(c, u, b) for c in new] + ch[m.end():]
    # apply moves
    log = []
    for sw, sd, ex, par, tw, td in MOVES.get(cls, []):
        src = next(r for r in rows if r['week'] == str(sw)); i = src['days'].index(sd)
        src['asg'][i], ok = remove_ex(src['asg'][i], ex)
        if not ok: raise SystemExit(f'{cls}: exercise {ex} not found in week {sw} {sd}: {render(src["asg"][i])}')
        tgt = next(r for r in rows if r['week'] == str(tw)); k = tgt['days'].index(td)
        tgt['review'].setdefault(k, []).append((par, ex))
        log.append(f'{cls}: {ex} moved wk{sw} {sd} -> wk{tw} {td}')
    tests = [[x.text.strip() for x in r.cells] for r in d.tables[1].rows] if len(d.tables) > 1 else []
    # html
    trs = ''
    for r in rows:
        if not r['days']:
            txt = render(r['asg'][0]) if r['asg'] else ''
            st = f' style="background:#{r["shade"]}"' if r['shade'] else ''
            trs += f'<tr class="full" data-week="{r["week"]}"><td class="wk">{H.escape(r["week"])}</td><td colspan="3" class="brk"{st}>{txt}</td></tr>'
            continue
        n = max(len(r['days']), len(r['asg']), 1)
        lines = ''
        for i in range(n):
            a = render(r['asg'][i]) if i < len(r['asg']) else ''
            rv = r['review'].get(i)
            if rv:
                a += (' <span class="rev">+ Review: ' + ', '.join(f'{p} ex {e}' for p, e in rv) + '</span>')
            lines += f'<div class="ln"><span class="day">{H.escape(r["days"][i]) if i < len(r["days"]) else ""}</span><span class="asg">{a}</span></div>'
        trs += (f'<tr data-week="{r["week"]}"><td class="wk">{H.escape(r["week"])}</td><td colspan="2" class="lines">{lines}</td>'
                f'<td class="det">{"<br>".join(r["det"])}</td></tr>')
    ttab = ''
    if tests:
        ttab = '<h2>Tests</h2><table class="tests"><tr>' + ''.join(f'<th>{H.escape(x)}</th>' for x in tests[0]) + '</tr>' + ''.join(
            '<tr>' + ''.join(f'<td>{H.escape(x)}</td>' for x in row) + '</tr>' for row in tests[1:]) + '</table>'
    # one-click links to the other classes' study guides in the top bar
    nav = '<nav class="cls" aria-label="Study guides">' + ''.join(
        f'<a href="{c}.html"' + (' aria-current="page"' if c == cls else '') + f'>{c}</a>' for c in sorted(MOVES)) + '</nav>'
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="../img/favicon.svg"><link rel="icon" type="image/png" sizes="32x32" href="../img/favicon-32.png"><title>{H.escape(cls)} study guide</title>
<style>
 body{{font-family:Calibri,"Segoe UI",Arial,sans-serif;background:#f7f6fb;color:#26285e;margin:0}}
 header{{background:#d72323;color:#fff;padding:16px 28px;display:flex;align-items:center;gap:18px}}
 header a.home{{color:#fff;text-decoration:none;font-weight:bold;border:2px solid #fff;border-radius:18px;padding:4px 14px;font-size:16px}}
 header h1{{margin:0;font-size:26px;flex:1}}
 header img{{height:44px;background:#fff;border-radius:8px;padding:4px 8px}}
 main{{max-width:980px;margin:0 auto;padding:20px 24px 40px}}
 table.sg{{width:100%;border-collapse:collapse;background:#fff;font-size:19px}}
 table.sg th{{background:#3c4090;color:#fff;text-align:left;padding:8px 10px}}
 table.sg td{{border-top:2px solid #26285e;padding:6px 10px;vertical-align:top}}
 td.wk{{font-weight:bold;width:56px;text-align:center}}
 .ln{{display:flex;gap:12px;padding:2px 0}} .day{{width:44px;flex:none;color:#6b6e96}}
 td.det{{font-size:16px;color:#6b6e96;width:34%}}
 td.brk{{text-align:center;font-weight:bold}}
 .rev{{color:#0e7c7b;font-style:italic;white-space:nowrap}}
 tr.now td{{background:#fff7d6}} tr.now td.wk{{background:#ffd54a}}
 h2{{margin-top:30px}} table.tests{{border-collapse:collapse;background:#fff;font-size:18px}}
 table.tests th,table.tests td{{border:1px solid #d9d8ea;padding:6px 14px;text-align:left}} table.tests th{{background:#3c4090;color:#fff}}
 p.note{{color:#6b6e96;font-size:16px}}
 nav.cls{{display:flex;gap:6px}} nav.cls a{{color:#fff;text-decoration:none;font-weight:bold;font-size:16px;border-radius:18px;padding:6px 12px;background:#a81717}}
 nav.cls a:hover{{background:#7f0f0f}} nav.cls a[aria-current]{{background:#fff;color:#d72323}}
 @media(min-width:701px){{header{{position:sticky;top:0;z-index:2}}}}
 @media(max-width:1500px){{header{{flex-wrap:wrap;gap:10px 14px;padding:12px 24px}} header h1{{flex:1 0 100%;order:3;font-size:22px}} header img{{margin-left:auto}}}}
 @media(max-width:700px){{header{{gap:10px;padding:14px 18px}} header h1{{flex:1 1 0;font-size:20px}} header img{{order:4}} nav.cls{{order:2;flex:1 0 100%}} nav.cls a{{flex:1;text-align:center;padding:8px 0}}}}
 @media print{{header{{position:static}} header a.home,nav.cls{{display:none}} tr.now td{{background:none}}}}
</style></head><body>
<header><a class="home" href="../index.html#guides">⌂ All study guides</a><a class="home" target="_blank" rel="noopener" href="https://fahgorissen-hash.github.io/Maths-practice-SNLTTO/knowledge-web/">★ Knowledge web</a>{nav}<h1>{H.escape(title)}</h1><img src="../img/logo.png" alt="St. Nicolaas Lyceum"></header>
<main>
<p class="note">Underlined assignments are the key assignments. <span class="rev">+ Review: 4.2 ex 28</span> means: make exercise 28 of paragraph 4.2 again, to keep it fresh. The yellow row is this week.</p>
<table class="sg"><tr><th>Week</th><th colspan="2">Day · Assignments</th><th>Details</th></tr>{trs}</table>
{ttab}
</main>
<script>
(function(){{var d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()+4-(d.getDay()||7));var y=new Date(d.getFullYear(),0,1);
var w=Math.ceil(((d-y)/864e5+1)/7);document.querySelectorAll('tr[data-week]').forEach(function(r){{if(r.dataset.week===String(w))r.classList.add('now')}});}})();
</script>
</body></html>'''
    open(OUT + f'{cls}.html', 'w').write(page)
    return log

if __name__ == '__main__':
    import os; os.makedirs(OUT, exist_ok=True)
    for c in MOVES:
        for l in build(c): print(l)
        print('ok', c)
