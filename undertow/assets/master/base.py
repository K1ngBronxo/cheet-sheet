from pathlib import Path
src=Path('mine.py').read_text().split("R.filepath=")[0]
src=src.replace('S.frame_end=192','S.frame_end=1440').replace('for f in range(0,195,2):','for f in range(-2,197,2):').replace("frame=f)","frame=f+391)").replace("frame=1+round(tt*24)","frame=392+round(tt*24)")
src=src.replace('for side in [-1,1,0]:','for side in [-1,1,0]:').replace('vs=[];fs=[];A=202;', 'vs=[];fs=[];A=110 if side==0 else 202;')
src=src.replace('if i:\n  side=1 if i%2', 'if i:\n  side=1 if i%2')
src=src.replace(" box((0,y,3.66)"," if y>=12:continue\n box((0,y,3.66)").replace('for y in [-.9,1.8,4.9,8.4,12.1,16.2,21]:','for y in [-.9,1.8,4.9,8.4]:').replace('for y in (4.8,11.9,18.4):','for y in (4.8,):')
src=src.replace('(.0,14.55,2)','(0,14.55,2)')
src=src.replace('(.04,.134', '(.04,.134').replace('for j in range(414):','for j in range(526):')
src=src.replace('for j in range(526):','for j in range(421):').replace('y=j*.049-2','y=j*.061-2')
src=src.replace('(.4','.4' if False else '(.4')
src=src.replace("for f in range(-2,197,2):","for f in range(-2,197,2):")
# Keep the same water geometry in the test. Extend at the back of the tunnel with a second sheet.
src=src.replace('for j in range(421):','for j in range(414):').replace('y=j*.061-2','y=j*.049-2')
exec(compile(src,'mine.py','exec'))
