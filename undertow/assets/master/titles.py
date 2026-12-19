"""Typography, drilling log, and camera-tracked Delcambre Canal graphics."""
import cv2, numpy as np, math, json
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
from pathlib import Path
W,H=1280,640
A=2
D='DIN Condensed Bold'
M='Courier New Bold'
G='Georgia Italic'
paper=(255,247,226)
brass=(255,187,83)
flow=json.loads(Path('flow.json').read_text())
@lru_cache(100)
def font(face,n):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+face+'.ttf',n)
def sm(a,b,t):
 v=min(1,max(0,(t-a)/(b-a)))
 return v*v*(3-2*v)
def ramp(a,b,t,n=.42):
 return sm(a,a+n,t)*sm(b,b-n,t)
x=np.linspace(0,1,W,dtype=np.float32)[None,:]
y=np.linspace(0,1,H,dtype=np.float32)[:,None]
left=(1-x)**1.9*y**1.45
right=x**3.2+.0*y
def annotate(frame,i):
 t=(i-1)/24
 if not any(a<t<b for a,b in [(0,3),(3.5,8.98),(9.66,14.47),(15.29,19.18),(25.3,30.06),(30.54,34.75),(40.37,43.13),(47.02,53.03),(54.1,61)]):return frame
 layer=Image.new('RGBA',(W*A,H*A))
 pen=ImageDraw.Draw(layer)
 opacity=1
 def xy(p):return tuple(round(A*v) for v in p)
 def ink(c,a=1):return c+(min(255,round(a*255)),)
 def text(s,X,Y,h,f=D,c=paper,anchor='ls',a=1,stroke=0):
  if a<=0:return
  pen.text(xy((X,Y)),s,font=font(f,round(h*A)),fill=ink(c,a),anchor=anchor,stroke_width=int(stroke*A),stroke_fill=(9,11,12,100))
 def stroke(pts,w=1,c=brass,a=1):
  pen.line([xy(p) for p in pts],fill=ink(c,a),width=round(A*w),joint='curve')
 def dot(X,Y,R,c=brass,a=1):
  pen.ellipse([*xy((X-R,Y-R)),*xy((X+R,Y+R))],fill=ink(c,a))
 def dim(alpha):
  nonlocal frame
  frame=(frame*(1-opacity*alpha[:,:,None])).astype(np.uint8)
 def tag(first,second,bottom,size,fade):
  p=78;h=bottom+10*(1-fade)
  stroke([(p,h-size*.89-18),(p+47*fade,h-size*.89-18)],2.5)
  text(first,p+59,h-size*.89-12,20,M,brass)
  text(second,p,h,size)
 if t<3:
  opacity=ramp(.12,2.95,t,.53);dim(.43*left)
  text('ANIMATED RECONSTRUCTION',74,574,18,M,paper,a=.84)
 elif t<9:
  opacity=ramp(3.53,8.97,t,.6)
  dim(np.clip(left*1.68,0,.88))
  tag('LOUISIANA    20 NOV 1980','Lake Peigneur',557,91,sm(3.54,4.29,t))
 elif t<14.5:
  opacity=ramp(9.66,14.47,t,.34);dim(right*.67)
  d=1248*sm(9.78,12.87,t)
  yy=320;xx=1198
  for k in range(-8,42):
   v=k*50;py=yy+(v-d)*.43
   if py<92 or py>548 or v<0:continue
   w=30 if k%4==0 else 15
   stroke([(xx-w,py),(xx,py)],1.5,paper,.75*sm(228,82,abs(py-yy)))
  stroke([(xx-58,yy),(xx+2,yy)],3)
  text('DEPTH',1119,295,19,M,brass,'rs')
  text(f'{round(d):,} ft',1120,349,62,D,paper,'rs')
 elif t<20:
  opacity=ramp(15.29,19.18,t,.47);dim(.82*left)
  tag('JEFFERSON ISLAND MINE','Junius Gaddison',565,57,sm(15.29,15.9,t))
 elif t<30.3:
  opacity=ramp(25.3,30.06,t);dim(.75*left)
  for n,at in enumerate((25.82,26.45,27.08)):
   v=sm(at-.025,at+.04,t)
   p=78+n*67
   stroke([(p,493),(p+56,493)],5,paper,.34)
   if v:stroke([(p,493),(p+56*v,493)],6,brass)
  q=sm(27.23,27.63,t)
  text('EVACUATE',76,560+8*(1-q),58,D,paper,'ls',q)
 elif t<35:
  opacity=ramp(30.54,34.75,t);dim(.78*left)
  tag('MINE SHAFT','1,300 ft below',561,56,sm(30.54,31.12,t))
 elif t<44:
  opacity=ramp(40.37,43.13,t);dim(.91*left)
  tag('WHIRLPOOL','¼ mile across',563,60,sm(40.37,41.02,t))
 elif t<54:
  opacity=ramp(47.02,53.03,t,.49)
  dim(.48*right+.07)
  pts=np.array(flow[str(i)])
  q=sm(49.155,49.76,t)
  amber=np.array(brass);sea=np.array((126,221,218))
  color=tuple(np.rint(amber*q+sea*(1-q)).astype(int).tolist())
  def point(k):
   n=math.floor(k)
   return pts[n]+(pts[n+1]-pts[n])*(k-n)
  stroke(pts[:71],46,color,.14)
  stroke(pts[:71],2,color,.57)
  # The velocity passes through zero while the arrowheads turn around.
  for j in range(10):
   idx=(7.1*j+6.5*math.log(math.cosh((t-49.46)*2.15)))%71
   if idx<1 or idx>69.5 or abs(idx-53)<1.2:continue
   center=point(idx);d=point(idx+1)-point(idx-1);d/=np.linalg.norm(d)
   d=d*math.cos(math.pi*(1-q))+np.array([-d[1],d[0]])*math.sin(math.pi*(1-q))
   tangent=np.array([-d[1],d[0]])
   stroke([center-9*d-10*tangent,center+5*d,center-9*d+10*tangent],4.5,paper,sm(69.5,65,idx)*sm(1.2,2.42,abs(idx-53)))
  ref=pts[53]
  stroke([ref,(ref[0]+80,ref[1]),(787,249),(842,249)],1.5,color,.82)
  dot(*ref,6,color);dot(*ref,2,(12,23,26))
  text('Delcambre Canal',842,306,53,D,paper)
  text('OUT TO SEA',843,342,25,M,color,a=1-sm(49.08,49.45,t))
  text('FLOW REVERSED',843,342,25,M,color,a=sm(49.48,49.79,t))
 else:
  opacity=sm(54.1,55.04,t)
  dim(.53+.21*right)
  zoom=sm(54.12,60.78,t)
  h=320+14*(1-zoom);sz=51
  text('MINE SAFETY AND HEALTH ADMINISTRATION',640,h-111,20,M,brass,'ms')
  stroke([(561,h-87),(719,h-87)],1,brass,.76)
  text('“it was not possible to determine',640,h-6,sz,G,paper,'ms')
  line='the exact cause of the inundation.”'
  w=font(G,round(sz*A)).getlength(line)/A
  pct=sm(56.43,58.32,t)
  if pct:stroke([(640-w/2-6,h+47),(640-w/2-6+(w+12)*pct,h+47)],48,(195,117,33),.58)
  text(line,640,h+61,sz,G,paper,'ms')
  text('JEFFERSON ISLAND MINE    /    CONCLUSION    /    P. 44',640,h+137,18,M,paper,'ms',.78)
 if opacity<=0:return frame
 box=layer.getbbox()
 if not box:return frame
 x1,y1,x2,y2=box
 x1,y1,x2,y2=x1//A,y1//A,(x2+1)//A,(y2+1)//A
 region=layer.crop((x1*A,y1*A,x2*A,y2*A)).resize((x2-x1,y2-y1),Image.Resampling.LANCZOS)
 arr=np.asarray(region)
 alpha=arr[:,:,3:4].astype('f')*(opacity/255)
 dst=frame[y1:y2,x1:x2]
 dst[:]=np.clip(dst*(1-alpha)+arr[:,:,2::-1]*alpha+.5,0,255)
 return frame
if __name__=='__main__':
 import sys
 for i in map(int,sys.argv[1:]):
  path=Path(f'frames/{i:04}.png')
  if not path.exists():path=Path(f'checks/p{i:04}.png')
  im=cv2.resize(cv2.imread(str(path)),(W,H))
  cv2.imwrite(f'checks/t{i:04}.jpg',annotate(im,i))

