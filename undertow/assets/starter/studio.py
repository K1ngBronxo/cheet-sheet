import bpy as b, math, random, os, sys
from mathutils import Vector as V
from math import sin,cos,pi,exp,sqrt
from random import uniform as U,choice
random.seed(794)
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene; D=b.data; R=S.render
R.engine='CYCLES'
S.cycles.samples=5;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.volume_bounces=0;S.cycles.sample_clamp_indirect=3;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=False
R.use_persistent_data=True;R.resolution_x=1280;R.resolution_y=640;R.resolution_percentage=100;R.fps=30;R.use_motion_blur=True;R.motion_blur_shutter=.48
R.image_settings.file_format='PNG';R.image_settings.compression=16
S.frame_start=1;S.frame_end=1440;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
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
def k(o,name,f):o.keyframe_insert(data_path=name,frame=f)
def girder(a,c,r,m,p=None):
 u,w=V(a),V(c);o=box((u+w)*.5,(r,r,(w-u).length),m,p,r*.085);o.rotation_euler=(w-u).to_track_quat('Z','Y').to_euler();return o
def cylbar(a,c,r,m,p=None,N=14):
 u,w=V(a),V(c);o=cyl((u+w)*.5,r,(w-u).length,m,p,N=N);o.rotation_euler=(w-u).to_track_quat('Z','Y').to_euler();return o
def spline(keys,t):
 idx=next((i for i,x in enumerate(keys[1:]) if x[0]>=t),len(keys)-2);a,c=keys[idx:idx+2];dt=c[0]-a[0];q=max(0,min(1,(t-a[0])/dt))
 def slope(i,j):
  A,B,C=keys[max(i-1,0)],keys[i],keys[min(len(keys)-1,i+1)]
  if i==0 or i+1==len(keys):return (C[j]-A[j])/(C[0]-A[0])
  d=(B[j]-A[j])/(B[0]-A[0]);e=(C[j]-B[j])/(C[0]-B[0])
  return 2*d*e/(d+e) if d*e>0 else 0
 return [a[j]+(c[j]-a[j])*q*q*(3-2*q)+dt*q*(1-q)*((1-q)*slope(idx,j)-q*slope(idx+1,j)) for j in range(1,len(a))]
cam=link(D.objects.new('Tracking camera',D.cameras.new('Cinema lens')),None,(0,0,0));S.camera=cam;cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=8;cam.data.clip_start=.023
def sm(a,b,t):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)

def move(obj,t,loc=None,rot=None):
 for key,value in [('location',loc),('rotation_euler',rot)]:
  if value is not None:
   setattr(obj,key,value)
   k(obj,key,round(t*30)+1)

def shoot(cues,n):
 """seconds, xyz, aim xyz, lens mm, roll degrees, f-stop, optional focus distance"""
 assert cues[0][0]<=0 and cues[-1][0]>=(n-1)/30 and all(b[0]>a[0] and len(a)==len(b) for a,b in zip(cues,cues[1:]))
 S.frame_end=n
 prev=None
 for frame in range(0,n+2):
  x,y,z,tx,ty,tz,mm,roll,stop,*focus=spline(cues,(frame-1)/30)
  pos=V((x,y,z));d=V((tx,ty,tz))-pos
  if d.length<.035:raise ValueError(f'Camera enters aim point at {frame}')
  q=d.to_track_quat('-Z','Y').to_euler()
  q.rotate_axis('Z',math.radians(roll))
  if prev is not None:q.make_compatible(prev)
  prev=q.copy()
  cam.location=pos;cam.rotation_euler=q
  cam.data.lens=mm;cam.data.dof.focus_distance=focus[0] if focus else d.length-.046
  cam.data.dof.aperture_fstop=stop
  for o,paths in [(cam,['location','rotation_euler']),(cam.data,['lens']),(cam.data.dof,['focus_distance','aperture_fstop'])]:
   for prop in paths:k(o,prop,frame)

def save(cfg):
 shoot(cfg['camera'],cfg['frames'])
 R.filepath='//frames/'
 S.render.use_sequencer=False
 for t,label in cfg['markers']:S.timeline_markers.new(label,frame=1+round(t*30))
 if os.path.isfile('mix.wav'):
  a=S.sequence_editor_create().strips.new_sound('Master',os.path.abspath('mix.wav'),1,1)
  a.sound.pack();a.sound.filepath='//mix.wav'
  S.sync_mode='AUDIO_SYNC'
 for screen in D.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    ar.spaces.active.region_3d.view_perspective='CAMERA'
    ar.spaces.active.overlay.show_overlays=False
 S.frame_set(1)
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Scene.blend'),compress=True)
