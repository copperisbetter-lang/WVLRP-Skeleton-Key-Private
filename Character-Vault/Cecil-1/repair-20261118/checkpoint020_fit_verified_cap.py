import json,struct, numpy as np
from pathlib import Path
raw=Path('model').read_bytes()
n=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+n]); buf=bytearray(raw[28+n:])
original_data=bytes(buf)
def arr(k):
 a=g['accessors'][k];v=g['bufferViews'][a['bufferView']];ct={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
 s={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],s),ct,(original_data if v.get("byteOffset",0)<len(raw)-28-n else bytes(buf)),offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',s*np.dtype(ct).itemsize),np.dtype(ct).itemsize))
def pos(p):return arr(p['attributes']['POSITION'])
def faces(p):return arr(p['indices']).reshape(-1,3)
h=g['meshes'][0]['primitives'][0]; body=g['meshes'][1]['primitives']
def write_glb(dst):
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);b=bytes(buf);b+=b'\0'*(-len(b)%4)
 Path(dst).write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)


from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
V,inv=np.unique(pos(h).round(6),axis=0,return_inverse=True);F=inv[faces(h)]
tri=V[F]; ct=tri.mean(1)
edges,ei,c=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1),axis=0,return_counts=True,return_inverse=True)
def borders(mask):
    sub=F[mask]
    e,n=np.unique(np.sort(np.concatenate([sub[:,[0,1]],sub[:,[1,2]],sub[:,[2,0]]]),axis=1),axis=0,return_counts=True)
    e=e[n==1];ids,ii=np.unique(e,return_inverse=True);q=ii.reshape(-1,2)
    _,lab=connected_components(sparse.coo_matrix((np.ones(len(q)),q.T),shape=(len(ids),)*2),directed=False)
    comps=[]
    for k in np.unique(lab):
        group=ids[lab==k];comp=e[np.isin(e[:,0],group)]
        comps.append((group,comp))
    return sorted(comps,key=lambda v:-len(v[0]))
t=0.0010
low=(tri[:,:,1].max(1)<1.4764+t)
side=((tri[:,:,0].max(1)<-.108+t)|(tri[:,:,0].min(1)>.110-t))&(tri[:,:,1].max(1)<1.54)
mask=low|side
ids,ed=borders(mask)[0]; p=V[ids]
print('rim',len(ids),p.min(0),p.max(0),np.unique(np.unique(ed,return_counts=True)[1],return_counts=True))
adj={}
for a,b in ed:
 adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
order=[ids[0]]
while len(order)<len(ids):
 last=order[-1];order.append(next(i for i in adj[last] if i!= (order[-2] if len(order)>1 else -1)))
ring=V[order]
cx,cz=0,-.036
def angles(P):return np.arctan2(P[:,0]-cx,P[:,2]-cz)
theta=np.unwrap(angles(ring))
if theta[-1]<theta[0]:ring=ring[::-1];theta=np.unwrap(angles(ring))
print('angle variation',np.rad2deg(np.diff(theta)).min(),np.sum(np.diff(theta)<0),np.rad2deg(np.diff(theta)).max())

# Move the join onto the genuinely photographed curved skin, clear of the
# averaged shading normals on the planar scan closure. Smooth the target
# latitude around the neck, then intersect that cone with the source faces.
from scipy.ndimage import gaussian_filter1d
cy=1.515
def elevation(p):return np.arctan2(p[...,1]-cy,np.hypot(p[...,0]-cx,p[...,2]-cz))
grid=np.linspace(-np.pi,np.pi,720,endpoint=False)
lat=gaussian_filter1d(np.interp(grid,angles(ring),elevation(ring),period=2*np.pi),19,mode='wrap')+.072
score=elevation(V)-np.interp(angles(V),grid,lat,period=2*np.pi)
hits={}
for fa in F[(score[F].min(1)<0)&(score[F].max(1)>0)]:
 for i,j in zip(fa,np.roll(fa,-1)):
  if score[i]*score[j]<0:
   k=tuple(sorted((i,j))); w=score[i]/(score[i]-score[j]);hits[k]=V[i]*(1-w)+V[j]*w
# Two sides of the underside/top intersection can share a viewing ray;
# retain only the outer skin seam, identifiable as the complete outer loop.
edges2=[]
for fa in F[(score[F].min(1)<0)&(score[F].max(1)>0)]:
 es=[tuple(sorted((i,j))) for i,j in zip(fa,np.roll(fa,-1)) if score[i]*score[j]<0]
 if len(es)==2:edges2.append(es)
adj={}
for a,b in edges2:adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
seen=set();loops=[]
for k in adj:
 if k in seen:continue
 chain=[];prev=None;cur=k
 while cur not in seen:
  seen.add(cur);chain.append(cur);opts=[e for e in adj[cur] if e!=prev]
  if not opts:break
  prev,cur=cur,opts[0]
 pp=np.array([hits[i] for i in chain]);loops.append((np.linalg.norm(pp-np.array([cx,cy,cz]),axis=1).mean(),pp,chain))
print('source cone loops',[(len(v),round(r,4)) for r,v,k in loops])
_,ring,source_edges=max((x for x in loops if len(x[1])>80),key=lambda x:x[0])
theta=np.unwrap(angles(ring))
if theta[-1]<theta[0]:ring=ring[::-1];theta=np.unwrap(angles(ring));source_edges=source_edges[::-1]
print('skin ring',len(ring),np.rad2deg(np.diff(theta)).min(),sum(np.diff(theta)<0))


import copy,math
from scipy.interpolate import LinearNDInterpolator
from PIL import Image
from io import BytesIO
from collections import Counter
import hashlib
# Keep the scan bytes untouched. Only donor triangles cut by or immediately
# surrounding the measured contour get new geometry or shading attributes.
start_blob=bytes(buf);origscan=[arr(i).copy() for i in [h['indices'],*h['attributes'].values()]]
theta=np.maximum.accumulate(theta+np.arange(len(theta))*1e-9)
for i in range(1,len(theta)):theta[i]=max(theta[i],theta[i-1]+1e-6)
T=np.r_[theta,theta[0]+2*np.pi];R=np.vstack([ring,ring[0]])
cy=1.39
def wrap(t):return (t-T[0])%(2*np.pi)+T[0]
def sample(data,t):
 t=wrap(t);k=np.minimum(np.searchsorted(T,t,side='right')-1,len(ring)-1);w=(t-T[k])/(T[k+1]-T[k])
 return data[k]*(1-w[...,None])+data[k+1]*w[...,None]
def elev(p):
 return np.arctan2(p[...,1]-cy,np.hypot(p[...,0]-cx,p[...,2]-cz))
def angle(p):return np.arctan2(p[...,0]-cx,p[...,2]-cz)
def radius(p):return np.linalg.norm(p-np.array([cx,cy,cz]),axis=-1)
def attr(p,key):return arr(p['attributes'][key])
def unit(x):return x/max(np.linalg.norm(x),1e-10)
def pixels(mat,uv):
 im=g['images'][g['textures'][g['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
 b=g['bufferViews'][im['bufferView']];img=Image.open(BytesIO(start_blob[b.get('byteOffset',0):b.get('byteOffset',0)+b['byteLength']])).convert('RGB')
 return np.asarray(img)[(uv[:,1]%1*(img.height-1)).astype(int),(uv[:,0]%1*(img.width-1)).astype(int)]/255.
head_uv=attr(h,'TEXCOORD_0');head_col=attr(h,'COLOR_0');print('headcolor',head_col.dtype,head_col.min(),head_col.max())
scancolor=pixels(0,head_uv)**2.2
if head_col.dtype.kind=='f' and head_col.max()>0:scancolor*=head_col[:,:3]
elif head_col.dtype.kind=='u':scancolor*=head_col[:,:3]/np.iinfo(head_col.dtype).max
# Use only exposed photographed triangles immediately next to the closure.
scan_faces=faces(h);valid=~mask
samp=scan_faces[valid].ravel();tree=cKDTree(pos(h)[samp])
norm=[];color=[];skin=[]
for v in ring:
 dd,ii=tree.query(v,k=36);weights=np.exp(-np.square(dd/.004));weights/=weights.sum()
 color.append(weights@scancolor[samp[ii]])
 neighbor=tree.query(v,k=1)[1];idx=samp[neighbor]
 skin.append((attr(h,'JOINTS_0')[idx],attr(h,'WEIGHTS_0')[idx]))
 # Average actual exposed-face normals, excluding the flat closure.
 faceidx=np.flatnonzero(valid)[ii//3];tris=pos(h)[scan_faces[faceidx]];normal=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
 norm.append(unit(weights@normal))
# Evaluate the authentic shader attributes on each intersected scan edge.
# Keep both source endpoint influences for deformed seam QA.
lookup={}
for i,u in enumerate(inv):lookup.setdefault(int(u),i)
norm=[];color=[];skin=[]
for v,(a,b) in zip(ring,source_edges):
 aa,bb=lookup[a],lookup[b];segment=V[b]-V[a];f=np.clip((v-V[a])@segment/(segment@segment),0,1)
 norm.append(unit(attr(h,'NORMAL')[aa]*(1-f)+attr(h,'NORMAL')[bb]*f))
 color.append(scancolor[aa]*(1-f)+scancolor[bb]*f)
 w=Counter()
 for idx,fac in [(aa,1-f),(bb,f)]:
  for j,k in zip(attr(h,'JOINTS_0')[idx],attr(h,'WEIGHTS_0')[idx]):w[int(j)]+=float(k)*fac
 keep=w.most_common(4);jj,ss=zip(*keep);skin.append((np.array(jj),np.array(ss)/sum(ss)))
SN=np.vstack([norm,norm[0]]);SC=np.vstack([color,color[0]])
def scanweights(t):
 t=float(wrap(t));k=np.searchsorted(T,t,side='right')-1;q=(t-T[k])/(T[k+1]-T[k]);w=Counter()
 for i,f in [(k,1-q),((k+1)%len(ring),q)]:
  j,s=skin[i]
  for a,b in zip(j,s):w[int(a)]+=float(b)*f
 return w
def append_access(data,kind,component):
 data=np.ascontiguousarray(data,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[component]);buf.extend(bytes(-len(buf)%4));off=len(buf);buf.extend(data.tobytes());g['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=data.nbytes));a=dict(bufferView=len(g['bufferViews'])-1,componentType=component,count=len(data),type=kind)
 if kind=='VEC3':a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
 g['accessors'].append(a);return len(g['accessors'])-1
# Sample native donor along the same angular cut, giving a local displacement
# field that fades into original donor geometry below the attachment.
D=[];Da=[]
def signed(v):
 t=angle(v);return elev(v)-elev(sample(R,t))
for p in body:
 P=pos(p);f=faces(p);sg=signed(P)
 for tri in f[(sg[f].min(1)<0)&(sg[f].max(1)>0)]:
  for a,b in zip(tri,np.roll(tri,-1)):
   if sg[a]*sg[b]<0:
    q=sg[a]/(sg[a]-sg[b]);x=P[a]*(1-q)+P[b]*q;t=angle(x)
    D.append(sample(R,t)-x);Da.append(wrap(t))
ix=np.argsort(Da);Da=np.array(Da)[ix];D=np.array(D)[ix]
print('cut sample count',len(D),'displacement mm',np.percentile(np.linalg.norm(D,axis=1)*1000,[0,50,95,100]))
def displ(t):return np.array([np.interp(wrap(t),Da,D[:,i],period=2*np.pi) for i in range(3)])
# Refine only the local donor band; shared midpoints keep the edge conforming.
def refine(P,F,attrs):
 for iteration in range(2):
  alt=signed(P);sel=(alt[F].min(1)<.08)&(alt[F].max(1)>-.34)&(P[F,1].min(1)>1.415)&(np.max(abs(P[F,0]),axis=1)<.18)
  trip=F[sel]
  splits={tuple(sorted((int(i),int(j)))) for a,b,c in trip for i,j in [(a,b),(b,c),(c,a)]}
  if not splits:break
  pairs=np.array(sorted(splits));mid={tuple(v):i+len(P) for i,v in enumerate(pairs)}
  at={k:np.concatenate([v,v[pairs].mean(1)]) for k,v in attrs.items()}
  for k,(a,b) in enumerate(pairs):
   weights=Counter()
   for idx in (a,b):
    for j,w in zip(attrs['JOINTS_0'][idx],attrs['WEIGHTS_0'][idx]):weights[int(j)]+=w
   keep=weights.most_common(4);jj,ww=zip(*keep);ii=len(P)+k
   at['JOINTS_0'][ii]=np.pad(jj,(0,4-len(jj)));at['WEIGHTS_0'][ii]=np.pad(ww,(0,4-len(ww)))/sum(ww)
  result=[]
  for a,b,c in F:
   span=[mid.get(tuple(sorted((a,b)))),mid.get(tuple(sorted((b,c)))),mid.get(tuple(sorted((c,a))))]
   z=sum(x is not None for x in span)
   if z==0:result.append([a,b,c]);continue
   if z==3:
    d,e,f=span;result.extend([[a,d,f],[d,b,e],[f,e,c],[d,e,f]]);continue
   verts=[a,b,c];k=next(k for k in range(3) if (span[k] is not None)==(z==1))
   a,b,c=verts[k:]+verts[:k];d,e,f=span[k:]+span[:k]
   if z==1:result.extend([[a,d,c],[d,b,c]])
   else:result.extend([[a,b,e],[a,e,f],[f,e,c]])
  attrs=at;P=attrs['POSITION'];F=np.array(result)
 return P,F,attrs
scantri=pos(h)[faces(h)][score[F].min(1)<0.001].astype(float)
ctree=cKDTree(scantri.mean(1))
def exterior(v,t):
 n=unit(np.array([.55*np.sin(t),.82,.72*np.cos(t)]));ids=ctree.query_ball_point(v,.034)
 if not ids:return v
 tris=scantri[ids];e1=tris[:,1]-tris[:,0];e2=tris[:,2]-tris[:,0];pv=np.cross(np.broadcast_to(n,e2.shape),e2);det=(e1*pv).sum(1)
 good=abs(det)>1e-12;iv=np.divide(1,det,out=np.zeros_like(det),where=good);tv=v-tris[:,0];u=(tv*pv).sum(1)*iv;q=np.cross(tv,e1);w=q@n*iv;d=(e2*q).sum(1)*iv
 ok=good&(u>=0)&(w>=0)&(u+w<=1)&(d>-.0005)&(d<.025)
 if not ok.any():return v
 return v+n*(max(d[ok])+.00015)

scan_pts=V[score<0.001];point_tree=cKDTree(scan_pts)
def cover(v,t,d):
    # Roll the native donor surface smoothly past the intact photographed
    # closure. Account for both sides of each original rectangular corner.
    if d<=0.00002 or d>.052:return v
    n=unit(np.array([.65*np.sin(t),.78,.75*np.cos(t)]))
    pts=scan_pts[point_tree.query_ball_point(v,.04)]-v
    axial=pts@n;perp=np.linalg.norm(pts-axial[:,None]*n,axis=1)
    tol=.0028
    keep=(perp<tol)&(axial<.022)
    if not np.any(keep):return v
    extra=max(0,np.max(axial[keep]+np.sqrt(tol*tol-perp[keep]**2)))
    return v+n*extra*min(1,d/.007)**1.7
cutpositions=[];deltas=[];drops=0;modified=0
for p in body:
 P=pos(p).copy();P0=P.copy();F0=faces(p).copy();S=signed(P); attrs={k:attr(p,k).copy() for k in p['attributes']}
 if S.max()<-.15:continue
 P,F0,attrs=refine(P,F0,attrs);S=signed(P)
 out={k:list(v) for k,v in attrs.items()};out['COLOR_0']=[np.ones(4) for _ in P]
 basecol=pixels(p['material'],attrs['TEXCOORD_0'])**2.2
 def make(ids,w,x,t,blend,target,nrm=False):
  native=x.copy(); move=target-x;x=x+move*blend
  if blend>0.0001:deltas.append(np.linalg.norm(x-native))
  weights=Counter()
  for i,f in zip(ids,w):
   for j,s in zip(attrs['JOINTS_0'][i],attrs['WEIGHTS_0'][i]):weights[int(j)]+=float(s)*f*(1-blend)
  if blend>0:
   for j,s in scanweights(t).items():weights[j]+=s*blend
  keep=weights.most_common(4);jj=np.zeros(4);ss=np.zeros(4)
  for i,(j,s) in enumerate(keep):jj[i]=j;ss[i]=s
  ss/=ss.sum()
  normal=unit(w@attrs['NORMAL'][ids]*(1-blend)+sample(SN,t)*blend)
  # Linear color correction within the same collar band as the donor fit.
  ratio=np.clip(sample(SC,t)/np.maximum(w@basecol[ids],.012),.2,1.)
  return dict(POSITION=x,NORMAL=normal,JOINTS_0=jj,WEIGHTS_0=ss,TEXCOORD_0=w@attrs['TEXCOORD_0'][ids],COLOR_0=np.r_[1+blend*(ratio-1),1])
 def add(values):
  idx=len(out['POSITION'])
  for k,v in values.items():out[k].append(v)
  return idx
 for i in np.where((S<=0)&(S>-.58))[0]:
  t=angle(P[i]);d=abs(S[i])*radius(P[i]);b=max(0,1-d/.056);b=b*b*(3-2*b)
  if b==0:continue
  vals=make([i],np.ones(1),P[i],t,b,P[i]+displ(t))
  v=vals['POSITION'];safe=exterior(v,t);vals['POSITION']=cover(v+(safe-v)*min(1,d/.0015),t,d)
  for k,v in vals.items():out[k][i]=v
  modified+=1
 facesout=[]; eye=np.eye(3)
 for ids in F0:
  s=S[ids]
  if np.all(s<=0):facesout.append(list(ids));continue
  if np.all(s>=0):drops+=1;continue
  poly=[]
  for i in range(3):
   j=(i+1)%3
   if s[i]<=0:poly.append((int(ids[i]),None,None))
   if s[i]*s[j]<0:
    w=eye[i]+(eye[j]-eye[i])*(s[i]/(s[i]-s[j]));v=w@P[ids];t=angle(v);v2=sample(R,t);k=add(make(ids,w,v,t,1,v2));poly.append((k,t,w));cutpositions.append(v2)
  boundary=[]
  for k,a in enumerate(poly):
   b=poly[(k+1)%len(poly)];boundary.append(a[0])
   if a[1] is None or b[1] is None:continue
   ta=wrap(a[1]);tb=ta+(b[1]-a[1]+np.pi)%(2*np.pi)-np.pi
   ang=np.concatenate([theta-2*np.pi,theta,theta+2*np.pi]);between=np.sort(ang[(ang>min(ta,tb)+1e-8)&(ang<max(ta,tb)-1e-8)])
   if ta>tb:between=between[::-1]
   for t in between:
    k=(t-ta)/(tb-ta);w=a[2]*(1-k)+b[2]*k
    v=w@P[ids];v2=sample(R,t);boundary.append(add(make(ids,w,v,t,1,v2)));cutpositions.append(v2)
  # Subdivide only surviving portion of the original clipped donor triangle.
  if len(boundary)==3:facesout.append(boundary);continue
  values={k:np.mean([out[k][i] for i in boundary],axis=0) for k in out}
  weights=Counter()
  for i in boundary:
   for j,s in zip(out['JOINTS_0'][i],out['WEIGHTS_0'][i]):weights[int(j)]+=s
  joints,weights=zip(*weights.most_common(4));values['JOINTS_0']=np.pad(joints,(0,4-len(joints)));values['WEIGHTS_0']=np.pad(weights,(0,4-len(weights)))/sum(weights)
  values['NORMAL']=unit(values['NORMAL']);center=add(values)
  facesout.extend([[a,b,center] for a,b in zip(boundary,boundary[1:]+boundary[:1])])
 facesout=np.array(facesout);used,inv2=np.unique(facesout,return_inverse=True)
 for k,data in out.items():
  v=np.array(data)[used];p['attributes'][k]=append_access(v,'VEC'+str(v.shape[1]),5123 if k=='JOINTS_0' else 5126)
 p['indices']=append_access(inv2.reshape(-1,1),'SCALAR',5123)
# Bake the local donor transition into a UV atlas. The boundary samples the
# original photograph and fades into the native donor albedo on the same mesh.
def bake_local(p):
 P=pos(p);fs=faces(p).astype(int);uv=attr(p,'TEXCOORD_0');sg=np.abs(signed(P))*radius(P)
 sel=(sg[fs].min(1)<.043)&(P[fs,1].min(1)>1.423)&(abs(P[fs,0]).max(1)<.17)
 if not sel.any():return
 mat=g['materials'][p['material']]
 tid=mat['pbrMetallicRoughness']['baseColorTexture']['index'];im=g['images'][g['textures'][tid]['source']];bv=g['bufferViews'][im['bufferView']]
 native=np.asarray(Image.open(BytesIO(start_blob[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGB'))/255.
 # Original donor albedo and photographic color at corresponding seam angles.
 border=np.where(sg<.0005)[0]
 if len(border)<3:return
 def tex(uv2):
  y=(uv2[...,1]%1)*(native.shape[0]-1);x=(uv2[...,0]%1)*(native.shape[1]-1);iy=y.astype(int);ix=x.astype(int);dy=(y-iy)[...,None];dx=(x-ix)[...,None]
  return (1-dy)*((1-dx)*native[iy,ix]+dx*native[iy,np.minimum(ix+1,native.shape[1]-1)])+dy*((1-dx)*native[np.minimum(iy+1,native.shape[0]-1),ix]+dx*native[np.minimum(iy+1,native.shape[0]-1),np.minimum(ix+1,native.shape[1]-1)])
 tiles=fs[sel];step=12;cols=math.ceil(math.sqrt(len(tiles)));size=step*cols;atlas=np.zeros((size,size,3),np.uint8);newuv=[];bordercolors=tex(uv[border]);bt=angle(P[border]);xx,yy=np.meshgrid(np.arange(step)+.5,np.arange(step)+.5)
 w1=(xx-2.5)/7;w2=(yy-2.5)/7;wt=np.stack([np.maximum(0,1-w1-w2),np.maximum(0,w1),np.maximum(0,w2)],axis=-1);wt/=wt.sum(-1,keepdims=True)
 for i,f in enumerate(tiles):
  x=(i%cols)*step;y=(i//cols)*step
  pts=wt@P[f];t=angle(pts);distance=np.abs(signed(pts.reshape(-1,3))).reshape(step,step)*radius(pts)
  b=np.clip(1-distance/.036,0,1);b=(b*b*(3-2*b))[...,None]
  old=tex(wt@uv[f]);target=np.clip(sample(SC,t),0,1)**(1/2.2)
  # Exact match at the attachment, retaining donor texture variation farther out.
  rgb=old*(1-b)+target*b
  atlas[y:y+step,x:x+step]=np.uint8(np.clip(rgb,0,1)*255+.5)
  newuv.extend((np.array([[2.5,2.5],[9.5,2.5],[2.5,9.5]])+[x,y])/size)
 stream=BytesIO();Image.fromarray(atlas).save(stream,format='PNG');data=stream.getvalue();buf.extend(bytes(-len(buf)%4));off=len(buf);buf.extend(data)
 g['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(data)));g['images'].append(dict(name='Donor local photographed skin transition',bufferView=len(g['bufferViews'])-1,mimeType='image/png'));g['textures'].append(dict(source=len(g['images'])-1))
 m=copy.deepcopy(mat);m['name']='Cecil matched collar '+mat['name'];m['pbrMetallicRoughness']['baseColorTexture']=dict(index=len(g['textures'])-1);g['materials'].append(m)
 pp=dict(attributes={},material=len(g['materials'])-1);ix=tiles.ravel()
 for k,ak in p['attributes'].items():
  if k=='COLOR_0':continue
  v=np.array(newuv) if k=='TEXCOORD_0' else arr(ak)[ix];pp['attributes'][k]=append_access(v,'VEC'+str(v.shape[1]),5123 if k=='JOINTS_0' else 5126)
 pp['indices']=append_access(np.arange(len(ix)).reshape(-1,1),'SCALAR',5123 if len(ix)<65536 else 5125)
 p['indices']=append_access(fs[~sel].reshape(-1,1),'SCALAR',5123)
 p['attributes'].pop('COLOR_0',None);body.append(pp)
for primitive in list(body):
 if 'COLOR_0' in primitive['attributes']:bake_local(primitive)

g['buffers'][0]['byteLength']=len(buf)
for i,a in zip([h['indices'],*h['attributes'].values()],origscan):assert np.array_equal(arr(i),a)
print('dropped fully internal donor faces',drops,'adjusted existing donor vertices',modified,'max displacement mm',1000*max(deltas),'max scan-rim coverage error mm',1000*cKDTree(np.array(cutpositions)).query(ring)[0].max())
if not head_col.any():h['attributes']['_SOURCE_COLOR_0']=h['attributes'].pop('COLOR_0')
np.save('boundary.npy',np.unique(np.round(cutpositions,7),axis=0));write_glb('Cecil1-Cap-Fit.glb')
