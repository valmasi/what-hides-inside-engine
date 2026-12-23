import bpy,time
s=bpy.context.scene
s.render.engine="CYCLES"
s.cycles.device="CPU"
s.cycles.samples=2
s.cycles.use_denoising=False
s.render.resolution_x=540
s.render.resolution_y=960
s.render.resolution_percentage=100
bpy.ops.mesh.primitive_torus_add(major_radius=1.4,minor_radius=.2)
for i in range(2):
 t=time.monotonic()
 bpy.ops.render.render()
 print("sample",i,time.monotonic()-t)
