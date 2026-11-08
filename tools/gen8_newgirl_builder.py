#!/usr/bin/env python3
"""WVLRP New Girl V2, derived ONLY from the owner's verified DAZ Genesis 8 source.
Native DSF copy preserves DAZ nodes, geometry topology, and original SkinBinding.
Blender is a review/export interchange, not a claim of 1:1 DAZ pose-controller parity.
"""
import bpy, math, json, zipfile, gzip, pathlib, datetime, hashlib, os, sys
from mathutils import Vector
ROOT=pathlib.Path('Character-Vault/Genesis8-NewGirl/V2')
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
native['asset_info']['id']='/data/WVLRP/Genesis8-NewGirl/V2/Genesis8NewGirlV2.dsf'
native['asset_info']['modified']=datetime.datetime.now(datetime.timezone.utc).isoformat()
native['geometry_library'][0]['vertices']['values']=modified
# Preserve every native figure node and the complete native skin binding verbatim.
assert native['node_library']==source['node_library']
assert native['modifier_library']==source['modifier_library']
(ROOT/'Genesis8_NewGirl_V2_NATIVE_DSF.dsf').write_text(json.dumps(native,separators=(',',':')))
morph={
 'file_version':source.get('file_version','0.6.0.0'),
 'asset_info':{'id':'/data/DAZ%203D/Genesis%208/Female/Morphs/WVLRP/NewGirl/V2/WVLRP_NewGirl_V2.dsf','type':'modifier','contributor':{'author':'WVLRP'},'revision':'1.0','modified':datetime.datetime.now(datetime.timezone.utc).isoformat()},
 'modifier_library':[{'id':'WVLRP_NewGirl_V2','name':'WVLRP New Girl V2',
   'parent':'/data/DAZ%203D/Genesis%208/Female/Genesis8Female.dsf#geometry',
   'presentation':{'type':'Modifier/Shape','label':'WVLRP New Girl V2','group':'/Actor/WVLRP'},
   'channel':{'id':'value','type':'float','name':'value','label':'WVLRP New Girl V2','value':0,'min':0,'max':1,'clamped':True,'step_size':0.01},
   'morph':{'vertex_count':16556,'deltas':{'count':len(changed),'values':changed}}}]
}
(ROOT/'WVLRP_NewGirl_V2_MORPH.dsf').write_text(json.dumps(morph,separators=(',',':')))
# Blender reconstruction using genuine DAZ polygon topology and 170 original bone positions/weights.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
mesh=bpy.data.meshes.new('GENUINE_DAZ_G8F_16556_vertex_topology')
mesh.from_pydata([[p[0]*0.01,-p[2]*0.01,p[1]*0.01] for p in modified], [],[p[2:] for p in faces])
mesh.update()
obj=bpy.data.objects.new('WVLRP_NewGirl_V2_Genesis8Female',mesh)
bpy.context.collection.objects.link(obj)
group_names=geo['polygon_material_groups']['values']
materials=[]
for k,name in enumerate(group_names):
    lower=str(name).lower()
    rgba=(0.87,0.69,0.64,1)  # pale base review shader, NOT the finished DAZ skin
    if 'lip' in lower: rgba=(0.67,0.32,0.34,1)
    if 'sclera' in lower: rgba=(0.92,0.87,0.80,1)
    if 'iris' in lower: rgba=(0.25,0.22,0.16,1)
    if 'pupil' in lower: rgba=(0.045,0.035,0.028,1)
    if 'lash' in lower: rgba=(0.12,0.09,0.08,1)
    if 'brow' in lower: rgba=(0.20,0.14,0.13,1)
    mat=bpy.data.materials.new('DAZ_MAT_'+str(name))
    mat.diffuse_color=rgba
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Base Color'].default_value=rgba
        bs.inputs['Roughness'].default_value=0.66
        if 'Subsurface Weight' in bs.inputs: bs.inputs['Subsurface Weight'].default_value=0.08
    mesh.materials.append(mat)
    materials.append(mat)
for pi,p in enumerate(faces):
    m=p[1]
    mesh.polygons[pi].material_index=m if 0<=m<len(materials) else 0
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
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Genesis8_NewGirl_V2_EDITABLE.blend'))
try:
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'Genesis8_NewGirl_V2_RIGGED.glb'),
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
 'skin':'clay REVIEW shader, authentic DAZ texture/material import not yet completed',
 'face':'draft only, front and three-quarter renders require owner approval',
 'rig_note':'Original native rig and skin fully retained in DSF. Blender/GLB bone conversion preserves names, hierarchy, positions and vertex weights, not all DAZ ERC/JCM controllers.',
 'paths':sorted([p.name for p in ROOT.iterdir() if p.is_file()]),
 'built_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()
}
(ROOT/'BUILD_REPORT.json').write_text(json.dumps(report,indent=2))
print('GEN8 MODEL BUILT',json.dumps(report))
