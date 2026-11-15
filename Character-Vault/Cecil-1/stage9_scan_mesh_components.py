"""Topology components of Dad scan mesh & G9 body in exact source glTF."""
import json,struct,collections,math
from pathlib import Path
b=Path('/tmp/dad-stage9-input/Dad_G9_Stage3_Lowered_18mm_Working.glb').read_bytes()
J=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+J]);bo=20+J+8
cs={5123:'H',5125:'I',5126:'f'}
def data(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 fmt='<'+cs[a['componentType']]*n;size=struct.calcsize(fmt)
 start=bo+v.get('byteOffset',0)+a.get('byteOffset',0)
 st=v.get('byteStride',size)
 return [struct.unpack_from(fmt,b,start+k*st) for k in range(a['count'])]
pr=g['meshes'][0]['primitives'][0]
pos=data(pr['attributes']['POSITION'])
idx=[x[0] for x in data(pr['indices'])]
parent=list(range(len(pos)))
def find(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
def union(a,b):
 a=find(a);b=find(b)
 if a!=b:parent[a]=b
edgemap=collections.defaultdict(int)
for i in range(0,len(idx),3):
 a,bb,c=idx[i:i+3]
 union(a,bb);union(bb,c)
 for u,v in ((a,bb),(bb,c),(c,a)):
  edgemap[(min(u,v),max(u,v))]+=1
cc=collections.defaultdict(list)
for i in range(len(pos)):cc[find(i)].append(i)
comps=sorted(cc.values(),key=len,reverse=True)
out=[]
for c in comps[:20]:
 ys=[pos[i][1] for i in c]
 xs=[pos[i][0] for i in c]
 out.append({'vertices':len(c),'min_height':min(ys),'max_height':max(ys),'minx':min(xs),'maxx':max(xs)})
# Analyze raw boundary contour at target cut plane.
cut=1.515
face_at=collections.Counter()
for i in range(0,len(idx),3):
 tri=idx[i:i+3];ys=[pos[k][1] for k in tri]
 if min(ys)<=cut<max(ys):
  face_at[find(tri[0])]+=1
report={'source_scan_components':len(comps),'largest':out,'open_edges':sum(v==1 for v in edgemap.values()),
 'scan_cut_z_m':cut,'component_cross_faces_top20':face_at.most_common(20),
 'source_primitive_attributes':pr['attributes'],'source_material_index':pr.get('material'),
 'source_scan_primitive_mode':pr.get('mode',4)}
p=Path('Character-Vault/Cecil-1/stage9-diagnostics/SCAN_CONNECTED_MESH_COMPONENTS.json')
p.write_text(json.dumps(report,indent=2))
print('CONNECTIVITY',json.dumps(report),flush=True)
