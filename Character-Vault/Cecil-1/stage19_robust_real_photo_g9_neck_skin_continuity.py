"""Dad Stage19: smooth photographic skin-tone continuity of ACTUALLY VISIBLE native G9 neck, rejecting Stage18 mottled UV projection.
Stage17 direct depth raster proved G9 body is in front at 2,453 / 2,456
neck-overlap pixels. Stage14–16 edits to occluded scan couldn't be seen.
Stage17 ribbon created angular-folding patch and is REJECTED; not input here.
Start exact verified Stage16 GLB. Keep authentic scan head/UV/material/weights
untouched; color-match *visible* genuine G9 head+neck photo material to actual
scanned Dad photographic UV samples, and locally lower genuine G9 right
rear body lip toward source scan up to 6mm. No extra collar geometry at all.
"""
from pathlib import Path
import io,base64,collections,hashlib,json,math,re,struct
import numpy as np
from PIL import Image
ROOT=Path('/tmp/dad18-input');OUT=Path('/tmp/dad18-out');OUT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'Dad_Stage16_Right_Shoulder_Local_Mesh_Fit.glb'
TPL=ROOT/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
SOURCE_SHA='09d11b5ea6e640bb47d8686e35715119d732d802de685104f29a1f943f7f1303'
TPL_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
def sha(b):return hashlib.sha256(b).hexdigest()
b=SRC.read_bytes();assert sha(b)==SOURCE_SHA and b[:4]==b'glTF'
jlen=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+jlen])
offset=20+jlen+8;assert b[offset-4:offset]==b'BIN\x00'
binary=bytearray(b[offset:])
assert len(g['skins'][0]['joints'])==138 and len(g['meshes'])==2
fmt={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def get(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 dtype,unit=fmt[a['componentType']];n=N[a['type']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',unit*n)
 return np.array(np.ndarray((a['count'],n),dtype=dtype,buffer=binary,offset=off,strides=(stride,unit)))
def put(arr,typ):
 a=np.ascontiguousarray(arr,dtype='<f4');assert a.ndim==2 and a.shape[1]==N[typ]
 while len(binary)%4:binary.append(0)
 start=len(binary);binary.extend(a.tobytes())
 g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':a.nbytes,'target':34962})
 desc={'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':5126,'count':len(a),'type':typ}
 if typ=='VEC3':desc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
 g['accessors'].append(desc);return len(g['accessors'])-1
def teximage(mat):
 tidx=g['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']['index']
 image=g['images'][g['textures'][tidx]['source']]
 view=g['bufferViews'][image['bufferView']]
 return Image.open(io.BytesIO(bytes(binary[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]))).convert('RGB')
def photo(im,uv):
 u,v=[float(x)%1 for x in uv]
 rgb=np.array(im.getpixel((int(u*(im.width-1)),int((1-v)*(im.height-1)))),dtype='f8')/255
 return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
def smooth(a,b,x):
 q=np.clip((x-a)/(b-a),0,1)
 return q*q*(3-2*q)
scan=g['meshes'][0]['primitives'][0]
sp=get(scan['attributes']['POSITION'])
st=get(scan['attributes']['TEXCOORD_0'])
sf=get(scan['indices']).reshape(-1,3)
scan_tex=teximage(scan['material'])
active=np.unique(sf.ravel())
p=sp[active].astype('f8')
radius=np.sqrt(p[:,0]**2+p[:,2]**2)
mask=(p[:,1]>1.48)&(p[:,1]<1.61)&(radius>.022)&(radius<.23)
active=active[mask];sc=sp[active].astype('f8')
assert len(active)>200
# Color sampled from actual PHOTO pixels on source TRIANGLES in the original
# existing Dad scan; target map will never be a guessed flat neck color.
sc_colors=np.array([photo(scan_tex,st[i]) for i in active],dtype='f8')
# Stage19 UV-nearest-per-vertex color sampling made a mottled pale/green rear patch.
# Correct with one statistically robust REAL photographic Dad lower-neck skin tone.
region_skin=(sc[:,1]>1.506)&(sc[:,1]<1.592)&(sc[:,2]<.09)&(np.abs(sc[:,0])<.17)
samples=sc_colors[region_skin]
valid=(samples[:,0]>.21)&(samples[:,1]>.10)&(samples[:,2]>.065)&(samples[:,0]>samples[:,1]*1.13)&(samples[:,1]>samples[:,2]*1.025)
assert np.count_nonzero(valid)>=30,('cannot safely sample Dad original neck color',np.count_nonzero(valid))
NECK_DAD_COLOR=np.median(samples[valid],axis=0)
assert NECK_DAD_COLOR[0]>NECK_DAD_COLOR[1]>NECK_DAD_COLOR[2]
print('DAD_REAL_ORIGINAL_PHOTO_NECK_MEDIAN_LINEAR_RGB',NECK_DAD_COLOR.tolist(),'samples',int(valid.sum()),flush=True)
def closest_skin(q):
 d2=np.sum((sc-q)**2,axis=1)
 inds=np.argpartition(d2,min(5,len(d2)-1))[:5]
 weight=1/(.000022+d2[inds])
 col=(sc_colors[inds]*weight[:,None]).sum(axis=0)/weight.sum()
 k=int(inds[np.argmin(d2[inds])])
 return col,sc[k],math.sqrt(float(d2[k]))
stats=[];total_colors=0;total_moved=0;maxshift=0
original_scan_mesh=json.dumps(g['meshes'][0],sort_keys=True)
for pi,pr in enumerate(g['meshes'][1]['primitives']):
 if pr.get('material') not in (5,6):continue
 a=pr['attributes']
 if not all(k in a for k in ('POSITION','TEXCOORD_0')):continue
 pos=get(a['POSITION']);uv=get(a['TEXCOORD_0'])
 # Keep authentic G9 photographic diffuse material and original skin map.
 img=teximage(pr['material'])
 # One global donor-based tonal correction per real G9 image map; preserve
 # high-frequency pores/photographic detail and prevent random color islands.
 original_neck_colors=[photo(img,uv[j]) for j,v in enumerate(pos) if 1.45<float(v[1])<1.545 and math.hypot(float(v[0]),float(v[2]))<.176]
 assert len(original_neck_colors)>10,('no actual G9 neck image samples',pr['material'])
 OLD_G9_NECK_COLOR=np.median(np.array(original_neck_colors),axis=0)
 GLOBAL_GAIN=np.clip(NECK_DAD_COLOR/np.maximum(OLD_G9_NECK_COLOR,.035),.66,1.28)
 print('STAGE19_ACTUAL_NATIVE_G9_MATERIAL_NECK_GAIN',pr['material'],GLOBAL_GAIN.tolist(),flush=True)
 changed_color=[];newpos=np.array(pos,copy=True)
 local_c=0;local_m=0;dists=[]
 original_color=get(a['COLOR_0']) if 'COLOR_0' in a else np.ones((len(pos),4),dtype='f4')
 for i,q0 in enumerate(pos):
  x,y,z=[float(w) for w in q0]
  base=np.array(original_color[i],dtype='f8')
  r=math.hypot(x,z)
  region=smooth(1.432,1.527,y)*(1-smooth(.17,.235,r))
  region*=smooth(.015,.055,r)
  if region<.001:
   changed_color.append(base);continue
  target,nearest,d=closest_skin(np.array([x,y,z],dtype='f8'))
  proximity=1-smooth(.025,.095,d)
  influence=region*proximity
  if influence<.004:
   changed_color.append(base);continue
  dists.append(d)
  # Uniform photo-derived gain *preserves* genuine G9 native photograph
  # instead of imprinting unrelated lower scanned photo fragments.
  factor=1+(GLOBAL_GAIN-1)*influence
  updated=base.copy();updated[:3]*=factor
  changed_color.append(updated)
  if np.max(np.abs(factor-1))>.012:
   local_c+=1
  # Actual physical right-side overlap correction on NATIVE VISIBLE G9
  # rather than repeating invisible scanned vertex changes.
  right=smooth(.034,.078,-x)*(1-smooth(.126,.200,-x))
  rear=smooth(.015,.083,-z)
  top=smooth(1.494,1.537,y)
  geo_weight=right*rear*top*proximity
  if geo_weight>.02 and y>1.47:
   diff=min(0.,float(nearest[1])-y)
   dy=max(-.0065,diff*geo_weight)
   if dy<-.00018:
    newpos[i,1]+=dy
    local_m+=1;maxshift=max(maxshift,-dy)
 color=np.asarray(changed_color,dtype='f4')
 if local_c:
  a['COLOR_0']=put(color,'VEC4')
  total_colors+=local_c
 if local_m:
  a['POSITION']=put(newpos,'VEC3')
  total_moved+=local_m
 stats.append({'body_primitive':pi,'material':pr.get('material'),'original_vertices':len(pos),
   'color_adapted':local_c,'actual_visible_g9_positions_adjusted':local_m,
   'near_scan_median_m':round(float(np.median(dists)),4) if dists else None,
   'original_photo_neck_global_gain_linear_RGB':GLOBAL_GAIN.tolist()})
print('DAD_STAGE19_VISIBLE_REAL_G9_BODY_ADAPT',stats,flush=True)
assert total_colors>=50,('did not color-correct actual visible G9',total_colors)
assert json.dumps(g['meshes'][0],sort_keys=True)==original_scan_mesh,'original scanned face geometry changed'
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
binary.extend(b'\0'*((-len(binary))%4))
g['buffers'][0]['byteLength']=len(binary)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
jb+=b' '*((-len(jb))%4)
length=12+8+len(jb)+8+len(binary)
out=struct.pack('<4sII',b'glTF',2,length)+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(binary),b'BIN\x00')+binary
assert len(out)==length
verify=json.loads(out[20:20+struct.unpack_from('<I',out,12)[0]])
assert len(verify['meshes'])==2 and len(verify['skins'][0]['joints'])==138
model='Dad_Stage19_Visible_G9_Neck_Surface_SkinBlend.glb'
(OUT/model).write_bytes(out)
temp=TPL.read_bytes();assert sha(temp)==TPL_SHA
html=temp.decode()
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
match=re.search(pat,html,re.S);assert match
html=html[:match.start(2)]+base64.b64encode(out).decode()+html[match.end(2):]
html,n=re.subn(r'<title>.*?</title>','<title>Dad Stage19 true visible original photo neck skin adaptation</title>',html,count=1,flags=re.S|re.I);assert n
html,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
 '<h1>DAD STAGE19 - VISIBLE G9 NECK SURFACE REPAIR</h1>',html,count=1,flags=re.S|re.I);assert n
cleanup="""<script>
document.addEventListener('DOMContentLoaded',()=>{for(const el of document.querySelectorAll('p,small,footer')){if(/Yan V8|Jennie V5|Charm Hair/i.test(el.textContent||''))el.textContent='Dad Stage19: visible neck/head scan fit QA. No shirt; not final.';}});
</script><style>@media(max-width:760px){h1{font-size:17px!important;margin:8px!important}button{min-height:38px!important;padding:6px 7px!important;font-size:13px!important}}</style>"""
at=html.lower().rfind('</body>');assert at>0
html=html[:at]+cleanup+html[at:]
viewer='Dad_Stage19_Visible_G9_Neck_Repair_3D_Viewer.html'
(OUT/viewer).write_text(html,encoding='utf8')
match=re.search(pat,html,re.S)
assert match and sha(base64.b64decode(''.join(match.group(2).split())))==sha(out)
qa={
'version':'Stage19 physical native G9 exposed surface and actual original Dad photo adaptation',
'input_stage16_sha256':SOURCE_SHA,'genuine_native_G9_bone_count':138,
'true_exposed_G9_photo_texture_tone_matched_to_robust_Dad_original_photo_neck_median':True,
'scan_face_chin_beard_original_vertex_coordinates_UVs_photo_materials_untouched':True,
'no_synthetic_patch_mesh':True,'shirt_added':False,
'visible_G9_vertices_color_corrected':total_colors,
'visible_G9_right_rear_vertices_physically_moved':total_moved,
'max_native_G9_vertical_shift_mm':round(maxshift*1000,3),
'body_primitive_audit':stats,
'dad_original_neck_median_photo_rgb_linear':NECK_DAD_COLOR.tolist(),
'neck_is_topologically_welded':False,'human_visual_seam_approval':False,
'headturn_human_approval':False,'owner_samsung_acceptance':False,
'new_model':model,'model_bytes':len(out),'model_sha256':sha(out),
'viewer':viewer,'viewer_bytes':(OUT/viewer).stat().st_size,
'viewer_sha256':sha((OUT/viewer).read_bytes())
}
(OUT/'STAGE19_SMOOTH_VISIBLE_G9_NECK_QA.json').write_text(json.dumps(qa,indent=2))
print('STAGE19_VISIBLE_G9_COLOR_AND_PHYSICAL_MESH_REPAIR_BUILT',json.dumps(qa),flush=True)
