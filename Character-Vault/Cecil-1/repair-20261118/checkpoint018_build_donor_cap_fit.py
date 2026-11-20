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
cutpositions=[];deltas=[];drops=0;modified=0
for p in body:
 P=pos(p).copy();P0=P.copy();F0=faces(p).copy();S=signed(P); attrs={k:attr(p,k).copy() for k in p['attributes']}
 if S.max()<-.15:continue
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
 for i in np.where((S<=0)&(S>-.15))[0]:
  t=angle(P[i]);d=abs(S[i])*radius(P[i]);b=max(0,1-d/.021);b=b*b*(3-2*b)
  if b==0:continue
  vals=make([i],np.ones(1),P[i],t,b,P[i]+displ(t))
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
g['buffers'][0]['byteLength']=len(buf)
for i,a in zip([h['indices'],*h['attributes'].values()],origscan):assert np.array_equal(arr(i),a)
print('dropped fully internal donor faces',drops,'adjusted existing donor vertices',modified,'max displacement mm',1000*max(deltas),'max scan-rim coverage error mm',1000*cKDTree(np.array(cutpositions)).query(ring)[0].max())
if not head_col.any():h['attributes']['_SOURCE_COLOR_0']=h['attributes'].pop('COLOR_0')
write_glb('Cecil1-Cap-Fit.glb')
