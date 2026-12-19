"""Decode the entire export, flag suspects, and generate two visual review sheets."""
import numpy as np,cv2,subprocess,sys,json
from pathlib import Path
cv2.setNumThreads(2)
file=sys.argv[1] if sys.argv[1:] else 'export.mp4'
n=json.loads(Path('film.json').read_text())['frames'] if Path('film.json').exists() else 1440
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',file]))['streams']
video=next(s for s in info if s['codec_type']=='video')
audio=next(s for s in info if s['codec_type']=='audio')
assert video['avg_frame_rate']=='30/1' and int(video['nb_frames'])==n
assert (video['width'],video['height'])==(1280,640) and audio['channels']==2 and int(audio['sample_rate'])==48000
assert all(abs(float(q['duration'])-n/30)<.034 for q in (video,audio))
cap=cv2.VideoCapture(file)
imgs=[];levels=[];diff=[0.];prev=None
while True:
 ok,x=cap.read()
 if not ok:break
 y=cv2.resize(x,(288,144),interpolation=cv2.INTER_AREA)
 imgs.append(y);levels.append(float(y.mean()))
 if prev is not None:diff.append(float(cv2.absdiff(prev,y).mean()))
 prev=y
cap.release()
assert len(imgs)==n
def save(name,ids):
 sheet=[]
 for i in ids:
  a=imgs[i].copy()
  for c,w in [((0,0,0),3),((236,238,250),1)]:
   cv2.putText(a,str(i+1),(8,17),cv2.FONT_HERSHEY_SIMPLEX,.43,c,w,cv2.LINE_AA)
  sheet.append(a)
 cv2.imwrite(name+'.jpg',np.vstack([np.hstack(sheet[i:i+4]) for i in range(0,len(sheet),4)]))
save('sequence',np.round(np.linspace(0,n-1,28)).astype(int))
peaks=[]
for i in np.argsort(diff)[::-1]:
 if all(abs(i-j)>6 for j in peaks):peaks.append(int(i))
 if len(peaks)==6:break
save('motion',[min(n-1,max(0,i+j)) for i in peaks for j in [-2,-1,0,1]])
report={'frames':n,'seconds':n/30,'dark':[i+1 for i,x in enumerate(levels) if x<5],'near_frozen':[i+1 for i,x in enumerate(diff) if i and x<.13],'inspect_motion':[i+1 for i in peaks]}
print(report)
Path('review.json').write_text(json.dumps(report,indent=2))
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',file,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,text=True,check=True)
print(r.stderr.split('Summary:')[-1][-525:])
