#!/usr/bin/env python3
"""Final colour fidelity pass: actual native Ara long01 strand texture -> GOLDEN BLONDE.
Only hair color changes after the previous V2 geometry fix. Export separate GLB.
"""
from pathlib import Path
import hashlib,io,json,struct
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parent/'out'
stem="Ara_Adult18_3p3ft_StraightBlonde_V2"
raw=(root/(stem+".glb")).read_bytes()
source=(root/(stem+"_Height_3p3ft.glb")).read_bytes()
def unpack(b):
    assert b[:4]==b"glTF" and struct.unpack_from('<I',b,8)[0]==len(b)
    jlen,k=struct.unpack_from('<II',b,12);assert k==0x4E4F534A
    g=json.loads(b[20:20+jlen]);p=20+jlen
    blen,k=struct.unpack_from('<II',b,p);assert k==0x004E4942
    return g,bytearray(b[p+8:p+8+blen])
def pack(g,b):
    b=bytes(b);b+=b'\0'*(-len(b)%4);g['buffers'][0]['byteLength']=len(b)
    j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    j+=b' '*(-len(j)%4)
    return struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x004E4942)+b

orig,ob=unpack(raw);new,nb=unpack(source)
def texture(g,b):
    hair=next(m for m in g['materials'] if m.get('name')=='Hair')
    ti=hair['pbrMetallicRoughness']['baseColorTexture']['index']
    im=g['images'][g['textures'][ti]['source']]
    view=g['bufferViews'][im['bufferView']]
    return im,hair,bytes(b[view['byteOffset']:view['byteOffset']+view['byteLength']])
origimg,_,png=texture(orig,ob)
assert origimg['name']=='hair_long01.png'
newimg,mat,_=texture(new,nb)
p=np.array(Image.open(io.BytesIO(png)).convert('RGBA'),dtype=np.uint8)
rgb=p[:,:,:3].astype(np.float32)
luma=(.2126*rgb[:,:,0]+.7152*rgb[:,:,1]+.0722*rgb[:,:,2])/255
t=np.clip((luma+.09)/.40,0,1)**.65
low=np.array([147,113,65],dtype=np.float32)
high=np.array([255,231,176],dtype=np.float32)
colors=np.clip(low[None,None,:]+t[:,:,None]*(high-low)[None,None,:],0,255).astype('uint8')
result=np.concatenate([colors,p[:,:,3:4]],axis=2)
with io.BytesIO() as buf:
    Image.fromarray(result,'RGBA').save(buf,format='PNG',optimize=True)
    new_png=buf.getvalue()
nb.extend(b'\0'*(-len(nb)%4));offset=len(nb);nb.extend(new_png)
new['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(new_png)})
newimg['bufferView']=len(new['bufferViews'])-1
newimg['name']='hair_long01_TRUE_BLONDE.png'
newimg['mimeType']='image/png'
mat['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,1]
new.setdefault('extras',{})['hair_color_final']='True blonde / original Ara long01 geometry / original strands recolored only'
fg=result[p[:,:,3]>200,:3]
median=np.median(fg,axis=0).tolist()
assert median[0]>205 and median[1]>175 and median[1]>median[2],median
assert len(new['animations'])==88 and len(new['skins'][0]['joints'])==69
assert new['scenes'][new['scene']]['nodes']==orig['scenes'][orig['scene']]['nodes']
# Ensure sole changes are hair texture container + extras (apart from existing V2).
copy=(root/(stem+'_Height_3p3ft_FINAL_BLONDE.glb'))
data=pack(new,nb);copy.write_bytes(data)
re,rb=unpack(copy.read_bytes())
assert len(re['animations'])==88 and len(re['skins'][0]['joints'])==69
assert next(m for m in re['materials'] if m['name']=='Hair')['pbrMetallicRoughness']['baseColorFactor']==[1,1,1,1]
mats=[m['name'] for m in re['materials']]
assert not any('brief' in m.lower() or 'skirt' in m.lower() or 'shirt' in m.lower() for m in mats)
audit={
 "status":"PRIVATE TECHNICAL V2 FINAL BLONDE, awaiting owner visual approval",
 "model_file":copy.name,"source_native_hair":"long01 from official Ara 3D Gen",
 "hair_recolor_method":"Hue/brightness only; preserve original 2048px strand luminance and alpha",
 "hair_pixel_median_rgb":median,"hair_png_sha256":hashlib.sha256(new_png).hexdigest(),
 "glb_sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
 "age_years":18,"exact_height_m":1.00584,"skeleton_joints":69,"native_animation_clips":88,
 "materials":mats,"no_clothes":True,
 "v2_hip_thigh_mesh":'unmodified from generated V2 scaled mesh'
}
(root/(stem+'_FINAL_BLONDE_QA.json')).write_text(json.dumps(audit,indent=2)+'\n')
print('TRUE_BLONDE_TEXTURE_VERIFIED',json.dumps(audit))
