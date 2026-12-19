import bpy as b, math, random, os, sys
from mathutils import Vector as V
from math import sin,cos,pi,exp,sqrt
from random import uniform as U,choice
random.seed(794)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene; D=b.data; R=S.render
R.engine='CYCLES'
S.cycles.samples=5;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.volume_bounces=0;S.cycles.sample_clamp_indirect=3;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=False
R.use_persistent_data=True;R.resolution_x=1280;R.resolution_y=640;R.resolution_percentage=100;R.fps=24;R.use_motion_blur=True;R.motion_blur_shutter=.48
R.image_settings.file_format='PNG';R.image_settings.compression=16
S.frame_start=1;S.frame_end=192;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=D.worlds.new('Night air');S.world.color=(.007,.014,.023)
def link(o,p,x):
 S.collection.objects.link(o);o.parent=p;o.location=x;return o
def empty(n,x,p=None):return link(D.objects.new(n,None),p,x)
def setup(m):
 m.use_nodes=True;ns=m.node_tree.nodes;return ns,ns.get('Principled BSDF'),m.node_tree.links.new
def mat(name,c,r=.52,metal=.0,tex=None,lum=0):
 m=D.materials.new(name);ns,pr,l=setup(m);a=pr.inputs
 a['Base Color'].default_value=(*c,1);a['Roughness'].default_value=r;a['Metallic'].default_value=metal
 if lum:
  a['Emission Color'].default_value=(*c,1);a['Emission Strength'].default_value=lum
 if tex:
  scale,detail,amp=tex
  uv=ns.new('ShaderNodeTexCoord');n=ns.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.67;l(uv.outputs['Object'],n.inputs[0])
  ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.26;ramp.color_ramp.elements[0].color=(*(v*.12 for v in c),1);ramp.color_ramp.elements[1].position=.71;ramp.color_ramp.elements[1].color=(*(v*1.42 for v in c),1);l(n.outputs[0],ramp.inputs[0]);l(ramp.outputs[0],a['Base Color'])
  rough=ns.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=r*.37;rough.inputs['To Max'].default_value=r*1.43;l(n.outputs[0],rough.inputs[0]);l(rough.outputs[0],a['Roughness'])
  bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.56;bump.inputs['Distance'].default_value=amp;l(n.outputs[0],bump.inputs['Height']);l(bump.outputs[0],a['Normal'])
 return m
def mesh(n,vs,fs,m,p=None,x=(0,0,0),smooth=True):
 d=D.meshes.new(n);d.from_pydata(vs,[],fs);d.update();d.materials.append(m)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(fs))
 return link(D.objects.new(n,d),p,x)
def bev(o,r):
 if r:
  mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=r;mod.segments=3;mod.harden_normals=True
 return o
def box(x,size,m,p=None,r=0,rot=(0,0,0)):
 a,h,z=[i/2 for i in size];vs=[(i*a,j*h,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]];o=mesh('Plate',vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,p,x,False);o.rotation_euler=rot;return bev(o,r)
def loft(n,levels,m,p=None,x=(0,0,0),N=56,mod=None,cap=True):
 vs=[];fs=[]
 for i,row in enumerate(levels):
  z,a,h,u,v=(*row,*([0]*(5-len(row))))
  for j in range(N):
   q=j*pi*2/N;k=len(vs);addr=mod(q,z) if mod else 0
   vs.append((u+(a+addr)*cos(q),v+(h+addr)*sin(q),z))
   if i:
    kk=i*N+(j+1)%N;fs.append((k-N,kk-N,kk,k))
 if cap:fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))])
 return mesh(n,vs,fs,m,p,x)
def cyl(x,r,h,m,p=None,rot=(0,0,0),edge=0,N=28):
 o=loft('Barrel',[(-h/2,r,r),(h/2,r,r)],m,p,x,N);o.rotation_euler=rot
 for f in o.data.polygons[-2:]:f.use_smooth=False
 return bev(o,edge)
def wire(pts,r,m,p=None,smooth=False):
 d=D.curves.new('Conduit','CURVE');d.dimensions='3D';d.resolution_u=8;d.bevel_depth=r;d.bevel_resolution=2;d.use_fill_caps=True
 s=d.splines.new('BEZIER' if smooth else 'POLY')
 if smooth:
  s.bezier_points.add(len(pts)-1)
  for v,k in zip(s.bezier_points,pts):v.co=k;v.handle_left_type='AUTO';v.handle_right_type='AUTO'
 else:
  s.points.add(len(pts)-1)
  for v,k in zip(s.points,pts):v.co=(*k,1)
 d.materials.append(m);return link(D.objects.new('Conduit',d),p,(0,0,0))
def light(n,x,targ,power,c,size,typ='AREA',p=None):
 d=D.lights.new(n,typ);d.color=c;d.energy=power;o=link(D.objects.new(n,d),p,x)
 if typ=='AREA':d.shape='DISK';d.size=size
 elif typ=='SPOT':d.spot_size=size;d.spot_blend=.67;d.shadow_soft_size=.035
 else:d.shadow_soft_size=size
 if targ:o.rotation_euler=(V(targ)-V(x)).to_track_quat('-Z','Y').to_euler()
 return o
T=pi/2;rx=(T,0,0);ry=(0,T,0)
def sign(txt,x,size,m,p=None,rot=rx):
 d=D.curves.new(txt,'FONT');d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.00035;d.space_character=1.09
 try:d.font=D.fonts.get('Arial Narrow Bold') or D.fonts.load('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf')
 except:pass
 d.materials.append(m);o=link(D.objects.new(txt,d),p,x);o.rotation_euler=rot;return o
steel=mat('Galvanised',(.27,.275,.25),.35,.82,(13,4,.003))
iron=mat('Iron oxide',(.085,.055,.038),.44,.68,(4,5,.012))
black=mat('Bakelite',(.018,.021,.024),.34,.17,(23,3,.0008))
gum=mat('Milled rubber',(.01,.012,.014),.62,0,(90,2,.0003))
brass=mat('Brass',(.49,.226,.065),.36,.78,(33,3,.0006))
paint=mat('Ochre lacquer',(.98,.39,.041),.33,.21,(18,4,.00026))
chalk=mat('Old ivory',(.86,.745,.48),.46,.14,(14,3,.00031))
cab=mat('Fusebox green',(.078,.136,.118),.44,.47,(6,4,.004))
rock=mat('Wet salt',(.24,.235,.22),.52,.09,(3.3,6,.146))
rust=mat('Oxide red',(.32,.034,.009),.32,.47,(7.4,6,.0046))
amber=mat('Caged tungsten',(1,.39,.078),.2,0,None,14)
bulb=mat('Core',(1,.77,.42),.2,0,None,30)
cyan=mat('Cold fluorescent',(.36,.77,1),.3,0,None,9)
red=mat('Live',(1,.025,.003),.3,0,None,7)
# The drift. Jagged hewn strata
for side in [-1,1,0]:
 vs=[];fs=[];A=202;B=48 if side else 65
 for j in range(A):
  for k in range(B):
   y=j*.136-3.4+U(-.055,.055);q=k*.107+U(-.04,.04)
   g=.11*sin(y*2+q*.9)+.076*sin(q*16+.58*y)+.17*cos(y*1.4)+.13*sin(q*4-y*.52)+U(-.045,.045)
   vs.append((side*(3+g),y,q-.34) if side else (q-3.46,y,4.05+g))
   if j*k:
    i=j*B+k;f=(i-B-1,i-1,i,i-B);fs.append(f if side<0 else tuple(reversed(f)))
 mesh('Halite',vs,fs,rock,smooth=False)
for i,y in enumerate([-.9,1.8,4.9,8.4,12.1,16.2,21]):
 for side in [-1,1]:
  x=side*2.42
  box((x,y,1.89),(.15,.22,4.38),iron,r=.008)
  for h in [.0-.123,.123]:box((x,y+h,1.9),(.28,.032,4.27),steel,r=.004)
  box((x,y,.23),(.41,.51,.86),iron,r=.013)
  box((x,y,2.6),(.3,.32,.16),iron)
  box((x*.845,y,3.24),(.11,.19,1.37),iron,rot=(0,-side*.83,0))
  for z in [.61,2.6,3.48]:
   for k in [-1,1]:cyl((x+.098*k,y-.165,z),.033,.048,brass,None,rx,N=6)
 box((0,y,3.66),(5.64,.2,.22),iron)
 for z in [3.54,3.78]:box((0,y,z),(5.71,.32,.042),steel)
 if i:
  side=1 if i%2 else -1;xx=side*2.16
  wire([(xx,y,3.6),(xx,y,2.58)],.018,black)
  cyl((xx,y,2.57),.161,.069,black)
  cyl((xx,y,2.45),.083,.192,bulb,edge=.022)
  cyl((xx,y,2.34),.11,.018,steel)
  for q in range(8):cyl((xx+.109*sin(q*pi/4),y+.109*cos(q*pi/4),2.45),.006,.23,iron,N=8)
  light('Pit light',(xx-.21*side,y-.055,2.35),None,66,(1,.363,.092),.16,'POINT')
for h in range(7):
 side=(-1)**h;z=1.2+h*.197;x=side*2.685
 cyl((x,9,z),.058+(h%3)*.038,24,[iron,cab,steel][h%3],None,rx)
 for y in [.26,3.4,6.8,10.2,13.6,17]:cyl((x,y,z),.084+(h%3)*.038,.09,steel,None,rx)
for j in range(21):
 x=choice([-1,1])*U(.6,2.27);r=U(.009,.025)
 pts=[]
 for y in [-.9,1.8,4.9,8.4,12.1,16.2,21]:
  if pts:pts.append((x+U(-.06,.06),(y+pts[-1][1])/2,3.49-U(.17,1.25)))
  pts.append((x,y,3.49))
 wire(pts,r,iron if j%4==0 else gum,None,True)
for y in (4.8,11.9,18.4):
 box((0,y,3.27),(1.55,.26,.12),iron)
 for i in [-1,1]:
  wire([(i*.62,y,3.54),(i*.62,y,3.29)],.009,black)
  cyl((0,y+.068*i,3.19),.025,1.43,cyan,None,ry)
 light('Skylight',(0,y,3.1),(0,y-1,0),115,(.285,.64,1),1.65)
for i in range(44):
 x=choice([-1,1])*U(1.95,2.82);y=U(1.7,22);box((x,y,.21),(.45,.74,U(.55,1.48)),choice([cab,iron,black]),r=.013,rot=(0,0,U(-.12,.12)))
box((0,23,2),(8,.4,5),rock)
# electrical installation to the electrician's left
panel=empty('Magnetic starter',(-.94,.335,1.44));panel.rotation_euler.z=.83
box((0,0,0),(.98,.36,1.43),cab,panel,.025)
for j in range(2):
 x=.237*(-1)**j
 box((x,-.184,.04),(.451,.035,1.29),iron,panel,.012)
 box((x,-.206,.038),(.427,.023,1.26),cab,panel,.012)
 box((x,-.225,.25),(.301,.04,.191),black,panel,.018)
 box((x,-.25,.25),(.269,.015,.154),chalk,panel,.012)
 for i in range(17):
  q=(i-8)*.112;box((x+.125*sin(q),-.262,.17+.125*cos(q)),(.003,.004,.022 if i%4==0 else .011),black,panel,rot=(0,q,0))
 wire([(x,-.267,.185),(x-.031,-.267,.294)],.003,rust,panel)
 sign('A' if j else 'V',(x+.017,-.264,.215),.037,black,panel)
 for a in [-1,1]:
  for h in [.181,.317]:cyl((x+a*.119,-.26,h),.005,.012,steel,panel,rx,N=8)
 for a in [-1,0,1]:
  box((x+a*.105,-.225,-.026),(.093,.016,.032),black,panel,.002)
  sign(['RUN','TRIP','ON'][a+1],(x+a*.105,-.236,-.026),.022,chalk,panel)
 for i in [-1,0,1]:
  cyl((x+i*.105,-.231,.048),.035,.031,brass,panel,rx)
  cyl((x+i*.105,-.253,.048),.027,.028,(red if i==0 else amber if i>0 else gum),panel,rx,.009)
 for i in range(7):box((x,-.223,-.31-i*.033),(.29,.019,.019),black,panel,.005)
 box((x,-.223,.51),(.327,.013,.088),black,panel,.004)
 sign('PUMP   /   03' if j else 'MAIN   /   01',(x,-.234,.51),.057,chalk,panel)
 for k in range(4):
  x0=x+k*.085-.14;wire([(x0,0,-.64),(x0,0,-1),(x0-.17,0,-1.31),(x0-.17,0,-1.67)],.03,steel,panel,True)
  cyl((x0,0,-.75),.043,.115,brass,panel,N=8)

# Electrician. Profiles are measured in metres above the pelvis
cloth=mat('Heavy washed canvas',(.23,.19,.108),.76,.02,(73,4,.0019))
web=mat('Webbing',(.062,.047,.032),.66,0,(100,3,.0013))
thread=mat('Thread',(.45,.31,.148),.63,0)
skin=mat('Figure in shadow',(.096,.044,.023),.54,0,(48,3,.00052))
person=empty('Electrician',(-.235,0,.94));upper=empty('Spine',(0,0,0),person)
def profile(levels,n=3):
 out=[]
 for i in range(len(levels)-1):
  for k in range(n):
   t=k/n
   def cat(a,b,c,d):return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d)))
   out.append([cat(*a) for a in zip(*[levels[max(0,min(len(levels)-1,i+z))] for z in [-1,0,1,2]])])
 return out+[levels[-1]]
def wrinkle(q,z):return (.006*sin(21*q+6*z+.85*sin(q*9+27*z))+.004*sin(q*9+15*z)+.003*sin(16*q-46*z))*min(1,max(0,(.55-z)*7))+.007*sin(65*z+5*cos(q*3)+sin(q*12))*exp(-((z-.135)/.165)**2)
prof=[(-.126,.18,.135),(-.077,.198,.158),(.021,.182,.127),(.084,.168,.121),(.159,.186,.146),(.265,.193,.15),(.369,.217,.148),(.443,.252,.144),(.484,.241,.115),(.509,.17,.105),(.536,.1,.082)]
loft('Waxed coverall',profile(prof,8),cloth,upper,N=132,mod=wrinkle)
for side in [-1,1]:
 arm=empty('Sleeve',(side*.225,0,.444),upper)
 profa=[(-.625,.056,.062),(-.57,.063,.066),(-.535,.077,.075),(-.434,.082,.084),(-.351,.074,.074),(-.31,.082,.085),(-.231,.084,.094),(-.104,.089,.098),(-.023,.084,.087),(.022,.069,.071),(.054,.024,.025)]
 loft('Gathered sleeves',profile(profa,6),cloth,arm,N=72,mod=lambda q,z:(.0038*sin(13*q+.81*sin(z*48))+.007*sin(91*z+3*sin(2*q)+sin(7*q))*(.25+exp(-((z+.34)/.15)**2)))*min(1,abs(.049-z)*13))
 for z,m,h in [(-.176,web,.067),(-.174,chalk,.032),(-.147,thread,.003),(-.207,thread,.003)]:
  loft('Safety tape',[(z-h/2,.095,.104),(z+h/2,.095,.104)],m,arm,mod=lambda q,z:.004*sin(q*7+z*13),cap=False)
 arm.rotation_euler=(.14 if side==1 else .97,-.115*side,.11)
 # Slightly arched shoulder straps with rib stitch
 for off,width,ma in [(0,.052,web),(-.02,.0015,thread),(.02,.0015,thread)]:
  vs=[];fs=[]
  for i,(z,a,h) in enumerate(profile(prof,8)):
   if z>.513:break
   for j in range(8):
    px=side*(.099+.047*sin((z+.04)*4.6)+off+(j/7-.5)*width);q=-math.acos(max(-.98,min(.98,px/a)))
    vs.append((px,h*sin(q)-.012-1.6*wrinkle(q,z)-(.003 if off else 0),z))
    if i*j:
     k=len(vs)-1;fs.append((k-9,k-8,k,k-1))
  base=vs[-8:]
  for h in range(1,16):
   u=h/15
   for j,(vx,vy,vz) in enumerate(base):
    vs.append((vx,vy*(1-2*u),vz+.027*sin(u*pi)))
    if j:
     k=len(vs)-1;fs.append((k-9,k-8,k,k-1))
  mesh('Harness',vs,fs,ma,upper)
 box((side*.14,-.13,.29),(.066,.024,.066),steel,upper,.005,rot=(0,.12*side,-.54*side))
 for j in [-1,1]:
  box((side*.14,-.143,.29+j*.012),(.045,.009,.016),web,upper,.003,rot=(0,.12*side,-.54*side))
for z in [.017,.058]:loft('Belt',[(z-.021,.192,.157),(z+.021,.192,.157)],web,upper)
box((.02,-.169,.08),(.147,.066,.19),black,upper,.019)
wire([(.033,-.19,.142),(.029,-.174,.34),(.092,-.148,.428),(.104,-.112,.498),(.073,-.071,.513)],.009,black,upper,True)
loft('Collar',profile([(.474,.145,.129),(.504,.147,.135),(.557,.137,.122),(.568,.129,.11),(.555,.106,.096)]),cloth,upper,mod=lambda q,z:.004*sin(7*q),cap=False)
for z in [.546,.559]:wire([(.138*cos(q*.063),.124*sin(q*.063),z+.003*sin(q*.314)) for q in range(101)],.0011,thread,upper)
head=empty('Look to the drift',(0,.008,.56),upper)
loft('Head',profile([(-.135,.087,.08,0,0),(-.023,.077,.079,0,.007),(.007,.076,.1,0,.023),(.064,.088,.106,0,.019),(.104,.095,.109,0,.009),(.203,.087,.091,0,0),(.258,.043,.065,0,0)]),skin,head)
hair=mat('Hair',(.016,.012,.009),.74,0,(187,4,.001))
loft('Nape',profile([(.014,.071,.07,0,-.014),(.032,.082,.083,0,-.016),(.085,.094,.099,0,-.009),(.131,.098,.11,0,0),(.178,.095,.1,0,0)]),hair,head,N=112,mod=lambda q,z:.0014*sin(66*q+z*24))
for sgn in [-1,1]:
 ear=empty('Ear protection',(sgn*.103,-.004,.075),head)
 box((0,0,0),(.049,.085,.108),gum,ear,.022);box((sgn*.023,0,0),(.046,.076,.097),iron,ear,.022)
 wire([(sgn*.051,-.022,-.015),(sgn*.047,-.035,.029),(sgn*.033,-.01,.082),(sgn*.021,0,.117)],.004,steel,ear,True)
 wire([(sgn*.099,.027,.07),(sgn*.078,.058,-.005),(sgn*.039,.077,-.018)],.006,web,head,True)
# Helmet with rolled brim, pressed ribs and lamp
loft('Enamel helmet',profile([(.109,.128,.148,0,.01),(.116,.14,.167,0,.018),(.123,.132,.165,0,.019),(.131,.12,.14,0,.006),(.153,.118,.134,0,.004),(.168,.119,.134,0,.004),(.202,.11,.123,0,.004),(.239,.089,.104,0,.002),(.265,.046,.068,0,0),(.272,.006,.028,0,0)]),paint,head,N=100)
loft('Lamp strap',[(.132,.121,.141),(.159,.122,.141)],black,head,cap=False)
for a in [-.053,0,.053]:
 wire([(a,.119*sin(q),.169+(.098 if a else .105)*cos(q)) for q in [i*.062 for i in range(-21,22)]],.004 if a else .007,paint,head)
for i in [-1,1]:
 box((i*.072,-.111,.18),(.048,.008,.019),chalk,head,.002,rot=(.29,0,.69*i))
box((0,-.14,.146),(.058,.012,.044),iron,head,.004)
box((0,-.148,.146),(.054,.005,.027),chalk,head,.002)
sign('17',(.011,-.155,.146),.027,black,head)
wire([(0,-.146,.15),(0,-.154,.115),(.011,-.125,.069),(.018,-.107,.012),(.002,-.094,-.07)],.007,gum,head,True)
for y,h,r,m in [(.145,.05,.043,gum),(.173,.016,.046,steel),(.185,.016,.041,black),(.195,.008,.035,bulb)]:cyl((0,y,.166),r,h,m,head,rx,.002,44)
beam=light('Helmet beam',(0,.203,.165),(0,4,-.25),26,(1,.81,.55),.57,'SPOT',head)
# drums
def drum(i,m):
 o=empty('Fuel drum %02d'%i,(0,0,0));p=empty('Rolling shell',(0,0,0),o)
 cyl((0,0,0),.286,.87,m,p,edge=.012,N=80)
 for z in [-.431,-.151,.151,.431]:
  cyl((0,0,z),.299,.021,iron if abs(z)>.4 else m,p,edge=.006,N=80)
  cyl((0,0,z),.2995,.004,steel,p,N=80)
 for z in [-.442,.442]:
  cyl((0,0,z),.266,.008,m,p,edge=.003,N=64)
  for a in [1,-1]:
   cyl((a*.177,.0,z*1.019),.043 if a==1 else .028,.018,steel,p,edge=.003)
   cyl((a*.177,.0,z*1.05),.029 if a==1 else .019,.013,iron,p,N=6)
 for z in [-.237,.237]:
  for dz in [-.043,.043]:cyl((0,0,z+dz),.2866,.008,chalk,p,N=80)
  cyl((0,0,z),.287,.06,chalk,p,N=80)
 for k in range(3):
  g=empty('Stencilled identification',(0,0,0),p);g.rotation_euler.z=k*pi*2/3
  sign("FUEL",(0,-.289,0),.109,chalk,g,(T,-T,0))
  sign('OIL  /  0'+str(4+i),(-.048,-.285,0),.027,chalk,g,(T,-T,-.17))
 return o,p
drums=[drum(i,m) for i,m in enumerate([rust,cab,iron,rust,paint])]
# Flood surface with interacting wave trains
wat=mat('Black water',(.005,.014,.023),.171,.38,(6.8,4,.016))
bs=wat.node_tree.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.335;bs.inputs['Coat Weight'].default_value=.35;bs.inputs['Coat Roughness'].default_value=.096
vs=[];fs=[];L=119
for j in range(414):
 for i in range(L):
  x=(i-L*.5)*.057;y=j*.049-2
  vs.append((x,y,.394+.008*sin(21*x+6*y)*cos(17*y-4*x)+.009*sin(8*x-15*y)+.011*cos(7*y+3*x)))
  if i*j:
   k=len(vs)-1;fs.append((k-L-1,k-L,k,k-1))
lake=mesh('Floodfront',vs,fs,wat)
sub=lake.modifiers.new('Wave smoothing','SUBSURF');sub.levels=1;sub.render_levels=1
# Elliptical pressure ripples from the two drifting shells.
import numpy as np
lake.shape_key_add(name='Flat waves')
xyz=np.array(vs);xx,yy=xyz[:,0],xyz[:,1]
for j in range(27):
 tt=2.25+j*.25;warp=np.zeros_like(xx)
 for i in [0,1]:
  u=xx-(.27+.094*cos(1.4*tt)+(2*i-1)*(.461+.122*abs(sin((tt-4.96)*2.82+.39*sin((tt-4.96)*3.33)))))+.041*sin(2.01*tt)
  v=yy-(6.95-.1*tt+i*.17)
  dist=np.sqrt((np.maximum(0,abs(u)-.186))**2+(v-.09*u)**2)
  warp+=.026*np.cos(29*(dist-.251)-tt*4.41)*np.exp(-((dist-.353)/.28)**2)
  warp+=.035*np.exp(-((dist-.245)/.103)**2)
 warp+=.008*np.cos(17*xx-21*yy+4*tt)*np.sin(9*yy+3.4*tt)
 k=lake.shape_key_add(name='Wake %02d'%j);q=xyz.copy();q[:,2]+=warp;k.data.foreach_set('co',q.astype('f').ravel())
 for h in [-1,0,1]:
  k.value=float(not h);k.keyframe_insert('value',frame=1+round(tt*24)+h*6)
# Depth haze
mist=D.materials.new('Salt in air');nodes,pr,l=setup(mist);nodes.remove(pr);v=nodes.new('ShaderNodeVolumeScatter');v.inputs[1].default_value=.028;v.inputs['Anisotropy'].default_value=.29;l(v.outputs[0],nodes.get('Material Output').inputs['Volume'])
box((0,14.55,2),(7.8,17.7,5.2),mist)
light('Spill',(-1.65,-.11,2.27),(-.2,0,1.42),53,(1,.343,.094),.63)
light('Edge',(.64,1.48,2.38),(-.31,0,1.4),52,(.41,.69,1),.66)
light('Rim',(-1.07,1.52,1.92),(-.33,0,1.44),28,(1,.342,.095),.32)
light('Panel',(.32,-1.32,1.78),(-.55,.11,1.45),6,(.48,.68,1),.8)
light('Break in roof',(-1.53,7,3.13),(.21,3.22,0),545,(.235,.56,1),1.08,'SPOT')
light('Drum light',(-1.44,1.66,1.74),(.02,3.6,.44),38,(1,.386,.105),.9)
light('Shaft glow',(0,19,2),None,750,(.195,.58,1),1.1,'POINT')

cam=link(D.objects.new('Tracking camera',D.cameras.new('Cinema lens')),None,(0,0,0));S.camera=cam;cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=8;cam.data.clip_start=.023
def sm(a,b,t):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def key(o,path):o.keyframe_insert(data_path=path,frame=f)
def anim(o,loc=None,rot=None):
 if loc is not None:o.location=loc;key(o,'location')
 if rot is not None:o.rotation_euler=rot;key(o,'rotation_euler')
for f in range(0,195,2):
 t=(f-1)/24
 turn=sm(2.39,3.65,t);breath=.005*sin(2.9*t)
 anim(upper,(0,0,breath),(.072-.09*turn,.032-.063*turn,.65-.5*sm(2.72,4.26,t)))
 anim(head,(0,.017,.56),(-.115+.22*sm(2.38,2.81,t)-.336*sm(2.93,3.95,t),-.039+.117*sm(2.14,2.87,t)-.062*turn,.217-1.08*turn+.32*sm(3.47,4.66,t)+.046*sin(t*2)))
 anim(lake,(.041*sin(2.01*t),-.415*t,-.04+.013*t))
 for i,(o,p) in enumerate(drums):
  if i<2:
   a=abs(sin((t-4.96)*2.82+.39*sin((t-4.96)*3.33)));x=(2*i-1)*(.461+.122*a)+.27+.094*cos(1.4*t)
   y=6.95-.515*t+i*.17;z=.421+.012*t+.024*cos(3.4*t+2*i)
  else:
   x=[0,0,-.96,.99,-.05][i]+.21*sin(t+i);y=7.5+i*1.03-.53*t;z=.416+.012*t+.026*sin(4*t+i)
  anim(o,(x,y,z),(.05*sin(t*2+i),T+.07*sin(t*2.49+i),-.092+.116*i+.056*sin(t*1.96+i)+(.085 if i==1 else -.079)*sm(5.45,6.83,t)))
  anim(p,None,(0,0,-t*(.695-.047*i)+.077*sin(2.8*t+i)+.07+i*.651))
 # One eased dolly, from helmet to surface
 travel=sm(2.01,6.02,t);pan=sm(3.15,5.2,t);sink=sm(3.09,6.02,t)
 pos=V((.56-.282*sm(-.96,3.57,t)+.492*travel+.012*sin(t*1.7),-1.43+.051*t+2.05*travel,1.682+.013*t-1.012*sink+.007*sin(2.8*t)))
 target=V((-.332+.031*t+.435*sm(2.95,4.89,t),.016+pan*(6.33-.517*t),1.55+.017*turn-.974*sm(3.18,5.56,t)))
 cam.location=pos;cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler();cam.rotation_euler.rotate_axis('Z',.016*sin(t*.89+.6));key(cam,'location');key(cam,'rotation_euler')
 cam.data.lens=55-24*sm(1.65,4.5,t)+11*sm(5.15,8.45,t);key(cam.data,'lens')
 cam.data.dof.focus_distance=(target-pos).length-.12+.074*pan;key(cam.data.dof,'focus_distance')
 cam.data.dof.aperture_fstop=3.9+2.45*pan;key(cam.data.dof,'aperture_fstop')
R.filepath='//frames/'
S.frame_set(1)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('The-Knock.blend'))

