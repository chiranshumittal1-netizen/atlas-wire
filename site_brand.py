"""Self-contained square Atlas favicon in SVG, PNG and ICO formats."""
import struct,zlib
from pathlib import Path
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="96" height="96"><rect width="96" height="96" rx="17" fill="#ad2631"/><path d="M48 13 82 80H64l-4-11H36l-4 11H14L48 13Zm0 28-7 17h14l-7-17Z" fill="#fff" fill-rule="evenodd"/></svg>'
def png_data():
 n=96;raw=bytearray()
 for y in range(n):
  raw.append(0)
  for x in range(n):
   # simple letter A with cutout; 4x coverage anti-aliasing.
   weights=[]
   for dx,dy in ((.25,.25),(.75,.25),(.25,.75),(.75,.75)):
    xx=x+dx;yy=y+dy;w=(yy-13)*34/67
    outer=13<=yy<=80 and abs(xx-48)<=w
    inner=41<=yy<=58 and abs(xx-48)<(yy-41)*7/17
    foot=yy>69 and 36<xx<60
    weights.append(outer and not inner and not foot)
   q=sum(weights)/4;raw.extend(round(a+(255-a)*q) for a in (173,38,49))
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
def write_icons(root):
 root=Path(root);png=png_data();(root/'favicon.svg').write_text(SVG,encoding='utf8');(root/'favicon.png').write_bytes(png)
 (root/'favicon.ico').write_bytes(struct.pack('<HHH',0,1,1)+struct.pack('<BBBBHHII',96,96,0,0,1,24,len(png),22)+png)
def tags(base):return '<link rel="icon" type="image/png" sizes="96x96" href="'+base+'/favicon.png"><link rel="apple-touch-icon" href="'+base+'/favicon.png">'
