"""V16 FORENSIC rendering. No edit, no saved replacement model.
Material-diagnostic views show whether black lines come from holes, backfaces,
or stitched bridge materials. Source V14 mesh vertices never modified.
"""
import bpy,bmesh,json,collections
from pathlib import Path
from mathutils import Vector
src=Path('/tmp/cecil16/Cecil1_Dad_LocalScanPatches_V14.blend')
out=Path('/tmp/cecil16/review')
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
models=[o for o in bpy.data.objects if o.type=='MESH']
model=max(models,key=lambda o:len(o.data.polygons))
material_names=[m.name for m in model.data.materials]
orig_materials=list(model.data.materials)
orig_coords=[tuple(v.co) for v in model.data.vertices]
bm=bmesh.new();bm.from_mesh(model.data)
bnds=[e for e in bm.edges if e.is_boundary and 1.53<=sum(v.co.z for v in e.verts)/2<=1.67]
by_material=collections.Counter(f.material_index for e in bnds for f in e.link_faces)
report=dict(status='READ ONLY V16 neck surface and orientation diagnosis',
  model=model.name,source_file=str(src),model_meshes=len(models),
  original_vertex_count=len(orig_coords),original_materials=material_names,
  boundary_edge_count_neck_band=len(bnds),
  boundary_edge_adjacent_face_material_counts=dict(by_material),
  no_edit_to_original_geometry=True,not_a_new_character=True,
  read_me='Neutral emission shows missing facets without photographic textures. Orientation view RED means backfacing surface. Segmentation view MAGENTA=scan, BLUE=G9 body, CYAN=bridge.')
(out/'V16_NECK_SURFACE_DIAGNOSTIC.json').write_text(json.dumps(report,indent=2))
print('V16_MESH_DIAGNOSTIC',json.dumps(report),flush=True)
bm.free()
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=7
s.cycles.use_denoising=False
s.render.resolution_x=480;s.render.resolution_y=570;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('Cecil16 diagnostic neutral world')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.35,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=1
bpy.ops.object.camera_add();cam=bpy.context.object
s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.29
views=[
 ('left',(-3,0,1.55),(0,0,1.56)),
 ('right',(3,0,1.55),(0,0,1.56)),
 ('back',(0,3,1.55),(0,0,1.56)),
 ('under',(0,-3,1.22),(0,0,1.574))
]
def material_with_color(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nd=m.node_tree.nodes;nd.clear()
 output=nd.new('ShaderNodeOutputMaterial')
 emission=nd.new('ShaderNodeEmission')
 emission.inputs['Color'].default_value=(*color,1)
 emission.inputs['Strength'].default_value=1
 m.node_tree.links.new(emission.outputs['Emission'],output.inputs['Surface'])
 return m
neutral=material_with_color('V16 neutral no photo texture',(.76,.67,.60))
g9=material_with_color('V16 G9 neutral blue',(.14,.35,.93))
scan=material_with_color('V16 Dad scan magenta',(.94,.14,.64))
bridge=material_with_color('V16 bridge cyan',(.07,.88,.92))
orient=bpy.data.materials.new('V16 two-sided FACE ORIENTATION: RED indicates backfacing')
orient.use_nodes=True
nodes=orient.node_tree.nodes;nodes.clear()
outnode=nodes.new('ShaderNodeOutputMaterial')
geo=nodes.new('ShaderNodeNewGeometry')
front=nodes.new('ShaderNodeEmission');front.inputs['Color'].default_value=(.89,.79,.58,1)
back=nodes.new('ShaderNodeEmission');back.inputs['Color'].default_value=(1,.04,.03,1)
mix=nodes.new('ShaderNodeMixShader')
orient.node_tree.links.new(geo.outputs['Backfacing'],mix.inputs[0])
orient.node_tree.links.new(front.outputs[0],mix.inputs[1])
orient.node_tree.links.new(back.outputs[0],mix.inputs[2])
orient.node_tree.links.new(mix.outputs[0],outnode.inputs['Surface'])
mats={
 'neutral':[neutral]*len(orig_materials),
 'orientation':[orient]*len(orig_materials),
 'segments':[scan if i==7 else bridge if i==8 else g9 for i in range(len(orig_materials))]
}
assert len(orig_materials)>=9
for name,assigned in mats.items():
 for i,newmat in enumerate(assigned):model.data.materials[i]=newmat
 for vname,loc,target in views:
  cam.location=loc
  cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
  dest=out/(name+'_'+vname+'.png')
  s.render.filepath=str(dest)
  bpy.ops.render.render(write_still=True)
  print('V16_REAL_MATERIAL_DIAGNOSTIC_RENDERED',dest.name,dest.stat().st_size,flush=True)
for i,orig in enumerate(orig_materials):model.data.materials[i]=orig
assert all(tuple(v.co)==orig_coords[i] for i,v in enumerate(model.data.vertices))
print('V16_SOURCE_GEOMETRY_UNCHANGED_AFTER_ALL_DIAGNOSTICS',len(orig_coords),flush=True)
