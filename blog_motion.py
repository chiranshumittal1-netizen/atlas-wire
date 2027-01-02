"""Free original Atlas Lens motion graphics: deterministic perspective/3D shading + H.264.
No network, model, music, external footage, or extra Python packages. Run before committing a new guide.
"""
import math, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from functools import lru_cache
from blog_agent import assemble
W,H,FPS,SECONDS=960,540,24,12

def color(c):return bytes(c)
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
BASE=bytearray().join(color(mix((11,27,43),(21,47,57),y/(H-1)))*W for y in range(H))

def span(buf,x1,x2,y,c):
 if not 0<=y<H:return
 x1=max(0,int(x1));x2=min(W-1,int(x2))
 if x2>=x1:buf[(y*W+x1)*3:(y*W+x2+1)*3]=color(c)*(x2-x1+1)
def rect(buf,x,y,w,h,c):
 for row in range(int(y),int(y+h)):span(buf,x,x+w-1,row,c)
def poly(buf,pts,c):
 ymin=max(0,int(min(y for x,y in pts)));ymax=min(H-1,int(max(y for x,y in pts)))
 for y in range(ymin,ymax+1):
  xs=[]
  for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]):
   if (y1<=y<y2) or (y2<=y<y1):xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
  xs.sort()
  for a,b in zip(xs[::2],xs[1::2]):span(buf,math.ceil(a),math.floor(b),y,c)
def disk(buf,cx,cy,r,c):
 for dy in range(-r,r+1):
  dx=int(math.sqrt(max(0,r*r-dy*dy)));span(buf,cx-dx,cx+dx,cy+dy,c)
def line(buf,x1,y1,x2,y2,c,w=2):
 dx=x2-x1;dy=y2-y1;n=max(1,int(max(abs(dx),abs(dy))))
 for i in range(n+1):
  x=round(x1+dx*i/n);y=round(y1+dy*i/n)
  for z in range(-w//2,w//2+1):span(buf,x-w//2,x+w//2,y+z,c)
def ellipse(buf,cx,cy,rx,ry,c,w=2):
 if rx<2 or ry<1:return
 n=100;last=(cx+rx,cy)
 for i in range(1,n+1):
  a=2*math.pi*i/n;p=(cx+rx*math.cos(a),cy+ry*math.sin(a));line(buf,*last,*p,c,w);last=p
@lru_cache(maxsize=32)
def sphere_sprite(radius,base):
 rows=[]
 for dy in range(-radius,radius+1):
  dx=int(math.sqrt(max(0,radius*radius-dy*dy)));data=bytearray()
  for x in range(-dx,dx+1):
   nx=x/radius;ny=dy/radius;nz=math.sqrt(max(0,1-nx*nx-ny*ny));light=max(0,-.55*nx-.4*ny+.73*nz);reflect=max(0,nz)**5
   c=tuple(min(255,round(v*(.25+.75*light)+30*reflect)) for v in base);data.extend(c)
  rows.append((-dx,bytes(data)))
 return rows
def sphere(buf,x,y,r,base):
 x,y=round(x),round(y)
 for dy,(left,data) in enumerate(sphere_sprite(r,base),-r):
  yy=y+dy
  if not 0<=yy<H:continue
  start=x+left;end=start+len(data)//3;lo=max(0,start);hi=min(W,end)
  if hi>lo:buf[(yy*W+lo)*3:(yy*W+hi)*3]=data[(lo-start)*3:(hi-start)*3]
def scene(slug,t):
 b=bytearray(BASE);rect(b,0,0,W,7,(165,206,200));rect(b,0,452,W,88,(9,23,37));rect(b,40,438,880,1,(70,105,120))
 for x in range(70,W,140):line(b,x,125,x,423,(26,50,61),1)
 for y in range(140,435,50):line(b,35,y,925,y,(26,50,61),1)
 if slug=='earthquake-magnitude':
  # Orthographic/isometric 3-D cross-section with a moving pulse through layered strata.
  top=[(205,252),(543,160),(801,252),(469,335)];front=[(205,252),(469,335),(469,406),(205,324)];right=[(469,335),(801,252),(801,323),(469,406)]
  poly(b,front,(178,100,72));poly(b,right,(115,76,64));poly(b,top,(65,113,112))
  for dy,c in [(24,(230,161,104)),(47,(96,78,78))]:
   poly(b,[(205,252+dy),(469,335+dy),(469,344+dy),(205,261+dy)],c);poly(b,[(469,335+dy),(801,252+dy),(801,261+dy),(469,344+dy)],mix(c,(12,30,45),.2))
  line(b,537,201,510,260,(245,218,154),4);line(b,510,260,551,284,(245,218,154),4);line(b,551,284,521,322,(245,218,154),4)
  # Expanding wavefronts, deliberately stylized and not mapped to a measured event.
  for j in range(4):
   phase=(t*.42+j*.24)%1;rx=12+phase*177;ry=rx*.29
   ellipse(b,524,260,rx,ry,mix((249,220,146),(65,113,112),phase*.73),2)
  for x,y,r in [(350,254,6),(675,251,10)]:
   line(b,x,y,x,y-36,(183,230,213),2);sphere(b,x,y-38,r,(180,224,205))
  # Underline that two observation sites can have different shaking.
  if t>=4:
   for i,h in enumerate([14,27,42,21]):rect(b,330+i*10,405-h*(.7+.3*math.sin(t*4+i)**2),6,h*(.7+.3*math.sin(t*4+i)**2),(139,212,196))
   for i,h in enumerate([29,53,70,51]):rect(b,657+i*10,405-h*(.7+.3*math.sin(t*4+i)**2),6,h*(.7+.3*math.sin(t*4+i)**2),(242,186,124))
 elif slug=='solar-lunar-eclipse':
  # Shaded spheres, dimensional orbital guides, animated alignment.
  f=ease((t-5)/2);earth_x=746*(1-f)+480*f;moon_x=480*(1-f)+746*f;earth_y=270+math.sin(math.pi*f)*54;moon_y=270-math.sin(math.pi*f)*54
  poly(b,[(168,221),(865,258),(865,282),(168,319)],(74,65,51))
  if f<.5:poly(b,[(moon_x,moon_y-27),(858,257),(858,283),(moon_x,moon_y+27)],(8,20,34))
  else:poly(b,[(earth_x,earth_y-51),(858,246),(858,294),(earth_x,earth_y+51)],(8,20,34))
  ellipse(b,620,270,220,120,(70,113,128),1);ellipse(b,620,270,168,80,(40,87,105),1)
  sphere(b,166,270,77,(245,160,73));sphere(b,earth_x,earth_y,58,(81,164,172));sphere(b,moon_x,moon_y,30,(190,184,158) if f<.5 else (190,115,91));
  for x,y in [(166,270),(earth_x,earth_y),(moon_x,moon_y)]:line(b,x,y+75,x,y+95,(80,121,132),1)
 elif slug=='post-quantum-cryptography':
  # Dimensional abstract lock with pulsing network links; high-level illustration only.
  pts=[(110,202),(160,340),(310,180),(308,367),(650,180),(652,367),(800,202),(850,340)]
  for i,(x,y) in enumerate(pts):
   line(b,x,y,480,276,(60,110,123),2);phase=(t*.55+i*.15)%1;px=x+(480-x)*phase;py=y+(276-y)*phase;sphere(b,px,py,5,(208,221,166));sphere(b,x,y,13,(93,160,172))
  poly(b,[(480,143),(605,193),(605,304),(480,405),(355,304),(355,193)],(48,89,107));poly(b,[(480,143),(605,193),(605,304),(480,405),(480,352),(566,282),(566,218)],(29,61,80))
  # Shackle in front of the shield; body depth, not a model of any real device.
  for i in range(30):
   a=math.pi+i*math.pi/29;b1=math.pi+(i+1)*math.pi/29;line(b,480+42*math.cos(a),246+41*math.sin(a),480+42*math.cos(b1),246+41*math.sin(b1),(220,220,184),10)
  poly(b,[(422,245),(538,245),(553,256),(553,326),(438,326),(422,314)],(208,177,119));rect(b,422,245,116,69,(234,213,159));disk(b,480,278,11,(39,75,92));rect(b,476,279,8,18,(39,75,92))
 elif slug=='new-year-time-zones':
  # Two dimensional clocks at the same instant. Clock hands and dates remain factual.
  for cx,accent,hour in [(280,(149,215,199),0),(680,(232,192,128),9)]:
   disk(b,cx,287,109,(13,32,47));sphere(b,cx,274,109,(43,100,117))
   ellipse(b,cx,274,108,108,accent,3)
   for k in range(12):
    a=k*math.pi/6-math.pi/2
    line(b,cx+88*math.cos(a),274+88*math.sin(a),cx+98*math.cos(a),274+98*math.sin(a),(214,224,207),3)
   a=hour*math.pi/6-math.pi/2
   line(b,cx,274,cx+61*math.cos(a),274+61*math.sin(a),(245,236,202),7)
   line(b,cx,274,cx,196,(245,236,202),5);disk(b,cx,274,8,(245,236,202))
  line(b,389,274,571,274,(104,155,161),3)
  phase=(t*.45)%1;sphere(b,389+182*phase,274,8,(230,214,162))
 elif slug=='aurora-forecast':
  # Original schematic of aurora bands; not a numeric forecast or event image.
  for r in (134,172,215):ellipse(b,480,293,r,r*.54,(55,103,120),1)
  sphere(b,480,292,107,(69,145,165))
  for dy in [-32,0,31]:
   rx=int(math.sqrt(107*107-dy*dy));ellipse(b,480,292+dy,rx,17,(116,171,178),1)
  for a in range(-90,91,6):
   x=480+a*.94
   y=236+9*math.cos(a*.04+t*1.3)+5*math.sin(a*.13-t*1.1)
   h=20+17*(.5+.5*math.sin(a*.11+t*2))
   line(b,x,y-h,x+3,y,(99,209,175),3)
   line(b,x,y-2,x+6,y+4,(171,242,193),3)
  for a in range(-75,76,8):
   x=480+a;y=368+5*math.sin(a*.08+t*1.3)
   line(b,x,y,x+3,y+9,(102,196,167),3)
  for j in range(6):
   f=(t*.45+j/6)%1
   x=90+260*f;y=230+32*j
   sphere(b,x,y,4,(236,206,144))
  if t>=4:ellipse(b,480,293,160+25*ease((t-4)/4),94,(127,211,200),2)
 elif slug=='tornado-watch-warning':
  # Fictional, static comparison of regional potential and specific threat.
  for cx,accent,small in [(260,(229,177,103),False),(700,(205,105,102),True)]:
   top=[(cx-177,212),(cx+122,176),(cx+177,340),(cx-122,376)]
   poly(b,[(cx-177,212),(cx-122,376),(cx-122,389),(cx-177,225)],(15,34,47))
   poly(b,[(cx-122,376),(cx+177,340),(cx+177,353),(cx-122,389)],(21,49,59))
   poly(b,top,(54,101,112))
   area=[(cx-148,239),(cx+92,210),(cx+144,322),(cx-102,350)] if not small else [(cx-65,251),(cx-11,226),(cx+76,287),(cx+54,315),(cx-42,295)]
   glow=.85+.15*ease(t/4) if not small else .8+.2*ease((t-4)/3)
   poly(b,area,mix((54,101,112),accent,glow))
   for j in range(1,4):
    f=j/4;line(b,cx-177+299*f,212-36*f,cx-122+299*f,376-36*f,(117,153,155),1)
    line(b,cx-177+55*f,212+164*f,cx+122+55*f,176+164*f,(117,153,155),1)
 elif slug=='quadrantid-meteor-shower':
  # Perspective of apparent radiant, deliberately not a sky chart or numeric rate.
  cx,cy=480,276
  for j in range(44):
   x=50+(j*173)%850;y=142+(j*89)%265
   disk(b,x,y,1 if j%5 else 2,(125,166,179))
  ellipse(b,cx,cy,210,115,(49,84,103),1);ellipse(b,cx,cy,145,75,(58,98,113),1)
  for i,(dx,dy) in enumerate([(-360,-98),(-300,138),(334,-112),(347,120),(18,156),(-150,-122)]):
   line(b,cx,cy,cx+dx,cy+dy,(63,109,124),1)
   f=(t*.36+i*.19)%1;start=max(.13,f-.28);end=max(.14,f)
   for k in range(6):
    a=start+(end-start)*k/6;b2=start+(end-start)*(k+1)/6
    line(b,cx+dx*a,cy+dy*a,cx+dx*b2,cy+dy*b2,mix((81,147,162),(255,234,166),k/5),2)
   if f>.14:sphere(b,cx+dx*f,cy+dy*f,4,(245,218,145))
  ellipse(b,cx,cy,16,16,(133,223,204),2);disk(b,cx,cy,4,(239,226,164))
 elif slug=='ramadan-moon-calendar':
  # Three visual beats: a thin crescent, local horizon, and the year-length comparison.
  if t<4:
   for j in range(30):disk(b,54+(j*131)%850,135+(j*61)%240,1,(123,164,177))
   for j,(x,r) in enumerate([(220,65),(480,65),(740,65)]):
    disk(b,x,270,r,(216,226,217)); offset=[0,18,65][j];disk(b,x-offset,270,r,(25,49,64))
    ellipse(b,x,270,r,r,(83,121,135),1)
   for x in [350,610]:line(b,x-40,270,x+40,270,(154,203,192),3);poly(b,[(x+40,270),(x+27,259),(x+27,281)],(154,203,192))
  elif t<8:
   for cx,cloud in [(250,False),(710,True)]:
    rect(b,cx-180,150,360,244,(37,80,102));rect(b,cx-180,350,360,44,(20,43,54))
    disk(b,cx,235,32,(249,229,166));disk(b,cx-13,229,32,(37,80,102))
    if cloud:
     for k in range(5):disk(b,cx-65+k*31,235+(k%2)*14,33,(86,113,129))
   line(b,480,162,480,393,(142,181,184),2)
  else:
   f=ease((t-8)/1.2)
   rect(b,105,205,730*f,42,(233,186,126))
   rect(b,105,309,708*f,42,(126,199,186))
   if f>.99:line(b,813,359,813,388,(214,231,219),2);line(b,835,359,835,388,(214,231,219),2);line(b,813,388,835,388,(214,231,219),2)
 else:
  # Generic perspective knowledge cards for future guides; article facts supply the titles.
  for i in range(3):
   a=t*0.4+i*2.094;x=480+math.cos(a)*240;y=275+math.sin(a)*50
   poly(b,[(x-70,y-70),(x+70,y-103),(x+70,y+43),(x-70,y+76)],(55,107,117));poly(b,[(x+70,y-103),(x+95,y-88),(x+95,y+58),(x+70,y+43)],(36,69,80))
   sphere(b,x,y-12,24,(170,220,203))
 return b

def fonts():
 for root in [Path('/System/Library/Fonts/Supplemental'),Path('/usr/share/fonts/truetype/dejavu')]:
  for name in ['Arial Bold.ttf','DejaVuSans-Bold.ttf']:
   if (root/name).exists():return root/name
 return None

def render(slug,out):
 article=assemble(slug)
 if not article.get('eligible'):raise ValueError('Source gate rejected clip topic')
 if slug=='earthquake-magnitude':title='One event. Different shaking.';caps=['Magnitude measures the size of the earthquake.','Local shaking can differ at two observation sites.','Read the map legend before comparing events.']
 elif slug=='solar-lunar-eclipse':title='Solar or lunar?';caps=['Solar eclipse: Moon between Sun and Earth.','Lunar eclipse: Earth between Sun and Moon.','The alignment changes which shadow is cast.']
 elif slug=='post-quantum-cryptography':title='Digital trust in the quantum era';caps=['New cryptographic methods prepare for future risks.','Confidentiality and authenticity address different needs.','A standard is not the same as universal adoption.']
 elif slug=='new-year-time-zones':title='One instant. Two calendar dates.';caps=['14:00 UTC on December 31: two local clock times.','Left: UTC+10, midnight on January 1.','Right: UTC-5, 09:00 on December 31.']
 elif slug=='aurora-forecast':title='Reading the aurora forecast';caps=['Solar-wind energy interacts with Earth’s magnetic field.','Kp describes broad geomagnetic activity, not a local time.','Check forecast location, darkness and local cloud cover.']
 elif slug=='tornado-watch-warning':title='Watch or warning?';caps=['Left: watch = potential tornadoes; prepare.','Right: warning = tornado threat; shelter now.','A warning can occur without a prior watch.']
 elif slug=='quadrantid-meteor-shower':title='Why meteors seem to radiate';caps=['Earth passes through a narrow trail of particles.','Meteor tracks appear to extend from a radiant.','Ideal hourly rates are not local visibility promises.']
 elif slug=='ramadan-moon-calendar':title='One Moon. Two calendars.';caps=['New Moon, crescent, then more illumination.','Local sky conditions affect crescent visibility.','Lunar year: about 354 days; solar year: about 365.']
 else:title=article['title'];caps=[x['heading'] for x in article['sections'][:3]]
 if not shutil.which('ffmpeg'):raise RuntimeError('FFmpeg is not available')
 out=Path(out).resolve();out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='atlas-motion-') as d:
  d=Path(d);font=fonts();fp='fontfile='+str(font).replace(' ','\\ ') if font else 'font=Sans';filters=[]
  def add(text,name,size,x,y,enable=None,clr='white'):
   f=d/(name+'.txt');f.write_text(text,encoding='utf-8'); filt=f"drawtext={fp}:textfile='{f}':expansion=none:fontsize={size}:fontcolor={clr}:x={x}:y={y}";filters.append(filt+(':'+f"enable='{enable}'" if enable else ''))
  add('ATLAS LENS / VISUAL GUIDE','tag',16,40,26,clr='0xA6D6CF');add(title[:64],'title',36,40,53);add('Conceptual illustration • not to scale','note',13,40,423,clr='0xC0D4DA')
  for i,c in enumerate(caps):add(c[:78],f'cap{i}',24,40,474,'between(t,'+str(i*4)+','+str((i+1)*4-.001)+')')
  if slug=='ramadan-moon-calendar':
   add('SOLAR YEAR  ·  365 DAYS','solarbar',18,105,176,'gte(t,8)',clr='0xE9BA7E');add('LUNAR YEAR  ·  354 DAYS','lunarbar',18,105,281,'gte(t,8)',clr='0x7EC7BA')
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf',','.join(filters),'-an','-c:v','libx264','-preset','fast','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
  with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
   for i in range(FPS*SECONDS):p.stdin.write(scene(slug,i/FPS))
   p.stdin.close()
   if p.wait()!=0:raise RuntimeError('Video encoding failed')
 return out
if __name__=='__main__':
 for slug in sys.argv[1:]:print(render(slug,Path('lens-'+slug+'.mp4')))
