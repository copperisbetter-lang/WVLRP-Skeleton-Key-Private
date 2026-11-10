# Jennie Genesis8 V7: deterministic genuine Charm Hair scalp fit.
# Source: independently backed-up private V5 (real DAZ #16164 hair) and genuine Genesis8 body.
# Never adds hair geometry or changes original body, face, clothes or original source package.
from pathlib import Path
import re, base64, struct, json, hashlib
import numpy as np
from scipy.spatial import ConvexHull
from scipy.sparse import coo_matrix

src=Path('/tmp/Jennie_Genesis8_V5_Authentic_CharmHair_Chrome_Viewer.html')
out=Path('/tmp/Jennie_Genesis8_V7_CharmHair_ScalpFit_Chrome_Viewer.html')
glbout=Path('/tmp/Jennie_Genesis8_V7_CharmHair_ScalpFit.glb')
html=src.read_text()
rx=r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\n\r]+)\s*</script>'
m=re.search(rx,html);assert m
raw=base64.b64decode(''.join(m.group(1).split()))
assert raw[:4]==b'glTF'
cursor=12;j=None;bb=None
while cursor<len(raw):
    length,typ=struct.unpack_from('<II',raw,cursor);cursor+=8
    chunk=raw[cursor:cursor+length];cursor+=length
    if typ==0x4e4f534a:j=json.loads(chunk)
    if typ==0x004e4942:bb=bytearray(chunk)
assert j and bb

def accessor(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
    dtype={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
    dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    off=v.get('byteOffset',0)+a.get('byteOffset',0)
    stride=v.get('byteStride',np.dtype(dtype).itemsize*dims)
    return np.ndarray((a['count'],dims),dtype=dtype,buffer=bb,offset=off,strides=(stride,np.dtype(dtype).itemsize)).copy()

assert j['meshes'][0]['name'].startswith('GENUINE_DAZ_G8F_')
head=np.concatenate([accessor(j['meshes'][0]['primitives'][i]['attributes']['POSITION']) for i in (0,1,4)],axis=0)
hull=ConvexHull(head[(head[:,1]>=1.035)&(head[:,1]<=1.175)])
planes=hull.equations.astype(np.float32)
mi=next(i for i,mesh in enumerate(j['meshes']) if 'CharmHair' in mesh.get('name',''))
mesh=j['meshes'][mi]
assert len(mesh['primitives'])==5
pi=mesh['primitives'][0]['attributes']['POSITION']
ni=mesh['primitives'][0]['attributes']['NORMAL']
pos=accessor(pi);assert len(pos)==24302
parts=[np.unique(accessor(p['indices']).reshape(-1)).astype(int) for p in mesh['primitives']]
assert sum(map(len,parts))==24302
kind=np.zeros(24302,dtype=np.int32)
for g,ids in enumerate(parts):kind[ids]=g
R=pos@planes[:,:3].T+planes[:,3]
near=R.argmax(axis=1)
signed=R[np.arange(len(pos)),near]
margin=np.array([.0055,.0030,.0038,.0033,.0030],dtype=np.float32)[kind]
blend=np.clip((pos[:,1]-1.025)/.055,0,1)
cap=(kind==0)
blend[cap]=np.clip((pos[cap,1]-1.035)/.045,0,1)
push=np.maximum(0,margin-signed)*blend
delta=planes[near,:3]*push[:,None]

# Smooth just along original authentic hair triangles (existing faces, no new faces).
tris=[accessor(p['indices']).reshape(-1,3).astype(int) for p in mesh['primitives']]
e=np.concatenate([np.stack([t[:,a],t[:,b]],axis=1) for t in tris for a,b in ((0,1),(1,2),(2,0))])
row=np.r_[e[:,0],e[:,1],np.arange(24302)]
col=np.r_[e[:,1],e[:,0],np.arange(24302)]
adj=coo_matrix((np.ones(len(row),dtype=np.float32),(row,col)),shape=(24302,24302)).tocsr()
adj.data[:]=1
degree=np.asarray(adj.sum(axis=1)).ravel()
d=delta.copy()
for _ in range(5):d=.68*d+.32*(adj@d)/degree[:,None]
new=pos+d
R2=new@planes[:,:3].T+planes[:,3]
nearest=R2.argmax(axis=1)
signed2=R2[np.arange(len(new)),nearest]
new+=planes[nearest,:3]*(np.maximum(0,margin-signed2)*blend)[:,None]
ix=parts[0];top=ix[new[ix,1]>1.14]
new[top,1]+=.0015*np.clip((new[top,1]-1.14)/.02,0,1)

norm=np.zeros_like(new)
for t in tris:
    n=np.cross(new[t[:,1]]-new[t[:,0]],new[t[:,2]]-new[t[:,0]])
    for i in range(3):np.add.at(norm,t[:,i],n)
ln=np.linalg.norm(norm,axis=1);ln[ln==0]=1
norm/=ln[:,None]

for ix,data in ((pi,new),(ni,norm)):
    a=j['accessors'][ix];v=j['bufferViews'][a['bufferView']]
    off=v.get('byteOffset',0)+a.get('byteOffset',0)
    data=np.ascontiguousarray(data,dtype=np.float32)
    assert len(data)==a['count']
    bb[off:off+data.nbytes]=data.tobytes()
    a['min']=data.min(axis=0).tolist()
    a['max']=data.max(axis=0).tolist()

for g,label in enumerate(('ScalpCap','Base','Bangs','Top','Wisps')):
    upper=parts[g][pos[parts[g],1]>1.075]
    if len(upper):
        before=float(np.mean(signed[upper]<0))
        after=float(np.mean((new[upper]@planes[:,:3].T+planes[:,3]).max(axis=1)<0))
        print('SCALP_TEST',label,'inside before=',round(before,4),'after=',round(after,4))
        assert after<.01

j['nodes'][174]['name']='JennieV7Hair_RealDAZ_Charm_HeadSurfaceFit'
j['meshes'][mi]['name']='Genuine_DAZ_CharmHair_16164_24302_vertices_HeadSurfaceAligned_V7'
j.setdefault('asset',{}).setdefault('extras',{})['charmHairV7']={
    'source':'Authentic DAZ Charm Hair 16164 / existing owner Jennie Genesis8',
    'repair':'Crown collision against original G8 scalp hull; original hair mesh vertices smoothed along original triangle adjacency',
    'originalHairVertices':24302,'addedVertices':0,
    'status':'Owner mobile visual QA pending'
}
j['buffers'][0]['byteLength']=len(bb)
js=json.dumps(j,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
res=bytearray(12+8+len(js)+8+len(bb))
struct.pack_into('<4sII',res,0,b'glTF',2,len(res))
struct.pack_into('<II',res,12,len(js),0x4e4f534a)
res[20:20+len(js)]=js
off=20+len(js)
struct.pack_into('<II',res,off,len(bb),0x004e4942)
res[off+8:]=bb
glbout.write_bytes(res)

html=html.replace('JennieV5Hair_RealDAZ_Charm_G2F_FitTest','JennieV7Hair_RealDAZ_Charm_HeadSurfaceFit')
html=re.sub(r'(<h1>).*?(</h1>)',r'\1Jennie · Genesis 8 · V7 Charm Hair Scalp Fit\2',html,count=1,flags=re.S)
html=re.sub(r'(<title>).*?(</title>)',r'\1Jennie Genesis8 V7 · Genuine Charm Hair Scalp Fit\2',html,count=1,flags=re.S)
html=html.replace('Jennie V5: actual DAZ Charm Hair 16164 Platinum fitted to Jennie Genesis 8 head for inspection. Genuine mesh and source morphs, NOT a finalized rig/animation fit. Inspect Front, Side and Back; owner approval pending.',
 'Jennie V7: real DAZ Charm Hair moved outside authentic G8 scalp. Same original hair texture, geometry and character. Front, Side and Back need owner visual approval.')
b64=base64.b64encode(res).decode('ascii')
b64='\n'.join(b64[i:i+160] for i in range(0,len(b64),160))
html,count=re.subn(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\n\r]+?)(\s*</script>)',lambda m:m.group(1)+b64+m.group(3),html,count=1,flags=re.S)
assert count==1
out.write_text(html)
retest=re.search(rx,out.read_text())
assert retest and base64.b64decode(''.join(retest.group(1).split()))==res
for path in (out,glbout):
    print('REPRODUCIBLE_V7',path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
