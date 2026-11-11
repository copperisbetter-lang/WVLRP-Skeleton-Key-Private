#!/usr/bin/env python3
"""Build six REAL texture-and-shade choices in the owner's original KoreanFemale GLB.
No generated 2D character, no changes to native rig, morphs, body or clothing.
Additional material dependencies are loaded lazily in offline Three.js viewer.
Usage: python six_skin_options_game_ready_v4.py KoreanFemale_Original_NativeFBX.glb output_V4.glb
"""
import copy,hashlib,io,json,struct,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter

assert len(sys.argv) in (3,4)
src,dest=map(Path,sys.argv[1:3])
raw=src.read_bytes()
assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
pos=12;parts=[]
while pos<len(raw):
 size,kind=struct.unpack_from('<II',raw,pos);pos+=8
 parts.append((kind,raw[pos:pos+size]));pos+=size
assert len(parts)==2 and parts[0][0]==0x4e4f534a and parts[1][0]==0x004e4942
J=json.loads(parts[0][1]);BIN=bytearray(parts[1][1])
assert len(J.get('skins',[])) and len(J['skins'][0]['joints'])==101
materials={m['name']:i for i,m in enumerate(J['materials'])}
regions=['Std_Skin_Head_Pbr','Std_Skin_Body_Pbr','Std_Skin_Arm_Pbr','Std_Skin_Leg_Pbr']
assert all(k in materials for k in regions)
unchanged={k:json.dumps(J.get(k,[]),sort_keys=True) for k in ['meshes','nodes','skins','accessors','animations']}
originalMaterials=len(J['materials'])
originalImages=len(J.get('images',[]))
def sha(data):return hashlib.sha256(data).hexdigest()
def read_tex(texidx):
 img=J['images'][J['textures'][texidx]['source']]
 assert img.get('mimeType') in ('image/jpeg','image/png') and 'bufferView' in img
 bv=J['bufferViews'][img['bufferView']]
 return bytes(BIN[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])
def store_photo(im,name,source_tex):
 stream=io.BytesIO()
 im.save(stream,'JPEG',quality=92,subsampling=0,optimize=True)
 data=stream.getvalue()
 while len(BIN)%4:BIN.append(0)
 offset=len(BIN);BIN.extend(data)
 while len(BIN)%4:BIN.append(0)
 bv=len(J['bufferViews'])
 J['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(data)})
 imageidx=len(J['images'])
 J['images'].append({'name':name,'mimeType':'image/jpeg','bufferView':bv})
 texidx=len(J['textures'])
 tex={'source':imageidx}
 old_sampler=J['textures'][source_tex].get('sampler')
 if old_sampler is not None:tex['sampler']=old_sampler
 J['textures'].append(tex)
 return texidx,len(data),sha(data)
# Intentionally distinct texture presets and shades. Real source photo maps
# remain the underlying skin data, enhanced, not replaced by fake AI faces.
profiles=[
 {'id':'natural','label':'01 · Natural Detail','tone':'Neutral skin, fine detail','rgb':[1.0,1.0,1.0],'offset':[1.5,.8,.2],'details':1.15,'freckles':.20,'roughness':.78},
 {'id':'fair','label':'02 · Fair Porcelain','tone':'Lighter/cool-cream, refined pores','rgb':[1.095,1.075,1.065],'offset':[1.0,1.2,2.0],'details':1.10,'freckles':.15,'roughness':.80},
 {'id':'rose','label':'03 · Rose & Freckles','tone':'Subtle pink tones and freckles','rgb':[1.035,.985,.985],'offset':[3.3,.35,.4],'details':1.32,'freckles':2.8,'roughness':.79},
 {'id':'warm','label':'04 · Warm Honey','tone':'Warm natural mid-tone','rgb':[1.015,.965,.88],'offset':[5.0,2.0,-.5],'details':1.30,'freckles':.6,'roughness':.77},
 {'id':'golden','label':'05 · Sun-Kissed Gold','tone':'Golden warmer complexion','rgb':[.975,.88,.78],'offset':[5.5,2.6,.3],'details':1.52,'freckles':1.35,'roughness':.76},
 {'id':'bronze','label':'06 · Deep Bronze','tone':'Rich bronze skin with visible pores','rgb':[.83,.715,.62],'offset':[5.5,2.7,1.0],'details':1.55,'freckles':.50,'roughness':.75},
]
assert len(profiles)==6 and len({p['id'] for p in profiles})==6
# One 1280px original photographic image per skin zone, from actual 3D
# model. Optional procedural freckle/roughness microdetail is reproducible.
photographs={}
for region in regions:
 mat=J['materials'][materials[region]]
 bc=mat['pbrMetallicRoughness']['baseColorTexture']
 im=Image.open(io.BytesIO(read_tex(bc['index']))).convert('RGB')
 # Korean character is original FBX; in some CC exports only low-res or
 # gray placeholder albedos survive. In that case use the owner's distinct
 # genuine Ellah photo atlas, BUT ONLY after proving exact UV correspondence.
 if min(im.size)<512 or np.asarray(im.resize((128,128)).convert('RGB')).reshape(-1,3).std(axis=0).mean()<7:
  assert len(sys.argv)==4,("This original Korean skin is a placeholder and requires the owner's real photo skin donor",region,im.size)
  donor=Path(sys.argv[3]).read_bytes()
  assert donor[:4]==b'glTF'
  num=struct.unpack_from('<I',donor,12)[0]
  D=json.loads(donor[20:20+num])
  bd=donor[20+num+8:]
  dmat={m['name']:i for i,m in enumerate(D['materials'])}
  donorname=region.replace('_Pbr','')
  assert donorname in dmat,donorname
  dmt=D['materials'][dmat[donorname]]
  dtexid=dmt['pbrMetallicRoughness']['baseColorTexture']['index']
  di=D['images'][D['textures'][dtexid]['source']]
  dbv=D['bufferViews'][di['bufferView']]
  dimage=bd[dbv.get('byteOffset',0):dbv.get('byteOffset',0)+dbv['byteLength']]
  def uvset(scene,binary,midx):
   result=set()
   for mesh in scene['meshes']:
    for prim in mesh['primitives']:
     if prim.get('material')!=midx or 'TEXCOORD_0' not in prim['attributes']:continue
     accessor=scene['accessors'][prim['attributes']['TEXCOORD_0']]
     v=scene['bufferViews'][accessor['bufferView']]
     assert accessor['componentType']==5126 and accessor['type']=='VEC2'
     start=v.get('byteOffset',0)+accessor.get('byteOffset',0)
     arr=np.frombuffer(binary,dtype=np.float32,offset=start,count=accessor['count']*2).reshape(-1,2)
     result.update(map(tuple,np.round(arr,4)))
   return result
  original_uv=uvset(J,BIN,materials[region])
  donor_uv=uvset(D,bd,dmat[donorname])
  jaccard=len(original_uv&donor_uv)/max(1,len(original_uv|donor_uv))
  print('KOREAN_ORIGINAL_PLACEHOLDER_REAL_PHOTO_DONOR_UV_CHECK',region,im.size,'jaccard',jaccard,flush=True)
  assert jaccard>.98,('Do NOT transfer donor atlas: incompatible real native UVs',region,jaccard)
  im=Image.open(io.BytesIO(dimage)).convert('RGB')
  assert min(im.size)>=512,(region,im.size)
  print('KOREAN_RECOVERED_NATURAL_COLOR_PHOTO_FROM_UV_MATCHED_OWNED_SOURCE',region,im.size,flush=True)
 else:
  print('KOREAN_NATIVE_ORIGINAL_SKIN_PHOTOGRAPH',region,im.size,flush=True)
 photographs[region]=(np.asarray(im,dtype=np.uint8),bc['index'])
print('ORIGINAL_SOURCE_PHOTO_SIZES',{n:photographs[n][0].shape for n in regions},flush=True)
rng=np.random.default_rng(2437001)
for pidx,profile in enumerate(profiles):
 profile['materialIndices']={}
 profile['originalPhotographicSource']=True
 profile['proceduralTextureMicrodetail']=True
 for ri,region in enumerate(regions):
  pix,origtex=photographs[region]
  h,w,_=pix.shape
  rgb=pix.astype(np.float32)
  luma=rgb[...,0]*.299+rgb[...,1]*.587+rgb[...,2]*.114
  # Retain existing eyes/lips/shadows & texture UV islands, apply treatment
  # mostly to appropriate skin-colored photographic pixels.
  mid=np.clip((luma-29)/58,0,1)*np.clip((249-luma)/44,0,1)
  smooth_mask=np.asarray(Image.fromarray(np.uint8(mid*255),'L').filter(ImageFilter.GaussianBlur(1.5)),dtype=np.float32)/255.
  rngone=np.random.default_rng(4169+pidx*83+ri*337)
  # Multiply hue/chroma and tone gently, leave untouched low-L areas.
  scale=np.asarray(profile['rgb'],dtype=np.float32).reshape(1,1,3)
  offsets=np.asarray(profile['offset'],dtype=np.float32).reshape(1,1,3)
  toned=rgb+(rgb*(scale-1)+offsets)*smooth_mask[...,None]
  # Skin detail is genuinely different per choice: pores and fine tonal
  # variations, mixed with detail from original photographic skin maps.
  highpass=rgb-np.asarray(Image.fromarray(pix,'RGB').filter(ImageFilter.GaussianBlur(1.6)),dtype=np.float32)
  amount=float(profile['details'])
  # 0.75px-scale natural fine grain, 25px irregularity, faint freckle spots.
  fine=rngone.normal(0,1.75*amount,(h,w)).astype(np.float32)
  tiny=rngone.normal(0,1,(max(1,h//6),max(1,w//6))).astype(np.float32)
  tiny=np.asarray(Image.fromarray(tiny,'F').resize((w,h),Image.Resampling.BILINEAR),dtype=np.float32)
  tiny=(tiny/(tiny.std()+1e-5))*(.65*amount)
  texture=(fine+tiny)*smooth_mask
  toned+=highpass*(.10+.22*amount)*smooth_mask[...,None]
  toned[...,0]+=texture*.9
  toned[...,1]+=texture*.64
  toned[...,2]+=texture*.47
  # Character skin flecks, not polka dots. Very low density, softened,
  # mildly red-brown with no added shape or painted-on face landmarks.
  density=float(profile['freckles'])
  if density>0:
   points=rngone.random((h,w))<(density*.00028)
   spots=Image.fromarray(np.uint8(points)*255,'L').filter(ImageFilter.GaussianBlur(.8))
   weight=(np.asarray(spots,dtype=np.float32)/100)*smooth_mask
   toned[...,0]-=weight*.4
   toned[...,1]-=weight*3.3
   toned[...,2]-=weight*5.7
  outimg=Image.fromarray(np.uint8(np.clip(toned,0,255)),'RGB')
  newtex,length,digest=store_photo(outimg,'KOREAN_FEMALE_SIX_SKINS_'+profile['id']+'_'+region,origtex)
  newmat=copy.deepcopy(J['materials'][materials[region]])
  newmat['name']='KR6_'+profile['id']+'_'+region
  pbr=newmat['pbrMetallicRoughness']
  pbr['baseColorTexture']['index']=newtex
  pbr['baseColorFactor']=[1,1,1,1]
  # Use original photographic normals and PBR roughness from prior V3.
  # Set roughness factor to meaningfully alter satin/matte character.
  pbr['roughnessFactor']=float(profile['roughness'])
  pbr['metallicFactor']=0.0
  matidx=len(J['materials'])
  J['materials'].append(newmat)
  profile['materialIndices'][region]=matidx
  print('KOREAN_FEMALE_ACTUAL_SKIN_IMAGE_OPTION',pidx+1,profile['id'],region,'bytes',length,'sha',digest,flush=True)
 assert set(profile['materialIndices'])==set(regions)
for k,val in unchanged.items():
 assert json.dumps(J.get(k,[]),sort_keys=True)==val,('Original model was modified',k)
assert len(J['materials'])==originalMaterials+24
assert len(J['images'])==originalImages+24
J['asset'].setdefault('extras',{})['gatorSixOriginalSkinOptions']={
 'version':1,'originalModelSourceSHA256':sha(raw),
 'sourceBase':'KoreanFemale_Original_NativeFBX (original owner uploaded 3D figure)',
 'regions':regions,
 'profiles':profiles,
 'originalFaceRigGeometryClothingMorphsAnimationsUnchanged':True,
 'photoUVAtlasesNotNewCharacterRenders':True,
 'skinOptionsAreArtisticallyProcessedFromOriginalPhotoSkin':True,
 'ownerApprovalPending':True
}
J['buffers'][0]['byteLength']=len(BIN)
txt=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode()
txt+=b' '*(-len(txt)%4)
glb=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(txt)+8+len(BIN)))
glb.extend(struct.pack('<II',len(txt),0x4e4f534a));glb.extend(txt)
glb.extend(struct.pack('<II',len(BIN),0x004e4942));glb.extend(BIN)
assert len(glb)==struct.unpack_from('<I',glb,8)[0]
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_bytes(glb)
qa={'sourceSHA256':sha(raw),'newSHA256':sha(glb),'sourceBytes':len(raw),'outputBytes':len(glb),
    'preservedRigJoints':101,'preservedOriginalMeshesAndMorphs':True,'preservedOriginalClothing':True,
    '6OriginalPhotographicSkinTextureOptions':[{'name':p['label'],'id':p['id'],'materialIndices':p['materialIndices']} for p in profiles],
    'faceBodyOutfitUnchanged':True,'ownerVisualApproval':False}
dest.with_suffix('.json').write_text(json.dumps(qa,indent=2))
print('KOREAN_FEMALE_ACTUAL_SIX_SKIN_TEXTURE_PRESETS_GLB_BUILT',dest,len(glb),sha(glb),flush=True)
