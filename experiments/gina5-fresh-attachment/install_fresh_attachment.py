"""Fresh anatomically fitted separate mesh for Gina5, working copy only.
No donor Round01 import; reuses real skin UVs and 69-bone armature.
Not welded/approved, exact body stays unaltered. 
"""
import bpy,math,json,sys,datetime
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(a)!=2:raise SystemExit('source.blend out_dir required')
source,out=map(Path,a);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))
body=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
arm=next((m.object for m in body.modifiers if m.type=='ARMATURE' and m.object),None)
assert arm and len(arm.data.bones)==69
assert body.data.shape_keys and len(body.data.shape_keys.key_blocks)==38
assert len(bpy.data.actions)>=70
assert not bpy.data.objects.get('Gina5_Fresh_Attachment_V1')
skin=next(m for m in body.data.materials if m and m.name=='Skin')
bpy.context.view_layer.update()
def y_up(v):return Vector((v.x,v.z,-v.y))
def from_y(x,y,z):return Vector((x,-z,y))
grid=defaultdict(list);cell=.011
uv_map={};uv=body.data.uv_layers.active
if uv:
 for poly in body.data.polygons:
  for li in poly.loop_indices:
   vid=body.data.loops[li].vertex_index
   if vid not in uv_map:uv_map[vid]=tuple(uv.data[li].uv)
for v in body.data.vertices:
 p=y_up(body.matrix_world@v.co)
 n=y_up(body.matrix_world.to_3x3()@v.normal).normalized()
 if not (.535<=p.y<=.8 and abs(p.x)<=.13 and p.z>=-.05 and n.z>=-.17):continue
 grid[(math.floor(p.x/cell),math.floor(p.y/cell))].append((v.index,p.x,p.y,p.z))
assert len(grid)>50
def host(x,y):
 found=[];a=math.floor(x/cell);b=math.floor(y/cell)
 for r in range(8):
  for dx in range(-r,r+1):
   for dy in range(-r,r+1):
    if r and max(abs(dx),abs(dy))!=r:continue
    for i,xx,yy,zz in grid.get((a+dx,b+dy),[]):
     found.append(((x-xx)**2+(y-yy)**2,i,zz))
  if len(found)>=18:break
 found.sort();near=found[:24]
 assert near,(x,y)
 high=max(zz for d,i,zz in near[:14])
 dz=0;wt=0;su=0;sv=0;uw=0;weights=defaultdict(float)
 for d,i,z in near:
  if z<high-.03:continue
  w=1/(d+.000035);dz+=z*w;wt+=w
  if i in uv_map:
   U,V=uv_map[i];su+=U*w;sv+=V*w;uw+=w
  for g in body.data.vertices[i].groups:
   if g.weight>0:weights[g.group]+=w*g.weight
 assert wt and weights
 top=sorted(weights.items(),key=lambda x:x[1],reverse=True)[:4]
 total=sum(w for i,w in top)
 return dz/wt,(su/uw,sv/uw) if uw else (0.5,0.5),[(i,w/total) for i,w in top]
def g(x):return math.exp(-.5*x*x)
NX,NY=49,55;LOW,HIGH=.582,.685
verts=[];tris=[];uvs=[];wts=[];maxrelief=0
local=body.matrix_world.inverted_safe()
for j in range(NY):
 t=j/(NY-1);y=LOW+(HIGH-LOW)*t
 width=.0025+.038*max(0,math.sin(math.pi*t))**.7
 for i in range(NX):
  u=i/(NX-1)*2-1;x=u*width
  base,uv,weights=host(x,y)
  fade=max(0,1-u*u)**2.1*max(0,math.sin(math.pi*t))**.7
  L=g((abs(x)-.014)/.0067)*g((y-.626)/.036)
  I=g((abs(x)-.0045)/.0033)*g((y-.620)/.032)
  V=g(x/.0033)*g((y-.625)/.035)
  relief=.0011+fade*(.0100*L+.0032*I-.0015*V)
  verts.append(local@from_y(x,y,base+relief))
  uvs.append(uv);wts.append(weights);maxrelief=max(maxrelief,relief)
for j in range(NY-1):
 for i in range(NX-1):
  a=j*NX+i;b=a+1;c=a+NX;d=c+1;tris.extend(((a,b,c),(b,d,c)))
mesh=bpy.data.meshes.new('Fresh_Organic_Pelvic_Surface')
mesh.from_pydata(verts,[],tris);mesh.update()
patch=bpy.data.objects.new('Gina5_Fresh_Attachment_V1',mesh)
body.users_collection[0].objects.link(patch);patch.matrix_world=body.matrix_world.copy()
mesh.materials.append(skin)
uvi=mesh.uv_layers.new(name='UVMap')
for poly in mesh.polygons:
 for li in poly.loop_indices:uvi.data[li].uv=uvs[mesh.loops[li].vertex_index]
for g in body.vertex_groups:patch.vertex_groups.new(name=g.name)
for i,weights in enumerate(wts):
 for index,w in weights:patch.vertex_groups[body.vertex_groups[index].name].add([i],w,'REPLACE')
mod=patch.modifiers.new('Gina5_Existing_Armature',type='ARMATURE')
mod.object=arm;patch.parent=body.parent
patch.shape_key_add(name='Basis',from_mix=False)
full=patch.shape_key_add(name='Attachment_Soft_Fullness',from_mix=False)
part=patch.shape_key_add(name='Attachment_Gentle_Parting',from_mix=False)
for j in range(NY):
 t=j/(NY-1);y=LOW+(HIGH-LOW)*t
 width=.0025+.038*max(0,math.sin(math.pi*t))**.7
 for i in range(NX):
  k=j*NX+i;x=(i/(NX-1)*2-1)*width
  d=.003*g((abs(x)-.014)/.009)*g((y-.625)/.037)
  full.data[k].co=mesh.vertices[k].co+local.to_3x3()@from_y(0,0,d)
  dx=(1 if x>=0 else -1)*.0024*g((abs(x)-.006)/.007)*g((y-.621)/.035)
  part.data[k].co=mesh.vertices[k].co+local.to_3x3()@from_y(dx,0,0)
bpy.context.view_layer.update()
def sampled():
 deps=bpy.context.evaluated_depsgraph_get();deps.update()
 ev=patch.evaluated_get(deps);m=ev.to_mesh()
 try:return [ev.matrix_world@m.vertices[i].co for i in (0,NX*NY//2,NX*NY-1)]
 finally:ev.to_mesh_clear()
rest=sampled();bones=[arm.pose.bones.get('LeftUpLeg'),arm.pose.bones.get('RightUpLeg')]
assert all(bones)
original={b.name:(b.rotation_mode,b.rotation_euler.copy(),b.rotation_quaternion.copy()) for b in bones}
poses=[]
for label,angles in [('left20',(20,0)),('right20',(0,20)),('both40',(40,40))]:
 for b,deg in zip(bones,angles):b.rotation_mode='XYZ';b.rotation_euler=(math.radians(deg),0,0)
 bpy.context.view_layer.update();pts=sampled()
 poses.append({'label':label,'motion_m':max((a-b).length for a,b in zip(pts,rest)),'finite':all(math.isfinite(z) for p in pts for z in p)})
for b in bones:
 mode,old,q=original[b.name];b.rotation_mode=mode;b.rotation_euler=old;b.rotation_quaternion=q
assert all(p['finite'] for p in poses)
report={'status':'Installed separate fresh skinned attachment on actual Gina 5 working Blender copy',
 'original_body_unchanged':True,'source_blend':str(source),'original_bones':len(arm.data.bones),
 'original_actions':len(bpy.data.actions),'original_body_shape_keys':len(body.data.shape_keys.key_blocks),
 'attachment_object':patch.name,'attachment_vertices':len(mesh.vertices),
 'attachment_triangles':len(mesh.polygons),'skin_material':skin.name,
 'bone_weights_complete':all(wts),'rigger':arm.name,
 'new_attachment_morphs':list(mesh.shape_keys.key_blocks.keys()),
 'attachment_vertical_m':[LOW,HIGH],'max_rest_relief_m':maxrelief,
 'pose_tests':poses,'reused_old_round01':False,'true_weld':False,'approved':False,
 'production_ready':False,'next':'OWNER visual QA, UV seam inspection, corrective rig poses and safe body weld'}
scene=out/'Gina5_Fresh_Attachment_Rigged_Inspection.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(scene.resolve()),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
 if o.type in ('MESH','ARMATURE','EMPTY'):o.select_set(True)
bpy.context.view_layer.objects.active=body
glb=out/'Gina5_Fresh_Attachment_Rigged_Inspection.glb'
bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format='GLB',
 use_selection=True,export_skins=True,export_morph=True,export_animations=False)
assert glb.is_file() and glb.stat().st_size>1000000
report.update({'blend':str(scene),'preview_glb':str(glb),'preview_bytes':glb.stat().st_size,
 'blender_version':bpy.app.version_string,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
(out/'fresh_attachment_report.json').write_text(json.dumps(report,indent=2))
print('GINA5 FRESH ATTACHMENT PASS:',json.dumps(report))
