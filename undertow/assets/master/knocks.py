import numpy as np, soundfile as sf
from scipy import signal
from pathlib import Path
fs=48000
T=np.pi*2
rng=np.random.default_rng(3758)
at=lambda sec:round(sec*fs)
s=np.sin
e=np.exp
clip=lambda a:np.clip(a,0,1)
def span(sec):return np.arange(at(sec))/fs
t=span(6.4)
fx=np.zeros((len(t),2));music=fx.copy();dialog=t*0
def noise(u,a,b):
 x=signal.sosfilt(signal.butter(3,(a,b),btype='bandpass',fs=fs,output='sos'),rng.normal(size=len(u)))
 return x/x.std()
def place(a,y,p=0,track=fx):
 i=at(a);end=min(len(t),i+len(y))
 if end>i:track[i:end]+=np.array([y*np.sqrt(1-p),y*np.sqrt(1+p)]).T[:end-i]
def fade(u,a,b):return clip(u/a)*clip((u[-1]-u)/b)
def hit(a,f,g,p):
 u=span(2.37)
 x=(s(T*(u*f+1.72*(1-e(-95*u))))+.53*s(T*u*f*1.433))*e(-u*7.45)
 x+=.55*noise(u,70,350)*e(-u*15)
 for j in range(82):
  fr=rng.uniform(310,3410)
  x+=rng.uniform(.027,.151)*s(T*fr*u+rng.uniform(-np.pi,np.pi))*e(-u*(rng.uniform(4,24)+fr*.005))
 x+=noise(u,510,6600)*e(-u*68)*.67
 x+=.38*s(T*(u*f*3.45+.077*s(u*44)))*e(-u*3.3)
 x*=fade(u,.00075,.16)*g
 place(a,x,p)
 place(a+.057,x*.29,-p)
 place(a+.13,x*.17,p*.39)
for a,f,g,p in [(.638,111,.032,.56),(1.499,108,.056,.44),(2.832,101,.19,.42),(3.734,132,.13,.27),(4.96,119,.104,.14),(6.186,108,.1,.08),(7.088,113,.092,-.12)]:
 hit(.8*a,f,g,p)
# Soft motor whine, moving current and spray
for p in [-.75,.75]:
 x=.006*noise(t,360,880)+.011*noise(t,87,235)+.0023*noise(t,2000,7000)
 x*=.85+.16*s(t*8+p)+.095*s(t*14+1.1*p)+.13*s(t*3.1+p)
 x*=.55+1.63*clip((t-2.4)/2.4)
 place(0,x,p)
for j in range(676):
 a=rng.uniform(.06,6.38);f=rng.uniform(470,2130);u=span(.1);p=rng.uniform(-.82,.82)
 x=(s(T*f*(u+6.1*u*u))+.56*noise(u,410,2200))*e(-u*85)*fade(u,.0015,.009)
 place(a,x*rng.uniform(.002,.017)*(.3+.7*clip((a-2.4)/2.4)),p)
for a in [2.17,2.42,2.68]:
 u=span(.73);x=(.017*noise(u,150,1270)+.005*noise(u,1370,3810))*e(-((u-.31)/.137)**2)
 place(a,x,-.33)
place(0,(s(T*60*t)+.25*s(T*180*t)+.17*s(T*360*t))*.012*clip((3.30-t)*1.7),-.65)
# Sub pulse and a small, unresolved string chord
for a,f,g in [(.02,40,.081),(2.82,42,.119),(4.04,43,.12),(6.18,46,.071)]:
 u=span(3.34);x=(s(T*(u*f+1.84*(1-e(-21*u))))+.39*noise(u,28,78))*e(-u*2.76)
 place(a,x*fade(u,.012,.46)*g,0,music)
for p in [-.65,.65]:
 for j,f in enumerate([48.999,73.416,116.54,146.83,220,293.66]):
  ph=T*t*f*(1+.0018*p)+.18*s(t*3.5+j)+.026*s(t*31)
  x=(s(ph)+.4*s(2*ph)+.19*s(3*ph)+.06*s(5*ph))
  env=.46*e(-((t-1.3)/1.6)**2)+.71*clip((t-3)/1.23)*clip((8.26-t)*1.25)
  place(0,x*env*.031/(1+j*.65),p,music)
x=(.03*noise(t,82,318)+.009*noise(t,175,1241)+.041*s(T*(140*t-8*t*t)))*e(-((t-3.165)/.52)**2)
place(0,x,.45*np.tanh((3.125-t)*3))
for i in range(2):
 u=span(2.1);ir=noise(u,150,4100)*e(-u*3.4)*clip((u-.019)*68)
 ir/=np.linalg.norm(ir);fx[:,i]+=.32*signal.fftconvolve(fx[:,i],ir)[:len(t)]
sf.write('knocks.wav',fx,fs,subtype='FLOAT')
