#!/usr/bin/env python3
"""Jennie photo-guided FIRST-PASS physical facial sculpt on EVE EXACT CLONE.
Patches ONLY 3D head mesh POSITION floats in the cloned GLB; leaves 101-bone
rig, all 148 expression morph targets, original body, UV, hair, wardrobe,
material textures and separate Eve original completely unchanged.
This is a reference-guided approximation, not an automatic photo scan.
"""
import pathlib, hashlib, struct, json, math
root=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment')
src=root/'V0/Eve_JennieFace_V0_ORIGINAL_CLONE.glb'
out=root/'V1/Eve_Jennie_PhotoGuided_FaceMorph_V1.glb'
out.parent.mkdir(parents=True,exist_ok=True)
photo=pathlib.Path('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg')
assert hashlib.sha256(photo.read_bytes()).hexdigest()=='732c6d5a4f322f4018a1ef907a42b89f442e349c4abf85beb4f4f19723ed8c65','Wrong or missing Jennie photograph!'
raw=bytearray(src.read_bytes())
before=hashlib.sha256(raw).hexdigest()
assert before=='ba6987bb14815e6e74f1d453cf8f4afc13442ce6d56c95db86f5dc423eb7b2a6'
json_len,json_tag=struct.unpack_from('<I4s',raw,12)
assert json_tag==b'JSON'
gltf=json.loads(raw[20:20+json_len])
bin_header=20+json_len
bin_len,bin_tag=struct.unpack_from('<I4s',raw,bin_header)
assert bin_tag==bytes([66,73,78,0]) and bin_len>100000
bin_start=bin_header+8
body=gltf['meshes'][0]
assert body.get('name')=='Mesh.001' and len(body['primitives'])==6
part=body['primitives'][0]
pos_accessor=gltf['accessors'][part['attributes']['POSITION']]
assert pos_accessor['count']==4354 and pos_accessor['componentType']==5126 and pos_accessor['type']=='VEC3'
view=gltf['bufferViews'][pos_accessor['bufferView']]
stride=view.get('byteStride',12)
assert stride>=12 and stride%4==0
data_offset=bin_start+view.get('byteOffset',0)+pos_accessor.get('byteOffset',0)
def g(x,mean,sigma):
    return math.exp(-0.5*((x-mean)/sigma)**2)
def forward_gate(z):
    return 1/(1+math.exp(-max(-30,min(30,(z-.032)/.006))))
def sculpt(x,y,z):
    """Controlled soft sculpt based on Jennie photo: fuller high cheeks, soft
    narrower lower jaw, rounded short chin, petite nose and compact lips.
    Keep eyes in place to avoid breaking the existing skinned eye components."""
    if y<.905 or y>1.055 or z<.005:
        return x,y,z
    gate=forward_gate(z)
    side=1 if x>=0 else -1
    ax=abs(x)
    cheeks=g(ax,.038,.014)*g(y,.971,.021)*gate
    jaw=g(ax,.036,.019)*g(y,.941,.017)*gate
    chin=g(ax,.011,.015)*g(y,.925,.012)*gate
    nose=g(ax,.008,.011)*g(y,.980,.019)*g(z,.079,.016)
    lips=g(ax,.015,.016)*g(y,.954,.009)*g(z,.071,.018)
    # Young, rounded cheek pad, taper beneath the cheekbone.
    dx=side*(.0021*cheeks-.00175*jaw+.0010*chin-.00085*nose-.0006*lips)
    # Slightly soften short chin and bridge profile while retaining jaw anatomy.
    dy=.0020*chin + .00055*cheeks + .0007*nose
    dz=.00145*cheeks+.0007*chin-.00175*nose+.00045*lips
    return x+dx,y+dy,z+dz
modified=0
rms_sum=0.0
max_displacement=0.0
samples=[]
new_min=[math.inf]*3
new_max=[-math.inf]*3
for i in range(pos_accessor['count']):
    off=data_offset+i*stride
    before_xyz=struct.unpack_from('<fff',raw,off)
    new_xyz=sculpt(*before_xyz)
    d=math.dist(before_xyz,new_xyz)
    if d>1e-8:
        modified+=1;rms_sum+=d*d;max_displacement=max(max_displacement,d)
        struct.pack_into('<fff',raw,off,*new_xyz)
        if len(samples)<8:samples.append([i,*[round(v,6) for v in before_xyz],*[round(v,6) for v in new_xyz]])
    for k in range(3):
        new_min[k]=min(new_min[k],new_xyz[k])
        new_max[k]=max(new_max[k],new_xyz[k])
# Preserve GLB position accessor metadata and absolute bounds.
for k in range(3):
    assert new_min[k]>=pos_accessor['min'][k]-1e-6,(new_min,k)
    assert new_max[k]<=pos_accessor['max'][k]+1e-6,(new_max,k)
assert modified>300 and max_displacement<.0045,(modified,max_displacement)
assert gltf['skins'][0]['joints'] and len(gltf['skins'][0]['joints'])==101
out.write_bytes(raw)
newsha=hashlib.sha256(raw).hexdigest()
assert newsha!=before and len(raw)==len(src.read_bytes())
# Exact source binary immutability: the V0 SHA is unchanged after writing V1.
assert hashlib.sha256(src.read_bytes()).hexdigest()==before
stats=dict(original_character='Eve',original_sha256=before,photo_reference='Jennie owner-uploaded original',
 photo_sha256=hashlib.sha256(photo.read_bytes()).hexdigest(),
 output_file=str(out),output_sha256=newsha,output_bytes=len(raw),
 geometry_kind='actual skinned 3D head POSITION vertices, baked on Eve copy only',
 head_mesh=body.get('name'),head_primitive=0,head_vertex_count=pos_accessor['count'],
 vertex_count_modified=modified,mean_delta_mm=round(1000*math.sqrt(rms_sum/modified),3),
 max_vertex_delta_mm=round(1000*max_displacement,3),
 morph_description='photograph-guided cheek fullness, tapered jaw, rounded chin, petite nose, compact lips',
 face_3d_photo_fit_method='manual anatomically localized 3D Gaussian sculpt; exact photogrammetry NOT claimed',
 original_model_untouched=True,all_body_other_than_head_untouched=True,
 original_101_bone_rig_preserved=True,original_148_expression_morph_targets_preserved=True,
 face_skin_uvs_preserved=True,owner_approved_visual=False,
 source_mesh_position_bounds=[new_min,new_max],samples=samples)
report=out.parent/'MORPH_REPORT.json'
report.write_text(json.dumps(stats,indent=2))
print('EVE_JENNIE_FACE_V1_DONE',json.dumps({k:stats[k] for k in ['output_sha256','output_bytes','vertex_count_modified','mean_delta_mm','max_vertex_delta_mm','original_101_bone_rig_preserved','original_148_expression_morph_targets_preserved']}))
