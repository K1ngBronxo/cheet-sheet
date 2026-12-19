import numpy as np, soundfile as sf
from scipy import signal as sg
rng=np.random.default_rng(84)
fs=48000
F=lambda s:round(s*fs)
s=np.sin; e=np.exp; pi=np.pi; T=2*pi
N=F(48)
music=np.zeros((N,2));fx=music.copy()
def tt(d):return np.arange(F(d))/fs
def noise(t,a,b):
 x=sg.sosfilt(sg.butter(3,(a,b),'bandpass',fs=fs,output='sos'),rng.normal(size=len(t)))
 return x/(x.std()+1e-8)
def put(a,sig,p=0,bus=fx):
 i=F(.8*a); j=min(N,i+len(sig)); start=max(0,i)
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
 d*=.8;t=tt(2*d);x=t/d-1
 y=.24*noise(t,220,1200)+.085*noise(t,1200,5300)+.62*noise(t,36,203)+.38*s(T*np.cumsum(92-45*np.tanh(x*4))/fs)
 put(a-d/.8,y*e(-x*x*6)*g*fade(t,.05),.82*p*np.tanh(3*x))
def pad(a,d,chord,vol):
 t=tt(d); env=fade(t,min(.8,d*.21),min(1.62,d*.55))**1.5
 for i,m in enumerate(chord):
  f=note(m)
  for p in [-.75,.75]:
   phase=T*(f*t*(1+p*.003)+.063*s(t*3.41+.1*m)+.005*s(t*32.2))
   y=sum(s(h*phase+.3*h)*(.56**(h-1)) for h in range(1,6))
   put(a,vol*env*y*(.76+.2*s(t*1.5+m))*([1,.48,.28,.23,.13][i]),p,music)
for a,d,chord,g in [(0,7,[26,38,45,53],.054),(5,5.75,[22,34,48,53],.051),(8.88,4.7,[29,41,48,52,69],.043),(12.96,6.09,[26,38,41,52],.04),(20.4,7.2,[26,38,45,53],.04),(26.5,5.82,[22,34,41,50],.048),(30.78,6.3,[24,36,43,52,62],.052),(35.7,6.38,[26,38,45,53,64],.061),(40.9,6.2,[29,41,48,55,65],.05),(45.38,5.73,[22,34,41,50,60],.06),(51.32,4.6,[26,38,45,53,64],.039),(54.34,5.81,[26,38,45,52],.044)]:pad(a,d*.8,chord,g)
for a,m in [(0.12,74),(2.67,69),(3.35,65),(5.78,64),(7.05,57),(7.7,62),(13.37,62),(15.76,65),(16.37,64),(20.33,50),(24.79,57),(27.67,70),(30.07,65),(34.81,67),(37.35,74),(39.9,69),(40.53,65),(42.42,64),(44.9,72),(46.16,67),(48.66,65),(51.32,74),(52.6,69),(53.76,65),(56.52,64),(58.98,50)]:
 ring(a,note(m),.046 if m>60 else .052,1.17,.34*s(a))
# Bowed string pulses with a rising ostinato
for start,n in [(.675,9),(6.3,11),(21.52,13),(27.7,36)]:
 for i in range(n):
  a=start+i*.625
  if a>50.05:break
  f=note([38,45,50,41,38,45,52,41][i%8]);t=tt(.74)
  y=sg.sawtooth(T*t*f,.61)+.52*sg.sawtooth(T*t*f*1.006,.65)
  put(a,y*.061*fade(t,.037,.24)*e(-t*5.6),.25*s(i),music)
  if i%2==0:impact(a,.082,49)
# Industrial ambience, turbine and rotary drill
t=tt(10.48);freq=34+3*s(.7*t)+1.7*s(2.7*t)+28*ramp((t-7.2)/2.4);u=T*np.cumsum(freq)/fs
put(0,fade(t,.15,.19)*(.46+.54*ramp((t-6.4)/3.2))*(.033*s(2*u)+.017*s(5*u)+.052*noise(t,40,125)+.014*noise(t,620,1480)*(.6+.4*s(u))))
for i in range(27):
 a=9.47+.161*i-.0012*i*i
 if a<13:ring(a,264+i,.014,.047,.17,'steel')
for a,d,g in [(0,8.79,.012),(15.6,13,.013),(29,6,.012),(37,10,.029),(46.4,6,.016),(51.56,8,.006)]:
 for p in [-.85,.85]:
  t=tt(.8*d);w=fade(t,.68,.91)*g
  y=(noise(t,250,820)+noise(t,90,220)+.35*noise(t,980,5600))*(.8+.15*s(t*6+p)+.31*s(t*1.49+p))
  put(a,w*y,p)
for a,d,g in [(2.55,1.5,.067),(5.76,1.64,.062),(9.38,1.67,.088),(11.21,1.47,.069),(15.04,1.6,.065),(20.54,1.11,.058),(28.66,2,.05),(35.88,1.84,.129),(37.23,1.1,.083),(39.84,2.24,.096),(45.85,1.71,.061),(49.67,1.2,.076),(54.89,1.5,.043)]:pull(a,d,g,1 if a<28 else -1)
for a,g in [(.032,.176),(2.66,.183),(5.77,.132),(9.51,.16),(13.01,.235),(15.24,.088),(20.61,.103),(27.39,.134),(31.59,.12),(34.84,.164),(37.38,.193),(39.88,.245),(45.73,.159),(49.89,.161),(51.35,.114),(56.66,.115)]:impact(a,g)
for a,f,g,d in [(1.29,153,.043,1.3),(8.37,224,.039,.75),(13,92,.171,.56),(13.09,201,.079,.29),(13.44,567,.037,1.21),(31.48,129,.116,.46),(31.55,467,.055,.76),(34.75,340,.085,.38),(37.57,77,.066,2),(39.5,145,.103,.87)]:ring(a,f,g,d,.28,'steel')
for a,f,g,p in [(18.82,121,.117,-.6),(19.34,139,.15,-.4),(19.47,117,.086,-.23),(20.03,164,.106,-.37),(21.68,134,.107,.15),(22.39,118,.099,.38),(23.11,148,.071,.12),(24.53,108,.094,.2),(26.83,139,.036,-.5),(28.3,131,.054,-.55)]:
 ring(a,f*.71,g*.79,.27,p,'drum');ring(a+.057,f*.92,g*.25,.64,-p,'drum')
 t=tt(.68)
 y=noise(t,260,5000)*e(-t*77)*.54+noise(t,83,340)*e(-t*18)*.68
 for j in range(67):
  fr=rng.uniform(230,3140);y+=s(T*fr*t+rng.uniform(0,6.28))*e(-t*(rng.uniform(5,17)+fr*.004))*.067
 put(a,y*fade(t,.00026)*g*1.28,p)
 put(a+.093,y*fade(t,.00026)*g*.36,-p)
for a in [25.82,26.45,27.08]:
 for off in [0,.29]:
  t=tt(.12);put(a+off,noise(t,300,4500)*e(-t*97)*.114,-.27);ring(a+off,334,.063,.077,.2,'steel')
for a in [30.02,30.25,30.48,30.71,30.94,31.17,31.4,35.12,35.29,35.46,35.63,35.8,35.97,36.14,36.31]:
 ring(a,223,.038,.09,.4,'steel')
# Receding metal groan and lift motor
for a,d,f,g in [(12.97,1.64,222,.027),(29.69,1.91,192,.022),(34.81,2.1,102,.023),(37.23,3.28,120,.045)]:
 d*=.8;t=tt(d);p=T*np.cumsum(f*(1-.33*t/d+.028*s(15*t)+.005*s(78*t)))/fs
 put(a,g*(s(p)+.42*s(2.2*p)+.26*s(3.62*p))*fade(t,.36,d*.44),-.27)
# Small bubbles and irregular splashes
for a,d,g in [(9.03,.86,.018),(17.9,9.8,.009),(31.5,3.44,.009),(37.15,8.07,.022),(49.8,1.8,.012)]:
 for j in range(int(d*57)):
  at=rng.uniform(a,a+d);t=tt(.066);freq=rng.uniform(470,2850)
  y=(s(T*freq*(t+4*t*t))*e(-t*127)+noise(t,800,3700)*e(-t*84))*fade(t,.001)
  put(at,g*y*rng.uniform(.4,1)*(.68+.32*s(at*6)),rng.uniform(-.85,.85))
for a in [13,31.48,34.78,39.72]:
 t=tt(1.1); put(a,.083*(noise(t,77,273)+.53*noise(t,290,3900))*e(-t*8.11)*fade(t,.004),.35)
# Room reflections
for bus,l,g in [(fx,.8,.126),(music,2.4,.218)]:
 for c in range(2):
  t=tt(l);ir=rng.normal(size=len(t))*e(-6*t/l)*ramp(t/.021);ir=sg.sosfilt(sg.butter(2,4300,fs=fs,output='sos'),ir);ir/=np.linalg.norm(ir)
  bus[:,c]+=g*sg.fftconvolve(bus[:,c],ir)[:N]
extra,sr=sf.read('knocks.wav')
assert sr==fs
start=F(391/30)
blend=fade(tt(6.4),.36,.36)[:,None]
zone=fx[start:start+len(extra)]
zone[:]=zone*(1-blend)+extra*blend*1.18
v,r=sf.read('vo.wav');v=sg.resample_poly(v,2,1)
v=sg.sosfilt(sg.butter(2,76,fs=fs,btype='highpass',output='sos'),v)
v=np.tanh(v*.164/np.sqrt(np.mean(v*v)))
t=tt(48);env=sg.sosfiltfilt(sg.butter(2,3.5,fs=fs,output='sos'),v*v)
duck=ramp(env*74)
mix=v[:,None]+music*(.9-.39*duck[:,None])+fx*(.92-.38*duck[:,None])
sf.write('raw.wav',mix*fade(t,.015,.58)[:,None]*.79,fs,subtype='FLOAT')

