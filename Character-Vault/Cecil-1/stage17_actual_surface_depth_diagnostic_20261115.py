"""Dad Stage17 *read-only* true two-surface mesh audit. No blind repair.
Examine exact Stage16 GLB; write boundary loops, dominant scan components,
actual front/right-rear surface depth raster, image/UV/material descriptions.
Output is a concise falsifiable geometric basis for next physical join.
"""
import collections,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path('/tmp/dad17-source/Dad_Stage16_Right_Shoulder_Local_Mesh_Fit.glb')
O=Path('Character-Vault/Cecil-1/stage17-true-seam-measurements')
O.mkdir(parents=True,exist_ok=True)
data=P.read_bytes()
assert hashlib.sha256(data).hexdigest()=='09d11b5ea6e640bb47d8686e35715119d732d802de685104f29a1f943f7f1303'
jlen=struct.unpack_from('<I',data,12)[0]
G=json.loads(data[20:20+jlen]);BIN=data[20+jlen+8:]
assert G['skins'][0]['joints'] and len(G['skins'][0]['joints'])==138 and len(G['meshes'])==2
comp={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
 a=G['accessors'][i];v=G['bufferViews'][a['bufferView']]
 typ,size=comp[a['componentType']];n=dims[a['type']]
 start=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',size*n)
 ar=np.ndarray(shape=(a['count'],n),dtype=np.dtype(typ),buffer=BIN,offset=start,strides=(stride,size))
 return np.array(ar)
def edges(prims):
 co=collections.Counter()
 for prim in prims:
  a=acc(prim['indices']).reshape(-1,3)
  for tri in a:
   for i,j in ((tri[0],tri[1]),(tri[1],tri[2]),(tri[2],tri[0])):
    co[tuple(sorted((int(i),int(j))))]+=1
 return [e for e,c in co.items() if c==1]
scanpr=G['meshes'][0]['primitives'][0]
sp=acc(scanpr['attributes']['POSITION'])
sf=acc(scanpr['indices']).reshape(-1,3)
# Source body has separate primitives with independent vertex indices, each indexed alone.
bp=[]
for prim in G['meshes'][1]['primitives']:
 if 'POSITION' in prim['attributes'] and 'indices' in prim:
  bp.append({'p':acc(prim['attributes']['POSITION']),'tri':acc(prim['indices']).reshape(-1,3),
             'mat':prim.get('material',None),'a':prim['attributes']})
SB=edges([scanpr])
scanboundary=np.array([sp[i] for edge in SB for i in edge])
SE={"total_boundary_edges":len(SB),"boundary_lower_neck_edges":sum(1 for a,b in SB if (sp[a,1]<1.59 or sp[b,1]<1.59)),
"visible_right_rear_boundary_examples":[]}
for a,b in SB:
 p=(sp[a]+sp[b])/2
 if p[0]<-.04 and p[1]<1.6 and p[1]>1.45 and p[2]<0.04:
  SE["visible_right_rear_boundary_examples"].append([*[round(float(t),4) for t in p]])
SE["visible_right_rear_boundary_examples"]=SE["visible_right_rear_boundary_examples"][:45]
# Face connected components with union-find, actual present triangles only.
parent=np.arange(len(sp))
def find(x):
 while parent[x]!=x:
  parent[x]=parent[parent[x]]
  x=parent[x]
 return x
for a,b,c in sf:
 a,b,c=map(int,(a,b,c))
 parent[find(a)]=find(b)
 parent[find(b)]=find(c)
counter=collections.Counter(find(int(t[0])) for t in sf)
component={"component_count":len(counter),"largest_face_counts":counter.most_common(10)}
# Top body ring edges, filtering open edges 1.44-1.61, if present.
body_edges=[]
for i,b in enumerate(bp):
 co=collections.Counter()
 for a,b0,c in b['tri']:
  for u,v in ((a,b0),(b0,c),(c,a)):
   co[tuple(sorted((int(u),int(v))))]+=1
 for edge,n in co.items():
  if n==1:
   p=(b['p'][edge[0]]+b['p'][edge[1]])/2
   if 1.43<float(p[1])<1.62:
    body_edges.append([i,*[round(float(t),4) for t in p]])
# summary by material
materials=[{"id":i,"name":m.get('name'),"texture":m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index'),"base":m.get('pbrMetallicRoughness',{}).get('baseColorFactor')}
 for i,m in enumerate(G.get('materials',[]))]
images=[{"name":x.get('name'),"mimeType":x.get('mimeType'),"bufferView":x.get('bufferView'),"uri":x.get('uri','')[:60]} for x in G.get('images',[])]
# Actual XY pixel-grid raster from back camera (-Z) of BOTH mesh surfaces.
# This tells exactly which surface shows; avoid subjective random vertex shifts.
X=np.linspace(-.25,.25,181);Y=np.linspace(1.44,1.61,121)
back_s=np.full((len(Y),len(X)),np.inf,dtype=np.float32)
back_b=np.full_like(back_s,np.inf)
front_s=np.full_like(back_s,-np.inf)
front_b=np.full_like(back_s,-np.inf)
def render(p,faces,back,front):
 for t in faces:
  q=p[t,:]; xs=q[:,0];ys=q[:,1]
  if max(ys)<Y[0] or min(ys)>Y[-1] or max(xs)<X[0] or min(xs)>X[-1]:continue
  ix0=int(np.searchsorted(X,min(xs),'left'))
  ix1=int(np.searchsorted(X,max(xs),'right'))
  iy0=int(np.searchsorted(Y,min(ys),'left'))
  iy1=int(np.searchsorted(Y,max(ys),'right'))
  if ix0>=ix1 or iy0>=iy1:continue
  A,B,C=q
  det=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
  if abs(det)<1e-9:continue
  xx,yy=np.meshgrid(X[ix0:ix1],Y[iy0:iy1])
  w0=((B[1]-C[1])*(xx-C[0])+(C[0]-B[0])*(yy-C[1]))/det
  w1=((C[1]-A[1])*(xx-C[0])+(A[0]-C[0])*(yy-C[1]))/det
  w2=1-w0-w1
  valid=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
  if not valid.any():continue
  depth=(w0*A[2]+w1*B[2]+w2*C[2]).astype('f4')
  bk=back[iy0:iy1,ix0:ix1];ft=front[iy0:iy1,ix0:ix1]
  np.minimum(bk,depth,out=bk,where=valid)
  np.maximum(ft,depth,out=ft,where=valid)
render(sp,sf,back_s,front_s)
for b in bp:render(b['p'],b['tri'],back_b,front_b)
both=np.isfinite(back_s)&np.isfinite(back_b)
only_scan=np.isfinite(back_s)&~np.isfinite(back_b)
only_body=~np.isfinite(back_s)&np.isfinite(back_b)
visible_scan=both&(back_s<back_b)
visible_body=both&(back_b<=back_s)
dataxy=[]
for i,y in enumerate(Y):
 if y<1.485 or y>1.59:continue
 for j,x in enumerate(X):
  if -.18<x<-.025 and both[i,j] and (j%9==0 and i%8==0):
   dataxy.append({'x':round(float(x),4),'y':round(float(y),4),'scan_z':round(float(back_s[i,j]),4),'body_z':round(float(back_b[i,j]),4),'front_scan':bool(visible_scan[i,j]),'delta_z_mm':round(float((back_s[i,j]-back_b[i,j])*1000),1)})
# Color-coded diagnostic not final model: orange = scan closest, blue = body closest,
# red = surface exists on one side only, yellow=depth within 2mm z-fight.
rgb=np.zeros((*back_s.shape,3),dtype=np.uint8);rgb[:]=[24,36,49]
rgb[only_scan]=[206,83,64];rgb[only_body]=[78,138,204]
rgb[visible_scan]=[218,167,82];rgb[visible_body]=[86,181,163]
close=both&(np.abs(back_s-back_b)<.002);rgb[close]=[230,213,100]
im=Image.fromarray(rgb[::-1],'RGB').resize((905,605),Image.Resampling.NEAREST)
im.save(O/'STAGE17_BACK_VISIBLE_SURFACE_MAP.png')
right=both & (np.broadcast_to(X,(len(Y),len(X)))<-.035) & (np.broadcast_to(Y[:,None],back_s.shape)<1.59)
dif=back_s[right]-back_b[right]
out={
 'input_sha256':hashlib.sha256(data).hexdigest(),
 'coordinate_system':'GLTF Y vertical, Dad own right = negative X, rear = negative Z',
 'face_primitive_count':len(sf),'body_primitives':len(bp),
 'scan_boundary':SE,'scan_connected_components':component,
 'native_g9_upper_body_edge_examples':body_edges[:80],
 'materials':materials,'images':images,
 'mesh_names':[m.get('name') for m in G.get('meshes',[])],
 'nodes_138_139':[G['nodes'][138].get('name'),G['nodes'][139].get('name')],
 'back_raster_xy_range':{'x':[-.25,.25],'y':[1.44,1.61]},
 'back_raster_counts':{'scan_visible':int(visible_scan.sum()),'body_visible':int(visible_body.sum()),'only_scan':int(only_scan.sum()),'only_body':int(only_body.sum()),'within2mm_zfight':int(close.sum())},
 'dad_right_rear_overlap_depth_mm':{'sample_count':len(dif),'median':float(np.median(dif)) if len(dif) else None,'p10_p90':np.percentile(dif,[10,90]).tolist() if len(dif) else None},
 'selected_actual_right_rear_surface_probes':dataxy[:120]
}
(O/'STAGE17_TRUE_SEAM_MEASUREMENTS.json').write_text(json.dumps(out,indent=2,default=lambda v:int(v) if isinstance(v,np.integer) else float(v) if isinstance(v,np.floating) else str(v)))
print('REAL_TWO_SURFACE_DIAGNOSTIC',json.dumps({k:out[k] for k in ['scan_boundary','scan_connected_components','back_raster_counts','dad_right_rear_overlap_depth_mm']},default=str)[:6500],flush=True)
