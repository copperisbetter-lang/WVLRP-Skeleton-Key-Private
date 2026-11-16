"""Dad Stage17 SURGICAL NECK JOIN - Stage16 verified base.
Actual skinned geometry bridge from the REAL native G9 neck open ring to the
actual scanned Dad neck. Endpoint colors sampled from BOTH original embedded
photographic textures to avoid earlier flat beige/purple connector mistakes.
No original face/beard/chin/texture/bone/body source overwritten.
This is a NEW visible surface join trial; not claim topologically watertight
until separate full mesh weld/owner visual approval.
"""
from pathlib import Path
import base64,collections,hashlib,io,json,math,re,struct
import numpy as np
from PIL import Image
ROOT=Path('/tmp/dad17-input')
OUT=Path('/tmp/dad17-join-output');OUT.mkdir(parents=True,exist_ok=True)
MODEL=ROOT/'Dad_Stage16_Right_Shoulder_Local_Mesh_Fit.glb'
TEMPLATE=ROOT/'Cecil_1_Genesis9_Clean_Male_ChromeViewer.html'
SHA='09d11b5ea6e640bb47d8686e35715119d732d802de685104f29a1f943f7f1303'
TSHA='4b980601e9d75a75edec023b6b4468f393e065c982091d8aeaabd806f5b586d8'
sha=lambda b:hashlib.sha256(b).hexdigest()
src=MODEL.read_bytes();assert sha(src)==SHA
assert src[:4]==b'glTF'
jlen=struct.unpack_from('<I',src,12)[0]
g=json.loads(src[20:20+jlen]);offset=20+jlen+8
assert src[offset-4:offset]==b'BIN\x00'
binary=bytearray(src[offset:])
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
fmt={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
component={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def aget(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 dtype,unit=fmt[a['componentType']];n=component[a['type']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',n*unit)
 return np.array(np.ndarray((a['count'],n),dtype=dtype,buffer=binary,offset=off,strides=(stride,unit)))
def aadd(vals,typ,ct=5126,target=34962):
 vals=np.asarray(vals)
 dtype,unit=fmt[ct];array=np.ascontiguousarray(vals,dtype=dtype)
 n=component[typ];assert array.shape[1]==n
 while len(binary)%4:binary.append(0)
 start=len(binary);binary.extend(array.tobytes())
 g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':array.nbytes,'target':target})
 d={'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':ct,'count':len(array),'type':typ}
 if typ=='VEC3':
  d.update(min=[float(x) for x in array.min(axis=0)],max=[float(x) for x in array.max(axis=0)])
 g['accessors'].append(d)
 return len(g['accessors'])-1
def teximage(mat):
 info=g['materials'][mat].get('pbrMetallicRoughness',{}).get('baseColorTexture')
 if not info:return None
 tidx=info['index'];img=g['images'][g['textures'][tidx]['source']]
 if 'bufferView' not in img:return None
 v=g['bufferViews'][img['bufferView']]
 b=bytes(binary[v['byteOffset']:v['byteOffset']+v['byteLength']])
 return Image.open(io.BytesIO(b)).convert('RGB')
def uvcolor(im,uv):
 if im is None:return np.array([.72,.55,.46],dtype='f8')
 u=float(uv[0])%1;v=float(uv[1])%1
 # KHR_texture_transform is absent from actual source; glTF V origin bottom.
 c=im.getpixel((int(u*(im.width-1)),int((1-v)*(im.height-1))))
 srgb=np.array(c,dtype='f8')/255.
 # glTF vertex base colors are LINEAR lighting values; three.js converts.
 return np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
def norm(p):
 n=float(np.linalg.norm(p))
 return p/n if n>1e-8 else np.array([0,1,0],dtype='f8')
scan=g['meshes'][0]['primitives'][0]
sp=aget(scan['attributes']['POSITION']);st=aget(scan['attributes']['TEXCOORD_0'])
sn=aget(scan['attributes']['NORMAL']) if 'NORMAL' in scan['attributes'] else None
sj=aget(scan['attributes']['JOINTS_0']);sw=aget(scan['attributes']['WEIGHTS_0'])
sf=aget(scan['indices']).reshape(-1,3)
scan_tex=teximage(scan['material'])
assert scan_tex
# True body upper neck ring lives on body torso photo primitive.
candidates=[]
for pi,pr in enumerate(g['meshes'][1]['primitives']):
 if 'POSITION' not in pr['attributes']:continue
 bp=aget(pr['attributes']['POSITION'])
 bf=aget(pr['indices']).reshape(-1,3)
 edgecounts=collections.Counter()
 for a,b,c in bf:
  for u,v in ((a,b),(b,c),(c,a)):
   edgecounts[tuple(sorted((int(u),int(v))))]+=1
 upper_edges=[]
 for (a,b),count in edgecounts.items():
  q=(bp[a]+bp[b])/2
  if count==1 and 1.51<q[1]<1.56 and math.hypot(float(q[0]),float(q[2]))<.175:
   upper_edges.append((a,b))
 candidates.append({'primitive_index':pi,'material':pr.get('material'),'p':bp,'pr':pr,'edges':upper_edges})
report0={'native_body_candidates':[{'primitive':c['primitive_index'],'material':c['material'],'edges':len(c['edges'])} for c in candidates]}
print('STAGE17_TRUE_BODY_RING_CANDIDATES',report0,flush=True)
assert candidates,'No native G9 skin body material found'
best=max(candidates,key=lambda c:len(c['edges']))
bp=best['p'];pr=best['pr']
assert len(best['edges'])>=30,'No actual neck ring - do not create arbitrary collar'
# Edge adjacency, choose longest connected ring. Must follow ORIGINAL neck
# boundary topology rather than generating invented circular cut geometry.
adj=collections.defaultdict(set)
for a,b in best['edges']:adj[a].add(b);adj[b].add(a)
unseen=set(adj);parts=[]
while unseen:
 start=next(iter(unseen));stack=[start];ids=set()
 while stack:
  t=stack.pop()
  if t in ids:continue
  ids.add(t);unseen.discard(t);stack.extend(adj[t]-ids)
 parts.append(ids)
part=max(parts,key=len)
print('STAGE17_REAL_G9_NECK_RING',{'components':list(map(len,parts)),'best':len(part)},flush=True)
assert len(part)>=35 and len(part)<300,('unsafe ring',len(part))
# ordered around actual center of body ring; no invented radial positions
ring=sorted(part,key=lambda i:math.atan2(float(bp[i][2]),float(bp[i][0])))
bodytex=teximage(pr['material']);assert bodytex
bu=aget(pr['attributes']['TEXCOORD_0'])
bn=aget(pr['attributes']['NORMAL']) if 'NORMAL' in pr['attributes'] else None
bj=aget(pr['attributes']['JOINTS_0']);bw=aget(pr['attributes']['WEIGHTS_0'])
# Scan from REAL active source faces, not orphan/free vertices.
active=np.unique(sf.reshape(-1))
spx=sp[active].astype('f8')
rad=np.linalg.norm(spx[:,[0,2]],axis=1)
valid=(spx[:,1]>1.534)&(spx[:,1]<1.594)&(rad>.032)&(rad<.188)
active=active[valid];sc=sp[active].astype('f8')
assert len(active)>100,('no scanned real source neck candidates',len(active))
angles=np.arctan2(sc[:,2],sc[:,0])
# Per-neighbor true collar edge, select shortest 3D face-bearing scan point
# near raised y plane. Avoid hairy upper head; do not touch scanned geometry.
anchors=[];anchor_dists=[]
for bi in ring:
 q=bp[bi].astype('f8');theta=math.atan2(q[2],q[0])
 delta=np.abs(np.angle(np.exp(1j*(angles-theta))))
 goal=np.array([q[0],max(1.544,min(1.566,q[1]+.022)),q[2]])
 dist=np.linalg.norm((sc-goal)*np.array([1.,.8,1.]),axis=1)
 score=dist+np.maximum(0,delta-.20)*.12
 ix=int(np.argmin(score))
 anchors.append(int(active[ix]));anchor_dists.append(float(dist[ix]))
print('STAGE17_MEASURED_TWO_REAL_SURFACE_ANCHORS',{'count':len(ring),'median_dist_m':float(np.median(anchor_dists)),'max_dist_m':float(max(anchor_dists)),'source_vertices':len(sc)},flush=True)
assert np.median(anchor_dists)<.042 and max(anchor_dists)<.090,('real source scans too far for safe join',np.median(anchor_dists),max(anchor_dists))
# Create 4-ring SKINNED micro-bridge (n=body ring 122ish, 4x). Upper ring
# coordinates precisely match real scanned Dad photo mesh; lower ring precisely
# matches genuine G9 torso. Each ring's colors come from actual UV photo maps,
# not single flat rectangle, and normals/weights interpolate actual G9 donors.
verts=[];nrms=[];color=[];joint=[];weight=[]
subdiv=5
for bi,si in zip(ring,anchors):
 p0=bp[bi].astype('f8');p1=sp[si].astype('f8')
 c0=uvcolor(bodytex,bu[bi]);c1=uvcolor(scan_tex,st[si])
 n0=norm(bn[bi].astype('f8') if bn is not None else np.array([p0[0],0,p0[2]]))
 n1=norm(sn[si].astype('f8') if sn is not None else np.array([p1[0],0,p1[2]]))
 for j in range(subdiv):
  t=j/(subdiv-1);q=t*t*(3-2*t)
  p=p0*(1-q)+p1*q
  # 1.2mm outward contour on ONLY internal bridge vertices avoids overlapping
  # existing donor surfaces and ensures visibly smooth natural join.
  pp=np.array([p[0],0,p[2]]); pp=norm(pp)
  p+=pp*math.sin(math.pi*t)*.0012
  verts.append(p);nrms.append(norm(n0*(1-q)+n1*q))
  col=c0*(1-q)+c1*q;color.append(np.r_[col,1.])
  joints=collections.defaultdict(float)
  for key,v in zip(bj[bi],bw[bi]):joints[int(key)]+=float(v)*(1-q)
  for key,v in zip(sj[si],sw[si]):joints[int(key)]+=float(v)*q
  a=sorted(joints.items(),key=lambda pair:pair[1],reverse=True)[:4]
  v=sum(w for _,w in a)
  assert v>.1
  joint.append([key for key,_ in a]+[0]*(4-len(a)))
  weight.append([w/v for _,w in a]+[0.]*(4-len(a)))
# For each G9 ring neighbor, make 4 quad sections. Orient to OUTWARD normal.
idx=[]
for i in range(len(ring)):
 nex=(i+1)%len(ring)
 for j in range(subdiv-1):
  a=i*subdiv+j;b=nex*subdiv+j;c=nex*subdiv+j+1;d=i*subdiv+j+1
  outward=norm(np.array([verts[a][0],0,verts[a][2]]))
  normal=np.cross(verts[b]-verts[a],verts[d]-verts[a])
  if np.dot(normal,outward)>=0:idx.extend((a,b,c,a,c,d))
  else:idx.extend((a,c,b,a,d,c))
# Attribute accessors are all NEW; originals remain immutable.
attrs={
 'POSITION':aadd(verts,'VEC3'),
 'NORMAL':aadd(nrms,'VEC3'),
 'COLOR_0':aadd(color,'VEC4'),
 'JOINTS_0':aadd(joint,'VEC4',ct=5123),
 'WEIGHTS_0':aadd(weight,'VEC4')
}
ind=aadd(np.array(idx,dtype='u4').reshape(-1,1),'SCALAR',ct=5125,target=34963)
g['materials'].append({'name':'Dad Stage17 REAL PHOTO COLOR INTERPOLATED NECK JOIN',
 'pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':.87},
 'doubleSided':True})
mat=len(g['materials'])-1
g['meshes'].append({'name':'Dad_STAGE17_PHOTOGRAPHIC_BONE_SKINNED_NECK_STITCH_TRIAL',
 'primitives':[{'attributes':attrs,'indices':ind,'mode':4,'material':mat}]})
node=dict(g['nodes'][139])
node.update(mesh=len(g['meshes'])-1,name='Dad_Stage17_GenuinePhotoNeckBridge')
# Original native torso and Dad scanned head remain intact. Same G9 skin.
assert node.get('skin')==g['nodes'][139].get('skin')
g['nodes'].append(node)
scene=g['scenes'][g.get('scene',0)]
# Exact exporter nests Dad & native Genesis9 skinned meshes under root node.
# Attach alongside the original body mesh; never invent a second armature.
parents=[i for i,n in enumerate(g['nodes'][:-1]) if 139 in n.get('children',[])]
if parents:
 assert len(parents)==1,('ambiguous actual native body parent',parents)
 g['nodes'][parents[0]]['children'].append(len(g['nodes'])-1)
else:
 assert 139 in scene['nodes'],('native body not reachable in actual scene hierarchy',scene['nodes'])
 scene['nodes'].append(len(g['nodes'])-1)
binary.extend(b'\0'*((-len(binary))%4))
g['buffers'][0]['byteLength']=len(binary)
jbytes=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
jbytes+=b' '*((-len(jbytes))%4)
size=12+8+len(jbytes)+8+len(binary)
model=(struct.pack('<4sII',b'glTF',2,size)+struct.pack('<I4s',len(jbytes),b'JSON')+
       jbytes+struct.pack('<I4s',len(binary),b'BIN\x00')+binary)
assert len(model)==size
reparsed=json.loads(model[20:20+struct.unpack_from('<I',model,12)[0]])
assert len(reparsed['meshes'])==3 and len(reparsed['skins'][0]['joints'])==138
modelname='Dad_Stage17_TruePhotoSkin_RealNeckEdge_JoinTrial.glb'
(OUT/modelname).write_bytes(model)
template=TEMPLATE.read_bytes();assert sha(template)==TSHA
html=template.decode('utf8')
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
found=re.search(pat,html,re.S);assert found
html=html[:found.start(2)]+base64.b64encode(model).decode()+html[found.end(2):]
html,n=re.subn(r'<title>.*?</title>','<title>Dad Stage17 real photographed neck-edge join trial</title>',html,count=1,flags=re.I|re.S);assert n
html,n=re.subn(r'<h1(?:\s[^>]*)?>.*?</h1>','<h1>DAD STAGE17 - REAL NECK SKIN SURFACE JOIN TRIAL</h1>',html,count=1,flags=re.I|re.S);assert n
clean="""<script id="dad17-footerclean">
document.addEventListener('DOMContentLoaded',()=>{for(const el of document.querySelectorAll('p,small,footer')){if(/Yan V8|Jennie V5|Charm Hair/i.test(el.textContent||''))el.textContent='Dad Stage17 neck repair trial. Original scan and G9 retained, no shirt; owner acceptance pending.';}});
</script><style>@media(max-width:760px){h1{font-size:17px!important;margin:8px!important}button{min-height:38px!important;padding:6px 7px!important;font-size:13px!important}}</style>"""
j=html.lower().rfind('</body>');assert j>0
html=html[:j]+clean+html[j:]
viewername='Dad_Stage17_Real_Neck_Surface_Join_3D_Viewer.html'
(OUT/viewername).write_text(html,encoding='utf8')
verify=re.search(pat,html,re.S)
assert verify and sha(base64.b64decode(''.join(verify.group(2).split())))==sha(model)
qa={'source_stage16_sha256':SHA,'native_g9_138_bones_retained':True,
'original_head_face_beard_chin_vertex_positions_photographicUVs_untouched':True,
'original_native_g9_body_coords_images_UVs_untouched':True,
'new_geometry_is_real_rigged_3D_not_2D_mask':True,
'native_actual_G9_neck_top_boundary_vertices':len(ring),
'real_photo_scan_source_anchor_vertices':len(set(anchors)),
'median_scan_body_anchor_gap_mm':round(float(np.median(anchor_dists))*1000,2),
'max_scan_body_anchor_gap_mm':round(max(anchor_dists)*1000,2),
'bridge_vertices':len(verts),'bridge_triangles':len(idx)//3,
'photographic_scan_skin_and_g9_body_image_endpoint_color_sampled':True,
'new_bridging_mesh_only_no_fake_flat_colored_rectangle':True,
'shirt':False,'new_mesh_true_rigged':True,
'model_topologically_watertight_claim':False,
'owner_visual_acceptance':False,
'matched_camera_seam_improvement_passed':False,
'model_file':modelname,'model_bytes':len(model),'model_sha256':sha(model),
'viewer_file':viewername,'viewer_bytes':(OUT/viewername).stat().st_size,
'viewer_sha256':sha((OUT/viewername).read_bytes())}
(OUT/'STAGE17_TRUE_PHOTO_JOIN_BUILD_QA.json').write_text(json.dumps(qa,indent=2))
print('STAGE17_MEASURED_SKINNED_PHOTO_BRIDGE_WRITTEN',json.dumps(qa),flush=True)
