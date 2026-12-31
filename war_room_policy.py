"""Atlas War Room shared deterministic safe SEO policy.
Run before Search Desk validation. No AI fabrication, no external writes, no user data.
"""
import json,re,hashlib,sys
from pathlib import Path
from html import escape,unescape
from datetime import datetime,timezone
from collections import Counter
VERSION='atlas-war-room-1'
SECTIONS={'World','Science','Business','Technology'}
def esc(s):return escape(str(s),quote=True)
def iso_now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def text(x):return ' '.join(unescape(re.sub(r'<[^>]+>','',x)).split())
def json_script(value):return '<script type="application/ld+json">'+json.dumps(value,ensure_ascii=False).replace('<',r'\u003c')+'</script>'
def article_record(s):
 for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
  try:
   j=json.loads(m.group(1))
   if j.get('@type')=='NewsArticle':return m,j
  except (ValueError,AttributeError):pass
 return None,None
def robots_directives(s):
 return re.findall(r'<meta\b[^>]*\bname=["\'](?:robots|googlebot|googlebot-news)["\'][^>]*>',s,re.I)
def plan(pages,base):
 actions=[]
 for name,s in sorted(pages.items()):
  if not re.fullmatch(r'story-[0-9a-f]{16}\.html',name):continue
  m,a=article_record(s)
  if not a or not a.get('headline') or not re.search(r'<article(?:\s|>)',s):continue
  if any(re.search(r'noindex|none',tag,re.I) for tag in robots_directives(s)):continue
  if not robots_directives(s) and 'AI illustration' in s:
   actions.append({'page':name,'action':'allow_large_image_preview'})
  sec=re.search(r'<article(?:[^>]*)>\s*<small>(.*?)</small>',s,re.S)
  section=text(sec.group(1)).split('/')[0].strip() if sec else ''
  target=section+'.html'
  if section in SECTIONS and target in pages and 'BreadcrumbList' not in s and 'atlas-breadcrumb' not in s and re.search(r'<article(?:\s|>)',s):
   actions.append({'page':name,'action':'add_breadcrumb','section':section})
  if not re.search(r'<meta\b[^>]*\bname=["\']twitter:card["\']',s,re.I):
   actions.append({'page':name,'action':'add_summary_card'})
 return actions
def protected(s):
 """The visible original headline, paragraphs, sources and captions cannot change."""
 article=re.search(r'<article(?:\s[^>]*)?>.*?</article>',s,re.S)
 if not article:return None
 body=re.sub(r'<div class="atlas-breadcrumb".*?</div>','',article.group(),flags=re.S)
 body=re.sub(r'<script type="application/ld\+json">.*?</script>','',body,flags=re.S)
 return hashlib.sha256(body.encode()).hexdigest()
def apply(pages,base,actions):
 result=dict(pages); applied=[]
 for a in actions:
  name=a['page'];s=result[name]; old=s
  if a['action']=='allow_large_image_preview':s=s.replace('</title>','</title><meta name="robots" content="max-image-preview:large">',1)
  elif a['action']=='add_summary_card':s=s.replace('</title>','</title><meta name="twitter:card" content="summary">',1)
  elif a['action']=='add_breadcrumb':
   _,record=article_record(s);section=a['section'];heading=record['headline']
   nav=f'<div class="atlas-breadcrumb" aria-label="Article breadcrumbs" style="font:600 13px system-ui;color:inherit;margin:0 0 12px"><a href="index.html">Home</a> / <a href="{esc(section)}.html">{esc(section)}</a></div>'
   schema={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Home','item':base+'/'},{'@type':'ListItem','position':2,'name':section,'item':base+'/'+section+'.html'},{'@type':'ListItem','position':3,'name':heading,'item':base+'/'+name}]}
   s=re.sub(r'(<article(?:\s[^>]*)?>)',lambda m:m.group(1)+nav+json_script(schema),s,count=1)
  else:raise ValueError('Unknown War Room action')
  if protected(old)!=protected(s):raise ValueError('Editorial content changed: '+name)
  if s!=old:result[name]=s;applied.append(a)
 return result, applied
def run(root,base,status=None):
 if not re.fullmatch(r'https://[\w.-]+(?:/[\w.-]+)*',base):raise ValueError('Invalid site URL')
 pages={p.name:p.read_text(encoding='utf8') for p in root.glob('*.html')}
 planned=plan(pages,base);result,applied=apply(pages,base,planned)
 if plan(result,base):raise ValueError('War Room policy not idempotent or incomplete')
 for name,s in result.items():
  if s!=pages[name]:(root/name).write_text(s,encoding='utf8')
 counts=Counter(x['action'] for x in applied)
 report={'policy':VERSION,'generated':iso_now(),'pages_checked':len(pages),'articles_checked':sum(n.startswith('story-') for n in pages),'applied':len(applied),'action_counts':dict(counts),'editorial_content_unchanged':True}
 if status:status.write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
 return report
if __name__=='__main__':
 import os
 report=run(Path('public'),os.environ['SITE_URL'].rstrip('/'),Path('public/war-room-status.json'))
 print('War Room SEO policy:',json.dumps(report))
