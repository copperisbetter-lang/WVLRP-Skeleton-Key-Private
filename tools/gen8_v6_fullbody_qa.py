#!/usr/bin/env python3
"""Non-sexual full-body V6 proportion QA; original model remains untouched."""
import bpy,math,json,datetime,pathlib
from mathutils import Vector
root=pathlib.Path('Character-Vault/Genesis8-NewGirl/V6')
bpy.ops.wm.open_mainfile(filepath=str((root/'Genesis8_NewGirl_V6_EDITABLE.blend').resolve()),load_ui=False)
body=bpy.data.objects['WVLRP_NewGirl_V6_Genesis8Female']
rig=bpy.data.objects['Genesis8Female_170_native_bones']
assert len(body.data.vertices)==16556 and len(rig.data.bones)==170
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=700
scene.render.resolution_y=940
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
camera=scene.camera
assert camera
camera.data.type='ORTHO'
camera.data.ortho_scale=2.15
def light(name,where,energy,size,target=(0,0,1.0)):
    l=bpy.data.lights.new(name,'AREA')
    l.energy=energy
    l.shape='DISK';l.size=size
    ob=bpy.data.objects.new(name,l)
    bpy.context.collection.objects.link(ob)
    ob.location=where
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
light('Body_Left_Low',(-1.5,-1.7,1.2),185,3)
light('Body_Right_Low',(1.4,-1.3,0.75),125,2.3)
light('Body_Rear',(0,1.5,1.3),155,2.5)
def shot(name,at,look):
    camera.location=Vector(at)
    camera.rotation_euler=(Vector(look)-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(root/name)
    bpy.ops.render.render(write_still=True)
shot('BODY_FRONT.png',(0,-4.8,0.92),(0,0,0.91))
shot('BODY_PROFILE.png',(4.8,0,0.92),(0,0,0.91))
shot('BODY_REAR.png',(0,4.8,0.92),(0,0,0.91))
verts=[v.co for v in body.data.vertices]
def bounds(coords):
    return [[round(min(v[i] for v in coords),5),round(max(v[i] for v in coords),5)] for i in range(3)]
main=bounds(verts)
regions={}
for name,zlo,zhi,limit in [
 ('upper_chest',1.29,1.41,0.26),('waist',1.04,1.15,0.22),('pelvis',0.91,1.06,0.27),('upper_thighs',0.77,0.92,0.24)
]:
    cells=[v for v in verts if zlo<=v.z<zhi and abs(v.x)<limit]
    if cells:regions[name]={'vertices':len(cells),'bounds_m':bounds(cells)}
report={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'Neutral A-pose proportional inspection only; not owner-approved; no anatomy changes',
 'model':'Genesis8_NewGirl_V6_EDITABLE.blend',
 'mesh_vertices':len(verts),'native_bones':len(rig.data.bones),
 'global_mesh_bounds_m_xyz':main,'regional_bounds_m_xyz':regions,
 'render_resolution':[700,940],
 'images':['BODY_FRONT.png','BODY_PROFILE.png','BODY_REAR.png']}
(root/'BODY_QA.json').write_text(json.dumps(report,indent=2))
print('V6 FULLBODY QA',json.dumps(report))
