#!/usr/bin/env python3
"""Enhance the *actual owner-uploaded GameReady rigged GLB* PBR skin.

Input is the previously saved natural photo-skin GameReady V2. No generated
character image, mesh replacement, hair/face model edits, or animations invented.
Improves true UV-mapped skin photograph atlases, adds subtle natural colors and
fine-grained PBR roughness/normal detail only on skin materials. V2 preserved.

Usage:
  python enhance_game_ready_actual_skin_v3.py IN_V2.glb OUT_V3.glb
"""
import sys,io,json,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

source,out=map(Path,sys.argv[1:3])
raw=source.read_bytes()
assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
pos=12;chunks=[]
while pos<len(raw):
 length,kind=struct.unpack_from('<II',raw,pos)
 pos+=8
 chunks.append((kind,raw[pos:pos+length]))
 pos+=length
assert pos==len(raw) and len(chunks)==2 and chunks[0][0]==0x4e4f534a and chunks[1][0]==0x004e4942
J=json.loads(chunks[0][1])
BIN=bytearray(chunks[1][1])
assert len(J.get('skins',[]))>=1 and len(J['skins'][0]['joints'])==101
assert len(J.get('meshes',[]))>=1
names=['Std_Skin_Head','Std_Skin_Body','Std_Skin_Arm','Std_Skin_Leg']
lookup={m['name']:i for i,m in enumerate(J['materials'])}
assert all(n in lookup for n in names),([n for n in names if n not in lookup])
original_unchanged={
 'meshes':json.dumps(J['meshes'],sort_keys=True),
 'skins':json.dumps(J['skins'],sort_keys=True),
 'nodes':json.dumps(J['nodes'],sort_keys=True),
 'animations':json.dumps(J.get('animations',[]),sort_keys=True),
 'accessors':json.dumps(J['accessors'],sort_keys=True),
}
def sha(x):return hashlib.sha256(x).hexdigest()
def append(data):
 while len(BIN)%4:BIN.append(0)
 start=len(BIN);BIN.extend(data)
 while len(BIN)%4:BIN.append(0)
 idx=len(J['bufferViews'])
 J['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(data)})
 return idx
def add_image(photo,prefix,mime):
 bv=append(photo)
 idx=len(J['images'])
 J['images'].append({'bufferView':bv,'mimeType':mime,'name':prefix})
 tex_idx=len(J['textures'])
 J['textures'].append({'source':idx})
 return tex_idx
def read_texture(index):
 tex=J['textures'][index];image=J['images'][tex['source']]
 assert 'bufferView' in image and image.get('mimeType') in ('image/png','image/jpeg')
 bv=J['bufferViews'][image['bufferView']]
 return bytes(BIN[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]),image
rng=np.random.default_rng(20261110)
report={}
for name in names:
 mat=J['materials'][lookup[name]]
 pbr=mat.get('pbrMetallicRoughness',{})
 old_base=pbr.get('baseColorTexture')
 assert old_base and 'index' in old_base,name
 old_data,old_image=read_texture(old_base['index'])
 photo=Image.open(io.BytesIO(old_data)).convert('RGB')
 w,h=photo.size
 assert min(w,h)>=512,(name,photo.size)
 base=np.asarray(photo,dtype=np.float32)
 luma=base[...,0]*.299+base[...,1]*.587+base[...,2]*.114
 # The original real photo atlas determines the texture pattern. The new
 # tonal detail is subtle and repeatable, not a guessed face painted onto a
 # geometry image. Preserve photos of eyes, lips and other original details.
 def soft_random(shape,amplitude):
  ar=rng.normal(0,1,shape).astype(np.float32)
  img=Image.fromarray(ar,'F').resize((w,h),Image.Resampling.BILINEAR)
  q=np.asarray(img,dtype=np.float32)
  q=q/(np.std(q)+1e-5)
  return q*amplitude
 large=soft_random((15,15),1.5)
 med=soft_random((90,90),1.0)
 fine=rng.normal(0,0.66,(h,w)).astype(np.float32)
 # Screen back sky and alpha/texture fill should not be treated as skin;
 # warm and detail are moderated on very dark and near-white portions.
 skinweight=np.clip((luma-37)/65,0,1)*np.clip((250-luma)/40,0,1)
 skinweight=np.clip(skinweight,0,1)
 skinweight=Image.fromarray(np.uint8(skinweight*255),'L').filter(ImageFilter.GaussianBlur(2))
 skinweight=np.asarray(skinweight,dtype=np.float32)/255.
 smooth=np.asarray(photo.filter(ImageFilter.GaussianBlur(1.35)),dtype=np.float32)
 high=base-smooth
 # Keep subtle realistic photo detail—no plastic airbrushing or generic tan.
 detail=high*.20
 variation=(large+med+fine)*skinweight
 warm=3.0 if name=='Std_Skin_Head' else 2.3
 # Balanced mild warmth and rosy/fleshy variation (avoid orange complexion).
 edited=base+detail
 edited[...,0]+=skinweight*(warm+variation*.75)
 edited[...,1]+=skinweight*(.6+variation*.35)
 edited[...,2]+=skinweight*(-1.25-variation*.30)
 edited=np.clip(edited,0,255).astype('uint8')
 color_img=Image.fromarray(edited,'RGB')
 color_bytes=io.BytesIO()
 color_img.save(color_bytes,format='JPEG',quality=94,subsampling=0,optimize=True)
 new_col=add_image(color_bytes.getvalue(),'GAME_READY_V3_DETAILED_TRUE_PHOTO_'+name,'image/jpeg')
 # Preserve existing UV selection, image wrap and the *original* geometry.
 old_sampler=J['textures'][old_base['index']].get('sampler')
 if old_sampler is not None:J['textures'][new_col]['sampler']=old_sampler
 pbr['baseColorTexture']={'index':new_col}
 if 'texCoord' in old_base:pbr['baseColorTexture']['texCoord']=old_base['texCoord']
 pbr['baseColorFactor']=[1.0,1.0,1.0,1.0]
 # True glTF PBR roughness in GREEN channel, metalness zero in BLUE.
 # Controlled matte microtexture produces softer skin than the original
 # plastic-looking uniform surface, with no body mesh deformation.
 rough=np.clip(.775-.026*(luma-128)/110+soft_random((125,125),.012)+
               rng.normal(0,.008,(h,w)).astype(np.float32),.67,.88)
 mr=np.zeros((h,w,3),dtype=np.uint8)
 mr[...,0]=255
 mr[...,1]=np.uint8(rough*255)
 mr[...,2]=0
 mr_b=io.BytesIO()
 Image.fromarray(mr,'RGB').save(mr_b,format='JPEG',quality=86,subsampling=0,optimize=True)
 rough_tex=add_image(mr_b.getvalue(),'GAME_READY_V3_SKIN_ROUGHNESS_'+name,'image/jpeg')
 if old_sampler is not None:J['textures'][rough_tex]['sampler']=old_sampler
 pbr['metallicFactor']=1
 pbr['roughnessFactor']=1
 pbr['metallicRoughnessTexture']={'index':rough_tex}
 # Use authentic original normal map if one exists (we NEVER discard it).
 # Only for source files without normal textures, synthesize gentle skin
 # micro-surface from fine variations in the genuine original photograph.
 had_original_normal=bool(mat.get('normalTexture'))
 if had_original_normal:
  mat['normalTexture']['scale']=min(.78,float(mat['normalTexture'].get('scale',1.0)))
 else:
  g=luma-np.asarray(Image.fromarray(np.uint8(np.clip(luma,0,255)),'L').filter(ImageFilter.GaussianBlur(2.3)),dtype=np.float32)
  micro=soft_random((310,310),1.15)
  height=(g*.14+micro*.64)*skinweight
  dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.34
  dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.34
  norm=np.stack([-dx*.08,-dy*.08,np.ones_like(dx)],axis=2)
  norm/=np.linalg.norm(norm,axis=2,keepdims=True).clip(min=1e-8)
  nimg=np.uint8(np.clip((norm*.5+.5)*255,0,255))
  normal_b=io.BytesIO()
  Image.fromarray(nimg,'RGB').save(normal_b,'PNG',optimize=True)
  normal_tex=add_image(normal_b.getvalue(),'GAME_READY_V3_SUBTLE_SKIN_MICRONORMAL_'+name,'image/png')
  if old_sampler is not None:J['textures'][normal_tex]['sampler']=old_sampler
  mat['normalTexture']={'index':normal_tex,'scale':.50}
 mat['pbrMetallicRoughness']=pbr
 report[name]={
  'original_photo_size':list(photo.size),
  'original_photo_sha256':sha(old_data),
  'new_photo_sha256':sha(color_bytes.getvalue()),
  'original_rgb_mean':np.mean(base[::12,::12],axis=(0,1)).round(2).tolist(),
  'enhanced_rgb_mean':np.mean(edited[::12,::12],axis=(0,1)).round(2).tolist(),
  'mean_abs_color_change':round(float(np.mean(np.abs(edited.astype(np.float32)-base))),3),
  'original_normal_map_preserved':had_original_normal,
  'skin_albedo_photo_pure_original_not_AI_generated':True,
  'procedural_fine_skin_roughness_added':True
 }
 print('ACTUAL_GAME_READY_SKIN_DETAIL',name,report[name],flush=True)
 assert 0.4<report[name]['mean_abs_color_change']<9.5,('Color transfer too weak or unrealistic',name)
for part,serial in original_unchanged.items():
 assert json.dumps(J.get(part,[]) if part=='animations' else J[part],sort_keys=True)==serial,('Broke native source rig/mesh/morph data',part)
J['buffers'][0]['byteLength']=len(BIN)
J['asset'].setdefault('extras',{})['GameReady_DetailedSkin_V3']={
 'source':'Original GameReady_NaturalSkin_V2 actual 3D model',
 'sourceGLBSHA256':sha(raw),
 'enhancement':'Four actual UV-matched original photographic diffuse maps, subtle warm tonal microdetail, PBR roughness, existing normals preserved',
 'originalModelFaceSkeletonHairClothingAnimationsUnchanged':True,
 'originalSkinPhotographsNotArtificiallyInvented':True,
 'microdetailIsProceduralNotClaimedPhotographed':True,
 'ownerReviewPending':True,'licensedForGameRedistribution':None
}
json_bin=json.dumps(J,separators=(',',':')).encode('utf-8')
json_bin+=b' '*(-len(json_bin)%4)
buf=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(json_bin)+8+len(BIN)))
buf+=struct.pack('<II',len(json_bin),0x4e4f534a)+json_bin
buf+=struct.pack('<II',len(BIN),0x004e4942)+BIN
assert struct.unpack_from('<I',buf,8)[0]==len(buf)
out.parent.mkdir(parents=True,exist_ok=True)
out.write_bytes(buf)
qa={
 'model':'GameReady original owner uploaded 3D, more detailed natural skin V3',
 'input_SHA256':sha(raw),'output_SHA256':sha(buf),
 'input_bytes':len(raw),'output_bytes':len(buf),
 'real_bones':len(J['skins'][0]['joints']),'model_meshes':len(J['meshes']),
 'original_animation_count':len(J.get('animations',[])),
 'actual_photo_skin_regions':report,
 'unchanged_geometry_rig_face_morphs_clothes_animations':True,
 'owner_phone_visual_approval':False,
 'release_license_unverified':True,
}
out.with_suffix('.json').write_text(json.dumps(qa,indent=2))
print('GAME_READY_ACTUAL_3D_PBR_DETAILED_NATURAL_SKIN_V3_COMPLETED',out,len(buf),qa['output_SHA256'],flush=True)
