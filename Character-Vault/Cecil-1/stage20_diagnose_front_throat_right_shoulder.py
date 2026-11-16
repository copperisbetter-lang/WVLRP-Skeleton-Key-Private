"""Dad Stage17 *read-only* true two-surface mesh audit. No blind repair.
Examine exact Stage16 GLB; write boundary loops, dominant scan components,
actual front/right-rear surface depth raster, image/UV/material descriptions.
Output is a concise falsifiable geometric basis for next physical join.
"""
import collections,hashlib,json,math,struct
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path('/tmp/dad20-source/Dad_Stage19_Visible_G9_Neck_Surface_SkinBlend.glb')
O=Path('Character-Vault/Cecil-1/stage20-front-right-diagnostic')
O.mkdir(parents=True,exist_ok=True)
data=P.read_bytes()
assert hashlib.sha256(data).hexdigest()=='d4e2f655238e444a4d383f9aee833ea5b34c6791085211783eaa4395eb0a0169'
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
im.save(O/'STAGE20_BACK_VISIBLE_SURFACE_MAP.png')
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
(O/'STAGE20_TRUE_SEAM_MEASUREMENTS.json').write_text(json.dumps(out,indent=2,default=lambda v:int(v) if isinstance(v,np.integer) else float(v) if isinstance(v,np.floating) else str(v)))
print('REAL_TWO_SURFACE_DIAGNOSTIC',json.dumps({k:out[k] for k in ['scan_boundary','scan_connected_components','back_raster_counts','dad_right_rear_overlap_depth_mm']},default=str)[:6500],flush=True)


# ---- Stage20 true front + Dad-own-right projected visible surface diagnostic ----
import base64
def picture(plane,u_axis,v_axis,depth_axis,front_closest,urange,vrange,stem):
 U=np.linspace(*urange,251);V=np.linspace(*vrange,211)
 s=np.full((len(V),len(U)),-np.inf if front_closest else np.inf,dtype=np.float32)
 b=np.full_like(s,-np.inf if front_closest else np.inf)
 def raster(pos,tri,depth):
  for ix in tri:
   pts=pos[ix,:]
   uu=pts[:,u_axis]; vv=pts[:,v_axis]
   if max(uu)<U[0] or min(uu)>U[-1] or max(vv)<V[0] or min(vv)>V[-1]:continue
   i0=int(np.searchsorted(U,min(uu)));i1=int(np.searchsorted(U,max(uu),side='right'))
   j0=int(np.searchsorted(V,min(vv)));j1=int(np.searchsorted(V,max(vv),side='right'))
   if i0>=i1 or j0>=j1:continue
   A,B,C=pts
   det=(B[v_axis]-C[v_axis])*(A[u_axis]-C[u_axis])+(C[u_axis]-B[u_axis])*(A[v_axis]-C[v_axis])
   if abs(det)<1.e-9:continue
   xx,yy=np.meshgrid(U[i0:i1],V[j0:j1])
   w0=((B[v_axis]-C[v_axis])*(xx-C[u_axis])+(C[u_axis]-B[u_axis])*(yy-C[v_axis]))/det
   w1=((C[v_axis]-A[v_axis])*(xx-C[u_axis])+(A[u_axis]-C[u_axis])*(yy-C[v_axis]))/det
   w2=1-w0-w1
   mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
   if not mask.any():continue
   vals=(w0*A[depth_axis]+w1*B[depth_axis]+w2*C[depth_axis]).astype('f4')
   view=depth[j0:j1,i0:i1]
   if front_closest:np.maximum(view,vals,out=view,where=mask)
   else:np.minimum(view,vals,out=view,where=mask)
 raster(sp,sf,s)
 for pri in bp:raster(pri['p'],pri['tri'],b)
 present_s=np.isfinite(s);present_b=np.isfinite(b)
 both=present_s&present_b
 vis_scan=both & (s>b if front_closest else s<b)
 vis_g9=both & ~vis_scan
 solo_scan=present_s&~present_b
 solo_g9=present_b&~present_s
 near=both & (np.abs(s-b)<.003)
 rgb=np.zeros((*s.shape,3),dtype=np.uint8);rgb[:]=[20,35,52]
 rgb[solo_scan]=[230,99,73]
 rgb[solo_g9]=[80,124,216]
 rgb[vis_scan]=[219,180,78]
 rgb[vis_g9]=[65,188,152]
 rgb[near]=[245,226,90]
 im=Image.fromarray(rgb[::-1],'RGB').resize((1004,844),Image.Resampling.NEAREST)
 f=O/(stem+'.png');im.save(f)
 (O/(stem+'.png.b64')).write_text(base64.b64encode(f.read_bytes()).decode('ascii'))
 counts={'scan_closer':int(vis_scan.sum()),'g9_closer':int(vis_g9.sum()),
 'scan_only':int(solo_scan.sum()),'g9_only':int(solo_g9.sum()),'within3mm_depth':int(near.sum()),
 'bounds':[urange,vrange],'depth_axis':depth_axis,'near_mode':'maximum' if front_closest else 'minimum'}
 # Quantitative finite depth comparison in areas with both meshes.
 D=(s-b)[both]
 counts['overlap_depth_difference_mm']={
  'median':round(float(np.median(D))*1000,2) if len(D) else None,
  'p10':round(float(np.percentile(D,10))*1000,2) if len(D) else None,
  'p90':round(float(np.percentile(D,90))*1000,2) if len(D) else None}
 # Visible points near front lower throat or right shoulder surface.
 samples=[]
 for j in range(0,len(V),9):
  for i in range(0,len(U),9):
   if both[j,i] or solo_scan[j,i]:
    samples.append({'u':round(float(U[i]),4),'v':round(float(V[j]),4),
     'scan_depth':round(float(s[j,i]),4) if present_s[j,i] else None,
     'g9_depth':round(float(b[j,i]),4) if present_b[j,i] else None})
 counts['sampled_depths']=samples[:150]
 return counts
# glTF axes: +Z = front, -X = character's own right.
front=picture('front',0,1,2,True,(-.24,.24),(1.45,1.67),'STAGE20_TRUE_FRONT_THROAT_EXPOSED_MESHES')
right=picture('dad_right',2,1,0,False,(-.23,.23),(1.43,1.67),'STAGE20_TRUE_DAD_RIGHT_SHOULDER_EXPOSED_MESHES')
front_edges=[];right_edges=[]
for a,b in SB:
 q=(sp[a]+sp[b])/2
 if 1.46<q[1]<1.65 and q[2]>.022 and abs(q[0])<.185:
  front_edges.append(q.tolist())
 if 1.43<q[1]<1.65 and q[0]<-.027 and abs(q[2])<.19:
  right_edges.append(q.tolist())
def compact(edges):
 edges=sorted(edges,key=lambda p:(p[1],p[0],p[2]))
 return {'count':len(edges),'bounds':([min(x[i] for x in edges) for i in range(3)],[max(x[i] for x in edges) for i in range(3)]) if edges else None,
 'examples_at_regular_intervals':[list(map(lambda x:round(x,4),edges[i])) for i in range(0,len(edges),max(1,len(edges)//35))][:40]}
target={'input_model_sha256':hashlib.sha256(data).hexdigest(),
 'front_throat_projection':front,'right_shoulder_projection':right,
 'front_active_scan_open_edges':compact(front_edges),'right_active_scan_open_edges':compact(right_edges),
 'diagnostic_only':True,'owner_target':'RIGHT shoulder and FRONT underside throat; NOT back nape'}
(O/'STAGE20_FRONT_RIGHT_TRUE_DIAGNOSTIC.json').write_text(json.dumps(target,indent=2))
print('STAGE20_FRONT_RIGHT_TRUE_VISIBLE_MESH_AUDIT',json.dumps({k:{j:v for j,v in val.items() if j!='sampled_depths'} if k.endswith('projection') else val for k,val in target.items()},default=str)[:8500],flush=True)
