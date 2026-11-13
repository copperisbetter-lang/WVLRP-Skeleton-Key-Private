#!/usr/bin/env python3
"""Inspect immutable Dad V5 GLB body neck, shoulders, and head placeholder for fitting.
Read-only measurement. Original body/approved head are not altered.
"""
from pathlib import Path
import numpy as np,json,struct
p=Path("/tmp/dad-body/Dad_G9_Male_Stout_Age73_Body_V5.glb")
raw=p.read_bytes()
assert raw[:4]==b"glTF"
o=12;cs=[]
while o<len(raw):
 n,t=struct.unpack_from("<II",raw,o);o+=8;cs.append((t,raw[o:o+n]));o+=n
assert cs[0][0]==0x4e4f534a and cs[1][0]==0x004e4942
g=json.loads(cs[0][1]);bin=cs[1][1]
def acc(i):
 a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
 dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
 k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.frombuffer(bin,dtype=dt,count=a['count']*k,offset=a.get('byteOffset',0)+view.get('byteOffset',0)).reshape(-1,k).copy()
mesh=g['meshes'][0];pr=mesh['primitives']
v=acc(pr[0]['attributes']['POSITION'])
a={'fileName':p.name,'meshUnits':'meters','height_m':round(float(np.ptp(v[:,1])),6),
   'globalBounds_m':[v.min(axis=0).tolist(),v.max(axis=0).tolist()],
   'skinnedJointCount':len(g['skins'][0]['joints']),'vertexCount':len(v),
   'bodyRegionMaterials':[(i,x.get('material'),g['materials'][x.get('material',0)].get('name')) for i,x in enumerate(pr)],
   'joints':[],'sliceMeasurements':[],
   'note':'Slice min/max include head+neck and potentially arm geometry; use centerline radius subfilter for neck sections.'}
for i,n in enumerate(g['nodes']):
 name=n.get('name','')
 if any(z in name.lower() for z in ['neck','head','collar','chest','spine','upper']):
  a['joints'].append({'i':i,'name':name,'translation':n.get('translation'),'matrix':n.get('matrix')})
for y in np.arange(1.36,1.801,0.02):
 sec=v[(v[:,1]>y-.006)&(v[:,1]<y+.006)]
 if len(sec)<5:continue
 # body center for upper spine/neck: filter arms off by |X|<.17
 core=sec[np.abs(sec[:,0])<.17]
 if len(core)<5:continue
 a['sliceMeasurements'].append({
   'Y_m':round(float(y),3),'coreVertices':len(core),
   'xBounds_m':[round(float(core[:,0].min()),5),round(float(core[:,0].max()),5)],
   'zBounds_m':[round(float(core[:,2].min()),5),round(float(core[:,2].max()),5)],
   'corePercentileXspan_m':round(float(np.ptp(np.quantile(core[:,0],[.025,.975]))),5),
   'corePercentileZspan_m':round(float(np.ptp(np.quantile(core[:,2],[.025,.975]))),5),
   'medianZ_m':round(float(np.median(core[:,2])),5)
  })
pout=Path('/tmp/dad-body/Dad_V5_Neck_Socket_Measurements.json')
pout.write_text(json.dumps(a,indent=2))
print(pout.read_text(),flush=True)
