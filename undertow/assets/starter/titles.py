"""Lower thirds on the 30 fps project clock."""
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
cards=json.loads(Path('film.json').read_text())['cards']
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
 t=(i-1)/30
 active=next((row for row in cards if row[0]<t<row[1]),None)
 if not active:return frame
 a,b,kicker,title,size=active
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
 opacity=ramp(a,b,t,min(.36,(b-a)*.27))
 dim(np.clip(left*1.54,0,.88))
 tag(kicker,title,559,size,sm(a,a+.42,t))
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
