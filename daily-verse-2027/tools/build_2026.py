"""Extra cards for the rest of 2026 (Nov 28 - Dec 31). Reuses the Nov/Dec verse list by month+day."""
import datetime, os, csv, json
from make_cards_v2 import card, verse
from refs import THEMES
os.makedirs('images',exist_ok=True)
V=json.load(open('verses.json',encoding='utf-8')); rows=[]
d=datetime.date(2026,11,28)
while d<=datetime.date(2026,12,31):
    theme,lst=THEMES[d.month]; ref=lst.split('|')[d.day-1]; t=verse(ref)
    card(d,theme,ref,t).convert('RGB').save(f'images/{d.isoformat()}.jpg',quality=93,subsampling=0,optimize=True)
    V[d.isoformat()]={'theme':theme,'ref':ref+' (KJV)','text':t,'day':d.strftime('%A')}
    rows.append([d.isoformat(),d.strftime('%A'),theme,ref+' (KJV)',t]); d+=datetime.timedelta(days=1)
V=dict(sorted(V.items())); json.dump(V,open('verses.json','w'),ensure_ascii=False)
with open('verses.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['date','weekday','theme','reference','text'])
    for k,x in V.items(): w.writerow([k,x['day'],x['theme'],x['ref'],x['text']])
print(len(rows),'new cards;',sum(r[1]=='Sunday' for r in rows),'Sundays; total',len(V))
