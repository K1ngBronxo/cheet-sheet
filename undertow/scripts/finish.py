"""Tone, motion-compensated noise reduction, subtle halation and H.264 output."""
import numpy as np, cv2, subprocess, sys, time
from pathlib import Path
from functools import lru_cache
cv2.setNumThreads(2)
folder=Path('frames')
import json, wave
N=json.loads(Path('film.json').read_text())['frames'] if Path('film.json').exists() else 1440
from titles import annotate
reduce=lambda x: cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
full=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_LINEAR)
W,H=1280,640
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
vig=1-.25*((X/W-.5)**2*3.1+(Y/H-.48)**2*2.75)**1.58
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
def blur(a,f):return cv2.GaussianBlur(a,(0,0),f)
@lru_cache(6)
def read(i):
 path=folder/('%04d.png'%i)
 with path.open('rb') as stream:
  stream.seek(-8,2)
  if stream.read()!=bytes.fromhex('49454e44ae426082'):raise ValueError(f'Truncated {path}')
 raw=cv2.imread(str(path))
 if raw is None:raise ValueError(path)
 assert raw.shape==(H,W,3)
 return raw.astype('f'),reduce(cv2.cvtColor(raw,cv2.COLOR_BGR2GRAY))
def temporal(i):
 raw,gray=read(i)
 acc=raw.copy();mass=np.ones((H,W,1),'f')
 for j in [i-1,i+1]:
  if j<1 or j>N:continue
  nxt,gn=read(j)
  uv=full(dis.calc(gray,gn,None))*2
  comp=cv2.remap(nxt,X+uv[:,:,0],Y+uv[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  d=cv2.cvtColor(cv2.absdiff(raw,comp),cv2.COLOR_BGR2GRAY)
  wt=(.69*np.exp(-(blur(d,1.2)/13)**2-(d/27)**2))[:,:,None]
  acc+=comp*wt;mass+=wt
 return acc/mass
def finish(i):
 a=temporal(i)*(1/255)
 g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
 # restore the fine edges softened by the Cycles denoiser
 a+=.34*(a-blur(a,1.14))+.08*(a-blur(a,5))
 sat=.83
 a=a*sat+(1-sat)*g[:,:,None]
 # local bloom only from the brightest practical sources
 hi=(a*np.clip((g-.56)*2.2,0,1)[:,:,None])
 hal=full(blur(reduce(hi),4.1))*.162+full(blur(reduce(reduce(hi)),8))*.195
 a+=hal*np.array([.83,.9,1.09],dtype='f')
 a=a*vig[:,:,None]
 a=np.maximum(a,0)
 a=a*(1.018-.048*a*a)+(.012+.014*g[:,:,None])*np.array([1.49,1.05,.61],dtype='f')
 a=.5+.5*np.tanh((a-.5)*1.17)/np.tanh(.585)
 grain=np.random.default_rng(5321+i).normal(0,1.33,(H,W,1)).astype('f')
 return np.clip(a*255+grain+.5,0,255).astype('uint8')
if __name__=='__main__':
 if sys.argv[1:]:
  for i in map(int,sys.argv[1:]):cv2.imwrite('grade%04d.jpg'%i,annotate(finish(i),i),[1,97])
 else:
  with wave.open('mix.wav','rb') as w:
   if w.getnchannels()!=2 or w.getframerate()!=48000 or abs(w.getnframes()-1600*N)>1:raise ValueError('Expected 48 kHz stereo PCM, 1600 samples per frame.')
  missing=[i for i in range(1,N+1) if not (folder/f'{i:04}.png').is_file()]
  if missing:raise ValueError(f'Missing {len(missing)} frames starting at {missing[0]}')
  args='ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1280x640 -framerate 30 -i - -i mix.wav -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -threads 4 -preset slow -crf 14 -c:a aac -b:a 256k -movflags +faststart export.partial.mp4'.split()
  with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
   for i in range(1,N+1):
    proc.stdin.write(annotate(finish(i),i).tobytes())
    if i%30==0:print('frame',i,flush=True)
   proc.stdin.close()
   if proc.wait():raise RuntimeError('Encoding failed')
  Path('export.partial.mp4').replace('export.mp4')
