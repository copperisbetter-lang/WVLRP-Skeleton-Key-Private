import sys,struct,json,io,collections
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
exec(Path('transplant.py').read_text().split('g,buf=read(sys.argv[1])')[0])
g,buf=read(sys.argv[1]);orig=bytes(buf);pr=g['meshes'][1]['primitives'];mats={};imgs={};data={};by=collections.defaultdict(list)
for p in pr:
 m=p['material'];a=p['attributes'];P=get(g,buf,a['POSITION']);N=get(g,buf,a['NORMAL']);U=get(g,buf,a['TEXCOORD_0']);F=get(g,buf,p['indices']).reshape(-1,3).astype(int);data[m]=(P,N,U,F)
 # Exclude nail beds and the approved head interface from body normal blending.
 if m<3:continue
 for i,v in enumerate(np.rint(P*1e6).astype(int)):by[tuple(v)].append((m,i))
 mats[m]=g['materials'][m];tid=mats[m]['pbrMetallicRoughness']['baseColorTexture']['index'];im=g['images'][g['textures'][tid]['source']];v=g['bufferViews'][im['bufferView']];off=v.get('byteOffset',0);imgs[m]=np.asarray(Image.open(io.BytesIO(orig[off:off+v['byteLength']])).convert('RGB'))
def pixels(m,uv):
 im=imgs[m];x=np.clip(uv[...,0],0,1)*(im.shape[1]-1);y=np.clip(uv[...,1],0,1)*(im.shape[0]-1);return im[np.rint(y).astype(int),np.rint(x).astype(int)].astype(float)/255.
# Collect real native material border segments, also tackling nonconforming segments
# at the previously fitted donor collar using nearest boundary correspondence.
seg={};other={};samples={};scales={}
for m in mats:
 P,N,U,F=data[m]; vv,iv=np.unique(P.round(6),axis=0,return_inverse=True);eg=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);e=np.sort(iv[eg],axis=1)
 _,idx,c=np.unique(e,axis=0,return_index=True,return_counts=True);bd=eg[idx[c==1]];fs=np.tile(np.arange(len(F)),3)[idx[c==1]]
 coords=[];colors=[];norms=[]
 for (a,b),fi in zip(bd,fs):
  if a==b:continue
  l=np.linalg.norm(P[a]-P[b]);t=np.linspace(.03,.97,max(2,int(l/.0015)))[:,None]
  v=(1-t)*P[a]+t*P[b];uv=(1-t)*U[a]+t*U[b];center=U[F[fi]].mean(0)
  # Sample inside the photographic island, away from dilated edge padding.
  c3=np.mean([pixels(m,uv+(center-uv)*f) for f in (.04,.12,.22)],axis=0)
  coords.extend(v);colors.extend(c3);norms.extend((1-t)*N[a]+t*N[b])
 if coords:seg[m]=(np.array(coords),np.array(colors),np.array(norms))
print('segments',[(m,len(x[0])) for m,x in seg.items()],flush=True)
for m,(pts,cols,ns) in seg.items():
 otherpts=np.concatenate([v[0] for k,v in seg.items() if k!=m]);othercols=np.concatenate([v[1] for k,v in seg.items() if k!=m]);otherns=np.concatenate([v[2] for k,v in seg.items() if k!=m])
 dist,idx=cKDTree(otherpts).query(pts);ok=dist<.0016
 if not ok.any():continue
 pt=pts[ok];c1=cols[ok];c2=othercols[idx[ok]]
 # Match the two photographic exposure levels; each color channel remains valid
 # for glTF normalized linear vertex colors. Keep granular texture detail.
 factor=(np.minimum(c1,c2)/np.maximum(c1,.015)).clip(.6,1)**2.2
 samples[m]=(pt,factor,(ns[ok]+otherns[idx[ok]])*.5)
for p in pr:
 m=p['material']
 if m not in samples:continue
 P,N,U,F=data[m];pt,fac,nt=samples[m];dist,idx=cKDTree(pt).query(P,k=min(32,len(pt)))
 if dist.ndim==1:dist=dist[:,None];idx=idx[:,None]
 w=np.exp(-(dist**2-dist[:,:1]**2)/(.007**2));w/=w.sum(1,keepdims=True)
 col=np.sum(fac[idx]*w[:,:,None],axis=1);nr=np.sum(nt[idx]*w[:,:,None],axis=1)
 near=np.clip(1-dist[:,0]/.031,0,1);near=near*near*(3-2*near)
 # Normals are averaged only on the coincident body material edges; retain the
 # true surface gradient through the rest of each triangle.
 newN=N.copy()
 for i in np.where(dist[:,0]<.0009)[0]:
  same=by[tuple(np.rint(P[i]*1e6).astype(int))]
  ns=[data[k][1][j] for k,j in same if k!=m]
  if ns:
   t=N[i]+np.mean(ns,axis=0);newN[i]=t/max(np.linalg.norm(t),1e-9)
 nidx=p['attributes']['NORMAL'];p['attributes']['NORMAL']=put(newN,nidx)
 col=(1+near[:,None]*(col-1)).astype('<f4')
 # In glTF, vertex color multiplies the native photo in linear space.
 idx=block(col.tobytes());g['accessors'].append(dict(bufferView=idx,componentType=5126,count=len(col),type='VEC3'));p['attributes']['COLOR_0']=len(g['accessors'])-1
 print(m,'affected',sum(near>.01),'min color',col.min(), 'normal change count',np.count_nonzero(np.max(abs(newN-N),axis=1)>1e-5))
g['buffers'][0]['byteLength']=len(buf);j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);buf.extend(b'\0'*(-len(buf)%4))
Path(sys.argv[2]).write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
