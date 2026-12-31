"""Stable editorial prints rendered independently for every story."""
import random,re
from html import escape
def draw(o):
 r=random.Random(o['id'])
 n=r.randint
 ink,paper,spot,sea=r.choice(['122f42 f9e3b2 f25031 297a83','102841 f4e9ca ed6839 3882b5','1e2931 fff0d5 c53625 699889','2d1e43 f9debb ef6e39 8d7097']).split()
 ink,paper,spot,sea=['#'+x for x in (ink,paper,spot,sea)]
 motifs=[('puzzle|jigsaw','puzzle'),('legal|justice|law','justice'),('hurricane|storm|wind','storm'),('privacy|risk','lock'),('book|author|writer','book'),('fake|evidence','eye'),('shooting stars|meteor','meteor')]
 topic=next((v for k,v in motifs if re.search(k,o['title'],re.I)),dict(World='world',Technology='chip',Science='orbit',Business='bank')[o['section']])
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 670"><title>{escape(o["title"])}</title><defs><pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{ink}"/></pattern></defs><rect width="1200" height="670" fill="{paper}"/>']
 add=s.append
 def path(d,c,stroke='none',w=1): add(f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{w}"/>')
 def circle(x,y,a,c):add(f'<circle cx="{x}" cy="{y}" r="{a}" fill="{c}"/>')
 x=n(420,770)
 circle(1200-x,n(200,340),n(200,330),spot)
 for i in range(3):
  y=360+i*95
  path(f'M0 {y} Q{n(200,800)} {n(40,650)} 1200 {y+n(-160,100)}V680H0Z',[sea,ink,spot][i])
 for i in range(25):
  a=n(0,1200);b=n(10,660)
  path(f'M{a} {b}h{n(20,160)}','none',paper,2)
 add(f'<g transform="translate({x} 330) rotate({n(-13,13)})" stroke-linejoin="round">')
 circle(0,0,257,ink);circle(0,0,246,paper);circle(0,0,231,ink)
 if topic=='puzzle':
  path('M-136 -136H-40C-110 -265 110 -265 40 -136H136V-36C12 -106 12 106 136 36V136H36C106 12 -106 12 -36 136H-136V36C-265 106 -265 -106 -136 -36Z',paper)
 elif topic in ('eye','world','storm','orbit','meteor'):
  for i in range(7):
   add(f'<ellipse rx="{210-i*15}" ry="{35+i*11}" transform="rotate({i*24 if topic=="storm" else i*3-15})" stroke="{paper}" stroke-width="4" fill="none"/>')
  circle(0,0,97,spot);circle(0,0,60,sea);circle(0,0,36,ink)
  if topic=='meteor':
   for i in range(14):
    a=n(-200,500);b=n(-200,220)
    path(f'M{a} {b}l210 -126 -201 139Z',paper)
  if topic=='world':
   for i in range(3):add(f'<ellipse rx="{60+i*56}" ry="206" fill="none" stroke="{paper}" stroke-width="5"/>')
 elif topic=='chip':
  for i in range(4):
   add('<g transform="rotate('+str(i*90)+')">')
   for j in range(-100,101,25):path(f'M{j} -110v-{n(35,90)}','none',paper,9)
   add('</g>')
  path('M-115 -115H115V115H-115Z',spot,paper,10)
  for i in range(49):circle((i%7-3)*27,(i//7-3)*27,7,paper)
 elif topic=='book':
  path('M0 -102Q-90 -162 -172 -120V105Q-90 66 0 140Q90 66 172 105V-120Q90 -162 0 -102Z',paper)
  path('M0 -102V140','none',spot,8)
 elif topic=='lock':
  path('M-78 0V-75A78 78 0 0 1 78 -75V0','none',paper,31)
  path('M-127 -30H127V136H-127Z',spot);circle(0,41,26,ink)
 elif topic=='justice':
  path('M0 -156V124M-142 -95H142M-90 124H90','none',paper,16)
  for i in [-110,110]:
   path(f'M{i} -95l-60 135h120Z','none',paper,5)
   path(f'M{i-60} 40a60 50 0 0 0 120 0Z',spot)
 else:
  path('M-175 -64L0 -166L175 -64ZM-168 100H168V127H-168Z',paper)
  for i in range(-132,133,66):path(f'M{i} -42V81','none',paper,34)
  circle(0,-101,18,spot)
 add('</g><rect width="1200" height="670" fill="url(#dots)" opacity=".29"/></svg>')
 return ''.join(s)
