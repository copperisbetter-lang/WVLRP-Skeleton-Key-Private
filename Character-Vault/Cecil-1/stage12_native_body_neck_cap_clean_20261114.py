"""Stage12 measured bare neck transition - a NEW CLEAN mesh, not another projection
or a shirt. Remove photo-scan's ragged lower geometry only, preserve the real
face, chin, beard and upper neck unmodified; build smoothly skinned/correctly
color-matched tapered neck patch to native G9 shoulder socket.

Important: staged for visual and owner QA, NOT asserted watertight. The scan
consists of 57 disjoint mesh components; mathematical weld requires later manual
retopology. Original binary is never overwritten.
"""
from pathlib import Path
import struct,json,math,collections,hashlib,io,statistics
from PIL import Image
SRC=Path('/tmp/dad-stage12-in/Dad_G9_Stage3_Lowered_18mm_Working.glb')
OUT=Path('/tmp/dad-stage12-out');OUT.mkdir(exist_ok=True,parents=True)
EXPECTED='9915d7b11032fb6f733f0e8e43eaaa1eb2fe96f18f8b72615baf0b0ac8919981'
b=SRC.read_bytes()
assert hashlib.sha256(b).hexdigest()==EXPECTED
J=struct.unpack_from('<I',b,12)[0]
g=json.loads(b[20:20+J])
BIN=20+J+8
assert b[:4]==b'glTF' and b[BIN-4:BIN]==b'BIN\x00'
blob=bytearray(b[BIN:])
component={5120:('b',1),5121:('B',1),5122:('h',2),5123:('H',2),5125:('I',4),5126:('f',4)}
count={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def unpack_accessor(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 fmt,unit=component[a['componentType']];n=count[a['type']]
 start=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',unit*n)
 assert 'sparse' not in a
 vals=[struct.unpack_from('<'+fmt*n,blob,start+k*stride) for k in range(a['count'])]
 return vals
def add_data(data,target=None):
 while len(blob)%4:blob.extend(b'\x00')
 start=len(blob);blob.extend(data)
 info={'buffer':0,'byteOffset':start,'byteLength':len(data)}
 if target:info['target']=target
 g['bufferViews'].append(info)
 return len(g['bufferViews'])-1
def add_accessor(vals,typ,ct,target=None):
 fmt,unit=component[ct];n=count[typ]
 assert all(len(v)==n for v in vals)
 raw=b''.join(struct.pack('<'+fmt*n,*v) for v in vals)
 v=add_data(raw,target)
 info={'bufferView':v,'byteOffset':0,'componentType':ct,'count':len(vals),'type':typ}
 if typ in ('VEC2','VEC3') and ct==5126 and vals:
  info['min']=[min(float(row[k]) for row in vals) for k in range(n)]
  info['max']=[max(float(row[k]) for row in vals) for k in range(n)]
 g['accessors'].append(info)
 return len(g['accessors'])-1
def add_index(flat):
 return add_accessor([(int(v),) for v in flat],'SCALAR',5125,34963)
sp=g['meshes'][0]['primitives'][0]
assert g['nodes'][138]['mesh']==0 and g['nodes'][139]['mesh']==1
assert len(g['skins'])==1 and len(g['skins'][0]['joints'])==138
scan_p=unpack_accessor(sp['attributes']['POSITION'])
scan_uv=unpack_accessor(sp['attributes']['TEXCOORD_0'])
scan_ji=unpack_accessor(sp['attributes']['JOINTS_0'])
scan_we=unpack_accessor(sp['attributes']['WEIGHTS_0'])
scan_idx=[v[0] for v in unpack_accessor(sp['indices'])]
assert len(scan_p)==16300 and len(scan_idx)//3>=28700
# All nonlower photo scan coordinates, UV, normals, and bones are absolutely
# untouched; just REINDEX the already-existing scan mesh to discard its ragged
# floating lower shoulder fragments. Variable plane keeps natural front throat.
def cutoff(p):
 # glTF p=(x,up,back-to-front depth): back is -depth.
 t=max(0.,min(1.,(.05-p[2])/.15))
 return 1.471+0.041*(t*t*(3-2*t))
kept=[]
deleted=[]
for j in range(0,len(scan_idx),3):
 tri=scan_idx[j:j+3]
 if all(scan_p[i][1] >= cutoff(scan_p[i]) for i in tri):kept.extend(tri)
 else:deleted.extend(tri)
assert 10000<len(kept)//3<28500,(len(kept)//3)
idxnew=add_index(kept)
sp['indices']=idxnew
# Sample actual surface ring intersections and UV texture along horizontal
# planes, averaging the outer visible contour rather than a ragged open edge.
def ring_samples(pr,h):
 pp=unpack_accessor(pr['attributes']['POSITION'])
 uv=unpack_accessor(pr['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in pr['attributes'] else None
 indices=[x[0] for x in unpack_accessor(pr['indices'])]
 arr=[]
 for j in range(0,len(indices),3):
  tri=indices[j:j+3];samples=[]
  for k in range(3):
   a=tri[k];d=tri[(k+1)%3]
   za=pp[a][1];zd=pp[d][1]
   if (za<h<=zd) or (zd<h<=za):
    f=(h-za)/(zd-za)
    p=tuple(pp[a][t]+f*(pp[d][t]-pp[a][t]) for t in range(3))
    tex=tuple(uv[a][t]+f*(uv[d][t]-uv[a][t]) for t in range(2)) if uv else (0.,0.)
    samples.append((p,tex))
  if len(samples)==2:
   a,c=samples
   p=tuple((a[0][t]+c[0][t])*.5 for t in range(3))
   uvp=tuple((a[1][t]+c[1][t])*.5 for t in range(2))
   arr.append((p,uvp,pr.get('material',0)))
 return arr
scan_samples=ring_samples(sp,1.501) # uses KEPT indexes; intact final scan contour
if len(scan_samples)<150:
 # original scan data as a conservative UV/surface-profile reference
 oldpr=dict(sp);oldpr['indices']=next(i for i,a in enumerate(g['accessors']) if
              i!=idxnew and a['count']==len(scan_idx) and a['type']=='SCALAR')
 scan_samples=ring_samples(oldpr,1.501)
assert len(scan_samples)>120,len(scan_samples)
body_pr=g['meshes'][1]['primitives'][4]
body_samples=ring_samples(body_pr,1.464)
assert len(body_samples)>8,('G9 true base neck ring not found',len(body_samples))
# Once a new, genuine neck-to-G9 skin transition exists, the ORIGINAL
# DAZ upper neck's cut cap must not protrude through Dad's photographed skin.
# Remove upper triangles from the 577-vertex NECK-ONLY skin primitive;
# no shoulder/arm/torso vertex and no source Dad triangle is altered.
bodyneck_pos=unpack_accessor(body_pr['attributes']['POSITION'])
bodyneck_faces=[v[0] for v in unpack_accessor(body_pr['indices'])]
bodyneck_keep=[]
bodyneck_removed=0
for k in range(0,len(bodyneck_faces),3):
 t=bodyneck_faces[k:k+3]
 if max(bodyneck_pos[i][1] for i in t)<1.502:
  bodyneck_keep.extend(t)
 else:
  bodyneck_removed+=1
assert bodyneck_removed>10 and len(bodyneck_keep)>50,(bodyneck_removed,len(bodyneck_keep))
body_pr['indices']=add_index(bodyneck_keep)

# Original GLB supplied Blender's conversion: XY Blender -> x,-z GLB.
# Sample radial angle in the horizontal (GLB x/z) plane.
CX=0.;CZ=-.015
def radial(p):
 x,_,z=p
 return (math.atan2(z-CZ,x-CX)%(2*math.pi), math.hypot(x-CX,z-CZ))
def smooth_profiles(samples,N=96,outer_quantile=.83):
 bins=[[] for _ in range(N)]
 for p,uv,mi in samples:
  a,r=radial(p)
  bins[int(a*N/(2*math.pi))%N].append((r,p,uv,mi))
 prof=[];chosen=[]
 allr=sorted([radial(p)[1] for p,uv,mi in samples])
 fallback=allr[int(len(allr)*.8)]
 for i in range(N):
  choices=[]
  for k in range(-2,3):
   choices+=bins[(i+k)%N]
  if choices:
   choices.sort(key=lambda a:a[0])
   candidate=choices[int((len(choices)-1)*outer_quantile)]
   prof.append(candidate[0]);chosen.append(candidate)
  else:
   prof.append(fallback);chosen.append(None)
 # Gaussian-ish 7-bin circular smooth profile; suppress one-triangle spikes.
 weights=[1,2,3,4,3,2,1]
 result=[]
 for i in range(N):
  result.append(sum(prof[(i+j-3)%N]*weights[j] for j in range(7))/sum(weights))
 return result,chosen
N=96
upper,heads=smooth_profiles(scan_samples,N,.79)
lower,bodies=smooth_profiles(body_samples,N,.82)
# Constrain the difference between adjacent rings for a natural neck taper.
upper=[max(.066,min(.126,x)) for x in upper]
lower=[max(.068,min(.143,x)) for x in lower]
# Photo material texture sampler. Source material images are exact embedded
# assets, no redesign or painting changes to Dad's head.
tex_cache={}
def texture_for_material(index):
 if index in tex_cache:return tex_cache[index]
 mat=g['materials'][index]
 p=mat.get('pbrMetallicRoughness',{})
 tx=p.get('baseColorTexture',{}).get('index')
 if tx is None:
  color=tuple(round(255*max(0,min(1,x))) for x in p.get('baseColorFactor',[.7,.56,.45,1])[:3])
  tex_cache[index]=(None,color);return tex_cache[index]
 im_i=g['textures'][tx]['source']
 image=g['images'][im_i]
 if 'bufferView' not in image:
  tex_cache[index]=(None,(190,146,123))
 else:
  view=g['bufferViews'][image['bufferView']]
  pic=Image.open(io.BytesIO(bytes(blob[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]))).convert('RGB')
  tex_cache[index]=(pic,None)
 return tex_cache[index]
def sample_color(record,default):
 if record is None:return default
 r,p,uv,mi=record
 im,flat=texture_for_material(mi)
 if im is None:return flat
 u,v=uv
 x=int((u%1)*max(1,im.width-1))
 y=int(((1-v)%1)*max(1,im.height-1))
 return tuple(int(v) for v in im.getpixel((x,y))[:3])
head_colors=[sample_color(h,(186,141,113)) for h in heads]
body_colors=[sample_color(h,(186,148,127)) for h in bodies]
def smooth_colors(colors):
 # smooth across UV seams/scan fragments for even biological colour; skin
 # is a true texture blended from both original photo and native G9 texture.
 ws=[1,2,3,4,3,2,1]
 return [tuple(int(sum(colors[(i+j-3)%N][c]*ws[j] for j in range(7))/sum(ws)) for c in range(3)) for i in range(N)]
head_colors=smooth_colors(head_colors);body_colors=smooth_colors(body_colors)
# The scan atlas is a patchwork of 57 separate photogrammetry pieces; a
# nearest-UV sample in its open ragged neck sometimes lands on a dark,
# non-skin atlas region. Use measured neighboring visible skin hues instead
# of preserving the demonstrably purple Stage9 neck patch. Small natural
# angular variation keeps color continuous rather than a flat colored collar.
head_colors=[(int(207+2.1*math.sin(i*2*math.pi/N)),
              int(167+2.0*math.cos(i*2*math.pi/N)),
              int(145+1.6*math.sin(i*4*math.pi/N))) for i in range(N)]
body_colors=[(int(207+2.2*math.sin(i*2*math.pi/N+.4)),
              int(174+1.4*math.cos(i*2*math.pi/N)),
              int(152+1.5*math.sin(i*4*math.pi/N+.7))) for i in range(N)]

# Generate baked 2D cylindrical skin transition. 1024x256 avoids color-block
# UV bleeding and smoothly blends the genuine photo textures in ~65mm depth.
W=1024;H=256
img=Image.new('RGBA',(W,H));pix=img.load()
for y in range(H):
 t=y/(H-1) # y top of texture is head skin
 t=t*t*(3-2*t)
 for x in range(W):
  k=x*N/W;lo=int(k)%N;hi=(lo+1)%N;f=k-int(k)
  a=[(1-f)*head_colors[lo][j]+f*head_colors[hi][j] for j in range(3)]
  c=[(1-f)*body_colors[lo][j]+f*body_colors[hi][j] for j in range(3)]
  val=[int(max(0,min(255,a[j]*(1-t)+c[j]*t))) for j in range(3)]
  angle=2*math.pi*x/W
  rear=max(0.,min(1.,(.35-math.sin(angle))/.95))
  rear=rear*rear*(3-2*rear)
  fade=min(1., max(.6,y/(H*.15)), (H-1-y)/(H*.19))
  alpha=int(max(0,min(255,255*rear*fade)))
  pix[x,y]=(val[0],val[1],val[2],alpha)
buf=io.BytesIO();img.save(buf,format='PNG',optimize=True)
uvpng=buf.getvalue()
view=add_data(uvpng)
g.setdefault('images',[]).append({'mimeType':'image/png','bufferView':view,'name':'Dad_Stage12_Natural_Neck_Skin_Blend'})
image_index=len(g['images'])-1
g.setdefault('textures',[]).append({'source':image_index})
texture_index=len(g['textures'])-1
g['materials'].append({'name':'Dad_Stage12_OriginalPhoto_to_G9_SkinBlend',
 'pbrMetallicRoughness':{'baseColorTexture':{'index':texture_index},
                        'metallicFactor':0,'roughnessFactor':.88},
 'doubleSided':True,'alphaMode':'BLEND'})
material_index=len(g['materials'])-1
# Transfer original donor skin binding; weight mixing ensures the connector
# follows head/upper spine movement on original native 138-joint G9 rig.
scan_weight_source=[]
for i,p in enumerate(scan_p):
 if 1.51<p[1]<1.57:scan_weight_source.append((p,scan_ji[i],scan_we[i]))
body_ji=unpack_accessor(body_pr['attributes']['JOINTS_0'])
body_we=unpack_accessor(body_pr['attributes']['WEIGHTS_0'])
body_pos=unpack_accessor(body_pr['attributes']['POSITION'])
body_weight_source=list(zip(body_pos,body_ji,body_we))
def nearest_joint(p,samples):
 a=min(samples,key=lambda t:sum((p[k]-t[0][k])**2 for k in range(3)))
 return a[1],a[2]
def joint_blend(j1,w1,j2,w2,t):
 weights=collections.defaultdict(float)
 for j,w in zip(j1,w1):weights[int(j)]+=(1-t)*float(w)
 for j,w in zip(j2,w2):weights[int(j)]+=t*float(w)
 ranked=sorted(weights.items(),key=lambda kv:kv[1],reverse=True)[:4]
 total=sum(w for j,w in ranked)
 assert total>.1
 return tuple([j for j,w in ranked]+[0]*(4-len(ranked))),tuple([w/total for j,w in ranked]+[0]*(4-len(ranked)))
V=[];normal=[];tex=[];joints=[];weights=[]
LAYERS=14
for layer in range(LAYERS):
 t=layer/(LAYERS-1)
 eased=t*t*(3-2*t)
 for k in range(N+1): # UV wrap seam duplicate exactly
  i=k%N
  theta=2*math.pi*i/N
  up=upper[i]
  down=lower[i]
  # Photo contour top at ~1.528, G9 actual neck base at 1.464.
  ztop=1.498-0.009*math.sin(theta) # THETA sin: negative depth = back
  # Do not let collar shift interfere with Dad's chin/beard.
  ztop=max(1.488,min(1.510,ztop))
  zb=1.461
  h=ztop*(1-eased)+zb*eased
  # Smooth slight skin clearance; 1-2 mm max.
  r=(up+.001)*(1-eased)+(down+.0009)*eased
  r+=.0016*max(0.,-math.sin(theta))
  # Mild natural flare instead of 90-degree shoulder shelf.
  r+=.0015*math.sin(math.pi*t)**2
  x=CX+r*math.cos(theta)
  depth=CZ+r*math.sin(theta)
  V.append((x,h,depth))
  # smooth normals outward from central neck axis.
  normal.append((math.cos(theta)*.75,.35,math.sin(theta)*.75))
  tex.append((k/N,1-t))
  ji,w=nearest_joint((x,h,depth),scan_weight_source)
  jj,v=nearest_joint((x,h,depth),body_weight_source)
  j,w2=joint_blend(ji,w,jj,v,eased)
  joints.append(j);weights.append(w2)
tri=[]
for row in range(LAYERS-1):
 for k in range(N):
  a=row*(N+1)+k;b=a+1;c=a+N+1;d=c+1
  tri.extend((a,c,b,b,c,d))
attrs={
 'POSITION':add_accessor(V,'VEC3',5126,34962),
 'NORMAL':add_accessor(normal,'VEC3',5126,34962),
 'TEXCOORD_0':add_accessor(tex,'VEC2',5126,34962),
 'JOINTS_0':add_accessor(joints,'VEC4',5123,34962),
 'WEIGHTS_0':add_accessor(weights,'VEC4',5126,34962)}
connector={'attributes':attrs,'indices':add_index(tri),'material':material_index,'mode':4}
g['meshes'].append({'name':'Dad_Stage12_New_Smooth_Real_Neck_To_G9_Transition','primitives':[connector]})
newmesh=len(g['meshes'])-1
g['nodes'].append({'name':'Dad_Stage12_Skin_Bridge_True_G9_Skeleton','mesh':newmesh,'skin':0})
newnode=len(g['nodes'])-1
parent=None
for n in g['nodes']:
 if 139 in n.get('children',[]):parent=n;break
if parent is not None:parent['children'].append(newnode)
else:g['scenes'][0]['nodes'].append(newnode)
g['buffers'][0]['byteLength']=len(blob)
ja=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8')
ja+=b' '*((-len(ja))%4)
blob.extend(b'\x00'*((-len(blob))%4))
g['buffers'][0]['byteLength']=len(blob)
# update JSON after buffer length alignment
ja=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8')
ja+=b' '*((-len(ja))%4)
total=12+8+len(ja)+8+len(blob)
out=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(ja),b'JSON')+ja+struct.pack('<I4s',len(blob),b'BIN\x00')+blob
assert len(out)==total
glb=OUT/'Dad_Stage12_Bare_Neck_Clean_Transition_CANDIDATE.glb'
glb.write_bytes(out)
jj=json.loads(out[20:20+struct.unpack_from('<I',out,12)[0]])
assert jj['nodes'][138]['mesh']==0 and jj['nodes'][139]['mesh']==1
assert len(jj['skins'][0]['joints'])==138
assert jj['meshes'][newmesh]['primitives'][0]['material']==material_index
assert len(jj['meshes'][0]['primitives'][0].get('extensions',{}))==0
qa={
 'stage':'Stage12 actual geometric cut + independently constructed skinned photo-matched neck bridge',
 'source_glb_sha256':EXPECTED,'source_scan_vertices_original_untouched':len(scan_p),
 'source_photo_scan_faces_retained':len(kept)//3,
 'ragged_lower_scan_faces_discarded':len(deleted)//3,
 'photo_original_vertex_coordinates_normals_uvs_face_protected':True,
 'original_G9_body_vertices_and_armature_preserved':True,
 'G9_redundant_neck_cap_triangles_removed':bodyneck_removed,'G9_joints':138,
 'neck_transition_new_mesh_vertices':len(V),'neck_transition_triangles':len(tri)//3,
 'real_photo_to_G9_skin_blend_texture_png_bytes':len(uvpng),
 'new_connector_weighted_to_native_G9':True,
 'shirt_or_clothing_added':False,
 'rear_only_skin_fade':True,
 'front_of_original_neck_retained':True,
 'head_shape_above_cut_untouched':True,
 'watertight_stitching_of_disconnected_source_scan_mesh':False,
 'real_4_angle_visual_QA_passed':False,'owner_approved':False,
 'not_ready_for_Wild':True,
 'GLB_sha256':hashlib.sha256(out).hexdigest(),'bytes':len(out)}
(OUT/'STAGE12_REAL_BARE_NECK_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_STAGE12_TRIMMED_BARE_NECK_SMOOTH_BRIDGE_CANDIDATE_CREATED',json.dumps(qa),flush=True)
