# Water datum and a single camera route. The mine is vertically compressed.
Z=52.0;CY=-3.78
surf0=collection()
random.seed(7774)
def animate_at(obj,t,loc=None,rot=None,scale=None):
 f=t*24+1
 for prop,v in [('location',loc),('rotation_euler',rot),('scale',scale)]:
  if v is not None:setattr(obj,prop,v);k(obj,prop,f)
def switch(lst,on1,off1,on2,off2=1450):
 for o in lst:
  if o.type in ['CAMERA','EMPTY']:continue
  for fr,vv in [(1,on1>1),(on1,False),(off1,False),(off1+1,True),(on2-1,True),(on2,False),(off2,False)]:
   o.hide_render=vv;k(o,'hide_render',fr)
navy=mat('Marine blue',(.022,.052,.079),.37,.45,(4.4,4,.007))
ivory=mat('Chalk paint',(.64,.59,.44),.51,.06,(4,4,.007))
ochre=mat('Safety orange',(.79,.219,.036),.4,.32,(4.3,5,.002))
clay=mat('Sandstone',(.291,.137,.066),.69,.03,(3.9,5,.055))
shale=mat('Shale',(.067,.073,.077),.61,.15,(4.7,5,.048))
coal=mat('Anthracite',(.035,.033,.038),.45,.41,(7,4,.03))
salt=mat('Rock salt',(.335,.296,.251),.46,.09,(3.2,5,.041))
# Geological face built as bands of marbled stone. The drill string runs in a recessed groove.
section=collection()
def fault(x,z):return z+(.2*sin(x*.58+z*.13)+.084*sin(x*1.26-z*.12)+.017*cos(5.4*x+z*.11)+.021*x)
vs=[];fs=[];ids=[]
z=4.18
while z<Z-1.12:
 top=min(Z-1.12,z+U(.049,.65))
 layer=choice([4,4,4,3,4,1,4] if z<16 else [1,0,0,2,0,1,2] if z>35 else [1,3,1,2,1,1,2])
 for i in range(165):
  x=-21+i*42/164
  for j,hh in enumerate([z,top]):
   v=fault(x,hh);h=hh+(v-hh)*min(1,(Z-1.12-hh)*1.44,(hh-4.18)*1.9)
   y=-3.465+.106*cos(x*2+h*2)+.026*sin(9*x+h)+.43*exp(-x*x*3.5)+U(-.047,.047)
   vs.append((x,y,h))
   if j and i:
    ii=len(vs)-1;fs.append((ii-3,ii-1,ii,ii-2));ids.append(layer)
 z=top
geology=mesh('Folded strata',vs,fs,clay,smooth=False)
for m in [shale,coal,rock,salt]:geology.data.materials.append(m)
for face,i in zip(geology.data.polygons,ids):face.material_index=i
box((0,-2.68,27.58),(42,.3,46.85),shale)
aquifer=mat('Water cross section',(.019,.108,.117),.214,.32,(1.5,6,.01))
box((0,-3.11,Z-.639),(44,1.14,1.19),aquifer,r=.024)
for x in [-.344,.344]:cyl((x,-3.657,28.27),.02,47.47,brass,N=10)
cyl((0,CY,30.2),.144,46.31,steel,N=52)
for i in range(18):
 zz=7.96+i*2.55
 cyl((0,CY,zz),.186,.28,iron,edge=.018,N=42)
 cyl((0,CY,zz-.1),.188,.038,paint,N=42)
for i in range(14):
 z=7.37+i*3.19
 box((.55,CY,z),(.212,.046,.023),chalk)
 for j in range(1,5):box((.519,CY,z+.638*j),(.113,.03,.012),brass)
# Industrial tri-cone bit and carbide inserts
drill=empty('P20   drilling assembly',(0,CY,6.12))
for h,r,H,m in [(.78,.256,.71,steel),(1.127,.239,.094,iron),(1.22,.195,.22,brass),(.66,.268,.061,iron),(.36,.32,.24,ochre),(.238,.343,.088,steel),(.214,.344,.041,black)]:
 cyl((0,0,h),r,H,m,drill,edge=.008,N=64)
for j in range(3):
 g=empty('Roller cone',(0,0,0),drill);g.rotation_euler.z=j*2*pi/3
 box((.249,0,.081),(.169,.338,.373),ochre,g,.043,(0,-.214,0))
 cyl((.34,0,.06),.079,.036,steel,g,ry,.006)
 cyl((.36,0,.06),.05,.018,iron,g,ry,N=6)
 cone=empty('Cutting head',(.198,0,-.133),g);cone.rotation_euler.y=.77
 loft('Hardened steel',[(-.224,.079,.079),(-.14,.124,.124),(.015,.169,.169),(.101,.155,.155)],iron,cone)
 for h,r,n in [(-.178,.108,9),(-.103,.134,11),(-.022,.155,13),(.055,.165,16)]:
  for i in range(n):
   q=i*2*pi/n+h*12.5
   box((r*cos(q),r*sin(q),h),(.075,.039,.042),steel,cone,.006,(.18,-.19,q))
 for a in [.24,.37]:
  cyl((.305,.097,a),.03,.036,iron,g,ry,N=6)
for f in range(180,386):
 t=(f-1)/24;stop=min(t,12.96);r=max(0,t-12.96)
 animate_at(drill,t,(0,CY,6.119+.15*sm(12.96,11.9,t)+.02*sin(r*66)*exp(-12*r)),(0,0,(stop-10)*4.2+.095*sin(r*39)*exp(-10*r)))
for j in range(75):
 x=U(-.49,.49);d=U(.011,.044)
 o=box((0,0,0),(d,d*U(.6,1.47),d*.7),choice([salt,shale,coal,iron]),r=0)
 t0=U(12.78,13.16);y=U(-4.04,-3.53);z=U(5.755,5.99)
 for n in range(10):
  a=n*.085
  animate_at(o,t0+a,(x*(.55+a*1.63),y-.21*a,z+a*.6-a*a*4.6),(j+a*11,j-a*7,5*a),(.001,)*3 if n in (0,9) else (1,)*3)
for z in [47,36,25,14]:
 area('Core work light',(-2.94,-5.92,z+.78),(.3,CY,z-1.5),245,(1,.446,.17),3.3)
 area('Line reflection',(1.29,-5.31,z-4.38),(.05,CY,z-4.4),96,(.246,.529,1),2.1)
area('Bit key',(-1.1,-5.05,7.1),(0,CY,5.8),65,(1,.495,.157),1.2)
area('Bit rim',(.903,-3.93,5.75),(0,CY,6.11),32,(.33,.621,1),.65)
show(added(section),1,384)
# Lake reconstruction. Detailed derrick, catwalks, rigging, light clusters.
top0=collection()
rig=empty('Wilson No. 1',(0,CY,Z))
def rail(a,c,p,h=.37):
 A=V(a);C=V(c);n=math.ceil((A-C).length/.46)
 for j in range(n+1):
  q=A.lerp(C,j/n);cyl((q.x,q.y,q.z+h*.5),.013,h,paint,p,N=9)
 for z in [h*.47,h]:
  dz=V((0,0,z));cylbar(A+dz,C+dz,.014,paint,p,10)
for i in [-1,1]:
 for x in [-3.44,-2,-.82,.82,2,3.44]:
  cyl((x,i*1.58,.14),.093,2,iron,rig)
  girder((x,i*1.58,-.16),(x-.51*i,i*1.58,1.05),.061,steel,rig)
 for y in [-1.86,0,1.86]:box((0,y,.879),(7.69,.142,.303),navy,rig)
 rail((-3.72,i*1.82,1.16),(3.72,i*1.82,1.16),rig)
 rail((3.72*i,-1.81,1.16),(3.72*i,1.81,1.16),rig)
box((0,0,1.09),(7.61,3.78,.175),iron,rig,.021)
for x in range(-12,13):box((x*.299,0,.874),(.058,3.82,.31),rust,rig,.006)
for i in [-1,1]:
 for j in [-1,1]:
  def leg(h,I=i,J=j):return ((1.045-h*.105)*I,(1.045-h*.105)*J,1.18+h)
  girder(leg(0),leg(8.22),.085,rust,rig)
  for n in range(10):
   h=.82*n;m=ivory if 6<=n<8 else rust if n%2 else iron
   girder(leg(h),leg(h+.82,-i,j),.037,m,rig)
   girder(leg(h),leg(h+.82,i,-j),.037,m,rig)
   if i==1:girder(leg(h),leg(h,-i,j),.064,m,rig)
   if j==1:girder(leg(h),leg(h,i,-j),.064,m,rig)
  cylbar(leg(8.1),(i*3.73,j*1.8,1.18),.009,black,rig)
  cylbar(leg(6.3),(i*3.71,j*1.78,1.19),.007,steel,rig)
  cyl((i*3.68,1.79*j,1.63),.039,.2,bulb,rig,edge=.009)
 for j in range(4):cyl((.067*j-.107,i*.22,6.88),.009,5,black,rig,N=8)
 for j in range(33):
  z=1.5+j*.232;x=1.24-.105*z
  box((x*i,-x,z),(.228,.022,.024),ivory,rig)
 for a in [-.11,.11]:cylbar((i*1.1+a,-1.12,1.32),(i*.264+a,-.26,9.21),.014,steel,rig)
box((0,0,9.46),(.83,.71,.22),rust,rig,.017)
box((.165,0,7.24),(1.44,1.29,.087),ivory,rig)
rail((-.53,-.61,7.3),(.88,-.61,7.3),rig,.239)
for x in [-.286,.286]:
 cyl((x,0,9.68),.061,.26,red,rig,edge=.02)
cyl((0,0,2.19),.097,6.34,steel,rig)
cyl((0,0,3.97),.164,.74,ochre,rig)
box((0,0,4.6),(.54,.35,.72),paint,rig,.079)
for h in [1.64,2.61]:
 box((2.26,.376,h),(2.135,2,.931),ivory,rig,.033)
 for j in range(5):
  box((1.46+j*.399,-.652,h+.087),(.352,.061,.437),navy,rig,.01)
  box((1.46+j*.399,-.69,h+.087),(.301,.026,.355),amber if j%3==1 else black,rig,.012)
  box((3.34,-.374+j*.378,h+.124),(.038,.282,.346),navy,rig)
 box((2.26,.376,h+.466),(2.267,2.25,.091),rust,rig,.014)
for j in range(3):
 y=-1.24+j*1.11
 cyl((-2.35,y,1.69),.434,2.24,ivory,rig,ry,.038,N=44)
 for x in [-3.285,-2.35,-1.415]:
  cyl((x,y,1.69),.449,.056,rust,rig,ry)
  box((x,y,1.27),(.119,.812,.18),iron,rig)
 cyl((-2.36,y,2.086),.128,.167,iron,rig)
for j in range(10):
 x=1.88+(j%5)*.28;z=1.34+.26*(j//5)
 cyl((x,-1.193,z),.112,.774,steel,rig,rx)
 cyl((x,-1.594,z),.088,.036,black,rig,rx)
for j in [-1,1]:
 cyl((-3.49,1.28*j,2.116),.131,1.86,steel,rig)
 cyl((-3.49,1.28*j,3.04),.139,.35,rust,rig)
for j in range(9):
 box((2.22+j*.129,-.94,2.16+j*.12),(.15,.395,.046),iron,rig)
rail((2.22,-1.143,2.19),(3.32,-1.143,3.18),rig)
box((0,-1.956,.911),(2.48,.09,.347),navy,rig)
sign('W I L S O N    N º   1',(0,-2.006,.914),.267,ivory,rig)
for x in [-2.6,2.6]:
 light('Deck light',(x,-1.62,2.03),None,11,(1,.46,.166),.09,'POINT',rig)
light('Beacon',(0,-.33,9.63),None,6,(1,.026,.005),.106,'POINT',rig)

# Mooring slips and lift tower at the far side of the basin
for o in list(cage.children):
 if o.location.z>22:
  for f in range(740,922,2):
   t=(f-1)/24;H=53.2-(.436+9.7*(1-sm(29.26,31.59,t))+43*sm(34.37,37.69,t))
   animate_at(o,t,(o.location.x,0,3.39+H*.5),None,(1,1,H/41))
for x in [-3.52,3.52]:
 box((x,14.24,51.33),(2.63,9.4,1.59),navy,r=.042)
 for y in [10,12.6,15.2,17.8]:
  cyl((x,y,52.26),.148,.67,iron)
box((0,18.99,51.33),(9.68,2,1.59),iron)
box((0,9.96,28.1),(5.38,.82,47.83),navy)
box((0,10.18,52.02),(4.7,.85,.17),iron,r=.026)
for z in [52.41,52.86]:
 cylbar((-2.42,10.02,z),(2.42,10.02,z),.035,ochre)
for x in [-2.3,-1.15,0,1.15,2.3]:
 cyl((x,10.02,52.48),.038,.86,ochre)
# The service dock continues over the opening once the camera is clear.
deck0=collection()
box((0,13.91,51.69),(4.98,8.81,.624),navy)
box((0,14.3,52.58),(3.57,5.39,1.4),iron)
box((0,14.3,53.325),(3.71,5.51,.104),rust)
for side in [-1,1]:
 for x in [-1.14,1.14]:
  girder((x,14.46+side*1.1,53.41),(x*.33,14.46+side*.69,56.25),.117,steel)
 box((0,14.46+side*.69,56.25),(1.18,.248,.22),iron)
house=added(deck0)
# Barge convoy
flotilla=[]
for i in range(8):
 h=empty('Towboat' if not i else 'Cargo %02d'%i,(0,0,0));flotilla.append(h)
 length=3.55 if i else 3.13
 box((0,0,.07),(length,1.29,.517),navy,h,.1)
 box((0,0,.287),(length+.026,1.323,.115),rust,h,.035)
 if not i:
  box((-.09,0,.656),(1.77,1.13,.678),ivory,h,.043)
  box((-.375,0,1.137),(1.055,.932,.42),navy,h,.021)
  for j in [-1,0,1]:
   for l in [-1,1]:box((-.375+j*.314,.472*l,1.156),(.261,.022,.263),amber if j==0 else ivory,h)
  box((-.375,0,1.358),(1.205,1.088,.099),rust,h,.018)
  cyl((.493,0,1.298),.184,.881,iron,h)
  cyl((.493,0,1.469),.193,.114,ivory,h)
  cyl((-.45,0,1.749),.028,.8,steel,h)
  cyl((-.45,0,2.172),.047,.115,red,h)
  for j in [-1,1]:
   rail((-1.37,.603*j,.341),(1.38,.603*j,.341),h,.222)
   for l in [-1,0,1]:cyl((.93*l,.681*j,.162),.163,.121,black,h,rx,.035)
 else:
  box((0,0,.41),(length-.29,1.16,.2),iron,h)
  for j in range(10):box((-1.413+.313*j,0,.542),(.271,1.068,.134),ochre if i%3==0 else ivory,h,.016)
  for l in [-1,1]:
   for j in [-1,1]:cyl((1.63*j,.58*l,.442),.053,.212,iron,h)
# Conductive dark water and weather-driven ripple pattern
ocean=mat('Lake Peigneur',(.013,.052,.066),.182,.35)
ns,pr,l=setup(ocean);pr.inputs['IOR'].default_value=1.335;pr.inputs['Coat Weight'].default_value=.18;pr.inputs['Coat Roughness'].default_value=.079
def op(kind,a,c=None):
 n=ns.new('ShaderNodeMath');n.operation=kind
 for i,x in enumerate([a,c]):
  if x is None:continue
  if type(x) in [int,float]:n.inputs[i].default_value=x
  else:l(x,n.inputs[i])
 return n.outputs[0]
def rgbnode(a,c,f):
 q=ns.new('ShaderNodeMixRGB')
 for i,x in enumerate([f,a,c]):
  if type(x)==tuple:q.inputs[i].default_value=(*x,1)
  else:l(x,q.inputs[i])
 return q.outputs[0]
def xyz(a):q=ns.new('ShaderNodeSeparateXYZ');l(a,q.inputs[0]);return q.outputs[:]
def combine(a,c,d):
 q=ns.new('ShaderNodeCombineXYZ')
 for i,vv in enumerate([a,c,d]):
  if type(vv) in [float,int]:q.inputs[i].default_value=vv
  else:l(vv,q.inputs[i])
 return q.outputs[0]
def curve(points):
 val=ns.new('ShaderNodeValue').outputs[0]
 for t,x in points:val.default_value=x;k(val,'default_value',1+round(24*t))
 return val
def noise3(u,scale,detail):
 n=ns.new('ShaderNodeTexNoise');l(u,n.inputs[0]);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.635
 return n.outputs[0]
pos=ns.new('ShaderNodeNewGeometry').outputs['Position']
x,y,z=xyz(pos)
force=curve([(0,0),(37,0),(39,.27),(42.1,1),(46,1),(48,.87),(52,.16),(54,0),(60,0)])
clock=curve([(0,0),(15,15),(36,36),(60,60)])
for fc in []:pass
yy=op('ADD',y,-CY)
r=op('SQRT',op('ADD',op('MULTIPLY',x,x),op('MULTIPLY',yy,yy)))
# Rotate noise coordinates in a spiral around the breach
phi=op('ADD',op('MULTIPLY',op('LOGARITHM',op('ADD',r,1),2.71828),3.75),op('MULTIPLY',clock,.51))
spin=ns.new('ShaderNodeVectorRotate');spin.rotation_type='Z_AXIS';l(combine(x,yy,0),spin.inputs[0]);l(phi,spin.inputs['Angle'])
lat=spin.outputs[0]
wind=combine(x,op('MULTIPLY',y,2.15),op('MULTIPLY',clock,.47))
swell=noise3(wind,1.42,4)
fuzz=noise3(lat,1.31,5)
breakers=noise3(lat,.273,5)
mask=op('MULTIPLY',force,op('MINIMUM',1,op('MAXIMUM',0,op('SUBTRACT',1.37,op('MULTIPLY',r,.043)))))
foam=op('MULTIPLY',mask,op('MAXIMUM',0,op('MULTIPLY',op('SUBTRACT',op('ADD',op('MULTIPLY',breakers,.67),op('MULTIPLY',fuzz,.33)),.455),4.72)))
l(rgbnode((.011,.041,.047),(.63,.695,.661),foam),pr.inputs['Base Color'])
l(op('ADD',.181,op('MULTIPLY',.46,foam)),pr.inputs['Roughness'])
bp=ns.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.084;bp.inputs['Strength'].default_value=.41
l(op('ADD',swell,op('MULTIPLY',.37,foam)),bp.inputs['Height']);l(bp.outputs[0],pr.inputs['Normal'])
# Retract the near edge of the water as the camera moves into the section.
cut=curve([(0,-260),(7.55,-230),(8.5,-35),(9.16,-9.55),(9.95,CY+.04),(16,CY+.04),(34,-256)])
port=op('MULTIPLY',op('LESS_THAN',op('ABSOLUTE',x),2.48),op('MULTIPLY',op('GREATER_THAN',y,9.66),op('LESS_THAN',y,18.3)))
out=ns.get('Material Output');sl=ns.new('ShaderNodeMixShader');l(op('MAXIMUM',port,op('LESS_THAN',y,cut)),sl.inputs[0]);l(pr.outputs[0],sl.inputs[1]);l(ns.new('ShaderNodeBsdfTransparent').outputs[0],sl.inputs[2]);l(sl.outputs[0],out.inputs[0])
S.cycles.transparent_max_bounces=5
# Radial topology allows the funnel to form without a swap of geometry.
rings=171;count=294;vs=[];fs=[];funnel=[]
def depth(r):return 5.44*exp(-r*.24)+2.85*exp(-r*.063)
for j in range(rings):
 r=.035+.035*j+.00122*j*j+0
 r=.024+.033*j+.00144*j*j+.00000288*j**3+max(0,j-142)**2*.27
 for i in range(count):
  a=i*2*pi/count;x=cos(a)*r;y=sin(a)*r
  h=.023*sin(2.1*x+2.8*y)*cos(2.9*y)+.018*sin(1.42*y+3*x+sin(y+.6*x))+.013*cos(x*4+y+sin(1.1*y))
  vs.append((x,y+CY,Z+h))
  funnel.append((x,y+CY,Z+h-depth(r)+.107*sin(4*a+1.71*r)*exp(-r*.073)+.086*sin(a*8+r*2)*exp(-r*.04)))
  if j:
   j1=(j-1)*count;u=(i+1)%count
   fs.append((j1+i,j1+count+i,j1+count+u,j1+u))
pool=mesh('The lake',vs,fs,ocean);pool.shape_key_add(name='Lake');hole=pool.shape_key_add(name='Vortex')
hole.data.foreach_set('co',np.array(funnel,dtype='f').ravel())
def storm(t):return sm(37.12,42.19,t)*sm(53.1,47.1,t)
for i in range(36*12,55*12):
 t=i/12;h=storm(t);hole.value=h;k(hole,'value',1+2*i)
 m=sm(36.3,39.2,t);fall=sm(39.26,42.18,t)
 animate_at(rig,t,(1.971*m,CY-1.69*m,Z-.096-m*1.44-fall*8.12),(-m*.606,-m*1.37-.551*fall,-.127*m))
 for j,boat in enumerate(flotilla):
  radius=12.64+j*3.89-(15.98+j*3.91)*sm(38.5,45.96+j*.38,t)
  a=.51+j*.13-2.69*sm(36.3,46.5+j*.31,t)
  d=max(0,1.08-radius)
  animate_at(boat,t,(radius*cos(a),CY+radius*sin(a),Z+.093+.057*sin(t*2.8+j)-h*depth(max(.01,radius))-3.2*d),(.05*cos(j+t)+.18*h,-h*(.09+.89*exp(-.238*abs(radius))),a+.39))
# Shape of the lake, forested banks and Delcambre Canal. The final aerial view faces south.
def channel(y):return 7.7*sin((y+46)*.053)-.19*(y+46)+6
def shore(x,y):
 a=math.atan2(y-CY,x);R=math.hypot(x*.87,(y-CY)*1.09)
 d=R-(45.7+2.62*cos(5*a)+1.68*sin(11*a)+1.41*sin(.39*x+.29*y))
 if y<-30:d=min(d,abs(x-channel(y))-3.62-.28*sin(y*1.1))
 return d
forest=mat('Cypress canopy',(.049,.069,.041),.87,.0,(1.15,4,.024))
bog=mat('Bayou',(.118,.119,.056),.86,0,(.36,5,.067))
bank=mat('Silt',(.187,.136,.073),.75,0,(1.3,5,.028))
vs=[];fs=[];N=226;ids=[]
for j in range(312):
 for i in range(N):
  x=(i-N/2)*1.11;y=(j-184)*1.01;d=shore(x,y)
  z=Z+(-16 if d<-6 else -.51+min(1,max(-.1,d*.18))*(1.33+.566*sin(.22*x+.28*y)+.489*cos(x*.22))+U(-.122,.122))
  vs.append((x,y,z))
  if i*j and d>-6:
   u=len(vs)-1;fs.append((u-N-1,u-N,u,u-1));ids.append(1 if d<2.7 else 0)
land=mesh('Jefferson Island',vs,fs,bog);land.data.materials.append(bank)
for ff,ii in zip(land.data.polygons,ids):ff.material_index=ii
vs=[];fs=[]
for j in range(15820):
 x=U(-98,98);y=U(-123,94);d=shore(x,y)
 if d<U(1.45,4.76):continue
 if y<-53 and abs(x-channel(y))>13 and sin(x*.13)*sin(y*.182)>.12:continue
 r=U(.38,1.86);h=U(.75,3.37);n=len(vs)
 for z,m in [(-.31,.52),(.3,.96),(.69,.81),(.94,.37)]:
  for i in range(6):
   a=pi*i/3+j+.48*z
   vs.append((x+cos(a)*r*m,y+sin(a)*r*m,Z+z*h+U(-.16,.16)+.56))
 for row in range(3):
  for q in range(6):
   a=n+6*row+q;c=n+6*row+(q+1)%6;fs.append((a,c,c+6,a+6))
 fs.append(tuple(range(n+18,n+24)))
mesh('Trees',vs,fs,forest)
# Distant industrial silhouette
for j in range(15):
 x=U(-42,35);y=U(48,58);h=U(2,6)
 box((x,y,Z+1),(U(2,5),U(3,7),h),choice([navy,iron,ivory]))
 if j%2==0:
  cyl((x,y,Z+h),.19,2*h,iron)
  cyl((x,y,Z+2*h),.22,.24,red)
# Sunrise sky, solar disc and reflection. Keep the mine's lighting isolated.
W=D.worlds.new('Vermilion Bay sunrise');W.use_nodes=True;S.world=W
ns=W.node_tree.nodes;l=W.node_tree.links.new
direction=ns.new('ShaderNodeTexCoord').outputs['Generated'];xx,yy,zz=xyz(direction)
sunvec=V((-.52,.861,.162)).normalized()
sunfactor=ns.new('ShaderNodeVectorMath');sunfactor.operation='DOT_PRODUCT';l(direction,sunfactor.inputs[0]);sunfactor.inputs[1].default_value=sunvec
dist=sunfactor.outputs[1]
color=rgbnode((.59,.49,.411),(.063,.151,.254),op('MULTIPLY',op('ABSOLUTE',zz),2.15))
foggy=rgbnode(color,(1.65,.644,.217),op('POWER',op('MAXIMUM',dist,0),13))
disk=rgbnode(foggy,(27,13.74,5.12),op('GREATER_THAN',dist,.99924))
sky=ns.get('Background')
level=curve([(0,1),(9.52,1),(11.12,0),(35.61,0),(37.52,1),(60,1)])
l(rgbnode((.007,.014,.023),disk,level),sky.inputs[0]);sky.inputs[1].default_value=1
keySun=light('Dawn',(-16,28,65),(0,0,60),3.45,(1,.626,.304),.11,'SUN')
keySun.data.angle=.135
light('Open sky',(7,-9,62),(0,CY,54),780,(.35,.59,1),10)
switch([o for o in added(top0) if o not in house],1,278,869)
switch(house,1,278,922)

# Lens positions use the same coordinates as the set. 
start=[
[-.5,3.18,-10.06,53.38,.04,-3.79,54.4,35,-1.5,4.2],
[1.8,4.55,-12.81,54.13,.0,-3.78,55.21,31,-.9,5.5],
[4.72,4.03,-20.34,58.45,-2.96,-3.78,56.65,26,.41,7],
[6.81,.32,-25.52,61.8,-3.87,-3.78,56.9,27,.17,8.5],
[8.13,-2.79,-21.22,58.24,-1.77,-3.78,54.46,30,-.4,8.5],
[9.12,-2.67,-14.7,54.59,-.26,-3.78,52.77,33,-1.7,7],
[9.85,-1.73,-11.51,51.52,0,-3.78,50.45,34,-1.63,6],
[10.89,-.119,-9.94,34.29,0,-3.78,33.05,32,-.24,6],
[11.82,.836,-7.32,11.29,0,-3.78,10.42,36,1.41,5.6],
[12.73,.378,-5.991,6.212,.01,-3.78,6.141,38,1.3,6],
[13.52,-.203,-5.589,5.867,.02,-3.78,6.127,40,-.63,6.7],
[14.08,-.536,-6.027,5.385,0,-3.78,5.87,42,-1.6,7],
[14.94,-.476,-5.66,2.47,-.128,-.88,2.039,33,-1.32,5],
[15.61,.246,-3.035,1.852,-.292,.034,1.582,39,-.8,4.5],
[16.12,.514,-1.56,1.681,-.335,.014,1.551,53.26,.19,4],
[16.28,.527,-1.431,1.682,-.332,.016,1.55,55,.30,3.9]]
set_cam(start,0,388)
after=above[:-4]+[
[36.94,-.845,11.36,47.2,0,15.6,42.95,27,1.2,7],
[37.175,-1.39,11.61,53.55,.22,15.35,46.64,26,1.4,8],
[37.45,-3.25,11.27,56.88,.22,13.56,50.16,26,1.6,8],
[37.825,-7.97,10.04,58.74,.46,6.86,52.03,29,2,8],
[38.34,-12.25,7.05,59.05,.14,-.54,52.75,33,2.3,8],
[39.59,-15.68,2.26,59.24,.1,-4,52.39,40,2.1,8],
[41,-15.26,1.94,62.75,.56,-4.92,50.28,34,1.1,8],
[42.91,-11.31,4.25,67.32,.33,-5.08,49.87,31,-.16,9],
[44.75,-7.35,6.89,74.92,.31,-5.22,50.18,35,-1.2,9],
[46.25,-3.71,9.38,94.84,0,-9.75,50.54,35,-2.7,11],
[47.88,-2.85,-19.58,122.96,-.81,-44.61,51.85,36,1.1,11],
[49.96,-1.49,-39,128.58,1.48,-59.29,52,37,1,11],
[51.5,-1.56,-37.9,138.5,1.7,-55.16,51.9,36,.4,11],
[54.46,-4.27,19.44,186.89,-1.91,-9.46,50.13,34,.06,12],
[56.56,-6.38,27.51,192.12,-.68,-3.35,51.8,34.6,-.32,12],
[60.33,-10.78,31.38,186.74,.41,-3.67,51.92,36.5,-.6,11]]
set_cam(after,857,1442)
import json
from bpy_extras.object_utils import world_to_camera_view
# Projection data for the map annotation.
meta={}
for frame in range(1120,1280):
 S.frame_set(frame)
 def project(x,y,z):
  v=world_to_camera_view(S,cam,V((x,y,z)))
  return (1280*v.x,640*(1-v.y))
 meta[frame]=[project(channel(y),y,Z+.14) for y in range(-108,-36)]
Path('flow.json').write_text(json.dumps(meta))

