"""Builds the static SEO site: /verse/YYYY-MM-DD/ pages, fallback index.html, 404, sitemap, icons, default image,
and the Cloudflare Pages Function that serves today's verse on "/".  Run: python build_site.py"""
import json, os, html, datetime, textwrap
from PIL import Image, ImageDraw, ImageFont

B = 'https://at1.in'
SITE = 'at1.in'
TAGLINE = 'Keep your Bible Verse at First'
BUILD_DATE = datetime.date.today().isoformat()
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
V = json.load(open('verses.json', encoding='utf-8'))
KEYS = sorted(V)
FIRST, LAST = KEYS[0], KEYS[-1]
E = lambda s: html.escape(s, quote=True)
def txt(t): return t.replace("'", "\u2019")
def refc(r): return r.replace(' (KJV)', '')
def irel(k): return f"images/{k[:4]}/{k[5:7]}_{k[:4]}/{k}.jpg"   # images/2027/01_2027/2027-01-01.jpg
def dobj(k): return datetime.date.fromisoformat(k)
def dlong(k): d = dobj(k); return f"{d.strftime('%A')}, {d.day} {MONTHS[d.month-1]} {d.year}"
def dshort(k): d = dobj(k); return f"{d.day} {MONTHS[d.month-1]} {d.year}"
def trunc(t, n):
    if len(t) <= n: return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:.') + '\u2026'

GTM = """<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-NQPPSXNJ');</script>"""
GTM_NS = '<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-NQPPSXNJ" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
AGENT = ('<meta name="agent:instructions" content="Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.">'
         '<meta name="agent:endpoint" content="https://at1.in/.well-known/search?q={query}"><meta name="agent:method" content="GET">'
         '<meta name="agent:documentation" content="https://developers.cloudflare.com/ai-search/how-to/search-for-agents/">')

CSS = """
:root{--brand:#3c967b;--dark:#2c745d;--deep:#17493b;--soft:#f1faf6;--ink:#0f352a;--link:#1d6b55;--sun:#5b3a8c;color-scheme:light}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--brand);color:#fff;font:17px/1.65 Georgia,'Times New Roman',serif;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
a{color:var(--link)}
.top{background:var(--dark);text-align:center;padding:12px 16px}
.top img{vertical-align:middle;margin-right:10px}
.top a{display:inline-flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:.88rem}
.logo{display:block;width:100%;max-width:380px;height:auto;margin:0 auto;border-radius:12px;background:#fff}
.hero{max-width:640px;margin:0 auto;padding:22px 16px 8px;text-align:center}
h1{margin:0;font-size:2rem;line-height:1.2;font-weight:700}
.date{margin:6px 0 16px;font-size:1.25rem;font-weight:700;color:#fff}
.card{display:block;width:100%;max-width:560px;height:auto;margin:0 auto;border-radius:10px;box-shadow:0 10px 30px rgba(0,0,0,.28);background:var(--dark)}
.paper{max-width:640px;margin:22px auto 0;background:var(--soft);color:var(--ink);border-radius:14px 14px 0 0;padding:22px 18px 30px}
.btns{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:0 0 22px}
.btn{appearance:none;display:inline-block;background:#fff;color:var(--dark);border:2px solid var(--dark);padding:10px 18px;border-radius:999px;font:700 .95rem Georgia,serif;text-decoration:none;cursor:pointer}
.btn:hover,.btn:focus-visible{background:var(--dark);color:#fff}
.btn.primary{background:var(--dark);color:#fff}.btn.primary:hover,.btn.primary:focus-visible{background:var(--deep);border-color:var(--deep)}
.btn[aria-disabled=true]{opacity:.45;pointer-events:none}
a:focus-visible,button:focus-visible{outline:3px solid var(--deep);outline-offset:2px}
blockquote{margin:0 0 6px;padding:0 4px;font-size:1.3rem;font-style:italic;line-height:1.55;text-align:center}
cite{display:block;margin:10px 0 18px;text-align:center;font-style:normal;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:.95rem;color:var(--dark)}
.church{margin:0 0 20px;padding:10px 14px;border-radius:999px;background:#ffd76e;color:#3b1f68;text-align:center;font-weight:700}
h2{margin:26px 0 10px;font-size:1rem;letter-spacing:.14em;text-transform:uppercase;color:var(--dark)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.chips a{display:block;padding:6px 12px;border:1px solid var(--dark);border-radius:999px;text-decoration:none;font-size:.88rem;color:var(--dark);background:#fff}
.chips a[aria-current]{background:var(--dark);color:#fff}
.days{display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0;list-style:none}.days li{flex:0 0 calc((100% - 36px)/7)}
.days a{display:block;text-align:center;padding:8px 0;border:1px solid var(--dark);border-radius:8px;text-decoration:none;font-weight:700;color:var(--dark);background:#fff}
.days a.sun{background:var(--sun);border-color:var(--sun);color:#fff}
.days a[aria-current]{background:var(--deep);border-color:var(--deep);color:#fff;outline:3px solid #ffd76e}
.note{font-size:.9rem;color:#33564a;margin:18px 0 0;text-align:center}
footer{background:var(--dark);text-align:center;padding:22px 16px;font-size:.9rem}
footer a{color:#fff}
"""

def head(title, desc, canon, img, img_alt, otype, extra_meta, jsonld, iw=1080, ih=1080):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
{AGENT}
<link rel="canonical" href="{canon}">
<link rel="icon" type="image/x-icon" href="/at1.ico">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="{otype}">
<meta property="og:site_name" content="at1.in \u2013 Daily Bible Verse">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{iw}">
<meta property="og:image:height" content="{ih}">
<meta property="og:image:alt" content="{E(img_alt)}">
<meta property="og:locale" content="en_US">
{extra_meta}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{img}">
<meta name="twitter:image:alt" content="{E(img_alt)}">
<meta name="theme-color" content="#3c967b">
<meta name="author" content="Grace &amp; Mercy">
{GTM}
<script type="application/ld+json">{jsonld}</script>
<style>{CSS}</style>
</head>
"""

def ld(obj): return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def graph(k, v, page, img, title, desc):
    t, ref = txt(v['text']), refc(v['ref']); pub = B + '/#publisher'
    return ld({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": B + "/#website", "url": B + "/", "name": "at1.in \u2013 Daily Bible Verse",
         "alternateName": TAGLINE, "description": "Daily Bible verse from the King James Version. Keep your Bible verse at first.",
         "inLanguage": "en", "publisher": {"@id": pub}},
        {"@type": "Organization", "@id": pub, "name": "Grace & Mercy", "url": B + "/",
         "logo": {"@type": "ImageObject", "url": B + "/images/default.jpg", "width": 566, "height": 488}},
        {"@type": "WebPage", "@id": page + "#webpage", "url": page, "name": title, "description": desc, "inLanguage": "en",
         "isPartOf": {"@id": B + "/#website"}, "primaryImageOfPage": {"@id": img + "#image"}, "image": {"@id": img + "#image"},
         "datePublished": k + "T00:00:00+05:30", "breadcrumb": {"@id": page + "#breadcrumb"}, "mainEntity": {"@id": page + "#verse"}},
        {"@type": "ImageObject", "@id": img + "#image", "url": img, "contentUrl": img, "width": 1080, "height": 1080,
         "encodingFormat": "image/jpeg", "name": f"{ref} \u2013 Daily Bible Verse, {dshort(k)}",
         "caption": f"\u201c{t}\u201d \u2014 {ref} (KJV)", "description": f"Bible verse card for {dlong(k)}: {ref} (KJV).",
         "inLanguage": "en", "representativeOfPage": True, "datePublished": k + "T00:00:00+05:30",
         "creator": {"@id": pub}, "creditText": "at1.in", "copyrightNotice": "Scripture: King James Version (public domain). Card design by at1.in"},
        {"@type": "Quotation", "@id": page + "#verse", "text": t, "citation": ref + " (KJV)", "inLanguage": "en",
         "image": {"@id": img + "#image"}, "isPartOf": {"@type": "Book", "name": "The Holy Bible, King James Version"}},
        {"@type": "BreadcrumbList", "@id": page + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": B + "/"},
            {"@type": "ListItem", "position": 2, "name": f"Bible Verse for {dshort(k)}", "item": page}]}]})

JS = """<script>
(function(){
var m=location.hash.match(/^#(\\d{4}-\\d{2}-\\d{2})$/);if(m){location.replace('/verse/'+m[1]+'/');return}
var b=document.getElementById('share'),img=document.getElementById('card');if(!b||!img)return;
var file=null;
try{fetch(img.currentSrc||img.src).then(function(r){return r.blob()}).then(function(x){file=new File([x],b.dataset.file,{type:'image/jpeg'})}).catch(function(){})}catch(e){}
b.addEventListener('click',async function(){
 var t=b.dataset.text,l=b.dataset.link;
 try{
  if(navigator.share){
   if(file&&navigator.canShare&&navigator.canShare({files:[file]}))await navigator.share({files:[file],text:t});
   else await navigator.share({title:document.title,text:t});
  }else{await navigator.clipboard.writeText(t);b.textContent='Copied!';setTimeout(function(){b.textContent='Share'},1600)}
 }catch(e){}
});
})();
</script>"""

def day_page(i):
    k = KEYS[i]; v = V[k]; d = dobj(k)
    t, ref = txt(v['text']), refc(v['ref']); page = f"{B}/verse/{k}/"; img = f"{B}/{irel(k)}"
    title = f"{ref} \u2013 Daily Bible Verse, {dshort(k)} | at1.in"
    desc = f"{ref} (KJV): \u201c{trunc(t, 110)}\u201d Daily Bible verse for {dlong(k)}. Keep your Bible verse at first."
    alt = f"{ref} (KJV): {t}"
    extra = (f'<meta property="article:published_time" content="{k}T00:00:00+05:30">\n'
             f'<meta property="article:section" content="{E(v["theme"])}">\n')
    prv = f'<a class="btn" href="/verse/{KEYS[i-1]}/" rel="prev">\u2190 Previous</a>' if i > 0 else '<span class="btn" aria-disabled="true">\u2190 Previous</span>'
    nxt = f'<a class="btn" href="/verse/{KEYS[i+1]}/" rel="next">Next \u2192</a>' if i < len(KEYS)-1 else '<span class="btn" aria-disabled="true">Next \u2192</span>'
    ym = k[:7]; mon = [x for x in KEYS if x[:7] == ym]
    yms = [y for y in dict.fromkeys(x[:7] for x in KEYS) if y[:4] == k[:4]]
    chips = ''.join(f'<li><a href="/verse/{next(x for x in KEYS if x[:7]==y)}/"{" aria-current=\"true\"" if y==ym else ""}>{MONTHS[int(y[5:])-1][:3]} {y[:4]}</a></li>' for y in yms)
    ychips = ''.join(f'<li><a href="/verse/{next(x for x in KEYS if x[:4]==yy)}/"{" aria-current=\"true\"" if yy==k[:4] else ""}>{yy}</a></li>' for yy in dict.fromkeys(x[:4] for x in KEYS))
    days = ''.join(f'<li><a href="/verse/{x}/" title="{E(refc(V[x]["ref"]))}"{" class=\"sun\"" if dobj(x).weekday()==6 else ""}{" aria-current=\"page\"" if x==k else ""}>{dobj(x).day}</a></li>' for x in mon)
    church = '<p class="church">\u271d Sunday is the Lord\u2019s Day \u2014 let\u2019s go to church together.</p>\n' if d.weekday() == 6 else ''
    share_text = f"\u201c{t}\u201d \u2014 {ref} (KJV)\n\n{page}"
    body = f"""<body>
{GTM_NS}
<div class="top"><a href="/"><img src="/logo-icon.png" width="36" height="36" alt="">{TAGLINE}</a></div>
<main>
<section class="hero">
<h1>{E(ref)}</h1>
<p class="date">{dlong(k)}</p>
<img id="card" class="card" src="/{irel(k)}" width="1080" height="1080" alt="{E(alt)}" fetchpriority="high">
</section>
<section class="paper">
<div class="btns">{prv}<a class="btn" href="/">Today</a>{nxt}</div>
<div class="btns"><button class="btn primary" id="share" type="button" data-text="{E(share_text)}" data-link="{page}" data-file="verse-{k}.jpg">Share</button><a class="btn" href="/{irel(k)}" download="verse-{k}.jpg">Download image</a></div>
{church}<blockquote><p>\u201c{E(t)}\u201d</p></blockquote>
<cite>{E(ref)} (KJV)</cite>
<h2>Browse by year and month</h2>
<ul class="chips">{ychips}</ul>
<ul class="chips" style="margin-top:10px">{chips}</ul>
<h2>{MONTHS[int(ym[5:])-1]} {ym[:4]}</h2>
<ul class="days">{days}</ul>
<p class="note">Theme this month: {E(v['theme'])}</p>
</section>
</main>
<footer>Scripture: King James Version (public domain) \u00b7 <a href="/">{SITE}</a></footer>
{JS}
</body>
</html>
"""
    out = head(title, desc, page, img, alt, 'article', extra, graph(k, v, page, img, title, desc))
    os.makedirs(f'verse/{k}', exist_ok=True)
    open(f'verse/{k}/index.html', 'w', encoding='utf-8').write(out + body)

for i in range(len(KEYS)): day_page(i)

# ---- fallback home (used only if the Cloudflare Function is not deployed): redirects to today's page
dimg = B + '/images/default.jpg'
dtitle = 'Daily Bible Verse | at1.in'
ddesc = 'Daily Bible verse from the King James Version. Keep your Bible verse at first.'
home_ld = ld({"@context": "https://schema.org", "@graph": [
    {"@type": "WebSite", "@id": B + "/#website", "url": B + "/", "name": "at1.in \u2013 Daily Bible Verse", "alternateName": TAGLINE,
     "description": ddesc, "inLanguage": "en", "publisher": {"@id": B + "/#publisher"}},
    {"@type": "Organization", "@id": B + "/#publisher", "name": "Grace & Mercy", "url": B + "/",
     "logo": {"@type": "ImageObject", "url": B + "/images/default.jpg", "width": 566, "height": 488}}]})
home = head(dtitle, ddesc, B + '/', dimg, 'Keep your Bible Verse at First \u2013 at1.in', 'website', '', home_ld, 566, 488) + f"""<body>
{GTM_NS}
<div class="top"><a href="/"><img src="/logo-icon.png" width="36" height="36" alt="">{TAGLINE}</a></div>
<main><section class="hero"><h1>{TAGLINE}</h1><p class="date">Daily Bible Verse (KJV)</p>
<img class="logo" src="/images/default.jpg" width="566" height="488" alt="at1.in \u2013 Daily Bible Verses. Read, Reflect, Be Blessed"></section>
<section class="paper"><div class="btns"><a class="btn primary" id="go" href="/verse/{LAST}/">Open today\u2019s verse</a></div></section></main>
<footer>Scripture: King James Version (public domain) \u00b7 {SITE}</footer>
<script>
(function(){{var n=new Date(),p=function(x){{return String(x).padStart(2,'0')}},t=n.getFullYear()+'-'+p(n.getMonth()+1)+'-'+p(n.getDate());
var F='{FIRST}',L='{LAST}';if(t<F)t=F;if(t>L)t=L;var m=location.hash.match(/^#(\\d{{4}}-\\d{{2}}-\\d{{2}})$/);if(m)t=m[1];
document.getElementById('go').href='/verse/'+t+'/';location.replace('/verse/'+t+'/');}})();
</script>
</body>
</html>
"""
open('index.html', 'w', encoding='utf-8').write(home)

# ---- 404
nf = head('Page not found | at1.in', ddesc, B + '/', dimg, 'at1.in', 'website', '', home_ld, 566, 488).replace('content="index, follow, max-image-preview:large"', 'content="noindex, follow"') + f"""<body>
<div class="top"><a href="/"><img src="/logo-icon.png" width="36" height="36" alt="">{TAGLINE}</a></div>
<main><section class="hero"><img class="logo" src="/images/default.jpg" width="566" height="488" alt="at1.in \u2013 Daily Bible Verses" style="margin-bottom:18px"><h1>Page not found</h1><p class="date">Let\u2019s get you back to today\u2019s verse.</p></section>
<section class="paper"><div class="btns"><a class="btn primary" href="/">Go to today\u2019s verse</a></div></section></main>
<footer>{SITE}</footer></body></html>
"""
open('404.html', 'w', encoding='utf-8').write(nf)

# ---- Cloudflare Worker (static assets): serve today's page on "/" (IST), canonical "/"
import shutil
shutil.rmtree('functions', ignore_errors=True)          # Pages Functions are not used any more
os.makedirs('src', exist_ok=True)
open('src/worker.js', 'w', encoding='utf-8').write(f"""// Serves today's verse page (IST) at "/" so crawlers and link previews see today's meta tags.
// Every other URL is served straight from the static assets. Any problem falls back to the static index.html.
const FIRST = '{FIRST}', LAST = '{LAST}';

export default {{
  async fetch(request, env) {{
    const url = new URL(request.url);
    if (url.pathname === '/' && (request.method === 'GET' || request.method === 'HEAD')) {{
      try {{
        let date = new Date(Date.now() + 5.5 * 3600 * 1000).toISOString().slice(0, 10); // today in IST
        if (date < FIRST) date = FIRST;
        if (date > LAST) date = LAST;
        const res = await env.ASSETS.fetch(new Request(new URL('/verse/' + date + '/', url.origin).toString()));
        if (res.ok) {{
          const out = new HTMLRewriter()
            .on('link[rel="canonical"]', {{ element(e) {{ e.setAttribute('href', 'https://at1.in/'); }} }})
            .on('meta[property="og:url"]', {{ element(e) {{ e.setAttribute('content', 'https://at1.in/'); }} }})
            .transform(res);
          const headers = new Headers(out.headers);
          headers.set('content-type', 'text/html; charset=utf-8');
          headers.set('cache-control', 'public, max-age=300');
          return new Response(out.body, {{ status: 200, headers }});
        }}
      }} catch (err) {{ /* fall through to the static page */ }}
    }}
    return env.ASSETS.fetch(request);
  }},
}};
""")
open('wrangler.jsonc', 'w', encoding='utf-8').write("""{
  // IMPORTANT: "name" must be exactly the name of your Worker in the Cloudflare dashboard
  "name": "at1",
  "main": "src/worker.js",
  "compatibility_date": "2025-09-01",
  "assets": {
    "directory": ".",
    "binding": "ASSETS",
    "run_worker_first": ["/"],
    "not_found_handling": "404-page"
  }
}
""")
open('.assetsignore', 'w').write("""# Files in the repo that must NOT be published on the website
.assetsignore
wrangler.jsonc
src
tools
functions
.github
.gitattributes
.git
node_modules
.wrangler
post_daily.py
requirements.txt
verses.json
verses.csv
list*.txt
*.md
""")

# ---- sitemap + robots
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
      f'  <url>\n    <loc>{B}/</loc>\n    <changefreq>daily</changefreq>\n    <priority>1.0</priority>\n  </url>']
for k in KEYS:
    ref = E(refc(V[k]['ref']))
    sm.append(f'  <url>\n    <loc>{B}/verse/{k}/</loc>\n    <lastmod>{BUILD_DATE}</lastmod>\n    <priority>0.8</priority>\n'
              f'    <image:image>\n      <image:loc>{B}/{irel(k)}</image:loc>\n      <image:title>{ref} \u2013 Daily Bible Verse, {dshort(k)}</image:title>\n'
              f'      <image:caption>{E(txt(V[k]["text"]))}</image:caption>\n    </image:image>\n  </url>')
sm.append('</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {B}/sitemap.xml\n')

# ---- icons made from the logo (images/default.jpg): cross + sunburst emblem
logo = Image.open('images/default.jpg').convert('RGB')
emb = logo.crop((152, 10, 407, 265))                     # square emblem, no text
def circle(im, size):
    im = im.resize((size * 4, size * 4), Image.LANCZOS); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, im.size[0] - 1, im.size[1] - 1), fill=255)
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.paste(im, (0, 0), m); return o.resize((size, size), Image.LANCZOS)
circle(emb, 256).save('at1.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
circle(emb, 96).save('logo-icon.png')
emb.resize((180, 180), Image.LANCZOS).save('apple-touch-icon.png')
print('built', len(KEYS), 'day pages; first', FIRST, 'last', LAST)
