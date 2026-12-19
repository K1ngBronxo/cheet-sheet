"""A three-second lens, material and sound check. Replace the set for your story."""
import json
from pathlib import Path
exec(Path('studio.py').read_text())
cfg=json.load(open('film.json'))
box((0,.42,1.45),(2.1,.91,3.4),cab,r=.076)
box((0,.082,1.42),(1.67,.33,1.89),iron,r=.064)
box((0,.066,1.42),(1.61,.34,1.81),cab,r=.042)
for side in [-1,1]:
 for z in [.61,2.22]:
  cyl((side*.715,-.12,z),.037,.045,steel,rot=rx,edge=.005,N=6)
 for j in range(4):
  x=side*(1.12+j*.19)
  cyl((x,.52,1.4),.082,5,brass if j==1 else steel,edge=.004)
  for z in [.65,1.82]:cyl((x,.52,z),.105,.111,iron,edge=.009)
 for j in range(5):
  box((side*.556,-.12,.774+j*.031),(.256,.044,.018),black,r=.004)
for rad,y,m in [(.52,-.134,black),(.484,-.177,brass),(.454,-.194,iron),(.436,-.209,chalk)]:
 cyl((0,y,1.47),rad,.056,m,rot=rx,edge=.009,N=128)
for j in range(61):
 a=(j/60-.5)*4.68
 big=j%10==0
 h=.057 if big else .024
 box((.371*sin(a),-.241,1.47+.371*cos(a)),(.009 if big else .004,.006,h),black if j<49 else rust,rot=(0,a,0))
 if big:sign(str(j//10),(.284*sin(a),-.245,1.47+.284*cos(a)),.062,black)
sign('BAR',(0,-.25,1.325),.05,black)
ax=empty('Spindle',(0,-.265,1.47))
box((0,0,.126),(.015,.009,.466),rust,ax,.003)
cyl((0,-.014,0),.043,.046,black,ax,rx,.005)
cyl((0,-.044,0),.024,.02,brass,ax,rx,.004)
for t,a in [(0,-1.28),(.81,.57),(1.06,2.17),(1.13,1.87),(1.23,1.99),(1.58,1.91),(1.67,-.68),(1.82,-.41),(2.03,-.57),(3,-.56)]:
 move(ax,t,rot=(0,a,0))
cyl((0,-.14,.78),.086,.09,black,rot=rx,edge=.009)
cyl((0,-.196,.78),.059,.04,amber,rot=rx,edge=.017)
light('Spill',(-1.46,-1.16,2.18),(0,0,1.5),62,(1,.34,.094),.66)
light('Cold rim',(.94,-.35,2.42),(0,0,1.52),40,(.41,.69,1),.58)
light('Window',(.55,-1.95,1.21),(0,0,1.4),9,(1,.77,.42),.75)
light('Glow',(0,-.28,.79),None,1.4,(1,.39,.078),.072,'POINT')
save(cfg)
