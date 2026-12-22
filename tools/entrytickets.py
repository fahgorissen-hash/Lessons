"""Entry ticket = a copy of the exit ticket of the lesson before it (Frank, 24 Nov and 22 Dec 2026).
usage: python3 tools/entrytickets.py                 report lessons whose entry ticket differs from the last exit ticket
       python3 tools/entrytickets.py 1HVT/4.2A ...    copy the last exit ticket into these lessons (then run tools/build.py)
The lesson before is found by date in lessons.json. Run this after changing an exit ticket or the lesson order."""
import json, os, re, sys, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTION = r'<section class="[^"]*" data-title="%s">.*?</section>'
ENTRY = SECTION % "(?:Entry ticket|Last lesson(?:'|’|&#x27;)s exit ticket)"
EXIT = SECTION % 'Exit ticket'

def path(key): return os.path.join(ROOT, 'src', key + '.html')
def read(key): return open(path(key), encoding='utf-8').read()
def find(rx, text):
    m = re.search(rx, text, re.S)
    return m.group(0) if m else None

def previous():
    """{lesson key: key of the lesson before it}. Lessons without a date are left out; two test preps on
    one day are alternatives, so both follow the lesson of the day before and the route card (XR) is not followed."""
    keys = {}
    for cls in os.listdir(os.path.join(ROOT, 'src')):
        d = os.path.join(ROOT, 'src', cls)
        for f in os.listdir(d) if os.path.isdir(d) else []:
            m = re.search(r'^out:[ \t]*(\S.*)$', open(os.path.join(d, f), encoding='utf-8').read(), re.M)
            if m: keys[m.group(1).strip()] = f'{cls}/{f[:-5]}'
    rows = [(l['class'], l['date'], l['chapter'], l['lesson'], keys[l['href']])
            for l in json.load(open(os.path.join(ROOT, 'lessons.json'), encoding='utf-8')) if l.get('date') and l['href'] in keys]
    out, last = {}, {}
    for cls, date, _, _, key in sorted(rows):
        if key.endswith('XR'):
            out[key] = last.get(cls)
            continue
        out[key] = last.get(cls)
        last[cls] = key
    return out

def copy_of(exit_section):
    s = exit_section.replace('data-title="Exit ticket"', 'data-title="Last lesson\'s exit ticket"', 1)
    s = re.sub(r'(<h1[^>]*>)Exit ticket', r"\1Last lesson’s exit ticket", s, count=1)
    return s.replace('EXIT TICKET', 'LAST LESSON’S EXIT TICKET', 1)

def words(s):
    s = re.sub(r'<div class="notes">.*?</div>|<h1.*?</h1>', '', s, flags=re.S)
    return re.sub(r'\W+', ' ', html.unescape(re.sub(r'</?[a-zA-Z][^>]*>', ' ', s))).strip()

def main(keys):
    prev = previous()
    if not keys:
        for key, p in prev.items():
            entry, last = find(ENTRY, read(key)), p and find(EXIT, read(p))
            state = 'no exit ticket before it' if not last else 'no entry ticket' if not entry else \
                    'ok' if words(entry) == words(last) else 'DIFFERENT'
            if state != 'ok': print(f'{key}: {state} (lesson before: {p})')
        return
    # read every exit ticket before writing: an exit ticket itself is never changed here
    for key in keys:
        p = prev[key]
        last = find(EXIT, read(p))
        if not last: sys.exit(f'{key}: {p} has no exit ticket')
        text, new = read(key), copy_of(last)
        entry = find(ENTRY, text)
        if entry: text = text.replace(entry, new, 1)
        else:  # no ticket yet: after the words and the first homework slide, before Today
            i = text.index('<section class="slide" data-title="Today">')
            text = text[:i] + new + '\n' + text[i:]
        open(path(key), 'w', encoding='utf-8').write(text)
        print(f'{key} <- {p}')

if __name__ == '__main__': main(sys.argv[1:])
