#!/usr/bin/env python3
"""Preserve original rigged FBX woman and add source-photo realistic skin from
owner-provided Ellah CC3 texture atlas ONLY after GameReady native UV equivalence is verified.
Never alter anatomy, armature, face morphs, clothing, or animation channels.
Usage: python3 apply_game_ready_photo_skin.py GameReady_Original_NativeFBX.glb Ellah_Apose_NativeFBX.glb GameReady_NaturalSkin_V2.glb
"""
import io,sys,json,struct,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
RAW,SKIN,OUT=map(Path,sys.argv[1:4])
FIELDS=('Std_Skin_Head','Std_Skin_Body','Std_Skin_Arm','Std_Skin_Leg')
def sha(d):return hashlib.sha256(d).hexdigest()
def unpack(p):
 data=p.read_bytes()
 if data[:4]!=b'glTF' or struct.unpack_from('<I',data,8)[0]!=len(data):
  raise ValueError('Not a valid original glTF2 source '+str(p))
 pos=12;parts=[]
 while pos<len(data):
  n,kind=struct.unpack_from('<II',data,pos);pos+=8
  parts.append((kind,data[pos:pos+n]));pos+=n
 assert len(parts)==2 and parts[0][0]==0x4e4f534a and parts[1][0]==0x004e4942
 return json.loads(parts[0][1]),bytearray(parts[1][1]),data
T,TB,original=unpack(RAW)
D,DB,donor=unpack(SKIN)
assert len(T['skins'][0]['joints'])>=90
def material_index(J):
 return {o['name']:i for i,o in enumerate(J['materials'])}
tm=material_index(T);dm=material_index(D)
for key in FIELDS:
 assert key in tm and key in dm,('Matching skin material is missing',key)
def image_at(J,B,mname):
 mat=J['materials'][material_index(J)[mname]]
 ti=mat['pbrMetallicRoughness']['baseColorTexture']['index']
 image=J['images'][J['textures'][ti]['source']]
 bv=J['bufferViews'][image['bufferView']]
 raw=bytes(B[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])
 return image,raw
def array(J,B,index):
 a=J['accessors'][index];v=J['bufferViews'][a['bufferView']]
 dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}.get(a['type'])
 comp={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}.get(a['componentType'])
 if dims is None or comp is None:raise ValueError('Unsupported accessor')
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 arr=np.frombuffer(B,dtype=comp,offset=off,count=a['count']*dims).reshape(-1,dims)
 return arr.copy()
def uv_map(J,B,name):
 idx=material_index(J)[name]
 coords=[]
 for mesh in J['meshes']:
  for primitive in mesh['primitives']:
   if primitive.get('material')!=idx:continue
   if 'TEXCOORD_0' not in primitive['attributes']:continue
   tex=array(J,B,primitive['attributes']['TEXCOORD_0'])
   if 'indices' in primitive:
    indices=array(J,B,primitive['indices']).ravel().astype(int)
    tex=tex[indices]
   coords.append(tex)
 assert coords,('No real UV mesh for material',name)
 return np.concatenate(coords,axis=0)
assessment={}
for key in FIELDS:
 a=uv_map(T,TB,key)
 b=uv_map(D,DB,key)
 # Compare source UV occupancy independent of FBX vertex ordering, pose
 # transforms or triangle winding. Actual original body is CC3 base topology.
 # Character Creator body skin material UVs can reside in UDIM tile 1002+
 # (u > 1); using 0..1 falsely produces EMPTY histograms despite EXACT
 # matching original UV corner sets. Use shared actual finite bounds instead.
 uv_min=np.minimum(a.min(axis=0),b.min(axis=0))-0.0001
 uv_max=np.maximum(a.max(axis=0),b.max(axis=0))+0.0001
 assert np.isfinite(uv_min).all() and np.isfinite(uv_max).all()
 bounds=((float(uv_min[0]),float(uv_max[0])),(float(uv_min[1]),float(uv_max[1])))
 hista=np.histogram2d(a[:,0],a[:,1],bins=72,range=bounds)[0]
 histb=np.histogram2d(b[:,0],b[:,1],bins=72,range=bounds)[0]
 an=hista/(np.sum(hista)+1e-10);bn=histb/(np.sum(histb)+1e-10)
 overlap=float(np.minimum(an,bn).sum())
 # Compare unique UV corner sets: stronger than histogram match.
 set_a=set(map(tuple,np.round(a.astype(np.float64),4)))
 set_b=set(map(tuple,np.round(b.astype(np.float64),4)))
 union=len(set_a|set_b)
 jaccard=float(len(set_a&set_b)/union) if union else 0.
 skin_img,photo=image_at(D,DB,key)
 im=Image.open(io.BytesIO(photo)).convert('RGB')
 sample=np.asarray(im.resize((96,96)),dtype=np.float32).reshape(-1,3)
 chroma=float(np.mean(np.std(sample,axis=0)))
 levels=np.mean(sample,axis=0).round(1).tolist()
 assessment[key]={'target_uv_vertices':len(a),'donor_uv_vertices':len(b),
  'uv_histogram_overlap':round(overlap,5),'uv_corner_jaccard':round(jaccard,5),
  'donor_img_size':im.size,'donor_rgb_mean':levels,
  'donor_pixel_std':round(chroma,3)}
 print('REAL_GAME_READY_SOURCE_SKIN_UV_MATCH',key,assessment[key],flush=True)
 assert overlap>.89 and jaccard>.78,('UV mismatch; do NOT put mismatched skin on model',key,overlap,jaccard)
 assert chroma>8.,('Skin donor is another gray/pale placeholder',key,chroma)
# Add the original photo texture bytes to the target GLB, leaving original
# rig, head shapes, original animation data and geometry completely unchanged.
img_ids={}
for key in FIELDS:
 targetMat=T['materials'][tm[key]]
 texid=targetMat['pbrMetallicRoughness']['baseColorTexture']['index']
 target_img_index=T['textures'][texid]['source']
 assert target_img_index not in img_ids.values(),('Unexpected alias between skin images',key)
 img_ids[key]=target_img_index
 im,photo=image_at(D,DB,key)
 while len(TB)%4:TB.append(0)
 offset=len(TB)
 TB.extend(photo)
 view_idx=len(T['bufferViews'])
 T['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(photo)})
 T['images'][target_img_index]['bufferView']=view_idx
 T['images'][target_img_index]['mimeType']=im['mimeType']
 T['images'][target_img_index]['name']='OWNER_SOURCE_PHOTOGRAPHIC_ELLAH_'+key
 T['images'][target_img_index].pop('uri',None)
 T['materials'][tm[key]]['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,1]
 print('ACTUAL_PHOTO_TEXTURE_REPLACED_IN_3D',key,len(photo),'hash',sha(photo),flush=True)
while len(TB)%4:TB.append(0)
T['buffers'][0]['byteLength']=len(TB)
T['asset'].setdefault('extras',{})['photographicSkinRepaired']={
 'originalFigure':'GameReady_Original original real rigged FBX model',
 'sourceOwnedOriginalSkin':'Ellah_Apose genuine original owner uploaded Character Creator real skin diffuse atlas',
 'mappedCC3BodyRegions':list(FIELDS),'unchangedGeometryRigFacialMorphsClothingAndAnimations':True,
 'originalTargetGLBSHA256':sha(original),'ownerEllahSourceGLBSHA256':sha(donor),
 'UVmatching':assessment,'skinCommercialLicenseNotVerified':True,
 'noFakeGeneratedDiffuse':True,'originalWhiteSkinPlaceholdersReplaced':True}
out_j=json.dumps(T,separators=(',',':'),ensure_ascii=False).encode('utf-8')
out_j+=b' '*(-len(out_j)%4)
result=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(out_j)+8+len(TB)))
result+=struct.pack('<II',len(out_j),0x4e4f534a)+out_j
result+=struct.pack('<II',len(TB),0x004e4942)+TB
assert len(result)==struct.unpack_from('<I',result,8)[0]
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_bytes(result)
qa={'figureSource':'GameReady original FBX','skinSource':'Ellah original FBX owner-uploaded natural skin',
 'realFigureGLBSHA':sha(original),'realSkinDonorGLBSHA':sha(donor),'realSkinnedGLBSHA':sha(result),
 'originalRigJointCount':len(T['skins'][0]['joints']),
 'originalMeshesCount':len(T['meshes']),'originalClipsCount':len(T.get('animations',[])),
 'sourceSkinMaterialUVChecks':assessment,'figureUnmodifiedApartFromFourOriginalPhotoTextures':True,
 'ownerPhoneVisualAcceptance':False}
OUT.with_suffix('.json').write_text(json.dumps(qa,indent=2))
print('GAME_READY_ACTUAL_PHOTO_SKIN_GLB_BUILT',OUT,OUT.stat().st_size,qa['realSkinnedGLBSHA'],flush=True)
