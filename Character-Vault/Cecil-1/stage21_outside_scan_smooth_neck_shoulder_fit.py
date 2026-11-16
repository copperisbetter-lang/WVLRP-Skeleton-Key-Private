"""Stage21: measured, exterior-of-scan G9 geometry continuity trial focused on Dad's OWN
RIGHT shoulder and the FRONT underside of the throat. No rear-nape-only fixes.
Input exact immutable Stage19; all scanned Dad face/beard/chin/neck mesh, UVs,
photographic textures and 138-bone G9 rig unchanged. Physical BODY mesh edit.
This is a protected trial: user approval and actual watertightness stay FALSE.
"""
from pathlib import Path
import base64,hashlib,json,re,struct,math
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path('/tmp/dad20-input');OUT=Path('/tmp/dad20-out');OUT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'Dad_Stage19_Visible_G9_Neck_Surface_SkinBlend.glb'
HTML=ROOT/'Dad_Stage19_Visible_G9_Neck_Repair_3D_Viewer.html'
SRC_SHA='d4e2f655238e444a4d383f9aee833ea5b34c6791085211783eaa4395eb0a0169'
VIEW_SHA='fca2a465cbabef04bebe66000f2c00bbd0d4f391c59946e1433958ea53676ab8'
sha=lambda s:hashlib.sha256(s).hexdigest()
data=SRC.read_bytes();assert sha(data)==SRC_SHA and data[:4]==b'glTF'
jlen=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+jlen])
off=20+jlen+8; assert data[off-4:off]==b'BIN\x00'
binary=bytearray(data[off:])
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
scan_backup=json.dumps(g['meshes'][0],sort_keys=True)
native_skeleton_backup=json.dumps(g['skins'],sort_keys=True)
native_material_backup=json.dumps(g['materials'],sort_keys=True)
types={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
shapes={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def get(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 dtype,unit=types[a['componentType']];n=shapes[a['type']]
 offset=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',unit*n)
 return np.array(np.ndarray((a['count'],n),dtype=dtype,buffer=binary,offset=offset,strides=(stride,unit)))
def put(arr,typ):
 a=np.ascontiguousarray(arr,dtype='<f4');assert a.ndim==2 and a.shape[1]==shapes[typ]
 while len(binary)%4:binary.append(0)
 offset=len(binary);binary.extend(a.tobytes())
 g['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':a.nbytes,'target':34962})
 ac={'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':5126,'count':len(a),'type':typ}
 if typ=='VEC3':ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
 g['accessors'].append(ac)
 return len(g['accessors'])-1
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
scan=g['meshes'][0]['primitives'][0]
sp=get(scan['attributes']['POSITION'])
sf=get(scan['indices']).reshape(-1,3)
active=np.unique(sf.reshape(-1))
scanpts=sp[active].astype('f8')
# ACTUAL index-bearing original triangles, not stray or orphan positions.
frontpts=scanpts[(scanpts[:,2]>.002)&(scanpts[:,1]>1.46)&(scanpts[:,1]<1.60)&(np.abs(scanpts[:,0])<.145)]
rightpts=scanpts[(scanpts[:,0]<-.027)&(scanpts[:,0]>-.105)&(scanpts[:,1]>1.46)&(scanpts[:,1]<1.595)&(scanpts[:,2]>-.145)&(scanpts[:,2]<.135)]
assert len(frontpts)>250 and len(rightpts)>250,(len(frontpts),len(rightpts))
# Match in visible camera plane; don't choose back-of-neck as front donor.
fronttree=cKDTree(frontpts[:,[0,1]])
righttree=cKDTree(rightpts[:,[2,1]])
right3d=cKDTree(rightpts)
front3d=cKDTree(frontpts)

def projected_front(q):
 # Closest original scan's actual photographed forward surface at same XY.
 d,idx=fronttree.query([q[0],q[1]],k=14)
 vals=frontpts[np.atleast_1d(idx)]
 ds=np.atleast_1d(d)
 nearby=vals[ds<.018]
 if len(nearby)<3:return None,1000.
 # Favor closest camera-visible +Z original surface, not inward rear of scan.
 zz=nearby[:,2]
 depth=float(np.percentile(zz,90))
 return depth,float(np.min(ds))
def projected_right(q):
 # Negative-X is Dad's right, so take the farthest outward original scan
 # surface, using exact corresponding YZ cross-section.
 d,idx=righttree.query([q[2],q[1]],k=14)
 vals=rightpts[np.atleast_1d(idx)]
 ds=np.atleast_1d(d)
 nearby=vals[ds<.019]
 if len(nearby)<3:return None,1000.
 return float(np.percentile(nearby[:,0],25)),float(np.min(ds))
stats=[]
front_count=0;right_count=0;max_front=0.;max_right=0.;max_down=0.;all_real_faces=0
for pi,pr in enumerate(g['meshes'][1]['primitives']):
 if 'POSITION' not in pr['attributes'] or 'indices' not in pr:continue
 attrs=pr['attributes']
 pos=get(attrs['POSITION'])
 tri=get(pr['indices']).reshape(-1,3).astype('i4')
 indexed=np.zeros(len(pos),bool);indexed[np.unique(tri)]=True
 orig=pos.astype('f8');adjusted=orig.copy()
 oldnorm=get(attrs['NORMAL']).astype('f8') if 'NORMAL' in attrs else None
 cfront=cright=0;maxf=maxr=maxy=0.
 # Stage19 material 5/6 is the true *exposed* native G9 neck/torso;
 # elsewhere remain exact original, including shoulder breadth, body, joints.
 if pr.get('material') not in (5,6):
  stats.append({'primitive':pi,'material':pr.get('material'),'unchanged':True})
  continue
 for i,p in enumerate(orig):
  if not indexed[i]:continue
  x,y,z=map(float,p)
  # Strongly bounded local front throat correction, no face or hair region.
  if -.135<x<.135 and 1.451<y<1.587 and z>-.01:
   frontz,projdist=projected_front(p)
   if frontz is not None and projdist<.017:
    d3=float(front3d.query(p)[0])
    weight=(smooth(1.452,1.483,y)*(1-smooth(1.557,1.584,y)))
    weight*=(1-smooth(.095,.136,abs(x)))
    weight*=(1-smooth(.008,.057,d3))
    weight*=(1-smooth(.003,.019,projdist))
    # Cover ragged lower scan shell with continuous genuine G9 skin; keep
    # donor 2.2 mm OUTSIDE the actual photo scan in front projection.
    wanted=float(frontz+.0022-z)
    dz=float(np.clip(wanted,-.020,.024))*weight
    if abs(dz)>.00014:
     adjusted[i,2]+=dz;cfront+=1
     maxf=max(maxf,abs(dz))
  # Dad's own right shoulder: BODY lip must recess beneath real lower
  # scan edge, not raise/move already-hidden scan vertices (Stage14-16 error).
  if -.202<x<-.032 and 1.443<y<1.595 and -.16<z<.125:
   rightx,projdist=projected_right(p)
   if rightx is not None and projdist<.018:
    d3=float(right3d.query(p)[0])
    w=(smooth(1.449,1.473,y)*(1-smooth(1.552,1.590,y)))
    w*=(smooth(.033,.053,-x)*(1-smooth(.125,.197,-x)))
    w*=(1-smooth(.006,.076,d3))*(1-smooth(.005,.020,projdist))
    # Keep donor just OUTSIDE ragged scanned shell to prevent patchy
    # scanned fragments from resurfacing at the exact YZ cross-section.
    dx=min(0.,max(-.020,float(rightx-.0023-adjusted[i,0])))*w
    if dx<-.00014:
     adjusted[i,0]+=dx;cright+=1
     maxr=max(maxr,-dx)
    # Correct user's exact mismatch: the native G9 shoulder lip must
    # descend toward the lower original scan contour locally.
    nearest=rightpts[righttree.query([z,y],k=1)[1]]
    dy=max(-.014,min(0.,float(nearest[1]-y-.003)))*min(1.,w*1.55)
    if dy<-.00014:
     adjusted[i,1]+=dy;maxy=max(maxy,-dy)
     if dx>=-.00014:cright+=1
 if cfront or cright or maxy>0:
  nchanged=np.count_nonzero(np.linalg.norm(adjusted-orig,axis=1)>.00014)
  assert nchanged>=3
  attrs['POSITION']=put(adjusted,'VEC3')
  # New local normals from actual edited adjacent triangles. The rest of the
  # original shape and vertex normals are preserved without wholesale shading.
  if oldnorm is not None:
   normals=np.zeros_like(adjusted)
   a=adjusted[tri[:,0]];b=adjusted[tri[:,1]];c=adjusted[tri[:,2]]
   fn=np.cross(b-a,c-a)
   for k in range(3):np.add.at(normals,tri[:,k],fn)
   mag=np.linalg.norm(normals,axis=1)
   good=mag>1.e-9
   normals[good]/=mag[good,None]
   touched=np.linalg.norm(adjusted-orig,axis=1)>.00014
   final=oldnorm.copy()
   # Smooth with original mapped UV normals; don't replace normals across
   # 138-bone G9 figure, which would alter face/body shading.
   for idx in np.flatnonzero(touched):
    q=.60*normals[idx]+.40*oldnorm[idx]
    ln=np.linalg.norm(q)
    if ln>1.e-6:final[idx]=q/ln
   attrs['NORMAL']=put(final,'VEC3')
  front_count+=cfront;right_count+=cright
  max_front=max(max_front,maxf);max_right=max(max_right,maxr);max_down=max(max_down,maxy)
  all_real_faces+=len(tri)
 stats.append({'primitive':pi,'material':pr.get('material'),'vertices':len(pos),
  'active_indexed':int(indexed.sum()),'front_throat_vertices_repaired':cfront,
  'dad_right_shoulder_vertices_repaired':cright,
  'max_front_throat_depth_mm':round(maxf*1000,3),
  'max_right_shoulder_depth_mm':round(maxr*1000,3),
  'max_shoulder_down_mm':round(maxy*1000,3)})
print('STAGE21_TRUE_VISIBLE_BODY_FIT',stats,flush=True)
# Falsifiable safety: require BOTH areas physically changed on active, rendered
# original G9 triangles, else abort release rather than show another dummy.
assert front_count>=12,('NO REAL FRONT THROAT REPAIR',front_count)
assert right_count>=12,('NO REAL DAD RIGHT SHOULDER REPAIR',right_count)
assert max_front<.0240001 and max_right<.0250001 and max_down<.0140001
assert json.dumps(g['meshes'][0],sort_keys=True)==scan_backup
assert json.dumps(g['skins'],sort_keys=True)==native_skeleton_backup
assert json.dumps(g['materials'],sort_keys=True)==native_material_backup
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
binary.extend(b'\0'*((-len(binary))%4))
g['buffers'][0]['byteLength']=len(binary)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf8')
jb+=b' '*((-len(jb))%4)
length=12+8+len(jb)+8+len(binary)
out=struct.pack('<4sII',b'glTF',2,length)+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(binary),b'BIN\x00')+binary
assert len(out)==length
assert json.loads(out[20:20+struct.unpack_from('<I',out,12)[0]])['skins'][0]['joints'] and len(g['skins'][0]['joints'])==138
glb='Dad_Stage21_Front_UnderThroat_Right_Shoulder_G9_Actual_Mesh_Fit.glb'
(OUT/glb).write_bytes(out)
html=HTML.read_bytes()
assert sha(html)==VIEW_SHA
page=html.decode('utf8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
match=re.search(pat,page,re.S);assert match
page=page[:match.start(2)]+base64.b64encode(out).decode()+page[match.end(2):]
page,n=re.subn(r'<title>.*?</title>','<title>Dad Stage21 - real right shoulder and front under-throat mesh fitting</title>',page,count=1,flags=re.S|re.I);assert n
page,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>','<h1>DAD STAGE21 - RIGHT SHOULDER AND FRONT THROAT TRUE GEOMETRY</h1>',page,count=1,flags=re.S|re.I);assert n
# Eliminate stale inherited Yan/Jennie footer, including the text visible in
# owner's screenshots, without altering 3D viewer's embedded rendering code.
cleanup="""<script id="dad-stage21-footer">
(()=>{function fix(){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.parentElement||/SCRIPT|STYLE/.test(n.parentElement.tagName))continue;if(/Yan V8|Jennie V5|Charm Hair|Dad Stage19:/i.test(n.nodeValue||''))n.nodeValue='Dad Stage21: genuine Genesis 9 - front underside and own-right shoulder 3D fit test. Bare seam; owner approval pending.';}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',fix);else fix();})();
</script>"""
at=page.lower().rfind('</body>');assert at>0
page=page[:at]+cleanup+page[at:]
viewer='Dad_Stage21_Right_Shoulder_Front_Throat_True_3D_Viewer.html'
(OUT/viewer).write_text(page,encoding='utf8')
m=re.search(pat,page,re.S)
assert m and sha(base64.b64decode(''.join(m.group(2).split())))==sha(out)
report={
 'version':'Stage21 genuine Native G9 visible front-throat and Dad-own-right-shoulder physical surface adaptation',
 'source_stage19_sha256':SRC_SHA,'source_stage19_viewer_sha256':VIEW_SHA,
 'original_scanned_Dad_face_chin_beard_photo_uv_untouched':True,
 'native_G9_bones':138,'native_G9_original_skin_weights_unchanged':True,
 'native_photographic_Dad_and_G9_texture_unchanged':True,'no_apparel':True,
 'original_stage19_binary_untouched':True,'no_new_synthetic_patches':True,
 'front_under_throat_indexed_real_body_vertices_moved':front_count,
 'dad_own_right_shoulder_indexed_real_body_vertices_moved':right_count,
 'max_front_throat_depth_fit_mm':round(max_front*1000,3),
 'max_right_shoulder_lateral_fit_mm':round(max_right*1000,3),
 'max_right_shoulder_down_fit_mm':round(max_down*1000,3),
 'body_primitive_audit':stats,
 'mathematical_watertight_weld':False,'owner_visually_approved':False,
 'android_verified':False,'model':glb,'model_bytes':len(out),'model_sha256':sha(out),
 'viewer':viewer,'viewer_bytes':(OUT/viewer).stat().st_size,
 'viewer_sha256':sha((OUT/viewer).read_bytes())}
(OUT/'STAGE21_TRUE_FRONT_THROAT_RIGHT_SHOULDER_MESH_QA.json').write_text(json.dumps(report,indent=2))
print('STAGE21_REAL_TWO_REGIONS_MODEL_BUILT',json.dumps(report)[:6000],flush=True)
