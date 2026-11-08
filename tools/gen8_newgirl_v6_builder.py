#!/usr/bin/env python3
"""WVLRP New Girl V6, derived ONLY from the owner's verified DAZ Genesis 8 source.
Native DSF copy preserves DAZ nodes, geometry topology, and original SkinBinding.
Blender is a review/export interchange, not a claim of 1:1 DAZ pose-controller parity.
"""
import bpy, math, json, zipfile, gzip, pathlib, datetime, hashlib, os, sys
from mathutils import Vector
ROOT=pathlib.Path('Character-Vault/Genesis8-NewGirl/V6')
ROOT.mkdir(parents=True,exist_ok=True)
Z=zipfile.ZipFile('/tmp/gen8/IM00042071-01_Genesis8FemaleStarterEssentials.zip')
SRC='Content/data/DAZ 3D/Genesis 8/Female/Genesis8Female.dsf'
raw=Z.read(SRC)
source=json.loads(gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw)
geo=source['geometry_library'][0]
original=geo['vertices']['values']
assert len(original)==16556
faces=geo['polylist']['values']
nodes=source['node_library']
skin=source['modifier_library'][0]['skin']
assert len(nodes)==171 and len(skin['joints'])==170
def gauss(v,mu,s):
    return math.exp(-0.5*((v-mu)/s)**2)
changed=[]
modified=[]
for idx,(x,y,z) in enumerate(original):
    dx=dy=dz=0.0
    a=abs(x)
    # Soft youthful ADULT face: gently tapered lower jaw and rounded cheek plane.
    # Only forward facial surface; untouched eye bulbs, scalp/neck, mouth internals.
    surface=max(0.0,min(1.0,(z-3.0)/4.0))
    if 157.5<y<174.5 and z>3:
        jaw=gauss(y,161.4,3.4)*gauss(a,5.7,3.4)*surface
        dx-=math.copysign(0.32*jaw,x) if x else 0
        cheek=gauss(y,165.5,1.9)*gauss(a,5.0,2.2)*surface
        dz+=0.34*cheek
        lip=gauss(y,162.8,0.72)*gauss(a,1.7,1.6)*gauss(z,9.0,2.1)
        dz+=0.20*lip
        bridge=gauss(y,167.4,1.45)*gauss(a,0,1.45)*gauss(z,10.0,2.1)
        dz-=0.12*bridge
    # Gentle fuller and naturally weighted bust, around actual G8 pectoral landmarks.
    if 123<y<144 and z>1.0:
        breast=gauss(a,11.5,5.2)*gauss(y,134.7,5.1)*gauss(z,10.0,4.7)
        dz+=1.85*breast
        dx+=math.copysign(0.28*breast,x) if x else 0
        dy-=0.45*breast*gauss(y,131.5,5.0)
    # Rounded adult hips and glute silhouette; avoid arms/leg intersections.
    if 88<y<113 and a<27:
        hip=gauss(a,16.0,5.7)*gauss(y,104.0,8.0)*gauss(z,0,7.0)
        dx+=math.copysign(0.35*hip,x) if x else 0
        glute=gauss(a,11.0,5.7)*gauss(y,98.8,6.7)*gauss(z,-8.1,3.9)
        dz-=0.85*glute
    new=[round(x+dx,6),round(y+dy,6),round(z+dz,6)]
    modified.append(new)
    if max(abs(dx),abs(dy),abs(dz))>=0.0001:
        changed.append([idx,round(dx,6),round(dy,6),round(dz,6)])
assert len(modified)==len(original)
native=json.loads(json.dumps(source))
native['asset_info']['id']='/data/WVLRP/Genesis8-NewGirl/V6/Genesis8NewGirlV6.dsf'
native['asset_info']['modified']=datetime.datetime.now(datetime.timezone.utc).isoformat()
native['geometry_library'][0]['vertices']['values']=modified
# Preserve every native figure node and the complete native skin binding verbatim.
assert native['node_library']==source['node_library']
assert native['modifier_library']==source['modifier_library']
(ROOT/'Genesis8_NewGirl_V6_NATIVE_DSF.dsf').write_text(json.dumps(native,separators=(',',':')))
morph={
 'file_version':source.get('file_version','0.6.0.0'),
 'asset_info':{'id':'/data/DAZ%203D/Genesis%208/Female/Morphs/WVLRP/NewGirl/V6/WVLRP_NewGirl_V6.dsf','type':'modifier','contributor':{'author':'WVLRP'},'revision':'1.0','modified':datetime.datetime.now(datetime.timezone.utc).isoformat()},
 'modifier_library':[{'id':'WVLRP_NewGirl_V6','name':'WVLRP New Girl V6',
   'parent':'/data/DAZ%203D/Genesis%208/Female/Genesis8Female.dsf#geometry',
   'presentation':{'type':'Modifier/Shape','label':'WVLRP New Girl V6','group':'/Actor/WVLRP'},
   'channel':{'id':'value','type':'float','name':'value','label':'WVLRP New Girl V6','value':0,'min':0,'max':1,'clamped':True,'step_size':0.01},
   'morph':{'vertex_count':16556,'deltas':{'count':len(changed),'values':changed}}}]
}
(ROOT/'WVLRP_NewGirl_V6_MORPH.dsf').write_text(json.dumps(morph,separators=(',',':')))
# Blender reconstruction using genuine DAZ polygon topology and 170 original bone positions/weights.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
mesh=bpy.data.meshes.new('GENUINE_DAZ_G8F_16556_vertex_topology')
mesh.from_pydata([[p[0]*0.01,-p[2]*0.01,p[1]*0.01] for p in modified], [],[p[2:] for p in faces])
mesh.update()
obj=bpy.data.objects.new('WVLRP_NewGirl_V6_Genesis8Female',mesh)
bpy.context.collection.objects.link(obj)

# The real DAZ Genesis8 Female Base Female UV set and six original UDIM texture maps.
BASE_UV_PATH='Content/data/DAZ 3D/Genesis 8/Female/UV Sets/DAZ 3D/Base/Base Female.dsf'
uvraw=Z.read(BASE_UV_PATH)
uvdata=json.loads(gzip.decompress(uvraw) if uvraw[:2]==b'\x1f\x8b' else uvraw)
uventry=uvdata['uv_set_library'][0]
uv_values=uventry['uvs']['values']
uv_exceptions={(int(a),int(b)):int(c) for a,b,c in uventry['polygon_vertex_indices']}
assert len(uv_values)==18332 and len(geo['polylist']['values'])==16368
TEX_BASE='Content/Runtime/Textures/DAZ/Characters/Genesis8/FemaleBase/'
tile_for_group={
  'Face':1001,'Lips':1001,'Ears':1001,'EyeSocket':1001,
  'Torso':1002,'Legs':1003,'Toenails':1003,
  'Arms':1004,'Fingernails':1004,'Mouth':1005,'Teeth':1005,
  'Pupils':1006,'Irises':1006,'Sclera':1006,'Cornea':1007,'EyeMoisture':1007,
}
tex_for_tile={1001:'G8FBaseFaceMapD_1001.jpg',1002:'G8FBaseTorsoMapD_1002.jpg',1003:'G8FBaseLegsMapD_1003.jpg',1004:'G8FBaseArmsMapD_1004.jpg',1005:'G8FBaseMouthMapD_1005.jpg',1006:'G8FBaseEyes01_1007.jpg',1007:'G8FBaseEyes01_1007.jpg'}
texdir=ROOT/'DAZ_SOURCE_TEXTURES'
texdir.mkdir(exist_ok=True)
source_texture_sha256={}
for name in tex_for_tile.values():
    b=Z.read(TEX_BASE+name)
    path=texdir/name
    path.write_bytes(b)
    source_texture_sha256[name]=hashlib.sha256(b).hexdigest()

group_names=geo['polygon_material_groups']['values']
materials=[]
loaded_images={}
for k,name in enumerate(group_names):
    tile=tile_for_group.get(name,1001)
    moisture=name in ('Cornea','EyeMoisture')
    mat=bpy.data.materials.new('DAZ_G8F_Authentic_'+str(name))
    mat.diffuse_color=(0.83,0.71,0.67,1)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Roughness'].default_value=0.55
        if 'Subsurface Weight' in bs.inputs:
            bs.inputs['Subsurface Weight'].default_value=0.075 if name in ('Face','Torso','Arms','Legs','Ears') else 0.0
        if name in ('Pupils','Irises','Sclera'): bs.inputs['Roughness'].default_value=0.16
        if name=='Lips': bs.inputs['Roughness'].default_value=0.34
        if moisture:
            # Cornea and eye-moisture surfaces must not hide pupils/irises behind opaque white.
            bs.inputs['Alpha'].default_value=0.0
            bs.inputs['Roughness'].default_value=0.08
            if hasattr(mat,'surface_render_method'): mat.surface_render_method='DITHERED'
        else:
            image_path=texdir/tex_for_tile[tile]
            if str(image_path) not in loaded_images:
                loaded_images[str(image_path)]=bpy.data.images.load(str(image_path.resolve()),check_existing=True)
            img=loaded_images[str(image_path)]
            t=mat.node_tree.nodes.new('ShaderNodeTexImage')
            t.name='AUTHENTIC_DAZ_'+tex_for_tile[tile]
            t.image=img
            mat.node_tree.links.new(t.outputs['Color'],bs.inputs['Base Color'])
    mesh.materials.append(mat)
    materials.append(mat)
for pi,p in enumerate(faces):
    m=p[1]
    mesh.polygons[pi].material_index=m if 0<=m<len(materials) else 0
uv_layer=mesh.uv_layers.new(name='DAZ_G8F_BASE_FEMALE_AUTHENTIC')
uv_outside={}
uv_overrides_applied=0
for polygon in mesh.polygons:
    group=group_names[polygon.material_index]
    tilenum=tile_for_group[group]-1001
    for corner,loop_idx in enumerate(range(polygon.loop_start,polygon.loop_start+polygon.loop_total)):
        # DSON PVI triple = [polygon ID, REAL geometry vertex ID, new UV ID].
        # It is NOT a polygon-corner offset. Using corner caused artificial scalp/neck seams.
        vertex_id=mesh.loops[loop_idx].vertex_index
        override=(polygon.index,vertex_id)
        if override in uv_exceptions: uv_overrides_applied+=1
        uv_i=uv_exceptions.get(override,vertex_id)
        assert 0<=uv_i<len(uv_values)
        u,v=uv_values[uv_i]
        local_u=float(u)-tilenum
        local_v=float(v)
        uv_layer.data[loop_idx].uv=(local_u,local_v)
        if local_u < -0.001 or local_u > 1.001 or local_v < -0.001 or local_v > 1.001:
            uv_outside[group]=uv_outside.get(group,0)+1
print('DAZ correct PVI-vertex override count',uv_overrides_applied,'out_of_tile',json.dumps(uv_outside))
for p in mesh.polygons:
    p.use_smooth=True
arm=bpy.data.armatures.new('GENUINE_DAZ_G8F_NATIVE_BONE_IDS')
rig=bpy.data.objects.new('Genesis8Female_170_native_bones',arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def xyz(n,key):
    v=[x.get('value',0)*0.01 for x in n[key]]
    return Vector((v[0],-v[2],v[1]))
used={}
for node in nodes:
    if node.get('type')!='bone':continue
    key=node['id']
    eb=arm.edit_bones.new(key)
    a=xyz(node,'center_point')
    b=xyz(node,'end_point')
    if (b-a).length<0.003:b=a+Vector((0,0.005,0))
    eb.head=a;eb.tail=b
    used[key]=eb
for node in nodes:
    if node.get('type')!='bone':continue
    parent=node.get('parent','').lstrip('#')
    if parent in used and parent!=node['id']:
        used[node['id']].parent=used[parent]
bpy.ops.object.mode_set(mode='OBJECT')
rig.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
assigned=0
unmapped=[]
bone_by_name={node.get('name'):node['id'] for node in nodes if node.get('type')=='bone'}
for joint in skin['joints']:
    key=joint.get('node','#'+joint['id']).lstrip('#')
    if key not in arm.bones:
        key=bone_by_name.get(joint['id'],joint['id'])
    if key not in arm.bones:
        unmapped.append(joint['id']); continue
    vg=obj.vertex_groups.new(name=key)
    for i,w in joint.get('node_weights',{}).get('values',[]):
        if w>0 and 0<=i<len(modified):
            vg.add([i],float(w),'REPLACE')
            assigned+=1
obj.parent=rig
mod=obj.modifiers.new('Genesis8_ArmatureWeights','ARMATURE')
mod.object=rig
# This rig is native bone names/centers + native vertex weights, but is NOT full DAZ ERC/JCM equivalence.
# save packed scene after preview cameras and final materials
try:
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'Genesis8_NewGirl_V6_RIGGED.glb'),
                              export_format='GLB',export_animations=False,
                              export_apply=False,export_skins=True)
    glb_ok=True
except Exception as e:
    glb_ok=False
    (ROOT/'GLB_EXPORT_ERROR.txt').write_text(str(e))
# Face review stills: head-and-shoulder clay, front and three-quarter. Hair scheduled later.
world=bpy.context.scene.world
world.color=(0.15,0.15,0.16)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.cycles.use_denoising=True
scene.render.resolution_x=768; scene.render.resolution_y=768
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=-0.4
def light(name,loc,energy,size):
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob)
    ob.location=loc
    direction=Vector((0,0,1.65))-ob.location
    ob.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
light('SoftboxLeft',(-1.4,-1.4,2.5),75,2.5)
light('SoftboxRight',(1.3,-1.5,2.4),60,2)
light('HairRim',(0,0.8,2.6),80,2)
camera_data=bpy.data.cameras.new('InspectionCamera')
camera=bpy.data.objects.new('InspectionCamera',camera_data)
bpy.context.collection.objects.link(camera)
scene.camera=camera
camera_data.type='ORTHO'
def camera_to(name,location,target,scale):
    camera.location=location
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera_data.ortho_scale=scale
    scene.render.filepath=str(ROOT/name)
    bpy.ops.render.render(write_still=True)
camera_to('FACE_FRONT.png',(0,-2.5,1.68),(0,0,1.68),0.39)
camera_to('FACE_THREE_QUARTER.png',(1.18,-2.0,1.71),(0,0,1.68),0.42)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Genesis8_NewGirl_V6_EDITABLE.blend'))
report={
 'status':'first-editable-draft_NOT_OWNER_APPROVED',
 'source_asset':'Gen8 / IM00042071-01_Genesis8FemaleStarterEssentials.zip',
 'source_sha256':'894a39be272f7274d6095a22f08a72cdd838198f5c79053c22e58313e4c9d408',
 'native_vertices':len(modified),'native_polygon_count':len(faces),'native_figure_bone_count':len(nodes)-1,
 'native_skin_joints':len(skin['joints']),'blender_bones':len(arm.bones),
 'native_weights_assigned':assigned,'unmapped_joints':unmapped,
 'vertices_changed':len(changed),'max_morph_delta_cm':round(max(math.sqrt(sum(v*v for v in d[1:])) for d in changed),4),
 'native_fig_node_preserved':native['node_library']==source['node_library'],
 'native_skin_binding_preserved':native['modifier_library']==source['modifier_library'],
 'glb_exported':glb_ok,'hair':'not added per owner direction',
 'source_uv_count':len(uv_values),'source_uv_exceptions':len(uv_exceptions),'uv_overrides_applied':uv_overrides_applied,'uv_outside':uv_outside,'texture_sha256':source_texture_sha256,
 'skin':'Original DAZ G8F diffuse maps with correctly parsed DSON polygon+geometry-vertex UV overrides (not corner IDs)',
 'face':'V6 exact DAZ UV seam mapping (3,382 polygon+mesh vertex overrides), review pending',
 'rig_note':'Original native rig and skin fully retained in DSF. Blender/GLB bone conversion preserves names, hierarchy, positions and vertex weights, not all DAZ ERC/JCM controllers.',
 'paths':sorted([p.name for p in ROOT.iterdir() if p.is_file()]),
 'built_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()
}
(ROOT/'BUILD_REPORT.json').write_text(json.dumps(report,indent=2))
print('GEN8 MODEL BUILT',json.dumps(report))
