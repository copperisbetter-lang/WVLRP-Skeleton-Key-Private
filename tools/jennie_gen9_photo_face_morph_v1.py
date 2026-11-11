#!/usr/bin/env python3
"""Genuine Genesis 9 custom morph: Jennie photo-referenced face, NONDESTRUCTIVE.

Adds a real sixth, independently adjustable glTF POSITION morph target to the
owner's actual 138-joint DAZ Genesis 9 GLB. The original GLB, UVs, materials,
five existing morphs, rig, original source and Jennie photo are NOT altered.

This is a sculpt of the head based on visible proportions of ONE angled
portrait, not a scan of the person's 3D head or automatic Face Transfer.
SickleYield 200 G9 pack is NOT embedded because its download is not verified
to be among the owner's source files.
"""
import pathlib,math,hashlib,struct,json,collections
P=pathlib.Path
SRC=P('/tmp/jennie-g9-source/NewG9_3FT_FlatNeutralSource_V1.glb')
PHOTO=P('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg')
PHOTO2=P('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Portrait_Capture_Original_20261111.jpg')
OUT=P('Character-Vault/Jennie-Gen9/PhotoFace-V1')
OUT.mkdir(parents=True,exist_ok=True)
print('JENNIE_PHOTO_ACTUAL',len(PHOTO.read_bytes()),hashlib.sha256(PHOTO.read_bytes()).hexdigest())
assert hashlib.sha256(PHOTO.read_bytes()).hexdigest()=='732c6d5a4f322f4018a1ef907a42b89f442e349c4abf85beb4f4f19723ed8c65','Wrong Jennie face photograph'
print('JENNIE_PHOTO_2_ACTUAL',len(PHOTO2.read_bytes()),hashlib.sha256(PHOTO2.read_bytes()).hexdigest())
assert hashlib.sha256(PHOTO2.read_bytes()).hexdigest()=='256d96d3fdf180bb030fefca7dd33fef3b430db320ee0008f9f4940c7ad6b007','Wrong second Jennie photo'
original=SRC.read_bytes()
oldhash=hashlib.sha256(original).hexdigest()
assert oldhash=='ed54d21c560a9abd53e0d432b0f6d39a71c3313c2c3ccfa1c222c5190d1b6873'
assert original[:4]==b'glTF'
jlen,kind=struct.unpack_from('<I4s',original,12)
assert kind==b'JSON'
gltf=json.loads(original[20:20+jlen])
binst=20+jlen
blen,bin_kind=struct.unpack_from('<I4s',original,binst)
assert bin_kind==b'BIN\x00'
binary=bytearray(original[binst+8:binst+8+blen])
assert len(gltf['skins'])==1 and len(gltf['skins'][0]['joints'])==138
mesh=gltf['meshes'][0]
assert len(mesh['primitives'])==7,('Expected 7 texture variants',len(mesh['primitives']))
assert all(len(p.get('targets',[]))==5 for p in mesh['primitives'])
def gauss(value,mean,sigma):
    return math.exp(-0.5*((value-mean)/sigma)**2)
def sigmoid(q):
    q=min(32.,max(-32.,q))
    return 1./(1.+math.exp(-q))
def face_delta(x,y,z):
    """Real source 1.8m Genesis 9 physical coordinates.
    Existing G9 eyes: y around 1.693, x +/-0.025, z .065-.10.
    Jennie reference: full cheeks, rounded/short youthful lower face,
    smaller straight nose, softer tapered jaw, full smooth forehead.
    The portrait is 3/4 view, so changes stay deliberately symmetrical.
    """
    if y<1.495 or y>1.805 or z<-.010 or abs(x)>.14:return (0.,0.,0.)
    sx=1 if x>=0 else -1
    ax=abs(x)
    # Gradually fade out influence toward back of skull, ears, neck.
    frontal=sigmoid((z-.041)/.010)
    smooth_top=sigmoid((1.784-y)/.010)
    smooth_bottom=sigmoid((y-1.505)/.014)
    gate=frontal*smooth_top*smooth_bottom
    # Broader upper cheeks, with visible forward cheek pads.
    cheek=gauss(y,1.655,.034)*gauss(ax,.048,.026)*gate
    # Youthful smaller lower jaw and chin.
    lower=gauss(y,1.595,.039)*gauss(ax,.057,.032)*gate
    chin=gauss(y,1.555,.025)*gauss(ax,.016,.025)*gate
    # Slim straight nose; photo has a narrow bridge and petite tip.
    nose=gauss(y,1.649,.032)*gauss(ax,.013,.014)*sigmoid((z-.075)/.013)
    # Softer slight fullness around lips, narrower mouth corners.
    lips=gauss(y,1.608,.014)*gauss(ax,.022,.021)*sigmoid((z-.065)/.010)
    # Eyebrow arch and upper face widen slightly; leave separate eyeballs
    # anchored so no eye/lash alignment break is introduced.
    forehead=gauss(y,1.734,.031)*gauss(ax,.066,.033)*gate
    dx=sx*(.0058*cheek-.0092*lower-.0048*chin-.0029*nose-.0022*lips+.0026*forehead)
    dy=.0021*cheek+.0067*chin+.0008*nose+.0014*lips
    dz=.0076*cheek+.0032*chin-.0044*nose+.0019*lips
    return dx,dy,dz
def pos_bytes(prim):
    a=gltf['accessors'][prim['attributes']['POSITION']]
    assert a['componentType']==5126 and a['type']=='VEC3' and a['count']==25772
    b=gltf['bufferViews'][a['bufferView']]
    base=b.get('byteOffset',0)+a.get('byteOffset',0)
    stride=b.get('byteStride',12)
    return b''.join(binary[base+stride*i:base+stride*i+12] for i in range(a['count']))
hashcache={}
report_parts=[]
modified_total=0
changed_count=0
maximum=0.0
sum_squared=0.
for prim_i,prim in enumerate(mesh['primitives']):
    base=pos_bytes(prim)
    signature=hashlib.sha256(base).hexdigest()
    if signature in hashcache:
        accessor_idx, stats=hashcache[signature]
    else:
        modified=0;sum2=0.;peak=0.
        deltas=bytearray(len(base))
        for i in range(25772):
            x,y,z=struct.unpack_from('<fff',base,i*12)
            dx,dy,dz=face_delta(x,y,z)
            dist=math.sqrt(dx*dx+dy*dy+dz*dz)
            if dist>5e-7:
                modified+=1;sum2+=dist*dist;peak=max(peak,dist)
                struct.pack_into('<fff',deltas,i*12,dx,dy,dz)
        assert modified>600, ('No meaningful source-head vertices found',modified)
        # New accessor is a bona fide glTF morph-target POSITION attribute.
        while len(binary)%4:binary.append(0)
        offset=len(binary)
        binary.extend(deltas)
        viewid=len(gltf['bufferViews'])
        gltf['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(deltas)})
        accessor_idx=len(gltf['accessors'])
        gltf['accessors'].append({'bufferView':viewid,'componentType':5126,'count':25772,'type':'VEC3',
          'min':[-peak,-peak,-peak],'max':[peak,peak,peak]})
        stats=dict(modified=modified,rms_mm=math.sqrt(sum2/modified)*1000,peak_mm=peak*1000)
        hashcache[signature]=(accessor_idx,stats)
        modified_total+=modified
        changed_count+=1;maximum=max(maximum,peak);sum_squared+=sum2
    prim['targets'].append({'POSITION':accessor_idx})
    report_parts.append({'material_variant':prim_i,'source_position_sha256':signature,'new_morph_accessor':accessor_idx,'modified_vertices':stats['modified']})
assert maximum>.006 and maximum<.026,maximum
# Extend the source model's five existing morph weights by one new V1 weight.
source_weights=mesh.get('weights',[0.]*5)
assert len(source_weights)==5,source_weights
mesh['weights']=[float(w) for w in source_weights]+[1.]
mesh.setdefault('extras',{})
existing_names=mesh['extras'].get('targetNames',[])
if len(existing_names)!=5:
    existing_names=['Genesis9_SourceMorph_'+str(i+1) for i in range(5)]
mesh['extras']['targetNames']=existing_names+['JENNIE_PHOTO_FACE_V1']
for node in gltf.get('nodes',[]):
    if node.get('mesh')==0 and 'weights' in node:
        assert len(node['weights'])==5
        node['weights'].append(1.)
gltf['buffers'][0]['byteLength']=len(binary)
# Pack byte-correct glTF 2.0 GLB. Original data chunks kept intact, extras
# added only for new custom shape, explicitly preserving rig/skin/morph 0-4.
jsonraw=json.dumps(gltf,separators=(',',':'),ensure_ascii=False).encode('utf-8')
jsonraw+=b' ' *((-len(jsonraw))%4)
binary+=b'\0'*((-len(binary))%4)
new_total=12+8+len(jsonraw)+8+len(binary)
newglb=struct.pack('<4sII',b'glTF',2,new_total)+struct.pack('<I4s',len(jsonraw),b'JSON')+jsonraw+struct.pack('<I4s',len(binary),b'BIN\x00')+bytes(binary)
assert len(newglb)==new_total
newpath=OUT/'Jennie_Genesis9_PhotoFace_V1_138Bone_Morph.glb'
newpath.write_bytes(newglb)
report={
 'name':'Jennie Genesis9 photo-guided custom editable 3D facial morph V1',
 'status':'experimental, owner QA pending',
 'real_g9_source':SRC.name,'source_sha256':oldhash,
 'source_bones':138,'source_mesh_vertex_count':25772,
 'original_existing_morph_targets_preserved':5,
 'new_custom_morph_name':'JENNIE_PHOTO_FACE_V1',
 'new_face_morph_default_weight':1.0,
 'owner_reference_photo_sha256':hashlib.sha256(PHOTO.read_bytes()).hexdigest(),
 'owner_second_reference_photo_sha256':hashlib.sha256(PHOTO2.read_bytes()).hexdigest(),
 'source_owned_originals_untouched':True,
 'modified_skin_or_body_textures':False,
 'source_five_morph_weights':source_weights,
 'new_model':str(newpath),'new_sha256':hashlib.sha256(newglb).hexdigest(),'size_bytes':len(newglb),
 'unique_material_geometry_variants':changed_count,'peak_head_morph_mm':round(maximum*1000,2),
 'moved_vertices_per_variant':report_parts,
 'method':'manually photo-guided anatomically localized 3D morph on real original DAZ G9; NOT automated face transfer',
 'sickleyield_free_200_applied':False,
 'why_not_sickleyield':'SY 200 source pack was not found among verified private repository or releases',
 'visual_acceptance':False,'license_for_public_distribution_verified':False
}
assert newpath.read_bytes()[:4]==b'glTF'
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==oldhash
(OUT/'MORPH_REPORT.json').write_text(json.dumps(report,indent=2))
print('JENNIE_REAL_G9_PHOTO_MORPH_OK',json.dumps(report)[:14000])
