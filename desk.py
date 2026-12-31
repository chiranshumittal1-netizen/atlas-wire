import os, re, json, subprocess, time, shutil, hashlib, tempfile, math
from pathlib import Path
from html import escape as h, unescape
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import datetime,timezone
P=Path
env=os.environ
base=env.get('SITE_URL','').rstrip('/')
assert not base or re.fullmatch(r'https://[\w.-]+(/[\w.-]+)*',base)
now=time.time()
fmt=lambda t:datetime.fromtimestamp(t,timezone.utc).strftime('%d %b %Y · %H:%M UTC')
sources=[
 ('World','Global Voices','https://globalvoices.org/feed/','globalvoices.org'),
 ('Science','NASA','https://www.nasa.gov/feed/','nasa.gov'),
 ('Business','Federal Reserve','https://www.federalreserve.gov/feeds/press_all.xml','federalreserve.gov'),
 ('Technology','GitHub Blog','https://github.blog/feed/','github.com github.blog'),
 ('Technology','NIST','https://www.nist.gov/news-events/news/rss.xml','nist.gov'),
 ('World','BBC News','https://feeds.bbci.co.uk/news/world/rss.xml','bbc.com bbc.co.uk'),
 ('Business','ECB','https://www.ecb.europa.eu/rss/press.html','ecb.europa.eu')]
def fetch(url):
 return subprocess.check_output(['curl','-fsS','--max-filesize','5000000','--max-time','18','--retry','1','--proto','=https',url],timeout=41)
def clean(s):
 return ' '.join(unescape(re.sub('<[^>]+>',' ',s or '')).split())
def paragraphs(raw):
 raw=re.sub('<!--.*?-->','',raw,flags=re.S)
 raw=raw.split('id="article">')[-1]
 raw=re.sub(r'<(script|style|figure|aside|nav)\b.*?</\1>','',raw,flags=re.I|re.S)
 return list(dict.fromkeys(p for p in map(clean,re.findall(r'<p\b[^>]*>(.*?)(?:</p>|(?=<p\b))',raw,re.I|re.S)) if 75<len(p)<1000 and not re.search(r'official websites|secure .gov|https?:|^report:|for release at|the central bank of the united states|editor.s note|^share |cookies|sign up|republish|subscribe|originally published|media inquiries|all rights reserved|creative commons|click here|contact:|follow us',p,re.I)))
def read(src):
 section,name,url,hosts=src
 items=[]
 try:
  root=ET.fromstring(subprocess.check_output(['curl','-fsSL','--proto','=https','--max-time','25','--max-filesize','5000000',url],timeout=30))
  for x in root.findall('.//item')[:12]:
   try:
    t=parsedate_to_datetime(x.findtext('pubDate')).timestamp()
    link=x.findtext('link').split('?')[0].strip()
    u=urlsplit(link)
    if not (0<=now-t<30*86400 and u.scheme=='https' and any(u.netloc==a or u.netloc.endswith('.'+a) for a in hosts.split()) and re.fullmatch(r'/[\w./%~-]+',u.path)):continue
    title=clean(x.findtext('title'))
    if not title:continue
    raw=x.findtext('{http://purl.org/rss/1.0/modules/content/}encoded') or ''
    items.append(dict(section=section,source=name,url=link,title=title,by=clean(x.findtext('{http://purl.org/dc/elements/1.1/}creator')),t=t,raw=raw,id='story-'+hashlib.sha256(link.encode()).hexdigest()[:16]))
   except (ValueError,TypeError,AttributeError):continue
 except Exception as ex:print(name,type(ex).__name__)
 return items
def rank(ps):
 # Paragraph centrality with a lead bias and repetition penalty
 terms=[set(re.findall(r'[a-z]{5,}',p.lower())) for p in ps]
 def similarity(a,b):return len(a&b)/max(1,len(a|b))
 weights=[sum(similarity(a,b) for b in terms)+1/(1+i) for i,a in enumerate(terms)]
 chosen=[0]
 for i in sorted(range(1,len(ps)),key=lambda i:-weights[i]):
  if len(chosen)>=5:break
  if all(similarity(terms[i],terms[j])<.55 for j in chosen):chosen.append(i)
 return [ps[i] for i in sorted(chosen)]
features=json.loads(P('features.json').read_text())
cache=P('archive.json')
archive=json.loads(cache.read_text()) if cache.exists() else {}
prior=archive.copy()
archive={k:v for k,v in archive.items() if 0<=now-v['t']<30*86400}
with ThreadPoolExecutor(8) as pool: groups=list(pool.map(read,sources))
if not any(groups):raise SystemExit('No feeds available. Keeping previous edition.')
wire=[]
def enrich(o):
 raw=o.pop('raw')
 key=o['url'].rstrip('/').split('/')[-1]
 if key in features:
  o['title'],*o['body']=features[key]
  o['mode']='Atlas Wire briefing'
  return o
 if o['source'] not in ['Global Voices','Federal Reserve','NIST','NASA']:return
 if o['source']=='NASA' and ('apod' in key or 'image-article' in o['url']):return
 if o['source']=='Global Voices' and (not o['by'] or re.search('reprinted|republished|originally appeared|content partner|used under license',raw,re.I)):return
 if not raw:
  try:raw=fetch(o['url']).decode('utf8','replace')
  except Exception:return
 ps=paragraphs(raw)[:24]
 if len(ps)<3:return
 body=rank(ps)
 if len(body)<3 or len(' '.join(body).split())<90:return
 o.update(body=body,mode='Selected excerpts · automated')
 return o
queue=[]
for group in groups:
 for i,o in enumerate(group):
  if i<4:queue.append(o)
with ThreadPoolExecutor(6) as pool:
 for o in pool.map(enrich,queue):
  if o:
   old=prior.get(o['id'],{})
   if old.get('body')==o['body']:o['attempt']=old.get('attempt',0)
   archive[o['id']]=old if old.get('mode','').startswith('AI digest') and old.get('evidence')==o['body'] else o
for group in groups:
 for o in group:
  if o['id'] not in archive:wire.append(o)
if env.get('LOCAL_WRITER','yes')=='yes':
 from writer import brief
 budget=4
 for item in sorted(archive.values(),key=lambda o:-o['t']):
  if not budget:break
  if item['source'] not in ['NASA','Federal Reserve','NIST','Global Voices'] or not item['mode'].startswith('Selected'):continue
  if now-item.get('attempt',0)<86400:continue
  item['attempt']=now
  budget-=1
  try:
   result=brief(item)
   if result:archive[item['id']]=dict(result,evidence=item['body'])
  except Exception as ex:
   item.pop('attempt',None)
   print('::warning::Writer skipped',type(ex).__name__)
stories=sorted(archive.values(),key=lambda o:-o['t'])
wire.sort(key=lambda o:-o['t'])
if not stories:raise SystemExit('No eligible stories')
cache.write_text(json.dumps(archive,ensure_ascii=False))
out=P(tempfile.mkdtemp(dir='.',prefix='.edition-'))
def write(f,s): (out/f).write_text(s,encoding='utf8')
import frames
earth=subprocess.run(['node',str(P('earth.mjs').resolve())],cwd=out,env={**env,'SITE_URL':'','ENABLE_ADS':'no'},capture_output=True)
# The globe renderer expects a working copy of the cartography.
if earth.returncode:
 print('Earth feed unavailable',earth.stderr.decode()[:140])
else:
 for f in (out/'public').iterdir():
  if f.suffix in ['.html','.svg']:shutil.move(f,out/f.name)
 shutil.rmtree(out/'public')
earthlink='<a href="earth.html">Earth</a>' if (out/'earth.html').exists() else ''
sections=['World','Technology','Science','Business']
token=env.get('GOOGLE_VERIFY','')
ad=env.get('ADSENSE_CLIENT','')
assert re.fullmatch(r'[\w-]*',token) and (not ad or re.fullmatch(r'ca-pub-\d{16}',ad))
ads=ad and env.get('ENABLE_ADS')=='yes'
if ad:write('ads.txt','google.com, '+ad[3:]+', DIRECT, f08c47fec0942fa0\n')
css=P('paper.css').read_text()
css+=frames.css
art=frames.image
def path(o):return o['id']+'.html'
def label(o):return f'<small>{o["section"]} &nbsp; / &nbsp; {fmt(o["t"])[:6]}</small>'
def card(o,img=True):
 return f'<a class="card" href="{path(o)}">{art(o) if img else ""}{label(o)}<h3>{h(o["title"])}</h3></a>'
def external(o):
 return f'<a class="card" href="{h(o["url"])}"><small>{h(o["source"])} · {fmt(o["t"])[:6]}</small><h3>{h(o["title"])} ↗</h3></a>'
def page(file,title,body,desc='',schema=None):
 head=''
 if token:head+=f'<meta name="google-site-verification" content="{token}">'
 if ad:head+=f'<meta name="google-adsense-account" content="{ad}">'
 if ads and schema and schema.get('genre')=='Atlas Wire briefing':head+=f'<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ad}"></script>'
 if base:head+=f'<link rel="canonical" href="{base}/{file if file!="index.html" else ""}"><link rel="alternate" type="application/rss+xml" href="{base}/feed.xml">'
 if schema:head+='<script type="application/ld+json">'+json.dumps(schema).replace('<',r'\u003c')+'</script>'
 nav=''.join(f'<a href="{s}.html">{s}</a>' for s in sections)
 write(file,f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)} | Atlas Wire</title><meta name="description" content="{h(desc[:160])}">{head}<style>{css}</style><main>
 <header><small>INTERNATIONAL EDITION</small><a href="index.html">Atlas Wire</a><time>{fmt(now)}</time></header>
 <nav><a href="index.html">Front page</a>{nav}{earthlink}<a href="desk.html">Newsroom</a></nav><div id="stale"></div>{body}
 <footer><b>Atlas Wire</b> &nbsp; · &nbsp; Automated edition &nbsp; / &nbsp; AI illustrations &nbsp; / &nbsp; <a href="desk.html">Sources, corrections & privacy</a></footer></main>{frames.script}
 <script>if(Date.now()/1000-{now}>7200)document.getElementById('stale').textContent='Saved edition · check publication dates for recent developments.'</script></html>''')
lead=stories[0]
others=[o for o in stories if o!=lead]
picks=[next((o for o in others if o['section']==s),None) for s in sections if s!=lead['section']]
picks=[o for o in picks if o]
def directory(items):
 return '<div class="grid">'+''.join(card(o) for o in items)+'</div>'
page('index.html','International edition',f'''
{frames.film(out,[lead]+picks)}<div class="splash"><div><a class="hero" href="{path(lead)}">{art(lead)}{label(lead)}<h1>{h(lead['title'])}</h1><p>{h(lead['body'][0][:320])}</p><b>Read the story →</b></a></div>
<aside><h2>Latest dispatches</h2>{''.join(external(o) for o in wire[:5]) or ''.join(card(o) for o in others[:4])}</aside></div>
<h2>Across the desks</h2><input type="search" class="find" aria-label="Filter stories below" placeholder="Search stories below by headline or desk"><output aria-live="polite"></output><section class="rail"><div class="grid">{''.join(card(o,True) for o in picks)}</div></section><h2>More to read</h2>{directory([o for o in others if o not in picks])}''','World reporting, technology, business and science in one international edition.')
for sec in sections:
 page(sec+'.html',sec,f'<h1>{sec}</h1>'+directory([o for o in stories if o['section']==sec])+'<h2>From the sources</h2><div class="grid">'+''.join(external(o) for o in wire if o['section']==sec)+'</div>')
for o in stories:
 original=o['mode'].startswith('Atlas')
 credit=(o['by']+' · ' if o['by'] else '')+o['source']
 author='Atlas Wire' if original or o['mode'].startswith('AI digest') else o['by'] or o['source']
 licence=' · <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a> · condensed' if o['source']=='Global Voices' else ''
 paragraphs_html=''.join('<p>'+h(p)+'</p>' for p in o['body'][1:])
 related=sorted([v for v in stories if v!=o],key=lambda v:v['section']!=o['section'])[:3]
 page(path(o),o['title'],f'''<progress id="meter" max="1" value="0" aria-label="Reading progress"></progress><article>
 <small>{o['section']} &nbsp; / &nbsp; {o['mode']}</small><h1>{h(o['title'])}</h1>
 <div class="credit">Source · <a href="{h(o['url'])}">{h(credit)} ↗</a>{licence}<br>Source date · {fmt(o['t'])} &nbsp; · &nbsp; {max(1,math.ceil(len(' '.join(o['body']).split())/200))} min read
 <button onclick="document.querySelector('article').classList.toggle('large')">Aa</button><button onclick="print()">Print</button></div>
 <p class="dek">{h(o['body'][0])}</p><button class="zoom" aria-label="Enlarge illustration">{art(o)}</button><figcaption>AI illustration · {o['section']} desk</figcaption>
 {paragraphs_html}<a class="source" href="{h(o['url'])}">Read the full source at {h(o['source'])} ↗</a></article>
 <h2>Keep reading</h2>{directory(related)}
 <script>onscroll=()=>document.getElementById("meter").value=scrollY/Math.max(1,document.querySelector("article").getBoundingClientRect().bottom+scrollY-innerHeight)</script>''',o['body'][0],dict({'@context':'https://schema.org','@type':'NewsArticle'},genre=o['mode'],headline=o['title'],author={'@type':'Person' if not original and o['by'] else 'Organization','name':author},citation=o['url']))
page('desk.html','Inside the newsroom',f'''<article><h1>Inside the newsroom</h1><p>{len(stories)} stories in the rolling edition. {len(wire)} external links. Last check {fmt(now)}.</p>'''+''.join(f'<div class="card">{h(src[1])} · {len(group)} recent records · {sum(v["source"]==src[1] for v in stories)} articles retained</div>' for src,group in zip(sources,groups))+f'''
<h2>Editorial policy</h2><p>Our software checks public feeds and selects source paragraphs by vocabulary overlap and order. Excerpts omit intervening material. Opinions belong to the credited authors. Briefings are separately written summaries. AI digests, when present, are machine-written and can contain errors. The linked publishers remain the authority for their reports. Selection does not independently verify facts.</p><p>The automated desk selects AI illustrations from a reusable topic library. It does not document the events. The archive retains up to 30 days where storage is available. Earth maps use a separate seven-day window.</p><h2>Corrections & privacy</h2><p>{h(env.get("CONTACT") or "No public contact configured for this preview.")} Hosting providers may log visits. {'Google advertising configured for original briefings.' if ads else 'Advertising is disabled.'}</p></article>''')
if base:
 write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
 write('sitemap.xml','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{base}/{f}</loc></url>' for f in ['',*[s+'.html' for s in sections],*[path(o) for o in stories]])+'</urlset>')
 write('feed.xml',f'<rss version="2.0"><channel><title>Atlas Wire</title><link>{base}/</link><description>International edition</description>'+''.join(f'<item><title>{h(o["title"])}</title><link>{base}/{path(o)}</link><guid>{base}/{path(o)}</guid></item>' for o in stories[:30])+'</channel></rss>')
for f in out.glob('*.html'):
 for href in re.findall(r'(?:href|src)="([^"]+)"',f.read_text()):
  if not href.startswith(('https://','#')) and not (out/href).is_file():raise ValueError(href)
write('.atlas-generated','Atlas Wire')
dest=P('public')
if dest.exists():
 if not (dest/'.atlas-generated').exists():raise ValueError('Unknown public directory')
 shutil.rmtree(dest)
out.rename(dest)
print('AI digests:',sum(o['mode'].startswith('AI digest') for o in stories))
print(len(stories),'articles',len(wire),'links',path(lead))
