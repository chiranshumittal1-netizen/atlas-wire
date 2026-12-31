"""Automatic publication only of verified evergreen fact collections.
Builds stable, linked URLs; no fabricated dates, model claims, or mass topic expansion.
"""
import json, os, re
from html import escape
from pathlib import Path
from blog_agent import candidates, assemble

def page(base, filename, title, description, body, schema=None):
 tags=''
 if schema:tags='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+'</script>'
 return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+escape(title)+' | Atlas Wire</title><meta name="description" content="'+escape(description,quote=True)+'"><link rel="canonical" href="'+escape(base+'/'+filename,quote=True)+'">'+tags+'<style>body{background:#faf8f1;color:#122e32;font:17px/1.7 Georgia,serif;margin:0}main{max-width:780px;margin:auto;padding:28px 5vw}header{border-block:4px solid;padding:14px 0;font:700 24px Georgia}nav{padding:14px 0;border-bottom:1px solid #ccc}a{color:#145e57}h1{font-size:clamp(34px,6vw,62px);line-height:1.05}h2{line-height:1.2}small{font:13px system-ui;color:#4b625c}.dek{font-size:1.22em}footer{border-top:1px solid #ccc;margin-top:40px;padding-top:15px}</style></head><body><main><header>ATLAS WIRE · EXPLAINERS</header><nav><a href="index.html">Front page</a> · <a href="explainers.html">Explainers</a></nav>'+body+'<footer><small>AI-assisted, source-grounded Atlas Wire explainer. <a href="desk.html">Sources &amp; corrections</a></small></footer></main></body></html>'

def publish(root,base):
 root=Path(root)
 if not re.fullmatch(r'https://[\w.-]+(?:/[\w.-]+)*',base):raise ValueError('Invalid canonical base')
 if not (root/'index.html').is_file():raise ValueError('Missing edition')
 links=[]
 for item in candidates([],[]):
  article=assemble(item['id'])
  if not article.get('eligible'):continue
  name='explainer-'+article['id']+'.html'; title=article['title']; desc=article['description']; sources=article['sources']; source_ids={k:i+1 for i,k in enumerate(sources)}
  body='<article><h1>'+escape(title)+'</h1><p class="dek">'+escape(desc)+'</p><small>Atlas Wire · AI-assisted evergreen guide</small>'
  for section in article['sections']:
   body+='<h2>'+escape(section['heading'])+'</h2><p>'+escape(section['text'])+' <a href="#source-'+str(source_ids[section['source']])+'">['+str(source_ids[section['source']])+']</a></p>'
  if (root/article['related']).is_file():body+='<p><a href="'+escape(article['related'])+'">Explore related Atlas Wire coverage →</a></p>'
  body+='<h2>Primary references</h2><ol>'+''.join('<li id="source-'+str(source_ids[k])+'"><a href="'+escape(v,quote=True)+'">'+escape(k)+'</a></li>' for k,v in sources.items())+'</ol></article>'
  schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'author':{'@type':'Organization','name':'Atlas Wire','url':base+'/'},'publisher':{'@type':'Organization','name':'Atlas Wire','url':base+'/'},'inLanguage':'en','mainEntityOfPage':base+'/'+name,'citation':list(sources.values())}
  (root/name).write_text(page(base,name,title,desc,body,schema),encoding='utf-8')
  links.append((name,title,desc))
 if not links:return 0
 hub='<h1>Atlas Wire explainers</h1><p>Reference guides that help you understand recurring topics in the news.</p>'+''.join('<section><h2><a href="'+escape(n)+'">'+escape(t)+'</a></h2><p>'+escape(d)+'</p></section>' for n,t,d in links)
 (root/'explainers.html').write_text(page(base,'explainers.html','Evergreen explainers','Source-backed guides to recurring science and news topics, from Atlas Wire.',hub),encoding='utf-8')
 front=root/'index.html'; html=front.read_text(encoding='utf-8')
 if 'href="explainers.html"' not in html:
  if '</nav>' not in html:raise ValueError('Missing edition navigation')
  front.write_text(html.replace('</nav>','<a href="explainers.html">Explainers</a></nav>',1),encoding='utf-8')
 return len(links)

if __name__=='__main__':print('Evergreen explainers:',publish(Path('public'),os.environ['SITE_URL'].rstrip('/')))
