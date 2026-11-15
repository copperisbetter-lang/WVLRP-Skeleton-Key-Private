"""Inspect genuine Stage3 glTF scan triangle profile for a *real* stitched neck, no edits."""
import json,struct,hashlib,math,statistics,collections
from pathlib import Path
SRC=Path('/tmp/dad-stage9-input/Dad_G9_Stage3_Lowered_18mm_Working.glb')
assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='9915d7b11032fb6f733f0e8e43eaaa1eb2fe96f18f8b72615baf0b0ac8919981'
b=SRC.read_bytes();L=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+L]);bo=20+L+8
typ= {5120:('b',1),5121:('B',1),5122:('h',2),5123:('H',2),5125:('I',4),5126:('f',4)}
comps={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def arr(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 c,sz=typ[a['componentType']];n=comps[a['type']];start=bo+v.get('byteOffset',0)+a.get('byteOffset',0)
 st=v.get('byteStride',sz*n)
 fmt='<'+(c*n)
 return [struct.unpack_from(fmt,b,start+k*st) if n>1 else struct.unpack_from(fmt,b,start+k*st)[0] for k in range(a['count'])]
sc=g['meshes'][0]['primitives'][0]
sp=arr(sc['attributes']['POSITION'])
inds=arr(sc['indices'])
assert len(inds)%3==0
print('SOURCE',len(sp),'faces',len(inds)//3,'attributes',sc['attributes'])
results=[]
for height in (1.480,1.495,1.500,1.505,1.510,1.515,1.520,1.525,1.530,1.535,1.540):
 segments=[]
 for i in range(0,len(inds),3):
  xyz=[sp[inds[i+j]] for j in range(3)]
  cross=[]
  for k in range(3):
   a=xyz[k];d=xyz[(k+1)%3]
   if (a[1]<height<=d[1]) or (d[1]<height<=a[1]):
    t=(height-a[1])/(d[1]-a[1])
    cross.append((a[0]+t*(d[0]-a[0]),a[2]+t*(d[2]-a[2])))
  if len(cross)==2:segments.append(cross)
 # Angled scan ring should cross all bins; measure non-neck outlier radial.
 cx=0.0;cy=-.015   # in glTF z points toward back; center of G9 neck region
 radii=[]
 bins=collections.defaultdict(list)
 for segment in segments:
  x=(segment[0][0]+segment[1][0])/2
  y=(segment[0][1]+segment[1][1])/2
  r=math.hypot(x-cx,y-cy)
  ang=(math.atan2(y-cy,x-cx)%(2*math.pi))
  bins[int(ang*24/(2*math.pi))].append(r)
  radii.append(r)
 def stats(a):
  if not a:return {}
  a.sort()
  return {'min':round(a[0],4),'p10':round(a[int(len(a)*.1)],4),'median':round(a[len(a)//2],4),'p90':round(a[int(len(a)*.9)],4),'max':round(a[-1],4)}
 results.append({'height':height,'segments':len(segments),'occupied_of24':len(bins),
 'radial':stats(radii),'ring_bins':[{ 'bin':k,'n':len(v),'radius':stats(v)} for k,v in sorted(bins.items())]})
body=g['meshes'][1]['primitives']
bb=[]
for idx,p in enumerate(body):
 ps=arr(p['attributes']['POSITION'])
 pts=[q for q in ps if 1.49<q[1]<1.535 and abs(q[0])<.20 and abs(q[2])<.20]
 bb.append({'prim':idx,'count':len(ps),'neck_subset':len(pts),'bounds_neck':[[min(q[k] for q in pts),max(q[k] for q in pts)] if pts else [] for k in range(3)]})
out={'source_sha256':hashlib.sha256(b).hexdigest(),'faces':len(inds)//3,'scan_verts':len(sp),'section':results,'body_neck_primitives':bb,'node_names':[n.get('name') for n in g['nodes'] if n.get('mesh')!=None]}
path=Path('Character-Vault/Cecil-1/stage9-diagnostics/REAL_SCAN_CUT_RING_PROFILES.json')
path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(out,indent=2))
print('RING_PROFILES',json.dumps([{k:d[k] for k in ('height','segments','occupied_of24','radial')} for d in results]),flush=True)
print('NECK_PRIMS',json.dumps(bb),flush=True)
