"""Dad Stage20: EXACT 3D PHOTO-SCAN COVERAGE reveal, not artificial patch.
From Stage17 measured back-surface diagnostic: native G9 neck is in front
of real scanned Dad skin at 2453/2456 overlap positions. Hide ONLY the
duplicating *native G9 neck* photoskin where original Dad photo surface
actually exists at the same (x,y) and within 35mm depth. True original
scanned photographic UVs/meshes unchanged, no synthetic connector material.
The body remains visible wherever scan lacks coverage; avoid Stage12 holes.
This is VISUAL layer separation; not yet watertight topology.
"""
from pathlib import Path
import base64,copy,hashlib,json,math,re,struct
import numpy as np
ROOT=Path('/tmp/dad20-source');OUT=Path('/tmp/dad20-out');OUT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'Dad_Stage16_Right_Shoulder_Local_Mesh_Fit.glb'
TPL=ROOT/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
SRC_SHA='09d11b5ea6e640bb47d8686e35715119d732d802de685104f29a1f943f7f1303'
TPL_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
def sha(b):return hashlib.sha256(b).hexdigest()
blob=SRC.read_bytes();assert sha(blob)==SRC_SHA and blob[:4]==b'glTF'
jlen=struct.unpack_from('<I',blob,12)[0];g=json.loads(blob[20:20+jlen]);off=20+jlen+8
assert blob[off-4:off]==b'BIN\x00'
b=bytearray(blob[off:]);assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
dtypes={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def get(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 fmt,unit=dtypes[a['componentType']];n=dims[a['type']]
 p=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',unit*n)
 return np.array(np.ndarray((a['count'],n),dtype=fmt,buffer=b,offset=p,strides=(stride,unit)))
def add(vals,typ='VEC4'):
 a=np.ascontiguousarray(vals,dtype='<f4')
 assert a.ndim==2 and a.shape[1]==dims[typ]
 while len(b)%4:b.append(0)
 off=len(b);b.extend(a.tobytes())
 g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':a.nbytes,'target':34962})
 g['accessors'].append({'bufferView':len(g['bufferViews'])-1,'byteOffset':0,
                       'componentType':5126,'count':len(a),'type':typ})
 return len(g['accessors'])-1
def smooth(a,z,x):
 t=np.clip((x-a)/(z-a),0,1);return t*t*(3-2*t)
scan=g['meshes'][0]['primitives'][0]
sp=get(scan['attributes']['POSITION']);sf=get(scan['indices']).reshape(-1,3)
# Separate true visible photogrammetry front and rear surfaces of exact source.
X=np.linspace(-.23,.23,241);Y=np.linspace(1.44,1.59,151)
rear=np.full((len(Y),len(X)),np.inf,'f4')
front=np.full_like(rear,-np.inf)
for tri in sf:
 p=sp[tri,:].astype('f8')
 if max(p[:,1])<Y[0] or min(p[:,1])>Y[-1] or max(p[:,0])<X[0] or min(p[:,0])>X[-1]:continue
 x0=int(np.searchsorted(X,min(p[:,0]),'left'));x1=int(np.searchsorted(X,max(p[:,0]),'right'))
 y0=int(np.searchsorted(Y,min(p[:,1]),'left'));y1=int(np.searchsorted(Y,max(p[:,1]),'right'))
 if x0>=x1 or y0>=y1:continue
 a,c,d=p
 det=(c[1]-d[1])*(a[0]-d[0])+(d[0]-c[0])*(a[1]-d[1])
 if abs(det)<1e-11:continue
 xx,yy=np.meshgrid(X[x0:x1],Y[y0:y1])
 w0=((c[1]-d[1])*(xx-d[0])+(d[0]-c[0])*(yy-d[1]))/det
 w1=((d[1]-a[1])*(xx-d[0])+(a[0]-d[0])*(yy-d[1]))/det
 w2=1-w0-w1
 mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
 if not mask.any():continue
 z=w0*a[2]+w1*c[2]+w2*d[2]
 v=rear[y0:y1,x0:x1];np.minimum(v,z,out=v,where=mask)
 v=front[y0:y1,x0:x1];np.maximum(v,z,out=v,where=mask)
# Smooth sampled source coverage through nearest 3x3 raster rather than holes
# from coarse projection. A native neck point becomes transparent only where
# an original scan image-backed surface definitely exists near its depth.
def scan_at(x,y,back):
 i=int(round((y-Y[0])/(Y[-1]-Y[0])*(len(Y)-1)))
 j=int(round((x-X[0])/(X[-1]-X[0])*(len(X)-1)))
 if i<0 or j<0 or i>=len(Y) or j>=len(X):return None
 a=rear if back else front
 candidates=[]
 for ky in range(max(0,i-2),min(len(Y),i+3)):
  for kx in range(max(0,j-2),min(len(X),j+3)):
   v=float(a[ky,kx])
   if math.isfinite(v):candidates.append((abs(ky-i)+abs(kx-j),v))
 if not candidates:return None
 candidates.sort(key=lambda t:t[0])
 return float(np.median([v for _,v in candidates[:5]]))
# Only G9 ORIGINAL HEAD PHOTOSKIN (mesh material 5) was visible over Dad
# original scan on rear. Preserve original native body torso/arms and all
# authentic original scanned Dad UVs/positions/skin weights/photo bytes.
scan_before=json.dumps(g['meshes'][0],sort_keys=True)
report=[];masked=0;masked_right=0;best_alpha=1.
for pi,pr in enumerate(g['meshes'][1]['primitives']):
 if pr.get('material')!=5:continue
 attrs=pr['attributes'];p=get(attrs['POSITION'])
 oldcols=get(attrs['COLOR_0']) if 'COLOR_0' in attrs else np.ones((len(p),4),dtype='f4')
 cols=np.array(oldcols,copy=True,dtype='f8');local_masked=0
 for i,(x,y,z) in enumerate(p):
  x=float(x);y=float(y);z=float(z)
  if not (1.462<y<1.557 and math.hypot(x,z)<.19):continue
  # Back-facing body head photo G9 is covering original scanned photo neck.
  # Front underside: same exact surface coverage, protect beard/chin scan.
  source=scan_at(x,y,z<0)
  if source is None:continue
  difference=abs(z-source)
  if difference>.040:continue
  cover=1-smooth(.006,.038,difference)
  height=smooth(1.465,1.535,y)
  region=height*cover
  if region<.06:continue
  alpha=max(.045,1-.95*region)
  cols[i,3]*=alpha
  local_masked+=1
  best_alpha=min(best_alpha,alpha)
  if x<-.035 and z<0:masked_right+=1
 if local_masked:
  # Clone genuine G9 photo material with BLEND; scan itself is fully opaque,
  # so this is an exposed true photographed scanned surface, not fake skin.
  oldmat=pr['material'];mat=copy.deepcopy(g['materials'][oldmat])
  mat.update(name='Dad Stage20 native G9 duplicate neck selectively transparent above actual photo scan',
             alphaMode='BLEND',alphaCutoff=0.5,doubleSided=True)
  g['materials'].append(mat);pr['material']=len(g['materials'])-1
  attrs['COLOR_0']=add(cols)
  masked+=local_masked
 report.append({'primitive_index':pi,'material_before':5,'vertex_count':len(p),
                'vertices_scan_surface_covered':local_masked,'new_translucent_material':bool(local_masked)})
assert masked>=15,('real scan coverage insufficient, do not blindly hide body',masked)
assert json.dumps(g['meshes'][0],sort_keys=True)==scan_before
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
b.extend(b'\0'*((-len(b))%4));g['buffers'][0]['byteLength']=len(b)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();jb+=b' '*((-len(jb))%4)
length=12+8+len(jb)+8+len(b)
out=struct.pack('<4sII',b'glTF',2,length)+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(b),b'BIN\x00')+b
assert len(out)==length
check=json.loads(out[20:20+struct.unpack_from('<I',out,12)[0]])
assert len(check['meshes'])==2 and len(check['skins'][0]['joints'])==138
model='Dad_Stage20_Actual_Photoscan_Under_Neck_G9_Reveal.glb'
(OUT/model).write_bytes(out)
temp=TPL.read_bytes();assert sha(temp)==TPL_SHA
html=temp.decode('utf8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,html,re.S);assert m
html=html[:m.start(2)]+base64.b64encode(out).decode()+html[m.end(2):]
html,n=re.subn(r'<title>.*?</title>','<title>Dad Stage20 original photographed skin reveals real neck fit</title>',html,count=1,flags=re.S|re.I);assert n
html,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>',
'<h1>DAD STAGE20 - ORIGINAL PHOTO SKIN NECK REVEAL QA</h1>',html,count=1,flags=re.S|re.I);assert n
footer="""<script>document.addEventListener('DOMContentLoaded',()=>{for(const el of document.querySelectorAll('p,small,footer')){if(/Yan V8|Jennie V5|Charm Hair/i.test(el.textContent||''))el.textContent='Dad Stage20 real scan reveal trial; not final, no shirt.';}});</script><style>@media(max-width:760px){h1{font-size:17px!important;margin:8px!important}button{min-height:38px!important;padding:6px 7px!important;font-size:13px!important}}</style>"""
at=html.lower().rfind('</body>');assert at>0
html=html[:at]+footer+html[at:]
viewer='Dad_Stage20_Original_Skin_Reveal_3D_Viewer.html'
(OUT/viewer).write_text(html,encoding='utf8')
m=re.search(pat,html,re.S)
assert m and sha(base64.b64decode(''.join(m.group(2).split())))==sha(out)
qa={'source_stage16_sha256':SRC_SHA,'original_dad_scan_unchanged':True,
 'native_G9_138_bones_retained':True,'no_fake_connector_geometry':True,
 'scan_original_photo_surface_is_exposed_only_if_geometry_is_present':True,
 'native_G9_neck_material_5_vertices_masked':masked,
 'dad_own_right_back_vertices_masked':masked_right,
 'minimum_native_G9_neck_alpha':best_alpha,
 'native_body_torso_arms_legs_untouched':True,
 'scan_geometry_texture_UV_bones_untouched':True,
 'material_regions':report,'new_model':model,'model_sha256':sha(out),'model_bytes':len(out),
 'viewer':viewer,'viewer_sha256':sha((OUT/viewer).read_bytes()),
 'viewer_bytes':(OUT/viewer).stat().st_size,
 'watertight_anatomical_weld':False,'human_visual_approval':False,
 'owner_samsung_approval':False,'shirt_added':False}
(OUT/'STAGE20_SURFACE_REVEAL_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_STAGE20_TRUE_SCAN_IMAGE_LAYER_COVERAGE',json.dumps(qa),flush=True)
