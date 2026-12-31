"""Atlas Wire postprocessor. Run after the edition is rendered."""
import os, re, json
from pathlib import Path
from html import escape as esc, unescape
from collections import Counter
from xml.etree import ElementTree as XML

def match(pattern, html):
    m = re.search(pattern, html, re.S)
    return unescape(m[1]).strip() if m else ''

def script(data):
    return '<script type="application/ld+json">'+json.dumps(data).replace('<',r'\u003c')+'</script>'

def run(root, base, report):
    if not re.fullmatch(r'https://[\w.-]+(?:/[\w.-]+)*',base):
        raise ValueError('Set SITE_URL to the public HTTPS site')
    pages = {p.name:p.read_text() for p in root.glob('*.html')}
    if 'index.html' not in pages:
        raise ValueError('Missing front page')
    originals = pages.copy()
    player = pages.pop('brief.html',None)
    if player and 'name="robots"' not in player:
        (root/'brief.html').write_text(player.replace('<title>','<meta name="robots" content="noindex"><title>',1))
    graph = {f:set(re.findall(r'<a\b[^>]* href="([\w.-]+\.html)(?:#[^"]*)?"',s)) for f,s in pages.items()}
    reachable, todo = set(), ['index.html']
    while todo:
        f = todo.pop()
        if f in pages and f not in reachable:
            reachable.add(f)
            todo.extend(graph[f])
    def url(f):
        return base+'/'+('' if f=='index.html' else f)
    tree = XML.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for f in sorted(reachable):
        XML.SubElement(XML.SubElement(tree,'url'),'loc').text=url(f)
    XML.ElementTree(tree).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (root/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
    titles = {f:match('<title>(.*?)</title>',s).removesuffix(' | Atlas Wire') for f,s in pages.items()}
    for f,s in pages.items():
        stamp = match(r'Seismic / ([^<]+ UTC)</small>',s)
        if stamp and stamp not in titles[f]:
            titles[f] = titles[f].split(' | Atlas Wire')[0]+' · '+stamp
            pages[f] = re.sub('<title>.*?</title>',lambda _: '<title>'+esc(titles[f])+' | Atlas Wire</title>',s,count=1)
    counts = Counter(t.casefold() for t in titles.values())
    fixes = rows = 0
    cards = []
    for f,s in sorted(pages.items()):
        title = titles[f]
        story = f.startswith('story-')
        lens = f.startswith('explainer-')
        lead = match('<p class="dek">(.*?)</p>',s)
        desc = match('<meta name="description" content="([^"]*)"',s)
        if lead:
            desc = lead
        if not desc:
            desc = {'desk.html':'How Atlas Wire selects, summarizes and credits stories, handles corrections and labels AI illustrations.',
                    'earth.html':'Explore recent earthquakes by location, magnitude and depth with USGS data and Atlas Wire maps.'}.get(f,
                    f'Read the latest {Path(f).stem.lower()} coverage from Atlas Wire, with summaries and links to the original reporting.')
        desc = ' '.join(desc.split())
        if len(desc)>165:
            desc = desc[:164].rsplit(' ',1)[0].rstrip('.,:;')+'…'
        before = originals[f]
        s = re.sub(r'<(?:link rel="canonical"|meta name="description"|meta property="og:(?:url|type|title|description)") [^>]*>','',s)
        tags = f'<link rel="canonical" href="{url(f)}"><meta name="description" content="{esc(desc)}">'
        for key,value in dict(url=url(f),title=title,description=desc,type='article' if story or lens else 'website').items():
            tags += f'<meta property="og:{key}" content="{esc(value)}">'
        s = s.replace('</title>','</title>'+tags,1)
        pattern = r'<script type="application/ld\+json">(.*?)</script>'
        m = re.search(pattern,s,re.S)
        data = json.loads(m[1]) if m else {}
        if story and data.get('@type')=='NewsArticle':
            data.update(mainEntityOfPage=url(f),description=desc,inLanguage='en',
                        publisher={'@type':'Organization','name':'Atlas Wire','url':base+'/'})
            if data.get('author',{}).get('name')=='Atlas Wire':
                data['author']['@type']='Organization'
            s = s[:m.start()]+script(data)+s[m.end():]
        if lens and data.get('@type')=='Article':
            data.update(mainEntityOfPage=url(f),description=desc,inLanguage='en')
            s = s[:m.start()]+script(data)+s[m.end():]
        if f=='index.html' and not m:
            s = s.replace('</title>'+tags, '</title>'+tags+script({'@context':'https://schema.org','@type':'WebSite','name':'Atlas Wire','url':base+'/'}),1)
        if before!=s:
            (root/f).write_text(s)
            fixes+=1
        issues=[]
        def check(ok,action):
            if not ok: issues.append(action)
        check(f in reachable,'Link this page from a reachable section.')
        check(s.count('rel="canonical"')==1 and 'noindex' not in s.lower(),'Review canonical and indexing directives.')
        check(title and counts[title.casefold()]==1,'Give this page a distinct title.')
        check(len(desc)>=40,'Expand the search description.')
        check(len(re.findall(r'<h1(?: |>)',s))==1,'Use one clear main heading.')
        missing = graph[f]-pages.keys()-{'brief.html'}
        check(not missing,'Repair links to '+', '.join(sorted(missing)))
        if story:
            check(data.get('@type')=='NewsArticle' and data.get('headline')==title and data.get('author',{}).get('name'),'Align headline and author markup with the story.')
            check(data.get('citation','').startswith('https://') and esc(data['citation']) in s,'Link directly to the cited source.')
            check(40<=len(lead)<=350,'Review the lead for a concise, standalone answer.')
            check(data.get('datePublished'),'Record the first Atlas publication time. The source date belongs to the original publisher.')
        rows+=bool(issues)
        cards.append((len(issues),f,title,desc,issues))
    cards.sort(key=lambda c:-c[0])
    report.write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Atlas Wire · Search desk</title><style>
body{margin:auto;max-width:960px;background:#faf8f1;color:#112e32;padding:4vw;font:16px/1.5 system-ui}
header{border-top:6px solid;padding-top:16px;font-weight:bold;letter-spacing:2px}
h1{font:clamp(44px,7vw,82px)/1 Georgia;margin:25px 0}b,li{color:#a6371c}
article{padding:20px 0;border-top:1px solid #cdcac0}a{color:#145e57;font:24px Georgia;display:block}
input,select{padding:12px;border:1px solid #948d7d;background:white;border-radius:5px;margin:6px 0 20px;font:inherit;max-width:100%;box-sizing:border-box}
small{display:block;margin-bottom:8px}p{max-width:72ch}</style>
<header>ATLAS WIRE &nbsp; / &nbsp; PRIVATE EDITION</header><h1>Search desk</h1>"""+
        f'<b>{rows} pages to review</b> · {len(pages)} checked · {len(reachable)} in sitemap · {fixes} HTML files updated'+
        """<p>Ten checks cover discovery, indexing, titles, descriptions, headings, links, article markup, citations, leads and publication dates. The last four apply to stories only. Links open the configured public URLs.</p>
<input id="q" placeholder="Find a headline or issue" aria-label="Search"> <select id="mode" aria-label="Filter"><option value="">All pages</option><option value="review">Needs review</option><option value="clear">Clear</option></select> <output id="total"></output>"""+
        ''.join(f'<article data-state="{"review" if n else "clear"}"><small>{esc(f)} · {n} items</small><a href="{url(f)}">{esc(t)}</a><p>{esc(d)}</p><ul>'+''.join('<li>'+esc(i)+'</li>' for i in issues)+'</ul></article>' for n,f,t,d,issues in cards)+
        """<script>function filterPages(){let n=0;for(const a of document.querySelectorAll('article')){
a.hidden=!!((mode.value&&mode.value!==a.dataset.state)||!a.textContent.toLowerCase().includes(q.value.toLowerCase()));if(!a.hidden)n++}
total.textContent=n+' shown'}q.oninput=mode.onchange=filterPages;filterPages()</script></html>""")
    # Verify final files, including articles introduced in this build.
    listed = {node.text for node in XML.parse(root/'sitemap.xml').iterfind('.//{*}loc')}
    for path in root.glob('story-*.html'):
        html = path.read_text()
        target = url(path.name)
        article = re.search(pattern,html,re.S)
        record = json.loads(article[1]) if article else {}
        if not (target in listed and html.count('rel="canonical"') == 1
                and f'<link rel="canonical" href="{target}">' in html
                and match('<meta name="description" content="([^"]+)"',html)
                and record.get('@type') == 'NewsArticle'
                and record.get('mainEntityOfPage') == target
                and record.get('headline') == titles[path.name]
                and not re.search(r'<meta name="robots"[^>]*noindex',html,re.I)):
            raise ValueError(f'Failed search checks for {path.name}')
    for path in root.glob('explainer-*.html'):
        html=path.read_text();record=re.search(pattern,html,re.S);data=json.loads(record[1]) if record else {};target=url(path.name)
        image_url=data.get('image','');video=data.get('video',{});image_path=root/image_url.rsplit('/',1)[-1] if image_url else None
        if not (target in listed and data.get('@type')=='Article' and data.get('headline')==titles[path.name] and data.get('mainEntityOfPage')==target and data.get('citation') and image_path and image_path.is_file() and 'rel="canonical"' in html and '<img ' in html and 'alt=' in html):
            raise ValueError(f'Failed Lens SEO checks for {path.name}')
        if video and not ((root/video.get('contentUrl','').rsplit('/',1)[-1]).is_file() and 'preload="none"' in html):
            raise ValueError(f'Failed Lens video checks for {path.name}')
    summary=f'Atlas Search Desk · {len(pages)} pages · {len(reachable)} in sitemap · {rows} need review'
    print(summary)
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as log:
            print('### '+summary,file=log)
            for issue,count in Counter(i for *_,issues in cards for i in issues).items():
                print(f'- {count} × {issue}',file=log)

if __name__=='__main__':
    run(Path('public'),os.environ['SITE_URL'].rstrip('/'),Path('Search-Desk.html'))
