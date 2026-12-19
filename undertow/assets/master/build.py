from pathlib import Path
exec(Path('base.py').read_text())
# Extended mine. Keep frames 392–583 on the original performance clock.
def k(o,name,f):o.keyframe_insert(data_path=name,frame=f)
def fade(a,b,t):return sm(a,b,t)
def collection():return set(S.objects)
def added(old):return [o for o in S.objects if o not in old]
def show(objs,a,z):
 for o in objs:
  if o.type in ('EMPTY','CAMERA'):continue
  for fr,x in [(a-1,True),(a,False),(z,False),(z+1,True)]:
   o.hide_render=x;k(o,'hide_render',fr)
def area(n,x,to,energy,col,d):return light(n,x,to,energy,col,d)
def girder(a,c,r,m,p=None):
 u,w=V(a),V(c);o=box((u+w)*.5,(r,r,(w-u).length),m,p,r*.085);o.rotation_euler=(w-u).to_track_quat('Z','Y').to_euler();return o
def cylbar(a,c,r,m,p=None,N=14):
 u,w=V(a),V(c);o=cyl((u+w)*.5,r,(w-u).length,m,p,N=N);o.rotation_euler=(w-u).to_track_quat('Z','Y').to_euler();return o
def legs(root):
 for i in [-1,1]:
  g=empty('Leg',(i*.109,-.042*i,-.08),root)
  g.rotation_euler.y=-i*.068
  loft('Canvas trousers',profile([(-.78,.075,.082),(-.63,.084,.08),(-.53,.095,.103),(-.444,.081,.088),(-.395,.093,.106),(-.334,.094,.112),(-.18,.101,.108),(-.07,.105,.13),(.01,.1,.12)]),cloth,g,N=28,mod=lambda a,h:.003*sin(7*a+h*6)+.003*sin(h*93+3*sin(a*4)))
  cyl((0,0,-.696),.105,.32,gum,g,edge=.022)
  cyl((0,0,-.55),.108,.033,web,g,edge=.004)
  box((0,.048,-.79),(.198,.332,.165),gum,g,.068)
  box((0,.048,-.849),(.205,.337,.047),black,g,.017)
  box((i*.09,0,-.21),(.052,.144,.169),web,g,.022)
legs(person)
for o in list(S.objects):
 if o.parent==upper and o.type=='EMPTY' and o.name.startswith('Sleeve'):
  box((0,.012,-.665),(.112,.111,.159),web,o,.042)
  box((-.035,.061,-.652),(.057,.057,.104),web,o,.024,rot=(.51,0,0))
box((0,19.2,.447),(6.15,12.4,.035),wat)
# practical bulbs, their reflections, and the three warning flashes
warm=mat('Signal red enamel',(.62,.024,.006),.34,.39,(11,3,.002))
for lamp in [o for o in list(S.objects) if o.type=='LIGHT']:
 power=lamp.data.energy
 for a in [25.81,26.44,27.07]:
  for dt,factor in [(-.06,1),(.04,.125),(.19,.125),(.29,1)]:
   lamp.data.energy=power*factor;k(lamp.data,'energy',1+round((a+dt)*24))
for m in [bulb,cyan,amber]:
 node=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];initial=node.default_value
 for a in [25.81,26.44,27.07]:
  for dt,factor in [(-.06,1),(.04,.025),(.19,.025),(.29,1)]:
   node.default_value=initial*factor;k(node,'default_value',1+round((a+dt)*24))
# Keep the drums drifting under the camera. Carry the wake toward the viewer.
for f in range(198,451,2):
 t=(f-1)/24;u=t-8
 anim(lake,(.041*sin(2.01*t),-.415*t,.064+.045*sm(0,3,u)))
 for i,(o,p) in enumerate(drums):
  if i<2:
   a=abs(sin((t-4.96)*2.82+.39*sin((t-4.96)*3.33)));x=(2*i-1)*(.461+.122*a)+.27+.094*cos(1.4*t)
   y=6.95-.515*t+i*.17;z=.517+.04*sm(0,3,u)+.024*cos(3.4*t+2*i)
  else:
   x=[0,0,-.96,.99,-.05][i]+.21*sin(t+i);y=7.5+i*1.03-.53*t;z=.512+.04*sm(0,3,u)+.026*sin(4*t+i)
  anim(o,(x,y,z),(.05*sin(t*2+i),T+.07*sin(t*2.49+i),-.092+.116*i+.056*sin(t*1.96+i)+(.085 if i==1 else -.079)))
  anim(p,None,(0,0,-t*(.695-.047*i)+.077*sin(2.8*t+i)+.07+i*.651))
# Headframe and shaft
endwall=collection()
for side in [-1,1]:
 for y in [11.5,16.2]:
  x=2.34*side
  box((x,y,24.4),(.27,.27,50),iron)
  for u in [-.14,.14]:box((x+u,y,24.4),(.029,.39,50),steel)
 box((side*2.69,14.9,26.75),(.32,9.2,47.2),rock)
 for y in [14.3,15.58,16.71]:cyl((side*2.07,y,25),.05,50,steel,N=12)
for j in range(15):
 z=3.65+3.2*j
 box((0,17.44,z),(4.99,.24,.21),iron)
 for side in [-1,1]:
  x=2.29*side
  box((x,14.5,z),(.2,6.4,.15),steel)
  girder((x,11.52,z),(x,16.18,z+3.2),.124,iron)
  girder((x,17.44,z),(-x,17.44,z+3.2),.114,iron)
  cyl((side*1.83,16.82,z+.21),.083,.55,cyan,edge=.025)
 if j%2==0:light('Shaft lamp',(0,16.75,z+.55),None,95,(.38,.69,1),.33,'POINT')
box((0,17.85,25),(6,.42,50),rock)
for x in [-2,2]:
 for z in [.94,1.29]:
  cylbar((x,10.74,z),(x,14.5,z),.04,paint)
 for y in [10.74,11.7,12.7,13.65]:cyl((x,y,.74),.045,1.24,paint)
box((0,14.16,.204),(4.42,9.52,.29),iron)
for i in range(17):box((0,9.6+i*.29,.36),(4.38,.255,.03),steel)
for side in [-1,1]:
 box((side*2.14,13.86,2.89),(.55,.13,.54),paint,r=.018)
 sign('13',(side*2.14,13.786,2.89),.42,black)
 cyl((side*2.08,13.71,2.39),.112,.22,red,edge=.04)
 light('Electric red',(side*1.94,13.56,2.34),None,13,(1,.039,.011),.14,'POINT')
light('Behind the crew',(1.1,14.42,3.15),(-.6,11.16,.5),163,(1,.51,.178),1.64)
light('Cold shaft',(-1.68,10.12,3.56),(.4,13.21,1.12),82,(.38,.62,1),1.6)
light('Cool glint',(-1.64,13.78,1.88),(.34,12.91,.36),44,(.28,.6,1),.71)
cage=empty('Personnel cage',(0,15.66,0))
for z in [0,2.65]:
 box((0,0,z),(3.72,2.61,.15),iron,cage,.035)
 box((0,-1.317,z),(3.72,.05,.125),paint,cage)
 for x in range(16):box((-1.72+x*.226,-1.346,z),(.107,.012,.125),black,cage,rot=(0,.52,0))
for i in [-1,1]:
 for j in [-1,1]:box((1.765*i,1.2*j,1.35),(.105,.126,2.63),paint,cage,.012)
 for y in [-.97+k*.214 for k in range(10)]:cyl((1.77*i,y,1.35),.022,2.6,iron,cage,N=10)
 girder((1.77*i,-1.15,.1),(1.77*i,1.14,2.5),.081,steel,cage)
 girder((1.71*i,1.13,.09),(-1.71*i,1.13,2.55),.093,paint,cage)
 girder((1.56*i,0,2.7),(0,0,3.45),.15,iron,cage)
 cyl((.35*i,0,23.8),.052,41,black,cage)
for j in range(25):cyl((-1.72+j*.142,1.23,1.31),.018,2.61,steel,cage,N=10)
cyl((0,-.82,2.45),.051,2.68,bulb,cage,ry)
box((0,-1.34,2.3),(1.54,.07,.32),black,cage,.015)
sign('J E F F E R S O N',(0,-1.38,2.3),.197,chalk,cage)
light('Cage light',(0,-.47,2.31),(0,-.47,0),87,(1,.65,.33),1.33,p=cage)
for f in range(0,546,2):
 t=(f-1+391)/24
 h=.436+9.7*(1-sm(29.26,31.59,t))+43*sm(34.37,37.69,t)
 anim(cage,(.013*sin(t*5),15.66,h))
# Link the approved model geometry for the rescue party
family=list(person.children_recursive)
crew=[]
for j in range(9):
 root=empty('Day shift %02d'%(j+1),(0,0,0));repl={person:root}
 for o in family:
  if o.type=='LIGHT':continue
  u=o.copy();u.animation_data_clear();S.collection.objects.link(u);repl[o]=u
  if u.name.startswith('Enamel helmet') and j%3==1:
   u.material_slots[0].link='OBJECT';u.material_slots[0].material=chalk
 for o,u in repl.items():
  if o!=person:u.parent=repl[o.parent]
 for m in repl.values():
  if m.name.startswith('Sleeve'):m.rotation_euler.x=U(.08,.24)
 scl=U(.917,1.028);root.scale=(scl,)*3
 row,col=divmod(j,3);x=(col-1)*1.087+U(-.175,.175);y=13.59-row*.82+U(-.085,.085)
 yaw=U(-.74,.74);turn=U(-.54,.54)
 for f in range(170,546,3):
  t=(f-1+391)/24;v=sm(31.64+row*.38+turn*.38,33.92+row*.22+turn*.14,t);lift=43*sm(34.37,37.69,t)
  step=sin(12.11*t+j)*v*(1-v)*4
  anim(root,(x*(1-.09*v)+.032*step,y+(16.39-row*.742-y)*v,.38+.94*scl+.133*v+.031*abs(step)+lift),(0,.024*step,yaw*(1-v)+.025*step))
  anim(repl[upper],(0,0,.007*sin(j+t*2)),(.048+.066*abs(step),.032*sin(t+j),.127*sin(1.2*t+j)))
  anim(repl[head],(0,.02,.56),(.16*(1-v)+.084*sin(t*1.8+j),.081*cos(t+j),turn+.21*sin(j+t)))
  for ob in root.children:
   if ob.name.startswith('Leg'):anim(ob,None,((.48 if ob.location.x>0 else -.48)*step,ob.rotation_euler.y,0))
 crew.append(root)
# Slight mist occludes the distant party during the close-up.
extra=set(added(endwall))
show(extra,315,920)
show([o for o in S.objects if o not in extra and o!=cam],310,860)

def spline(keys,t):
 idx=next((i for i,x in enumerate(keys[1:]) if x[0]>=t),len(keys)-2);a,c=keys[idx:idx+2];dt=c[0]-a[0];q=max(0,min(1,(t-a[0])/dt))
 def slope(i,j):
  A,B,C=keys[max(i-1,0)],keys[i],keys[min(len(keys)-1,i+1)]
  if i==0 or i+1==len(keys):return (C[j]-A[j])/(C[0]-A[0])
  d=(B[j]-A[j])/(B[0]-A[0]);e=(C[j]-B[j])/(C[0]-B[0])
  return 2*d*e/(d+e) if d*e>0 else 0
 return [a[j]+(c[j]-a[j])*q*q*(3-2*q)+dt*q*(1-q)*((1-q)*slope(idx,j)-q*slope(idx+1,j)) for j in range(1,len(a))]
def cameraAt(t,keys):
 x,y,z,X,Y,Z,lens,roll,stop=spline(keys,t)
 pos=V((x,y,z));aim=V((X,Y,Z));r=(aim-pos).to_track_quat('-Z','Y').to_euler();r.rotate_axis('Z',roll*.01745)
 cam.location=pos;cam.rotation_euler=r;k(cam,'location',F);k(cam,'rotation_euler',F)
 cam.data.lens=lens;cam.data.dof.aperture_fstop=stop;cam.data.dof.focus_distance=(aim-pos).length-.046
 k(cam.data,'lens',F);k(cam.data.dof,'focus_distance',F);k(cam.data.dof,'aperture_fstop',F)
# The physical lens passes the red drum, glides down the gallery and tracks the hoist.
above=[
 [24.24,.78,1.03,.77,.343,2.36,.576,41.8,.7,6.35],
 [24.54,.795,1.052,.787,.36,2.245,.588,41.9,.68,6.35],
 [25.16,.84,1.32,1.111,.65,2.72,.591,36,.05,5.8],
 [26.02,.8,2.32,1.69,.39,5.7,1.14,29,-1.5,4.6],
 [27.54,.56,4.77,1.965,-.22,10,1.85,28,-1.8,4.8],
 [29.24,-.324,7.64,1.54,.12,12.89,1.91,32,-.4,4.8],
 [30.94,-.946,9.08,1.25,.18,13.6,2.23,34,.6,4.3],
 [31.79,-.81,9.31,1.17,.16,13.49,1.684,36,1.2,4.3],
 [33.25,.06,10.02,.872,0,13.74,.659,33,.06,4],
 [34.27,.841,10.76,1.24,.06,14.89,1.46,34,-1,4.5],
 [34.73,.928,11.04,2.24,.09,15.11,3.43,32,-.83,4.8],
 [35.35,.627,11.25,10.6,.05,15.52,10.91,30,-.5,6],
 [36.07,.24,11.32,24.3,.01,15.74,23.61,31,0,6.4],
 [36.57,-.2,11.21,37.7,0,15.65,35.9,30,.61,6.8],
 [36.94,-1.06,10.74,47.2,0,15.6,41.61,27,1.2,7],
 [37.44,-5,9.4,55.85,0,11.9,46.4,28,2,8],
 [38.2,-11.51,7.38,58.22,.0,1.24,52.5,33,2.3,8],
 [39.56,-15.68,2.26,59.24,.1,-4,52.39,40,2.1,8]]
def set_cam(keys,lo,hi):
 global F
 for F in range(lo,hi+1):cameraAt((F-1)/24,keys)
set_cam(above,589,946)
if Path('surface.py').exists():exec(Path('surface.py').read_text())
S.frame_set(1);R.filepath='//frames/';S.frame_end=1440
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Undertow.blend'),compress=True)

