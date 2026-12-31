import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
const env=process.env, base=(env.SITE_URL||'').replace(/\/$/,'')
if(base&&!/^https:\/\/[\w.-]+(\/[\w.-]+)*$/.test(base))throw Error('Invalid SITE_URL')
const feed='https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson',nasa='https://eonet.gsfc.nasa.gov/api/v3/events?status=open&days=14&limit=300'
const get=(url,file)=>JSON.parse(execFileSync('curl',['--retry','3','--max-time','45','-fsSL',url],{maxBuffer:16000000}))
const q=get(feed,'q'),now=q.metadata.generated,day=86400000
if(!Number.isFinite(now)||Math.abs(Date.now()-now)>3600000)throw Error('Stale USGS feed')
const date=t=>new Date(t).toISOString().slice(0,16).replace('T',' ')+' UTC'
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const valid=o=>/^[a-zA-Z0-9_-]+$/.test(o.id)&&Number.isFinite(o.x)&&Math.abs(o.x)<=180&&Number.isFinite(o.y)&&Math.abs(o.y)<=90&&o.t<=now&&now-o.t<7*day&&o.name
const qs=q.features.flatMap(({properties:p,geometry:g,id})=>{
if(p.type!='earthquake'||!Number.isFinite(p.mag)||p.mag<4.5||!Number.isFinite(g?.coordinates?.[2]))return []
const [x,y,z]=g.coordinates
return [{id,x,y,z,t:p.time,name:p.place,m:p.mag,k:'Seismic',url:'https://earthquake.usgs.gov/earthquakes/eventpage/'+id}]
}).filter(valid).sort((a,b)=>b.t-a.t)
if(!qs.length)throw Error('No valid records')
let ns=[],notice=''
try{for(const e of get(nasa,'n').events){
const g=e.geometry.filter(p=>p.type==='Point').sort((a,b)=>Date.parse(b.date)-Date.parse(a.date))[0]
if(!g||e.closed)continue
const [x,y]=g.coordinates,o={x,y,t:Date.parse(g.date),name:e.title,k:e.categories[0].title,id:e.id,url:'https://eonet.gsfc.nasa.gov/api/v3/events/'+e.id}
if(valid(o))ns.push(o)
}}catch{notice='NASA feed unavailable.'}
ns.sort((a,b)=>b.t-a.t)
const all=[...new Map([...qs,...ns].sort((a,b)=>b.t-a.t).map(o=>[o.id,o])).values()]
const today=qs.filter(o=>now-o.t<day),peak=arr=>arr.reduce((a,b)=>a.m>=b.m?a:b),lead=peak(today.length?today:qs)
const paths=JSON.parse(fs.readFileSync(new URL('land.json',import.meta.url))).features.map(f=>f.geometry.coordinates[0].map(([x,y],i)=>(i?'L':'M')+((180+x)*3).toFixed(1)+' '+((90-y)*3).toFixed(1)).join('')+'Z').join('')
const out=fs.mkdtempSync('./.atlas-')
const write=(name,data)=>fs.writeFileSync(out+'/'+name,data)
const coords=o=>Math.abs(o.y).toFixed(2)+(o.y<0?'°S':'°N')+'  '+Math.abs(o.x).toFixed(2)+(o.x<0?'°W':'°E')
function map(o){
return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 540"><style>@media(prefers-reduced-motion:no-preference){.pulse{animation:ring 2s ease-out 2}}@keyframes ring{to{r:55px;opacity:0}}</style><defs><pattern id="grid" width="90" height="90" patternUnits="userSpaceOnUse"><path d="M0 90V0H90" fill="none" stroke="#31525a" stroke-width="2"/></pattern></defs><path fill="#092831" d="M0 0H1080V540H0Z"/><path fill="#567d80" d="${paths}"/><path fill="url(#grid)" d="M0 0H1080V540H0Z"/>${qs.map(v=>`<circle cx="${(180+v.x)*3}" cy="${(90-v.y)*3}" r="3" fill="#c9ece6"/>`).join('')}<g transform="translate(${(180+o.x)*3} ${(90-o.y)*3})"><circle r="24" fill="#ff643d" opacity=".4"/><circle class="pulse" r="12" fill="none" stroke="#ffb082" stroke-width="4"/><circle r="9" fill="#ff5523" stroke="white" stroke-width="3"/></g></svg>`
}
const headline=o=>esc(o.m?'M'+o.m.toFixed(1)+' earthquake · '+o.name:o.name)
function story(o){
if(!o.m)return 'NASA EONET lists this event under '+esc(o.k)+'. Its latest point in this snapshot is '+coords(o)+' on '+date(o.t)+'. The observation is '+Math.floor((now-o.t)/3600000)+' hours older than the USGS snapshot. A point marks a recorded location, not the full extent or current position of an event.'
const higher=qs.filter(v=>v.m>o.m).length
return 'USGS located the earthquake at '+coords(o)+', at a reported depth of '+o.z.toFixed(1)+' km. '+(higher?higher+' of the '+qs.length+' earthquakes in this week’s M4.5+ feed exceeded its magnitude.':'It shares or holds the highest magnitude in this week’s M4.5+ feed.')+' Magnitude measures the earthquake at its source. Local shaking can vary with distance, depth and ground conditions.'
}
const token=env.GOOGLE_VERIFY||'',ad=env.ADSENSE_CLIENT||''
if(!/^[\w-]*$/.test(token)||ad&&!/^ca-pub-\d{16}$/.test(ad))throw Error('Check Google settings')
const ads=ad&&env.ENABLE_ADS==='yes'
if(ad)write('ads.txt','google.com, '+ad.slice(3)+', DIRECT, f08c47fec0942fa0\n')
const css=fs.readFileSync(new URL('style.css',import.meta.url),'utf8')
function page(file,title,body,description){
write(file,`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title} | Atlas Wire</title><meta name="description" content="${description}">${base?'<link rel="canonical" href="'+base+'/'+(file==='earth.html'?'':file)+'"><link rel="alternate" type="application/rss+xml" href="'+base+'/feed.xml">':''}${token?'<meta name="google-site-verification" content="'+token+'">':''}${ad?'<meta name="google-adsense-account" content="'+ad+'">':''}${ads?'<script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='+ad+'"></script>':''}<style>${css}</style><main><header><a href="earth.html"><i>◉</i> Atlas Wire · Earth</a><small>EARTH DESK &nbsp; / &nbsp; GLOBAL</small></header><nav><a href="index.html">Front page</a> Automated coverage · USGS snapshot ${date(now)} <a href="#about">Methodology ↓</a></nav><div id="age"></div>${body}<footer id="about"><h2>How we report</h2>Automated English-language bulletins based on the <a href="${feed}">USGS weekly feed</a> and <a href="${nasa}">NASA EONET</a>. We select point observations within seven days, compare reported magnitudes and redraw maps using Natural Earth land outlines. EONET coverage is partial and can lag. ${notice} Records roll off after seven days and may change as sources revise them. No agency endorsement. For safety guidance follow local authorities.<h3>Privacy & corrections</h3>Hosted on GitHub Pages. The publisher collects no form data. Hosting providers may log requests. ${ads?'Google advertising is enabled. <a href="https://policies.google.com/technologies/partner-sites">Google data use</a>.':'Advertising is off.'} ${/^[\w.+-]+@[\w.-]+$/.test(env.CONTACT)?'Contact '+env.CONTACT+' for corrections.':''}</footer></main><script>if(Date.now()-${now}>7200000)document.querySelector('#age').textContent='Archived snapshot · check source timestamps before use.'</script></html>`)
}
const meta=o=>`<small>${esc(o.k)} / ${date(o.t)}</small>`
const visual=o=>`<figure><img alt="World map highlighting ${coords(o)}" src="${o.id}.svg"><figcaption>🟠 Selected location &nbsp; · &nbsp; Pale dots show weekly M4.5+ earthquakes</figcaption></figure>`
for(const o of all){
write(o.id+'.svg',map(o))
page(o.id+'.html',headline(o),`<article>${meta(o)}<h1>${headline(o)}</h1><p>${story(o)}</p>${visual(o)}<a href="${o.url}">View ${o.m?'USGS':'NASA'} record ↗</a> &nbsp; <a href="earth.html">All reports →</a></article>`,story(o))}
const row=o=>`<a class="row" href="${o.id}.html"><strong>${o.m?'M '+o.m.toFixed(1):'◎'}</strong><div>${meta(o)}<h3>${esc(o.name)}</h3></div>↗</a>`
const diff=today.length-qs.filter(o=>now-o.t>=day&&now-o.t<2*day).length
page('earth.html','Global Earth briefing',`<section><div><small>HIGHEST MAGNITUDE / ${today.length?'24 HOURS':'7 DAYS'}</small><h1><a href="${lead.id}.html">${headline(lead)}</a></h1><p>${story(lead)}</p><a class="btn" href="${lead.id}.html">Read report ↗</a></div>${visual(lead)}</section><aside><b>${today.length}</b> M4.5+ in 24 hours &nbsp; (${diff>0?'+':''}${diff} vs prior day) <b>${qs.length}</b> in seven days <b>M${peak(qs).m.toFixed(1)}</b> weekly high</aside><section class="desk"><div><h2>Earthquake wire</h2>${qs.slice(0,8).map(row).join('')}<details><summary>Earlier earthquakes</summary>${qs.slice(8).map(row).join('')}</details></div><div><h2>NASA observations</h2>${ns.map(row).join('')||'No recent point observations available.'}</div></section>`,'Global earthquake comparisons and satellite event observations with maps and source records.')
if(base){
write('robots.txt','User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml\n')
write('sitemap.xml','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+['',...all.map(o=>o.id+'.html')].map(f=>'<url><loc>'+base+'/'+f+'</loc></url>').join('')+'</urlset>')
write('feed.xml','<rss version="2.0"><channel><title>Atlas Wire</title><link>'+base+'/</link><description>Earth desk</description>'+all.slice(0,25).map(o=>`<item><title>${headline(o)}</title><link>${base}/${o.id}.html</link><guid>${base}/${o.id}.html</guid><description>${story(o)}</description></item>`).join('')+'</channel></rss>')}
if(fs.existsSync('public')){if(!fs.existsSync('public/.atlas-generated'))throw Error('Move existing public directory first');fs.rmSync('public',{recursive:true})}
write('.atlas-generated','Atlas Wire')
fs.renameSync(out,'public')
console.log(qs.length,ns.length,notice)
