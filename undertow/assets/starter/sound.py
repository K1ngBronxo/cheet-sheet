import numpy as np, soundfile as sf
from scipy import signal as sg
rng=np.random.default_rng(84)
fs=48000
F=lambda s:round(s*fs)
s=np.sin; e=np.exp; pi=np.pi; T=2*pi
import json,sys,subprocess
from pathlib import Path
cfg=json.load(open('film.json'))
N=round(cfg['frames']*fs/30)
if '--preview' not in sys.argv and not Path('vo.wav').is_file():raise SystemExit('Add vo.wav or use --preview for a temporary effects-only track.')
music=np.zeros((N,2));fx=music.copy()
def tt(d):return np.arange(F(d))/fs
def noise(t,a,b):
 x=sg.sosfilt(sg.butter(3,(a,b),'bandpass',fs=fs,output='sos'),rng.normal(size=len(t)))
 return x/(x.std()+1e-8)
def put(a,sig,p=0,bus=fx):
 i=F(a); j=min(N,i+len(sig)); start=max(0,i)
 if i>=N:return
 x=np.array([sig*np.sqrt(1-p),sig*np.sqrt(1+p)]).T
 bus[start:j]+=x[start-i:j-i]
def ramp(x):return np.minimum(1,np.maximum(0,x))
def fade(t,i=.01,o=.09):return ramp(t/i)*ramp((t[-1]-t)/o)
def note(m):return 440*2**((m-69)/12)
def ring(a,f,g,d,p,kind='bell'):
 t=tt(d*4)
 y=0
 modes={'drum':[(1,1),(1.49,.6),(2.65,.37),(4.19,.44),(7.47,.2),(11.7,.15),(14.08,.1),(23.7,.051)],'bell':[(1,.78),(2.002,.3),(3.01,.24),(4.03,.07),(5.05,.043),(6.08,.07)],'steel':[(1,.54),(2.29,.71),(3.55,.31),(5.44,.15),(7.43,.07)]}
 for f1,g1 in modes[kind]:
  y=y+s(T*(f*f1*t+(0 if kind=='bell' else .23)*(1-e(-t*80)))+.11*s(t*6))*g1*e(-t*(1+.23*f1)/d)
 y+=noise(t,700,6500)*e(-t*80)*(.042 if kind=='bell' else .32)
 put(a,y*g*fade(t,.006 if kind=='bell' else .0007,.22),p,music if kind=='bell' else fx)
def impact(a,g,f=46):
 t=tt(3.3);y=s(T*(t*f+2.7*(1-e(-t*32))))*e(-t*2.65)
 y+=.39*noise(t,33,117)*e(-t*2.45)+.19*noise(t,103,700)*e(-t*10)
 put(a,y*g*fade(t,.004))
def pull(a,d,g,p=1):
 t=tt(2*d);x=t/d-1
 y=.24*noise(t,220,1200)+.085*noise(t,1200,5300)+.62*noise(t,36,203)+.38*s(T*np.cumsum(92-45*np.tanh(x*4))/fs)
 put(a-d,y*e(-x*x*6)*g*fade(t,.05),.82*p*np.tanh(3*x))
def pad(a,d,chord,vol):
 t=tt(d); env=fade(t,min(.8,d*.21),min(1.62,d*.55))**1.5
 for i,m in enumerate(chord):
  f=note(m)
  for p in [-.75,.75]:
   phase=T*(f*t*(1+p*.003)+.063*s(t*3.41+.1*m)+.005*s(t*32.2))
   y=sum(s(h*phase+.3*h)*(.56**(h-1)) for h in range(1,6))
   put(a,vol*env*y*(.76+.2*s(t*1.5+m))*([1,.48,.28,.23,.13][i]),p,music)
for args in cfg['pads']:pad(*args)
for start,count,interval in cfg['pulses']:
 for i in range(count):
  a=start+interval*i
  f=note([38,45,50,41,38,45,52,41][i%8]);t=tt(.74)
  y=sg.sawtooth(T*t*f,.61)+.52*sg.sawtooth(T*t*f*1.006,.65)
  put(a,y*.061*fade(t,.037,.24)*e(-t*5.6),.25*s(i),music)
  if i%2==0:impact(a,.082,49)
for a,kind,g,f,d,p in cfg['events']:
 if kind=='impact':impact(a,g,f)
 elif kind=='pull':pull(a,d,g,p)
 elif kind in ('steel','bell','drum'):ring(a,f,g,d,p,kind)
 elif kind=='air':
  t=tt(d)
  put(a,fade(t,.28,.56)*g*(noise(t,250,820)+noise(t,90,220)+.35*noise(t,980,5600)),p)
 else:raise ValueError(kind)
for bus,l,g in [(fx,.8,.126),(music,2.4,.218)]:
 for c in range(2):
  t=tt(l);ir=rng.normal(size=len(t))*e(-6*t/l)*ramp(t/.021);ir=sg.sosfilt(sg.butter(2,4300,fs=fs,output='sos'),ir);ir/=np.linalg.norm(ir)
  bus[:,c]+=g*sg.fftconvolve(bus[:,c],ir)[:N]
v=np.zeros(N)
if Path('vo.wav').exists():
 x,r=sf.read('vo.wav',always_2d=True)
 x=sg.resample_poly(x.mean(axis=1),fs,r)
 if len(x)>N and np.max(abs(x[N:]))>.003:raise ValueError('Voice extends past the final frame')
 v[:min(N,len(x))]=x[:N]
 v=sg.sosfilt(sg.butter(2,76,fs=fs,btype='highpass',output='sos'),v)
 if np.max(abs(v))<.001:raise ValueError('Silent narration')
 v=np.tanh(v*.164/np.sqrt(np.mean(v*v)))
t=np.arange(N)/fs
duck=ramp(sg.sosfiltfilt(sg.butter(2,3.5,fs=fs,output='sos'),v*v)*74)
mix=v[:,None]+music*(.9-.39*duck[:,None])+fx*(.92-.38*duck[:,None])
sf.write('raw.wav',mix*fade(t,.015,.36)[:,None]*.79,fs,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','raw.wav','-af','loudnorm=I=-14.3:TP=-1.65:LRA=9,aresample=48000,apad,atrim=end_sample='+str(N),'-ar','48000','mix.wav'],check=True)
