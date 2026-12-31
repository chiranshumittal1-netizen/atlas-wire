"""Build a self-hosted HeyGen HyperFrames edition from today's headlines."""
import hashlib, subprocess, tarfile, io, re, shutil
from html import escape
from pathlib import Path

subjects=[
 ('counting down','Earth at sunrise'),
 ('honor awards','A medal on velvet'),
 ('lithium|mining','An open-pit mine'),
 ('artemis|rocket|launch','A rocket on its launchpad'),
 ('fabric|textile','Woven fibres'),
 ('cryptograph|cyber|security','Digital security'),
 ('taiwan|jigsaw','A landscape puzzle'),
 ('romance|author|book','Typewriter and roses'),
 ('bank size','Stone bank columns'),
 ('nigeria|social media|phone','A mobile phone in the street'),
 ('github|software|analytics','Code on a monitor'),
 ('hurricane|storm','A cyclone from orbit'),
 ('fixed-dollar|dollar|inflation','Banknotes'),
 ('deepfake|identity','A digital portrait'),
 ('intelligence|processor|chip','A computer processor'),
 ('shipping|port trade','A container terminal')]
def image(o):
 n=next((i for i,(pattern,_) in enumerate(subjects) if re.search(pattern,o['title'],re.I)),None)
 if n is None:
  n={'World':15,'Technology':10,'Science':0,'Business':8}.get(o['section'],15)
  alt=o['section']+' desk illustration'
 else:alt=subjects[n][1]
 x,y=n%4,n//4
 return f'<span class="art" role="img" aria-label="{escape(alt)} · AI illustration" style="--x:{x*100/3}%;--y:{y*100/3}%"></span>'

css=""".art{display:block;aspect-ratio:16/9;width:100%;overflow:hidden;background:#182329}
.art:before{content:"";display:block;width:100%;height:100%;background:url(edition.png) var(--x) var(--y)/422% 422% no-repeat}"""
def film(out,items):
 shutil.copy('edition.png',out)
 try:
  data=subprocess.check_output(['curl','-fsS','--retry','2','--max-time','25','https://registry.npmjs.org/@hyperframes/player/-/player-0.10.84.tgz'])
  if hashlib.sha256(data).hexdigest()!='64ced830a18c4ca1f7064411dbeb106fb2582d83dd2ee33c3fc71ae5b213f6c2':raise ValueError('Unexpected player package')
  with tarfile.open(fileobj=io.BytesIO(data)) as tar:
   for name in ['hyperframes-player.global.js','hyperframe.runtime.iife.js']:
    (out/name).write_bytes(tar.extractfile('package/dist/'+name).read())
 except Exception as exc:
  print('::warning::Motion edition unavailable',type(exc).__name__)
  return ''
 clips=''
 links=''
 for i,o in enumerate(items):
  clips+=f'''<section class="clip" data-start="{6*i}" data-duration="6" data-track-index="0">{image(o)}<div><b>ATLAS WIRE　 /　 {o['section'].upper()}　 0{i+1}</b><h1 style="font-size:{max(46,min(96,10500//len(o['title'])))}px">{escape(o['title'])}</h1></div></section>'''
  links+=f'<button data-jump="{6*i}">0{i+1}　{o["section"]}</button>'
 (out/'brief.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Atlas Wire in motion</title>
 <style>{css}
 body{{margin:0;background:#101820;color:white}}section{{position:absolute;inset:0;overflow:hidden}}section:not(:first-child){{visibility:hidden}}
 section div{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:end;padding:0 100px 320px;background:linear-gradient(transparent 2%,#061322ef 76%)}}
 b{{font:700 36px Arial;letter-spacing:5px;color:#ffce87}}h1{{margin:30px 0 0;line-height:1.06;max-width:1600px}}
 </style><body><main style="position:relative;width:1920px;height:1080px" data-composition-id="edition" data-width="1920" data-height="1080" data-start="0" data-duration="{6*len(items)}">{clips}</main>
 <script>document.querySelectorAll('section').forEach(s=>{{
 const timing={{duration:6000,delay:6000*Number(s.dataset.start),fill:'both'}};
 s.querySelector('.art').animate([{{transform:'scale(1)'}},{{transform:'scale(1.09)'}}],timing);
 }})</script><script src="hyperframe.runtime.iife.js"></script></body></html>''')
 return f'''<details id="film"><summary>▶　Watch the edition　·　{6*len(items)} sec</summary><hyperframes-player controls aria-label="Today's headlines"></hyperframes-player><div>{links}</div><small>AI illustrations　 /　 Select a chapter</small></details><script defer src="hyperframes-player.global.js"></script>'''

css+="""
summary, #film button,.find{font:600 14px system-ui}
#film{margin:14px 0;background:#112431;color:white}
summary{cursor:pointer;padding:14px 18px;list-style:none;color:#ffda99}
#film[open]{padding-bottom:14px}
#film small{margin-left:14px;color:#ddd}
hyperframes-player{display:block;width:100%;aspect-ratio:16/9}
button{color:inherit;min-height:40px;padding:5px 10px}
#film button{margin:10px 4px 5px 10px;border:1px solid #71808a}
#film button:hover, #film button:focus{background:white;color:#112431}
.find{width:100%;background:white;padding:13px;border:1px solid #aea695;margin-top:14px}
.card[hidden]{display:none}
.hero .art{position:relative}
.hero .art:after{content:'AI ILLUSTRATION';position:absolute;bottom:10px;right:12px;background:#111b;color:white;padding:4px 7px;font:10px system-ui;letter-spacing:1px}
.zoom{display:block;padding:0;border:none;width:100%;margin:0;cursor:zoom-in}
dialog{width:min(1100px,95vw);padding:10px;border:0;background:#112431;color:white}
dialog::backdrop{background:#000c}
@media(prefers-reduced-motion:no-preference){.art:before{transition:transform .45s}a:hover .art:before{transform:scale(1.04)}}
@media print{details,.find{display:none}}
"""
script="""<script>
const film=document.querySelector('#film'), player=document.querySelector('hyperframes-player');
if(film){
 film.ontoggle=()=>{
 if(film.open&&!player.hasAttribute('src'))player.setAttribute('src','brief.html');
 if(!film.open)player.pause?.();
 };
 film.querySelectorAll('button').forEach(b=>b.onclick=()=>{player.seek(+b.dataset.jump);player.play()})
}
const search=document.querySelector('.find');
if(search)search.oninput=()=>{
 let count=0;
 document.querySelectorAll('.grid .card').forEach(c=>{
 c.hidden=!c.innerText.toLowerCase().includes(search.value.trim().toLowerCase());
 if(!c.hidden)count++
 });
 document.querySelector('output').textContent=search.value?count+' results':''
}
const zoom=document.querySelector('.zoom');
if(zoom){
 const modal=document.createElement('dialog');
 modal.setAttribute('aria-label','AI illustration');
 modal.append(zoom.firstElementChild.cloneNode(true));
 const close=document.createElement('button');close.textContent='Close ×';modal.append(close);
 document.body.append(modal);zoom.onclick=()=>modal.showModal();modal.onclick=()=>modal.close()
}
</script>"""

css+="""
button{min-height:44px}
.rail{background:#112431;color:#fff;padding:20px;overflow:hidden}
.rail small{color:#ffd490}
.rail .grid{margin:12px 0;overflow:auto;scroll-snap-type:x mandatory}
.rail .card{scroll-snap-align:start;border-color:#6d7980}
.rail a:hover{color:#ffd490}
@media(max-width:760px){.rail .grid{display:flex;gap:15px}.rail .card{flex:0 0 88%}}
@media(prefers-reduced-motion:no-preference){
@supports(animation-timeline:view()){
.hero .art:before,.zoom .art:before{animation:push linear both;animation-timeline:view();animation-range:contain 0% exit 100%}
.rail .grid{animation:sweep linear both;animation-timeline:view();animation-range:entry 0% entry 80%}
@keyframes push{to{transform:scale(1.145)}}
@keyframes sweep{from{transform:translateX(18%);opacity:.4}to{transform:none;opacity:1}}
}}
"""
