import json,struct, numpy as np
from pathlib import Path
raw=Path('model').read_bytes()
n=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+n]); buf=bytearray(raw[28+n:])
def arr(k):
 a=g['accessors'][k];v=g['bufferViews'][a['bufferView']];ct={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
 s={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],s),ct,buf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',s*np.dtype(ct).itemsize),np.dtype(ct).itemsize))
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
