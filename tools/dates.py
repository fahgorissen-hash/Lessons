"""Frank 19 Dec 2026: the landing page highlights TODAY's lesson. This adds a "date" (YYYY-MM-DD)
to every entry of lessons.json, from the study-guide week + day in tools/hwfix.py WHEN (incl. lessons_meta.json).
Week 30-53 = 2026, lower weeks = 2027. Run after adding lessons: python3 tools/dates.py"""
import json, os, datetime, importlib.util
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('hwfix', os.path.join(R, 'tools', 'hwfix.py'))
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
DAYS = {'Mon': 1, 'Tue': 2, 'Wed': 3, 'Thu': 4, 'Fri': 5}
def date_of(week, day):
    w = int(week); y = 2026 if w >= 30 else 2027
    return datetime.date.fromisocalendar(y, w, DAYS[day[:3]]).isoformat()
p = os.path.join(R, 'lessons.json'); L = json.load(open(p)); missing = []
for l in L:
    k = l['class'] + '/' + l['lesson'].replace(' ', '')
    if k in hw.WHEN and f"{k}R-" in l['href']: k += 'R'  # the route card is its own lesson and can have its own day
    if k in hw.WHEN: l['date'] = date_of(*hw.WHEN[k])
    else: l.pop('date', None); missing.append(k)
json.dump(L, open(p, 'w'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('dates set for', len(L) - len(missing), 'lessons; no date:', missing)
