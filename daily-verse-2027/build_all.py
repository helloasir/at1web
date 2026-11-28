import datetime, os, csv, json
from make_cards_v2 import card, verse
from refs import THEMES
Y=2027; os.makedirs('out/images',exist_ok=True); rows=[]; sundays=0
for m in range(1,13):
    theme,lst=THEMES[m]; refs=lst.split('|')
    for i,ref in enumerate(refs):
        d=datetime.date(Y,m,i+1); t=verse(ref); sundays+=d.weekday()==6
        card(d,theme,ref,t).save(f'out/images/{d.isoformat()}.png',optimize=True)
        rows.append([d.isoformat(),d.strftime('%A'),theme,ref+' (KJV)',t])
with open('out/verses.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['date','weekday','theme','reference','text']); w.writerows(rows)
json.dump({r[0]:{'theme':r[2],'ref':r[3],'text':r[4],'day':r[1]} for r in rows},open('out/verses.json','w'),ensure_ascii=False)
print(len(rows),'cards,',sundays,'Sundays')
