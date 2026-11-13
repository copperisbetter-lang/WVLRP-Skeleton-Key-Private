import os
import bpy,math,json,numpy as np
from mathutils import Quaternion
R=os.path.abspath(os.environ.get('DAD_WORKSPACE',os.getcwd()))+'/'
bpy.ops.wm.open_mainfile(filepath=R+'work/Dad_G9_Joined_Fit.blend');o=bpy.data.objects['Dad_Joined_Genesis9'];rig=bpy.data.objects['Dad_Genesis9_Rig']
head=rig.pose.bones['DAZ_G9_head'];original=head.rotation_quaternion.copy();head.rotation_mode='QUATERNION';rot=head.bone.matrix_local.to_quaternion()
report=[];baseline=None
for angle in [0,-25,25]:
 head.rotation_quaternion=rot.inverted()@Quaternion((0,0,1),math.radians(angle))@rot;bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();p=np.array([v.co[:] for v in m.vertices]);edges=[e for e in o.data.edges if all(1.53<o.data.vertices[i].co.z<1.60 for i in e.vertices)];lengths=[float(np.linalg.norm(p[e.vertices[0]]-p[e.vertices[1]]))for e in edges];
 if baseline is None:baseline=p.copy()
 mask=np.array([v.co.z>1.66 for v in o.data.vertices]);movement=float(np.linalg.norm(p[mask]-baseline[mask],axis=1).mean())
 report.append({'mean_head_vertex_displacement_m':movement,'head_turn_deg':angle,'neck_max_edge_m':max(lengths),'finite':bool(np.isfinite(p).all())});ev.to_mesh_clear()
head.rotation_quaternion=original
# Verify exported model reads with exactly one 138-joint armature, no detached scan rig.
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=R+'work/Dad_G9_Joined_Fit.glb');rigs=[o for o in bpy.data.objects if o.type=='ARMATURE'];report.append({'export_reimport_rigs':[len(o.data.bones)for o in rigs]});assert len(rigs)==1 and len(rigs[0].data.bones)==138
open(R+'work/motion_qa.json','w').write(json.dumps(report,indent=2));print(report)
