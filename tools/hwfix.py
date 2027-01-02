"""Frank's standing rules (15 Dec 2026) applied to every src lesson:
1. Homework slide = study-guide snapshot with red ellipse (img/sg/<class>-<lesson>.png) + short lines.
2. The homework slide appears right after the WORDS slide AND at its old place.
3. The 'Asking for help' (language support) slide goes right before the exit ticket."""
import re, sys, os, html as H
SEC = re.compile(r'<section\b.*?</section>\s*', re.S)
def title(s):
    m = re.search(r'data-title="([^"]*)"', s); return H.unescape(m.group(1)) if m else ''
def lines_of(s):
    out = []
    for li in re.findall(r'<li>(.*?)</li>', s, re.S):
        for part in li.split('<br>'):
            if 'homework for next class' not in part and part.strip(): out.append(part.strip())
    rows = re.findall(r'<tr>(.*?)</tr>', s, re.S)
    for r in rows:
        c = [re.sub(r'<[^>]+>', ' ', x).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)]
        if len(c) == 2 and re.sub(r'\s+', ' ', c[0]).replace('Whatto', 'What to') in ('What to do?', 'Bring on 6 January'):
            out.append(('Bring on 6 January: ' + c[1][0].lower() + c[1][1:]) if c[0].startswith('Bring') else c[1])
    return out or ['Write this in your Plenda.']
def hw(img, lines):
    lis = ''.join(f'<li>{l}</li>' for l in lines)
    return (f'<section class="slide" data-hw="1" data-title="Let\'s begin! Homework">\n  <div class="title-box" style="margin:0 0 22px 0">Let\'s begin!</div>\n'
            f'  <div class="row"><div class="col" style="flex:none"><img src="{img}" style="height:470px;width:auto;border:1px solid #d9d8ea;border-radius:8px"></div>\n'
            f'  <div class="col"><ul class="goals hwl">{lis}</ul></div></div>\n</section>\n')

# Frank 15 Dec: no "Done early" on the homework slide; instead a motivational quote + a study tip, different every lesson.
MOTIV = {
 '1HVT/4.1B': ('The only way to learn mathematics is to do mathematics.', 'Paul Halmos', 'Do your homework on the same day as the lesson: the explanation is still fresh.'),
 '1HVT/4.1C': ('Mathematics is not about numbers, equations, computations, or algorithms: it is about understanding.', 'William Thurston', 'After every answer, ask yourself: does this make sense in real life?'),
 '2HT/4.1A': ('Do not worry about your difficulties in mathematics. I can assure you mine are still greater.', 'Albert Einstein', 'Stuck? Read the worked example in the book again, then try the exercise once more.'),
 '2HT/4.1B': ('The essence of mathematics lies in its freedom.', 'Georg Cantor', 'Draw it first: a quick sketch or diagram often shows you the way.'),
 '2VTb/4.1C': ('Nothing in life is to be feared, it is only to be understood.', 'Marie Curie', 'Check your answers with the worked solutions and mark your mistakes in red: mistakes are how you learn.'),
 '1HVT/4.2A': ('The beauty of mathematics only shows itself to more patient followers.', 'Maryam Mirzakhani', 'Make the homework in small steps: do two assignments, check them, then do the next two.'),
 '2HT/4.2A': ('It is not that I am so smart, it is just that I stay with problems longer.', 'Albert Einstein', 'Count your homework time: work for 25 minutes, then take a 5-minute break.'),
 '2VTb/4.2A': ('Mathematics is the art of giving the same name to different things.', 'Henri Poincaré', 'Before you start an exercise, write down in one sentence what the question asks.'),
 '3HT/5.1A': ('Mathematics is not a spectator sport.', 'George Pólya', 'Check every equation you solve: put your x back into the equation and see if both sides are equal.'),
 '3VT/3.5A': ('Symmetry is what we see at a glance.', 'Blaise Pascal', 'Make a summary card for this chapter: one rule per line, with one small example next to it.'),
 '3VT/3.4B': ('Pure mathematics is, in its way, the poetry of logical ideas.', 'Albert Einstein', 'Explain one exercise out loud to someone at home: if you can explain it, you understand it.'),
}
def motiv(sec, key):
    sec = re.sub(r'<li>Done early\?[^<]*</li>', '', sec)
    sec = re.sub(r'\s*<div class="motiv">.*?</div></div>', '', sec, flags=re.S)
    if key in MOTIV:
        q, who, tip = MOTIV[key]
        box = (f'\n  <div class="motiv"><div class="mq">“{q}”<span class="mw"> – {who}</span></div>'
               f'<div class="mt"><b>Study tip:</b> {tip}</div></div>')
        sec = sec.replace('</ul></div>', '</ul></div><div class="col motivcol">' + box + '</div>', 1)
    return sec

# Frank 16 Dec: slide 1 (welcome + seating plan) shows the homework that was due for TODAY:
# the previous lesson line in the HTML study guide (studyguides/<class>.html), reviews included.
WHEN = {'1HVT/4.1B': ('51', 'Wed'), '1HVT/4.1C': ('51', 'Thu'), '1HVT/4.2A': ('1', 'Wed'),
        '2HT/4.1A': ('51', 'Wed'), '2HT/4.1B': ('51', 'Thu'), '2VTb/4.1C': ('51', 'Wed'), '3VT/3.4B': ('51', 'Thu'),
        '3HT/PO1': ('51', 'Wed'), '3HT/PO2': ('51', 'Thu'), '3HT/PO3': ('1', 'Wed'), '3HT/PO4': ('1', 'Thu'),
        '2HT/4.2A': ('1', 'Wed'), '2VTb/4.2A': ('1', 'Wed'), '3HT/5.1A': ('1', 'Fri'), '3VT/3.5A': ('1', 'Thu')}
# Trimester 1 study guides (weeks 34-45, chapters 1 and 2): Frank's P1 Word guides, for the lessons already taught
import json as _j1
P1 = _j1.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guides_p1.json')))
# Trimester 3 study guides (weeks 13-25), from Frank's P3 Word guides on Drive; only the classes that are in the file
P3 = _j1.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guides_p3.json')))
def guide_lines(cls):
    g = open(f'/home/user/lessons/studyguides/{cls}.html').read()
    out = [(w, d, a) for w, L in P1.get(cls, []) if isinstance(L, list) for d, a in L]
    for wk, body in re.findall(r'<tr data-week="([^"]+)"><td class="wk">.*?</td><td colspan="2" class="lines">(.*?)</td>', g, re.S):
        for d, a in re.findall(r'<span class="day">(.*?)</span><span class="asg">(.*?)</span></div>', body):
            out.append((wk, d, a.strip()))
    return out + [(w, d, a) for w, L in P3.get(cls, []) if isinstance(L, list) for d, a in L]
def due_today(key):
    cls = key.split('/')[0]
    if key not in WHEN: return None
    L = guide_lines(cls); i = next(k for k, (w, d, a) in enumerate(L) if (w, d) == WHEN[key])
    a = L[i - 1][2] if i > 0 else ''
    plain = re.sub(r'<[^>]+>', '', a)
    a = re.sub(r'^\s*(<[^>]+>)*Ch\d+:\s*', lambda m: m.group(1) or '', a)
    if plain.strip().lower().startswith('test chapter') or not re.search(r'\d', re.sub(r'Ch\d+|CH\d+', '', plain)):
        return 'No homework.'
    return a
def welcome_hw(t, key):
    t = re.sub(r'\s*<div class="card lasthw".*?</div></div>', '', t, flags=re.S)
    a = due_today(key)
    if a is None: return t
    box = f'\n      <div class="card lasthw" style="margin-top:22px;font-size:28px"><b>Last lesson’s homework</b><div style="margin-top:6px">{a}</div></div>'
    return re.sub(r'(<div class="card big">.*?</div>)', lambda m: m.group(1) + box, t, count=1, flags=re.S)

# Frank 16 Dec: the screenshot was unreadable from the back -> the study guide is now a REAL HTML block at the
# slide type scale (26px), the whole chapter in two columns, today's line ringed in red.
CH = {'1HVT': 4, '2HT': 4, '2VTb': 4, '3VT': 3, '3HT': 5}
# January 2027 lessons register themselves in tools/lessons_meta.json: {key: {when, motiv, ch}}
import json as _json
_MJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lessons_meta.json')
META = _json.load(open(_MJ)) if os.path.exists(_MJ) else {}
CHK = {}
for _k, _v in META.items():
    MOTIV[_k] = tuple(_v['motiv'])
    if _v.get('when'): WHEN[_k] = tuple(_v['when'])
    if 'ch' in _v: CHK[_k] = _v['ch']
def guide_weeks(cls):
    g = open(f'/home/user/lessons/studyguides/{cls}.html').read()
    weeks = [(w, [tuple(x) for x in L], None) if isinstance(L, list) else (w, None, L) for w, L in P1.get(cls, [])]
    for tr in re.findall(r'<tr[^>]*data-week="[^"]*">.*?</tr>', g, re.S):
        wk = re.search(r'data-week="([^"]*)"', tr).group(1)
        if 'class="full"' in tr:
            weeks.append((wk, None, re.sub(r'<[^>]+>', '', re.search(r'class="brk"[^>]*>(.*?)</td>', tr, re.S).group(1)).strip()))
        else:
            weeks.append((wk, re.findall(r'<span class="day">(.*?)</span><span class="asg">(.*?)</span></div>', tr), None))
    return weeks + [(w, [tuple(x) for x in L], None) if isinstance(L, list) else (w, None, L) for w, L in P3.get(cls, [])]
def guide_block(key):
    cls = key.split('/')[0]; ch = CHK.get(key, CH.get(cls)); wk0, day0 = WHEN[key]
    W = guide_weeks(cls)
    txt = lambda w: ' '.join(a for _, a in (w[1] or [])) + (w[2] or '')
    i0 = next(i for i, w in enumerate(W) if f'Ch{ch}:' in txt(w))
    i1 = next((i for i, w in enumerate(W) if i >= i0 and re.search(rf'Test (week \d: )?(Chapter {ch}\b|Chapters [^:]*\b{ch}\b)', re.sub('<[^>]+>', '', txt(w)))), None)
    if i1 is None: i1 = next(i for i, w in enumerate(W) if (i > i0 and 'Test ' in txt(w)) or (i == i0 and 'Test ' in txt(w).split(f'Ch{ch}:', 1)[1]))
    j0 = next(i for i, w in enumerate(W) if w[0] == wk0)
    if cls == '3VT' and ch == 5:  # no separate chapter 5 test (2 Jan 2027): stop at the week in which chapter 6 starts, or the slide gets too full
        i1 = min(i1, next(i for i, w in enumerate(W) if 'Ch6:' in txt(w)))
    if j0 > i1:  # a second test in the same chapter: show the weeks after the first test
        i0, i1 = i1 + 1, next((i for i in range(j0, len(W)) if re.search(r'Test (week|Ch|\d)', txt(W[i])) and i >= j0), len(W) - 1)
    out = ''
    for wk, lines, brk in W[i0:i1 + 1]:
        if lines is None:
            out += f'<div class="sgw brk"><span class="w">{wk}</span><span class="b">{brk}</span></div>'; continue
        ls = ''.join(f'<div class="l{" today" if (wk, d) == (wk0, day0) else ""}"><span class="d">{d}</span><span class="a">{a}</span></div>' for d, a in lines)
        out += f'<div class="sgw"><span class="w">{wk}</span><div class="ls">{ls}</div></div>'
    return f'<div class="sgb">{out}</div>'
def hw2(block, lines):
    lis = ''.join(f'<li>{l}</li>' for l in lines)
    return (f'<section class="slide hwslide" data-hw="1" data-title="Let\'s begin! Homework">\n  {block}\n'
            f'  <div class="row hwrow"><div class="col"><div class="title-box">Let\'s begin!</div><ul class="goals hwl">{lis}</ul></div></div>\n</section>\n')
def fix(path, img, key=None):
    t = open(path).read()
    secs = SEC.findall(t); head = t[:t.find(secs[0])] if secs else t
    if img and not any('data-hw="1"' in s for s in secs):
        idx = [i for i, s in enumerate(secs) if title(s).startswith("Let's begin! Homework") or title(s).startswith('Homework: what to do') or title(s).startswith('Study guide')]
        if idx:
            i = idx[0]; new = hw(img, lines_of(secs[i])); secs[i] = new
            w = [j for j, s in enumerate(secs) if 'Words' in title(s)]
            if w: secs.insert(w[0] + 1, new)
    hws = [j for j, s in enumerate(secs) if 'data-hw="1"' in s]
    if key in WHEN and key.split('/')[0] in CH:
        blk = guide_block(key)
        for j in hws: secs[j] = hw2(blk, lines_of(secs[j]))
    elif key in META and META[key].get('hw'):  # no date yet: the study guide does not have this lesson
        blk = f'<div class="sgb"><div class="sgw"><div class="ls"><div class="l today"><span class="a">{META[key]["hw"]}</span></div></div></div></div>'
        for j in hws: secs[j] = hw2(blk, lines_of(secs[j]))
    if len(hws) > 1:  # Frank 15 Dec: the FIRST homework slide only says: write the homework in your Plenda
        secs[hws[0]] = re.sub(r'<ul class="goals hwl">.*?</ul>', '<ul class="goals hwl"><li>Write the homework in your Plenda.</li></ul>', secs[hws[0]], flags=re.S)
    if len(hws) > 1 and key:
        secs[hws[-1]] = motiv(secs[hws[-1]], key)
    helps = [s for s in secs if 'frank-help' in s]
    if helps:
        secs = [s for s in secs if 'frank-help' not in s]
        ex = [j for j, s in enumerate(secs) if title(s) == 'Exit ticket']
        k = ex[-1] if ex else len(secs)
        secs[k:k] = helps
    if key: secs = [welcome_hw(s, key) if 'data-title="Welcome"' in s else s for s in secs]
    tail = t[t.rfind('</section>') + len('</section>'):].lstrip() if secs else ''
    open(path, 'w').write(head + ''.join(secs) + tail)
if __name__ == '__main__':
    R = '/home/user/lessons/'
    for p, img in [('1HVT/4.1B', '1HVT-4.1B'), ('1HVT/4.1C', '1HVT-4.1C'), ('2HT/4.1A', '2HT-4.1A'), ('2HT/4.1B', '2HT-4.1B'), ('2VTb/4.1C', '2VTb-4.1C'),
                   ('3HT/PO1', None), ('3HT/PO2', None), ('3HT/PO3', None), ('3HT/PO4', None), ('3VT/3.4B', '3VT-3.4B'), ('1HVT/4.2A', '1HVT-4.2A'),
                   ('2HT/4.2A', 'x'), ('2VTb/4.2A', 'x'), ('3HT/5.1A', 'x'), ('3VT/3.5A', 'x')]:
        fix(R + f'src/{p}.html', f'img/sg/{img}.png' if img else None, p); print('ok', p)
    for p in META:
        if os.path.exists(R + f'src/{p}.html'): fix(R + f'src/{p}.html', 'x', p); print('ok', p)
