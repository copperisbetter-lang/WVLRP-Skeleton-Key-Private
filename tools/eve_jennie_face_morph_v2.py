#!/usr/bin/env python3
"""Eve clone -> Jennie face V2: noticeable 3D head/face shape changes.
Uses the original Eve V0 GLB and the user's exact SHA-verified portrait reference.
No image generation, no flat face sticker, no alterations to original Eve.
A single angled photo cannot give precise 3D facial measurements, therefore
this is a human-guided experimental anatomical approximation, not automatic
photo reconstruction.
"""
import pathlib, hashlib, struct, json, math, base64
root=pathlib.Path('Character-Vault/Eve-JennieFace-Experiment')
original=root/'V0/Eve_JennieFace_V0_ORIGINAL_CLONE.glb'
photo=pathlib.Path('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg')
outdir=root/'V2'
outdir.mkdir(parents=True, exist_ok=True)
result=outdir/'Eve_Clone_Jennie_FaceMorph_V2.glb'
sha_orig='ba6987bb14815e6e74f1d453cf8f4afc13442ce6d56c95db86f5dc423eb7b2a6'
sha_photo='732c6d5a4f322f4018a1ef907a42b89f442e349c4abf85beb4f4f19723ed8c65'
assert hashlib.sha256(original.read_bytes()).hexdigest()==sha_orig,'Eve original V0 clone changed!'
assert hashlib.sha256(photo.read_bytes()).hexdigest()==sha_photo,'Jennie photo changed!'
buf=bytearray(original.read_bytes())
assert buf[:4]==b'glTF'
length,chunk=struct.unpack_from('<I4s',buf,12)
assert chunk==b'JSON'
gltf=json.loads(buf[20:20+length])
bin_head=20+length
blob_len,chunk2=struct.unpack_from('<I4s',buf,bin_head)
assert chunk2==bytes((66,73,78,0))
bin_offset=bin_head+8
assert len(gltf['skins'][0]['joints'])==101
assert len(gltf['meshes'][0]['primitives'][0]['targets'])==148
p0=gltf['meshes'][0]['primitives'][0]
accessor=gltf['accessors'][p0['attributes']['POSITION']]
assert accessor['count']==4354 and accessor['type']=='VEC3' and accessor['componentType']==5126
view=gltf['bufferViews'][accessor['bufferView']]
start=bin_offset+view.get('byteOffset',0)+accessor.get('byteOffset',0)
stride=view.get('byteStride',12)
assert stride>=12
def gauss(x,c,w):
    return math.exp(-.5*((x-c)/w)**2)
def sig(x):
    return 1./(1.+math.exp(-min(25,max(-25,x))))
def sculpt(x,y,z):
    """Body mesh primitive 0 includes Eve's true skinned face.
    Coordinates from measured Eve mesh: eyes at y=.996, x=+/-.025;
    mouth y=.951; chin y=.921, nose bridge y=.984.
    Scale the cheek/jaw proportions much more than V1 while smoothly
    tapering influence to zero at hairline and neck."""
    if not (.891<y<1.061) or z<.003:
        return x,y,z
    side=1. if x>=0 else -1.
    ax=abs(x)
    front=sig((z-.030)/.007)
    fade_y=sig((y-.901)/.007)*sig((1.057-y)/.010)
    weight=front*fade_y
    # More youthful lower face: noticeable narrowed lower jaw (up to 7mm).
    jaw=gauss(y,.943,.025)*sig((ax-.018)/.008)
    jaw_change=-side*.0087*jaw*weight*min(1.,ax/.055)
    # Upper cheeks wider and lifted toward the eyes (4-5mm).
    cheek=gauss(y,.975,.019)*gauss(ax,.040,.019)
    cheek_dx=side*.0052*cheek*weight
    cheek_z=.0062*cheek*weight
    cheek_y=.0014*cheek*weight
    # Round and raise the chin to shorten the longer mature Eve face.
    chin=gauss(y,.927,.013)*gauss(ax,.013,.021)
    chin_dy=.0067*chin*weight
    chin_z=.0033*chin*weight
    chin_dx=-side*.0033*chin*weight
    # Petite nose in the portrait: narrow nasal bridge/tip and reduce projection.
    nose=gauss(y,.987,.019)*gauss(ax,.008,.012)*sig((z-.066)/.007)
    nose_dx=-side*.0031*nose
    nose_dz=-.0051*nose
    nose_dy=.0016*nose
    # Shorter, softer and slightly narrower lips.
    mouth=gauss(y,.951,.009)*gauss(ax,.019,.019)*sig((z-.055)/.008)
    mouth_dx=-side*.0028*mouth
    mouth_dy=.0016*mouth
    mouth_dz=.0008*mouth
    # Brow/eye plane: open the upper eyelid plane, subtly raise brow peak.
    brow=gauss(y,1.020,.012)*gauss(ax,.026,.019)*weight
    brow_dy=.0026*brow
    # Soft full "baby face" contours over frontal cheeks only;
    # make the mouth and nose region perceptibly different in close view.
    bridge=gauss(y,1.006,.027)*gauss(ax,.025,.018)*weight
    return (x+jaw_change+cheek_dx+chin_dx+nose_dx+mouth_dx,
            y+cheek_y+chin_dy+nose_dy+mouth_dy+brow_dy,
            z+cheek_z+chin_z+nose_dz+mouth_dz+.0014*bridge)
modified=0
max_change=0.
sum_sq=0.
changed_region_counts={'cheek':0,'jaw_chin':0,'nose':0,'other':0}
original_xyz=bytearray()
bounds_min=[float('inf')]*3
bounds_max=[-float('inf')]*3
for i in range(accessor['count']):
    at=start+i*stride
    xyz=struct.unpack_from('<fff',buf,at)
    original_xyz.extend(struct.pack('<fff',*xyz))
    new=sculpt(*xyz)
    distance=math.dist(xyz,new)
    if distance>2e-7:
        modified+=1
        max_change=max(max_change,distance)
        sum_sq+=distance*distance
        if .954<xyz[1]<.988:changed_region_counts['cheek']+=1
        elif xyz[1]<.954:changed_region_counts['jaw_chin']+=1
        elif .988<xyz[1]<1.025:changed_region_counts['nose']+=1
        else:changed_region_counts['other']+=1
        struct.pack_into('<fff',buf,at,*new)
    for j in range(3):
        bounds_min[j]=min(bounds_min[j],new[j])
        bounds_max[j]=max(bounds_max[j],new[j])
assert modified>1500
assert 0.008<max_change<.018,('change strength',max_change)
# Accessor min and max may not be exceeded: this keeps GLB metadata valid.
for axis in range(3):
    assert bounds_min[axis]>=accessor['min'][axis]-2e-6,('min',axis,bounds_min[axis],accessor['min'][axis])
    assert bounds_max[axis]<=accessor['max'][axis]+2e-6,('max',axis,bounds_max[axis],accessor['max'][axis])
result.write_bytes(buf)
hash_result=hashlib.sha256(buf).hexdigest()
assert hash_result!=sha_orig and len(buf)==len(original.read_bytes())
assert hashlib.sha256(original.read_bytes()).hexdigest()==sha_orig
orig_pos_b64=base64.b64encode(original_xyz).decode('ascii')
(outdir/'EVE_ORIGINAL_HEAD_4354_FLOATS.b64').write_text(orig_pos_b64)
report={
 'character':'Eve original exact clone, separate Jennie facial-likeness experiment',
 'photo_reference':str(photo),'photo_sha256':sha_photo,
 'original_sha256':sha_orig,'v2_model_sha256':hash_result,
 'source_glb_bytes':len(buf),'morphed_head_mesh':'Mesh.001 primitive 0',
 'head_vertices':accessor['count'],'modified_head_vertices':modified,
 'max_displacement_mm':round(max_change*1000,2),
 'rms_displacement_mm':round(math.sqrt(sum_sq/modified)*1000,2),
 'region_counts':changed_region_counts,
 'nose_slimmed':True,'lower_face_shortened':True,'cheeks_rounded':True,'jaw_tapered':True,
 'brow_adjusted':True,'original_face_position_payload_base64_chars':len(orig_pos_b64),
 'source_original_preserved':True,'original_101_bone_skin_preserved':True,
 'original_148_face_expression_morph_targets_preserved':True,
 'source_body_outside_head_preserved':True,
 'reference_fit_is_approximate_not_exact':True,
 'owner_visual_approval':False}
(outdir/'MORPH_REPORT.json').write_text(json.dumps(report,indent=2))
print('EVE_JENNIE_V2_REAL_MORPH',json.dumps(report))
