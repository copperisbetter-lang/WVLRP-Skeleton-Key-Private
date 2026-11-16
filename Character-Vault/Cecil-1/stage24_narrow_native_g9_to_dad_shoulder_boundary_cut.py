"""Dad Stage24 actual CUT, not another G9 neck addition.
Owner specified: retain the original full Dad scanned head/neck/shoulder
surface, physically REMOVE interfering native Genesis 9 neck/inner-shoulder
triangles. Begin with protected Stage14 scan (before Stage15 scan triangle
deletion and Stage16 scan shoulder vertex displacements); do not use
unapproved Stage19-22 photo-cover-up donors as geometry input.

Skin attributes/UVs are clipped along real triangle edges; intersections
are shared across adjacent faces. Original Dad scan's GLB mesh/materials/
UV/positions/joint weights are byte-reference-identical in the source JSON.
Original 138-joint armature is unchanged. This focused narrower surgical trim is NOT a
watertight welded seam, and requires visual owner QA to proceed.
"""
from pathlib import Path
import hashlib, json, base64, re, struct, math, collections
import numpy as np

ROOT=Path('/tmp/dad23-input'); OUT=Path('/tmp/dad23-out')
OUT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb'
VIEW=ROOT/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
SRC_SHA='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
VIEW_SHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
sha=lambda x:hashlib.sha256(x).hexdigest()
src=SRC.read_bytes()
assert sha(src)==SRC_SHA and src[:4]==b'glTF'
n=struct.unpack_from('<I',src,12)[0]
g=json.loads(src[20:20+n]);off=20+n+8
assert src[off-4:off]==b'BIN\x00'
data=bytearray(src[off:])
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
original_dad_scan=json.dumps(g['meshes'][0],sort_keys=True)
original_g9_skin=json.dumps(g['skins'],sort_keys=True)
original_mat=json.dumps(g.get('materials'),sort_keys=True)
original_images=json.dumps(g.get('images'),sort_keys=True)
original_nodes=json.dumps(g['nodes'],sort_keys=True)
comps={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
typmap={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
def read(k):
 a=g['accessors'][k];v=g['bufferViews'][a['bufferView']]
 d,nbytes=typmap[a['componentType']];num=comps[a['type']]
 start=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',nbytes*num)
 return np.array(np.ndarray(shape=(a['count'],num),dtype=np.dtype(d),buffer=data,offset=start,strides=(stride,nbytes)))
def put(ar,type_,ct,kind=34962):
 ar=np.asarray(ar).astype(np.dtype(typmap[ct][0]),copy=False)
 assert len(ar.shape)==2 and ar.shape[1]==comps[type_]
 raw=np.ascontiguousarray(ar).tobytes()
 while len(data)%4:data.append(0)
 start=len(data);data.extend(raw)
 g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(raw),'target':kind})
 desc={'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':ct,'count':len(ar),'type':type_}
 if type_=='VEC3' and ct==5126:
  desc.update(min=np.min(ar,axis=0).astype(float).tolist(),max=np.max(ar,axis=0).astype(float).tolist())
 g['accessors'].append(desc)
 return len(g['accessors'])-1

# This sculptural removal region makes a scan-footprint sized G9 neck/inner shoulder
# SOCKET under Dad's original scan. Defined on G9 geometric coordinates:
# Y vertical, Dad own RIGHT is -X, front is +Z.
# Outer shoulders and native G9 torso below cut are protected.
Y_CUT=1.485
R_X=.108
R_Z=.105
def signed_removed(p):
 x,y,z=map(float,p[:3])
 # positive iff above cut AND inside scan-sized native neck aperture.
 ellipse=1.-((x+.008)/R_X)**2-(z/R_Z)**2
 return min(y-Y_CUT,ellipse*.07)
def intersect(a,b):
 lo=0.;hi=1.
 s=signed_removed(a)
 for _ in range(24):
  mid=(lo+hi)*.5
  q=a*(1-mid)+b*mid
  t=signed_removed(q)
  if (t<=0)==(s<=0):lo=mid
  else:hi=mid
 return .5*(lo+hi)
def make_vertex_attribute(name,a,b,t):
 if name in ('JOINTS_0','WEIGHTS_0'):
  raise AssertionError('Skin blend handled together')
 q=(1-t)*a+t*b
 if name=='NORMAL':
  d=np.linalg.norm(q)
  if d>1e-7:q=q/d
 return q

report=[]
faces_g9_removed=0
faces_cut_front=0
faces_cut_dad_right=0
total_added=0
# Original scan shell is index0 and is NEVER altered.
for pi,pr in enumerate(g['meshes'][1]['primitives']):
 if 'POSITION' not in pr['attributes'] or 'indices' not in pr:
  report.append({'primitive':pi,'reason':'without position/indices','unchanged':True})
  continue
 mat=pr.get('material')
 if mat not in (5,6):
  report.append({'primitive':pi,'material':mat,'unchanged':True})
  continue
 attrs=pr['attributes']
 keys=list(attrs)
 ar={k:read(v) for k,v in attrs.items()}
 positions=np.asarray(ar['POSITION'],dtype='f8')
 tri=read(pr['indices']).reshape(-1,3).astype('i4')
 count_before=len(tri)
 stats=collections.Counter()
 negative=[signed_removed(p)<=0 for p in positions]
 # Only real indexed G9 faces are candidates. All other G9 primitives intact.
 cache={}
 out_faces=[]
 # Rebuild vertex array only for this affected G9 primitive.
 arrays={k:[tuple(row) for row in v] for k,v in ar.items()}
 def vertex(i,j):
  nonlocal_dummy=None
  key=tuple(sorted((int(i),int(j))))
  if key in cache:return cache[key]
  a,b=positions[i],positions[j]
  t=intersect(a,b)
  p=(1-t)*a+t*b
  k=len(arrays['POSITION'])
  for attr in keys:
   if attr in ('JOINTS_0','WEIGHTS_0'):continue
   row=make_vertex_attribute(attr,np.asarray(ar[attr][i],dtype='f8'),np.asarray(ar[attr][j],dtype='f8'),t)
   arrays[attr].append(tuple(row))
  if 'JOINTS_0' in keys and 'WEIGHTS_0' in keys:
   w=collections.defaultdict(float)
   for u,wt in zip(ar['JOINTS_0'][i],ar['WEIGHTS_0'][i]):w[int(u)]+=(1-t)*float(wt)
   for u,wt in zip(ar['JOINTS_0'][j],ar['WEIGHTS_0'][j]):w[int(u)]+=t*float(wt)
   top=sorted(w.items(),key=lambda x:x[1],reverse=True)[:4]
   total=sum(v for _,v in top)
   assert total>.08
   arrays['JOINTS_0'].append(tuple([int(u) for u,_ in top]+[0]*(4-len(top))))
   arrays['WEIGHTS_0'].append(tuple([float(v/total) for _,v in top]+[0.]*(4-len(top))))
  cache[key]=k
  return k
 for ia,ib,ic in tri:
  ids=[int(ia),int(ib),int(ic)]
  inside=[negative[id] for id in ids]
  survivors=sum(inside)
  if survivors==3:
   out_faces.append(tuple(ids));stats['kept']+=1
   continue
  if survivors==0:
   stats['fully_removed']+=1
  else:
   stats['partially_trimmed']+=1
   # Sutherland-Hodgman against native G9 neck socket region.
   polygon=list(ids)
   clipped=[]
   for idx,b in enumerate(polygon):
    a=polygon[idx-1]
    inside_a=negative[a];inside_b=negative[b]
    if inside_a!=inside_b:clipped.append(vertex(a,b))
    if inside_b:clipped.append(b)
   for j in range(1,len(clipped)-1):
    if len({clipped[0],clipped[j],clipped[j+1]})==3:
     out_faces.append((clipped[0],clipped[j],clipped[j+1]))
  mid=np.mean(positions[ids],axis=0)
  if mid[2]>.02 and abs(mid[0])<.135:faces_cut_front+=1
  if mid[0]<-.03 and abs(mid[2])<.16:faces_cut_dad_right+=1
 if stats['fully_removed']+stats['partially_trimmed']==0:
  report.append({'primitive':pi,'material':mat,'unchanged':True,'reason':'outside interfering area'})
  continue
 # Protect input texture & real G9 JOINT/WEIGHT data for original vertices.
 assert all(len(v)==len(arrays['POSITION']) for v in arrays.values()),(pi,{k:len(v) for k,v in arrays.items()})
 # No missing/material primitive and no synthetic extra patch; simply remove
 # faces and share exact clipped intersections on original G9 faces.
 if not out_faces:
  pr['indices']=put(np.empty((0,1),dtype='<u4'),'SCALAR',5125,34963)
 else:
  for name in keys:
   oldidx=attrs[name];acc=g['accessors'][oldidx]
   attrs[name]=put(np.asarray(arrays[name]),acc['type'],acc['componentType'])
  pr['indices']=put(np.array(out_faces,dtype='<u4').reshape(-1,1),'SCALAR',5125,34963)
 removed=stats['fully_removed']+stats['partially_trimmed']
 faces_g9_removed+=int(removed)
 total_added+=len(cache)
 report.append({'primitive':pi,'material':mat,'before_faces':count_before,'fully_removed':int(stats['fully_removed']),
                'partially_trimmed':int(stats['partially_trimmed']),'after_faces':len(out_faces),
                'actual_new_shared_boundary_vertices':len(cache)})
print('DAD_STAGE24_REAL_NATIVE_G9_FACE_CUT',report,flush=True)
assert faces_g9_removed>=20,('Cut was too small; do NOT release',faces_g9_removed)
assert faces_cut_front>=10,('No original G9 fronts removed',faces_cut_front)
assert faces_cut_dad_right>=5,('No original G9 own-right shoulder faces removed',faces_cut_dad_right)
assert json.dumps(g['meshes'][0],sort_keys=True)==original_dad_scan,'Dad scanned head/shoulders changed'
assert json.dumps(g['skins'],sort_keys=True)==original_g9_skin,'native skin changed'
assert json.dumps(g['materials'],sort_keys=True)==original_mat
assert json.dumps(g['images'],sort_keys=True)==original_images
assert json.dumps(g['nodes'],sort_keys=True)==original_nodes
assert len(g['skins'][0]['joints'])==138 and len(g['meshes'])==2
data.extend(b'\0'*((-len(data))%4))
g['buffers'][0]['byteLength']=len(data)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf8')
jb+=b' '*((-len(jb))%4)
full=12+8+len(jb)+8+len(data)
result=struct.pack('<4sII',b'glTF',2,full)+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\x00')+data
assert len(result)==full
model_name='Dad_Stage24_REAL_G9_NeckAndShoulder_SOCKET_CUT_PreservingOriginalScan.glb'
(OUT/model_name).write_bytes(result)

html=VIEW.read_bytes()
assert sha(html)==VIEW_SHA
h=html.decode('utf8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,h,re.S);assert m,'Original self-contained 3D viewer GLB script missing'
h=h[:m.start(2)]+base64.b64encode(result).decode()+h[m.end(2):]
h,count=re.subn(r'<title>.*?</title>','<title>Dad Stage24 - Actual Genesis 9 neck and shoulder CUT to original scanned Dad</title>',h,count=1,flags=re.S|re.I);assert count
h,count=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>','<h1>DAD STAGE24 - G9 NECK/SHOULDER CUT TO ORIGINAL SCAN</h1>',h,count=1,flags=re.S|re.I);assert count
# Honest first-round trial label replaces legacy inherited characters footer.
label="""<script id="dad23-status-note">
(()=>{function update(){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
while(n=w.nextNode()){if(!n.parentElement||/SCRIPT|STYLE/.test(n.parentElement.tagName))continue;
if(/Yan V8|Jennie V5|Charm Hair/i.test(n.nodeValue||''))n.nodeValue='Dad Stage24 real G9 native neck/shoulder mesh CUT. Dad original scanned shoulders preserved. Open seam trial, not welded or approved.';
}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',update);else update();})();
</script>"""
at=h.lower().rfind('</body>');assert at>0
h=h[:at]+label+h[at:]
viewer='Dad_Stage24_Original_Dad_Shoulder_G9_CUT_3D_Viewer.html'
(OUT/viewer).write_text(h,encoding='utf8')
m=re.search(pat,h,re.S)
assert m and sha(base64.b64decode(''.join(m.group(2).split())))==sha(result)
qa={'stage':'STAGE24 original scanned Dad unchanged, actual native G9 interfering neck and inner shoulder triangle CUT',
    'original_verified_stage14_glb_sha256':SRC_SHA,
    'dad_scanned_head_neck_shoulders_positions_uv_face_beard_material_weights_exactly_unchanged':True,
    'g9_actual_triangles_removed_or_clipped':faces_g9_removed,
    'g9_front_throat_triangles_removed_or_clipped':faces_cut_front,
    'g9_dad_right_shoulder_triangles_removed_or_clipped':faces_cut_dad_right,
    'g9_clip_intersection_vertices_reused_on_real_edges':total_added,
    'native_G9_bones':138,'native_skin_hierarchy_unchanged':True,'original_Dad_scan_components_not_cut_or_patched':True,
    'g9_primitive_report':report,'no_extra_skin_mesh_added':True,
    'socket_cut_center_y_m':Y_CUT,'socket_radius_x_m':R_X,'socket_radius_z_m':R_Z,
    'is_mathematically_welded':False,'physically_owner_approved':False,
    'is_final_game_ready':False,'viewer_android_tested':False,
    'actual_model':model_name,'actual_model_sha256':sha(result),'actual_model_bytes':len(result),
    'viewer':viewer,'viewer_sha256':sha((OUT/viewer).read_bytes()),'viewer_bytes':(OUT/viewer).stat().st_size}
(OUT/'STAGE24_NATIVE_G9_ONLY_CUT_SCOPE_QA.json').write_text(json.dumps(qa,indent=2))
print('STAGE24_CUT_NOT_G9_ADDITION',json.dumps(qa),flush=True)
