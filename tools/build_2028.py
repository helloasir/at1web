"""2028 cards (leap year, 366 days) -> images/2028/MM_2028/2028-MM-DD.jpg, and merges them into verses.json / verses.csv."""
import datetime, os, csv, json, calendar
from make_cards_v2 import card, verse
from refs28 import THEMES28
V = json.load(open('verses.json', encoding='utf-8')); n = 0; sundays = 0
for m in range(1, 13):
    theme, lst = THEMES28[m]; refs = lst.split('|')
    os.makedirs(f'images/2028/{m:02d}_2028', exist_ok=True)
    for i, ref in enumerate(refs):
        d = datetime.date(2028, m, i + 1); t = verse(ref)
        if t[-1] in ',;:': t = t[:-1] + '\u2026'      # verse continues: end with an ellipsis instead of a dangling comma
        sundays += d.weekday() == 6
        card(d, theme, ref, t).convert('RGB').save(f'images/2028/{m:02d}_2028/{d.isoformat()}.jpg', quality=93, subsampling=0, optimize=True)
        V[d.isoformat()] = {'theme': theme, 'ref': ref + ' (KJV)', 'text': t, 'day': d.strftime('%A')}; n += 1
V = dict(sorted(V.items())); json.dump(V, open('verses.json', 'w'), ensure_ascii=False)
with open('verses.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['date', 'weekday', 'theme', 'reference', 'text'])
    for k, x in V.items(): w.writerow([k, x['day'], x['theme'], x['ref'], x['text']])
print(n, 'cards,', sundays, 'Sundays; total days in verses.json:', len(V))
