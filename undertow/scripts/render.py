"""Blender background render configuration. The CLI selects frame ranges and output path."""
import bpy,os
s=bpy.context.scene
s.render.use_overwrite=False
s.render.use_placeholder=False
s.render.use_sequencer=False
s.render.fps=30
s.render.fps_base=1
s.render.resolution_percentage=int(os.getenv('SCALE','100'))
s.cycles.samples=int(os.getenv('SAMPLES',str(s.cycles.samples)))
if s.render.resolution_percentage!=100:
 s.render.use_overwrite=True
device=os.getenv('DEVICE','CPU').upper()
s.cycles.device='CPU'
if device!='CPU':
 p=bpy.context.preferences.addons['cycles'].preferences
 p.compute_device_type=device
 selected=[]
 for d in p.get_devices_for_type(device):
  d.use=d.type==device
  if d.use:selected.append(d.name)
 if not selected:raise RuntimeError('GPU unavailable. Select DEVICE=CPU or a supported backend.')
 print('Devices',selected)
 s.cycles.device='GPU'
 s.cycles.denoising_use_gpu=True
print('Rendering',s.frame_end,'frames at',s.render.fps,'fps, scale',s.render.resolution_percentage)
