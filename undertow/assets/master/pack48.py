import bpy,os
s=bpy.context.scene
s.name='Undertow  |  48 seconds'
s.render.fps=30
s.render.fps_base=1
s.render.filepath='//frames/'
s.render.use_sequencer=False
audio=s.sequence_editor_create().strips.new_sound('Aurel • Undertow • 48s',os.path.abspath('mix.wav'),1,1)
audio.sound.pack()
audio.sound.filepath='//mix.wav'
s.sync_mode='AUDIO_SYNC'
for frame,title in [(1,'Lake Peigneur'),(231,'Geological section'),(312,'Drill jam'),(354,'Jefferson Island'),(392,'The Knock'),(460,'Listen'),(510,'Drum contact'),(621,'Signal I'),(636,'Signal II'),(651,'Signal III'),(759,'Lift arrives'),(831,'Ascent'),(897,'Surface'),(962,'Whirlpool'),(1018,'Towboat'),(1130,'Canal'),(1189,'Reversal'),(1294,'The question'),(1361,'MSHA conclusion')]:
 s.timeline_markers.new(title,frame=frame)
for scr in bpy.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA'
   area.spaces.active.overlay.show_overlays=False
for m in bpy.data.materials:
 if m.node_tree:
  bs=m.node_tree.nodes.get('Principled BSDF')
  if bs:m.diffuse_color=bs.inputs['Base Color'].default_value
s.frame_set(1)
assert s.frame_end==1440 and audio.sound.packed_file and audio.frame_final_duration==1440
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Undertow-48.blend'),compress=True)
print('48s audio packed',audio.frame_final_duration)
