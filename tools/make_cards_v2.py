import json, re, datetime, os, io, sys
from PIL import Image, ImageDraw, ImageFont
import cairosvg
from refs import THEMES
YEAR=2027; S=1080; HALF=540; SITE='at1.in'
bible=json.load(open('kjv.json',encoding='utf-8-sig')); books={b['name']:b['chapters'] for b in bible}
def verse(ref):
    bk,c,v1,v2=re.match(r'(.+?) (\d+):(\d+)(?:-(\d+))?$',ref).groups(); c,v1=int(c),int(v1); v2=int(v2 or v1)
    t=re.sub(r'\s+',' ',' '.join(books[bk][c-1][v-1] for v in range(v1,v2+1)).replace('{','').replace('}','')).strip()
    return re.sub(r'\s+([,.;:!?])',r'\1',t)
h=lambda x:tuple(int(x[i:i+2],16) for i in (1,3,5))
# month: (top_a, top_b, verse_text, bottom_a, bottom_b, accent)
PAL={1:('#E8F3FB','#CFE5F6','#1F3B57','#3B82B8','#235C8C','#FFD98A'),
2:('#FEEEF1','#F9D6DF','#6B2437','#D0607A','#A83C58','#FFE6B0'),
3:('#EEF6EA','#D6EBCF','#25512C','#5FA06B','#3A7A49','#FFF0B8'),
4:('#F6F9E0','#E6F0B8','#4A5A12','#9AB83A','#6F8C1C','#FFFBD0'),
5:('#E4F7F5','#C5EBE7','#17504B','#35A39A','#207C75','#FFE9A8'),
6:('#FFF8DC','#FFEAA8','#6B4E0A','#D8A024','#AD7A0E','#FFF6D6'),
7:('#E9EFFC','#CCD9F6','#223A7A','#4A6FCB','#2F4FA3','#FFE29A'),
8:('#FFF2E3','#FFDDBA','#7A3A12','#EC8B45','#C9672A','#FFF1CC'),
9:('#F8EEE3','#EBD6BE','#5E3A1A','#B97A4A','#8F5530','#FFE9BD'),
10:('#FCEBE8','#F5CFCA','#6E2222','#B84848','#8E2F33','#FFE3B0'),
11:('#ECF0F3','#D3DDE5','#2B4254','#5E7C93','#3F5A70','#FFE6B5'),
12:('#EAF4ED','#CFE6D6','#1C4D33','#2F7A52','#1E5A3B','#F6D98B')}
SUN=('#F3EEFB','#DDD0F2','#3E1F6B','#7B4BB5','#4F2688','#FFD76E')  # unique Sunday palette
SER='fonts/CormorantGaramond[wght].ttf'; ITA='fonts/CormorantGaramond-Italic[wght].ttf'
def F(p,s,w=500):
    f=ImageFont.truetype(p,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def grad(w,hh,a,b):
    im=Image.new('RGB',(w,hh)); d=ImageDraw.Draw(im)
    for y in range(hh):
        t=y/max(hh-1,1); d.line((0,y,w,y),fill=tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3)))
    return im
def center(d,y,t,f,fill,sp=0):
    w=d.textlength(t,font=f,features=['lnum'])+sp*(len(t)-1); x=(S-w)/2
    if sp:
        for ch in t: d.text((x,y),ch,font=f,fill=fill,features=['lnum']); x+=d.textlength(ch,font=f,features=['lnum'])+sp
    else: d.text((x,y),t,font=f,fill=fill,features=['lnum'])
def wrap(d,text,f,mw):
    lines=[];cur=''
    for w in text.split():
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f,features=['lnum'])<=mw: cur=t
        else: lines.append(cur);cur=w
    return lines+[cur]
def icon(name,color,size):
    svg=open(f'icons/{name}.svg').read().replace('<svg','<svg fill="%s"'%color,1)
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=size,output_height=size))).convert('RGBA')
def cross(d,cx,cy,hgt,col,wd):
    d.line((cx,cy-hgt//2,cx,cy+hgt//2),fill=col,width=wd); d.line((cx-hgt//3,cy-hgt//6,cx+hgt//3,cy-hgt//6),fill=col,width=wd)
def card(date,theme,ref,text):
    sunday=date.weekday()==6; ta,tb,vt,ba,bb,ac=[h(x) if x.startswith('#') and len(x)==7 and i not in () else x for i,x in enumerate(SUN if sunday else PAL[date.month])]
    im=Image.new('RGB',(S,S)); im.paste(grad(S,HALF,ta,tb),(0,0)); im.paste(grad(S,S-HALF,ba,bb),(0,HALF))
    d=ImageDraw.Draw(im); WHITE=(255,255,255)
    # ---- TOP HALF: verse only
    cross(d,S//2,92,50,vt,4); center(d,138,theme.upper(),F(SER,22,700),vt,sp=6)
    q='\u201c'+text+'\u201d'; mw,top,bot=820,180,458
    for size in range(56,27,-2):
        f=F(ITA,size,600); L=wrap(d,q,f,mw); lh=int(size*1.27)
        if len(L)*lh<=bot-top: break
    y=top+((bot-top)-len(L)*lh)/2-4
    for ln in L: center(d,y,ln,f,vt); y+=lh
    center(d,HALF-62,ref.upper(),F(SER,30,700),vt,sp=5)
    # ---- BOTTOM HALF: ref, day, date, church note, share, site
    center(d,HALF+52,date.strftime('%A').upper(),F(SER,78,700),WHITE,sp=10)
    center(d,HALF+148,date.strftime('%-d %B %Y'),F(SER,46,600),WHITE)
    if sunday:
        pw,ph=800,76; x0,y0=(S-pw)//2,HALF+236; d.rounded_rectangle((x0,y0,x0+pw,y0+ph),radius=38,fill=ac)
        cross(d,x0+50,y0+ph//2,34,ba,5)
        f=F(ITA,34,700); t="Today is the Lord\u2019s Day \u2014 let\u2019s go to church"; d.text((x0+90+(pw-90-d.textlength(t,font=f))/2,y0+ph//2-24),t,font=f,fill=ba)
    else:
        center(d,HALF+250,"Have a blessed day",F(ITA,38,600),ac)
    center(d,HALF+334,'SHARE THIS VERSE',F(SER,22,700),(255,255,255),sp=6)
    names=['whatsapp','facebook','instagram','telegram','x']; r=34; gap=30; tot=len(names)*2*r+(len(names)-1)*gap; x=(S-tot)//2; cy=HALF+404
    for n in names:
        d.ellipse((x,cy-r,x+2*r,cy+r),fill=WHITE); ic=icon(n,'#%02x%02x%02x'%bb,38); im.paste(ic,(x+r-19,cy-19),ic); x+=2*r+gap
    center(d,S-96,SITE,F(SER,40,700),ac,sp=3)
    d.rectangle((26,26,S-26,S-26),outline=ac,width=2)
    return im
if __name__=='__main__':
    os.makedirs('samples',exist_ok=True)
    picks=[(1,1),(2,14),(3,28),(4,15),(5,13),(6,20),(7,8),(8,12),(9,9),(10,6),(11,19),(12,25)]
    for m,dd in picks:
        theme,lst=THEMES[m]; ref=lst.split('|')[dd-1]; d=datetime.date(YEAR,m,dd)
        card(d,theme,ref,verse(ref)).save(f'samples/{d.isoformat()}_{d.strftime("%a")}.png'); print(d,d.strftime('%a'),ref)
