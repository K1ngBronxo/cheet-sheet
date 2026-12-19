"""Place spoken phrases on the picture clock. Leave breath handles around every phrase."""
from pathlib import Path
import json,numpy as np,subprocess,soundfile as sf
x,r=sf.read('take.wav',always_2d=True)
x=x.mean(axis=1)
marks=json.loads(Path('phrases.json').read_text())
target=json.loads(Path('film.json').read_text())['frames']/30
vo=np.zeros(round(target*r))
last=0
if not marks:raise ValueError('No phrases')
for a,b,c,v in marks:
 if not 0<=a<b<=len(x)/r or not .5<=v<=2:raise ValueError((a,b,c,v))
 i=max(0,round((a-.08)*r));j=min(len(x),round((b+.13)*r))
 data=x[i:j].astype('<f4')
 raw=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(r),'-ac','1','-i','pipe:0','-af',f'atempo={v}','-f','f32le','-'],input=data.tobytes())
 part=np.frombuffer(raw,'<f4').copy()
 st=round((c-(a-i/r)/v)*r)
 if st<0:part=part[-st:];st=0
 if not len(part) or st<last or st+len(part)>len(vo):raise ValueError(f'Check phrase spacing or length at {c} seconds')
 n=min(round(.013*r),len(part)//3)
 if n:part[:n]*=np.linspace(0,1,n);part[-n:]*=np.linspace(1,0,n)
 last=st+len(part);vo[st:last]=part
sf.write('vo.wav',vo,r,subtype='FLOAT')
