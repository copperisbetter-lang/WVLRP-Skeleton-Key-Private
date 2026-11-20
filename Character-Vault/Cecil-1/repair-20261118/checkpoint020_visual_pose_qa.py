import bpy,sys,json, math
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path('Cecil1-Cap-Fit.glb').resolve()))
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
head=next(o for o in objs if o.name.startswith('Dad_Original'));donor=next(o for o in objs if o.name.startswith('G9_Cecil'));arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
print('BONES',[b.name for b in arm.data.bones if any(x in b.name.lower() for x in ['neck','head','collar','shoulder'])])
scene=bpy.context.scene
def pos(o):
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [m.matrix_world@v.co for v in m.data.vertices]
import numpy as np
hp=pos(head);dp=pos(donor)
mesh=head.data;mesh.calc_loop_triangles()
tris=[list(t.vertices) for t in mesh.loop_triangles]
bt=BVHTree.FromPolygons(hp,tris,all_triangles=True)
kd=KDTree(len(dp))
for i,v in enumerate(dp):kd.insert(v,i)
kd.balance();pairs=[]
for x,y,z in np.load('boundary.npy'):
 v=Vector((x,-z,y));dv,i,d=kd.find(v);assert d<.00001,(d,v)
 q,n,j,error=bt.find_nearest(dv);a,b,c=[np.array(hp[k]) for k in tris[j]]
 weights=np.linalg.lstsq(np.stack([b-a,c-a],axis=1),np.array(q)-a,rcond=None)[0]
 pairs.append((i,tris[j],[1-sum(weights),*weights]))
print('verified boundary sample count',len(pairs))
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(Path('Cecil1-Cap-Fit.blend').resolve()))
def measure():
 a=pos(head);b=pos(donor);return max((b[i]-sum((a[k]*w for k,w in zip(tr,ws)),Vector((0,0,0)))).length for i,tr,ws in pairs)*1000
report={'matched_seam_vertices':len(pairs),'bone_count':len(arm.data.bones),'rest_max_mm':measure(),'poses':{}}
for needle,axis,deg in [('neck1',1,20),('head',0,15),('l_shoulder',2,15),('r_shoulder',2,-15)]:
 bones=[p for p in arm.pose.bones if p.name.lower().endswith('_'+needle)]
 if not bones:
  print('MISSING',needle);continue
 p=bones[0];p.rotation_mode='XYZ';p.rotation_euler[axis]=math.radians(deg);bpy.context.view_layer.update();report['poses'][p.name]={'degrees':deg,'max_mm':measure()};p.rotation_euler[axis]=0;bpy.context.view_layer.update()
assert len(report['poses'])==4;print('QA',report);Path('pose-qa.json').write_text(json.dumps(report,indent=2))
camdata=bpy.data.cameras.new('Inspection');cam=bpy.data.objects.new('Inspection',camdata);scene.collection.objects.link(cam);scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';shade=scene.display.shading;shade.light='STUDIO';shade.color_type='TEXTURE';shade.show_cavity=True;scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
center=Vector((0,0.01,1.591));camdata.type='ORTHO';camdata.ortho_scale=.425
for label,vec in [('front',(0,-1,0)),('rear',(0,1,0)),('left',(1,0,0)),('right',(-1,0,0)),('underchin',(0,-1,-.67))]:
 cam.location=center+Vector(vec).normalized()*1.5;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(Path(label+'.png').resolve());bpy.ops.render.render(write_still=True)

# Wireframe and posed views are evidence only. The saved editable file retains rest pose.
cam.location=center+Vector((.6,-1,.12)).normalized()*1.5
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
for o in (head,donor):o.show_wire=True;o.show_all_edges=True
scene.render.filepath=str(Path('junction-wire.png').resolve());bpy.ops.render.render(write_still=True)
for o in (head,donor):o.show_wire=False;o.show_all_edges=False
arm.pose.bones['DAZ_G9_neck1'].rotation_euler[1]=math.radians(20)
arm.pose.bones['DAZ_G9_l_shoulder'].rotation_euler[2]=math.radians(15)
bpy.context.view_layer.update()
scene.render.filepath=str(Path('posed-neck-shoulder.png').resolve());bpy.ops.render.render(write_still=True)
